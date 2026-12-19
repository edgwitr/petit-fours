"""Check rendered 24-bit samples and exported float WAV against source PCM."""
from pathlib import Path
import struct
import sys
import wave

out=Path(sys.argv[1])/'pantry'
assert (out/'phase').read_text()=='done'
def render(name):
    with wave.open(str(out/(name+'.wav')),'rb') as f:
        assert f.getparams()[:4]==(2,3,48000,48000)
        return f.readframes(48000)

for k in [1,2,3]:
    with wave.open(str(out/str(k)/'hidden.bin'),'rb') as f:
        raw=f.readframes(f.getnframes())
    expected=b''.join(b'\0'+raw[i:i+2] for i in range(0,192000,2))
    for stage in ['build','cold']:
        assert render(stage+'shared'+str(k))==expected
    if k!=2:
        assert render('reusedirect' if k==1 else 'reuseshared3')==expected
    if k==1:
        assert render('buildclone')==expected
    for name in {1:['shared1','direct'],2:[],3:['shared3']}[k]:
        pcm=b''.join(struct.pack('<f',x/32768) for x, in struct.iter_unpack('<h',raw))
        assert (out/(name+'-export.wav')).read_bytes()[44:]==pcm
for name in ['buildmissing','coldmissing','coldclone']:
    assert not any(render(name))
conv=render('buildconv')
assert any(conv) and conv==render('builddirect')==render('colddirect')
for path in out.glob('*.RPP'):
    assert b'tone.wav' not in path.read_bytes()
print('PASS: shared PCM, direct/shared convolution, cold reopen, missing IDs, warm clone leak, WAV export')
