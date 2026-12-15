"""Generate or verify a paired sampler demo with an embedded plucked C4."""
from pathlib import Path
import scores
import base64, math, re, struct, sys, textwrap

root=Path(__file__).resolve().parents[1]
examples=root/'Examples'
base=(examples/'Souffle.RPP').read_text()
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
demo=base[:base.index('  <TRACK')]+track('Slice',[0,60,-12],0)+track('Dusting',[8,60,-12,80],4.8)+'>\n'
out=examples/'Prism.RPP'
if '--demo' in sys.argv:
    out.write_text(demo)
assert out.read_text()==demo
bloom=(root/'Effects/bloom.jsfx').read_text()
params=re.findall(r'^slider(\d+):[^<]+<([^,]+),([^,]+),([\d.]+)',bloom,re.M)
assert len(params)==53
patches={}
for name,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',bloom,re.S):
    patch=re.findall(r'ui_param\(([^)]+)\)',body)
    assert len(patch)==52
    for value,(i,lo,hi,step) in zip(patch,params):
        assert float(lo)<=float(value)<=float(hi),(name,i)
        tick=(float(value)-float(lo))/float(step)
        assert abs(tick-round(tick))<1e-6
    patches[name]=patch
assert set(int(v[4]) for v in patches.values())==set(range(6))
for title,name in [('Bloom','Borage'),('Lilac','Lilac'),('Unfold','Init')]:
    path=examples/(title+'.RPP')
    template=(examples/'Bloom.RPP').read_text()
    song=template.replace('Bloom / Borage','Bloom / '+('Unfold' if name=='Init' else name))
    state=' '.join(patches[name]+['0']+['-']*11)
    song=re.sub(r'(bloom.jsfx" ""\n        )[^\n]+',lambda m:m[1]+state,song)
    song=scores.arrange(title,song)
    if '--demo' in sys.argv:
        path.write_text(song)
    assert path.read_text()==song,title
print('Prism, Bloom presets, six algorithms and three demos OK')
