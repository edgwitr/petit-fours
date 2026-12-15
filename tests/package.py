"""Check independent JSFX installation and the tracked distribution."""
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
files = set(subprocess.check_output(
    ['git', 'ls-files', '-z'], cwd=root, text=True).split('\0'))
for name in files:
    assert not name.endswith(('.ini', '.ReaperThemeZip', '-check.jsfx')), name
    assert not name.startswith('Actions/live/'), name

fx = root / 'Effects'
modules = {Path(name).name for name in files if name.endswith('.jsfx')}
studio = (root/'Actions/Petit Fours Studio.lua').read_text()
catalog = re.findall(r'\{"(\w+)","[^"]+","(\w+)","."\}', studio.split('local names={}')[0])
assert {key+'.jsfx' for label,key in catalog} == modules
assert all(label.lower()==key for label,key in catalog)
for name in modules:
    source = (fx / name).read_text()
    label = Path(name).stem.capitalize()
    assert source.splitlines()[0] == 'desc:Petit Fours - '+label, name
    assert re.search(r'ui_begin\(\d+,\d+,"'+label.upper()+'"', source), name
    for part in re.findall(r'^import (\S+)', source, re.M):
        assert part.endswith('.jsfx-inc') and 'Effects/' + part in files, (name, part)
for demo in (root / 'Examples').glob('*.RPP'):
    for ref in re.findall(r'<JS "([^"]+)"', demo.read_text()):
        assert ref in {'petit-fours/' + name for name in modules}, (demo, ref)
print(len(modules), 'standalone JSFX, dependencies and demo references checked')
