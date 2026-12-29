"""Tap the body of one string instrument in REAPER and measure the wood.

python3 -B tests/taps.py guitar|violin|viola|cello|contrabass [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
"""
import math
import sys

from rendered import render

name = sys.argv[1]
rate = int(sys.argv[2]) if len(sys.argv) > 2 else 48000
bowed = ('violin', 'viola', 'cello', 'contrabass')
values = '26 50 50 50 120 -14 50 1' if name == 'guitar' else f'1 50 50 30 300 -13 50 {bowed.index(name)} 80 50 50 0 50 50 11'
taps = dict(palm=25, thumb=27, fingers=30, knuckle=32, nail=34)
if name == 'contrabass':
    taps = {tap: key-12 for tap, key in taps.items()}
events, starts, clock = [], {}, 0.2
for velocity in (50, 110, 127):
    for tap, key in taps.items():
        events += [(clock, 0x90, key, velocity), (clock+0.05, 0x80, key, 0)]
        starts[tap, velocity] = clock
        clock += 1
rolls = clock
for i in range(16):
    events += [(clock, 0x90, taps['palm']+2*(i % 2), 127), (clock+0.05, 0x80, taps['palm']+2*(i % 2), 0)]
    clock += 0.07
length = clock+1.5
left, right = render('bonbon-guitar' if name == 'guitar' else 'bonbon-strings', values, events, length, rate)
mono = [(a+b)/2 for a, b in zip(left, right)]


def level(track, start, end):
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


# How fast the wave moves, as a frequency in Hz.
def height(start):
    a = int(start*rate)
    part = mono[a:a+rate//10]
    speed = sum((y-x)**2 for x, y in zip(part, part[1:]))/sum(v*v for v in part)
    return rate*math.asin(min(1, math.sqrt(speed)/2))/math.pi


loud = {k: level(mono, t, t+0.05) for k, t in starts.items()}
hz = {k: height(t) for k, t in starts.items()}
for tap in taps:
    print(f'{tap}: velocity 50/110/127', *(f'{loud[tap, v]:.0f} dB {hz[tap, v]:.0f} Hz ' for v in (50, 110, 127)),
          f'after 0.7 s {level(mono, starts[tap, 110]+0.7, starts[tap, 110]+0.95):.0f} dB')
    assert loud[tap, 50]+6 < loud[tap, 110] < loud[tap, 127] and hz[tap, 50] < hz[tap, 127]
    assert level(mono, starts[tap, 110]+0.7, starts[tap, 110]+0.95) < loud[tap, 110]-50
row = [hz[tap, 110] for tap in taps]
assert row == sorted(row) and row[-1] > 5*row[0], row
assert max(loud[tap, 110] for tap in taps)-min(loud[tap, 110] for tap in taps) < 16
top = max(map(abs, left+right))
print(f'Roll {level(mono, rolls, clock):.0f} dB, peak {top:.2f}, tail {level(mono, length-0.3, length):.0f} dB')
assert top < 0.99 and level(mono, length-0.3, length) < -80
print(f'Taps on {name.title()} {rate} Hz: PASS')
