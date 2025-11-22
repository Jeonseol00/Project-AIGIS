import discord
from discord.ext import commands
import aiomysql
import logging

# --- KONFIGURASI DATABASE ---
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'aigis_admin',
    'password': 'fikriandkarina', 
    'db': 'aigis_db',
    'autocommit': True
}

class Database(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.pool = None 

    async def cog_load(self):
        try:
            print("[MYSQL] Menghubungkan ke Database Server...")
            self.pool = await aiomysql.create_pool(**DB_CONFIG)
            print("[MYSQL] ✅ KONEKSI BERHASIL! (Connection Pool Ready)")
            await self.setup_tables()
            self.bot.db = self
        except Exception as e:
            print(f"[MYSQL] ❌ Gagal terhubung: {e}")

    async def cog_unload(self):
        if self.pool:
            self.pool.close()
            await self.pool.wait_closed()
            print("[MYSQL] Koneksi database ditutup.")

    async def setup_tables(self):
        queries = [
            """
            CREATE TABLE IF NOT EXISTS sentinel_rules (
                id INT AUTO_INCREMENT PRIMARY KEY,
                pattern TEXT NOT NULL,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS whitelist (
                user_id BIGINT PRIMARY KEY,
                added_by BIGINT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS attack_logs (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id BIGINT,
                username VARCHAR(100),
                attack_type VARCHAR(50),
                content TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
        ]
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                for query in queries:
                    await cur.execute(query)
        print("[MYSQL] Skema Tabel siap/terupdate.")

    # --- API INTERNAL ---
    async def execute(self, query, params=None):
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params or ())
                return cur.lastrowid

    async def fetch(self, query, params=None):
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params or ())
                return await cur.fetchone()

    async def fetch_all(self, query, params=None):
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params or ())
                return await cur.fetchall()

    # --- [BARU] COMMAND SEEDING DATABASE ---
    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == 1045329677360824371) # Ganti ID Owner
    async def db_seed(self, ctx):
        """[HANYA SEKALI] Mengisi database kosong dengan aturan dasar"""
        
        # Daftar Regex Dasar (Starter Pack)
        starter_rules = [
            (r"nitro\s*gratis", "Basic Nitro Scam"),
            (r"free\s*nitro", "English Nitro Scam"),
            (r"steam\s*wallet", "Steam Phishing"),
            (r"discord\.gift\/", "Fake Gift Link"),
            (r"verify\s*account", "Fake Verification"),
            (r"dana\s*kaget", "Dana Kaget Palsu")
        ]
        
        count = 0
        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                for pattern, reason in starter_rules:
                    # Cek duplikat dulu
                    await cur.execute("SELECT id FROM sentinel_rules WHERE pattern = %s", (pattern,))
                    if await cur.fetchone():
                        continue # Skip kalau sudah ada
                    
                    # Masukkan
                    await cur.execute("INSERT INTO sentinel_rules (pattern, reason) VALUES (%s, %s)", (pattern, reason))
                    count += 1
        
        await ctx.reply(f"✅ **Database Seeding Selesai!**\nBerhasil menambahkan {count} aturan dasar ke MySQL.\nSekarang jalankan `!reload_sentinel` agar aktif.")

async def setup(bot):
    await bot.add_cog(Database(bot))