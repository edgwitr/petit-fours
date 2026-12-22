"""Run in a disposable portable REAPER installation prepared as in ../README.md."""
import base64
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import wave

if not Path(__file__).with_name('transfer.cpp').is_file():
    sys.exit('Archived C++ experiment. Use the full checkout at 9e384a2 (see README.md).')

root=Path(sys.argv[1]).resolve()
here=Path(__file__).resolve().parent
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'REAPER.app').exists() and not (root/'Scripts/__startup.lua').exists()
(root/'PF-LAB-ONLY').touch()
for sub in ['Data','Effects','UserPlugins','Scripts','transfer']:
    (root/sub).mkdir(exist_ok=True)
for effect in ['consumer','provider']:
    shutil.copy(here/(effect+'.jsfx'),root/'Effects'/('pf-'+effect+'.jsfx'))
subprocess.run(['clang++','-O2','-Wall','-Wextra','-dynamiclib','-std=c++17',
                str(here/'transfer.cpp'),'-o',str(root/'UserPlugins/reaper_pftransfer.dylib')],check=True)
shutil.copy(here/'compare.lua',root/'Scripts/__startup.lua')

def track(name,params,data=''):
    state=''
    if data:
        encoded=base64.b64encode(data).decode()
        lines=''.join('        '+encoded[i:i+128]+'\n' for i in range(0,len(encoded),128))
        state='      <JS_SER\n'+lines+'      >\n'
    return f'''  <TRACK
    NAME {name}
    MAINSEND {0 if data else 1} 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS {name}.jsfx ""
        {params}
      >
{state}      WAK 0 0
    >
  >
'''

for i,mode in enumerate(['bank','eel','cache','local','relative','reverse']):
    for key in [1,2]:
        folder=root/'transfer'/(mode+str(key))
        folder.mkdir(exist_ok=True)
        data=[(j*73+key*977)%8192-4096 for j in range(96000)]
        project='''<REAPER_PROJECT 0.1 "7.86" 0
  SAMPLERATE 48000 1 0
  RENDER_RANGE 0 0 1 0 1000
  RENDER_FMT 0 2 48000
  <RENDER_CFG
    ZXZhdxgAAQ==
  >
'''
        if mode in ('eel','cache'):
            project+='  <EXTENSIONS\n    <PF_TRANSFER '+mode+'\n    >\n  >\n'
        name='pf-consumer'
        if mode in ('local','relative'):
            name='local-'+mode
            (folder/'Effects').mkdir(exist_ok=True)
            shutil.copy(here/'consumer.jsfx',folder/'Effects'/(name+'.jsfx'))
        if mode in ('bank','reverse'):
            provider=track('pf-provider',key,struct.pack('<96000f',*(x/32768 for x in data)))
            consumer=track(name,f'{key} 0 0')
            project+=provider+consumer if mode=='bank' else consumer+provider
        else:
            parent=folder/('Effects' if mode=='local' else 'Media')
            parent.mkdir(exist_ok=True)
            with wave.open(str(parent/'tone.wav'),'wb') as f:
                f.setparams((2,2,48000,0,'NONE',''))
                f.writeframes(struct.pack('<96000h',*data))
            project+=track(name,f'{key} {i} 0')
        (folder/'song.RPP').write_text(project+'>\n')
(root/'transfer-phase').write_text('run')

empty=root/'transfer/empty1'
empty.mkdir(exist_ok=True)
(empty/'song.RPP').write_text(project.split('  <TRACK')[0]+track('pf-consumer','1 0 0')+'>\n')
