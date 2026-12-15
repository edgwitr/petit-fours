"""Generate or verify a paired sampler demo with an embedded plucked C4."""
from pathlib import Path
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
    for i,key in enumerate([60,67,63,70,67,63,65,60]):
        text+=f'        E {0 if not i else 240} 90 {key:02x} 60\n        E 720 80 {key:02x} 00\n'
    return text+'      >\n    >\n  >\n'
demo=base[:base.index('  <TRACK')]+track('Slice',[0,60,-12],0)+track('Dusting',[8,60,-12,80],4.8)+'>\n'
out=examples/'Prism.RPP'
if '--demo' in sys.argv:
    out.write_text(demo)
assert out.read_text()==demo
bloom=(root/'Effects/bloom.jsfx').read_text()
for name in ('Borage','Lilac'):
    song=(examples/('Bloom.RPP' if name=='Borage' else 'Lilac.RPP')).read_text()
    values=re.search(r'bloom.jsfx" ""\s+([^\n]+)',song)[1].split()
    preset=bloom.split('ui_entry("'+name+'");')[1].split('ui_end_entry')[0]
    patch=re.findall(r'ui_param\(([^)]+)\)',preset)
    assert values[:len(patch)]==patch
print('Prism sample data and Bloom demo presets OK')
