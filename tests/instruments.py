"""Play one note on every instrument in REAPER and check that it sounds, ends and does not clip.
Run this after changing a shared module: it finds a host that no longer compiles.

python3 -B tests/instruments.py [name ...]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
"""
import re
import sys

from native_source import fx
from rendered import render

LOW = {'bonbon-bass': 33, 'bonbon-contrabass': 33, 'bonbon-cello': 48, 'bonbon-kick': 36,
       'bonbon-snare': 38, 'bonbon-hat': 46, 'bonbon-cymbal': 49}


def peak(name):
    source = (fx/f'{name}.jsfx').read_text()
    values = ' '.join(re.findall(r'^control\(\d+,"[^"]*",(-?[\d.]+)', source, re.M))
    key = LOW.get(name, 60)
    left, right = render(name, values, [(0.1, 0x90, key, 100), (1.1, 0x80, key, 0)], 1.5, 48000)
    return name, max(map(abs, left+right))


names = sys.argv[1:] or sorted(path.stem for path in fx.glob('bonbon-*.jsfx'))
results = [peak(name) for name in names]
for name, top in results:
    print(f'{name:20} peak {top:.3f}')
wrong = [name for name, top in results if not 0.005 < top < 0.99]
assert not wrong, wrong
print(f'{len(names)} instruments sound: PASS')
