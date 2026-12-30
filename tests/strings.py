"""Render Bonbon Strings in REAPER and measure the result.

python3 -B tests/strings.py violins|violas|cellos|basses [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
"""
import math
import sys

from rendered import render

SECTIONS = {'violins': (0, 55, 24), 'violas': (1, 48, 24), 'cellos': (2, 36, 24), 'basses': (3, 28, 12)}
name = sys.argv[1]
section, lowest, ways = SECTIONS[name]
rate = int(sys.argv[2]) if len(sys.argv) > 2 else 48000
ON, OFF, CC = 0x90, 0x80, 0xb0


def values(players=10, vibrato=50, play=0, loose=50):
    return f'{players} 50 50 90 140 -16 {vibrato} 50 80 50 {section} {play} {loose} 50'


def sound(setting, events, length):
    left, right = render('bonbon-strings', setting, events, length, rate)
    return left, right, [(a+b)/2 for a, b in zip(left, right)]


def level(track, start, end):
    part = track[int(start*rate):int(end*rate)]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def partial(track, start, hz, size=0.8):
    """How strong and where in its turn one partial is."""
    first, count = int(start*rate), int(size*rate)
    x = y = 0
    for i in range(count):
        v = track[first+i]*(0.5-0.5*math.cos(2*math.pi*i/count))
        turn = 2*math.pi*hz*(first+i)/rate
        x += v*math.cos(turn)
        y -= v*math.sin(turn)
    return complex(x, y)/count


def hertz(note):
    return 440*2**((note-69)/12)


# Two calm players, so that the pitch can be read.
notes = [lowest+n for n in (0, 5, 12, 17, 24, 31)]
events = [e for i, n in enumerate(notes) for e in ((0.1+1.5*i, ON, n, 90), (1.3+1.5*i, OFF, n, 0))]
mono = sound(values(2, 0, 0, 0), events, 9.5)[2]
tune = []
for i, n in enumerate(notes):
    a, b = (partial(mono, t+1.5*i, hertz(n), 0.5) for t in (0.5, 0.55))
    turn = b/a
    tune.append(1731*math.atan2(turn.imag, turn.real)/(2*math.pi*0.05)/hertz(n))
print('Cents:', *(f'{v:+.1f}' for v in tune))
assert max(map(abs, tune)) < 20

# A bow pressed too hard no longer lets the string swing at its pitch. High and loud notes are the first to choke.
notes = [lowest+n for n in range(24, 38, 3)]
events = [e for i, n in enumerate(notes) for e in ((0.1+i, ON, n, 120), (0.8+i, OFF, n, 0))]
mono = sound(values(2, 0, 0, 0), events, 5.2)[2]
clean = []
for i, n in enumerate(notes):
    part = mono[int((0.4+i)*rate):int((0.7+i)*rate)]
    whole = sum(v*v for v in part)
    # A wave that swings at its pitch equals itself one period later.
    turns = {round(rate/hertz(n)*2**(c/1200)) for c in range(-20, 21, 10)}
    clean.append(max(sum(a*b for a, b in zip(part, part[turn:])) for turn in turns)/whole)
print('How far loud high notes repeat from period to period:', *(f'{v:.2f}' for v in clean))
assert min(clean) > 0.8

# A slur of five notes, then louder strokes, then a rest.
events = [(0.1, ON, lowest+12, 90)]
for i, (a, b) in enumerate(((12, 16), (16, 19), (19, 14), (14, 12))):
    events += [(1+0.5*i, ON, lowest+b, 90), (1.05+0.5*i, OFF, lowest+a, 0)]
events += [(3, OFF, lowest+12, 0)]
# One held note of a section swells by itself, so each strength counts over four keys.
for i in range(12):
    events += [(4+1.2*i, ON, lowest+12+5*(i % 4), (20, 60, 127)[i//4]), (5+1.2*i, OFF, lowest+12+5*(i % 4), 0)]
left, right, mono = sound(values(), events, 20.5)
slur = [level(mono, 0.6+0.05*i, 0.65+0.05*i) for i in range(47)]
steps = [10*math.log10(sum(10**(level(mono, 4.2+1.2*(4*i+k), 5+1.2*(4*i+k))/10) for k in range(4))/4) for i in range(3)]
apart = level([a-b for a, b in zip(left, right)], 4, 18)-level(mono, 4, 18)
tail, top = level(mono, 20, 20.5), max(map(abs, left+right))
print(f'Dip at slurs {min(slur)-sorted(slur)[23]:.1f} dB. Velocity 20/60/127:', *(f'{v:.1f}' for v in steps),
      f'| side against middle {apart:.1f} dB, peak {top:.2f}, tail {tail:.0f} dB')
assert min(slur) > sorted(slur)[23]-14 and steps[0]+3 < steps[1] < steps[2]-2
# Two sides that know nothing of each other would read 6.
assert -12 < apart < 6 and top < 1 and tail < -55

# The players share a chord. Every key sounds, however few they are.
chord = [lowest+n for n in (12, 16, 19, 26)]
for players in (1, 2, 4, 10, 16):
    events = [(0.1, ON, n, 90) for n in chord]+[(2, OFF, n, 0) for n in chord]
    mono = sound(values(players, 0, 0, 0), events, 3)[2]
    found = [20*math.log10(max(abs(partial(mono, 0.7, hertz(n)*2**(c/1200), 1)) for c in range(-15, 16, 3))+1e-9) for n in chord]
    print(f'Chord of four, {players} players:', *(f'{v:.0f}' for v in found))
    heard = [v > max(found)-26 for v in found]
    # One player holds a chord across the strings.
    assert sum(heard) >= (4 if players == 1 else min(4, players))

# Every way to play, by its key, with very short keys as well.
events, clock = [], 0.1
for key in (0, 2, 4, 5, 7, 9):
    events += [(clock, ON, ways+key, 90), (clock+0.02, OFF, ways+key, 0)]
    events += [(clock+0.1, ON, lowest+24, 100), (clock+0.8, OFF, lowest+24, 0)]
    events += [(clock+1.4+0.12*i, ON, lowest+24+i % 3, 100) for i in range(6)]+[(clock+1.44+0.12*i, OFF, lowest+24+i % 3, 0) for i in range(6)]
    clock += 4
mono = sound(values(), events, clock)[2]
row = [(level(mono, 0.2+4*i, 0.9+4*i), level(mono, 1.5+4*i, 2.3+4*i), level(mono, 3.6+4*i, 4+4*i)) for i in range(6)]
print('Arco, spiccato, tremolo, pizzicato, harmonic, glide: long/short/after', *('%.0f/%.0f/%.0f' % v for v in row))
assert all(a > -50 and b > -60 and c < -45 for a, b, c in row)

# A key and its button have to choose the same way. The course of one note tells the ways apart.
def course(play, key=None):
    events = [(0.1, ON, ways+key, 90), (0.15, OFF, ways+key, 0)] if key is not None else []
    found = [0]*4
    for i in range(6):
        events += [(0.3+1.5*i, ON, lowest+12+2*i, 100), (1.2+1.5*i, OFF, lowest+12+2*i, 0)]
    track = sound(values(play=play), events, 9.5)[2]
    for i in range(6):
        for k, (a, b) in enumerate(((0, 0.05), (0.05, 0.2), (0.3, 0.5), (0.6, 0.85))):
            found[k] += level(track, 0.3+1.5*i+a, 0.3+1.5*i+b)/6
    return found


arco = course(0)
for play, key, what in ((1, 2, 'spiccato'), (3, 5, 'pizzicato'), (4, 7, 'harmonic')):
    button, by_key = course(play), course(0, key)
    print(f'{what}, by button and by key:', *(f'{a:.0f}/{b:.0f}' for a, b in zip(button, by_key)), '| arco', *(f'{v:.0f}' for v in arco))
    assert max(abs(a-b) for a, b in zip(button, by_key)) < 2 and max(abs(a-b) for a, b in zip(arco, by_key)) > 4

# A key that chooses the way must never sound as a note, at whatever moment it comes.
events = []
for i in range(300):
    start = 0.1+0.0231*i
    events += [(start, ON, ways+5*(i % 2), 90), (start+0.01, OFF, ways+5*(i % 2), 0)]
loudest = level(sound(values(players=1), events, 7.5)[2], 0, 7.5)
print(f'300 changes of the way without a note: {loudest:.0f} dB')
assert loudest < -100

# A plucked or bounced run must sound the same whether each key goes up before the next one or after it.
# Players who wait for the old key would strike a second time.
def echo(play, held):
    events = [e for i in range(16) for e in ((0.1+0.15*i, ON, lowest+24+(5, 1, 3, 0)[i % 4], 105), (0.1+0.15*i+held, OFF, lowest+24+(5, 1, 3, 0)[i % 4], 0))]
    track = sound(values(play=play), events, 3)[2]
    edge = [a-2*b+c for a, b, c in zip(track, track[1:], track[2:])]
    return sum(level(edge, 0.17+0.15*i, 0.24+0.15*i)-level(edge, 0.1+0.15*i, 0.16+0.15*i) for i in range(2, 15))/13


for play, what in ((1, 'spiccato'), (3, 'pizzicato')):
    apart, over = echo(play, 0.1), echo(play, 0.2)
    print(f'{what} run, late part of a note, keys apart {apart:.1f} dB and overlapping {over:.1f} dB')
    assert abs(over-apart) < 3

for setting in ('2 0 0 5 10 -24 0 0 0 0 {} 0 0 0', '16 100 100 5 2000 -24 100 100 100 100 {} 0 100 100', '16 0 100 1000 10 -24 100 100 100 0 {} 1 100 100'):
    events = [(0.1, ON, lowest+n, 127) for n in range(0, 40, 4)]+[(1.2, OFF, lowest+n, 0) for n in range(0, 40, 4)]
    left, right, _ = sound(setting.format(section), events, 2)
    top = max(map(abs, left+right))
    print(f'{setting.format(section)}: peak {top:.2f}')
    assert 0.0005 < top < 0.99
print(f'Bonbon Strings, {name} {rate} Hz: PASS')
