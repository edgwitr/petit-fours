"""Build an isolated 48 kHz stereo float fixture for ClipLab.lua."""
from pathlib import Path
import math, struct, sys

folder = Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=False)
frames = 96000
size = frames * 8 * 16
for lane in range(1, 9):
    with (folder/f'Stream{lane}.wav').open('xb') as f:
        f.write(struct.pack('<4sI8sIHHIIHH4sI', b'RIFF', size+36, b'WAVEfmt ', 16,
                            3, 2, 48000, 384000, 8, 32, b'data', size))
        for bar in range(16):
            period = bytearray()
            for i in range(240):
                angle = math.tau*i/240
                # Continuous pilot on L, unique lane/bar ID on R. Master send stays off.
                period.extend(struct.pack('<ff', math.cos(angle)/32,
                                          math.sin(angle)*(16*(lane-1)+bar+1)/2048))
            f.write(period*(frames//240))
with (folder/'PetitStream.RPP').open('x') as f:
    f.write('<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n')
    for lane in range(1, 9):
        f.write(f'''  <TRACK
    NAME "Stream {lane}"
    MAINSEND 0 0
    <FXCHAIN
      BYPASS 0 0 0
      <JS "petit-fours/waffle/clip_audio" ""
        {lane}
      >
      WAK 0 0
    >
  >
''')
    f.write('>\n')
print(f.name)
