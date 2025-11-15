# CrystalClouds Discord LXC Bot (Modular)
This package contains a modular version of the CrystalClouds LXC management bot.
It provides both prefix `!` commands and slash `/` commands. The implementation is split into modules.

## Quick start
1. Install dependencies:
   ```bash
   python3 -m pip install -r requirements.txt
   ```
2. Create a `.env` file with:
   ```env
   DISCORD_TOKEN=your_token_here
   MAIN_ADMIN_ID=your_discord_id
   DATA_DIR=/path/to/data
   ```
3. Run the bot:
   ```bash
   python3 main.py
   ```

## Files
- `main.py` - Entrypoint and command registration
- `commands.py` - Core command handlers (create, myvps, etc.)
- `views.py` - UI Views (ManageView)
- `lxc_helpers.py` - LXC execution helpers
- `embeds.py` - Embed builders for CrystalClouds branding
- `storage.py` - JSON load/save helpers
- `requirements.txt` - Python deps
