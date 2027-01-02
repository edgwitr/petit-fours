"""Fits the curves in Effects/bonbon-hat.jsfx and bonbon-cymbal.jsfx to a recording of one blow.
The recordings are from Virtuosity Drums (CC0): python plates.py NAME COUNT PLACE REACH TOUCH recording.flac
COUNT swings follow the rules of plate_cast in Effects/plate.jsfx-inc. Only how loud a swing starts and how soon it dies,
both against its pitch, are read from the recording, at 14 pitches half an octave apart."""
import sys
import numpy as np
import soundfile
from scipy.signal import butter, resample_poly, sosfiltfilt

RATE = 48000
PITCH = 200*2**(np.arange(14)/2)
TIMES = np.array([(0, 0.02), (0.02, 0.08), (0.08, 0.25), (0.3, 0.7), (0.9, 1.5), (1.8, 2.4)])/2.5


def load(path):
    sound, rate = soundfile.read(path, always_2d=True)
    sound = resample_poly(sound, 160, 147) if rate == 44100 else sound
    sound = sound[:, np.argmax((sound**2).sum(0))]
    return sound[max(0, np.argmax(abs(sound) > 0.02*abs(sound).max())-24):][:5*RATE]


def scatter(a, b):
    return np.sin(a*12.9898+b*78.233)*43758.5453 % 1


def bell(x):
    x = 0.02+0.96*(x % 1)
    return np.log(x/(1-x))/1.7


def shapes():
    """The ways a round plate can swing, by pitch: lines through the centre and wave number, as plate_table finds them."""
    found = []
    for m in range(77):
        for n in range(0 if m > 1 else 1, 26):
            t = np.pi*(n+0.25)
            x = t+m*np.pi/2
            for _ in range(9):
                s = np.sqrt(x*x-m*m)
                x -= (s-m*np.arccos(m/x)-t)*x/s
            if x < 77:
                found.append((x, m))
    return np.array(sorted(found)).T


WAVE, LINES = shapes()


def cast(count, place, reach, touch, level, loss):
    """plate_cast, line by line, with its dials at their defaults."""
    i = np.arange((WAVE < reach).sum())
    x, m = WAVE[i], LINES[i]
    hz = 17000*(x/reach)**1.9*(1+0.012*bell(scatter(i, 1)))
    d = (x*place)**2-m*m
    s = np.sqrt(np.maximum(d, 0))
    moves = np.where(d > 0, np.cos(s-m*np.arccos(np.minimum(1, m/(x*place)))-np.pi/4)*((x*x-m*m)/(s*s+(m+1)**(2/3)))**0.25, 0)
    turn, split = np.pi*scatter(i, 21), 0.0006*bell(scatter(i, 41))
    hz = np.stack([hz*(1+split), hz*(1-split)], 1).ravel()
    moves = np.stack([moves*np.cos(turn), moves*np.sin(turn)], 1).ravel()
    k = np.sort(np.argsort(-moves**2*hz**-0.6)[:count])
    hz, moves = hz[k], moves[k]
    at = np.log2(hz/200)*2
    fast = (0.25+0.75*2**(1.46*(1-touch)*np.clip(bell(scatter(k, 61)), -3, 2.2)))*np.interp(at, range(14), loss)
    hz = abs(hz+0.6*bell(scatter(k, 81))*np.sqrt(hz)*np.minimum(fast/30, 4)**1.5)
    return hz, fast, 10**(np.interp(at, range(14), level)/20)*moves*np.sqrt(fast), 2*np.pi*scatter(k, 101)


def ring(swings, length):
    time = np.arange(length)/RATE
    return sum(a*np.exp(-d*time/8.686)*np.cos(2*np.pi*hz*time+p) for hz, d, a, p in zip(*swings) if hz < RATE/2)


def levels(sound):
    """Level in half octaves, in six spells from the blow to the end."""
    out = []
    for hz in PITCH:
        part = sosfiltfilt(butter(2, (hz*2**-0.25, hz*2**0.25), 'band', fs=RATE, output='sos'), sound)
        out.append([10*np.log10(np.mean(part[int(a*len(part)):int(b*len(part))]**2)+1e-13) for a, b in TIMES])
    return np.array(out)


def fit(sound, *plate):
    goal = levels(sound)
    heard = goal > goal.max(1)[:, None]-45
    level, loss = goal[:, 1]-10, np.full(14, 60/len(sound)*RATE)
    # Where the blow lands on lines of rest, a pitch hardly sounds however loud it is set. It has no say, and takes what its
    # neighbours have.
    hz, _, loud, _ = cast(*plate, np.zeros(14), np.ones(14))
    sounds = np.array([np.sum(loud[abs(np.log2(hz/at)) < 0.25]**2) for at in PITCH])
    here = sounds > 0.1*np.median(sounds)
    for _ in range(14):
        off = levels(ring(cast(*plate, level, loss), len(sound)))-goal
        early = here*(off[:, :3]@[0.1, 0.4, 0.5])
        late = np.array([np.mean(o[3:][h[3:]]) if h[3:].any() else 2*o[2]-o[1] for o, h in zip(off, heard)])
        level = np.convolve(np.pad(level-np.clip(0.7*early, -12, 12), 1, 'edge'), [0.05, 0.9, 0.05], 'valid')
        loss = loss*2**np.clip(0.05*here*(late-early), -0.5, 0.5)
        loss = np.exp(np.convolve(np.pad(np.log(loss), 1, 'edge'), [0.1, 0.8, 0.1], 'valid'))
    return level, loss, off


if __name__ == '__main__':
    name, count, place, reach, touch, path = sys.argv[1:]
    blow = load(path)
    plate = int(count), float(place), float(reach), float(touch)
    level, loss, off = fit(blow, *plate)
    first = ring(cast(*plate, level, loss), int(0.15*RATE))
    level -= 10*np.log10(np.mean(first**2))
    print(f'{name}=pf_reserve(31); mem_set_values({name},{",".join(f"{v:.1f}" for v in level)},{",".join(f"{v:.0f}" for v in loss)},{place},{reach},{touch});')
    print(name, 'off by dB in each spell', np.sqrt((off[2:13]**2).mean(0)).round(1), file=sys.stderr)
