"""Report host mappings, dependencies, state, presets and demo placements. Run from the repo root."""
import base64
import re
import struct
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

import charlotte
import native_source as ns
from patisserie import honey_steps, records

files = [Path(p) for p in subprocess.check_output(['git', 'ls-files', 'Effects', 'Examples'], text=True).splitlines()]
products = {ns.product_name(p.stem): p for p in files if p.suffix == '.jsfx'}
controls = {name: re.findall(r'^slider\d+:.*', ns.source(p), re.M) for name, p in products.items()}
racks = ns.racks()
# Map host-local ingredients back to their public products. Oscillator,
# Cinnamon and Oat are not standalone titles. Keep rack modulators separate.
voices = {int(v.split()[0]):title for title,_,_,_,v,_ in ns.catalog if v!='—'}
pastry = {int(p.split()[0]):title for title,_,_,_,_,p in ns.catalog if p!='—'}
inputs = {}
for row in (ns.fx/'recipe-pastry.jsfx-inc').read_text().splitlines():
    match = re.match(r'node\((\d+),"([^"]+)"', row)
    if match:
        kind = int(match[1])
        inputs[kind] = 0
    elif row.startswith('inlet('):
        inputs[kind] += 1


def patch(host, data):
    # Follow the order lists, not stale slots. Count placement even if bypassed.
    if host == 'Patisserie':
        version, n = data[0], int(data[1])
        assert version in (4,5,6), version
        # v5 added two extra Plate connections. v6 changed the output
        # meaning of some saved ports, not the row lengths.
        pos = 2+n+2*(3 if version>=5 else 1)
        for _ in range(n):
            k = int(data[pos])
            yield pastry[k]
            pos += 10 + 2*inputs[k] + 68*(k in (11, 12)) + (k == 8)
            pos += 1 + 2*bin(int(data[pos])).count('1')
        assert data[pos] == -2
        return
    if host == 'Charlotte':
        assert data[0] == 16
        order = data[charlotte.LANE:charlotte.ROWS]
        rows = data[charlotte.ROWS:charlotte.LINKS]
        data = data[charlotte.RACK:]
        for slot in order:
            if slot:
                yield voices[int(rows[8*(int(slot)-1)])]
    assert data[0] == 4
    for slot in data[296:320]:
        if slot:
            fx = int(data[8+12*(int(slot)-1)])
            assert 1 <= fx <= len(racks)
            yield racks[fx-1]


# Demos may contain neither host. Exercise both readers on small fixtures.
assert list(patch('Patisserie',honey_steps)) == [
    'Poppy','Millet','Tapioca','Tapioca','Scoop','Molasses','Sugar']
for version in (5,6):
    graph = records([[8,0,0,0,75,25,0,0,5,1,0.5,50]],version=version)
    assert list(patch('Patisserie',graph)) == ['Churro']
state = charlotte.empty()
state[charlotte.LANE] = 3
state[charlotte.ROWS+16] = 7
assert list(patch('Charlotte',state)) == ['Tart']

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

assert (direct.keys() | nested.keys()) <= products.keys()
assert set(products) == set(ns.STEMS)
dependencies = {name: {p.name for p in ns.libraries(path.name,path.read_text())}
                for name,path in products.items()}
reach = Counter(lib for deps in dependencies.values() for lib in deps)
hosts = {}
for title,stem,role,r,v,p in ns.catalog:
    hosts[title] = ''.join(tag for tag,used in (
        ('R',r[0].isdigit()),('M',r=='変調'),('C',v!='—'),('P',p!='—')) if used) or '—'
assert {name for name,cols in hosts.items() if 'R' in cols} == set(racks)
serialized = {name for name,path in products.items() if '@serialize' in path.read_text()}
banks = {name for name,path in products.items() if path.with_suffix('.jsfx.rpl') in files}
print('Host combinations (R rack, M modulator, C Charlotte GEN, P Patisserie):',sorted(Counter(hosts.values()).items()))
print('Libraries:',len(reach),'single consumer:',sum(n==1 for n in reach.values()))
print('Most shared:',sorted(reach.items(),key=lambda item:(-item[1],item[0]))[:10])
print('Serialize:',len(serialized),'RPL:',len(banks),'both:',sorted(banks & serialized))
print(len(songs), 'songs,', len(products), 'products,', sum(map(len, controls.values())), 'slider IDs')
print('Direct:', len(direct), 'Nested only:', len(nested.keys()-direct.keys()))
print('No explicit placement:', ', '.join(sorted(products.keys()-direct.keys()-nested.keys())))
print('| Product | Hosts | IDs | Libraries | Serialize | RPL | Direct | Nested | Example |')
print('| --- | --- | ---: | ---: | --- | --- | ---: | ---: | --- |')
for name in sorted(products):
    a, b = direct[name], nested[name]
    print(f'| {name} | {hosts[name]} | {len(controls[name])} | {len(dependencies[name])} | '
          f'{"yes" if name in serialized else "—"} | {"yes" if name in banks else "—"} | {len(a)} | {len(b)} | {min(a or b, default="—")} |')
