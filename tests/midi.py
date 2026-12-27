"""Open the printed muted project, save once, close, then --check PATH."""
import base64
from pathlib import Path
import re
import struct
import sys
from probe_project import LocalProject
from native_source import fx

hosts = sorted(p for p in fx.glob('*.jsfx') if not p.name.endswith('-check.jsfx')
               and 'import midi.jsfx-inc' in p.read_text())
wheel = {'confiserie','cream-horn','palmier','shortcake'}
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
trial = LocalProject('KeysQA')
blocks = []
for p in hosts:
    title='desc:MIDI QA '+p.stem
    body=p.read_text().split('\n',1)[1].split('@gfx')[0]
    body=re.sub(r'@serialize.*?@block','@block',body,flags=re.S)
    code = title+'\n'+body.replace('@sample\n',events)+result
    blocks.append(trial.block(p.stem+'-midi-check.jsfx', code))
trial.muted('KeysQA', blocks, show=False)
