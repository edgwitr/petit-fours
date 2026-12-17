"""Open the muted Prism copy, wait for the first Sift to disappear.
Save, undo Edit FX (skip Close FX chain), save, redo and save.
Run --check PROJECT with timestamped Backups, then close and --clean.
"""
from pathlib import Path
import base64
import re
import struct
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
        values=re.search(r'<JS [^\n]+\n([^\n]+)',text)[1].split()
        data=base64.b64decode(re.search(r'<JS_SER\s+([^>]+)>',text)[1])
        v=struct.unpack(f'<{len(data)//4}f',data)
        assert v[0]==10 and v[1397:1402]==((1,2,3,4,6) if present else (1,2,3,6,0)),file
        assert v[81]==(62 if present else 0) and float(values[12])==760,file
        assert tuple(map(float,values[27:30]))==((3,0,15) if present else (0,0,0)),file
        assert v[1581]==1 and abs(v[1582]+0.55)<1e-6,file
    print('Named Sift removal, Undo and Redo preserved the second Sift')
    sys.exit()

src=(root/'Effects/charlotte.jsfx').read_text().replace('desc:Petit Fours - Charlotte',header)
src=src.replace('charlotte_lane();','''qa_frame+=1;
qa_frame==1 ? gen_sel=3;
qa_frame==120 && lane[3]==4 ? (ui_x=286; ui_y=202; ui_click=1;);
charlotte_lane();''')
with fixture.open('x') as f:
    f.write(src)
song=(root/'Examples/CharlottePrism.RPP').read_text()
with tempfile.NamedTemporaryFile(mode='w',prefix='SiftUndo',suffix='.RPP',delete=False) as f:
    f.write(song.replace('MAINSEND 1','MAINSEND 0').replace('charlotte.jsfx',fixture.name))
    print(f.name)
