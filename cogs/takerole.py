import discord
from discord.ext import commands

# ID Role yang akan diberikan saat tombol diklik
ROLE_GAMER_ID = 1441677597313335348  # Ganti dengan ID role biasa
ROLE_HONEYPOT_ID = 1441677589738553499 # GANTI DENGAN ID ROLE JEBAKAN (👑 SUPER OWNER)

class RoleButtons(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None) # Timeout None agar tombol tidak pernah mati

    # --- TOMBOL NORMAL ---
    @discord.ui.button(label="BAWAHAN", style=discord.ButtonStyle.green, emoji="🎮", custom_id="role_gamer")
    async def gamer_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        role = interaction.guild.get_role(ROLE_GAMER_ID)
        if role in interaction.user.roles:
            await interaction.user.remove_roles(role)
            await interaction.response.send_message("✅ Role Dewa dilepas.", ephemeral=True)
        else:
            await interaction.user.add_roles(role)
            await interaction.response.send_message("✅ Role Dewa dipasang!", ephemeral=True)

    # --- TOMBOL JEBAKAN (HONEYPOT) ---
    # Kita buat warnanya merah (danger) dan labelnya menggiurkan
    @discord.ui.button(label="SUPER DEWA", style=discord.ButtonStyle.danger, emoji="👑", custom_id="role_honeypot")
    async def trap_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Saat diklik, kita beri dia role jebakan.
        # Nanti file `cogs/honeypot.py` yang akan mendeteksi ini dan memenjarakannya.
        role_jebakan = interaction.guild.get_role(ROLE_HONEYPOT_ID)
        await interaction.user.add_roles(role_jebakan)
        
        # Beri respon palsu agar dia kaget nanti
        await interaction.response.send_message("🔓 **SYSTEM OVERRIDE...** Akses diberikan. Tunggu sebentar...", ephemeral=True)

class TakeRole(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_ready(self):
        # Wajib mendaftarkan View ini saat bot nyala agar tombol tetap berfungsi setelah restart
        self.bot.add_view(RoleButtons())
        print("[INFO] Sistem tombol Take Role siap.")

    @commands.command()
    @commands.is_owner()
    async def setup_roles(self, ctx):
        """Perintah untuk memunculkan menu tombol di channel"""
        embed = discord.Embed(title="🎭 AMBIL ROLE KAMU", color=discord.Color.blue())
        embed.description = "Klik tombol di bawah untuk mengambil role yang kamu inginkan.\n\n🎮 = Role Gamer (Biasa)\n👑 = Role Owner (KHUSUS OWNER ASLI)"
        
        await ctx.send(embed=embed, view=RoleButtons())

async def setup(bot):
    await bot.add_cog(TakeRole(bot))