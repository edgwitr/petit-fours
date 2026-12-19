"""Start a clean session without UserPlugins after bare.py and its REAPER run."""
from pathlib import Path
import base64
import shutil
import struct
import sys

root=Path(sys.argv[1]).resolve()
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'PF-LAB-ONLY').exists() and (root/'transfer-phase').read_text()=='done'
assert not (root/'UserPlugins/reaper_pftransfer.dylib').exists()
here=Path(__file__).resolve().parent
work=root/'transfer'
header=(work/'bank1/song.RPP').read_text().split('  <TRACK')[0]
reader=(work/'empty1/song.RPP').read_text().split(header)[1].rsplit('>\n',1)[0]
for mode in ['global','wrapper','helper']:
    for key in (1,2):
        folder=work/(mode+str(key))
        effects=folder/'Effects'
        effects.mkdir(parents=True,exist_ok=True)
        shutil.copy(work/f'local{key}/Effects/tone.wav',effects/'tone.wav')
        name='pf-consumer'
        code=(here/'consumer.jsfx').read_text()
        if mode=='wrapper':
            name='pf-wrapper'
            (effects/(name+'.jsfx')).write_text(code.split('@init')[0]+'import pf-consumer.jsfx\n')
        if mode=='helper':
            name='pf-helper'
            (effects/(name+'.jsfx')).write_text(code.split('@init')[0]+'''import pf-reader.jsfx-inc
@init
pos=loaded=0;
''')
            (root/'Effects/pf-reader.jsfx-inc').write_text('@block\n'+code.split('@block\n')[1])
        track=reader.replace('pf-consumer',name).replace('1 0 0\n',f'{key} 3 0\n')
        (folder/'song.RPP').write_text(header+track+'>\n')

# Same payload as a maximum-size stereo Ganache IR. Use two inputs that
# are distinct from every previous case in this process.
n=393216*2
for role in ['consumer','provider']:
    code=(here/(role+'.jsfx')).read_text().replace('PFTransferLab','PFLargeLab')
    code=code.replace('96000',str(n)).replace('131072','1048576')
    (root/'Effects'/('big-'+role+'.jsfx')).write_text(code)
raw=struct.pack('<%df'%n,*(((i*73+977)%8192-4096)/32768 for i in range(n)))
enc=base64.b64encode(raw).decode()
blob=''.join('        '+enc[i:i+128]+'\n' for i in range(0,len(enc),128))
bank=(work/'bank1/song.RPP').read_text()
bank=bank.split('      <JS_SER\n')[0]+'      <JS_SER\n'+blob+'      >\n'+bank.split('      <JS_SER\n')[1].split('      >\n',1)[1]
bank=bank.replace('pf-','big-')
(work/'separate.RPP').write_text(bank)
first,other=bank.split('  <TRACK\n')[1:]
joined=header+'  <TRACK\n'+first.split('    >\n  >\n')[0].replace('MAINSEND 0','MAINSEND 1')+other.split('      SHOW 0\n')[1]
(work/'joined.RPP').write_text(joined)
shutil.copy(here/'limits.lua',root/'Scripts/__startup.lua')
(root/'transfer-phase').write_text('limits')
