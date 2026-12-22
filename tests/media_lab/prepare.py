"""Prepare only a disposable macOS portable install. Never use the real resource directory."""
import base64
import shutil
import struct
import subprocess
import sys
import wave
from pathlib import Path

if not Path(__file__).with_name('probe.cpp').is_file():
    sys.exit('Archived C++ experiment. Use the full checkout at 9e384a2 (see README.md).')

root=Path(sys.argv[1]).resolve()
assert root.parent == Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'REAPER.app').is_dir() and (root/'reaper.ini').exists()
if (root/'Scripts/__startup.lua').exists() or (root/'PF-LAB-ONLY').exists():
    sys.exit('Use a fresh portable copy. Existing startup scripts are not overwritten.')
here=Path(__file__).resolve().parent
for folder in ['Data','Effects','Scripts','UserPlugins','source','cases','results']:
    (root/folder).mkdir(exist_ok=True)
(root/'PF-LAB-ONLY').touch()
(root/'phase').write_text('warm')
for mode in ['bank','file','hybrid','lua']:
    (root/'Data'/f'pflab-{mode}.wav').unlink(missing_ok=True)
for name in ['math.jsfx-inc','media.jsfx-inc']:
    shutil.copy(here.parent.parent/'Effects'/name, root/'Effects'/name)
# Use the real persistence routines without pulling in the full oscillator.
wave_source=(here.parent.parent/'Effects/wavetable-user.jsfx-inc').read_text()
(root/'Effects/wave-file.jsfx-inc').write_text(wave_source.split('function pf_wave_partial')[0])
shutil.copy(here/'lab.jsfx',root/'Effects')
shutil.copy(here/'run.lua',root/'Scripts/__startup.lua')
subprocess.run(['clang++','-std=c++17','-Wall','-Wextra','-dynamiclib',str(here/'probe.cpp'),
                '-o',str(root/'UserPlugins/reaper_pflab.dylib')],check=True)
tone=root/'source/tone.wav'
values=[(i*73)%8192-4096 for i in range(48000)]
with wave.open(str(tone),'wb') as w:
    w.setparams((1,2,48000,0,'NONE',''))
    w.writeframes(struct.pack('<48000h',*values))
wav=tone.read_bytes()

raw=struct.pack('<48000f',*(n/32768 for n in values))
def lines(text,width):
    return ''.join('    '+text[i:i+width]+'\n' for i in range(0,len(text),width))
for i,mode in enumerate(['embedded','lua','bank','file','hybrid','folder','bus']):
    project='<REAPER_PROJECT 0.1 "7.86" 0\n  SAMPLERATE 48000 1 0\n'
    if mode in ('bank','file','hybrid','bus'):
        project+=f'  <EXTENSIONS\n    <PF_LAB {mode}\n'
        if mode in ('bank','bus'):
            project+=lines(wav.hex(),192)
        else:
            project+='      source\n'
        project+='    >\n  >\n'
    project+='  <TRACK\n    <FXCHAIN\n      SHOW 0\n'
    for reader in [1,2]:
        project+=f'      BYPASS 0 0 0\n      <JS lab.jsfx ""\n        {i} 0 {reader}\n      >\n'
        if i==0:
            project+='      <JS_SER\n'+lines(base64.b64encode(raw).decode(),128)+'      >\n'
        elif mode=='hybrid':
            points=struct.pack('<66f',1,1,*(j/64 for j in range(64)))
            project+='      <JS_SER\n'+lines(base64.b64encode(points).decode(),128)+'      >\n'
        project+='      WAK 0 0\n'
    if mode=='folder':
        (root/'cases/Library').mkdir(exist_ok=True)
        shutil.copy(tone,root/'cases/Library/tone.wav')
    (root/'cases'/(mode+'.RPP')).write_text(project+'    >\n  >\n>\n')
