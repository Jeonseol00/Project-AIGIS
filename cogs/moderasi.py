import discord
from discord.ext import commands
import datetime # <-- DITAMBAHKAN SESUAI INSTRUKSI

# --- KONFIGURASI LOKAL ---
KATA_KOTOR = ["kacung", "Kacung", "spam"]
# Kita perlu definisi ulang fungsi cek ID di sini atau impor dari file lain.
# Agar simpel, kita tulis ulang sedikit berbeda untuk Cog.
TRUSTED_USER_ID = 1045329677360824371 # GANTI DENGAN ID ASLI KAMU

def is_owner_only():
    async def predicate(ctx):
        return ctx.author.id == TRUSTED_USER_ID
    return commands.check(predicate)

class Moderasi(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # --- EVENT LISTENER DI DALAM COG ---
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot: return
        for kata in KATA_KOTOR:
            if kata in message.content.lower():
                await message.delete()
                await message.channel.send(f"{message.author.mention}, Mulut Mu!", delete_after=5.0)
                return

    # --- COMMANDS LAMA (TETAP ADA) ---
    @commands.command()
    @is_owner_only()
    async def kick(self, ctx, member: discord.Member, *, reason=None):
        await member.kick(reason=reason)
        await ctx.send(f'🦵 **{member.name}** ditendang oleh Tuan Pemilik!')

    @commands.command()
    @is_owner_only()
    async def ban(self, ctx, member: discord.Member, *, reason=None):
        await member.ban(reason=reason)
        await ctx.send(f'🔨 **{member.name}** dibanned oleh Tuan Pemilik!')

    @commands.command()
    @is_owner_only()
    async def unban(self, ctx, user_id: int):
        user = await self.bot.fetch_user(user_id)
        await ctx.guild.unban(user)
        await ctx.send(f'✅ **{user.name}** di-unban.')

    # --- COMMAND BARU: TIMEOUT (MUTE MODERN) ---
    @commands.command()
    @is_owner_only()
    async def mute(self, ctx, member: discord.Member, durasi_menit: int, *, reason="Tidak ada alasan"):
        """
        Membungkam member untuk sementara waktu (Timeout).
        Format: !mute @user [menit] [alasan]
        Contoh: !mute @Udin 60 Spamming
        """
        # Mencegah mute diri sendiri atau bot
        if member.id == ctx.author.id or member.bot:
            await ctx.reply("❌ Kamu tidak bisa mute user ini.")
            return

        # Hitung waktu selesai timeout
        waktu_timeout = datetime.timedelta(minutes=durasi_menit)
        
        try:
            # Terapkan timeout ke member
            await member.timeout(waktu_timeout, reason=reason)
            await ctx.reply(f"🔇 **{member.name}** telah di-mute selama {durasi_menit} menit.\nAlasan: {reason}")
        except discord.Forbidden:
            await ctx.reply("❌ Gagal mute! Role dia mungkin lebih tinggi dariku.")
        except Exception as e:
             await ctx.reply(f"❌ Terjadi error: {e}")

    @commands.command()
    @is_owner_only()
    async def unmute(self, ctx, member: discord.Member):
        """Melepas bungkaman (timeout) member."""
        try:
            # Menghapus timeout dengan set ke None
            await member.timeout(None, reason="Unmute manual oleh Owner")
            await ctx.reply(f"🔊 **{member.name}** sudah bisa bicara lagi.")
        except Exception as e:
            await ctx.reply(f"❌ Gagal unmute: {e}")

    # --- COMMAND BARU: VOICE MODERATION ---
    @commands.command(aliases=['dc']) # Alias agar bisa ketik !dc saja
    @is_owner_only()
    async def disconnect(self, ctx, member: discord.Member):
        """
        Memutuskan koneksi member dari voice channel secara paksa.
        Bisa pakai alias: !dc @user
        """
        if not member.voice:
            await ctx.reply("❌ Dia sedang tidak ada di voice channel manapun.")
            return

        try:
            # Memindahkan ke None = Disconnect
            await member.move_to(None, reason=f"Disconnected oleh {ctx.author.name}")
            await ctx.reply(f"👋 **{member.name}** telah ditendang dari voice channel.")
        except discord.Forbidden:
            await ctx.reply("❌ Gagal disconnect! Izin kurang atau role dia lebih tinggi.")

    # --- COMMAND BARU: CHANGE NICKNAME ---
    @commands.command(aliases=['nick', 'setnick'])
    @is_owner_only()
    async def changename(self, ctx, member: discord.Member, *, nama_baru=None):
        """
        Mengubah nickname member lain di server ini.
        Format: !nick @user [Nama Baru]
        Untuk mereset nama ke username asli, kosongkan nama baru: !nick @user
        """
        nama_lama = member.display_name
        
        try:
            # Jika nama_baru kosong (None), reset ke username asli
            await member.edit(nick=nama_baru, reason=f"Diganti oleh {ctx.author.name}")
            
            if nama_baru:
                await ctx.reply(f"✅ Nickname **{nama_lama}** berhasil diubah menjadi **{nama_baru}**.")
            else:
                await ctx.reply(f"🔄 Nickname **{nama_lama}** telah direset ke nama aslinya.")
                
        except discord.Forbidden:
            await ctx.reply("❌ Gagal mengubah nama! Kemungkinan role dia lebih tinggi dariku, atau dia adalah Owner server.")
        except Exception as e:
            await ctx.reply(f"❌ Terjadi error: {e}")

# Fungsi setup wajib untuk Cog
async def setup(bot):
    await bot.add_cog(Moderasi(bot))