"""Verify all render frames, including known failures and a stale-slot control."""
from pathlib import Path
import struct
import sys
import wave

root=Path(sys.argv[1]).resolve()
stage=sys.argv[2]
folder=root/'transfer'/stage
def expected(key):
    return b''.join(b'\0'+struct.pack('<h',(i*73+key*977)%8192-4096) for i in range(96000))

refs={expected(key):str(key) for key in (1,2)}
refs[bytes(288000)]='silence'
if stage in ('run','bare'):
    assert (folder/'log.txt').read_text().endswith('done\n')
    modes=['bank','reverse','local','relative']
    if stage=='run':
        modes+=['cache','eel']
    names=[f'{mode}{key}{suffix}' for mode in modes for key in [1,2] for suffix in ['','-again']]
    names+=['swap2','undo1','redo2']
    if stage=='bare':
        names+=['empty1','saved1','cold2','orphan1','edited1']
elif stage=='limits':
    names='global1 global2 helper1 helper2 wrapper1 wrapper2 joined1 separate1'.split()
elif stage=='switch':
    names='initial1 selected2 undo1 redo2 reloaded2 recalled1'.split()
else:
    sys.exit('Expected run, bare, limits or switch')
for name in names:
    path=folder/(name+'.wav')
    with wave.open(str(path)) as f:
        assert f.getparams()[:4]==(2,3,48000,48000),f.getparams()
        pcm=f.readframes(48000)
    target=name.split('-')[0][-1]
    if name.startswith(('relative','global','helper','wrapper','empty')):
        target='silence'
    result=refs.get(pcm,'different')
    assert result==target,(name,result,target)
    print(name, 'stale reference resolved' if name=='orphan1' else result)
