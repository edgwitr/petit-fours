"""Make a disposable listening test with two stereo WAVs and a Biscuit lane."""
from pathlib import Path
from math import sin, tau, exp
import struct
import sys
import wave

folder=Path(sys.argv[1])
folder.mkdir()
rate=48000
beat=rate*3//5
song=(Path(__file__).resolve().parents[1]/'Examples/Glasshouse.RPP').read_text()
drums=song.split('  <TRACK\n')[-1]
project=song.split('  <TRACK\n')[0]
for lane,(name,patterns) in enumerate([
    ('Bells', [[72,76,79,84],[84,79,76,72],[79,None,79,None],[84,83,81,79,76,74,72,None]]),
    ('Bass', [[36,None,36,None],[36,43],[41,43],[36,36,None,43,36,None,43,43]])
],1):
    with wave.open(str(folder/(name+'.wav')),'wb') as wav:
        wav.setparams((2,2,rate,0,'NONE',''))
        for notes in patterns:
            size=4*beat//len(notes)
            data=bytearray()
            for note in notes:
                for i in range(size):
                    t=i/rate
                    x=t*tau*440*2**(((note or 69)-69)/12)
                    env=min(1,i/120,(size-i)/800) if note else 0
                    if lane==1:
                        y=5800*env*exp(-6*t)*(sin(x)+.28*sin(2.01*x)+.13*sin(3*x))
                        left,right=y,.65*y
                    else:
                        y=6200*env*exp(-1.7*t)*(sin(x)+.45*sin(2*x)+.23*sin(3*x))
                        left,right=.8*y,y
                    data.extend(struct.pack('<hh',int(left),int(right)))
            wav.writeframes(data)
    project+=f'''  <TRACK
    NAME "{name}"
    MAINSEND 1 0
    <FXCHAIN
      BYPASS 0 0 0
      <JS "petit-fours/waffle/clip_audio" ""
        {lane}
      >
      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH 9.6
      LOOP 0
      <SOURCE WAVE
        FILE "{name}.wav"
      >
    >
  >
'''
project+='  <TRACK\n'+drums.replace('      BYPASS','''      BYPASS 0 0 0
      <JS "petit-fours/waffle/clip_player" ""
        3
      >
      WAK 0 0
      BYPASS''',1)
(folder/'PetitAudioLab.RPP').write_text(project)
