import os
import discord
from rpg import proses_rpg

#KONFIGURASI
intents = discord.Intents.default()
intents.message_content = True
intents.members = True


bot = commands.Bot(command_prefix="!", intents=intents)


#STATUS BOT
@bot.event
async def on_ready():
    await bot.change_presence(
        status=discord.Status.online,
        activity=discord.Game(name="")
    )

#RPG EVENT
@bot.event
async def on_message(message):
    if message.author.bot:
        return


    if await proses_rpg(message): 
        return


bot.run("")