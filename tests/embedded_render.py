"""After embedded_ir.py --check and closing REAPER, prepare a third, uninstrumented run."""
from pathlib import Path
import re
import shutil
import sys
import wave

root=Path(sys.argv[1]).resolve()
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
out=root/'embedded'
assert (root/'PF-LAB-ONLY').exists()
if '--check' in sys.argv:
    assert (out/'phase').read_text()=='rendered'
    for name,hz,mono in [('stereo',48000,False),('mono',48000,True),('double',96000,False)]:
        with wave.open(str(out/('render'+name+'.wav')),'rb') as f:
            assert f.getframerate()==hz and f.getsampwidth()==3
            raw=f.readframes(hz)
        values=[int.from_bytes(raw[i:i+3],'little',signed=True) for i in range(0,len(raw),3)]
        first=next(i for i,x in enumerate(values) if abs(x)>10)
        x=values[first:first+10]
        print(name,first,x)
        assert x[0]>0 and (x[1]==x[0] if mono else abs(2*x[1]+x[0])<=2)
        assert abs(x[2] / x[0] - (.625 if hz==96000 else .75 if mono else .25))<.001
    sys.exit()

assert (out/'phase').read_text()=='done'
repo=Path(__file__).resolve().parents[1]
for p in (repo/'Effects').glob('*.jsfx*'):
    shutil.copy(p,root/'Effects/petit-fours')
(root/'Effects/test-click.jsfx').write_text('''desc:Test click
@init
i=0;
@sample
spl0=spl1=i==12000 ? .25 : 0;
i+=1;
''')
state=re.search(r'<JS_SER\s+[^>]+>',(out/'reuse.RPP').read_text())[0]
for name,hz,mono in [('stereo',48000,0),('mono',48000,1),('double',96000,0)]:
    s=(out/'baked-alaska-empty.RPP').read_text().replace('48000',str(hz))
    s=s.replace('      <JS "petit-fours/baked-alaska.jsfx" ""\n        -\n      >',f'''      <JS test-click.jsfx ""
        -
      >
      WAK 0 0
      BYPASS 0 0 0
      <JS petit-fours/baked-alaska.jsfx ""
        1 0 100 0 - {mono}
      >
      {state}''')
    (out/(name+'.RPP')).write_text(s)
(out/'phase').write_text('render')
