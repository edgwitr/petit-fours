"""Open the muted test project, wait for the first Sift to disappear.
Save, undo Edit FX (skip Close FX chain), save, redo and save.
Run --check PROJECT with timestamped Backups, then close and --clean.
"""
from pathlib import Path
from native_source import probe_source
from charlotte import read_states, LANE, ROWS, LINKS
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
fixture=root/'Effects/charlotte-sift-undo-check.jsfx'
header='desc:Charlotte Sift Undo QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()

if '--check' in sys.argv:
    path=Path(sys.argv[sys.argv.index('--check')+1])
    backups=sorted((path.parent/'Backups').glob(path.stem+'-*.rpp-bak'))
    assert len(backups)>=3
    for file,present in zip(backups[-3:]+[path],(True,False,True,False)):
        text=file.read_text()
        v,=read_states(text)
        assert v[0]==16 and v[LANE:LANE+2]==([1,2] if present else [2,0]),file
        assert v[ROWS+1]==(760 if present else 0) and v[ROWS+9]==1200,file
        assert v[LINKS+40]==1 and abs(v[LINKS+41]+0.55)<1e-6,file
    print('Sift removal, Undo and Redo preserved the second Sift')
    sys.exit()

src=probe_source((root/'Effects/charlotte.jsfx').read_text(), header)
src=src.replace('charlotte_lane();','''qa_frame+=1;
qa_frame==1 && !lane[0] ? (
  charlotte_add(3); charlotte_add(3);
  pf_stack_row(lane,1)[1]=760; pf_stack_row(lane,2)[1]=1200;
  pf_stack_links(lane,2)[0]=1; pf_stack_links(lane,2)[1]=-0.55;
);
qa_frame==120 && lane[0]==1 ? (ui_x=286; ui_y=103; ui_click=1;);
charlotte_lane();''')
with fixture.open('x') as f:
    f.write(src)
from probe_project import project
song=project(fixture.name)
with tempfile.NamedTemporaryFile(mode='w',prefix='SiftUndo',suffix='.RPP',delete=False) as f:
    f.write(song)
    print(f.name)
