"""Render Bonbon Piano in REAPER and measure the result.

python3 -B tests/piano.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken or uneven keys. They do not judge how the piano sounds.
"""
import math
import sys

from rendered import render

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF, CC = 0x90, 0x80, 0xb0
grand = '50 50 50 50 180 -12 0 50'  # Resonance 0
events, clock = [], 0.2
for key in range(21, 109):
    events += [(clock, ON, key, 80), (clock+0.4, OFF, key, 0)]
    clock += 0.5
ladder = clock
for velocity in (10, 40, 80, 127):
    events += [(clock, ON, 60, velocity), (clock+0.8, OFF, 60, 0)]
    clock += 1.4
long, held = clock, (28, 45, 60, 72, 84, 96)
for key in held:
    events += [(clock, ON, key, 90), (clock+1.6, OFF, key, 0)]
    clock += 2.4
repeats = clock
events += [e for i in range(16) for e in ((clock+0.1*i, ON, 69, 90), (clock+0.1*i+0.07, OFF, 69, 0))]
clock += 3
# Seventy keys under the pedal need more than the 64 voices.
pedal = clock
events += [(clock, CC, 64, 127), (clock+3, CC, 64, 0)]
events += [e for i in range(70) for e in ((clock+0.1+0.02*i, ON, 21+i, 70), (clock+0.13+0.02*i, OFF, 21+i, 0))]
length = clock+6


def level(sound, start, end):
    part = sound[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def pitch(sound, start, key):
    """Cents from equal temperament at the first partial, from its phase advance."""
    hz, turns = 440*2**((key-69)/12), []
    size, step = int(0.3*rate), int(0.1*rate)
    for first in (int(start*rate), int(start*rate)+step):
        x = y = 0
        for i in range(first, first+size):
            v = sound[i]*(0.5-0.5*math.cos(2*math.pi*(i-first)/size))
            x += v*math.cos(2*math.pi*hz*i/rate)
            y -= v*math.sin(2*math.pi*hz*i/rate)
        turns.append(complex(x, y))
    ratio = turns[1]/turns[0]
    return 1731*math.atan2(ratio.imag, ratio.real)*rate/(2*math.pi*step)/hz


left, right = render('bonbon-piano', grand, events, length, rate)
mono = [(a+b)/2 for a, b in zip(left, right)]
keys = [10*math.log10(sum(10**(level(c, 0.2+0.5*i, 0.55+0.5*i)/10) for c in (left, right))) for i in range(88)]
steps = [v-sum(keys[max(0, i-4):i+5])/len(keys[max(0, i-4):i+5]) for i, v in enumerate(keys)]
worst = max(range(88), key=lambda i: abs(steps[i]))
print('Every seventh key:', *(f'{v:.0f}' for v in keys[::7]), f'dB. Furthest from its neighbours: MIDI {21+worst}, {steps[worst]:+.1f} dB')
assert abs(steps[worst]) < 7
loud = [level(mono, ladder+1.4*i, ladder+1.4*i+0.5) for i in range(4)]
print('Velocity 10/40/80/127:', *(f'{v:.1f}' for v in loud))
assert all(b-a > 4 for a, b in zip(loud, loud[1:]))
# A harder blow must also be brighter. The second difference stands for the high partials.
sharp = [mono[i+1]-2*mono[i]+mono[i-1] for i in range(1, len(mono)-1)]
bright = [level(sharp, ladder+1.4*i, ladder+1.4*i+0.3)-level(mono, ladder+1.4*i, ladder+1.4*i+0.3) for i in range(4)]
print('High partials against the whole:', *(f'{v:.1f}' for v in bright), 'dB')
assert bright[3] > bright[1]+3
for i, key in enumerate(held):
    at = long+2.4*i
    early, late, gone = level(mono, at, at+0.3), level(mono, at+1, at+1.2), level(mono, at+2.1, at+2.3)
    error = pitch(mono, at+0.1, key)
    print(f'MIDI {key}: {error:+.1f} cents, after 1 s {late-early:.0f} dB, 0.5 s after release {gone-early:.0f} dB')
    # The high octaves are the first to go dead.
    assert abs(error) < 12 and late > early-45
    assert key > 89 or gone < early-40
hits = [level(mono, repeats+0.1*i, repeats+0.1*i+0.1) for i in range(16)]
print('Sixteen quick repeats:', f'{min(hits):.1f} to {max(hits):.1f} dB')
assert max(hits)-min(hits) < 4
side = sum((a-b)**2 for a, b in zip(left, right))/sum((a+b)**2 for a, b in zip(left, right))
peak = max(map(abs, left+right))
print(f'Side against middle {10*math.log10(side):.1f} dB, peak {peak:.2f}, after the pedal {level(mono, length-1, length):.0f} dB')
assert -12 < 10*math.log10(side) < 3 and 0.02 < peak < 1 and level(mono, length-1, length) < -60

# Every corner of the four string knobs, struck as hard as possible, must stay bounded.
corner = [(0.1, CC, 64, 127)]+[(0.2+0.1*i, ON, key, 127) for i, key in enumerate((21, 40, 60, 80, 96, 108, 108, 60))]+[(1.2, CC, 64, 0)]
for hammer, strike, decay, stiffness in ((0, 0, 0, 100), (0, 100, 100, 0), (100, 0, 100, 100), (100, 100, 100, 100), (100, 100, 0, 0)):
    values = f'{hammer} {strike} {decay} {stiffness} 180 -24 100 100'
    a, b = render('bonbon-piano', values, corner, 3, rate)
    peak = max(map(abs, a+b))
    print(f'{values}: peak {peak:.2f}')
    assert 0.001 < peak < 0.9
print(f'Bonbon Piano {rate} Hz: PASS')
