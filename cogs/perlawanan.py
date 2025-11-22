import discord
from discord.ext import commands
import asyncio

TRUSTED_USER_ID = 1045329677360824371  # ID INI DIPERTAHANKAN DARI KODE ANDA
IGNORE_BOTS = True

class Perlawanan(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.target_operasi = set()
        self.sedang_isolasi = set() # Agar tidak spamming isolasi ke orang yang sama

    # --- FUNGSI CEK ADMIN (DARI INSTRUKSI BARU) ---
    def cek_admin_ilegal(self, member):
        # --- PERUBAHAN DI SINI ---
        if member.id in self.bot.whitelist: return False
        if IGNORE_BOTS and member.bot: return False
        if (member.guild_permissions.administrator or member.guild_permissions.manage_guild or member.guild_permissions.manage_channels) and member.id != member.guild.owner_id:
             return True
        return False

    # --- FUNGSI UTAMA ISOLASI (DARI INSTRUKSI BARU) ---
    async def isolasi_target(self, member, reason="Resistance: Shadow Ban"):
        if member.id in self.sedang_isolasi: return False
        self.sedang_isolasi.add(member.id)
        
        count = 0
        for channel in member.guild.channels:
            try:
                # KUNCI UTAMA: Cabut izin View Channel & Send Messages spesifik untuk orang ini
                await channel.set_permissions(member, view_channel=False, send_messages=False, connect=False, reason=reason)
                count += 1
                await asyncio.sleep(0.1)
            except:
                continue
        
        self.sedang_isolasi.discard(member.id) # Selesai isolasi, hapus dari daftar sedang proses
        return count

    # --- COMMAND BARU: ISOLASI MANUAL (DARI INSTRUKSI BARU) ---
    @commands.command(aliases=['shadowban', 'butakan'])
    # (Perintah ini TETAP menggunakan TRUSTED_USER_ID sesuai catatan)
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def isolasi(self, ctx, member: discord.Member):
        """
        SHADOW BAN MANUAL: Membuat target buta & bisu di hampir semua channel.
        Format: !isolasi @user
        """
        # (Logika internal ini juga TETAP untuk mencegah isolasi owner)
        if member.id == TRUSTED_USER_ID or member.id == ctx.guild.owner_id:
            await ctx.reply("❌ Kamu tidak bisa mengisolasi Tuan Pemilik!")
            return

        await ctx.reply(f"🕵️‍♂️ Memulai operasi Shadow Ban terhadap **{member.name}**... Mohon tunggu.")
        
        # Jalankan isolasi
        jumlah_channel = await self.isolasi_target(member, reason=f"Manual Shadow Ban oleh {ctx.author.name}")
        
        # Tambahkan ke daftar target agar kena efek 'The Silencer' juga (pesan dihapus otomatis jika bocor)
        self.target_operasi.add(member.id)
        
        await ctx.reply(f"✅ **TARGET DILUMPUHKAN.** {member.name} telah diblokir dari {jumlah_channel} channel.")

    # --- COMMAND BARU: BEBASKAN TARGET (DARI INSTRUKSI BARU) ---
    @commands.command(aliases=['unshadowban', 'bebaskan'])
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def pulihkan(self, ctx, member: discord.Member):
        """
        Membatalkan efek Shadow Ban secara manual.
        """
        await ctx.reply(f"🔄 Memulihkan akses **{member.name}**...")
        
        count = 0
        for channel in ctx.guild.channels:
            try:
                # Hapus override izin yang kita buat tadi (kembali ke default)
                await channel.set_permissions(member, overwrite=None, reason="Pemulihan Manual")
                count += 1
                await asyncio.sleep(0.1)
            except:
                continue
        
        if member.id in self.target_operasi:
            self.target_operasi.remove(member.id)
            
        await ctx.reply(f"✅ **TARGET DIPULIHKAN.** Akses {member.name} dikembalikan di {count} channel.")

    # --- EVENT LISTENERS (DIPERTAHANKAN DARI KODE ANDA) ---
    @commands.Cog.listener()
    async def on_ready(self):
        print('[INFO] Resistance Mode aktif. Memindai target operasi...')
        for guild in self.bot.guilds:
            # Pastikan bot punya intent members yang aktif untuk scan ini
            for member in guild.members:
                if self.cek_admin_ilegal(member):
                    self.target_operasi.add(member.id)
                    print(f"[TARGET] {member.name} masuk daftar target perlawanan saat startup.")
                    # Langsung jalankan isolasi saat startup jika menemukan target
                    # Ini akan memanggil 'isolasi_target' versi baru dengan 'reason' default
                    asyncio.create_task(self.isolasi_target(member))

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        # Jika terdeteksi jadi admin ilegal
        if self.cek_admin_ilegal(after):
            if after.id not in self.target_operasi:
                print(f"[ALERT] Target baru terdeteksi: {after.name}")
            self.target_operasi.add(after.id)
            # JALANKAN PROTOKOL ISOLASI
            # Ini akan memanggil 'isolasi_target' versi baru dengan 'reason' default
            asyncio.create_task(self.isolasi_target(after))
            
        elif after.id in self.target_operasi and not self.cek_admin_ilegal(after):
            # Jika target sudah tobat (role dicabut), hapus dari daftar target
            self.target_operasi.remove(after.id)
            if after.id in self.sedang_isolasi: 
                self.sedang_isolasi.remove(after.id)
            print(f"[INFO] {after.name} tidak lagi menjadi target.")
            # OPSIONAL: Anda bisa menambahkan fungsi untuk mengembalikan izin channel di sini jika mau.

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.id == self.bot.user.id: return

        if message.author.id in self.target_operasi:
            # --- SERANGAN 1: THE SILENCER (Hapus Pesan) ---
            try:
                await message.delete()
            except discord.Forbidden:
                pass 

            # --- SERANGAN 2: PUBLIC SHAMING + LAPOR TUAN ---
            try:
                # (Notifikasi ini TETAP ke TRUSTED_USER_ID)
                msg = await message.channel.send(
                    f"🚨 **SECURITY ALERT!**\n"
                    f"Admin ilegal {message.author.mention} mencoba berbicara!\n"
                    f"Tindakan dilaporkan ke Tuan <@{TRUSTED_USER_ID}>."
                )
                await msg.delete(delay=5.0)
            except:
                pass

async def setup(bot):
    await bot.add_cog(Perlawanan(bot))