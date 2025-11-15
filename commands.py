import discord, asyncio, logging
from discord.ext import commands
from embeds import info, success, error, create_embed
from storage import load_json, save_json
from lxc_helpers import execute_lxc, container_status, run_sync
from views import ManageView
import os, json
logger = logging.getLogger('crystalclouds_cmds')

# load data paths from env if provided
DATA_DIR = os.getenv('DATA_DIR', '.')
VPS_FILE = os.path.join(DATA_DIR, 'vps_data.json')
ADMIN_FILE = os.path.join(DATA_DIR, 'admin_data.json')

vps_data = load_json(VPS_FILE, {})
admin_data = load_json(ADMIN_FILE, {'admins':[]})

def is_admin_id(uid):
    main = os.getenv('MAIN_ADMIN_ID','0')
    return str(uid) == str(main) or str(uid) in admin_data.get('admins',[])

async def cmd_ping(dest, bot):
    await dest.respond if False else None
    embed = success('Pong!', f'Latency: {round(bot.latency*1000)}ms')
    if isinstance(dest, discord.Interaction):
        return await dest.response.send_message(embed=embed)
    else:
        return await dest.send(embed=embed)

async def cmd_uptime(dest):
    out = run_sync(['uptime'])
    e = info('Uptime', out)
    if isinstance(dest, discord.Interaction):
        return await dest.response.send_message(embed=e)
    else:
        return await dest.send(embed=e)

async def cmd_myvps(dest, user_id):
    uid = str(user_id)
    lst = vps_data.get(uid, [])
    if not lst:
        e = create_embed('No VPS', 'You have no VPS.')
        if isinstance(dest, discord.Interaction):
            return await dest.response.send_message(embed=e, ephemeral=True)
        else:
            return await dest.send(embed=e)
    txt = '\n'.join([f"{i+1}. {v['container_name']} - {v.get('status','?')}" for i,v in enumerate(lst)])
    e = create_embed('Your VPS', txt)
    if isinstance(dest, discord.Interaction):
        return await dest.response.send_message(embed=e, ephemeral=True)
    else:
        return await dest.send(embed=e)

async def cmd_create(dest, ram, cpu, disk, user):
    # create container (admin only)
    user_id = str(user.id)
    if user_id not in vps_data: vps_data[user_id]=[]
    cid = len(vps_data[user_id])+1
    cname = f'crystalclouds-vps-{user_id}-{cid}'
    try:
        await execute_lxc(f'lxc init ubuntu:22.04 {cname} --storage default')
        await execute_lxc(f'lxc config set {cname} limits.memory {ram*1024}MB')
        await execute_lxc(f'lxc config set {cname} limits.cpu {cpu}')
        await execute_lxc(f'lxc config device set {cname} root size {disk}GB')
        await execute_lxc(f'lxc start {cname}')
        v = {'container_name':cname,'ram':f'{ram}GB','cpu':str(cpu),'storage':f'{disk}GB','config':f'{ram}GB RAM / {cpu} CPU / {disk}GB Disk','status':'running','suspended':False,'created_at':__import__('datetime').datetime.now().isoformat(),'shared_with':[]}
        vps_data[user_id].append(v)
        save_json(VPS_FILE, vps_data)
        e = success('Created', f'Container {cname} created')
        if isinstance(dest, discord.Interaction):
            return await dest.followup.send(embed=e)
        else:
            return await dest.send(embed=e)
    except Exception as ex:
        e = error('Creation Failed', str(ex))
        if isinstance(dest, discord.Interaction):
            return await dest.followup.send(embed=e)
        else:
            return await dest.send(embed=e)
