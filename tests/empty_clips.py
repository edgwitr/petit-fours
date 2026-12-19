"""Build a zero-item project with WAV and SMF clips alongside the RPP."""
from pathlib import Path
import struct
import subprocess
import sys
import wave

out=Path(sys.argv[1])
subprocess.run([sys.executable,str(Path(__file__).with_name('audio_lab.py')),str(out)],check=True)
(out/'Clips'/'Media').mkdir(parents=True)
project=(out/'PetitAudioLab.RPP').read_text().split('  <TRACK\n')
rpp=project[0]
for i,name in enumerate(['Bells','Bass','Biscuit'],1):
    folder=out/'Clips'/f'{i:02d}'
    folder.mkdir(parents=True)
    rpp+=f'  <TRACK\n    NAME "{name}"\n    TRACKHEIGHT 104 0 0 0 0 0\n    SEL 1\n    MAINSEND 1 0\n'
    if i<3:
        with wave.open(str(out/(name+'.wav')),'rb') as src:
            for col in range(1,5):
                with wave.open(str(folder/f'{col}.wav'),'wb') as dest:
                    dest.setparams(src.getparams())
                    dest.writeframes(src.readframes(src.getnframes()//4))
    else:
        rpp+='    <FXCHAIN\n      BYPASS'+project[3].split('      BYPASS',2)[2].split('    <ITEM')[0]
        for col in range(1,5):
            events=bytearray()
            for step in range(32 if col==4 else 16):
                pitches=[42] if step%2==0 else []
                if step in (0,6,10,12+col%4): pitches.append(36)
                if step in (4,12): pitches.append(38)
                if not pitches: pitches.append(44)
                for pitch in pitches:
                    events.extend([0,0x99,pitch,100 if pitch!=44 else 28])
                for j,pitch in enumerate(pitches):
                    events.extend([24 if not j else 0,0x89,pitch,0])
            events.extend([0,255,47,0])
            (folder/f'{col}.mid').write_bytes(struct.pack('>4sIHHH4sI',b'MThd',6,0,1,96,b'MTrk',len(events))+events)
    rpp+='  >\n'
assert '<ITEM' not in rpp
(out/'EmptyClips.RPP').write_text(rpp+'>\n')
