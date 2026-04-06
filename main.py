import os
import discord
from discord.ext import tasks
from mcstatus import JavaServer

SERVER_ADDRESS = "192.168.1.216:25565"
server = JavaServer.lookup(SERVER_ADDRESS)

intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)

COUNT_CHANNEL_ID = 1490526249683259593
STATUS_CHANNEL_ID = 1490526038940323901
LIST_CHANNEL_ID = 1490526344965259374
LIST_MESSAGE_ID = 1490712833539707010

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    update_channels.start()

@tasks.loop(seconds=180)
async def update_channels():
    status_channel = bot.get_channel(STATUS_CHANNEL_ID)
    count_channel = bot.get_channel(COUNT_CHANNEL_ID)
    list_channel = bot.get_channel(LIST_CHANNEL_ID)

    if not all([status_channel, count_channel, list_channel]):
        print("One or more channels not found!")
        return
    
    everyone = status_channel.guild.default_role

    try:
        status = server.status()
        query = server.query()
        
        for ch in [count_channel, list_channel]:
            current_perm = ch.overwrites_for(everyone)
            if current_perm.view_channel is not True:
                current_perm.view_channel = True
                await ch.set_permissions(everyone, overwrite=current_perm)
                print("Updated view channel permissions")

        # Update player count channel
        new_name = f"Jogadores Online: {status.players.online}/{status.players.max}"
        if count_channel.name != new_name:
            await count_channel.edit(name=new_name)
            print(f"Updated player channel to: {new_name}")

        # Update status channel to online
        if status_channel.name != "Estado: Online":
            await status_channel.edit(name="Estado: Online")
            print("Updated status channel to: online")
        
        # Fetch and update the player list embed
        message = await list_channel.fetch_message(LIST_MESSAGE_ID)
        players = query.players.list if query.players.list else []
        players_str = "\n".join(players) if players else "Não há jogadores online"

        color = discord.Color.green() if players else discord.Color.red()
        embed = discord.Embed(
            title="Lista de Jogadores Online",
            description=players_str,
            color=color
        )
        embed.set_footer(text=f"Online: {status.players.online}/{status.players.max}")

        # Only update embed if description changed
        if not message.embeds or message.embeds[0].description != players_str:
            await message.edit(embed=embed)
            print("Updated player list embed")
        

    except Exception as e:
        print(f"Error fetching server status: {e}")

        # Update status channel to offline
        if status_channel.name != "Estado: Offline":
            await status_channel.edit(name="Estado: Offline")
            print("Updated status channel to: offline")
        
        # Hide channels only if needed
        for ch in [count_channel, list_channel]:
            current_perm = ch.overwrites_for(everyone)
            if current_perm.view_channel is not False:
                current_perm.view_channel = False
                await ch.set_permissions(everyone, overwrite=current_perm)
                print("Updated view channel permissions")
        
TOKEN = os.environ.get("DISCORD_TOKEN") 
bot.run(TOKEN)