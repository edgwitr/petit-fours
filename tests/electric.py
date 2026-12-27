"""Render Bonbon Electric or Bass in REAPER and measure the strings, the hands and the pickups.
Lava Cake follows for the amplifier.

python3 -B tests/electric.py electric|bass [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import cmath
import math
import sys

from rendered import render

name = sys.argv[1]
rate = int(sys.argv[2]) if len(sys.argv) > 2 else 48000
ON, OFF, CC, WHEEL = 0x90, 0x80, 0xb0, 0xe0
bass = name == 'bass'
low = 12 if bass else 24
middle = 40 if bass else 57
ways = dict(finger=low, pick=low+2, slap=low+4, mute=low+5, harmonic=low+7)
left_hand = dict(legato=low+9, slide=low+11)


def values(position=16, hardness=50, tone=65, pickup=2, play=0, level=-12):
    return f'{position} {hardness} 50 50 80 {level} {tone} {pickup} - {play}'


def play(setting, events, length, amp=None):
    left, right = render('bonbon-'+name, setting, events, length, rate, amp and [('lava-cake', amp)])
    assert left == right, 'pickups and a speaker are one source'
    assert max(map(abs, left)) < 0.99
    return left


def level(track, start, end):
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def high(track, start, end):
    """Level of the second difference, which stands for the high partials, against the whole."""
    a, b = int(start*rate), int(end*rate)
    return level([track[i+1]-2*track[i]+track[i-1] for i in range(a, b)], 0, end-start)-level(track, start, end)


def partial(track, start, hz, size=0.3):
    first, count = int(start*rate), int(size*rate)
    turn = cmath.exp(-2j*math.pi*hz/rate)
    x, w = 0, cmath.exp(-2j*math.pi*hz*first/rate)
    for i in range(count):
        x += track[first+i]*(0.5-0.5*math.cos(2*math.pi*i/count))*w
        w *= turn
    return x


def cents(track, start, note):
    hz, total, weight = 440*2**((note-69)/12), 0, 0
    for k in (1, 2, 3):
        a, b = partial(track, start, k*hz), partial(track, start+0.1, k*hz)
        size = abs(a)*abs(b)
        total += size*cmath.phase(b/a)/(2*math.pi*0.1)/(k*hz)
        weight += size
    return 1731*total/weight


def notes(keys, way=None, velocity=95, hold=0.8, gap=0.2, first=0.3):
    events = [(0.1, ON, ways[way], 100), (0.15, OFF, ways[way], 0)] if way else []
    for i, n in enumerate(keys):
        t = first+i*(hold+gap)
        events += [(t, ON, n, velocity), (t+hold, OFF, n, 0)]
    return events, [first+i*(hold+gap) for i in range(len(keys))], first+len(keys)*(hold+gap)+0.5


# Every string and the notes between, straight from the pickup.
scale = range(28, 61, 3) if bass else range(40, 86, 5)
events, starts, length = notes(scale)
track = play(values(), events, length)
tune = [cents(track, t+0.15, n) for t, n in zip(starts, scale)]
loud = [level(track, t+0.01, t+0.5) for t in starts]
print('Cents:', *(f'{v:+.1f}' for v in tune), '| level:', *(f'{v:.0f}' for v in loud))
assert max(map(abs, tune)) < 6 and max(loud)-min(loud) < 12
events, starts, length = [], [0.2+i for i in range(4)], 5
for t, v in zip(starts, (10, 40, 80, 127)):
    events += [(t, ON, middle, v), (t+0.7, OFF, middle, 0)]
track = play(values(), events, length)
steps, edge = [level(track, t, t+0.5) for t in starts], [high(track, t, t+0.1) for t in starts]
print('Velocity 10/40/80/127:', *(f'{v:.1f}' for v in steps), '| high partials:', *(f'{v:.1f}' for v in edge))
assert all(b-a > 2 for a, b in zip(steps, steps[1:])) and edge[3] > edge[1]+1 and level(track, 4.8, 5) < -80

# The low white keys choose the way to play and make no sound.
found = {}
for way in ways:
    events, starts, length = notes((middle,), way, hold=1.3, first=0.5)
    track = play(values(), events, length)
    assert level(track, 0, 0.45) < -100, way
    found[way] = level(track, 0.5, 0.7), high(track, 0.5, 0.7), level(track, 1.4, 1.7)-level(track, 0.5, 0.7)
print('Loudness, high partials, later:', *(f'{w} {a:.0f}/{b:.0f}/{c:.0f}' for w, (a, b, c) in found.items()))
assert max(v[0] for v in found.values())-min(v[0] for v in found.values()) < 9
assert found['finger'][1]+3 < found['pick'][1] < found['slap'][1] and found['mute'][2] < found['finger'][2]-20

# The wheel bends two semitones each way and lets go again. CC1 swings around the note.
events = [(0.2, ON, middle, 100), (0.8, WHEEL, 127, 127), (1.5, WHEEL, 0, 0), (2.2, WHEEL, 0, 64), (2.9, CC, 1, 127), (3.9, OFF, middle, 0)]
track = play(values(), events, 4.5)
bent = [cents(track, t, n) for t, n in ((0.35, middle), (0.95, middle+2), (1.65, middle-2), (2.35, middle))]
sway = [cents(track, 3+i*0.045, middle) for i in range(8)]
print('Bend 0/+2/-2/0, cents off:', *(f'{v:+.1f}' for v in bent))
assert max(map(abs, bent)) < 6

# After a picked note the left hand goes on alone: hammer on, pull off, slide up, slide down.
# Nothing jumps where they join, and a slide passes the frets between.
events, joins = [(0.1, ON, ways['pick'], 100), (0.15, OFF, ways['pick'], 0)], []
line = (middle, None), (middle+2, 'legato'), (middle, 'legato'), (middle+5, 'slide'), (middle-2, 'slide')
for i, (n, way) in enumerate(line):
    t = 0.3+0.7*i
    if way:
        events += [(t-0.1, ON, left_hand[way], 100), (t-0.05, OFF, left_hand[way], 0)]
    events += [(t, ON, n, 90), (t+0.7, OFF, n, 0)]
    joins.append(t)
track = play(values(), events, 4.5)
tune = [cents(track, t+0.25, n) for t, (n, _) in zip(joins, line)]
before, after = ([level(track, t+a, t+b) for t in joins[1:]] for a, b in ((-0.105, -0.005), (0.005, 0.105)))
step = [abs(track[i+1]-track[i]) for i in range(len(track)-1)]
crack = [max(step[int((t-0.001)*rate):int((t+0.004)*rate)])/max(step[int(0.29*rate):int(0.9*rate)]) for t in joins[1:]]
passing = level(track, joins[3]+0.05, joins[3]+0.1)-level(track, joins[3]-0.05, joins[3])
print('Legato and slide, cents:', *(f'{v:+.1f}' for v in tune), '| level across the joins:',
      *(f'{b-a:+.1f}' for a, b in zip(before, after)), '| steepest step against the pick:', *(f'{v:.2f}' for v in crack))
assert max(map(abs, tune)) < 6 and all(-7 < b-a < 9 for a, b in zip(before, after)) and max(crack) < 2.5 and passing > -8

# A neck pickup hears more of the slowest partial than one at the bridge. Tone closes the top.
events, starts, length = notes((middle,))
closed, wide = (high(play(values(play=1, tone=v), events, length), 0.3, 0.5) for v in (0, 100))
neck, bridge = (20*math.log10(abs(partial(t, 0.4, 440*2**((middle-69)/12))))-level(t, 0.4, 0.7)
                for t in (play(values(play=1, pickup=v), events, length) for v in (0, 1)))
print(f'Tone 0/100, high partials: {closed:.1f} {wide:.1f}. Neck/bridge, first partial: {neck:.1f} {bridge:.1f}')
assert neck > bridge+2 and closed < wide-6

# Drive adds partials and holds the note up, at about the same loudness.
chord = [(0.2, ON, middle, 100), (0.2, ON, middle+7, 100), (3, OFF, middle, 0), (3, OFF, middle+7, 0)]
clean, driven = (play(values(pickup=1), chord, 4, f'{v} 5400 100 45 0 {int(bass)}') for v in (0, 90))
fade = [level(t, 2.5, 2.9)-level(t, 0.3, 0.7) for t in (clean, driven)]
rise = level(driven, 0.3, 0.7)-level(clean, 0.3, 0.7)
extra = [abs(partial(t, 0.5, 440*2**((middle-69)/12)/2))/abs(partial(t, 0.5, 440*2**((middle-69)/12))) for t in (clean, driven)]
print(f'Drive 0/90: fades by {fade[0]:.0f}/{fade[1]:.0f} dB, loudness {rise:+.1f} dB, tone below the fifth {extra[0]:.3f}/{extra[1]:.3f}')
assert fade[1] > fade[0]+4 and abs(rise) < 8 and extra[1] > 2.5*extra[0] and level(driven, 3.8, 4) < -60

chord = [(0.1, ON, n, 127) for n in (scale[0], middle, scale[-1])]+[(1, OFF, n, 0) for n in (scale[0], middle, scale[-1])]
tops = [max(map(abs, play(f'{a} {b} {c} {d} {r} -20 {t} {p} - {w}', chord, 2, g and f'{g} 9000 100 100 0 0'))) for a, b, c, d, r, t, p, w, g in
        ((3, 100, 100, 0, 3000, 100, 2, 2, 100), (50, 0, 0, 100, 20, 0, 0, 3, 0), (3, 100, 100, 0, 20, 100, 1, 4, 0), (3, 0, 0, 100, 20, 0, 1, 1, 100))]
print('Peaks at the ends of the knobs:', *(f'{v:.2f}' for v in tops))
assert min(tops) > 0.0005
print(f'Bonbon {name.title()} {rate} Hz: PASS')
