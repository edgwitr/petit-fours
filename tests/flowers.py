"""Generate or verify a paired sampler demo with an embedded plucked C4."""
from pathlib import Path
import native_source
import scores
import base64, math, re, struct, sys, textwrap

root=Path(__file__).resolve().parents[1]
examples=root/'Examples'
base=(examples/'Wafer.RPP').read_text()
rate=16000
n=rate//2
def pluck(i):
    t=i/rate
    a=2*math.pi*261.625565*t
    return min(1,300*t)*math.exp(-7*t)*(.6*math.sin(a)+.2*math.sin(2*a)+.15*math.sin(4.02*a))
wave=[n,rate]+[pluck(i) for i in range(n)]
data=base64.b64encode(struct.pack(f'<{n+2}f',*wave)).decode()
chunk='      <JS_SER\n'+''.join('        '+x+'\n' for x in textwrap.wrap(data,128))+'      >\n'
def track(name,values,offset):
    text=base[base.index('  <TRACK'):base.index('      BYPASS')]
    text=re.sub('NAME .*',f'NAME "{name}"',text)
    text+=f'      BYPASS 0 0 0\n      <JS "petit-fours/{name.lower()}.jsfx" ""\n        '
    text+=' '.join(map(str,values+['-']*(64-len(values))))+'\n      >\n'+chunk+'      WAK 0 0\n    >\n'
    text+=base[base.index('    <ITEM'):base.index('        E ')]
    text=text.replace('POSITION 0',f'POSITION {offset}').replace('LENGTH 9.6','LENGTH 4.8')
    text+=scores.prism
    return text+'      >\n    >\n  >\n'
demo=base[:base.index('  <TRACK')]+track('Slice',[0,60,-12],0)+track('Granita',[8,60,-12,80],4.8)+'>\n'
out=examples/'Prism.RPP'
if '--demo' in sys.argv:
    out.write_text(demo)
assert out.read_text()==demo
bloom=native_source.source(root/'Effects/bloom.jsfx')
params=re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',bloom,re.M)
assert len(params)==61
mint=native_source.source(root/'Effects/mint.jsfx')
common=re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',mint,re.M)
for i in range(43):
    if i not in (0,6):
        assert params[i]==common[i]
    else:
        assert params[i][1]==common[i][1]
assert bloom.count('file_mem(0,pf_midi_end(),324)')==2
bank=(root/'Effects/bloom-bank.jsfx-inc').read_text()
patches={}
for name,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)bl_finish\(\);',bank,re.S):
    patch=re.findall(r'ui_param\(([^)]+)\)',body)
    patch[39:39]=['0']*4
    assert len(patch)==60 and name not in patches
    for value,(i,default,lo,hi,step) in zip(patch,params):
        assert float(lo)<=float(value)<=float(hi),(name,i)
        tick=(float(value)-float(lo))/float(step)
        assert abs(tick-round(tick))<1e-6
    grid=[0]*324
    for row,col,d in re.findall(r'bl_link\((\d+),(\d+),(-?\d+)\)',body):
        i,j,v=int(row)-1,int(col),int(d)
        assert 0<=i<12 and 0<=j<27 and 0<abs(v)<=100 and not grid[27*i+j]
        grid[27*i+j]=v
    if name!='Init':
        assert all(any(grid[i:i+27]) for i in range(216,324,27))
    patches[name]=patch,grid
assert patches['Init']==([r[1] for r in params[:-1]],[0]*324)
assert set(int(v[54]) for v,g in patches.values())==set(range(6))
for title,name in [('Bloom','Borage'),('Lilac','Lilac'),('Unfold','Unfold'),('Assort','Borage')]:
    path=examples/(title+'.RPP')
    template=path.read_text() if title=='Assort' else (examples/'Bloom.RPP').read_text()
    song=template.replace('Bloom / Borage','Bloom / '+name)
    values,grid=patches[name]
    state=' '.join(values+['0']+['-']*3)
    data=base64.b64encode(struct.pack('<325f',7,*grid)).decode()
    chunk='      <JS_SER\n'+''.join('        '+x+'\n' for x in textwrap.wrap(data,128))+'      >\n'
    song=song[:song.index('bloom.jsfx" ""')]+ 'bloom.jsfx" ""\n        '+state+'\n      >\n'+chunk+song[song.index('      WAK'):]
    if title=='Lilac':
        song=song.replace('    MAINSEND','    TRACKHEIGHT 154 0 0\n    MAINSEND')
        song=song.replace('SHOW 1','SHOW 0').replace('WAK 0 0','WAK 0 3')
    song=scores.arrange(title,song)
    if '--demo' in sys.argv:
        path.write_text(song)
    assert path.read_text()==song,title
print('Prism, Bloom presets, six algorithms and four demos OK')
