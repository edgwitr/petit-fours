"""Render one Bonbon instrument in REAPER and measure the result.

python3 -B tests/voices.py guitar|steel|harpsichord|harp|flute|oboe|clarinet|saxophone|tenor|baritone|brass|tuba|mallet|epiano|reed|drum [sample rate]
Close REAPER first. Set REAPER to the executable when it is not on PATH.
These checks find broken notes. They do not judge how the instrument sounds.
The bowed strings and the piano have their own files, bowed.py and piano.py.
"""
import cmath
import math
import sys

from rendered import render

ON, OFF, CC = 0x90, 0x80, 0xb0
# Values, notes, allowed cents, allowed jump between neighbours in dB, settings at both ends.
CASES = {
    'guitar': ('26 50 50 50 120 -14 50 0', range(40, 85, 2), 5, 9, (
        '3 100 100 0 20 -24 0 1', '50 0 0 100 3000 -24 100 0', '3 0 100 100 20 -24 100 1',
        '3 100 100 0 3000 -24 0 0 100 2', '50 0 0 100 20 -24 100 0 0 2', '3 100 100 0 3000 -24 100 0 100 1')),
    'steel': ('26 50 50 50 120 -14 50 1', range(40, 85, 2), 5, 9, (
        '3 100 100 0 20 -24 0 1', '50 0 0 100 3000 -24 100 1', '3 0 100 100 20 -24 100 1',
        '3 100 100 0 3000 -24 0 1 100 2', '50 0 0 100 20 -24 100 1 0 2', '3 100 100 0 3000 -24 100 1 100 1', '3 100 100 0 3000 -24 100 1 100 4')),
    'harpsichord': ('0 50 50 90 50 -12', range(29, 90, 3), 5, 9, (
        '2 100 0 30 0 -24', '2 0 100 3000 100 -24', '3 100 100 90 100 -24')),
    'harp': ('45 50 50 5000 50 -12 50 0', range(29, 102, 3), 5, 9, (
        '3 100 0 30 0 -24 0 0', '50 0 100 12000 100 -24 100 0', '3 100 100 5000 100 -24 100 1')),
    'flute': ('50 40 50 60 90 -12 0 35', range(60, 97, 3), 20, 9, (
        '0 0 0 5 20 -24 0 0', '100 100 100 5 1000 -24 100 100', '100 0 0 500 20 -24 100 0')),
    'oboe': ('50 50 50 30 80 -12 0 40', range(58, 92, 3), 20, 9, (
        '0 0 0 5 20 -24 0 0', '100 100 100 5 1000 -24 100 100', '100 0 0 500 20 -24 100 0')),
    'clarinet': ('50 50 50 60 90 -12 0 40', range(50, 92, 3), 20, 9, (
        '0 0 0 5 20 -24 0 0', '100 100 100 5 1000 -24 100 100', '100 0 0 500 20 -24 100 0')),
    'saxophone': ('50 50 0 20 80 -12 0 40 0', range(49, 82, 3), 20, 9, (
        '0 0 0 5 20 -24 0 0 0', '100 100 100 5 1000 -24 100 100 1', '100 0 100 500 20 -24 100 0 0 100 100')),
    'baritone': ('50 50 0 20 80 -12 0 40 2', range(36, 69, 3), 20, 9, (
        '100 100 100 5 1000 -24 100 100 2 100 100', '100 0 100 500 20 -24 100 0 2 0 0')),
    'tenor': ('50 50 0 20 80 -12 0 40 1', range(44, 77, 3), 20, 9, ()),
    'brass': ('50 50 50 50 90 -12 0 45 0', range(46, 85, 3), 20, 9, (
        '0 0 0 5 20 -24 0 0 0', '100 100 100 5 1000 -24 100 100 1', '100 0 0 500 20 -24 100 0 3')),
    'tuba': ('50 50 50 50 90 -12 0 45 3', range(29, 60, 3), 20, 9, ()),
    'mallet': ('2 50 50 40 500 -12 50 50', range(53, 90, 2), 5, 9, (
        '0 0 0 50 20 -24 0 0', '3 100 100 5 3000 -24 100 100', '1 100 100 50 3000 -24 100 100')),
    'epiano': ('0 50 50 50 180 -12 50 30 0 5.5', range(29, 97, 3), 5, 9, (
        '0 100 100 100 3000 -24 100 100 100 10', '0 100 100 0 20 -24 100 0 0 5', '0 0 0 50 20 -24 0 0 0 5', '1 100 100 100 3000 -24 100 100 100 10', '1 0 0 0 20 -24 0 0 0 5')),
    'reed': ('1 50 50 50 180 -12 50 30 0 5.5', range(33, 97, 3), 5, 9, ()),
    'drum': ('60 45 0.9 45 510 -12 10 0', range(36, 61, 2), 20, 9, (
        '0 0 0.1 0 20 -24 0 0', '100 100 12 100 3000 -24 100 100', '100 0 12 0 3000 -24 0 100')),
}
WINDS = ('flute', 'oboe', 'clarinet', 'saxophone', 'tenor', 'baritone', 'brass', 'tuba')
EFFECTS = {'tuba': 'brass', 'tenor': 'saxophone', 'baritone': 'saxophone', 'steel': 'guitar', 'reed': 'epiano'}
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
if name in WINDS:
    swell = play(middle, 100, 3)
    events += [(swell+t, CC, 11, v) for t, v in ((1, 0), (2, 127))] + [(clock, CC, 121, 0)]
    clock += 0.3
    slurs = []
    for low, high in ((0, 2), (4, 7), (7, 5)):
        slurs.append(clock)
        events += [(clock, ON, middle+low, 90), (clock+0.5, ON, middle+high, 90),
                   (clock+0.55, OFF, middle+low, 0), (clock+1, OFF, middle+high, 0)]
        clock += 1.4
length = clock+4
left, right = render('bonbon-'+EFFECTS.get(name, name), values, events, length, rate)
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
# A blow is brightest at its start; a blown note takes its time.
bite = 0.5 if name in WINDS else 0.1
# The second difference stands for the high partials.
sharp = [mono[i+1]-2*mono[i]+mono[i-1] for i in range(1, len(mono)-1)]
bright = [level(sharp, t, t+bite)-level(mono, t, t+bite) for t in ladder]
print('Velocity 10/40/80/127:', *(f'{v:.1f}' for v in steps), '| high partials', *(f'{v:.1f}' for v in bright))
if name == 'harpsichord':
    # The quill slips off the same way however fast the key goes down.
    assert 0 < steps[3]-steps[0] < 6
else:
    assert all(b-a > 2 for a, b in zip(steps, steps[1:])) and bright[3] > bright[1]+2
print('Twelve quick repeats:', *(f'{level(mono, t, t+0.08):.0f}' for t in repeats))
if name == 'clarinet':
    # The tongue returns to the same pipe. A jump in its wave would click like a key.
    edge = lambda t, u: max(abs(sum(c*mono[i+k] for k, c in enumerate((1, -6, 15, -20, 15, -6, 1)))) for i in range(int(t*rate), int(u*rate)))
    clicks = [edge(t-0.002, t+0.004)/edge(t+0.05, t+0.08) for t in repeats[1:]]
    print('Click at each repeat:', *(f'{v:.1f}' for v in clicks))
    assert max(clicks) < 5
if name in WINDS:
    before, quiet, after = (level(mono, swell+t, swell+t+0.4) for t in (0.5, 1.5, 2.5))
    dips = [min(level(mono, t+0.5+k*0.01, t+0.53+k*0.01) for k in range(15))-level(mono, t+0.3, t+0.5) for t in slurs]
    print(f'CC11 none/0/127: {before:.1f} {quiet:.1f} {after:.1f} dB. Dip at slurs:', *(f'{v:.1f}' for v in dips))
    assert quiet < before-30 and abs(after-before) < 4 and min(dips) > -14
side = [a-b for a, b in zip(left, right)]
apart = level(side, 0, length)-level(mono, 0, length)
top = max(map(abs, left+right))
print(f'Side against middle {apart:.1f} dB, peak {top:.2f}, tail {level(mono, length-0.5, length):.0f} dB')
assert -30 < apart < 6 and top < 1 and level(mono, length-0.5, length) < -60
for setting in ends:
    chord = [(0.1, ON, n, 127) for n in (notes[0], middle, notes[-1])]
    chord += [(1, OFF, n, 0) for n in (notes[0], middle, notes[-1])]
    a, b = render('bonbon-'+EFFECTS.get(name, name), setting, chord, 2, rate)
    top = max(map(abs, a+b))
    print(f'{setting}: peak {top:.2f}')
    assert 0.0005 < top < 0.99
if name in WINDS:
    # A section shares the keys. Every key of a chord sounds, however few they are, and all fall silent.
    def section(players, events, length, width=90):
        tone = ' 50 50' if EFFECTS.get(name, name) == 'saxophone' else ''
        a, b = render('bonbon-'+EFFECTS.get(name, name), values+tone+f' {players} 50 {width}', events, length, rate)
        return a, b, [(x+y)/2 for x, y in zip(a, b)]

    chord = [notes[0]+n for n in (12, 16, 19, 24)]
    for players in (2, 4, 8):
        a, b, mono = section(players, [(0.1, ON, n, 90) for n in chord]+[(1.4, OFF, n, 0) for n in chord], 3)
        found = [20*math.log10(max(abs(sum(v*cmath.exp(-2j*math.pi*440*2**((n-69+c/100)/12)*i/rate)
                 for i, v in enumerate(mono[int(0.5*rate):int(1.3*rate)]))) for c in (-9, -3, 3, 9))+1e-9) for n in chord]
        print(f'Chord of four, {players} players:', *(f'{v:.0f}' for v in found), f'| tail {level(mono, 2.6, 3):.0f} dB')
        assert min(found) > max(found)-26 and level(mono, 2.6, 3) < -60
    if name in ('brass', 'tuba'):
        # Air that waited behind the tongue brightens the start of a loud note, whatever the velocity, and not of a quiet one.
        flash = []
        for breath in (62, 120):
            events = [(0, CC, 11, breath)]+[e for i in range(5) for e in ((0.1+1.2*i, ON, notes[4+i], 105), (1.0+1.2*i, OFF, notes[4+i], 0))]
            mono = section(1, events, 6.2)[2]
            edge = [mono[i+1]-2*mono[i]+mono[i-1] for i in range(1, len(mono)-1)]
            share = lambda a, b: sum(level(edge, 0.1+1.2*i+a, 0.1+1.2*i+b)-level(mono, 0.1+1.2*i+a, 0.1+1.2*i+b) for i in range(5))/5
            flash.append(share(0.03, 0.15)-share(0.5, 0.85))
        print('High partials after the tongue against later, quiet and loud breath: {:.1f} {:.1f} dB'.format(*flash))
        assert flash[1] > flash[0]+1 and flash[1] > 0.5
    # A run must sound the same whether each key goes up before the next one or after it, and end with it.
    runs = {}
    for held in (0.1, 0.17):
        keys = [notes[0]+12+(0, 2, 4, 5, 7, 5, 4, 2)[i % 8] for i in range(16)]
        a, b, mono = section(4, [e for i, n in enumerate(keys) for e in ((0.1+0.14*i, ON, n, 100), (0.1+0.14*i+held, OFF, n, 0))], 3.4)
        # Players cancel by chance for a moment, so both sides count and the middle value of the run is the measure.
        runs[held] = [10*math.log10(10**(level(a, 0.16+0.14*i, 0.2+0.14*i)/10)+10**(level(b, 0.16+0.14*i, 0.2+0.14*i)/10)) for i in range(16)]
        print(f'Run of a section, keys held {held} s:', *(f'{v:.0f}' for v in runs[held]), f'| tail {level(mono, 3, 3.4):.0f} dB')
        assert min(runs[held]) > sorted(runs[held])[8]-14 and level(mono, 3, 3.4) < -60
    apart = []
    for width in (0, 100):
        # Four players on one note add up by chance, so several notes are taken together.
        events = [e for i in range(8) for e in ((0.1+i, ON, notes[2]+2*i, 90), (0.9+i, OFF, notes[2]+2*i, 0))]
        a, b, mono = section(4, events, 8.2, width)
        apart.append(level([x-y for x, y in zip(a, b)], 0, 8)-level(mono, 0, 8))
    print('Width 0 and 100, side against middle: {:.1f} {:.1f} dB'.format(*apart))
    assert apart[1] > apart[0]+2
if name in ('guitar', 'steel'):
    # The white keys from C1 choose the way to play and make no sound themselves.
    ways = dict(finger=24, pick=26, slap=28, mute=29, harmonic=31)

    def strokes(setting, keys, velocity=100):
        events, found, clock = [], [], 0.2
        for key in keys:
            events += [(clock, ON, key, 100), (clock+0.05, OFF, key, 0)] if key else []
            events += [(clock+0.3, ON, middle, velocity), (clock+1.6, OFF, middle, 0)]
            found.append(clock)
            clock += 3
        a, b = render('bonbon-guitar', setting, events, clock, rate)
        track = [(x+y)/2 for x, y in zip(a, b)]
        high = [track[i+1]-2*track[i]+track[i-1] for i in range(1, len(track)-1)]
        start = [level(track, t+0.3, t+0.5) for t in found]
        return {'silence': [level(track, t, t+0.28) for t in found], 'loudness': start,
                'high': [level(high, t+0.3, t+0.5)-v for t, v in zip(found, start)],
                'later': [level(track, t+1.2, t+1.5)-v for t, v in zip(found, start)],
                'snap': [level(high, t+0.3, t+0.32)-level(track, t+0.3, t+0.32) for t in found],
                'rest': [level(track, t+0.46, t+0.54)-level(track, t+0.38, t+0.44) for t in found],
                'blow': [level(track, t+0.3, t+0.32)-level(track, t+0.4, t+0.5) for t in found]}

    found = strokes(values, ways.values())
    for what, row in found.items():
        print(f'{what}:', *(f'{way} {v:.1f}' for way, v in zip(ways, row)))
    finger, pick, slap, mute, harmonic = range(5)
    assert max(found['silence']) < -80 and max(found['loudness'])-min(found['loudness']) < 9
    # No two strokes are alike, so five of each are compared.
    soft, *hard = (sum(strokes(values, (ways[way],)*5)['high'])/5 for way in ('finger', 'pick', 'slap'))
    print(f'High partials of five strokes, finger, pick, slap: {soft:.1f}', *(f'{v:.1f}' for v in hard))
    assert min(hard) > soft+3
    assert found['later'][mute] < found['later'][finger]-20
    soft, hard = (strokes(f'26 {v} '+values.split(' ', 2)[2], (0,))['high'][0] for v in (0, 100))
    print(f'Hardness 0/100, high partials: {soft:.1f} {hard:.1f}')
    # A hard slap cracks: its first moment stands out far more than in a soft one. A hard mute
    # cracks too and is brighter there, and a soft one is over sooner.
    weak, strong = (strokes(values, (28, 29), v) for v in (60, 120))
    print('Velocity 60/120, slap, first moment: {:.1f}/{:.1f}. Mute, high partials of it: {:.1f}/{:.1f}, then fades in 0.1 s by: {:.1f}/{:.1f}'.format(
        weak['blow'][0], strong['blow'][0], weak['snap'][1], strong['snap'][1], weak['rest'][1], strong['rest'][1]))
    assert strong['blow'][0] > weak['blow'][0]+2 and strong['snap'][1] > weak['snap'][1]+2 and strong['rest'][1] > weak['rest'][1]+3
    assert soft+3 < found['high'][finger] < hard-3
    # Open strings at a half, a third and a quarter, then two notes that need a stopped string.
    touched = (52, 59, 64, 67, 76, 83, 88, 66, 73)
    events = [(0.1, ON, ways['harmonic'], 100), (0.15, OFF, ways['harmonic'], 0)]
    for i, n in enumerate(touched):
        events += [(0.3+i*1.5, ON, n, 90), (1.4+i*1.5, OFF, n, 0)]
    left, right = render('bonbon-guitar', values, events, 0.3+len(touched)*1.5, rate)
    mono = [(a+b)/2 for a, b in zip(left, right)]
    tune = [cents(0.5+i*1.5, 440*2**((n-69)/12)) for i, n in enumerate(touched)]

    def strength(start, hz):
        turn = [2*math.pi*hz*i/rate for i in range(int(0.6*rate))]
        part = [v*(0.5-0.5*math.cos(2*math.pi*i/len(turn))) for i, v in enumerate(mono[int(start*rate):int(start*rate)+len(turn)])]
        return math.hypot(sum(v*math.cos(t) for v, t in zip(part, turn)), sum(v*math.sin(t) for v, t in zip(part, turn)))

    below = [20*math.log10(max(strength(0.4+i*1.5, h/m) for m in (2, 3, 4))/strength(0.4+i*1.5, h))
             for i, h in enumerate(440*2**((n-69)/12) for n in touched)]
    print('Harmonics, cents:', *(f'{v:+.1f}' for v in tune), '| what is left below, dB:', *(f'{v:.0f}' for v in below))
    assert max(map(abs, tune)) < 5 and max(below) < -15
print(f'Bonbon {name.title()} {rate} Hz: PASS')
