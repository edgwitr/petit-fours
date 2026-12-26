"""Render Bonbon Cello in REAPER and measure the result.

python3 -B tests/cello.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the cello sounds.
"""
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from listen import audio
from native_source import fx

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF, CC = 0x90, 0x80, 0xb0
still = '50 50 50 70 60 -10 50 0 0 0 50'  # Vibrato 0
notes = (36, 43, 47, 50, 54, 57, 60, 64, 69, 76)
events, clock = [], 0.2
for note in notes:
    events += [(clock, ON, note, 90), (clock+1.2, OFF, note, 0)]
    clock += 1.6
ladder = clock
for velocity in (20, 45, 80, 127):
    events += [(clock, ON, 52, velocity), (clock+1, OFF, 52, 0)]
    clock += 1.4
swell = clock
events += [(clock, ON, 57, 100), (clock+1, CC, 11, 0), (clock+2, CC, 11, 127), (clock+3.2, CC, 11, 30),
           (clock+4.2, CC, 121, 0), (clock+5.4, OFF, 57, 0)]
clock += 6
joins, pairs = clock, ((59, 60), (52, 54), (45, 47), (62, 64), (55, 57), (50, 59))
for pair in pairs:
    for overlap in (0.05, 0):
        first, second = pair
        events += [(clock, ON, first, 90), (clock+0.6+overlap, OFF, first, 0), (clock+0.6, ON, second, 90), (clock+1.2, OFF, second, 0)]
        clock += 1.6
chord = clock
events += [(clock, ON, 67, 90), (clock, ON, 59, 90), (clock+1.2, OFF, 67, 0), (clock+1.2, OFF, 59, 0)]
clock += 2.6
strokes, repeated = clock, (43, 50, 57, 64)*3
for i, note in enumerate(repeated):
    events += [(clock+0.23*i, ON, note, 80), (clock+0.23*(i+1), OFF, note, 0)]
clock += 0.23*len(repeated)
clock += 1
# The same strokes with written gestures, then without: CC16 bite, CC17 pressure, CC18 contact.
written = []
for number, value in ((16, 0), (16, 127), (17, 20), (17, 110), (18, 20), (18, 110)):
    written.append(clock)
    events.append((clock-0.1, CC, number, value))
    for i, note in enumerate(repeated):
        events += [(clock+0.23*i, ON, note, 80), (clock+0.23*(i+1), OFF, note, 0)]
    clock += 0.23*len(repeated)
    events.append((clock+0.3, CC, 121, 0))
    clock += 0.8
length = clock+10


def render(folder):
    tick, lines = 0, []
    for second, status, a, b in sorted(events, key=lambda e: (round(e[0]*1920), e[1] == ON)):
        at = round(second*1920)
        lines.append(f'E {at-tick} {status:02x} {a:02x} {b:02x}')
        tick = at
    lines.append(f'E {round(length*1920)-tick} b0 7b 00')
    shutil.copytree(fx, folder/'Effects')
    (folder/'Cello.RPP').write_text(f'''<REAPER_PROJECT 0.1 "7.0" 0
  TEMPO 120 4 4
  SAMPLERATE {rate} 1 0
  RENDER_FILE "{folder}"
  RENDER_PATTERN "Cello"
  RENDER_FMT 0 2 {rate}
  RENDER_RANGE 1 0 0 18 1000
  <RENDER_CFG
    ZXZhdxgAAA==
  >
  <TRACK
    <FXCHAIN
      BYPASS 0 0 0
      <JS "<Project>/bonbon-cello.jsfx" ""
        {still}
      >
      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH {length}
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        {(chr(10)+' '*8).join(lines)}
      >
    >
  >
>
''')
    reaper = os.environ.get('REAPER') or shutil.which('reaper') or '/Applications/REAPER.app/Contents/MacOS/REAPER'
    subprocess.run([reaper, '-nosplash', '-renderproject', str(folder/'Cello.RPP')], capture_output=True, timeout=300)
    return audio(folder/'Cello.wav')


with tempfile.TemporaryDirectory() as folder:
    got, left, right = render(Path(folder).resolve())
assert got == rate and len(left) > 0.99*length*rate
mono = [(a+b)/2 for a, b in zip(left, right)]


def level(start, end):
    part = mono[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def partial(start, end, hz):
    """Complex amplitude through a Hann window."""
    first, last = int(start*rate), int(end*rate)
    step, x, y = 2*math.pi/(last-first), 0, 0
    for i in range(first, last):
        v = mono[i]*(0.5-0.5*math.cos(step*(i-first)))
        x += v*math.cos(2*math.pi*hz*i/rate)
        y -= v*math.sin(2*math.pi*hz*i/rate)
    return complex(x, y)


def cents(start, hz):
    """Pitch from the phase advance between two windows, weighted by strength."""
    total = weight = 0
    for k in range(1, 5):
        a, b = partial(start, start+0.3, k*hz), partial(start+0.15, start+0.45, k*hz)
        turn = (b/a if a else 1)
        size = abs(a)*abs(b)
        total += size*math.atan2(turn.imag, turn.real)/(2*math.pi*0.15)/(k*hz)
        weight += size
    return 1731*total/weight


hertz = lambda note: 440*2**((note-69)/12)
for i, note in enumerate(notes):
    error = cents(0.2+1.6*i+0.6, hertz(note))
    print(f'MIDI {note}: {error:+.1f} cents, {level(0.2+1.6*i+0.5, 0.2+1.6*i+1.1):.1f} dB')
    assert abs(error) < 12, note
steps = [level(ladder+1.4*i+0.4, ladder+1.4*i+0.9) for i in range(4)]
print('Velocity 20/45/80/127:', *(f'{v:.1f}' for v in steps))
assert all(b-a > 2 for a, b in zip(steps, steps[1:]))
before, quiet, after, low, reset = (level(swell+t, swell+t+0.4) for t in (0.55, 1.55, 2.7, 3.75, 4.9))
print(f'CC11 127/0/127/30/reset: {before:.1f} {quiet:.1f} {after:.1f} {low:.1f} {reset:.1f}')
assert quiet < before-15 and low < before-6 and abs(after-before) < 3 and abs(reset-before) < 3
# A slur keeps the bow moving. A new stroke turns it round.
dips = [min(level(t+0.6+k*0.01, t+0.63+k*0.01) for k in range(12))-level(t+0.4, t+0.58)
        for t in (joins+1.6*i for i in range(2*len(pairs)))]
slurred, turned = sum(dips[::2])/len(pairs), sum(dips[1::2])/len(pairs)
print('Dip at each slur / new stroke:', *(f'{a:.1f}/{b:.1f}' for a, b in zip(dips[::2], dips[1::2])), f'mean {slurred:.1f}/{turned:.1f} dB')
assert slurred > turned+1
# Short strokes must ring at their pitch early on. A scraping start has weak, unsteady partials.
def clarity(begin, start, length):
    """Level at the partials against the level between them, averaged over the short strokes."""
    clear = []
    for i, note in enumerate(repeated):
        at, hz = begin+0.23*i+start, hertz(note)
        power = lambda shift: sum(abs(partial(at, at+length, (k+shift)*hz))**2 for k in range(1, 13))
        clear.append(10*math.log10(3*power(0)/(power(0.4)+power(0.5)+power(0.6))))
    return sum(clear)/len(clear)


plain = clarity(strokes, 0.02, 0.18)
smooth, biting = (clarity(t, 0.02, 0.18) for t in written[:2])
print(f'Clarity: automatic {plain:.1f} dB, CC16 0/127 {smooth:.1f}/{biting:.1f} dB')
assert plain > 20 and smooth > biting+5
loud = [level(t, t+0.23*len(repeated)) for t in written[2:]]
print('Level, CC17 20/110, CC18 20/110:', *(f'{v:.1f}' for v in loud))
assert loud[1] > loud[0]+0.5 and loud[2] > loud[3]+3
pair = [abs(partial(chord+0.5, chord+1.1, hertz(n))) for n in (59, 67)]
assert min(pair) > 0.05*max(pair)
side = sum((a-b)**2 for a, b in zip(left, right))/sum(a*a+b*b for a, b in zip(left, right))
print(f'Stereo difference {side:.3f}, peak {max(map(abs, left+right)):.2f}, tail {level(length-0.5, length):.0f} dB')
assert 0.01 < side < 1 and max(map(abs, left+right)) < 1 and level(length-0.5, length) < -60
print(f'Bonbon Cello {rate} Hz: PASS')
