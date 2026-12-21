"""Validate the Cassata bank and build a self-contained MIDI demo with --demo."""
from pathlib import Path
import native_source
import scores
import base64
import struct
import textwrap
import re
import sys
root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
s = native_source.source(fx / 'mint.jsfx')
bank = (fx / 'mint-bank.jsfx-inc').read_text()
for name in re.findall(r'^import (.+)',s,re.M):
    assert (fx/name).exists()
params = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',s,re.M)
assert [int(r[0]) for r in params]==list(range(1,44))
patches={}
for name,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)mint_finish\(\);',bank,re.S):
    values=re.findall(r'ui_param\(([^)]+)\)',body)
    assert len(values)==39 and name not in patches
    for v,(i,default,lo,hi,inc) in zip(values,params):
        assert float(lo)<=float(v)<=float(hi),(name,i,v)
        tick=(float(v)-float(lo))/float(inc)
        assert abs(tick-round(tick))<1e-6,(name,i,v)
    grid=[0]*192
    for row,col,depth in re.findall(r'mint_link\((\d+),(\d+),(-?\d+)\)',body):
        i,j,d=int(row)-1,int(col),int(depth)
        assert 0<=i<12 and 0<=j<16 and 0<abs(d)<=100 and not grid[i*16+j],(name,i,j,d)
        grid[i*16+j]=d
    if name!='Init':
        assert all(any(grid[i:i+16]) for i in range(128,192,16)),name
    patches[name]=(values,grid)
assert len(patches)==35 and patches['Init']==([p[1] for p in params[:39]],[0]*192)
assert s.count('file_mem(0,pf_midi_end(),192)')==2

def demo(source,title,names):
    path=root/'Examples'
    intro,*tracks=(path/(source+'.RPP')).read_text().split('  <TRACK\n')
    intro=re.sub(r'  MARKER .*\n','',intro)
    for i,name in enumerate(names):
        track=re.sub('NAME "[^"]+"',f'NAME "0{i+1}  {name}"',tracks[i])
        values,grid=patches[name]
        state=' '.join(values+['0']*5+['-']*20)
        encoded=base64.b64encode(struct.pack('<193f',6,*grid)).decode()
        data='\n'.join('        '+line for line in textwrap.wrap(encoded,128))
        track=track[:track.index('      BYPASS')]+f'''      BYPASS 0 0 0
      <JS "petit-fours/mint.jsfx" ""
        {state}
      >
      <JS_SER
{data}
      >
      WAK 0 0
    >
'''+track[track.index('    <ITEM'):]
        if title=='CassataGarden':
            track=track.replace('    MAINSEND','    TRACKHEIGHT 154 0 0\n    MAINSEND').replace('WAK 0 0','WAK 0 3')
        elif not i:
            track=track.replace('SHOW 0','SHOW 1')
        intro+='  <TRACK\n'+track
    if len(names)<len(tracks):
        intro+='>\n'
    intro=scores.arrange(title,intro)
    output=path/(title+'.RPP')
    if '--demo' in sys.argv:
        output.write_text(intro)
    assert intro==output.read_text(),title

demo('Scone','CassataGarden',['Pad - Peppermint','Pluck - Lime','Bass - Cocoa'])
demo('CandyRush','CassataRush',['Sugar Sky','Lime Fizz','Velvet Bass','Ice Halo'])
print('Cassata: Init + 34 patches, 4 macro rows, 2 demos')
