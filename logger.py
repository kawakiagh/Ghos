import discord
from discord.ext import commands
from datetime import datetime
import os

LOG_DIR = "logs"


class EverythingLogger(commands.Cog):
    """Logs every detectable Discord event to a dated text file."""

    def __init__(self, bot):
        self.bot = bot
        os.makedirs(LOG_DIR, exist_ok=True)
        self.write("🚀 Logger started.")

    # ───────────────────────────────
    #  UTILITY
    # ───────────────────────────────
    def write(self, text: str):
        """Append a timestamped line to today's log file."""
        date_str = datetime.utcnow().strftime("%Y-%m-%d")
        file_path = os.path.join(LOG_DIR, f"{date_str}.log")
        timestamp = datetime.utcnow().strftime("[%H:%M:%S UTC]")
        line = f"{timestamp} {text}\n"
        with open(file_path, "a", encoding="utf-8") as f:
            f.write(line)
        print(line.strip())

    # ───────────────────────────────
    #  CONNECTION / BOT EVENTS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_ready(self):
        self.write(f"✅ Logged in as {self.bot.user} ({self.bot.user.id})")

    @commands.Cog.listener()
    async def on_connect(self):
        self.write("🔌 Connected to Discord gateway.")

    @commands.Cog.listener()
    async def on_disconnect(self):
        self.write("❌ Disconnected from Discord gateway.")

    @commands.Cog.listener()
    async def on_resumed(self):
        self.write("🔄 Session resumed.")

    # ───────────────────────────────
    #  GUILD / ROLE / CHANNEL EVENTS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_guild_join(self, guild):
        self.write(f"🏰 Joined guild: {guild.name} (ID {guild.id})")

    @commands.Cog.listener()
    async def on_guild_remove(self, guild):
        self.write(f"🏃 Left guild: {guild.name} (ID {guild.id})")

    @commands.Cog.listener()
    async def on_guild_update(self, before, after):
        if before.name != after.name:
            self.write(f"🏷️ Guild renamed: {before.name} → {after.name}")

    @commands.Cog.listener()
    async def on_guild_role_create(self, role):
        self.write(f"➕ Role created: {role.name} in {role.guild.name}")

    @commands.Cog.listener()
    async def on_guild_role_delete(self, role):
        self.write(f"🗑️ Role deleted: {role.name} in {role.guild.name}")

    @commands.Cog.listener()
    async def on_guild_role_update(self, before, after):
        if before.name != after.name:
            self.write(f"✏️ Role renamed: {before.name} → {after.name}")
        elif before.permissions != after.permissions:
            self.write(f"⚙️ Permissions changed for {before.name}")

    @commands.Cog.listener()
    async def on_guild_channel_create(self, channel):
        self.write(f"📢 Channel created: #{channel.name} ({channel.type}) in {channel.guild.name}")

    @commands.Cog.listener()
    async def on_guild_channel_delete(self, channel):
        self.write(f"🗑️ Channel deleted: #{channel.name} ({channel.type}) in {channel.guild.name}")

    @commands.Cog.listener()
    async def on_guild_channel_update(self, before, after):
        if before.name != after.name:
            self.write(f"✏️ Channel renamed: #{before.name} → #{after.name}")

    @commands.Cog.listener()
    async def on_webhooks_update(self, channel):
        self.write(f"🪝 Webhooks updated in #{channel.name}")

    @commands.Cog.listener()
    async def on_guild_integrations_update(self, guild):
        self.write(f"🔧 Integrations updated in {guild.name}")

    @commands.Cog.listener()
    async def on_guild_emojis_update(self, guild, before, after):
        self.write(f"😄 Emojis updated in {guild.name}: before {len(before)} → after {len(after)}")

    @commands.Cog.listener()
    async def on_guild_stickers_update(self, guild, before, after):
        self.write(f"🎟️ Stickers updated in {guild.name}: before {len(before)} → after {len(after)}")

    # ───────────────────────────────
    #  MEMBER / USER EVENTS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_member_join(self, member):
        self.write(f"🟢 Member joined: {member} (ID {member.id}) in {member.guild.name}")

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        self.write(f"🔴 Member left: {member} (ID {member.id}) from {member.guild.name}")

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if before.nick != after.nick:
            self.write(f"✏️ {before} nickname: {before.nick} → {after.nick}")
        if before.roles != after.roles:
            added = [r.name for r in after.roles if r not in before.roles]
            removed = [r.name for r in before.roles if r not in after.roles]
            if added:
                self.write(f"➕ {after} gained roles: {', '.join(added)}")
            if removed:
                self.write(f"➖ {after} lost roles: {', '.join(removed)}")

    @commands.Cog.listener()
    async def on_user_update(self, before, after):
        if before.name != after.name:
            self.write(f"👤 Username changed: {before.name} → {after.name}")
        if before.avatar != after.avatar:
            self.write(f"🖼️ {after} updated avatar.")

    @commands.Cog.listener()
    async def on_member_ban(self, guild, user):
        self.write(f"🚫 Member banned: {user} (ID {user.id}) in {guild.name}")

    @commands.Cog.listener()
    async def on_member_unban(self, guild, user):
        self.write(f"✅ Member unbanned: {user} (ID {user.id}) in {guild.name}")

    # ───────────────────────────────
    #  INVITES / THREADS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_invite_create(self, invite):
        self.write(f"🔗 Invite created: {invite.code} by {invite.inviter} (max uses {invite.max_uses})")

    @commands.Cog.listener()
    async def on_invite_delete(self, invite):
        self.write(f"❌ Invite deleted: {invite.code}")

    @commands.Cog.listener()
    async def on_thread_create(self, thread):
        self.write(f"🧵 Thread created: {thread.name} in #{thread.parent.name}")

    @commands.Cog.listener()
    async def on_thread_delete(self, thread):
        self.write(f"🧵❌ Thread deleted: {thread.name}")

    @commands.Cog.listener()
    async def on_thread_update(self, before, after):
        if before.name != after.name:
            self.write(f"🧵✏️ Thread renamed: {before.name} → {after.name}")

    @commands.Cog.listener()
    async def on_thread_member_join(self, member):
        self.write(f"👥 Joined thread: {member.id} in {member.thread.name}")

    @commands.Cog.listener()
    async def on_thread_member_remove(self, member):
        self.write(f"🚪 Left thread: {member.id} in {member.thread.name}")

    # ───────────────────────────────
    #  MESSAGE / REACTION EVENTS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_message(self, message):
        if not message.author.bot:
            content = message.content.replace("\n", " ")[:400]
            self.write(f"💬 {message.author} in #{message.channel}: {content}")

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if not message.author.bot:
            self.write(f"🗑️ Deleted by {message.author} in #{message.channel}: {message.content}")

    @commands.Cog.listener()
    async def on_bulk_message_delete(self, messages):
        self.write(f"🗑️🗑️ {len(messages)} messages bulk-deleted in #{messages[0].channel}")

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        if before.author.bot or before.content == after.content:
            return
        self.write(
            f"✏️ Edited by {before.author} in #{before.channel}\n"
            f"Before: {before.content}\nAfter: {after.content}"
        )

    @commands.Cog.listener()
    async def on_reaction_add(self, reaction, user):
        if not user.bot:
            self.write(f"➕ Reaction {reaction.emoji} added by {user} to message ID {reaction.message.id}")

    @commands.Cog.listener()
    async def on_reaction_remove(self, reaction, user):
        if not user.bot:
            self.write(f"➖ Reaction {reaction.emoji} removed by {user} on message ID {reaction.message.id}")

    @commands.Cog.listener()
    async def on_reaction_clear(self, message, reactions):
        self.write(f"🚿 Cleared {len(reactions)} reactions in #{message.channel}")

    # ───────────────────────────────
    #  VOICE EVENTS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        if before.channel != after.channel:
            if before.channel is None:
                self.write(f"🎤 {member} joined {after.channel}")
            elif after.channel is None:
                self.write(f"🔇 {member} left {before.channel}")
            else:
                self.write(f"🔀 {member} moved {before.channel} → {after.channel}")
        if before.self_mute != after.self_mute:
            self.write(f"🎙️ {member} {'muted' if after.self_mute else 'unmuted'} themselves")
        if before.self_deaf != after.self_deaf:
            self.write(f"🎧 {member} {'deafened' if after.self_deaf else 'undeafened'} themselves")

    # ───────────────────────────────
    #  COMMANDS & ERRORS
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_app_command_completion(self, interaction, command):
        self.write(f"⚙️ Slash command /{command.name} by {interaction.user} in #{interaction.channel}")

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        self.write(f"❌ Error in {ctx.command}: {error}")

    @commands.Cog.listener()
    async def on_error(self, event_method, *args, **kwargs):
        self.write(f"🔥 Unhandled error in {event_method}")


async def setup(bot):
    await bot.add_cog(EverythingLogger(bot))
