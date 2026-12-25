"""Build a zero-item project with WAV and SMF clips alongside the RPP."""
from pathlib import Path
import struct
import subprocess
import sys
import wave

out=Path(sys.argv[1])
long='--long' in sys.argv[2:]
subprocess.run([sys.executable,str(Path(__file__).with_name('audio_lab.py')),str(out)],check=True)
(out/'Clips'/'Media').mkdir(parents=True)
project=(out/'PetitAudioLab.RPP').read_text().split('  <TRACK\n')
rpp=project[0]
for i,name in enumerate(['Bells','Bass','Macaron'],1):
    folder=out/'Clips'/f'{i:02d}'
    folder.mkdir(parents=True)
    rpp+=f'  <TRACK\n    NAME "{name}"\n    LAYOUTS "" "Waffle"\n    TRACKHEIGHT 104 0 0 0 0 0\n    SEL 1\n    MAINSEND 1 0\n'
    if i<3:
        with wave.open(str(out/(name+'.wav')),'rb') as src:
            for col in range(1,5):
                samples=src.readframes(src.getnframes()//4)
                path=folder/f'{col}.wav'
                if long and col==1:
                    ch,hz=src.getnchannels(),src.getframerate()
                    data=b''.join(struct.pack('<f',v/32768) if i==1 else struct.pack('<i',v*65536)
                                  for v, in struct.iter_unpack('<h',samples))
                    fmt=struct.pack('<IHHIIHH',16,3 if i==1 else 1,ch,hz,hz*ch*4,ch*4,32)
                    path.write_bytes(b'RIFF'+struct.pack('<I',36+len(data))+b'WAVEfmt '+fmt+b'data'+struct.pack('<I',len(data))+data)
                    continue
                with wave.open(str(path),'wb') as dest:
                    dest.setparams(src.getparams())
                    dest.writeframes(samples)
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
            tracks=[events]
            if long and col==1:
                tracks=[bytes([0,255,81,3,9,39,192]),events*96]
            header=struct.pack('>4sIHHH',b'MThd',6,len(tracks)-1,len(tracks),96)
            chunks=[struct.pack('>4sI',b'MTrk',len(t)+4)+t+bytes([0,255,47,0]) for t in tracks]
            (folder/f'{col}.mid').write_bytes(header+b''.join(chunks))
    rpp+='  >\n'
assert '<ITEM' not in rpp
(out/('LongClips.RPP' if long else 'EmptyClips.RPP')).write_text(rpp+'>\n')

if '--mixed' in sys.argv[2:]:
    # A single instrument makes it easy to hear which source is playing.
    clips=out/'Clips'
    (clips/'03/5.wav').write_bytes((clips/'01/1.wav').read_bytes())
    (clips/'03/6.mid').write_bytes((clips/'03/4.mid').read_bytes())
    (clips/'03/7.wav').write_bytes((clips/'02/2.wav').read_bytes())
    (clips/'03/10.mid').write_bytes((clips/'03/2.mid').read_bytes())
    (out/'MixedClips.RPP').write_text(rpp+'>\n')
    # A selected item after the four launcher bars survives reopening the demo.
    item='''    <ITEM
      POSITION 9.6
      LENGTH 2.4
      SEL 1
      NAME "Copy me"
      <SOURCE WAVE
        FILE "Clips/01/1.wav"
      >
    >
'''
    (out/'CopyClips.RPP').write_text(rpp.replace('  >\n',item+'  >\n',1)+'>\n')
