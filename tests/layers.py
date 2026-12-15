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

# Sweep each of two sustained chords from Opal to the final frame and back.
glass = song.split('  <TRACK')[0]+'''  <TRACK
    NAME "Marble / Wheel"
    VOLPAN 0.7 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      DOCKED 0
'''+fx('marble','Opal')+'''    >
    <ITEM
      POSITION 0
      LENGTH 9.6
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
'''
for chord in [(48,55,62,64),(53,60,64,69)]:
    for note in chord:
        glass+=f'        E 0 90 {note:02x} 57\n'
    for i in range(1,129):
        glass+=f'        E 60 b0 01 {round(127*(1-abs(64-i)/64)):02x}\n'
        if i==116:
            for note in chord:
                glass+=f'        E 0 80 {note:02x} 00\n'
glass+='      >\n    >\n  >\n>\n'
glass_demo=root/'Examples/Marble.RPP'
if '--demo' in sys.argv: glass_demo.write_text(glass)
assert glass_demo.read_text()==glass
print('Marble wheel sweep OK')

for source,name in enumerate(('sugar','dust','marble')):
    code=(Path(__file__).resolve().parents[1]/'Effects'/f'{name}.jsfx').read_text()
    defaults=re.findall(r'^slider[3-7]:([^<]+)',code,re.M)
    row=re.search(r'ui_layer_controls\(([^)]+)\)',code)[1].split(',')
    assert row[1:]==defaults and len(defaults)==5, name
    assert f'pf_layer_sample({source},' in code and 'loop(voices' not in code
assert 'bank=pf_reserve(pf_table_cells())' in code
print('Layer sources and reset values OK')
