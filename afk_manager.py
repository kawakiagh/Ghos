import discord
from discord.ext import commands, tasks
from datetime import datetime

AFK_TIMEOUT = 60 * 60  # 1 hour
AFK_CHANNEL_NAME = "AFK Zone"

class AFKManager(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.user_activity = {}  # {user_id: last_activity_time}
        self.check_inactivity.start()

    # ───────────────────────────────
    #  EVENT: Track voice & text activity
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, before, after):
        """Track when users join/move/mute/unmute voice channels."""
        if member.bot:
            return

        # Joined or moved to another voice channel
        if after.channel and before.channel != after.channel:
            self.user_activity[member.id] = datetime.utcnow()

        # Mute/deafen change means they're active
        elif before.self_mute != after.self_mute or before.self_deaf != after.self_deaf:
            self.user_activity[member.id] = datetime.utcnow()

        # Left all voice channels
        if not after.channel:
            self.user_activity.pop(member.id, None)

    @commands.Cog.listener()
    async def on_message(self, message):
        """Reset AFK timer when user sends a message."""
        if not message.author.bot:
            self.user_activity[message.author.id] = datetime.utcnow()

    # ───────────────────────────────
    #  TASK: Move inactive users
    # ───────────────────────────────
    @tasks.loop(minutes=1)
    async def check_inactivity(self):
        now = datetime.utcnow()

        for guild in self.bot.guilds:
            # Find or create AFK channel
            afk_channel = discord.utils.get(guild.voice_channels, name=AFK_CHANNEL_NAME)
            if not afk_channel:
                afk_channel = await guild.create_voice_channel(AFK_CHANNEL_NAME)
                await afk_channel.set_permissions(guild.default_role, speak=False, stream=False)
                print(f"🛠️ Created AFK channel in {guild.name}")

            for vc in guild.voice_channels:
                for member in vc.members:
                    # Skip bots and admins
                    if member.bot or member.guild_permissions.administrator:
                        continue

                    # Skip users already in AFK
                    if member.voice.channel == afk_channel:
                        continue

                    # Get last activity time
                    last_active = self.user_activity.get(member.id, now)
                    inactive_seconds = (now - last_active).total_seconds()

                    # NEW: Don't move users who have mic unmuted
                    mic_open = not member.voice.self_mute and not member.voice.self_deaf
                    if mic_open:
                        # Active mic means reset their activity timer
                        self.user_activity[member.id] = datetime.utcnow()
                        continue

                    # Move if inactive too long
                    if inactive_seconds > AFK_TIMEOUT:
                        try:
                            await member.move_to(afk_channel)
                            await member.send(
                                f"😴 You’ve been moved to **{AFK_CHANNEL_NAME}** in **{guild.name}** "
                                f"after 1 hour of inactivity (mic muted)."
                            )
                            print(f"Moved {member.display_name} → AFK ({guild.name})")
                        except discord.Forbidden:
                            print(f"⚠️ Missing permission to move {member.display_name} in {guild.name}")
                        except discord.HTTPException:
                            pass  # user disconnected mid-action

    # ───────────────────────────────
    #  CLEANUP
    # ───────────────────────────────
    def cog_unload(self):
        self.check_inactivity.cancel()


async def setup(bot):
    await bot.add_cog(AFKManager(bot))
