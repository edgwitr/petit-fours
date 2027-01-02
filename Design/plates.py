"""Fits the curves in Effects/bonbon-hat.jsfx and bonbon-cymbal.jsfx to a recording of one blow.
The recordings are from Virtuosity Drums (CC0): python plates.py NAME COUNT CROWD recording.flac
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


def cast(count, crowd, level, loss, variation=4):
    """plate_cast, line by line, with Ping at 50."""
    k = np.arange(count)
    j = k//3
    place = (j+(0.618034*j+0.37*variation) % 1)*3/count
    hz = (180**crowd+(17000**crowd-180**crowd)*place)**(1/crowd)
    at = np.log2(hz/200)*2
    fast = 0.8*bell(0.7548777*j+0.31*variation)+0.6*bell(scatter(k, variation))
    fast = (0.25+0.75*2**(1.46*np.clip(fast, -3, 2.2)))*np.interp(at, range(14), loss)
    lead = 1.7+12/(1+fast/20)
    gain = np.interp(at, range(14), level)+lead*(2*((0.5698403*j+0.17*variation) % 1)-1)+2.5*bell(scatter(k, variation+40))
    gain -= 10*np.log10(np.sinh(0.23*lead)/(0.23*lead))
    hz = 20+abs(hz+1.2*bell(scatter(k, variation+20))*(1+0.5*np.sqrt(hz)*np.minimum(fast/30, 4)**1.5))
    return hz, fast, 10**(gain/20)*np.sqrt(fast), 2*np.pi*scatter(k, variation+60)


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


def fit(sound, count, crowd):
    goal = levels(sound)
    heard = goal > goal.max(1)[:, None]-45
    level, loss = goal[:, 1]-10, np.full(14, 60/len(sound)*RATE)
    for _ in range(14):
        off = levels(ring(cast(count, crowd, level, loss), len(sound)))-goal
        early = off[:, :3]@[0.1, 0.4, 0.5]
        late = np.array([np.mean(o[3:][h[3:]]) if h[3:].any() else 2*o[2]-o[1] for o, h in zip(off, heard)])
        level = np.convolve(np.pad(level-np.clip(0.7*early, -12, 12), 1, 'edge'), [0.05, 0.9, 0.05], 'valid')
        loss = loss*2**np.clip(0.05*(late-early), -0.5, 0.5)
        loss = np.exp(np.convolve(np.pad(np.log(loss), 1, 'edge'), [0.1, 0.8, 0.1], 'valid'))
    return level, loss, off


if __name__ == '__main__':
    name, count, crowd, path = sys.argv[1:]
    blow = load(path)
    level, loss, off = fit(blow, int(count), float(crowd))
    first = ring(cast(int(count), float(crowd), level, loss), int(0.15*RATE))
    level -= 10*np.log10(np.mean(first**2))
    print(f'{name}=pf_reserve(29); mem_set_values({name},{",".join(f"{v:.1f}" for v in level)},{",".join(f"{v:.0f}" for v in loss)},{crowd});')
    print(name, 'off by dB in each spell', np.sqrt((off[2:13]**2).mean(0)).round(1), file=sys.stderr)
