import discord, os, logging, asyncio
from discord.ext import commands
from embeds import create_embed, success, info, error
from commands import cmd_ping, cmd_uptime, cmd_myvps, cmd_create, vps_data, admin_data
import config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('crystalclouds_main')

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

# register simple prefix commands as wrappers
@bot.command(name='ping')
async def prefix_ping(ctx):
    await ctx.send('Pong! Latency: %sms' % round(bot.latency*1000))

@bot.command(name='uptime')
async def prefix_uptime(ctx):
    await ctx.send('Uptime: (use /uptime for formatted)')

@bot.command(name='myvps')
async def prefix_myvps(ctx):
    uid = ctx.author.id
    await cmd_myvps(ctx, uid)

# slash commands
@bot.event
async def on_ready():
    logger.info(f'{bot.user} connected - syncing...')
    try:
        await bot.tree.sync()
        logger.info('Slash commands synced')
    except Exception as e:
        logger.error('Failed to sync: %s', e)

@bot.tree.command(name='ping', description='Check latency')
async def slash_ping(interaction: discord.Interaction):
    await interaction.response.send_message(f'Pong! Latency: %sms' % round(bot.latency*1000))

@bot.tree.command(name='uptime', description='Show uptime')
async def slash_uptime(interaction: discord.Interaction):
    await interaction.response.send_message('Uptime: run the prefix uptime command for full output')

@bot.tree.command(name='myvps', description='List your VPS')
async def slash_myvps(interaction: discord.Interaction):
    await cmd_myvps(interaction, interaction.user.id)

token = os.getenv('DISCORD_TOKEN')
if not token:
    logger.error('DISCORD_TOKEN not set in environment. Create a .env file or set the env var.')
else:
    bot.run(token)
