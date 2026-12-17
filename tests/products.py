"""Validate shipped EEL definitions without a compiler or build directory."""
from native_source import fx, source, racks
import re

names = racks()
paths = sorted(p for p in fx.glob('*.jsfx') if not p.name.endswith('-check.jsfx'))
studio = (fx.parent/'Actions/Petit Fours Studio.lua').read_text()
entries = [line for line in studio.splitlines() if line.startswith('register({')]
keys,orders=set(),set()
for path in paths:
    text=source(path)
    _,marker,order,key,role,*ports=text.splitlines()[1].split(' | ')[0].split()
    assert marker=='Studio' and key not in keys and order not in orders, path
    caption = text.splitlines()[1].split(' | ')[1]
    entry = entries[int(order)-1]
    assert entry.startswith(f'register({{"{path.stem.capitalize()}","{caption}","{path.stem}","{key}"}},"{role}",'),path
    keys.add(key); orders.add(order)
    assert (role=='fx')==(path.stem.capitalize() in names), path
    for lib in re.findall(r'include\("([^"]+)"\)',text):
        assert (fx/lib).is_file(),lib
    slots={int(n) for n in re.findall(r'^slider(\d+):',text,re.M)}
    assert slots==set(range(1,len(slots)+1)) and len(slots)<=64,path
    for n in re.findall(r'<\? (?:voice_)?knob\((\d+),',text):
        assert int(n) in slots,path
    for label,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',text,re.S):
        for i,value in enumerate(re.findall(r'ui_param\(([-.\d]+)\)',body),1):
            lo,hi=re.search(rf'^slider{i}:[^<]+<([^,]+),([^,]+),',text,re.M).groups()
            assert float(lo)<=float(value)<=float(hi),(path,label,i)
print(len(paths),'native product interfaces, presets and Studio shortcuts OK')
