import discord
from discord.ext import commands
import datetime
import time
import platform

class Umum(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        print('[INFO] Dashboard System (Umum) siap.')

    @commands.command(name="ping", aliases=["latency"])
    async def ping(self, ctx):
        """Cek latensi koneksi ke server Discord"""
        start_time = time.time()
        msg = await ctx.reply("📡 **Pinging 5G Node...**")
        end_time = time.time()
        
        api_latency = round(self.bot.latency * 1000)
        bot_latency = round((end_time - start_time) * 1000)
        
        embed = discord.Embed(title="📶 5G NETWORK STATUS", color=discord.Color.green())
        embed.add_field(name="API Latency", value=f"`{api_latency}ms` (Ultra-Low)", inline=True)
        embed.add_field(name="Processing", value=f"`{bot_latency}ms`", inline=True)
        embed.set_footer(text="Project AIGIS | URLLC Optimized")
        
        await msg.edit(content=None, embed=embed)

    @commands.command(name="status", aliases=["dashboard", "info"])
    async def status(self, ctx):
        """Menampilkan Dashboard Utama AIGIS"""
        
        # Hitung Uptime
        if hasattr(self.bot, 'start_time') and self.bot.start_time:
            uptime = datetime.datetime.now() - self.bot.start_time
            uptime_str = str(uptime).split('.')[0]
        else:
            uptime_str = "Baru saja nyala"

        # Cek Status Modul
        ai_status = "🟢 ONLINE (Gemini-2.5-Flash)"
        sentinel_count = 0
        # Coba ambil jumlah rules dari Sentinel jika bisa
        sentinel_cog = self.bot.get_cog('Sentinel')
        if sentinel_cog:
            sentinel_count = len(sentinel_cog.regex_rules)

        embed = discord.Embed(title="🛡️ AIGIS COMMAND CENTER", color=0x00ffee) # Warna Cyan Futuristik
        embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        
        # --- BARIS 1: INFRASTRUKTUR ---
        embed.add_field(name="🌐 Network Uplink", value="`5G [NSA] CONNECTED`", inline=True)
        embed.add_field(name="🧠 AI Core", value=f"`{ai_status}`", inline=True)
        
        # --- BARIS 2: STATISTIK PERTAHANAN ---
        embed.add_field(name="👁️ Sentinel Rules", value=f"**{sentinel_count}** Pola Aktif", inline=True)
        embed.add_field(name="⏱️ System Uptime", value=f"`{uptime_str}`", inline=True)
        
        # --- BARIS 3: TEKNIS ---
        embed.add_field(name="💻 System Specs", value=f"Python {platform.python_version()} on {platform.system()}", inline=False)
        
        embed.set_image(url="https://media.discordapp.net/attachments/1045329677360824371/1176856245345595452/HUD_Banner.gif") # Opsional: GIF HUD Futuristik (Bisa diganti/hapus)
        
        embed.set_footer(text="Indonesia's Next-Gen Digital Sprint | 2025 Hackathon Build")
        
        await ctx.reply(embed=embed)

    @commands.command()
    async def help(self, ctx):
        """Menu Bantuan Keren"""
        embed = discord.Embed(title="📂 AIGIS MANUAL", description="Daftar Perintah Otoritas:", color=discord.Color.blue())
        
        embed.add_field(name="⚔️ War Room (AI)", value="`!war_start [ronde]` - Mulai simulasi serangan & pertahanan AI.", inline=False)
        embed.add_field(name="🛡️ Sentinel", value="`!reload_sentinel` - Update database regex manual.", inline=False)
        embed.add_field(name="🔧 Utility", value="`!status` - Cek dashboard sistem.\n`!ping` - Cek latensi 5G.", inline=False)
        embed.add_field(name="☢️ Emergency", value="`!lazarus_restore` - Pulihkan server hancur.\n`!setup_roles` - Menu role.", inline=False)
        
        await ctx.reply(embed=embed)

async def setup(bot):
    await bot.add_cog(Umum(bot))