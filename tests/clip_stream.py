"""Build an isolated mixed-rate stereo float fixture for ClipLab.lua."""
from pathlib import Path
import math, struct, sys

folder = Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=False)
for lane, hz in enumerate([44100, 48000, 96000, 44100, 48000, 96000, 44100, 48000], 1):
    frames = hz * 2
    size = frames * 8 * 16
    dest = folder/'Clips'/f'{lane:02}'
    dest.mkdir(parents=True)
    with (dest/'1.wav').open('xb') as f:
        f.write(struct.pack('<4sI8sIHHIIHH4sI', b'RIFF', size+36, b'WAVEfmt ', 16,
                            3, 2, hz, hz*8, 8, 32, b'data', size))
        for bar in range(16):
            period = bytearray()
            for i in range(hz//100):
                angle = math.tau*i/(hz//100)
                period.extend(struct.pack('<ff', math.cos(angle)/32,
                                          math.sin(angle)*(16*(lane-1)+bar+1)/2048))
            f.write(period*200)
with (folder/'PetitStream.RPP').open('x') as f:
    f.write('<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n')
    for lane in range(1, 9):
        f.write(f'  <TRACK\n    NAME "Stream {lane}"\n    MAINSEND 0 0\n  >\n')
    f.write('>\n')
print(f.name)
