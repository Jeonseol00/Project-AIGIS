import discord
from discord.ext import commands

# --- KONFIGURASI ---
SUPER_OWNER_ID = 1045329677360824371  # ID ASLI KAMU

class Whitelist(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Kita inisialisasi set kosong dulu
        self.bot.whitelist = set()
        self.bot.whitelist.add(SUPER_OWNER_ID) # Owner selalu aman

    async def cog_load(self):
        """Saat modul dimuat, tarik data dari MySQL"""
        # Tunggu sebentar agar Database connect dulu
        import asyncio
        await asyncio.sleep(2)
        await self.sync_whitelist_cache()

    async def sync_whitelist_cache(self):
        """Menyalin data dari SQL ke Memori Bot (Cache) agar cepat"""
        db = self.bot.get_cog('Database')
        if not db:
            print("[WHITELIST] Database belum siap.")
            return

        try:
            # Ambil semua user_id dari tabel whitelist
            rows = await db.fetch_all("SELECT user_id FROM whitelist")
            
            # Reset dan isi ulang
            self.bot.whitelist = set()
            self.bot.whitelist.add(SUPER_OWNER_ID)
            
            for row in rows:
                self.bot.whitelist.add(row[0])
            
            print(f"[WHITELIST] Cache sinkron. Total {len(self.bot.whitelist)} user aman.")
        except Exception as e:
            print(f"[WHITELIST ERROR] Gagal sync: {e}")

    # --- GROUP COMMANDS ---
    @commands.group(invoke_without_command=True)
    @commands.check(lambda ctx: ctx.author.id == SUPER_OWNER_ID)
    async def whitelist(self, ctx):
        """Manajemen user terpercaya (SQL Based)"""
        await ctx.send_help(ctx.command)

    @whitelist.command(name="add")
    @commands.check(lambda ctx: ctx.author.id == SUPER_OWNER_ID)
    async def wl_add(self, ctx, member: discord.Member):
        """Menambahkan teman ke database whitelist."""
        if member.id in self.bot.whitelist:
            return await ctx.reply(f"ℹ️ **{member.name}** sudah ada di whitelist.")

        db = self.bot.get_cog('Database')
        if db:
            try:
                # Simpan ke MySQL
                await db.execute(
                    "INSERT IGNORE INTO whitelist (user_id, added_by) VALUES (%s, %s)",
                    (member.id, ctx.author.id)
                )
                # Update Cache
                self.bot.whitelist.add(member.id)
                await ctx.reply(f"✅ **{member.name}** diamankan ke Database Whitelist.")
            except Exception as e:
                await ctx.reply(f"❌ Error database: {e}")
        else:
            await ctx.reply("❌ Sistem Database Offline.")

    @whitelist.command(name="remove")
    @commands.check(lambda ctx: ctx.author.id == SUPER_OWNER_ID)
    async def wl_remove(self, ctx, member: discord.Member):
        """Menghapus teman dari whitelist."""
        if member.id == SUPER_OWNER_ID:
            return await ctx.reply("❌ Tidak bisa menghapus Owner Utama.")

        if member.id not in self.bot.whitelist:
            return await ctx.reply(f"ℹ️ **{member.name}** memang tidak ada di whitelist.")

        db = self.bot.get_cog('Database')
        if db:
            try:
                # Hapus dari MySQL
                await db.execute("DELETE FROM whitelist WHERE user_id = %s", (member.id,))
                # Update Cache
                self.bot.whitelist.discard(member.id)
                await ctx.reply(f"🗑️ **{member.name}** dihapus dari whitelist. Sekarang dia bisa kena ban Sentinel.")
            except Exception as e:
                await ctx.reply(f"❌ Error database: {e}")

    @whitelist.command(name="list")
    @commands.check(lambda ctx: ctx.author.id == SUPER_OWNER_ID)
    async def wl_list(self, ctx):
        """Melihat daftar user aman dari Database."""
        if not self.bot.whitelist:
            return await ctx.reply("Daftar kosong.")

        embed = discord.Embed(title="🛡️ SQL WHITELIST DATABASE", color=discord.Color.green())
        
        desc = []
        for uid in self.bot.whitelist:
            user = ctx.guild.get_member(uid)
            name = user.name if user else f"Unknown ID ({uid})"
            status = "👑 OWNER" if uid == SUPER_OWNER_ID else "👤 USER"
            desc.append(f"`{uid}` | **{name}** ({status})")
        
        embed.description = "\n".join(desc)
        embed.set_footer(text="Data diambil real-time dari MySQL")
        await ctx.reply(embed=embed)

async def setup(bot):
    await bot.add_cog(Whitelist(bot))