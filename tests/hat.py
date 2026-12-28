"""Render Bonbon Hat in REAPER and measure the plates, the foot and repeated blows.

python3 -B tests/hat.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import math
import sys

from rendered import render

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF, CONTROL = 0x90, 0x80, 0xB0
STYLES = dict(funk='14 20 40 50 50 70 50 -12', jazz='14 25 35 60 40 30 50 -12', pop='13 25 60 50 55 50 50 -12', dark='15.5 45 50 60 25 40 50 -12')


def play(setting, blows, length, foot=()):
    events = [(start, CONTROL, 4, value) for start, value in foot]
    for start, velocity, note in blows:
        events += [(start, ON, note, velocity), (start+0.05, OFF, note, 0)]
    left, right = render('bonbon-hat', setting, sorted(events), length, rate)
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


for name, setting in STYLES.items():
    track = play(setting, [(0.1+0.6*i, v, 42) for i, v in enumerate((20, 60, 127))]+[(2.4, 127, 60)], 3)
    steps = [level(track, 0.1+0.6*i, 0.2+0.6*i) for i in range(3)]
    print(f'{name}: velocity 20/60/127 {steps[0]:.0f} {steps[1]:.0f} {steps[2]:.0f} dB, '
          f'another key {level(track, 2.45, 3):.0f} dB, peak {max(map(abs, track)):.2f}')
    # From a touch that hardly sounds to a blow with the whole arm.
    assert steps[1]-steps[0] > 15 and steps[2]-steps[1] > 12
    assert level(track, 2.45, 3) < -60

# A hard blow is not only louder. Its high part grows more than the rest.
soft, hard = (play('14 50 60 50 50 50 50 -12', [(0.1, v, 42)], 0.5) for v in (30, 120))
share = [hiss(track, 0.1, 0.15)-level(track, 0.1, 0.15) for track in (soft, hard)]
print('Share of highs, soft/hard: {:.1f}/{:.1f} dB'.format(*share))
assert share[1] > share[0]+3

# The wider the gap, the longer it rings.
tight, loose, half, wide = (play(f'14 {closed} {opened} 50 50 0 50 -12', [(0.1, 110, key)], 2.3)
                            for closed, opened, key in ((0, 0, 42), (100, 0, 42), (0, 0, 46), (0, 100, 46)))
# Plates that meet keep their highs busy, so half open falls behind only after a while.
falls = [level(track, 2, 2.2)-level(track, 0.1, 0.2) for track in (tight, loose, half, wide)]
print('Two seconds later, tight/loose/half/wide: {:.0f}/{:.0f}/{:.0f}/{:.0f} dB'.format(*falls))
assert all(b > a+3 for a, b in zip(falls, falls[1:]))

# The foot alone makes a sound and stops an open plate. CC4 does the same by hand.
pedal = play('14 0 60 50 50 0 50 -12', [(0.1, 100, 44)], 1)
choked = play('14 0 100 50 50 0 50 -12', [(0.1, 110, 46), (0.5, 40, 44)], 1.2)
rolled = play('14 0 100 50 50 0 50 -12', [(0.1, 110, 46)], 1.2, [(0, 0), (0.5, 127)])
print(f'Foot alone {level(pedal, 0.1, 0.2):.0f} dB, choked open {level(choked, 0.45, 0.5):.0f} to {level(choked, 0.9, 1):.0f} dB, '
      f'by CC4 {level(rolled, 0.45, 0.5):.0f} to {level(rolled, 0.9, 1):.0f} dB')
assert level(pedal, 0.1, 0.2) > -45
for track in (choked, rolled):
    assert level(track, 0.9, 1) < level(track, 0.45, 0.5)-30

# Blows into plates that still move. No two are the same, and none is far off.
quick = play(STYLES['pop'], [(0.1+0.07*i, 90, 42) for i in range(32)], 4)
steps = [level(quick, 0.1+0.07*i, 0.16+0.07*i) for i in range(32)]
print(f'32 quick blows: {min(steps):.1f} to {max(steps):.1f} dB, then {level(quick, 3.5, 4):.0f} dB')
assert 0.3 < max(steps)-min(steps) < 6 and level(quick, 3.5, 4) < steps[-1]-50
for setting in ('10 0 0 0 0 100 50 -24', '18 100 100 100 100 0 50 -24', '10 100 100 100 100 100 50 -24', '18 0 0 0 0 0 50 -24'):
    top = max(map(abs, play(setting, [(0.1, 127, 42), (0.15, 127, 46), (0.6, 1, 44)], 1.2)))
    print(f'{setting}: peak {top:.3f}')
    assert 0.0005 < top
print(f'Bonbon Hat {rate} Hz: PASS')
