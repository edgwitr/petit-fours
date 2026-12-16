"""Rebuild generated standalone files in isolation and check all consumers."""
from dataclasses import replace
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(root/'tools'))
from fx import products
from product import sift, filters, render_filter

for change in (dict(inputs=(1,1)), dict(presets=(('Invalid',0,15,100,0),)),
               dict(presets=(('Invalid',2400,15,100,3),))):
    try:
        render_filter(replace(sift, **change), filters[0][1])
    except AssertionError:
        continue
    raise AssertionError(change)

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    filenames = {p.name.lower()+'.jsfx' for p in products}
    for name in ('tools', 'src', 'Effects'):
        shutil.copytree(root/name, work/name, ignore=shutil.ignore_patterns(*filenames, '*-check.jsfx'))
    (work/'Actions').mkdir()
    studio = Path('Actions/Petit Fours Studio.lua')
    shutil.copyfile(root/studio, work/studio)
    # Even without the distribution files, all downstream generators must work.
    for tool in ('catalog','rack','patisserie','voice'):
        subprocess.run([sys.executable,'-B',f'tools/{tool}.py','--check'], cwd=work, check=True)
    subprocess.run([sys.executable,'-B','tools/build.py'],cwd=work,check=True)
    for name in filenames:
        assert (work/'Effects'/name).read_bytes() == (root/'Effects'/name).read_bytes(), name
print(len(products), 'standalones rebuilt byte-for-byte from source')
