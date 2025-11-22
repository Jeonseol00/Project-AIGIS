import discord
from discord.ext import commands
import google.generativeai as genai
import aiohttp
import asyncio
import io
import re
from PIL import Image

# --- KONFIGURASI AI ---
GEMINI_API_KEY = "API KEY GEMINI" 
MODEL_NAME = 'models/gemini-2.5-flash'

try:
    genai.configure(api_key=GEMINI_API_KEY)
    AI_MODEL = genai.GenerativeModel(MODEL_NAME)
    AI_AVAILABLE = True
except Exception as e:
    print(f"[SENTINEL ERROR] Gagal konek AI: {e}")
    AI_AVAILABLE = False

class Sentinel(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.session = None
        self.regex_rules = []
        # Kita tidak load rules di __init__ lagi karena butuh koneksi DB (async)
        # Rules akan di-load saat bot on_ready atau via task loop

    async def cog_load(self):
        self.session = aiohttp.ClientSession()
        print("[SENTINEL] Menunggu koneksi Database...")
        # Beri waktu sebentar agar Database Cog siap
        await asyncio.sleep(2) 
        await self.reload_rules_sql()

    async def cog_unload(self):
        if self.session:
            await self.session.close()

    # --- FITUR 1: LOAD REGEX DARI MYSQL (The Edge Layer) ---
    async def reload_rules_sql(self):
        """Mengambil aturan regex dari Tabel SQL"""
        db = self.bot.get_cog('Database')
        if not db:
            print("[SENTINEL] Database Cog belum siap!")
            return

        try:
            # Ambil semua pola dari database
            rows = await db.fetch_all("SELECT pattern FROM sentinel_rules")
            
            new_rules = []
            for row in rows:
                pattern_str = row[0] # Kolom 'pattern'
                try:
                    new_rules.append(re.compile(pattern_str, re.IGNORECASE))
                except re.error:
                    pass 
            
            self.regex_rules = new_rules
            print(f"[SENTINEL] Database Sinkron: Memuat {len(self.regex_rules)} pola aktif.")
        except Exception as e:
            print(f"[SENTINEL ERROR] Gagal sync database: {e}")

    # --- FITUR 2: ANALISIS GAMBAR (The Cloud Layer) ---
    async def analyze_image(self, attachment):
        try:
            async with self.session.get(attachment.url) as resp:
                if resp.status != 200: return None
                image_data = await resp.read()
            
            image = Image.open(io.BytesIO(image_data))
            prompt = """
            Bertindaklah sebagai AI Keamanan. Analisis gambar ini.
            Cari: QR Code phishing, Teks link scam, NSFW/Gore.
            JIKA AMAN: Jawab "AMAN".
            JIKA BAHAYA: Jawab "BAHAYA|KATEGORI|ALASAN".
            """
            response = await AI_MODEL.generate_content_async([prompt, image])
            return response.text.strip()
        except Exception as e:
            return "ERROR"

    # --- FITUR 3: ANALISIS TEKS LOKAL ---
    def scan_text_local(self, text):
        for pattern in self.regex_rules:
            if pattern.search(text):
                return "BAHAYA|PHISHING (DB MATCH)|Terdeteksi oleh pola Database SQL"
        return None

    # --- LOGGING SERANGAN KE MYSQL ---
    async def log_attack_sql(self, user, category, content):
        """Mencatat serangan ke tabel attack_logs"""
        db = self.bot.get_cog('Database')
        if db:
            await db.execute(
                "INSERT INTO attack_logs (user_id, username, attack_type, content) VALUES (%s, %s, %s, %s)",
                (user.id, user.name, category, content[:500]) # Potong jika terlalu panjang
            )

    # --- EKSEKUSI HUKUMAN ---
    async def execute_banhammer(self, message, category, reason):
        try:
            # 1. Log ke Database
            await self.log_attack_sql(message.author, category, message.content)

            # 2. Hapus & Notifikasi
            await message.delete()
            embed = discord.Embed(title="🛡️ AIGIS THREAT ELIMINATED", color=discord.Color.red())
            embed.description = f"User {message.author.mention} telah **DITINDAK**."
            embed.add_field(name="Ancaman", value=f"**{category}**")
            embed.set_footer(text="Powered by AIGIS SQL Core")
            await message.channel.send(embed=embed, delete_after=10)

            # 3. Timeout
            import datetime
            timeout = discord.utils.utcnow() + datetime.timedelta(hours=1)
            await message.author.timeout(timeout, reason=f"[AIGIS] {category}: {reason}")
        except Exception:
            pass

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot: return
        if hasattr(self.bot, 'whitelist') and message.author.id in self.bot.whitelist: return

        # 1. CEK TEKS (Local SQL Regex)
        text_result = self.scan_text_local(message.content)
        if text_result:
            parts = text_result.split("|")
            await self.execute_banhammer(message, parts[1], parts[2])
            return

        # 2. CEK GAMBAR (Cloud AI)
        if message.attachments and AI_AVAILABLE:
            valid_images = [a for a in message.attachments if a.content_type and a.content_type.startswith("image/")]
            if valid_images:
                tasks = [self.analyze_image(img) for img in valid_images]
                results = await asyncio.gather(*tasks)
                for res in results:
                    if res and res.startswith("BAHAYA"):
                        parts = res.split("|")
                        cat = parts[1] if len(parts) > 1 else "UNKNOWN"
                        rea = parts[2] if len(parts) > 2 else "Detected by Vision AI"
                        await self.execute_banhammer(message, cat, rea)
                        break

    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == 1045329677360824371)
    async def reload_sentinel(self, ctx):
        """Paksa Sentinel membaca ulang Database SQL"""
        await self.reload_rules_sql()
        count = len(self.regex_rules)
        await ctx.reply(f"✅ **Database Synced!** Sentinel sekarang menjaga server dengan **{count}** pola aktif dari MySQL.")

async def setup(bot):
    await bot.add_cog(Sentinel(bot))