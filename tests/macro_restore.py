"""Build a muted normal-plugin reload from saved Confiserie GUI and --stripe fixtures.

Save after the routing checks finish. In Stripe
save after the last drag. Pass both paths in that order. Open the printed
project, save it in REAPER, then run with --check and the saved path.
"""
from pathlib import Path
import sys
import tempfile
from confiserie import read_states,verify as check_synth

def verify(synth,rack):
    check_synth(synth)
    assert len(rack)==1856 and rack[652:656]==[4,9,1,0]
    assert rack[11]==10 and abs(rack[12]-0.37)<1e-5
    assert rack[992]==2 and abs(rack[993]+0.60)<1e-5

if sys.argv[1]=='--check':
    path=Path(sys.argv[2])
    text=path.read_text()
    assert 'petit-fours/glacerie.jsfx' in text and 'petit-fours/confiserie.jsfx' in text
    verify(*(s for s in read_states(text) if len(s)>160))
    print('Confiserie and Stepped Filter edits restored')
else:
    a,b=map(Path,sys.argv[1:])
    left,right=a.read_text(),b.read_text()
    verify(next(read_states(left)),next(read_states(right)))
    left=left.replace('confiserie-routing-check.jsfx','confiserie.jsfx')
    right=right.replace('glacerie-stripe-check.jsfx','glacerie.jsfx')
    assert 'MAINSEND 0' in left and 'MAINSEND 0' in right
    with tempfile.NamedTemporaryFile(mode='w',prefix='MacroRestore',suffix='.RPP',delete=False) as f:
        f.write(left.removesuffix('>\n')+'  <TRACK '+right.split('  <TRACK ',1)[1])
        print(f.name)
