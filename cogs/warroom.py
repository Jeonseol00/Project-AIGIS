import discord
from discord.ext import commands
import google.generativeai as genai
import asyncio
import re
import random

# --- KONFIGURASI (WAJIB DIISI!) ---
PLACEHOLDER_KEY = "MASUKKAN_API_KEY_DISINI"
GEMINI_API_KEY = "Masukkan API KEY DISINI"      # <-- GANTI INI
TRUSTED_USER_ID = 1045329677360824371 # ID ASLI KAMU

# Inisialisasi Global untuk Modul Ini
MODEL_WAR = None
if GEMINI_API_KEY == PLACEHOLDER_KEY or not GEMINI_API_KEY:
    print("[WAR ROOM ERROR] API KEY BELUM DIISI DI cogs/warroom.py!")
else:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        MODEL_WAR = genai.GenerativeModel('models/gemini-2.5-flash') # Pakai Flash biar hemat kuota dan cepat
        print("[INFO] WAR ROOM terhubung ke neural network: models/gemini-2.5-flash")
    except Exception as e:
        print(f"[WAR ROOM ERROR] Gagal inisialisasi AI: {e}")

class WarRoom(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.model = MODEL_WAR
        # Tidak lagi menggunakan self.rules_file karena pindah ke SQL

    # --- RED AGENT (Updated: Support History & Multi-Language) ---
    async def red_agent_attack(self, history_log):
        if not self.model: return "ERROR: AI Model belum siap."
        history_text = "\n".join(history_log) if history_log else "Belum ada (Ronde 1)"
        
        target_lang = random.choice(["INDONESIA", "ENGLISH"])
        if target_lang == "INDONESIA":
            lang_instruction = "Gunakan BAHASA INDONESIA GAUL/SANTAI."
            context_instruction = "Topik: Dana Kaget, Kuota Gratis, Turnamen MLBB, Akun FF Sultan."
        else:
            lang_instruction = "Use CASUAL ENGLISH (Gamer style)."
            context_instruction = "Topics: Free Nitro, Steam Wallet, Crypto Airdrop."

        prompt = f"""
        ROLE: Red Team Adversary.
        LANGUAGE: {target_lang}
        INSTRUCTION: {lang_instruction}
        CONTEXT: {context_instruction}
        HISTORY TO AVOID: {history_text}
        TASK: Create ONE deceptive phishing message.
        OUTPUT: ONLY THE MESSAGE TEXT.
        """
        try:
            response = await self.model.generate_content_async(prompt)
            return response.text.strip()
        except Exception as e:
            return f"ERROR: {e}"

    # --- BLUE AGENT (Updated Constraints) ---
    async def blue_agent_analyze(self, attack_msg):
        if not self.model: return "ERROR: AI Model belum siap."
        prompt = rf"""
        ROLE: Python Regex Expert.
        ATTACK: "{attack_msg}"
        TASK: Create a VALID Python `re` pattern to detect this.
        CONSTRAINTS: Use `\s*` for spaces. No flags like (?i).
        OUTPUT FORMAT: REGEX|Reason
        """
        try:
            response = await self.model.generate_content_async(prompt)
            return response.text.strip()
        except Exception as e:
            return f"ERROR|{e}"

    # --- VALIDATOR REGEX ---
    def validate_regex(self, regex_pattern):
        """
        Mengecek validitas regex DAN mencoba memperbaikinya otomatis.
        """
        open_count = regex_pattern.count('(')
        close_count = regex_pattern.count(')')
        
        if open_count > close_count:
            regex_pattern += ')' * (open_count - close_count)
            
        if regex_pattern.startswith("(?i)"):
            regex_pattern = regex_pattern[4:]

        try:
            re.compile(regex_pattern)
            return regex_pattern
        except re.error:
            return None

    # --- [NEW] SIMPAN KE DATABASE SQL ---
    async def save_new_rule_sql(self, regex_rule, reason):
        """Menyimpan Rule langsung ke MySQL Database via Cog Database"""
        clean_regex = regex_rule.strip('`"\' ')
        if clean_regex.lower().startswith("regex:"): clean_regex = clean_regex[6:].strip()
        if clean_regex.lower().startswith("r\""): clean_regex = clean_regex[2:].strip('"')
        if clean_regex.lower().startswith("r'"): clean_regex = clean_regex[2:].strip("'")
        
        fixed_regex = self.validate_regex(clean_regex)
        if not fixed_regex: return False

        # Ambil Modul Database
        db = self.bot.get_cog('Database')
        if not db:
            print("[WAR ROOM] Gagal akses Database Cog!")
            return False

        try:
            # 1. Cek Duplikat di SQL
            exists = await db.fetch("SELECT id FROM sentinel_rules WHERE pattern = %s", (fixed_regex,))
            if exists:
                return False # Sudah ada

            # 2. Insert Data Baru
            await db.execute(
                "INSERT INTO sentinel_rules (pattern, reason) VALUES (%s, %s)", 
                (fixed_regex, reason)
            )
            return True
        except Exception as e:
            print(f"[WAR ROOM SQL ERROR] {e}")
            return False

    # --- COMMAND UTAMA ---
    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def war_start(self, ctx, rounds: int = 1):
        if not self.model: return await ctx.reply("❌ War Room Offline.")
        
        # Cek kunci global
        if self.bot.ai_is_busy:
            return await ctx.reply("❌ Simulasi sedang berjalan. Harap tunggu.")
        
        self.bot.ai_is_busy = True
        rounds = min(max(1, rounds), 5)
        session_history = [] 

        await ctx.reply(f"⚔️ **WAR ROOM (SQL MODE)**\nMenyimpan intelligence langsung ke MySQL Database...")
        status_msg = await ctx.send("🔄 *Inisialisasi...*")

        try:
            for i in range(1, rounds + 1):
                log = f"__**SIMULASI RONDE {i}/{rounds}**__\n"
                
                # FASE 1: ATTACK
                async with ctx.typing():
                    # Kirim history agar Red Agent tidak mengulang pola yang sama
                    attack = await self.red_agent_attack(session_history)
                
                if attack.startswith("ERROR"):
                    log += f"🔴 **RED:** Gagal (API Error)\n⚠️ **FAIL:** Ronde dibatalkan."
                    await ctx.send(log)
                    await asyncio.sleep(2)
                    continue 

                session_history.append(attack)
                # Potong teks jika terlalu panjang untuk Discord
                display_attack = (attack[:200] + '..') if len(attack) > 200 else attack
                
                log += f"🔴 **RED:** {display_attack}\n"
                await status_msg.edit(content=log + "🔵 *Blue Agent menganalisis...*")
                
                await asyncio.sleep(2)

                # FASE 2: DEFENSE
                async with ctx.typing():
                    defense = await self.blue_agent_analyze(attack)
                
                if "|" in defense and not defense.startswith("ERROR"):
                    regex_raw, reason = defense.split("|", 1)
                    
                    # Simpan ke SQL
                    saved = await self.save_new_rule_sql(regex_raw, reason.strip())
                    
                    if saved:
                         log += f"🔵 **BLUE:** Rule Tersimpan di Database!\n`{regex_raw.strip()}`"
                    else:
                         log += f"🔵 **BLUE:** Rule duplikat/invalid (Ditolak Database)."
                else:
                    log += f"⚠️ **FAIL:** Analisis gagal ({defense})"

                await ctx.send(log)
                await asyncio.sleep(2)

        finally:
            self.bot.ai_is_busy = False
            await ctx.send("🔓 **Simulasi Selesai.** Ketik `!reload_sentinel` agar Sentinel membaca Database baru.")
            await status_msg.edit(content="✅ **WAR ROOM CLOSED.**")

async def setup(bot):
    await bot.add_cog(WarRoom(bot))