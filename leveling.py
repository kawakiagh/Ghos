import discord
from discord.ext import commands
import json
import os
import time

DATA_FILE = "data/levels.json"
COOLDOWN = 60  # seconds between XP gains
XP_PER_MESSAGE = 10


class Leveling(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.levels = self.load_data()
        self.last_message_time = {}  # {user_id: timestamp}

    # ───────────────────────────────
    #  FILE MANAGEMENT
    # ───────────────────────────────
    def load_data(self):
        if not os.path.exists("data"):
            os.makedirs("data")

        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w") as f:
                json.dump({}, f)

        with open(DATA_FILE, "r") as f:
            return json.load(f)

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.levels, f, indent=4)

    # ───────────────────────────────
    #  XP & LEVEL SYSTEM
    # ───────────────────────────────
    def add_xp(self, user_id: str, xp: int):
        """Add XP to a user and check for level up."""
        user = self.levels.get(user_id, {"xp": 0, "level": 1})
        user["xp"] += xp

        # Formula: XP required = 100 * level
        next_level_xp = 100 * user["level"]
        leveled_up = False

        while user["xp"] >= next_level_xp:
            user["xp"] -= next_level_xp
            user["level"] += 1
            leveled_up = True
            next_level_xp = 100 * user["level"]

        self.levels[user_id] = user
        self.save_data()
        return leveled_up, user["level"]

    def get_user_data(self, user_id: str):
        return self.levels.get(user_id, {"xp": 0, "level": 1})

    # ───────────────────────────────
    #  MESSAGE LISTENER (XP EARNING)
    # ───────────────────────────────
    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

        user_id = str(message.author.id)
        now = time.time()

        # Check cooldown (1 minute)
        if user_id in self.last_message_time:
            if now - self.last_message_time[user_id] < COOLDOWN:
                return  # Too soon, no XP

        self.last_message_time[user_id] = now

        leveled_up, level = self.add_xp(user_id, XP_PER_MESSAGE)
        if leveled_up:
            embed = discord.Embed(
                title="🏆 Level Up!",
                description=f"{message.author.mention} reached **Level {level}**!",
                color=discord.Color.gold(),
            )
            await message.channel.send(embed=embed)

    # ───────────────────────────────
    #  /rank COMMAND
    # ───────────────────────────────
    @commands.hybrid_command(name="rank", description="Check your current level and XP.")
    async def rank(self, ctx, member: discord.Member = None):
        member = member or ctx.author
        data = self.get_user_data(str(member.id))
        level = data["level"]
        xp = data["xp"]
        next_xp = 100 * level

        embed = discord.Embed(
            title=f"🏅 {member.display_name}'s Rank",
            description=f"**Level:** {level}\n**XP:** {xp}/{next_xp}",
            color=discord.Color.blurple(),
        )
        embed.set_thumbnail(url=member.avatar.url if member.avatar else None)
        await ctx.send(embed=embed)

    # ───────────────────────────────
    #  /leaderboard COMMAND
    # ───────────────────────────────
    @commands.hybrid_command(name="leaderboard", description="Show the top 10 users by level.")
    async def leaderboard(self, ctx):
        if not self.levels:
            await ctx.send("📊 No leveling data yet.")
            return

        # Sort by level then XP
        sorted_users = sorted(
            self.levels.items(),
            key=lambda x: (x[1]["level"], x[1]["xp"]),
            reverse=True
        )

        top_users = sorted_users[:10]
        embed = discord.Embed(
            title="🏆 Top 10 Leaderboard",
            color=discord.Color.green()
        )

        for i, (user_id, data) in enumerate(top_users, start=1):
            user = self.bot.get_user(int(user_id))
            name = user.display_name if user else f"User {user_id}"
            embed.add_field(
                name=f"#{i} — {name}",
                value=f"**Level:** {data['level']} | **XP:** {data['xp']}",
                inline=False
            )

        await ctx.send(embed=embed)


# ───────────────────────────────
#  SETUP
# ───────────────────────────────
async def setup(bot):
    await bot.add_cog(Leveling(bot))
