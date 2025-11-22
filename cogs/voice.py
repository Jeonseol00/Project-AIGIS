import discord
from discord.ext import commands

TRUSTED_USER_ID = 1045329677360824371 # GANTI DENGAN ID ASLI KAMU

def is_owner_only():
    async def predicate(ctx):
        return ctx.author.id == TRUSTED_USER_ID
    return commands.check(predicate)

class Voice(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    @is_owner_only()
    async def move(self, ctx, member: discord.Member, channel: discord.VoiceChannel):
        if member.voice:
            await member.move_to(channel)
            await ctx.reply(f"✅ Dipindahkan ke {channel.name}")
        else:
            await ctx.reply("❌ Dia tidak ada di voice channel.")

    @commands.command()
    @is_owner_only()
    async def tarik(self, ctx, member: discord.Member):
        if ctx.author.voice:
            await member.move_to(ctx.author.voice.channel)
            await ctx.reply("✅ Ditarik.")
        else:
            await ctx.reply("❌ Kamu harus masuk VC dulu.")

    @commands.command()
    @is_owner_only()
    async def moveall(self, ctx, asal: discord.VoiceChannel, tujuan: discord.VoiceChannel):
        count = 0
        for member in asal.members:
            try:
                await member.move_to(tujuan)
                count += 1
            except: pass
        await ctx.send(f"✅ Memindahkan {count} member.")

async def setup(bot):
    await bot.add_cog(Voice(bot))