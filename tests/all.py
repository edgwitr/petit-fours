"""Run every check. Nobody has to look at anything. Close REAPER first.

python3 -B tests/all.py           all, about three minutes
python3 -B tests/all.py --quick   without REAPER, a few seconds
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
# package.py runs lint.py, products.py, recipes.py and halfband.py itself.
QUICK = ['package.py', 'inventory.py', 'confiserie.py', 'patisserie.py', 'listen_check.py',
         'patch.lua', 'rhythm.lua', 'set_fx.lua', 'track_actions.lua', 'touch.lua', 'stereo.lua', 'favorite_fx.lua', 'fx_flow.lua',
         'extract_media.lua', 'pantry.lua', 'clip_bank.lua', 'clip_capacity.lua', 'clip_performance.lua', 'clip_record.lua', 'clip_manual.lua', 'clip_meter.lua']


def run(name):
    command = ['lua' if name.endswith('.lua') else sys.executable] + (['-B'] if name.endswith('.py') else []) + [f'tests/{name}']
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        if name == 'pantry.lua':
            (folder/'Pantry').mkdir()
            (folder/'Media').mkdir()
            command.append(str(folder))
        if name in ('clip_bank.lua', 'clip_capacity.lua'):
            subprocess.run([sys.executable, '-B', 'tests/empty_clips.py', str(folder/'clips')], cwd=root, capture_output=True)
            command.append(str(folder/'clips'))
        done = subprocess.run(command, cwd=root, capture_output=True, text=True)
    said = (done.stdout+done.stderr).strip().splitlines()
    print(f'{"FAIL" if done.returncode else "ok  "} {name:22}', '\n     '.join(said[-14:] if done.returncode else said[-2:] if name == 'play.py' else said[-1:]), flush=True)
    return not done.returncode


with ThreadPoolExecutor(4) as pool:
    good = list(pool.map(run, QUICK))
if '--quick' not in sys.argv:
    good += [run('reopen.py'), run('play.py')]  # These need the whole machine.
print(f'{sum(good)} passed, {len(good)-sum(good)} failed')
sys.exit(not all(good))
