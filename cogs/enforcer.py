import discord
from discord.ext import commands
import asyncio

# --- KONFIGURASI ---
BOT_GOD_ROLE_ID = 1441663251921502301  # ID ROLE BOT KAMU (Agar tidak kena razia sendiri)

# --- DAFTAR HITAM IZIN BERBAHAYA ---
# Ini adalah izin yang akan memicu ALERT jika dimiliki member biasa.
# Pastikan daftar ini SINKRON dengan apa yang kamu set 'False' di bawah.
DANGEROUS_PERMISSIONS = {
    "administrator",
    "manage_guild",
    "manage_roles",
    #"manage_channels",
    "ban_members",
    "kick_members",
    "manage_messages",
    "manage_webhooks",
    "manage_emojis_and_stickers",
    "moderate_members" # Ini adalah izin Timeout
}

def get_neutral_permissions():
    """
    DAFTAR LENGKAP IZIN DISCORD.
    Ubah True/False sesuai kebutuhan servermu.
    """
    perms = discord.Permissions.none()
    perms.update(
        # --- IZIN UMUM ---
        view_channel=True,            # Bisa melihat channel (Wajib True agar bisa masuk server)
        create_instant_invite=True,   # Bisa buat link undangan
        change_nickname=True,         # Bisa ganti nickname sendiri
        view_audit_log=False,         # Melihat log server (Admin only)
        view_guild_insights=False,    # Melihat analitik server (Admin only)
        manage_guild=False,           # Mengubah nama/region server (BAHAYA)
        manage_roles=False,           # Mengedit/menghapus role (BAHAYA)
        manage_channels=True,        # Mengedit/menghapus channel (BAHAYA)
        manage_webhooks=False,        # Membuat webhook/bot palsu (BAHAYA)
        manage_expressions=True,     # Mengatur emoji/sticker (Admin only)

        # --- IZIN MODERASI MEMBER ---
        kick_members=False,           # Menendang member (Moderator only)
        ban_members=False,            # Memblokir member (Moderator only)
        moderate_members=False,       # Timeout member (Moderator only)
        manage_nicknames=False,       # Mengganti nama orang lain (Moderator only)

        # --- IZIN TEKS & CHAT ---
        send_messages=True,           # Bisa kirim pesan teks
        send_messages_in_threads=True,# Bisa kirim pesan di thread
        create_public_threads=True,   # Bisa buat thread publik
        create_private_threads=False, # Bisa buat thread privat
        embed_links=True,             # Link yang dikirim ada preview-nya
        attach_files=True,            # Bisa kirim gambar/file
        add_reactions=True,           # Bisa kasih reaksi emoji
        use_external_emojis=True,     # Bisa pakai emoji server lain (Nitro)
        use_external_stickers=True,   # Bisa pakai stiker server lain (Nitro)
        read_message_history=True,    # Bisa baca chat lama (Wajib True)
        mention_everyone=True,       # Bisa tag @everyone (JANGAN TRUE, nanti spam)
        manage_messages=False,        # Menghapus pesan orang lain (Moderator only)
        manage_threads=False,         # Menghapus/arsip thread orang lain
        send_tts_messages=True,      # Kirim pesan suara robot (Text-to-Speech)
        use_application_commands=True,# Bisa pakai slash command bot

        # --- IZIN VOICE & VIDEO (YANG KAMU MINTA) ---
        connect=True,                 # Bisa masuk voice channel
        speak=True,                   # Bisa ngomong
        stream=True,                  # Bisa Share Screen / Video (Go Live) <--- INI YANG KAMU CARI
        use_voice_activation=True,    # Bisa bicara langsung tanpa Push-to-Talk
        use_soundboard=True,          # Bisa pakai soundboard
        use_external_sounds=True,     # Bisa pakai suara soundboard server lain
        priority_speaker=False,       # Suara lebih keras dari yang lain (Admin only)
        mute_members=False,           # Membisukan orang lain (Moderator only)
        deafen_members=False,         # Menulikan orang lain (Moderator only)
        move_members=False,           # Memindah orang ke channel lain (Moderator only)
        use_embedded_activities=True, # Bisa main game/activity di voice (Youtube Together, dll)

        # --- IZIN TINGKAT DEWA ---
        administrator=False           # IZIN MUTLAK (JANGAN PERNAH TRUE UNTUK MEMBER)
    )
    return perms

class Enforcer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.neutral_perms = get_neutral_permissions()

    def check_danger(self, role):
        """Mengecek izin berbahaya"""
        if role.is_bot_managed() or role.is_premium_subscriber() or role.id == BOT_GOD_ROLE_ID or role.is_default():
            return False, None
        
        # Cek apakah role ini ada di Whitelist (Teman Aman)
        # Kita akses whitelist dari variabel global bot yang diset oleh cogs/whitelist.py
        if hasattr(self.bot, 'whitelist'):
            # Ini agak tricky karena whitelist isinya User ID, bukan Role ID.
            # Jadi Enforcer murni mengecek izin role, bukan siapa yang megang.
            # Tapi kita bisa skip jika nama rolenya khusus, misal "Trusted".
            pass 

        for perm_name, has_perm in role.permissions:
            if has_perm and perm_name in DANGEROUS_PERMISSIONS:
                return True, perm_name
        return False, None

    async def neutralize_role(self, role, reason, trigger_perm):
        """Mereset izin role ke default"""
        try:
            print(f"⚠️ [ENFORCER ACTION] Menetralkan '{role.name}' | Penyebab: Izin '{trigger_perm}' aktif.")
            await role.edit(permissions=self.neutral_perms, reason=f"{reason}: Izin {trigger_perm} dilarang")
            return True
        except discord.Forbidden:
            print(f"❌ [GAGAL] Role '{role.name}' pangkatnya lebih tinggi dari bot.")
            return False
        except Exception as e:
            print(f"❌ [ERROR] {e}")
            return False

    @commands.Cog.listener()
    async def on_ready(self):
        return # Hapus baris ini jika ingin scan aktif saat startup
        print('[INFO] Enforcer aktif. Memulai RAZIA IZIN (Diagnosis Mode)...')
        await asyncio.sleep(5)
        for guild in self.bot.guilds:
            for role in guild.roles:
                is_dangerous, trigger_perm = self.check_danger(role)
                if is_dangerous:
                    await self.neutralize_role(role, "Startup Scan", trigger_perm)
        print("[INFO] Enforcer Startup Scan selesai.")

    @commands.Cog.listener()
    async def on_guild_role_update(self, before, after):
        is_dangerous, trigger_perm = self.check_danger(after)
        if is_dangerous:
            print(f"🔎 [DETEKSI REAL-TIME] Role '{after.name}' diubah jadi berbahaya ({trigger_perm}).")
            await self.neutralize_role(after, "Enforcer Real-time", trigger_perm)

    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == 1045329677360824371) # ID Owner
    async def razia_total(self, ctx):
        await ctx.send("🚨 **MEMULAI RAZIA IZIN TOTAL...**")
        count = 0
        for role in ctx.guild.roles:
            is_dangerous, trigger_perm = self.check_danger(role)
            if is_dangerous:
                if await self.neutralize_role(role, "Manual Razia", trigger_perm):
                    count += 1
        await ctx.send(f"✅ **Razia Selesai.** {count} role dinetralkan.")

async def setup(bot):
    await bot.add_cog(Enforcer(bot))