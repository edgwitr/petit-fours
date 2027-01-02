"""Reads the swings of a struck cymbal out of a recording and prints them as a JSFX table.
The tables in Effects/hat-swings.jsfx-inc and cymbal-swings.jsfx-inc come from Virtuosity Drums (CC0):
python swings.py NAME COUNT recording.flac
One swing: pitch in Hz, loss in dB per second, and how strongly its cosine and its sine start. The quickest to die stand last."""
import sys
import numpy as np
import soundfile
from scipy.signal import fftconvolve, firwin, resample_poly

RATE = 48000
STEP = 80  # Hz. Every slice of the spectrum is read on its own.


def load(path):
    sound, rate = soundfile.read(path, always_2d=True)
    sound = resample_poly(sound, 160, 147) if rate == 44100 else sound
    sound = sound[:, np.argmax((sound**2).sum(0))]
    return sound[max(0, np.argmax(abs(sound) > 0.02*abs(sound).max())-24):][:int(2.5*RATE)]


def pitches(sound):
    """ESPRIT in narrow slices: which swings, each dying at its own rate, make up the ring."""
    found = []
    low = firwin(1201, 100, fs=RATE)
    time = np.arange(len(sound))/RATE
    for middle in np.arange(60, 17500, STEP):
        part = fftconvolve(sound*np.exp(-2j*np.pi*middle*time), low, 'same')[1176:-1800:120]
        rows = np.lib.stride_tricks.sliding_window_view(part, len(part)//2).T
        space, size, _ = np.linalg.svd(rows@rows.conj().T/len(part))
        space = space[:, :min(34, int((size > size[0]*1e-7).sum()))]
        poles = np.linalg.eigvals(np.linalg.lstsq(space[:-1], space[1:], rcond=None)[0])
        hz = np.angle(poles)*400/2/np.pi
        loss = -np.log(np.maximum(abs(poles), 1e-9))*400
        keep = (abs(hz) <= STEP/2) & (loss > 0.15) & (loss < 120)
        found += zip(middle+hz[keep], loss[keep])
    found = np.array(sorted(found))
    # The noise of the room never ends. No swing outlasts what the longest recordings show.
    found[:, 1] = np.maximum(found[:, 1], (2.5+found[:, 0]/500)/8.686)
    return found


def starts(sound, swings):
    """Least squares on the whole recording, the blow included, slice after slice."""
    length = len(sound)/RATE
    left = np.fft.rfft(sound)/RATE
    grid = np.fft.rfftfreq(len(sound), 1/RATE)
    start = np.zeros((len(swings), 2))
    place = (swings[:, 0]//STEP).astype(int)

    def shape(which, a, b):
        up, down = ((np.exp(q*length)-1)/q for q in
                    (-swings[which, 1]+2j*np.pi*(sign*swings[which, 0]-grid[a:b, None]) for sign in (1, -1)))
        return np.hstack([(up+down)/2, (up-down)/2j])
    for _ in range(3):
        for slot in np.unique(place):
            which = np.where(place == slot)[0]
            near = [max(1, int((slot*STEP-60)*length)), int(((slot+1)*STEP+60)*length)]
            wide = [max(1, int((slot*STEP-700)*length)), min(len(grid), int(((slot+1)*STEP+700)*length))]
            table = shape(which, *near)
            table = np.vstack([table.real, table.imag])
            calm = 1e-3*np.linalg.norm(table, axis=0).mean()*np.eye(table.shape[1])
            goal = left[near[0]:near[1]]
            more = np.linalg.lstsq(np.vstack([table, calm]), np.r_[goal.real, goal.imag, np.zeros(len(calm))], rcond=None)[0]
            start[which] += more.reshape(2, -1).T
            left[wide[0]:wide[1]] -= shape(which, *wide)@more
    return start


def worth(swings, start):
    """Loud in its own neighbourhood of the ear, in the blow or in the ring."""
    bark = 21.4*np.log10(1+0.00437*swings[:, 0])
    total = 0
    for length in (2.5, 0.08):
        power = (start**2).sum(1)*(1-np.exp(-2*swings[:, 1]*length))/swings[:, 1]
        near = np.array([power[abs(bark-b) < 0.7].sum() for b in bark])
        total += power/near**0.7/near.max()**0.3
    return total


def main(name, count, path):
    sound = load(path)
    count = int(count)
    swings = pitches(sound)
    start = starts(sound, swings)
    while len(swings) > count:
        keep = np.argsort(-worth(swings, start))[:max(count, int(0.6*len(swings)))]
        swings = swings[np.sort(keep)]
        start = starts(sound, swings)
    order = np.argsort(swings[:, 1])
    table = np.c_[swings[:, 0], 8.686*swings[:, 1], start*9999/abs(start).max()][order].round().astype(int)
    print(f'{name}=pf_reserve({4*len(table)});')
    for row in range(0, len(table), 10):
        print(f'mem_set_values({name}+{4*row},{",".join(map(str, table[row:row+10].ravel()))});')


if __name__ == '__main__':
    main(*sys.argv[1:])
