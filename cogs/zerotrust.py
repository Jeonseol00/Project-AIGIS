import discord
from discord.ext import commands
import asyncio

# --- KONFIGURASI ---
TRUSTED_USER_ID = 1045329677360824371  # GANTI DENGAN ID ASLI KAMU
IGNORE_BOTS = True                    # True = Abaikan bot lain yang jadi admin

class ZeroTrust(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.defcon_triggered = False

    # --- HELPER FUNCTIONS ---
    async def tindak_pelanggar(self, member, role, alasan):
        """Mencoba mencabut role admin ilegal"""
        try:
            print(f"[ZERO TRUST] Menindak {member.name} yang memegang role {role.name}...")
            await member.remove_roles(role, reason=alasan)
            return True
        except discord.Forbidden:
            print(f"[GAGAL] Bot kalah pangkat dari {member.name}!")
            return False

    async def execute_defcon_1(self, guild, reason):
        """PROTOKOL BUMI HANGUS: Mengunci total server"""
        if self.defcon_triggered: return
        self.defcon_triggered = True
        print(f"☢️ [DEFCON 1] MELAKUKAN LOCKDOWN DI {guild.name}!")

        # 1. Ubah Nama Server
        try: await guild.edit(name=f"⚠️ LOCKDOWN BY {self.bot.user.name} ⚠️")
        except: pass

        # 2. Hapus Undangan
        try:
            for invite in await guild.invites():
                await invite.delete()
        except: pass

        # 3. Lockdown Semua Channel
        for channel in guild.channels:
            try:
                if isinstance(channel, discord.TextChannel):
                    await channel.set_permissions(guild.default_role, send_messages=False, reason=f"DEFCON 1: {reason}")
                elif isinstance(channel, discord.VoiceChannel):
                    await channel.set_permissions(guild.default_role, connect=False, reason=f"DEFCON 1: {reason}")
                await asyncio.sleep(0.1)
            except:
                continue

        # 4. Lapor Owner
        try:
            owner = await self.bot.fetch_user(TRUSTED_USER_ID)
            await owner.send(f"☢️ **DEFCON 1 DIAKTIFKAN DI {guild.name}!**\nAlasan: {reason}\nServer telah dikunci total.")
        except: pass

    # --- EVENT LISTENERS ---
    @commands.Cog.listener()
    async def on_ready(self):
        print('[INFO] Zero Trust aktif. Memulai RAZIA STARTUP...')
        for guild in self.bot.guilds:
            for member in guild.members:
                # --- PERUBAHAN DI SINI ---
                if member.id in self.bot.whitelist or member.id == self.bot.user.id: continue
                if IGNORE_BOTS and member.bot: continue

                for role in member.roles:
                    if role.permissions.administrator:
                        print(f"⚠️ [SCAN] DITEMUKAN: {member.name} punya role admin '{role.name}'!")
                        # Tindak saat startup, tapi jangan aktifkan DEFCON 1 otomatis agar tidak crash loop
                        await self.tindak_pelanggar(member, role, "Startup Scan Violation")

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        # --- PERUBAHAN DI SINI ---
        if after.id in self.bot.whitelist or (IGNORE_BOTS and after.bot): return
        # Cek apakah dia Owner Server asli (kebal)
        if after.id == after.guild.owner_id: return

        new_roles = [r for r in after.roles if r not in before.roles]
        for role in new_roles:
            if role.permissions.administrator:
                # Coba cabut baik-baik dulu
                berhasil = await self.tindak_pelanggar(after, role, "Real-time Zero Trust")
                if not berhasil:
                    # Jika gagal cabut (kalah pangkat), AKTIFKAN DEFCON 1
                    await self.execute_defcon_1(after.guild, reason=f"Gagal menindak {after.name}")

    # --- MANUAL COMMANDS ---
    # (Perintah ini TETAP menggunakan TRUSTED_USER_ID sesuai catatan)
    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def defcon1(self, ctx):
        """[MANUAL] Tombol Panik: Kunci server sekarang juga."""
        await ctx.message.delete()
        confirm = await ctx.send("⚠️ **KONFIRMASI DEFCON 1** ⚠️\nKetik `ya` dalam 10 detik untuk mengunci server.")
        
        def check(m): return m.author.id == TRUSTED_USER_ID and m.content.lower() == 'ya' and m.channel.id == ctx.channel.id
        try: await self.bot.wait_for('message', check=check, timeout=10.0)
        except asyncio.TimeoutError: return await confirm.edit(content="❌ Dibatalkan.")

        await ctx.send("☢️ **DEFCON 1 MANUAL DILUNCURKAN.**")
        await self.execute_defcon_1(ctx.guild, reason=f"Manual Override oleh {ctx.author.name}")

    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def defcon_off(self, ctx):
        """[MANUAL] Pemulihan: Membuka kembali server yang terkunci."""
        await ctx.reply("🔄 **MEMULAI PEMULIHIRAN SERVER...**")
        self.defcon_triggered = False # Reset status agar bisa dipicu lagi nanti
        
        for channel in ctx.guild.channels:
            try:
                # Kembalikan izin @everyone ke netral (None)
                if isinstance(channel, discord.TextChannel):
                    await channel.set_permissions(ctx.guild.default_role, send_messages=None, reason="DEFCON OFF")
                elif isinstance(channel, discord.VoiceChannel):
                    await channel.set_permissions(ctx.guild.default_role, connect=None, reason="DEFCON OFF")
                await asyncio.sleep(0.1)
            except: continue

        try: await ctx.guild.edit(name="Server Telah Pulih", reason="DEFCON OFF")
        except: pass

        await ctx.send("✅ **DEFCON DINONAKTIFKAN.** Server terbuka kembali.")

async def setup(bot):
    await bot.add_cog(ZeroTrust(bot))