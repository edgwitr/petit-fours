"""Rebuild the playable layer demo with --demo; otherwise check it."""
from pathlib import Path
import native_source
import scores
import re
import sys

root = Path(__file__).resolve().parents[1]
def fx(kind, preset, table=0):
    code = native_source.source(root/'Effects'/f'{kind}.jsfx')
    bank = dict(re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',code))
    controls = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),',code,re.M)
    for name,body in bank.items():
        values = re.findall(r'ui_param\((.*?)\)',body)+['0']
        if kind=='cinnamon': values+=['0']
        if kind=='milk': values+=['50']
        # Old demo files keep a zero in the former Theme slot.
        assert len(values)==len(controls)+1
        for slot,default,lo,hi in controls:
            v=values[int(slot)-1]
            assert float(lo)<=float(v)<=float(hi)
            if name=='Init': assert v==default
        if name==preset:
            if kind=='cinnamon': values[8]=str(table)
            patch=' '.join(values+['-']*(64-len(values)))
    return f'''      BYPASS 0 0 0
      <JS "petit-fours/{kind}.jsfx" ""
        {patch}
      >
      WAK 0 0
'''

song='<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 100 4 4\n'
# Milk Out (parameter 5) moves Churro Position. No continuous test tone.
cinnamon=fx('cinnamon','Init')
moving=fx('milk','Tide')+cinnamon.replace('      WAK', '''      <PROGRAMENV 0 0
        PARAMBASE 0
        PLINK 1 0:-1 5 0
      >
      WAK''')
for i,parts in enumerate([cinnamon,moving,moving+fx('flour','Init')]):
    title=['Churro','Milk to Churro','Milk to Churro + Puff'][i]
    song+=f'''  <TRACK
    NAME "Praline / {title}"
    VOLPAN 0.7 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW {1 if i==2 else 0}
      LASTSEL 0
      DOCKED 0
'''+parts+'''    >
'''
    for bar in range(2 if i==2 else 1):
        song+=f'''    <ITEM
      POSITION {(i+bar)*2.4:.1f}
      LENGTH 2.4
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
'''
        song+=scores.praline
        song+='      >\n    >\n'
    song+='  >\n'
song+='>\n'
demo=root/'Examples/Praline.RPP'
if '--demo' in sys.argv: demo.write_text(song)
assert demo.read_text()==song
print('Praline and layer banks OK')

# Sweep each of two sustained chords from Opal to the final frame and back.
glass = song.split('  <TRACK')[0]+'''  <TRACK
    NAME "Churro / Wheel"
    VOLPAN 0.7 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      DOCKED 0
'''+fx('cinnamon','Opal')+'''    >
    <ITEM
      POSITION 0
      LENGTH 9.6
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
'''
glass+=scores.cinnamon
glass+='      >\n    >\n  >\n>\n'
glass_demo=root/'Examples/Churro.RPP'
if '--demo' in sys.argv: glass_demo.write_text(glass)
assert glass_demo.read_text()==glass
print('Churro wheel sweep OK')

for source,name in enumerate(('flour','cinnamon'),1):
    code=native_source.source(Path(__file__).resolve().parents[1]/'Effects'/f'{name}.jsfx')
    defaults=re.findall(r'^slider[3-7]:([^<]+)',code,re.M)
    assert len(defaults)==5 and code.count('<? layer_controls(')==1, name
    assert f'pf_layer_sample({source},' in code and 'loop(voices' not in code
recipe=(root/'Effects/recipe.jsfx-inc').read_text().split('function layer_controls(y)')[1].split('function initial')[0]
assert re.findall(r'knob\((\d+),',recipe)==list('34567')
assert 'bank=pf_reserve(pf_table_cells())' in code
print('Layer sources and reset values OK')

# The cake is the oscillator itself. Sweep the whole shape with MIDI CC1.
cake=glass.replace('Churro / Wheel','Petit Fours / Candles')
cake=cake.replace(fx('cinnamon','Opal'),fx('cinnamon','Opal',5).replace('9 0 370','0 0 370'))
drums=(root/'Examples/Marbling.RPP').read_text().split('  <TRACK\n')[-1]
cake=scores.arrange('Candles',cake.removesuffix('>\n')+'  <TRACK\n'+drums)
cake_demo=root/'Examples/Candles.RPP'
if '--demo' in sys.argv: cake_demo.write_text(cake)
assert cake_demo.read_text()==cake
print('Candles bank and wheel sweep OK')


duet=(root/'Examples/Counterpoint.RPP').read_text()
for name in ('truffle','torte'):
    code=native_source.source(root/'Effects'/f'{name}.jsfx')
    assert 'import layer-voice.jsfx-inc' in code and 'pf_layer_begin(0)' in code
    assert not re.search(r'\bui_[xy]\s*=',code.split('@gfx')[1])
    patches=[re.findall(r'ui_param\((.*?)\)',body) for body in
             re.findall(r'ui_entry\("[^"]+"\);(.*?)ui_end_entry',code,re.S)]
    rows=re.findall(r'<JS "petit-fours/'+name+r'\.jsfx" ""\s+([^\n]+)',duet)
    assert len(rows)==(1 if name=='truffle' else 2)
    assert all(row.split() in patches for row in rows)
    if name=='truffle':
        assert all(all(0<=int(v)<=i for i,v in enumerate(values[19:],1)) for values in patches)
print('Counterpoint patches and FM destinations OK')


# A generator must be callable in a host that has no instrument UI or MIDI pool.
for lib,host in [('fm','truffle'),('additive','torte'),('grain','capture')]:
    src=(root/'Effects'/f'{lib}.jsfx-inc').read_text()
    code=re.sub(r'//.*','',src)
    assert not re.search(r'\b(?:slider\d*|midirecv|midisend|spl[01]|pf_layer_\w+|gfx_\w+|ui_\w+)\b',code),lib
    parent=(root/'Effects'/(host+('.jsfx-inc' if host=='capture' else '.jsfx'))).read_text()
    assert f'function pf_{lib}_tick(' in code and f'pf_{lib}_tick(' in parent,lib
print('FM, additive and grain generators independent of UI and MIDI OK')
