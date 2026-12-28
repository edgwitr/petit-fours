"""Render Bonbon Kick in REAPER and measure the blow, the skins and the muffling.

python3 -B tests/kick.py [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import math
import sys

from rendered import render

rate = int(sys.argv[1]) if len(sys.argv) > 1 else 48000
ON, OFF = 0x90, 0x80
FUNK, JAZZ, POP = '34 75 20 50 50 -12', '50 20 70 35 45 -12', '45 70 15 70 20 -10'


def play(setting, blows, length):
    events = []
    for start, velocity, note in blows:
        events += [(start, ON, note, velocity), (start+0.05, OFF, note, 0)]
    left, right = render('bonbon-kick', setting, events, length, rate)
    assert max(map(abs, left+right)) < 0.99, setting
    return [(a+b)/2 for a, b in zip(left, right)]


def level(track, start, end):
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def tone(track, start, hz, size=0.2):
    # Averages of a few samples will do for a low tone.
    step = max(1, rate//(8000 if hz < 1300 else 40000))
    first, n = int(start*rate), int(size*rate)//step
    part = [sum(track[first+i*step:first+(i+1)*step])*(0.5-0.5*math.cos(2*math.pi*i/n)) for i in range(n)]
    turn = 2*math.pi*hz*step/rate
    return math.hypot(sum(v*math.cos(turn*i) for i, v in enumerate(part)), sum(v*math.sin(turn*i) for i, v in enumerate(part)))


for name, setting in dict(funk=FUNK, jazz=JAZZ, pop=POP).items():
    track = play(setting, [(0.1+1.5*i, v, 36) for i, v in enumerate((20, 60, 127))]+[(4.6, 127, 60)], 6)
    steps = [level(track, 0.1+1.5*i, 0.4+1.5*i) for i in range(3)]
    fade = level(track, 3.3, 3.4)-level(track, 3.1, 3.2)
    print(f'{name}: velocity 20/60/127 {steps[0]:.0f} {steps[1]:.0f} {steps[2]:.0f} dB, 0.2 s later {fade:.0f} dB, '
          f'another key {level(track, 4.6, 5.6):.0f} dB, peak {max(map(abs, track)):.2f}')
    assert steps[1]-steps[0] > 4 and steps[2]-steps[1] > 4
    assert level(track, 4.6, 5.6) < -60
open_drum, stuffed = (play(f'50 {muffle} 50 40 50 -12', [(0.1, 110, 36)], 1) for muffle in (0, 100))
tails = [level(track, 0.5, 0.6)-level(track, 0.1, 0.15) for track in (open_drum, stuffed)]
print('Muffle 0/100, 0.4 s later: {:.0f}/{:.0f} dB'.format(*tails))
assert tails[0] > tails[1]+8


def sharp(track, start, end):
    # The step from one moment to the next, 0.1 ms apart, leaves out the thump.
    step = round(rate*0.0001)
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum((b-a)**2 for a, b in zip(part, part[step:]))/len(part)+1e-20)


# A soft blow stays in the felt. A hard one comes through to the wood, at once and then no more.
soft, hard = (play(POP, [(0.1, v, 36)], 0.4) for v in (60, 120))
share = [sharp(track, 0.1, 0.112)-level(track, 0.1, 0.15) for track in (soft, hard)]
gone = sharp(hard, 0.1, 0.112)-sharp(hard, 0.15, 0.162)
print(f'Share of the click, soft/hard: {share[0]:.0f}/{share[1]:.0f} dB, {gone:.0f} dB less after 50 ms')
assert share[1] > share[0]+2 and gone > 10

# The ripples lie so close that no single one rings out like a bell.
bells = []
track = play(POP, [(0.1+0.4*i, 110, 36) for i in range(4)], 1.7)
for i in range(4):
    ripples = [20*math.log10(tone(track, 0.12+0.4*i, 1500*2**(j/60), 0.06)) for j in range(121)]
    bells.append(max(ripples[j]-sorted(ripples[j-15:j+16])[15] for j in range(15, 106)))
print(f'Highest ripple of Pop above its neighbours, 1.5 to 6 kHz: {sum(bells)/4:.0f} dB')
assert sum(bells)/4 < 17

# After the thump many swings fade side by side. A single one left over would hum like a synthesizer.
track = play(FUNK, [(0.1, 115, 36)], 0.6)
bands = [tone(track, 0.18, 45*2**(i/12), 0.25)**2 for i in range(39)]
even = math.exp(sum(map(math.log, bands))/len(bands))/(sum(bands)/len(bands))
print(f'Ringing, even from 45 to 400 Hz: {even:.2f}')
assert even > 0.03

# Nor may a few high swings stand clear of the rest, or the drum turns to metal.
track = play(JAZZ, [(0.1, 115, 36)], 0.6)
bands = [20*math.log10(tone(track, 0.18, 300*2**(i/24), 0.3)) for i in range(49)]
clear = max(max(bands[i:i+13])-sorted(bands[i:i+13])[6] for i in range(0, 37, 6))
print(f'Highest swing of Jazz above its neighbours, 300 to 1200 Hz: {clear:.0f} dB')
assert clear < 17

# The swings of the whole skin follow Tune together.
found = []
for tune in (40, 80):
    track = play(f'{tune} 10 0 20 0 -12', [(0.1, 100, 36)], 1)
    found.append(max((tone(track, 0.12, 30*2**(i/24)), 30*2**(i/24)) for i in range(48))[1])
print('Tune 40/80 sounds at {:.0f}/{:.0f} Hz'.format(*found))
assert 0.7 < math.log2(found[1]/found[0]) < 1.3

quick = play(JAZZ, [(0.1+0.09*i, 100, 36) for i in range(24)], 5)
first, last = level(quick, 0.1, 0.19), level(quick, 2.08, 2.17)
print(f'24 quick blows: {first:.0f} to {last:.0f} dB, then {level(quick, 4.5, 5):.0f} dB')
assert abs(last-first) < 6 and level(quick, 4.5, 5) < last-35
for setting in ('20 0 0 0 0 -24', '90 0 100 100 100 -24', '20 100 100 0 100 -24', '90 100 0 100 0 -24'):
    top = max(map(abs, play(setting, [(0.1, 127, 36), (0.6, 1, 35)], 1.5)))
    print(f'{setting}: peak {top:.3f}')
    assert 0.0005 < top
print(f'Bonbon Kick {rate} Hz: PASS')
