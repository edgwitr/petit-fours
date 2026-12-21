"""Open the muted RPP, save, close, reopen and save again. Then --check PATH and --clean."""
import base64
from pathlib import Path
import re
import struct
import sys
import tempfile
from native_source import fx, source, host_sections

products = sorted(p for p in fx.glob('*.jsfx') if not p.name.endswith('-check.jsfx'))
if '--check' in sys.argv:
    saved = Path(sys.argv[-1]).read_text()
    records = re.findall(r'<JS "?petit-fours/(\w+)-solo-check\.jsfx"? [^>]*?\n\s*>\s*<JS_SER\s+([^>]+)>',saved,re.S)
    names = [name for name,_ in records]
    expected = [p.stem for p in products]
    assert names==expected, (set(expected)-set(names),len(names))
    failures = []
    for name, data in records:
        ran, restored = struct.unpack('<2f',base64.b64decode(data)[:8])
        if (ran,restored)!=(1,1): failures.append((name,ran,restored))
    assert not failures, failures
    print(len(records),'products processed samples with edited slider 1 before and after reload')
    sys.exit()

blocks = []
for p in products:
    probe = fx/(p.stem+'-solo-check.jsfx')
    title = 'desc:Standalone QA '+p.stem+'\n'
    if '--clean' in sys.argv:
        if probe.exists() and probe.read_text().startswith(title): probe.unlink()
        continue
    default,lo,hi,step = map(float,re.search(r'^slider1:([-\d.]+)<([-\d.]+),([-\d.]+),([-\d.]+)',source(p),re.M).groups())
    value = default+step if default+step<=hi else default-step
    assert lo<=value<=hi and value!=default,p
    body = host_sections(p).split('\n',1)[1]
    # Preserve the product's own save stream after two test flags.
    if '@serialize' not in body: body = body.replace('@sample','@serialize\n@sample')
    body = body.replace('@serialize','''@serialize
qa_read=file_avail(0)>0;
file_var(0,qa_ran); file_var(0,qa_restored);
qa_read ? (qa_restored=qa_ran; qa_ran=0;);''')
    body = body.replace('@gfx',f'''qa_ran=abs(slider1-({value:g}))<{step*0.1:g} && abs(spl0)<1000000 && abs(spl1)<1000000;
spl0=spl1=0;
@gfx''')
    with probe.open('x') as out: out.write(title+body)
    blocks.append(f'      BYPASS 0 0 0\n      <JS "petit-fours/{probe.name}" ""\n        {value:g}\n      >\n      WAK 0 0\n')
if blocks:
    path = Path(tempfile.mkdtemp(prefix='Solo-'))/'SoloQA.RPP'
    path.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n'+''.join(blocks)+'    >\n  >\n>\n')
    print(path)
