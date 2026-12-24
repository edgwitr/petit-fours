"""Smoke-test local REAPER generators without installing or loading any effects."""
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile

from native_source import fx, PRODUCTS

tests = Path(__file__).resolve().parent
cases = [
    'piano_attack', 'piano_load', 'physical 48000', 'physical 96000',
    'standalone', 'midi', 'load', 'source_parity HEAD', 'charlotte_groups',
    'charlotte_automation', 'charlotte_sift_undo', 'charlotte_gui',
    'charlotte_gui --light', 'assort_gui', 'assort_gui --stripe', 'cinnamon',
    'mint_gui', 'sprout_gui',
]


def snapshot():
    return {p.name: p.stat().st_mtime_ns for p in fx.iterdir() if p.is_file()}


def check(case, folder):
    name, *args = case.split()
    output = subprocess.check_output(
        [sys.executable, '-B', tests/(name+'.py'), *args], cwd=tests.parent,
        env=dict(os.environ, TMPDIR=str(folder)), text=True)
    paths = [Path(line) for line in output.splitlines() if line.endswith('.RPP')]
    assert paths, case
    local = paths[0].parent/'Effects'
    assert local.parent.parent.resolve() == folder.resolve() and local.is_dir(), local
    used = set()
    for path in paths:
        text = path.read_text()
        assert path.parent == local.parent
        assert 'MAINSEND 0' in text or name == 'piano_attack', case
        refs = re.findall(r'<JS "([^"]+)"', text)
        assert refs and all(Path(ref).name == ref for ref in refs), case
        used.update(refs)
    assert used == {p.name for p in local.glob('*.jsfx')}, case
    if name == 'standalone':
        assert len(used) == len(PRODUCTS)
    for path in local.iterdir():
        for ref in re.findall(r'(?:^\s*import\s+|include\(")([^"\s]+)', path.read_text(), re.M):
            assert (local/ref).read_bytes() == (fx/ref).read_bytes(), (case, ref)
    return local


before = snapshot()
with tempfile.TemporaryDirectory(prefix='PF projects ') as tmp:
    for case in cases:
        first = check(case, Path(tmp))
        assert first != check(case, Path(tmp))
        assert snapshot() == before, case
print(len(cases), 'local project cases generated twice, installed Effects unchanged')
