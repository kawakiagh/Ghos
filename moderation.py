import discord
from discord.ext import commands
from discord import app_commands
from datetime import timedelta
import asyncio


class Moderation(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # /purge
    @app_commands.command(name="purge", description="Delete a number of messages in this channel.")
    @app_commands.describe(amount="How many messages to delete (1-200)")
    @app_commands.default_permissions(manage_messages=True)
    @app_commands.checks.has_permissions(manage_messages=True)
    async def purge(self, interaction: discord.Interaction, amount: app_commands.Range[int, 1, 200]):
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"🧹 Cleared {len(deleted)} messages.", ephemeral=True)

    # /slowmode
    @app_commands.command(name="slowmode", description="Set slowmode on this channel.")
    @app_commands.describe(seconds="Number of seconds between messages (0 disables)")
    @app_commands.default_permissions(manage_channels=True)
    @app_commands.checks.has_permissions(manage_channels=True)
    async def slowmode(self, interaction: discord.Interaction, seconds: app_commands.Range[int, 0, 21600]):
        await interaction.channel.edit(slowmode_delay=seconds)
        await interaction.response.send_message(f"🐢 Slowmode set to **{seconds}s**.", ephemeral=True)

    # /mute (timeout)
    @app_commands.command(name="mute", description="Timeout a member for N minutes.")
    @app_commands.describe(member="Who to timeout", minutes="How many minutes", reason="Reason (optional)")
    @app_commands.default_permissions(moderate_members=True)
    @app_commands.checks.has_permissions(moderate_members=True)
    async def mute(self, interaction: discord.Interaction, member: discord.Member, minutes: app_commands.Range[int, 1, 10080], reason: str = None):
        until = discord.utils.utcnow() + timedelta(minutes=minutes)
        await member.timeout(until, reason=reason)
        await interaction.response.send_message(
            f"🔇 Muted {member.mention} for **{minutes}m**." + (f" Reason: {reason}" if reason else ""),
            ephemeral=True,
        )

    # /report
    @app_commands.command(name="report", description="Send a report to #mod-log.")
    @app_commands.describe(member="Who are you reporting?", reason="What happened?")
    async def report(self, interaction: discord.Interaction, member: discord.Member, reason: str):
        log_channel = discord.utils.get(interaction.guild.text_channels, name="mod-log")
        if not log_channel:
            await interaction.response.send_message("❌ No **#mod-log** channel found.", ephemeral=True)
            return

        embed = discord.Embed(title="🚨 Report", color=discord.Color.red())
        embed.add_field(name="Reporter", value=interaction.user.mention, inline=False)
        embed.add_field(name="Reported", value=member.mention, inline=False)
        embed.add_field(name="Reason", value=reason, inline=False)
        await log_channel.send(embed=embed)
        await interaction.response.send_message("✅ Report sent to moderators.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Moderation(bot))
