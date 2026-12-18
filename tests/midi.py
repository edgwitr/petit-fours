"""Open the printed muted project, save once, close, then --check PATH and --clean."""
import base64
from pathlib import Path
import re
import struct
import sys
import tempfile
from native_source import fx

hosts = sorted(p for p in fx.glob('*.jsfx') if not p.name.endswith('-check.jsfx')
               and 'import midi.jsfx-inc' in p.read_text())
wheel = {'bloom','charlotte','cinnamon','mint','sprout'}
if '--check' in sys.argv:
    records = re.findall(r'<JS_SER\s+([^>]+)>',Path(sys.argv[-1]).read_text())
    assert len(records)==len(hosts), len(records)
    for p,record in zip(hosts,records):
        result=struct.unpack('<3f',base64.b64decode(record))
        assert result==(1,1,int(p.stem in wheel)), (p,result)
    print('FIFO, pedal and CC1 OK:', ', '.join(p.stem for p in hosts))
    sys.exit()

# Inject events after each real block handler. Read state after one sample so
# even one-shots without a loaded clip can be checked before their next tick.
events = """
!qa_done ? (
  read_at=write_at=events; sample_at=0;
  qa_i=0; loop(5,
    write_at[0]=0; write_at[1]=qa_i==0 || qa_i==3 ? 176 : qa_i==4 ? 128 : 144;
    write_at[2]=qa_i==0 ? 1 : qa_i==3 ? 64 : 60; write_at[3]=127;
    write_at+=4; qa_i+=1;
  );
);
@sample
"""
result = """
!qa_done ? (
  qa_fifo=!0[11] && stride[11]==1 && presses[60]==1;
  qa_pedal=pedals[0] && 0[0]!=4 && stride[0]!=4;
  qa_wheel=wheel[0]==1 && wheel_smooth[0]>0 && wheel_smooth[0]<1;
  qa_done=1;
);
spl0=spl1=0;
@serialize
file_var(0,qa_fifo); file_var(0,qa_pedal); file_var(0,qa_wheel);
"""
blocks=[]
for p in hosts:
    probe=fx/(p.stem+'-midi-check.jsfx')
    title='desc:MIDI QA '+p.stem
    if '--clean' in sys.argv:
        if probe.exists() and probe.read_text().startswith(title+'\n'):
            probe.unlink()
        continue
    body=p.read_text().split('\n',1)[1].split('@gfx')[0]
    body=re.sub(r'@serialize.*?@block','@block',body,flags=re.S)
    with probe.open('x') as out:
        out.write(title+'\n'+body.replace('@sample\n',events)+result)
    blocks.append(f'      BYPASS 0 0 0\n      <JS "petit-fours/{probe.name}" ""\n        -\n      >\n      WAK 0 0\n')
if blocks:
    path=Path(tempfile.mkdtemp(prefix='Midi-'))/'KeysQA.RPP'
    path.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n'+''.join(blocks)+'    >\n  >\n>\n')
    print(path)
