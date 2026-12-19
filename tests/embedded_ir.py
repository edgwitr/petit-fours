"""Prepare or check disposable PFHost (see tests/media_lab). Start twice on blank tabs."""
import base64
from pathlib import Path
import re
import shutil
import struct
import sys
import wave

root=Path(sys.argv[1]).resolve()
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'PF-LAB-ONLY').exists()
repo=Path(__file__).resolve().parents[1]
out=root/'embedded'
fx=root/'Effects/petit-fours'
hosts=['ganache','assort','charlotte']
n=48000
pcm=struct.pack('<hhhh',8192,-4096,2048,1024)+bytes(4*(n-2))
if '--check' in sys.argv:
    assert (out/'phase').read_text()=='done'
    for host in hosts:
        for suffix in ['','-cold']:
            s=(out/(host+suffix+'.RPP')).read_bytes()
            data=base64.b64decode(re.search(rb'<JS_SER\s+([^>]+)>',s)[1])
            raw=struct.pack('<5f',7341021,n,48000,2,0)+struct.pack('<4f',.25,-.125,.0625,.03125)+bytes(8*(n-2))+struct.pack('<2f',2*n,7341021)
            assert data.endswith(raw) and b'origin.wav' not in data,host
            if host=='charlotte':
                assert data[:-len(raw)].endswith(struct.pack('<2f',1,.5)+bytes(63*4))
        for stage in ['build','cold']:
            with wave.open(str(out/(stage+host+'.wav')),'rb') as f:
                assert f.readframes(1)==bytes.fromhex('0000200000f0'),host
    assert (out/'export.wav').read_bytes()[44:]==raw[20:-8]
    copied=re.findall(rb'<JS_SER\s+([^>]+)>',(out/'reuse.RPP').read_bytes())
    assert [base64.b64decode(x) for x in copied]==[raw,struct.pack('<3f',1,1,.5)+bytes(63*4)]
    print('Three hosts passed embedded stereo, mono, failed replacement, cold save and Charlotte wave checks')
    sys.exit()

startup=root/'Scripts/__startup.lua'
assert not startup.exists() and not fx.exists()
out.mkdir()
shutil.copytree(repo/'Effects',fx)
shutil.copy(repo/'Actions/Pantry.lua',out)
with wave.open(str(out/'origin.wav'),'wb') as f:
    f.setparams((2,2,48000,0,'NONE',''))
    f.writeframes(pcm)
for host in hosts:
    p=fx/(host+'.jsfx')
    source=p.read_text()
    # Drive the actual import and save functions in the portable copy only.
    inject=f'''
!ir_frames ? (
  strcpy(#ir_path,"{out}/origin.wav");
  pf_ir_needs_list(0,0,0);
  {'pf_host_wave()[0]=1; pf_host_wave()[1]=0.5;' if host=='charlotte' else ''}
);
'''
    source=source.replace('pf_ir_reset();','pf_ir_reset();'+inject)
    source=source.replace('@sample','''
!qa_ok && ir_frames ? (
  pf_ir_mono=1; pf_ir_build(0);
  qa_mono=ir_file.channels==1 && pf_ir_length==48000 && pf_ir_pool()[0]>0;
  pf_ir_mono=0; pf_ir_select(0,-1);
  qa_ok=qa_mono && ir_failed && ir_file.channels==2 && pf_ir_length==48000 && pf_ir_pool()[48000]<0;
);
@sample''').replace('@gfx ','''
spl0=qa_ok ? pf_ir_raw()[0] : 0; spl1=qa_ok ? pf_ir_raw()[1] : 0;
@gfx ''')
    p.write_text(source)
    (out/(host+'-empty.RPP')).write_text(f'''<REAPER_PROJECT 0.1 "7.86" 0
  SAMPLERATE 48000 1 0
  RENDER_RANGE 0 0 1 0 1000
  RENDER_FMT 0 2 48000
  <RENDER_CFG
    ZXZhdxgAAQ==
  >
  <TRACK
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "petit-fours/{host}.jsfx" ""
        -
      >
      WAK 0 0
    >
  >
>
''')
(out/'phase').write_text('build')
shutil.copy(repo/'tests/embedded_ir.lua',startup)
