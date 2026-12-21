"""Report declared controls and demo placements. Run from the repo root."""
import base64
import re
import struct
import subprocess
from collections import defaultdict
from pathlib import Path

import native_source as ns

files = [Path(p) for p in subprocess.check_output(['git', 'ls-files', 'Effects', 'Examples'], text=True).splitlines()]
products = {ns.product_name(p.stem): p for p in files if p.suffix == '.jsfx'}
controls = {name: re.findall(r'^slider\d+:.*', ns.source(p), re.M) for name, p in products.items()}
racks = ns.racks()
voices = {int(i): 'Sugar' if name == 'Oscillator' else name for i, name in
          re.findall(r'^generator\((\d+),"([^"]+)"', (ns.fx/'recipe-stack-rows.jsfx-inc').read_text(), re.M)}
nodes = {}
for row in (ns.fx/'recipe-pastry.jsfx-inc').read_text().splitlines():
    match = re.match(r'node\((\d+),"([^"]+)"', row)
    if match:
        kind = int(match[1])
        nodes[kind] = match[2], 0
    elif row.startswith('inlet('):
        name, count = nodes[kind]
        nodes[kind] = name, count+1


def patch(host, data):
    # Follow the order lists, not stale slots. Count placement even if bypassed.
    if host == 'Patisserie':
        assert data[0] in (2, 3)
        n = int(data[1])
        pos = 4+n
        for _ in range(n):
            k = int(data[pos])
            name, inputs = nodes[k]
            yield name
            pos += 10 + 2*inputs + 68*(k in (11, 12)) + (k == 8)
            pos += 1 + 2*bin(int(data[pos])).count('1')
        assert data[pos] == -2
        return
    if host == 'Charlotte':
        assert data[0] == 15
        data = data[813:]
        lane = data[584:]
        for slot in lane[:16]:
            if slot:
                yield voices[int(lane[16+8*(int(slot)-1)])]
    assert data[0] == 4
    for slot in data[296:320]:
        if slot:
            fx = int(data[8+12*(int(slot)-1)])
            assert 1 <= fx <= len(racks)
            yield racks[fx-1]


direct, nested = defaultdict(set), defaultdict(set)
songs = [p for p in files if p.suffix == '.RPP']
for song in songs:
    text = song.read_text()
    entries = re.findall(r'<JS "petit-fours/(\w+)\.jsfx"([^>]*>\s*(?:<JS_SER[^>]*>)?)', text)
    assert len(entries) == text.count('<JS "petit-fours/'), song
    for name, body in entries:
        host = ns.product_name(name)
        direct[host].add(song.stem)
        if host not in ('Assort', 'Charlotte', 'Patisserie'):
            continue
        if '<JS_SER' not in body:
            print('No stored patch:', song.stem, host)
            continue
        raw = base64.b64decode(body.split('<JS_SER')[1].split('>')[0])
        for unit in patch(host, struct.unpack(f'<{len(raw)//4}f', raw)):
            nested[unit].add(song.stem)

ingredients = nested.keys() - products.keys()
assert ingredients <= set(ns.host_parts('Charlotte').values()) | set(ns.host_parts('Patisserie').values())
assert direct.keys() <= products.keys()
for name in sorted(ingredients):
    songs_using = nested.pop(name)
    print('Ingredient:', name, len(songs_using), 'songs', ', '.join(sorted(songs_using)))
print(len(songs), 'songs,', len(products), 'products,', sum(map(len, controls.values())), 'slider IDs')
print('Direct:', len(direct), 'Nested only:', len(nested.keys()-direct.keys()))
print('No explicit placement:', ', '.join(sorted(products.keys()-direct.keys()-nested.keys())))
print('| Product | IDs | Direct | Nested | Example |')
print('| --- | ---: | ---: | ---: | --- |')
for name in sorted(products):
    a, b = direct[name], nested[name]
    print(f'| {name} | {len(controls[name])} | {len(a)} | {len(b)} | {min(a or b, default="—")} |')
