import discord
from discord import app_commands
from discord.ext import commands


class Announcement(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # ───────────────────────────────
    #  /announcement command
    # ───────────────────────────────
    @app_commands.command(
        name="announcement",
        description="Send an announcement to a selected channel (Admins only)."
    )
    @app_commands.describe(
        channel="Select the channel to send the announcement to.",
        message="The announcement message to send."
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def announcement(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        message: str
    ):
        """Admin-only announcement command."""
        embed = discord.Embed(
            title="📢 Announcement",
            description=message,
            color=discord.Color.red()
        )
        embed.set_footer(text=f"Sent by {interaction.user.display_name}")
        embed.timestamp = discord.utils.utcnow()

        # Send message with @everyone mention + embed
        await channel.send(
            content="@everyone",
            embed=embed,
            allowed_mentions=discord.AllowedMentions(everyone=True)
        )

        await interaction.response.send_message(
            f"✅ Announcement sent to {channel.mention} and tagged @everyone.",
            ephemeral=True
        )

    # Handle missing permissions
    @announcement.error
    async def announcement_error(self, interaction: discord.Interaction, error):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "🚫 You don’t have permission to use this command.",
                ephemeral=True
            )
        else:
            await interaction.response.send_message(
                f"⚠️ An error occurred: {error}", ephemeral=True
            )


# ───────────────────────────────
#  Setup function for cog loading
# ───────────────────────────────
async def setup(bot: commands.Bot):
    await bot.add_cog(Announcement(bot))
