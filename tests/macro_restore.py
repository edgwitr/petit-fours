"""Build a muted normal-plugin reload from saved --glaze and --stripe fixtures.

In Glaze, save after the deletion, undo Edit FX and save again. In Stripe
save after the last drag. Pass both paths in that order. Open the printed
project, save it in REAPER, then run with --check and the saved path.
"""
from pathlib import Path
import sys
import tempfile
from charlotte import read_states,glaze

def verify(synth,rack):
    original,=read_states(glaze.read_text())
    # Only the two signed depths may change, including after deletion/Undo.
    assert abs(synth[2294]+0.32)<1e-5 and abs(synth[2748]-0.45)<1e-5
    original[2294]=synth[2294]
    original[2748]=synth[2748]
    assert synth==original
    assert len(rack)==1856 and rack[652:656]==[4,9,1,0]
    assert rack[11]==10 and abs(rack[12]-0.37)<1e-5
    assert rack[992]==2 and abs(rack[993]+0.60)<1e-5

if sys.argv[1]=='--check':
    path=Path(sys.argv[2])
    text=path.read_text()
    assert 'petit-fours/assort.jsfx' in text and 'petit-fours/charlotte.jsfx' in text
    verify(*(s for s in read_states(text) if len(s)>160))
    print('Glaze and Mille Stripe edits restored')
else:
    a,b=map(Path,sys.argv[1:])
    left,right=a.read_text(),b.read_text()
    verify(next(read_states(left)),next(read_states(right)))
    left=left.replace('charlotte-glaze-check.jsfx','charlotte.jsfx')
    right=right.replace('assort-stripe-check.jsfx','assort.jsfx')
    assert 'MAINSEND 0' in left and 'MAINSEND 0' in right
    with tempfile.NamedTemporaryFile(mode='w',prefix='MacroRestore',suffix='.RPP',delete=False) as f:
        f.write(left.removesuffix('>\n')+'  <TRACK '+right.split('  <TRACK ',1)[1])
        print(f.name)
