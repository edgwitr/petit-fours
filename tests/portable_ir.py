"""Open the printed RPP in REAPER and save after Import OK. Close the tab.
Run --check PATH, open the printed copy, verify Restore OK.
The QA effect travels with the project. Both projects and the WAV stay in temp dirs.
"""
from probe_project import LocalProject
import base64
from pathlib import Path
import re
import struct
import sys
import wave

from native_source import libraries
probe = 'portable-ir-check.jsfx'
title = 'desc:Portable IR QA'
frames = 393216
pattern = [(8192,4096),(-2048,1024),(16384,-8192),(1024,-4096)]
if '--check' in sys.argv:
    path = Path(sys.argv[-1]).resolve()
    assert path.name=='PortableIR.RPP' and path.parent.name.startswith('IRSource-')
    data = path.read_bytes()
    blob = re.search(rb'<JS_SER\s+([^>]+)>',data)[1]
    raw = base64.b64decode(blob)
    expected = struct.pack('<8f',*(v/32768 for pair in pattern for v in pair))
    assert raw==struct.pack('<3f',frames,48000,2)+expected*(frames//4)
    assert bytes(str(path.parent),'utf8') not in data
    print(f'{len(raw)} state bytes, {len(blob)} encoded bytes including whitespace, {len(data)} RPP bytes')
    moved = LocalProject('IRMove')
    effects = path.parent/'Effects'
    code = (effects/probe).read_text()
    moved.copy(effects/probe)
    for lib in libraries(probe, code, effects):
        moved.copy(lib)
    dest = moved.folder/'MovedIR.RPP'
    dest.write_bytes(data)
    wav = path.parent/'PF-portable-only.wav'
    if wav.exists():
        wav.rename(wav.with_suffix('.offline'))
    print(dest)
    sys.exit()

trial = LocalProject('IRSource')
folder = trial.folder
wav = folder/'PF-portable-only.wav'
with wave.open(str(wav),'wb') as out:
    out.setparams((2,2,48000,0,'NONE',''))
    out.writeframes(b''.join(struct.pack('<hh',*p) for p in pattern)*(frames//4))
src = f'''{title}
options:maxmem=16777216
import math.jsfx-inc
import fft.jsfx-inc
import media.jsfx-inc
import pantry.jsfx-inc
import impulse.jsfx-inc
@serialize
writing=file_avail(0)<0;
writing || file_avail(0)>0 ? (
  file_var(0,n); file_var(0,hz); file_var(0,ch);
  !writing ? restored=1;
  n==pf_ir_limit() && ch==2 ? count=file_mem(0,pf_ir_pool()+1048576,n*ch);
);
@block
!done ? (
  done=1; raw=pf_ir_pool()+1048576;
  fd=file_open("{wav.name}"); relative=fd>=0; relative ? file_close(fd);
  fd=file_open("{wav}"); absolute=fd>=0;
  restored ? (absolute ? file_close(fd);) : (
    n=io.pf_media_load(fd,raw,raw,pf_ir_limit(),0,1);
    hz=io.rate; ch=io.channels; count=n*ch; sliderchange(-1);
  );
  ok=count==2*pf_ir_limit() && hz==48000 && ch==2 && raw[0]==0.25 && raw[count-1]==-0.125;
  restored ? ok=ok && !relative && !absolute;
  ok ? (ir_frames=n; ir_rate=hz; ir_channels=ch; pf_ir_build(0); ok=pf_ir_length==n;);
);
@sample
spl0=spl1=0;
@gfx 620 100
gfx_set(1,1,1); gfx_setfont(1,"Arial",17); gfx_x=gfx_y=12;
gfx_printf("%s %s    frames %d    rate %d    ch %d    relative %d    absolute %d",
  restored?"Restore":"Import",ok?"OK":"FAIL",n,hz,ch,relative,absolute);
'''
trial.muted('PortableIR',[trial.block(probe,src)])
