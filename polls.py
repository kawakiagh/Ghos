import discord
from discord.ext import commands
from discord import app_commands

NUM_EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"]

class Polls(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="poll", description="Create a poll (use | to separate up to 5 options).")
    @app_commands.describe(question="The poll question", options="Options separated by | (leave empty for yes/no)")
    async def poll(self, interaction: discord.Interaction, question: str, options: str = ""):
        opts = [o.strip() for o in options.split("|") if o.strip()]
        embed = discord.Embed(title="📊 Poll", color=discord.Color.blurple())
        embed.add_field(name="Question", value=question, inline=False)

        msg = None
        if not opts:
            msg = await interaction.channel.send(embed=embed)  # normal yes/no poll
            await msg.add_reaction("👍")
            await msg.add_reaction("👎")
            await interaction.response.send_message("✅ Poll posted (👍/👎).", ephemeral=True)
        else:
            opts = opts[:5]
            body = "\n".join(f"{NUM_EMOJIS[i]}  {opt}" for i, opt in enumerate(opts))
            embed.add_field(name="Options", value=body, inline=False)
            msg = await interaction.channel.send(embed=embed)
            for i in range(len(opts)):
                await msg.add_reaction(NUM_EMOJIS[i])
            await interaction.response.send_message("✅ Poll posted.", ephemeral=True)


async def setup(bot: commands.Bot):
    await bot.add_cog(Polls(bot))
