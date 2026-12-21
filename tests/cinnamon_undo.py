"""Open the muted project and let the first point change. Save, undo Edit FX,
save, redo and save. Run --check PATH with timestamped backups, then --clean."""
from pathlib import Path
from native_source import probe_source
import base64, re, struct, subprocess, sys

root=Path(__file__).resolve().parents[1]
fixture=root/'Effects/cinnamon-undo-check.jsfx'
header='desc:Churro Undo QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()
if '--check' in sys.argv:
    path=Path(sys.argv[-1])
    backups=sorted((path.parent/'Backups').glob(path.stem+'-*.rpp-bak'))
    def read(p):
        data=base64.b64decode(re.search(r'<JS_SER(.*?)>',p.read_text(),re.S)[1])
        return struct.unpack(f'<{len(data)//4}f',data)
    original,edited,undo,redo=map(read,backups[-3:]+[path])
    assert original==undo and edited==redo and original[:3]==(1,9,0)
    if '--replace' in sys.argv:
        assert len(edited)==66 and edited[:2]==(1,1) and abs(edited[18]-.5)<.001
    else:
        assert edited[2]==1 and original[3:]==edited[3:]
    print('Undo and redo restored all nine frames')
    sys.exit()
song=Path(subprocess.check_output([sys.executable,'-B',str(root/'tests/cinnamon.py'),'--demo'],text=True).strip())
src=probe_source((root/'Effects/cinnamon.jsfx').read_text(), header)
src=src.replace('ui_cinnamon(0,', '''qa_frame+=1;
qa_frame==30 ? (ui_x=560; ui_y=270; ui_click=1;);
qa_frame==80 ? (ui_x=180; ui_y=105; ui_down=ui_click=1;);
ui_cinnamon(0,''')
if '--replace' in sys.argv:
    import wave, math
    wav=song.with_name('One cycle.wav')
    with wave.open(str(wav),'wb') as f:
        f.setparams((1,2,32000,0,'NONE',''))
        f.writeframes(struct.pack('<301h',*(round(16384*math.sin(2*math.pi*i/301)) for i in range(301))))
    src=src[:src.index('qa_frame==30')]+f'qa_frame==80 ? cinnamon_drop(file_open("{wav}"),0,cycle);\n'+src[src.index('ui_cinnamon(0,'):]
with fixture.open('x') as f:
    f.write(src)
out=song.with_name('CinnamonUndo.RPP')
out.write_text(song.read_text().replace('MAINSEND 1','MAINSEND 0').replace('cinnamon.jsfx',fixture.name))
print(out)
