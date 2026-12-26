"""Render one Bonbon instrument in REAPER and measure the result.

python3 -B tests/voices.py guitar [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
The bowed strings and the piano have their own files, bowed.py and piano.py.
"""
import math
import sys

from rendered import render

ON, OFF, CC = 0x90, 0x80, 0xb0
# Values, notes, allowed cents, allowed jump between neighbours in dB, settings at both ends.
CASES = {
    'guitar': ('22 50 50 50 120 -14 50 0', range(40, 85, 2), 5, 9, (
        '3 100 100 0 20 -24 0 1', '50 0 0 100 3000 -24 100 0', '3 0 100 100 20 -24 100 1')),
}
name = sys.argv[1]
values, notes, tuning, jump, ends = CASES[name]
rate = int(sys.argv[2]) if len(sys.argv) > 2 else 48000
hold, gap = 0.7, 0.3
events, clock = [], 0.2


def play(note, velocity, hold=hold, gap=gap):
    """Queue one note and return its start."""
    global clock
    start = clock
    events.extend(((clock, ON, note, velocity), (clock+hold, OFF, note, 0)))
    clock += hold+gap
    return start


scale = [play(n, 90) for n in notes]
middle = notes[len(notes)//2]
ladder = [play(middle, v) for v in (10, 40, 80, 127)]
repeats = [play(middle, 90, 0.08, 0.02) for _ in range(12)]
length = clock+4
left, right = render('bonbon-'+name, values, events, length, rate)
mono = [(a+b)/2 for a, b in zip(left, right)]


def level(track, start, end):
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def cents(start, hz):
    """Pitch from the phase advance of the first partials, weighted by strength."""
    def partial(begin, hz):
        first, size = int(begin*rate), int(0.3*rate)
        x = y = 0
        for i in range(size):
            v = mono[first+i]*(0.5-0.5*math.cos(2*math.pi*i/size))
            turn = 2*math.pi*hz*(first+i)/rate
            x += v*math.cos(turn)
            y -= v*math.sin(turn)
        return complex(x, y)
    total = weight = 0
    for k in (1, 2):
        a, b = partial(start, k*hz), partial(start+0.1, k*hz)
        turn, size = (b/a if a else 1), abs(a)*abs(b)
        total += size*math.atan2(turn.imag, turn.real)/(2*math.pi*0.1)/(k*hz)
        weight += size
    return 1731*total/weight


tune = [cents(t+0.2, 440*2**((n-69)/12)) for t, n in zip(scale, notes)]
loud = [level(mono, t+0.01, t+0.5) for t in scale]
print('Cents:', *(f'{v:+.1f}' for v in tune))
print('Level:', *(f'{v:.0f}' for v in loud))
assert max(map(abs, tune)) < tuning
assert max(abs(a-b) for a, b in zip(loud, loud[1:])) < jump
steps = [level(mono, t, t+0.5) for t in ladder]
# The second difference stands for the high partials.
sharp = [mono[i+1]-2*mono[i]+mono[i-1] for i in range(1, len(mono)-1)]
bright = [level(sharp, t, t+0.5)-v for t, v in zip(ladder, steps)]
print('Velocity 10/40/80/127:', *(f'{v:.1f}' for v in steps), '| high partials', *(f'{v:.1f}' for v in bright))
assert all(b-a > 2 for a, b in zip(steps, steps[1:])) and bright[3] > bright[1]+2
print('Twelve quick repeats:', *(f'{level(mono, t, t+0.08):.0f}' for t in repeats))
side = [a-b for a, b in zip(left, right)]
apart = level(side, 0, length)-level(mono, 0, length)
top = max(map(abs, left+right))
print(f'Side against middle {apart:.1f} dB, peak {top:.2f}, tail {level(mono, length-0.5, length):.0f} dB')
assert -30 < apart < 6 and top < 1 and level(mono, length-0.5, length) < -60
for setting in ends:
    chord = [(0.1, ON, n, 127) for n in (notes[0], middle, notes[-1])]
    chord += [(1, OFF, n, 0) for n in (notes[0], middle, notes[-1])]
    a, b = render('bonbon-'+name, setting, chord, 2, rate)
    top = max(map(abs, a+b))
    print(f'{setting}: peak {top:.2f}')
    assert 0.0005 < top < 1
print(f'Bonbon {name.title()} {rate} Hz: PASS')
