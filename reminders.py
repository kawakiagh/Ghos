import discord
from discord.ext import commands
import asyncio


class Reminders(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def remindme(self, ctx, time: str, *, message: str):
        """Remind yourself of something"""
        try:
            unit = time[-1]
            value = int(time[:-1])
            seconds = value * (60 if unit == "m" else 3600 if unit == "h" else 1)
        except ValueError:
            await ctx.send("❌ Use format like `10m`, `2h`, or `30s`")
            return

        await ctx.send(f"⏰ Reminder set for {time}: {message}")
        await asyncio.sleep(seconds)
        await ctx.reply(f"🔔 Reminder: {message}")


async def setup(bot):
    await bot.add_cog(Reminders(bot))
import re
import asyncio
import discord
from discord.ext import commands
from discord import app_commands

_TIME_RE = re.compile(r"^\s*(\d+)\s*([smhd])\s*$", re.I)
UNIT = {"s": 1, "m": 60, "h": 3600, "d": 86400}


def parse_duration(spec: str) -> int:
    m = _TIME_RE.match(spec or "")
    if not m:
        raise ValueError
    n = int(m.group(1))
    unit = m.group(2).lower()
    return max(1, n * UNIT[unit])


class Reminders(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="remindme", description="Set a reminder (e.g., 10m Take a break!)")
    @app_commands.describe(when="Time like 30s, 10m, 2h, 1d", message="What should I remind you about?")
    async def remindme(self, interaction: discord.Interaction, when: str, message: str):
        try:
            seconds = parse_duration(when)
        except ValueError:
            await interaction.response.send_message("❌ Use time like `30s`, `10m`, `2h`, or `1d`.", ephemeral=True)
            return

        await interaction.response.send_message(f"⏰ Reminder set for **{when}**.", ephemeral=True)

        async def _do_reminder():
            await asyncio.sleep(seconds)
            try:
                await interaction.followup.send(f"🔔 <@{interaction.user.id}> Reminder: **{message}**")
            except Exception:
                # fallback to DM if channel not available
                try:
                    await interaction.user.send(f"🔔 Reminder: **{message}**")
                except Exception:
                    pass

        asyncio.create_task(_do_reminder())


async def setup(bot: commands.Bot):
    await bot.add_cog(Reminders(bot))
