import discord
import asyncio
import os
import sys
import shutil
from discord.ext import commands

# --- KONFIGURASI UTAMA ---
# Ganti dengan Token & ID aslimu
TOKEN = 'TOKEN_RAHASIA_ANDA_DISINI' 
TRUSTED_USER_ID = id 

# --- SETUP INTENTS (IZIN BOT) ---
intents = discord.Intents.all()
intents.members = True
intents.message_content = True
intents.presences = True

# Inisialisasi Bot
bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# --- SHARED MEMORY (GLOBAL STATE) ---
bot.ai_is_busy = False          
bot.start_time = None           
bot.whitelist = set()           

# --- FUNGSI AUTO-RAPI (SUPAYA KAMU GAK RIBET) ---
def organize_files():
    """Otomatis memindahkan file JSON yang berserakan ke folder data/"""
    print("\n[SYSTEM] Mengecek struktur file...")
    
    # Pastikan folder data ada
    if not os.path.exists("data"):
        os.makedirs("data")
        print("📁 [FIX] Folder 'data/' dibuat.")

    # Daftar file yang harusnya ada di dalam folder data
    files_to_move = [
        "backdoor_data.json", 
        "target_dossier.json", 
        "whitelist.json", 
        "sentinel_rules.json"
    ]

    # Pindahkan file database utama
    for filename in files_to_move:
        if os.path.exists(filename):
            try:
                shutil.move(filename, os.path.join("data", filename))
                print(f"📦 [MOVE] {filename} dipindahkan ke folder data/.")
            except Exception as e:
                print(f"⚠️ [SKIP] Gagal memindahkan {filename}: {e}")

    # Pindahkan file backup Lazarus (yang namanya lazarus_backup_*.json)
    for filename in os.listdir('.'):
        if filename.startswith("lazarus_backup_") and filename.endswith(".json"):
            try:
                shutil.move(filename, os.path.join("data", filename))
                print(f"🧹 [CLEAN] Backup lama {filename} dipindahkan ke data/.")
            except: pass

# --- FUNGSI SYSTEM CHECK ---
def system_check():
    if not os.path.exists("cogs"):
        print("❌ [FATAL] Folder 'cogs/' tidak ditemukan! Pastikan kamu di folder SUPERMODBOT.")
        sys.exit(1)
    organize_files() # Jalankan pembersihan

# --- FUNGSI LOAD COGS ---
async def load_extensions():
    print("\n[INIT] Memuat Modul Keamanan AIGIS...")
    print("="*40)
    
    loaded = 0
    
    # Scan isi folder 'cogs'
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py') and filename != "__init__.py":
            cog_name = filename[:-3] 
            try:
                await bot.load_extension(f'cogs.{cog_name}')
                print(f"✅ [LOADED] {cog_name.ljust(15)} | Siap.")
                loaded += 1
            except Exception as e:
                print(f"❌ [ERROR]  {cog_name.ljust(15)} | {e}")
    
    print("="*40)
    print(f"[STATUS] {loaded} Modul Aktif.\n")

# --- EVENT STARTUP ---
@bot.event
async def on_ready():
    import datetime
    bot.start_time = datetime.datetime.now()
    
    print(f"╔{'═'*40}╗")
    print(f"║   PROJECT AIGIS (SUPERMODBOT)          ║")
    print(f"╠{'═'*40}╣")
    print(f"║ 🤖 Bot Name  : {bot.user.name}")
    print(f"║ 🆔 Bot ID    : {bot.user.id}")
    print(f"║ 🌐 Servers   : {len(bot.guilds)}")
    print(f"║ 🛡️  Mode      : ACTIVE DEFENSE         ║")
    print(f"╚{'═'*40}╝")
    
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching, 
            name="Threats via 5G Network"
        )
    )

# --- MAIN EXECUTION ---
async def main():
    system_check()
    async with bot:
        await load_extensions()
        try:
            await bot.start(TOKEN)
        except discord.LoginFailure:
            print("❌ [LOGIN GAGAL] Token bot salah/kadaluarsa.")

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 [SHUTDOWN] Bot dimatikan manual.")