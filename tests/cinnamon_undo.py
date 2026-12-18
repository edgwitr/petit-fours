"""Open the muted project and let the first point change. Save, undo Edit FX,
save, redo and save. Run --check PATH with timestamped backups, then --clean."""
from pathlib import Path
import base64, re, struct, subprocess, sys

root=Path(__file__).resolve().parents[1]
fixture=root/'Effects/cinnamon-undo-check.jsfx'
header='desc:Cinnamon Undo QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()
if '--check' in sys.argv:
    path=Path(sys.argv[-1])
    backups=sorted((path.parent/'Backups').glob(path.stem+'-*.rpp-bak'))
    def read(p):
        data=base64.b64decode(re.search(r'<JS_SER(.*?)>',p.read_text(),re.S)[1])
        return struct.unpack('<578f',data)
    original,edited,undo,redo=map(read,backups[-3:]+[path])
    assert original==undo and edited==redo and edited[2]==1 and original[2]==0
    assert original[3:]==edited[3:]
    print('Undo and redo restored all nine frames')
    sys.exit()
song=Path(subprocess.check_output([sys.executable,'-B',str(root/'tests/cinnamon.py'),'--demo'],text=True).strip())
src=(root/'Effects/cinnamon.jsfx').read_text().replace('desc:Petit Fours - Cinnamon',header)
src=src.replace('ui_cinnamon(0,', '''qa_frame+=1;
qa_frame==30 ? (ui_x=560; ui_y=270; ui_click=1;);
qa_frame==80 ? (ui_x=180; ui_y=105; ui_down=ui_click=1;);
ui_cinnamon(0,''')
with fixture.open('x') as f:
    f.write(src)
out=song.with_name('CinnamonUndo.RPP')
out.write_text(song.read_text().replace('MAINSEND 1','MAINSEND 0').replace('cinnamon.jsfx',fixture.name))
print(out)
