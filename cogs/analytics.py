import discord
from discord.ext import commands
import io
import matplotlib.pyplot as plt
import datetime
import asyncio

class Analytics(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def generate_pie_chart(self, data):
        """Membuat Pie Chart dari data serangan"""
        # Data format: [('PHISHING', 10), ('NSFW', 5)]
        labels = [row[0] for row in data]
        sizes = [row[1] for row in data]
        
        # Setup Plot (Latar Belakang Gelap ala Hacker)
        plt.style.use('dark_background')
        fig, ax = plt.subplots()
        
        # Warna futuristik (Neon Style)
        colors = ['#ff0055', '#00ffcc', '#ffff00', '#9d00ff', '#0099ff']
        
        wedges, texts, autotexts = ax.pie(
            sizes, labels=labels, autopct='%1.1f%%',
            startangle=90, colors=colors[:len(labels)],
            textprops={'color':"w"}
        )
        
        ax.axis('equal')  # Biar bulat sempurna
        plt.title("AIGIS THREAT DISTRIBUTION", color="#00ffcc", fontsize=14, pad=20)
        
        # Simpan ke buffer memori
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True)
        buf.seek(0)
        plt.close() # PENTING: Tutup plot biar tidak menumpuk di RAM
        return buf

    @commands.group(invoke_without_command=True)
    async def intel(self, ctx):
        """Menu Intelijen Data"""
        await ctx.send_help(ctx.command)

    @intel.command(name="summary")
    async def intel_summary(self, ctx):
        """Laporan Teks: Ringkasan Ancaman"""
        db = self.bot.get_cog('Database')
        if not db: return await ctx.reply("❌ Database Offline.")

        # 1. Hitung Total Serangan
        total = await db.fetch("SELECT COUNT(*) FROM attack_logs")
        total_count = total[0]

        if total_count == 0:
            return await ctx.reply("ℹ️ Belum ada data serangan yang terekam.")

        # 2. Cari Top Attacker
        top_user = await db.fetch("""
            SELECT username, COUNT(*) as cnt 
            FROM attack_logs 
            GROUP BY user_id, username 
            ORDER BY cnt DESC LIMIT 1
        """)

        # 3. Cari Tipe Serangan Terbanyak
        top_threat = await db.fetch("""
            SELECT attack_type, COUNT(*) as cnt 
            FROM attack_logs 
            GROUP BY attack_type 
            ORDER BY cnt DESC LIMIT 1
        """)

        # Handle jika data null (misal baru 1 serangan)
        top_user_str = f"**{top_user[0]}** ({top_user[1]}x)" if top_user else "N/A"
        top_threat_str = f"**{top_threat[0]}** ({top_threat[1]}x)" if top_threat else "N/A"

        # Tampilkan Embed
        embed = discord.Embed(title="📊 AIGIS INTELLIGENCE REPORT", color=discord.Color.gold())
        embed.add_field(name="Total Ancaman Diblokir", value=f"**{total_count}** Serangan", inline=False)
        embed.add_field(name="⛔ Musuh Terbesar", value=top_user_str, inline=True)
        embed.add_field(name="⚠️ Tren Serangan", value=top_threat_str, inline=True)
        embed.set_footer(text=f"Generated at {datetime.datetime.now().strftime('%H:%M:%S')}")
        
        await ctx.reply(embed=embed)

    @intel.command(name="chart")
    async def intel_chart(self, ctx):
        """Visualisasi Grafik: Distribusi Ancaman"""
        # Kirim pesan loading dulu
        loading_msg = await ctx.reply("🔄 **Generating Visual Analytics...** (Processing SQL Data)")
        
        db = self.bot.get_cog('Database')
        if not db: return

        # Ambil data distribusi
        rows = await db.fetch_all("""
            SELECT attack_type, COUNT(*) 
            FROM attack_logs 
            GROUP BY attack_type
        """)

        if not rows:
            return await loading_msg.edit(content="❌ Data serangan kosong. Grafik tidak bisa dibuat.")

        # Buat Gambar
        try:
            image_buf = await self.generate_pie_chart(rows)
            file = discord.File(image_buf, filename="threat_chart.png")
            
            embed = discord.Embed(title="📈 THREAT VISUALIZATION", color=0x00ffcc)
            embed.set_image(url="attachment://threat_chart.png")
            embed.set_footer(text="Powered by Matplotlib & MySQL")
            
            # PERBAIKAN DI SINI: Hapus loading, kirim baru
            await loading_msg.delete()
            await ctx.reply(embed=embed, file=file)
            
        except Exception as e:
            await ctx.reply(f"❌ Gagal render grafik: {e}")

async def setup(bot):
    await bot.add_cog(Analytics(bot))