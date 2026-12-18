"""Validate shipped EEL definitions without a compiler or build directory."""
from native_source import fx, source
import re

paths = sorted(p for p in fx.glob('*.jsfx') if not p.name.endswith('-check.jsfx'))
for path in paths:
    text=source(path)
    assert text.splitlines()[0]=='desc:Petit Fours - '+path.stem.capitalize(), path
    for lib in re.findall(r'include\("([^"]+)"\)',text):
        assert (fx/lib).is_file(),lib
    slots={int(n) for n in re.findall(r'^slider(\d+):',text,re.M)}
    skipped={21,22,23,24,25,26} if path.stem=="charlotte" else set()
    assert slots==set(range(1,max(slots)+1))-skipped and max(slots)<=64,path
    for n in re.findall(r'<\? (?:voice_)?knob\((\d+),',text):
        assert int(n) in slots,path
    for label,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',text,re.S):
        for i,value in enumerate(re.findall(r'ui_param\(([-.\d]+)\)',body),1):
            lo,hi=re.search(rf'^slider{i}:[^<]+<([^,]+),([^,]+),',text,re.M).groups()
            assert float(lo)<=float(value)<=float(hi),(path,label,i)
print(len(paths),'native product names, interfaces and presets OK')
