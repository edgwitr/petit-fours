"""Rebuild the playable layer demo with --demo; otherwise check it."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1]
def fx(kind, preset):
    code = (root/'Effects'/f'{kind}.jsfx').read_text()
    bank = dict(re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',code))
    controls = re.findall(r'^slider\d+:([^<]+)<([^,]+),([^,]+),',code,re.M)
    for name,body in bank.items():
        values = re.findall(r'ui_param\((.*?)\)',body)+['0']
        assert len(values)==len(controls)
        for v,(default,lo,hi) in zip(values,controls):
            assert float(lo)<=float(v)<=float(hi)
            if name=='Init': assert v==default
        if name==preset: patch=' '.join(values+['-']*(64-len(values)))
    return f'''      BYPASS 0 0 0
      <JS "petit-fours/{kind}.jsfx" ""
        {patch}
      >
      WAK 0 0
'''

song='<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 100 4 4\n'
layers=[('sugar','Marzipan'),('dust','Init')]
for i,parts in enumerate([layers[:1],layers[1:],layers]):
    title=['Sugar','Dust','Sugar + Dust'][i]
    song+=f'''  <TRACK
    NAME "Praline / {title}"
    VOLPAN 0.7 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW {1 if i==2 else 0}
      LASTSEL 0
      DOCKED 0
'''+''.join(fx(*part) for part in parts)+'''    >
'''
    for bar in range(2 if i==2 else 1):
        song+=f'''    <ITEM
      POSITION {(i+bar)*2.4:.1f}
      LENGTH 2.4
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
'''
        for note,vel in zip([60,67,71,74,72,67,64,67],[100,60,82,60,96,64,82,60]):
            song+=f'        E 0 90 {note:02x} {vel:02x}\n        E 480 80 {note:02x} 00\n'
        song+='      >\n    >\n'
    song+='  >\n'
song+='>\n'
demo=root/'Examples/Praline.RPP'
if '--demo' in sys.argv: demo.write_text(song)
assert demo.read_text()==song
print('Praline and layer banks OK')
