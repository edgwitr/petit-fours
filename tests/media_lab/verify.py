"""Check all rendered PCM against the synthetic signal. Stage relocation while REAPER is closed."""
from pathlib import Path
import shutil
import struct
import sys
import wave

root=Path(sys.argv[1]).resolve()
assert root.parent==Path('/tmp').resolve() and root.name.startswith('PFHost.')
assert (root/'PF-LAB-ONLY').exists()
phase=sys.argv[2]
assert phase in ('warm','cold','bare','immediate')
cases=root/'cases'
results=root/'results'/phase
expected=b''.join((b'\0'+struct.pack('<h',i*73%8192-4096))*2 for i in range(48000))
modes={
    'warm':'embedded lua folder bank bus hybrid file',
    'cold':'embedded lua folder bus hybrid bay collected bank',
    'bare':'embedded lua folder bank',
    'immediate':'lua folder bank collected hybrid bus embedded',
}
if phase!='immediate':
    log=(results/'run.log').read_text()
    assert log.endswith('done\n'),log
if phase=='bare':
    assert b'<PF_LAB' in (root/'moved/bank/bank.RPP').read_bytes()
    assert b'<PF_LAB' not in (results/'resaved.RPP').read_bytes()
for mode in modes[phase].split():
    missing=phase=='bare' and mode=='bank'
    if phase=='immediate':
        missing=mode in ('lua','folder','bus')
    else:
        count=0 if missing else 48000
        assert f'{mode} samples {count}.0 {count}.0 ' in log,mode
        assert f'{mode} undo/redo 4.0 5.0' in log,mode
    with wave.open(str(results/(mode+'.wav'))) as f:
        assert f.getparams()[:4]==(2,3,48000,48000)
        audio=f.readframes(48000)
        assert audio==(bytes(len(expected)) if missing else expected),mode
    print(phase,mode,'missing as expected' if missing else 'PCM OK')
if phase=='cold':
    for mode,location in [('bay','Media/tone.wav'),('collected','Media/PFMedia/tone.wav'),
                          ('hybrid','Media/PFMedia/tone.wav')]:
        original=(root/'source.offline/tone.wav').read_bytes()
        assert (root/'moved'/mode/location).read_bytes()==original
    native=(root/'native.log').read_text()
    assert 'save bank undo=1 flag=1 bytes=14' in native
    assert 'save bank undo=0' in native
    assert 'rename ' in native
if '--next' not in sys.argv:
    sys.exit()
assert (root/'phase').read_text()=='done'
assert phase!='immediate'
if phase=='warm':
    src=root/'source/tone.wav'
    for name,project,media in [
        ('collected','Relocated/Relocated','Media/PFMedia/tone.wav'),
        ('bay','file','Media/tone.wav'),
        ('hybrid','Mixed/Mixed','Media/PFMedia/tone.wav'),
        ('folder','folder','Library/tone.wav'),
        ('bank','bank',None),('lua','lua',None),('bus','bus',None),('embedded','embedded',None)
    ]:
        p=cases/(project+'.RPP')
        dest=root/'moved'/name
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copy(p,dest/(name+'.RPP'))
        if media:
            assert (p.parent/media).read_bytes()==src.read_bytes()
            (dest/media).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy(p.parent/media,dest/media)
    (root/'source').rename(root/'source.offline')
    cases.rename(root/'cases.offline')
elif phase=='bare':
    (root/'disabled.dylib').rename(root/'UserPlugins/reaper_pflab.dylib')
    shutil.copy(Path(__file__).with_name('immediate.lua'),root/'Scripts/__startup.lua')
else:
    (root/'UserPlugins/reaper_pflab.dylib').rename(root/'disabled.dylib')
for mode in ['bank','file','hybrid','lua']:
    (root/'Data'/f'pflab-{mode}.wav').unlink(missing_ok=True)
(root/'phase').write_text({'warm':'cold','cold':'bare','bare':'immediate'}[phase])
