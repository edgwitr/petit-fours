"""Validate the Mint bank and build a self-contained MIDI demo with --demo."""
from pathlib import Path
import re
import sys
root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
s = (fx / 'mint.jsfx').read_text()
bank = (fx / 'mint-bank.jsfx-inc').read_text()
for name in re.findall(r'^import (.+)',s,re.M):
    assert (fx/name).exists()
params = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',s,re.M)
assert [int(r[0]) for r in params] == list(range(1,41))
patches = {}
for name,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',bank,re.S):
    rows = re.findall(r'mint_(\w+)_params\(([^)]+)\)',body)
    assert [k for k,v in rows] == ['osc','osc','filter','env','env','motion']+['route']*4
    values = ','.join(v for k,v in rows).split(',')
    assert len(values)==39
    for v,(i,default,lo,hi,inc) in zip(values,params):
        assert float(lo)<=float(v)<=float(hi),(name,i,v)
        tick=(float(v)-float(lo))/float(inc)
        assert abs(tick-round(tick))<1e-6,(name,i,v)
    assert name not in patches and values not in patches.values()
    patches[name]=values
assert patches['Init']==[p[1] for p in params[:-1]]
assert len(patches)==31
songs=['Pad - Peppermint','Pluck - Lime','Bass - Cocoa']
def project():
    intro,*tracks=(root/'Examples/Sprout.RPP').read_text().split('  <TRACK\n')
    assert len(tracks)==3
    for i,(track,name) in enumerate(zip(tracks,songs)):
        track=re.sub('NAME "[^"]+"',f'NAME "0{i+1}  {name}"',track)
        state=' '.join(patches[name]+['0']+['-']*24)
        track=track[:track.index('      BYPASS')]+f'''      BYPASS 0 0 0
      <JS "dotfiles/mint.jsfx" ""
        {state}
      >
      WAK 0 0
    >
'''+track[track.index('    <ITEM'):]
        if not i:
            track=track.replace('SHOW 0','SHOW 1')
        intro+='  <TRACK\n'+track
    return intro
demo=root/'Examples/MintGarden.RPP'
if '--demo' in sys.argv:
    demo.write_text(project())
assert demo.read_text()==project()
print('31 patches including Init and three MIDI tracks verified')
