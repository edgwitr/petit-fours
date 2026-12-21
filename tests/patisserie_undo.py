"""Open the printed RPP in a new REAPER tab. Wait for Velocity, then undo
three FX edits (Off, MIDI Gate, empty) and redo three times. Ignore window
actions. Save after each edit in the temporary project. With timestamped
Backups enabled, run --check PROJECT, or supply all six files in order.
Run with --clean after closing the test tab.
"""
from pathlib import Path
from native_source import probe_source
import sys
import tempfile

fx=Path(__file__).resolve().parents[1]/'Effects'
fixture=fx/'patisserie-undo-check.jsfx'
header='desc:Patisserie Undo QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()

if '--check' in sys.argv:
    import base64
    import re
    import struct
    from patisserie import records, GATE, VELOCITY

    files=list(map(Path,sys.argv[sys.argv.index('--check')+1:]))
    if len(files)==1:
        project=files[0]
        backups=sorted((project.parent/'Backups').glob(project.stem+'-*.rpp-bak'))
        files=backups[-5:]+files
    assert len(files)==6,files
    sugar=[1,0,0,0,75,0,0,0,5,1,0.5,0]
    for path,control in zip(files,[0,GATE,None,GATE,0,VELOCITY]):
        salt=[3,1,control,1,100,0,0,0,0,0,0,0]
        expected=records([] if control is None else [sugar,salt])
        chunk,=re.findall(r'<JS_SER\s+([^>]+)>',path.read_text())
        assert base64.b64decode(chunk)==struct.pack(f'<{len(expected)}f',*expected),path
    print('3 undo and 3 redo states OK')
    sys.exit()

# Keep the actual host notifications, @serialize and audio thread intact.
# Space gestures apart so the host can commit each to its own undo point.
src=probe_source((fx/'patisserie.jsfx').read_text(), header)
assert src.count('ui_edit_begin();')==1
src=src.replace('ui_edit_begin();','''ui_edit_begin();
qa_frame+=1;
qa_frame==60 ? start_keys();
qa_frame==150 ? pastry_try(2,2,0,1);
qa_frame==240 ? pastry_try(2,2,midi_velocity,1);
pastry_count(model)==2 ? selected=2;
''')
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',prefix='PastryUndo',suffix='.RPP',delete=False) as f:
    f.write(f'''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    NAME "Undo QA"
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{fixture.name}" ""
        -18 0 0
      >
    >
  >
>
''')
    print(f.name)
