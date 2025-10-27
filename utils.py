import discord
from discord.ext import commands
from discord import app_commands
from typing import Optional


class Utils(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    # /ping
    @app_commands.command(name="ping", description="Check the bot's latency.")
    async def ping(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            f"🏓 Pong! {round(self.bot.latency * 1000)}ms", ephemeral=True
        )

    # /help — lists all slash commands
    @app_commands.command(name="help", description="List all available Ghost Empire commands.")
    async def help(self, interaction: discord.Interaction):
        """Organized help menu for all Ghost Empire commands."""
        embed = discord.Embed(
            title="👻 Ghost Empire — Commands",
            description="Here’s a list of all available commands, grouped by category:",
            color=discord.Color.blurple()
        )

        # 🧩 Utility Commands
        embed.add_field(
            name="🧩 Utility",
            value=(
                "`/ping` — Check the bot’s latency.\n"
                "`/help` — Show this help message.\n"
                "`/avatar` — Show a user's avatar.\n"
                "`/userinfo` — Show info about a user.\n"
                "`/serverinfo` — Show server information.\n"
                "`/rules` — Display Ghost Empire server rules."
            ),
            inline=False
        )

        # 🛡️ Moderation Commands
        embed.add_field(
            name="🛡️ Moderation",
            value=(
                "`/purge` — Delete messages in a channel.\n"
                "`/mute` — Timeout a member for N minutes.\n"
                "`/slowmode` — Set slowmode for a channel.\n"
                "`/report` — Send a report to #mod-log."
            ),
            inline=False
        )

        # 📢 Announcement Commands
        embed.add_field(
            name="📢 Announcements",
            value=(
                "`/announcement` — Send an announcement to a selected channel (Admins only)."
            ),
            inline=False
        )

        # 🎮 Leveling Commands
        embed.add_field(
            name="🎮 Leveling System",
            value=(
                "`/rank` — Check your current level and XP.\n"
                "`/leaderboard` — Show the top 10 users by level.\n"
                "💾 Gain XP by chatting actively in the server!"
            ),
            inline=False
        )

        # 🗳️ Polls & Reminders
        embed.add_field(
            name="🗳️ Polls & Reminders",
            value=(
                "`/poll` — Create a poll (use | to separate up to 5 options).\n"
                "`/remindme` — Set a reminder (e.g., 10m Take a break!)."
            ),
            inline=False
        )

        # 😴 AFK System
        embed.add_field(
            name="😴 AFK System",
            value=(
                "Automatically moves inactive users to the **AFK Zone** after 45 minutes of silence.\n"
                "Admins and bots are ignored."
            ),
            inline=False
        )

        # Footer
        embed.set_footer(text="Ghost Empire — Empowering your server 👑")
        embed.set_thumbnail(url=interaction.client.user.display_avatar.url)

        await interaction.response.send_message(embed=embed, ephemeral=True)


    # /userinfo
    @app_commands.command(name="userinfo", description="Show info about a user.")
    @app_commands.describe(member="Choose a user (defaults to you)")
    async def userinfo(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        roles = [r.mention for r in member.roles if r.name != "@everyone"]
        embed = discord.Embed(title=f"User Info — {member}", color=discord.Color.blue())
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=str(member.id))
        if member.joined_at:
            embed.add_field(name="Joined", value=discord.utils.format_dt(member.joined_at, style="D"))
        embed.add_field(name="Created", value=discord.utils.format_dt(member.created_at, style="D"))
        embed.add_field(name="Roles", value=", ".join(roles) if roles else "None", inline=False)
        await interaction.response.send_message(embed=embed)

    # /serverinfo
    @app_commands.command(name="serverinfo", description="Show server information.")
    async def serverinfo(self, interaction: discord.Interaction):
        g = interaction.guild
        embed = discord.Embed(title=f"Server Info — {g.name}", color=discord.Color.green())
        embed.add_field(name="Members", value=str(g.member_count))
        embed.add_field(name="Boosts", value=str(g.premium_subscription_count))
        embed.add_field(name="Created", value=discord.utils.format_dt(g.created_at, style="D"))
        embed.set_thumbnail(url=g.icon.url if g.icon else discord.Embed.Empty)
        await interaction.response.send_message(embed=embed)

    # /avatar
    @app_commands.command(name="avatar", description="Show a user's avatar.")
    @app_commands.describe(member="Choose a user (defaults to you)")
    async def avatar(self, interaction: discord.Interaction, member: Optional[discord.Member] = None):
        member = member or interaction.user
        embed = discord.Embed(title=f"{member.display_name}'s Avatar", color=discord.Color.purple())
        embed.set_image(url=member.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    # /rules
    @app_commands.command(name="rules", description="Display Ghost Empire rules.")
    async def rules(self, interaction: discord.Interaction):
        try:
            with open("data/rules.txt", "r", encoding="utf-8") as f:
                text = f.read()
            embed = discord.Embed(
                title="📜 Ghost Empire — Official Rules",
                description=text[:4096],  # embed description limit
                color=discord.Color.dark_gray(),
            )
            await interaction.response.send_message(embed=embed)
        except FileNotFoundError:
            await interaction.response.send_message("❌ Rules file not found.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Utils(bot))
