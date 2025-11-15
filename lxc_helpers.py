import shlex, asyncio, logging, subprocess
logger = logging.getLogger('crystalclouds_lxc')

async def execute_lxc(cmd, timeout=120):
    """Execute a shell LXC command asynchronously and return stdout as string."""
    args = shlex.split(cmd)
    proc = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        raise Exception('Command timed out')
    if proc.returncode != 0:
        err = stderr.decode().strip()
        raise Exception(err or 'LXC command failed')
    return stdout.decode().strip()

def run_sync(cmd):
    """Run a synchronous command (for uptime, top parsing)"""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc.stdout

async def container_status(name):
    try:
        out = await execute_lxc(f'lxc info {name}')
        for line in out.splitlines():
            if line.startswith('Status: '):
                return line.split(': ',1)[1].strip()
        return 'Unknown'
    except Exception:
        return 'Unknown'
