"""Prepare the disposable macOS host from tests/media_lab."""
import pathlib
import shutil
import struct
import sys
import wave

root=pathlib.Path(sys.argv[1]).resolve()
assert root.parent==pathlib.Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'PF-LAB-ONLY').exists() and not list((root/'UserPlugins').glob('*'))
here=pathlib.Path(__file__).parent.resolve()
out=root/'pantry'
out.mkdir()
startup=root/'Scripts/__startup.lua'
assert not startup.exists() or startup.read_bytes()==(here/'run.lua').read_bytes()
for src in [*here.glob('*.jsfx'),*(here.parents[1]/'Effects').glob('*.jsfx-inc')]:
    shutil.copy(src,root/'Effects')
shutil.copy(here/'run.lua',startup)
shutil.copy(here/'pantry.lua',out)
shutil.copy(here/'Pantry Lab.lua',out)
for k in (1,2,3):
    folder=out/str(k)
    folder.mkdir(exist_ok=True)
    n=393216 if k==3 else 48000
    with wave.open(str(folder/'tone.wav'),'wb') as f:
        f.setparams((2,2,48000,0,'NONE',''))
        f.writeframes(struct.pack(f'<{2*n}h',*((j*73+k*977)%8192-4096 for j in range(2*n))))
(out/'blank.RPP').write_text('''<REAPER_PROJECT 0.1 "7.86" 0
  SAMPLERATE 48000 1 0
  RENDER_RANGE 0 0 1 0 1000
  RENDER_FMT 0 2 48000
  <RENDER_CFG
    ZXZhdxgAAQ==
  >
>
''')
(out/'phase').write_text('build')
