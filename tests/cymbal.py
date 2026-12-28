"""Render Bonbon Cymbal in REAPER and measure its spots, its ring, its bloom and repeated blows.

python3 -B tests/cymbal.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import math
import sys

from rendered import render

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF = 0x90, 0x80
STYLES = dict(jazz='20 50 50 50 -12', rock='21 35 35 70 -12', dark='22 60 60 25 -12', dry='20 15 20 55 -12', crash='17 52 40 50 -24')


def play(setting, blows, length, gestures=()):
    events = list(gestures)+[event for start, velocity, note in blows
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
    single = [play(setting, [(0.1, v, 49 if name == 'crash' else 51)], 0.6) for v in (20, 60, 127)]
    steps = [level(track, 0.1, 0.4) for track in single]
    share = [hiss(track, 0.1, 0.4)-level(track, 0.1, 0.4) for track in single]
    print(f'{name}: velocity 20/60/127 {steps[0]:.0f} {steps[1]:.0f} {steps[2]:.0f} dB, '
          f'share of highs {share[0]:.0f} to {share[2]:.0f} dB, peak {max(map(abs, single[2])):.2f}')
    # From a touch that hardly sounds to a blow with the whole arm, which is brighter too.
    assert steps[1]-steps[0] > 15 and steps[2]-steps[1] > 12 and share[2] > share[0]+3
assert level(play(STYLES['jazz'], [(0.1, 127, 60)], 0.6), 0.1, 0.6) < -100

# The bell dies sooner than the bow. Wash keeps the highs alive for a while, Ring for long.
bow, bell = (play(STYLES['jazz'], [(0.1, 100, key)], 1.3) for key in (51, 53))
falls = [hiss(track, 0.11, 0.2)-hiss(track, 0.6, 0.9) for track in (bow, bell)]
print('Highs lost in half a second, bow/bell: {:.1f}/{:.1f} dB'.format(*falls))
assert falls[1] > falls[0]+1
dry, washed, ringing = (play(f'20 {wash} {ring} 50 -12', [(0.1, 110, 51)], 2.6) for wash, ring in ((0, 30), (100, 30), (0, 90)))
soon = [hiss(track, 0.5, 0.9) for track in (dry, washed)]
late = [hiss(track, 2, 2.5) for track in (dry, ringing)]
print('Highs after half a second, dry/wash: {:.0f}/{:.0f} dB, after two, dry/ring: {:.0f}/{:.0f} dB'.format(*soon, *late))
assert soon[1] > soon[0]+6 and late[1] > late[0]+6

# A hard crash swells for a tenth of a second after the stick has landed. A hand on the plate stops it.
soft, hard, held = (play(STYLES['crash'], [(0.1, v, 49)], 1.2, g)
                    for v, g in ((60, ()), (127, ()), (127, ((0.4, 0xD0, 127, 0),))))
bloom = [hiss(track, 0.14, 0.21)-hiss(track, 0.11, 0.12) for track in (soft, hard)]
print('Highs that come after the blow, soft/hard: {:.1f}/{:.1f} dB, choked {:.0f} dB'.format(
    *bloom, level(held, 0.7, 0.9)-level(hard, 0.7, 0.9)))
# The stick itself is heard first.
stick = hiss(hard, 0.1, 0.102)-hiss(hard, 0.11, 0.13)
print(f'Stick over the first ring: {stick:.1f} dB')
assert stick > 6
assert bloom[1] > bloom[0]+1.5 and level(held, 0.7, 0.9) < level(hard, 0.7, 0.9)-30

# At full force the plate cracks: the highs take over within a few hundredths of a second.
crack = [hiss(track, 0.14, 0.2)-level(track, 0.14, 0.2) for track in (soft, hard)]
print('Share of highs after 0.05 s, soft/hard: {:.1f}/{:.1f} dB'.format(*crack))
assert crack[1] > crack[0]+8
wild = play(STYLES['crash'], [(0.1+0.25*i, 127, 49) for i in range(16)], 5.5)
steps = [level(wild, 0.1+i, 1.1+i) for i in range(5)]
print('16 full crashes, second by second:', ' '.join(f'{v:.1f}' for v in steps), 'dB')
assert max(steps)-steps[0] < 6 and level(wild, 5.2, 5.5) < steps[3]-12

# A pattern builds up a wash that settles, and falls silent in the end.
quick = play(STYLES['dark'], [(0.1+0.1*i, 100, 51) for i in range(80)], 9)
steps = [level(quick, 0.1+i, 1.1+i) for i in range(8)]
print('80 blows, second by second:', ' '.join(f'{v:.1f}' for v in steps), 'dB')
assert abs(steps[7]-steps[5]) < 1.5 and steps[7]-steps[0] < 8 and level(quick, 8.7, 9) < steps[7]-6
for setting in ('12 0 0 0 -24', '24 100 100 100 -24', '12 100 100 100 -24', '24 0 0 0 -24'):
    top = max(map(abs, play(setting, [(0.1, 127, 51), (0.15, 127, 53), (0.2, 127, 49), (0.6, 1, 51)], 1.2)))
    print(f'{setting}: peak {top:.3f}')
    assert 0.0005 < top
print(f'Bonbon Cymbal {rate} Hz: PASS')
