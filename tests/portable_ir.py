"""Open the printed RPP in REAPER and save after Import OK. Close the tab.
Run --check PATH, open the printed copy, verify Restore OK, close and --clean.
Only the QA effect is installed. Both projects and the WAV stay in temp dirs.
"""
import base64
from pathlib import Path
import re
import struct
import sys
import tempfile
import wave

fx = Path(__file__).resolve().parents[1]/'Effects'
probe = fx/'portable-ir-check.jsfx'
title = 'desc:Portable IR QA'
frames = 393216
pattern = [(8192,4096),(-2048,1024),(16384,-8192),(1024,-4096)]
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(title+'\n'):
        probe.unlink()
    sys.exit()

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
    dest = Path(tempfile.mkdtemp(prefix='IRMove-'))/'MovedIR.RPP'
    dest.write_bytes(data)
    wav = path.parent/'PF-portable-only.wav'
    if wav.exists():
        wav.rename(wav.with_suffix('.offline'))
    print(dest)
    sys.exit()

folder = Path(tempfile.mkdtemp(prefix='IRSource-'))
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
  ok ? ok=pf_ir_normalize(pf_ir_pool(),raw,n,ch,pf_ir_kernel(0))==n;
);
@sample
spl0=spl1=0;
@gfx 620 100
gfx_set(1,1,1); gfx_setfont(1,"Arial",17); gfx_x=gfx_y=12;
gfx_printf("%s %s    frames %d    rate %d    ch %d    relative %d    absolute %d",
  restored?"Restore":"Import",ok?"OK":"FAIL",n,hz,ch,relative,absolute);
'''
with probe.open('x') as f:
    f.write(src)
project = folder/'PortableIR.RPP'
project.write_text(f'''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{probe.name}" ""
        -
      >
      WAK 0 0
    >
  >
>
''')
print(project)
