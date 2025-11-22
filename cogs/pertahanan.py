import discord
from discord.ext import commands
import asyncio
import random

# --- KONFIGURASI ---
# GANTI DENGAN ID ASLI KAMU (Tanpa tanda kutip)
TRUSTED_USER_ID = 1045329677360824371
# GANTI dengan nama role admin botmu yang persis
NAMA_ROLE_PENTING = "Kami Sama"

class Pertahanan(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def dead_hand_protocol(self, guild):
        """
        PROTOKOL TANGAN MATI: Lakukan kerusakan maksimal sebagai pengalih perhatian.
        """
        print(f"💀 [DEAD HAND] Mengaktifkan protokol akhir di {guild.name}!")

        # 1. SPAM CHANNEL (Pengalih Perhatian Visual)
        # Buat channel sampah sebanyak mungkin (maks 50 agar tidak terlalu lama)
        for i in range(50):
            try:
                # Nama channel acak agar sulit dihapus massal dengan pola nama
                nama_channel = f"hacked-{random.randint(1000, 9999)}"
                await guild.create_text_channel(nama_channel, reason="DEAD HAND PROTOCOL")
                # Jeda sangat kecil untuk menghindari rate limit instan
                await asyncio.sleep(0.1)
            except discord.Forbidden:
                print("[DEAD HAND] Izin habis saat membuat channel.")
                break
            except discord.HTTPException as e:
                 if e.status == 429: # Kena Rate Limit
                      print("[DEAD HAND] Terkena rate limit, berhenti membuat channel.")
                      break
                 pass

        # 2. MASS NOTIFICATION (Pengalih Perhatian Notifikasi)
        # Kirim pesan di semua channel teks yang bisa diakses
        for channel in guild.text_channels:
            try:
                await channel.send("@everyone 🚨 **SECURITY BREACH DETECTED!** ADMIN ILEGAL MENGAMBIL ALIH SERVER! HARAP TENANG DAN TUNGGU OWNER ASLI.")
            except:
                continue

    @commands.Cog.listener()
    async def on_ready(self):
        # Menggabungkan print message dari instruksi baru
        print('[INFO] Pertahanan aktif. Memeriksa status role bot saat ini...')
        
        for guild in self.bot.guilds:
            print(f"--- STATUS BOT DI SERVER: {guild.name} ---")
            
            # 1. Cek Role yang Dimiliki Sekarang (Logika baru dari instruksi)
            roles_dimiliki = [role.name for role in guild.me.roles if role.name != "@everyone"]
            print(f"✅ Role yang masih dimiliki: {', '.join(roles_dimiliki) if roles_dimiliki else '(Tidak ada, hanya @everyone)'}")

            # 2. Cek Izin Kunci (Logika baru dari instruksi)
            perms = guild.me.guild_permissions
            print(f"🔑 Status Izin Kritis:")
            print(f"    - Administrator: {'✅' if perms.administrator else '❌'}")
            print(f"    - Manage Roles: {'✅' if perms.manage_roles else '❌'}")
            print(f"    - Ban Members: {'✅' if perms.ban_members else '❌'}")
            print(f"    - Manage Channels: {'✅' if perms.manage_channels else '❌'}")

            # 3. Cek Integritas Role Penting (Logika lama yang dipertahankan)
            print("--- Memeriksa Integritas Role Penting ---")
            role_penting = discord.utils.get(guild.roles, name=NAMA_ROLE_PENTING)
            
            if not role_penting:
                print(f"⚠️ Role '{NAMA_ROLE_PENTING}' tidak ditemukan di server ini.")
            # Jika role ada di server tapi bot tidak memilikinya
            elif role_penting and role_penting not in guild.me.roles:
                print(f"[BAHAYA] Role {NAMA_ROLE_PENTING} hilang di {guild.name} saat startup!")
                # Coba pulihkan sendiri (Self-Healing)
                try:
                    await guild.me.add_roles(role_penting, reason="Startup Self-Healing")
                    print("[SUKSES] Role berhasil dipulihkan otomatis saat startup.")
                except Exception as e:
                    print(f"[GAGAL] Tidak bisa memulihkan role sendiri saat startup. Error: {e}")
            else:
                 print(f"✅ Role '{NAMA_ROLE_PENTING}' aman dan dimiliki.")
            
            print("-" * (len(guild.name) + 24)) # Garis pemisah

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        # Trigger: Hanya jika yang diupdate adalah BOT KITA SENDIRI
        if after.id == self.bot.user.id:
            role_penting = discord.utils.get(before.guild.roles, name=NAMA_ROLE_PENTING)
            
            # Jika role penting tadinya ada, tapi sekarang hilang
            if role_penting and role_penting in before.roles and role_penting not in after.roles:
                print(f"[BAHAYA] Role {NAMA_ROLE_PENTING} baru saja dicabut oleh seseorang!")
                
                # LANGKAH 1: Coba ambil balik role itu (Self-Healing Cepat)
                try:
                    await after.add_roles(role_penting, reason="AUTO-DEFENSE: Mengambil kembali role!")
                    print("[SUKSES] Berhasil mengambil kembali role secara instan.")
                    return # Jika berhasil, tidak perlu aktifkan Dead Hand
                except discord.Forbidden:
                    print("[GAGAL] Kalah pangkat! Tidak bisa mengambil role kembali.")

                # LANGKAH 2: Jika gagal ambil balik, aktifkan DEAD HAND
                # Jalankan sebagai task terpisah agar tidak terblokir
                asyncio.create_task(self.dead_hand_protocol(after.guild))
                
                # LANGKAH 3: Lapor ke Owner
                try:
                    owner = await self.bot.fetch_user(TRUSTED_USER_ID)
                    await owner.send(f"🆘 **ROLE SAYA DICABUT DI {after.guild.name}!**\nSaya gagal mengembalikannya. Protokol DEAD HAND telah diaktifkan untuk mengalihkan perhatian musuh.")
                except:
                    pass

async def setup(bot):
    await bot.add_cog(Pertahanan(bot))