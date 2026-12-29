"""Render Bonbon Snare in REAPER and measure the skins, the wires and repeated blows.

python3 -B tests/snare.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import math
import sys

from rendered import render

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF = 0x90, 0x80
STYLES = dict(funk='255 40 45 60 60 100 -12', jazz='227 0 50 50 50 30 -12', pop='218 10 55 25 45 60 -12', deep='150 10 60 5 40 40 -12')


def play(setting, blows, length):
    events = []
    for start, velocity, note in blows:
        events += [(start, ON, note, velocity), (start+0.05, OFF, note, 0)]
    left, right = render('bonbon-snare', setting, events, length, rate)
    assert max(map(abs, left+right)) < 0.99, setting
    return [(a+b)/2 for a, b in zip(left, right)]


def level(track, start, end):
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def hiss(track, start, end):
    # Two differences in a row leave little below 2 kHz. The step keeps the pitch at any rate.
    step = rate//44100
    part = track[int(start*rate):int(end*rate)]
    part = [a-2*b+c for a, b, c in zip(part, part[step:], part[2*step:])]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def tone(track, start, hz, size=0.1):
    first, n = int(start*rate), int(size*rate)
    part = [track[first+i]*(0.5-0.5*math.cos(2*math.pi*i/n)) for i in range(n)]
    turn = 2*math.pi*hz/rate
    return math.hypot(sum(v*math.cos(turn*i) for i, v in enumerate(part)), sum(v*math.sin(turn*i) for i, v in enumerate(part)))


for name, setting in STYLES.items():
    track = play(setting, [(0.1+i, v, 38) for i, v in enumerate((20, 60, 127))]+[(3.1, 127, 60)], 4)
    steps = [level(track, 0.1+i, 0.3+i) for i in range(3)]
    print(f'{name}: velocity 20/60/127 {steps[0]:.0f} {steps[1]:.0f} {steps[2]:.0f} dB, 0.8 s later '
          f'{level(track, 2.9, 3):.0f} dB, another key {level(track, 3.2, 4):.0f} dB, peak {max(map(abs, track)):.2f}')
    # From a touch that hardly sounds to a blow with the whole arm.
    assert steps[1]-steps[0] > 15 and steps[2]-steps[1] > 12
    assert level(track, 3.2, 4) < -60

# The wires answer the stick a few milliseconds late and go on after it has gone.
loose, bare = (play(f'227 0 {wires} 50 50 0 -12', [(0.1, 110, 38)], 1) for wires in (50, 0))
late = [hiss(track, 0.12, 0.16) for track in (loose, bare)]
print(f'Buzz 20 ms after the blow with and without wires: {late[0]:.0f}/{late[1]:.0f} dB')
assert late[0] > late[1]+8
# A soft blow keeps its buzz, because the wires lie on the skin and need little to fly.
soft, hard = (play(STYLES['jazz'], [(0.1, v, 38)], 1) for v in (30, 127))
share = [hiss(track, 0.12, 0.16)-level(track, 0.1, 0.16) for track in (soft, hard)]
print('Share of buzz, soft/hard: {:.1f}/{:.1f} dB'.format(*share))
assert share[0] > share[1]-2
slack, tight = (play(f'227 0 50 {tension} 50 0 -12', [(0.1, 60, 38)], 3) for tension in (0, 100))
fall = [hiss(track, 0.25, 0.3)-hiss(track, 0.12, 0.16) for track in (slack, tight)]
print('Tension 0/100, buzz 0.13 s later: {:.0f}/{:.0f} dB'.format(*fall))
assert fall[0] > fall[1]+6
assert level(tight, 2.5, 3) < -100, 'wires at rest must be silent'

# The rim wakes the shell, which sings above the lowest swing of the skin and rings longer.
middle, rim = (play('227 0 50 50 50 0 -12', [(0.1, 110, key)], 1) for key in (38, 40))
rings = [max(tone(track, 0.2, 480*2**(i/24), 0.2) for i in range(30))/tone(track, 0.1, 227) for track in (middle, rim)]
print(f'Rim against middle, 480 to 1100 Hz after 0.1 s: {20*math.log10(rings[1]/rings[0]):.0f} dB more')
assert rings[1] > 2*rings[0]

# In a closed rimshot the stick rings, not the skin, and the hand stops what rang before.
# The stick is another one every time, so four blows count together.
click, blow = (play('227 0 50 50 50 50 -12', [(0.1+0.5*i, 110, key) for i in range(4)], 2.1) for key in (37, 38))
stick = [math.prod(max(tone(track, t+0.003, 330*2**(i/48), 0.05) for i in range(-3, 4))/tone(track, t+0.003, 227, 0.05)
                   for t in (0.1, 0.6, 1.1, 1.6))**0.25 for track in (click, blow)]
print(f'Closed rimshot: {20*math.log10(stick[0]/stick[1]):.0f} dB more stick against skin than a plain blow, peak {max(map(abs, click)):.2f}')
assert stick[0] > 4*stick[1] and level(click, 0.3, 0.4) < level(click, 0.1, 0.13)-25
soft = play('227 0 50 50 50 50 -12', [(0.1, 20, 37)], 0.6)
assert level(click, 0.1, 0.2)-level(soft, 0.1, 0.2) > 25
rung, stopped = (play('150 0 0 50 50 0 -12', [(0.1, 110, 38)]+more, 1) for more in ([], [(0.14, 20, 37)]))
print(f'Hand on a ringing skin: {level(stopped, 0.2, 0.3)-level(rung, 0.2, 0.3):.0f} dB')
assert level(stopped, 0.2, 0.3) < level(rung, 0.2, 0.3)-10

# A click right after a blow, while that stick still sinks in, must not be thrown back by it.
# Two sounds at once add up to twice the peak at most.
near = [max(map(abs, play('227 0 50 50 50 50 -12', [(0.1, 110, 38), (0.1+gap, 96, 37)], 0.4))) for gap in (0.0011, 0.0021, 0.0032)]
print(f'Closed rimshot 1 to 3 ms after a blow: peak {max(near):.2f}, the blow alone {max(map(abs, blow)):.2f}')
assert max(near) < 2*max(map(abs, blow))

found = []
for tune in (150, 300):
    track = play(f'{tune} 10 0 50 20 0 -12', [(0.1, 100, 38)], 0.5)
    found.append(max((tone(track, 0.12, 100*2**(i/12)), 100*2**(i/12)) for i in range(28))[1])
print('Tune 150/300 sounds at {:.0f}/{:.0f} Hz'.format(*found))
assert 0.8 < math.log2(found[1]/found[0]) < 1.2

# Blows into skins and wires that still move.
quick = play(STYLES['jazz'], [(0.1+0.06*i, 90, 38) for i in range(32)], 4)
steps = [level(quick, 0.1+0.06*i, 0.16+0.06*i) for i in range(32)]
print(f'32 quick blows: {min(steps):.0f} to {max(steps):.0f} dB, then {level(quick, 3.5, 4):.0f} dB')
assert max(steps)-min(steps) < 8 and level(quick, 3.5, 4) < steps[-1]-35
for setting in ('120 0 100 0 0 100 -24', '400 0 100 100 100 0 -24', '120 100 0 100 100 100 -24', '400 100 100 0 0 0 -24'):
    top = max(map(abs, play(setting, [(0.1, 127, 38), (0.15, 127, 38), (0.2, 127, 37), (0.6, 1, 38)], 1.2)))
    print(f'{setting}: peak {top:.3f}')
    assert 0.0005 < top
print(f'Bonbon Snare {rate} Hz: PASS')
