import discord
from discord.ext import commands, tasks
import json
import os
import datetime
import asyncio

# --- KONFIGURASI ---
TRUSTED_USER_ID = 1045329677360824371  # GANTI DENGAN ID ASLI KAMU
BACKUP_DIR = "data"  # Folder penyimpanan

class Lazarus(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Pastikan folder data ada
        if not os.path.exists(BACKUP_DIR):
            os.makedirs(BACKUP_DIR)
        # Mulai loop backup otomatis hanya jika bot sudah siap
        self.bot.loop.create_task(self.start_backup_task())

    async def start_backup_task(self):
        await self.bot.wait_until_ready()
        self.backup_loop.start()

    def cog_unload(self):
        self.backup_loop.cancel()

    # --- UTILITAS: Serialisasi Izin ---
    def serialize_overwrites(self, channel):
        """Mengubah izin channel menjadi format JSON-friendly"""
        overwrites_data = []
        for target, overwrite in channel.overwrites.items():
            target_type = "role" if isinstance(target, discord.Role) else "member"
            overwrites_data.append({
                "id": target.id,
                "type": target_type,
                "allow": overwrite.pair()[0].value,
                "deny": overwrite.pair()[1].value
            })
        return overwrites_data

    # --- CORE: BACKUP SYSTEM ---
    async def perform_backup(self, guild):
        print(f"[LAZARUS] Memulai full backup untuk {guild.name} ({guild.id})...")
        
        backup = {
            "metadata": {
                "server_name": guild.name,
                "server_id": guild.id,
                "backup_time": str(datetime.datetime.now())
            },
            "roles": [],
            "categories": [],
            "orphaned_channels": {"text": [], "voice": []}
        }

        # 1. BACKUP ROLES
        for role in guild.roles:
            if role.managed: continue
            backup["roles"].append({
                "original_id": role.id,
                "name": role.name,
                "color": role.color.value,
                "permissions": role.permissions.value,
                "hoist": role.hoist,
                "mentionable": role.mentionable,
                "position": role.position
            })

        # 2. BACKUP CHANNELS & CATEGORIES
        def backup_channel(channel):
            return {
                "name": channel.name,
                "type": str(channel.type),
                "position": channel.position,
                "overwrites": self.serialize_overwrites(channel),
                "topic": channel.topic if isinstance(channel, discord.TextChannel) else None,
                "nsfw": channel.nsfw if hasattr(channel, 'nsfw') else False,
                "bitrate": channel.bitrate if isinstance(channel, discord.VoiceChannel) else None,
                "user_limit": channel.user_limit if isinstance(channel, discord.VoiceChannel) else None
            }

        for category in guild.categories:
            cat_data = {
                "name": category.name,
                "position": category.position,
                "overwrites": self.serialize_overwrites(category),
                "channels": []
            }
            for channel in category.channels:
                cat_data["channels"].append(backup_channel(channel))
            backup["categories"].append(cat_data)

        for channel in guild.channels:
            if not channel.category and not isinstance(channel, discord.CategoryChannel):
                if isinstance(channel, discord.TextChannel):
                    backup["orphaned_channels"]["text"].append(backup_channel(channel))
                elif isinstance(channel, discord.VoiceChannel):
                    backup["orphaned_channels"]["voice"].append(backup_channel(channel))

        # PERBAIKAN PATH DI SINI
        filename = os.path.join(BACKUP_DIR, f"lazarus_backup_{guild.id}.json")
        
        with open(filename, "w") as f:
            json.dump(backup, f, indent=2)
        
        print(f"[LAZARUS] Backup selesai: {filename}")
        return filename

    @tasks.loop(hours=1)
    async def backup_loop(self):
        for guild in self.bot.guilds:
            try:
                await self.perform_backup(guild)
            except Exception as e:
                print(f"[LAZARUS ERROR] Backup gagal untuk {guild.name}: {e}")

    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def backup_now(self, ctx):
        """[OWNER] Paksa lakukan backup manual sekarang."""
        msg = await ctx.reply("⏳ Sedang membuat backup...")
        filename = await self.perform_backup(ctx.guild)
        await msg.edit(content=f"✅ **Backup selesai!** Data tersimpan di `{filename}`")

    # --- CORE: RESTORE SYSTEM ---
    @commands.command()
    @commands.check(lambda ctx: ctx.author.id == TRUSTED_USER_ID)
    async def lazarus_restore(self, ctx, source_guild_id: str = None):
        """PROTOKOL PEMBANGKITAN SERVER (Versi Anti-Crash)"""
        target_id = str(source_guild_id) if source_guild_id else str(ctx.guild.id)
        
        # PERBAIKAN PATH DI SINI JUGA
        filename = os.path.join(BACKUP_DIR, f"lazarus_backup_{target_id}.json")
        
        if not os.path.exists(filename):
            # Cek fallback (kali aja user belum pindahin file)
            if os.path.exists(f"lazarus_backup_{target_id}.json"):
                 filename = f"lazarus_backup_{target_id}.json"
            else:
                await ctx.reply(f"❌ **FATAL ERROR:** File backup `{filename}` tidak ditemukan!")
                return

        # Konfirmasi
        await ctx.reply(f"☢️ **PERINGATAN KRITIS:** Server akan dihapus total dan dibangun ulang dari backup `{target_id}`.\nKetik `KONFIRMASI` dalam 20 detik.")
        def check(m): return m.author.id == TRUSTED_USER_ID and m.content == "KONFIRMASI" and m.channel.id == ctx.channel.id
        try: await self.bot.wait_for("message", check=check, timeout=20)
        except asyncio.TimeoutError: return await ctx.send("❌ Protokol dibatalkan.")

        # --- MULAI PROSES AMAN ---
        # 1. Buat "Bunker" (Channel Operasi) dulu agar bot tidak kehilangan pijakan
        try:
            bunker = await ctx.guild.create_text_channel("lazarus-terminal")
            status_msg = await bunker.send("🔄 **LAZARUS PROTOCOL AKTIF**\n`[1/5] Menghapus struktur lama... (Mohon tunggu)`")
        except Exception as e:
            await ctx.send(f"❌ Gagal membuat channel bunker: {e}")
            return

        with open(filename, "r") as f:
            data = json.load(f)

        # 2. BERSIH-BERSIH (WIPE) - Dengan Rate Limit Safety
        for channel in ctx.guild.channels:
            if channel.id == bunker.id: continue # SKIP BUNKER
            try: 
                await channel.delete()
                await asyncio.sleep(0.5) # SAFETY DELAY AGAR TIDAK KENA RATE LIMIT
            except: pass
            
        for role in ctx.guild.roles:
            try:
                if not role.managed and not role.is_default(): 
                    await role.delete()
                    await asyncio.sleep(0.2) # SAFETY DELAY
            except: pass

        await status_msg.edit(content="🔄 **LAZARUS PROTOCOL**\n`[2/5] Memulihkan Roles...`")
        
        # 3. RESTORE ROLES
        role_map = {}
        sorted_roles = sorted(data["roles"], key=lambda r: r["position"])
        for role_data in sorted_roles:
            if role_data["name"] == "@everyone":
                role_map[role_data["original_id"]] = ctx.guild.default_role
                continue
            try:
                new_role = await ctx.guild.create_role(
                    name=role_data["name"], color=discord.Color(role_data["color"]),
                    permissions=discord.Permissions(role_data["permissions"]),
                    hoist=role_data["hoist"], mentionable=role_data["mentionable"],
                    reason="Lazarus Restore"
                )
                role_map[role_data["original_id"]] = new_role
                await asyncio.sleep(0.2) # SAFETY DELAY
            except: pass

        await status_msg.edit(content="🔄 **LAZARUS PROTOCOL**\n`[3/5] Memulihkan Kategori & Channel...`")

        # Helper izin (tetap sama)
        def get_permission_overwrites(overwrites_data):
            overwrites = {}
            for ow in overwrites_data:
                target = role_map.get(ow["id"]) if ow["type"] == "role" else ctx.guild.get_member(ow["id"])
                if target:
                    overwrites[target] = discord.PermissionOverwrite.from_pair(discord.Permissions(ow["allow"]), discord.Permissions(ow["deny"]))
            return overwrites

        # 4. RESTORE CHANNEL
        for cat_data in data["categories"]:
            overwrites = get_permission_overwrites(cat_data["overwrites"])
            new_cat = await ctx.guild.create_category(cat_data["name"], overwrites=overwrites, position=cat_data["position"])
            await asyncio.sleep(0.5) # Jeda antar kategori
            
            for ch_data in cat_data["channels"]:
                ch_overwrites = get_permission_overwrites(ch_data["overwrites"])
                if ch_data["type"] == "text":
                    await new_cat.create_text_channel(ch_data["name"], topic=ch_data["topic"], nsfw=ch_data["nsfw"], overwrites=ch_overwrites)
                elif ch_data["type"] == "voice":
                    await new_cat.create_voice_channel(ch_data["name"], bitrate=ch_data.get("bitrate", 64000), user_limit=ch_data.get("user_limit", 0), overwrites=ch_overwrites)
                await asyncio.sleep(1.0) # JEDA PENTING: 1 Detik per channel agar tidak macet

        await status_msg.edit(content="🔄 **LAZARUS PROTOCOL**\n`[4/5] Memulihkan Channel Lepas...`")
        
        # Restore channel yatim piatu (jika ada)
        for ch_data in data["orphaned_channels"]["text"]:
             await ctx.guild.create_text_channel(ch_data["name"], overwrites=get_permission_overwrites(ch_data["overwrites"]))
             await asyncio.sleep(1.0)
        for ch_data in data["orphaned_channels"]["voice"]:
             await ctx.guild.create_voice_channel(ch_data["name"], overwrites=get_permission_overwrites(ch_data["overwrites"]))
             await asyncio.sleep(1.0)

        # 5. FINALISASI
        await ctx.guild.edit(name=data["metadata"]["server_name"])
        await status_msg.edit(content=f"✅ **PROTOKOL LAZARUS SELESAI.**\nServer berhasil dikloning dari backup `{target_id}`.")

async def setup(bot):
    await bot.add_cog(Lazarus(bot))