"""Render Bonbon Cymbal in REAPER and measure its spots, its ring and repeated blows.

python3 -B tests/cymbal.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import math
import sys

from rendered import render

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF = 0x90, 0x80
STYLES = dict(jazz='20 50 50 50 -12', rock='21 30 35 70 -12', dark='22 65 60 25 -12', dry='20 15 20 55 -12')


def play(setting, blows, length):
    events = [event for start, velocity, note in blows
              for event in ((start, ON, note, velocity), (start+0.05, OFF, note, 0))]
    left, right = render('bonbon-cymbal', setting, sorted(events), length, rate)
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
    single = [play(setting, [(0.1, v, 51)], 0.6) for v in (20, 60, 127)]
    steps = [level(track, 0.1, 0.4) for track in single]
    share = [hiss(track, 0.1, 0.4)-level(track, 0.1, 0.4) for track in single]
    print(f'{name}: velocity 20/60/127 {steps[0]:.0f} {steps[1]:.0f} {steps[2]:.0f} dB, '
          f'share of highs {share[0]:.0f} to {share[2]:.0f} dB, peak {max(map(abs, single[2])):.2f}')
    # From a touch that hardly sounds to a blow with the whole arm, which is brighter too.
    assert steps[1]-steps[0] > 15 and steps[2]-steps[1] > 12 and share[2] > share[0]+3
assert level(play(STYLES['jazz'], [(0.1, 127, 60)], 0.6), 0.1, 0.6) < -100

# The bell has its weight around 2 to 6 kHz, so the very top has a smaller share. Wash and Ring both make the end longer.
bow, bell = (play(STYLES['jazz'], [(0.1, 100, key)], 0.6) for key in (51, 53))
share = [hiss(track, 0.2, 0.5)-level(track, 0.2, 0.5) for track in (bow, bell)]
print('Share of highs, bow/bell: {:.1f}/{:.1f} dB'.format(*share))
assert share[1] < share[0]-1
dry, washed, ringing = (play(f'20 {wash} {ring} 50 -12', [(0.1, 110, 51)], 2.6) for wash, ring in ((0, 30), (100, 30), (0, 90)))
ends = [hiss(track, 2, 2.5)-hiss(track, 0.1, 0.3) for track in (dry, washed, ringing)]
print('Highs two seconds later, dry/wash/ring: {:.0f}/{:.0f}/{:.0f} dB'.format(*ends))
assert min(ends[1:]) > ends[0]+6 and max(ends) < -6

# A pattern builds up a wash that settles, and falls silent in the end.
quick = play(STYLES['dark'], [(0.1+0.1*i, 100, 51) for i in range(80)], 9)
steps = [level(quick, 0.1+i, 1.1+i) for i in range(8)]
print('80 blows, second by second:', ' '.join(f'{v:.1f}' for v in steps), 'dB')
assert abs(steps[7]-steps[5]) < 1.5 and steps[7]-steps[0] < 8 and level(quick, 8.7, 9) < steps[7]-6
for setting in ('12 0 0 0 -24', '24 100 100 100 -24', '12 100 100 100 -24', '24 0 0 0 -24'):
    top = max(map(abs, play(setting, [(0.1, 127, 51), (0.15, 127, 53), (0.6, 1, 51)], 1.2)))
    print(f'{setting}: peak {top:.3f}')
    assert 0.0005 < top
print(f'Bonbon Cymbal {rate} Hz: PASS')
