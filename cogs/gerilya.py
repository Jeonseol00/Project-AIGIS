import discord
from discord.ext import commands
import asyncio

# --- KONFIGURASI ---
TRUSTED_USER_ID = 1045329677360824371  # GANTI DENGAN ID ASLI KAMU
NAMA_SERVER_ASLI = "Titiw Server"                # Masukkan nama asli servermu

class Gerilya(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # --- 1. ANTI-VANDALISME SERVER (Real-time) ---
    @commands.Cog.listener()
    async def on_guild_update(self, before, after):
        # Jika nama server berubah dan BUKAN bot yang mengubahnya
        if before.name == NAMA_SERVER_ASLI and after.name != NAMA_SERVER_ASLI:
            # Cek audit log siapa pelakunya
            async for entry in after.audit_logs(limit=1, action=discord.AuditLogAction.guild_update):
                if entry.user.id == TRUSTED_USER_ID or entry.user.id == self.bot.user.id:
                    return # Aman jika owner atau bot sendiri yang ubah

            print(f"[GERILYA REAL-TIME] Nama server diubah ilegal menjadi '{after.name}'! Mengembalikan...")
            try:
                await after.edit(name=NAMA_SERVER_ASLI, reason="Anti-Vandalisme Gerilya")
                print("[SUKSES] Nama server dikembalikan.")
            except discord.Forbidden:
                print("[GAGAL] Bot kalah pangkat, tidak bisa mengembalikan nama server.")

    # --- 2. ANTI-HAPUS CHANNEL (CHANNEL GUARDIAN) ---
    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        # Cek audit log untuk melihat siapa yang menghapus
        async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete):
             if entry.user.id == TRUSTED_USER_ID:
                 return # Aman jika owner yang hapus

        print(f"[GERILYA] Channel '{channel.name}' dihapus ilegal! Membuat ulang...")
        
        try:
            # Buat ulang channel dengan nama dan tipe yang sama
            new_channel = await channel.clone(reason="Anti-Vandalisme: Channel Guardian")
            # Opsional: Kirim pesan di channel baru
            if isinstance(new_channel, discord.TextChannel):
                await new_channel.send(f"🛡️ **Channel dipulihkan otomatis.** Channel ini tadi dihapus secara ilegal.")
        except discord.Forbidden:
             print("[GAGAL] Bot tidak punya izin 'Manage Channels' atau kalah pangkat.")

    # --- 3. EVENT SAAT STARTUP (Backdoor & Cek Nama) ---
    @commands.Cog.listener()
    async def on_ready(self):
        print('[INFO] Gerilya aktif. Memeriksa integritas server...')
        await asyncio.sleep(1) # Tunggu sebentar agar cache termuat

        for guild in self.bot.guilds:
            # --- A. AUTO-BACKDOOR (Pintu Darurat) ---
            try:
                # Cari channel pertama yang bisa dibuat invite
                for channel in guild.text_channels:
                    invites = await channel.invites()
                    # Cek apakah sudah pernah buat invite backdoor (max_age=0 artinya permanen)
                    if not any(inv.max_age == 0 and inv.max_uses == 0 for inv in invites):
                         invite = await channel.create_invite(max_age=0, max_uses=0, reason="Backdoor Darurat Owner")
                         owner = await self.bot.fetch_user(TRUSTED_USER_ID)
                         if owner:
                            await owner.send(f"🔑 **Kunci Darurat Server {guild.name}:** {invite.url}\n(Simpan link ini! Jika bot ditendang, gunakan untuk masuk lagi)")
                         print(f"[GERILYA] Backdoor diamankan untuk {guild.name}")
                         break
            except Exception as e:
                # print(f"[INFO] Gagal buat backdoor di {guild.name}: {e}")
                pass

            # --- B. CEK NAMA SERVER (Startup Scan) ---
            if guild.name != NAMA_SERVER_ASLI:
                print(f"[GERILYA STARTUP] Nama server '{guild.name}' salah! Mengembalikan ke '{NAMA_SERVER_ASLI}'...")
                try:
                    await guild.edit(name=NAMA_SERVER_ASLI, reason="Gerilya Startup Restore")
                    print("[SUKSES] Nama server dipulihkan saat startup.")
                except discord.Forbidden:
                    print("[GAGAL] Tidak bisa mengembalikan nama server saat startup (Izin kurang).")
                except Exception as e:
                    print(f"[ERROR] Gagal restore nama server: {e}")

async def setup(bot):
    await bot.add_cog(Gerilya(bot))