"""Rebuild generated standalone files in isolation and check all consumers."""
from dataclasses import replace
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(root/'tools'))
from standalone import sources
from fx import products, mapped, processors
from product import sift, panels, render_panel

# Each generated rack call and standalone must reference the same DSP entry
# point, with no dummy arguments or serialized IDs passed to the processor.
assert set(processors) == {p.name for p in mapped}
assert len(set(processors.values())) == len(mapped)
fx = root/'Effects'
slots = (fx/'fx-map.jsfx-inc').read_text()
for i,p in enumerate(mapped,33):
    fn = processors[p.name]
    source = (fx/(p.name.lower()+'.jsfx')).read_text()
    imports = re.findall(r'^import (\S+)', source, re.M)
    lib = '\n'.join((fx/name).read_text() for name in imports)
    params = re.findall(r'function '+fn+r'\(([^)]+)\)',lib)
    assert len(params) == 1 and len(params[0].split(',')) == 3+p.count+p.sidechain, p.name
    assert f'fx.{fn}(0,spl0,spl1,' in source, p.name
    assert f't=={i} ? this.{fn}(b,l,r,' in slots, p.name

# The generated stereo panels and rack share a single call signature.
rack = (fx/'assort.jsfx-inc').read_text()
for p in sources.values():
    if not p.family:
        continue
    lib = (fx/(p.family+'.jsfx-inc')).read_text()
    params = re.findall(r'function '+p.processor+r'\(([^)]+)\)',lib)
    assert len(params)==1, p.name
    assert len(params[0].split(','))==len(p.call().split(',')), p.name
    assert 'fx.'+p.call() in p.render(), p.name
    assert p.family+'.'+p.call(True) in rack, p.name

for change in (dict(inputs=(1,1)), dict(presets=(('Invalid',0,15,100,0),)),
               dict(presets=(('Invalid',2400,15,100,3),))):
    try:
        render_panel(replace(sift, **change), panels[0][1])
    except AssertionError:
        continue
    raise AssertionError(change)

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    filenames = {p.name.lower()+'.jsfx' for p in [*products,*sources.values()]}
    assert filenames == {p.name for p in fx.glob("*.jsfx") if not p.name.endswith("-check.jsfx")}
    for name in ('tools', 'src', 'Effects'):
        shutil.copytree(root/name, work/name, ignore=shutil.ignore_patterns(*filenames, '*-check.jsfx'))
    (work/'Actions').mkdir()
    studio = Path('Actions/Petit Fours Studio.lua')
    shutil.copyfile(root/studio, work/studio)
    # Even without the distribution files, all downstream generators must work.
    for tool in ('catalog','rack','patisserie'):
        subprocess.run([sys.executable,'-B',f'tools/{tool}.py','--check'], cwd=work, check=True)
    subprocess.run([sys.executable,'-B','tools/build.py'],cwd=work,check=True)
    for name in filenames:
        assert (work/'Effects'/name).read_bytes() == (root/'Effects'/name).read_bytes(), name
print(len(filenames), 'standalones rebuilt byte-for-byte from source')
