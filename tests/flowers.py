"""Generate or verify a paired sampler demo with an embedded plucked C4."""
from pathlib import Path
import scores
import base64, math, re, struct, sys, textwrap

root=Path(__file__).resolve().parents[1]
examples=root/'Examples'
base=(examples/'Sesame.RPP').read_text()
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
    label="Tart" if name=="Slice" else name
    text=base[base.index('  <TRACK'):base.index('      BYPASS')]
    text=re.sub('NAME .*',f'NAME "{label}"',text)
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
print('Prism sampler demo OK')
