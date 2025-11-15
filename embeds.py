from datetime import datetime
import discord

def truncate_text(text, max_length=1024):
    if text is None:
        return ''
    text = str(text)
    if len(text) <= max_length:
        return text
    return text[:max_length-3] + '...'

def create_embed(title, description='', color=0x1a1a1a):
    embed = discord.Embed(title=truncate_text(f'⭐ CrystalClouds - {title}', 256),
                          description=truncate_text(description, 4096),
                          color=color)
    embed.set_footer(text=f'CrystalClouds VPS Manager • {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    return embed

def success(title, description=''):
    return create_embed(title, description, color=0x00ff88)

def error(title, description=''):
    return create_embed(title, description, color=0xff3366)

def info(title, description=''):
    return create_embed(title, description, color=0x00ccff)

def warning(title, description=''):
    return create_embed(title, description, color=0xffaa00)
