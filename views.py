import discord
from embeds import info, success, error, warning, create_embed
from lxc_helpers import execute_lxc, container_status
from storage import save_json
import asyncio, logging

logger = logging.getLogger('crystalclouds_views')

class ManageView(discord.ui.View):
    def __init__(self, user_id, vps_list, owner_id=None, is_admin=False, is_shared=False):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.vps_list = vps_list
        self.owner_id = owner_id or user_id
        self.is_admin = is_admin
        self.is_shared = is_shared
        self.selected = 0

        # if multiple vps, add select
        if len(vps_list) > 1:
            opts = [discord.SelectOption(label=f"VPS {i+1} ({v.get('config','Custom')})", value=str(i)) for i,v in enumerate(vps_list)]
            sel = discord.ui.Select(placeholder='Select a VPS', options=opts)
            sel.callback = self.select_callback
            self.add_item(sel)

        # action buttons
        self.start = discord.ui.Button(label='Start', style=discord.ButtonStyle.success)
        self.stop = discord.ui.Button(label='Stop', style=discord.ButtonStyle.secondary)
        self.ssh = discord.ui.Button(label='SSH', style=discord.ButtonStyle.primary)
        self.stats = discord.ui.Button(label='Stats', style=discord.ButtonStyle.secondary)
        self.reinstall = discord.ui.Button(label='Reinstall', style=discord.ButtonStyle.danger)

        self.start.callback = lambda inter: self.on_action(inter, 'start')
        self.stop.callback = lambda inter: self.on_action(inter, 'stop')
        self.ssh.callback = lambda inter: self.on_action(inter, 'ssh')
        self.stats.callback = lambda inter: self.on_action(inter, 'stats')
        self.reinstall.callback = lambda inter: self.on_action(inter, 'reinstall')

        self.add_item(self.start); self.add_item(self.stop); self.add_item(self.ssh); self.add_item(self.stats)
        if not self.is_admin and not self.is_shared:
            self.add_item(self.reinstall)

    async def select_callback(self, interaction: discord.Interaction):
        if str(interaction.user.id) != str(self.user_id) and not self.is_admin:
            return await interaction.response.send_message(embed=error('Access Denied','This is not your VPS'), ephemeral=True)
        self.selected = int(self.children[0].values[0])
        await interaction.response.edit_message(embed=await self.create_embed(), view=self)

    async def create_embed(self):
        v = self.vps_list[self.selected]
        cname = v['container_name']
        status = v.get('status','unknown')
        e = create_embed(f'VPS {self.selected+1} - {cname}', f'Status: {status}\nConfig: {v.get("config","Custom")}')
        return e

    async def on_action(self, interaction: discord.Interaction, action: str):
        if str(interaction.user.id) != str(self.user_id) and not self.is_admin:
            return await interaction.response.send_message(embed=error('Access Denied','Not your VPS'), ephemeral=True)
        v = self.vps_list[self.selected]
        cname = v['container_name']
        await interaction.response.defer(ephemeral=True)
        try:
            if action == 'stats':
                cpu = 'N/A'; mem='N/A'; disk='N/A'
                try:
                    # try to fetch status via lxc exec commands
                    cpu = await execute_lxc(f"lxc exec {cname} -- top -bn1 | head -n5 | tr '\n' ';'")
                except Exception:
                    cpu = 'Unavailable'
                await interaction.followup.send(embed=info('Stats', f'CPU: {cpu}\nMem: {mem}\nDisk: {disk}'), ephemeral=True)
            elif action == 'start':
                await execute_lxc(f'lxc start {cname}')
                v['status'] = 'running'; v['suspended']=False; save_json('vps_data.json', vps_data)
                await interaction.followup.send(embed=success('Started', f'{cname} started'), ephemeral=True)
            elif action == 'stop':
                await execute_lxc(f'lxc stop {cname}')
                v['status'] = 'stopped'; save_json('vps_data.json', vps_data)
                await interaction.followup.send(embed=success('Stopped', f'{cname} stopped'), ephemeral=True)
            elif action == 'ssh':
                # create tmate session and DM user (best effort)
                await interaction.followup.send(embed=info('SSH','SSH via tmate not fully implemented in this view. Use /exec or admin tools.'), ephemeral=True)
            elif action == 'reinstall':
                await interaction.followup.send(embed=warning('Reinstall','Use admin create/delete to reinstall in this simplified module.'), ephemeral=True)
        except Exception as e:
            await interaction.followup.send(embed=error('Action failed', str(e)), ephemeral=True)
