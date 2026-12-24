"""Compare edits of a single AT C6 mf onset. Pass the existing AT-Measure.wav."""
import csv
import math
import operator
from pathlib import Path
import sys
import wave

from piano_survey import FOCUS, LEVELS, fx, model, project, recording

RATE = 48000
FRAMES = 3840  # 80 ms
RADIUS = 480


def lowpass(samples, hz):
    # Symmetric windowed sinc. Read past 80 ms for context without moving the attack.
    kernel = []
    for i in range(-RADIUS, RADIUS+1):
        a = math.pi*i/RADIUS
        window = .42 + .5*math.cos(a) + .08*math.cos(2*a)
        value = math.sin(2*math.pi*hz*i/RATE)/(math.pi*i) if i else 2*hz/RATE
        kernel.append(value*window)
    result = [0.]*(2*FRAMES)
    for ch in (0, 1):
        x = [0.]*RADIUS + list(samples[ch::2])
        for i in range(FRAMES):
            result[2*i+ch] = sum(map(operator.mul, kernel, x[i:i+len(kernel)]))
    return result


def edit(x, band, db):
    # Fade the edit in over 1 ms and out over the last 20 ms.
    weight = [.5-.5*math.cos(math.pi*min(1, i/48, (FRAMES-1-i)/960))
              for i in range(FRAMES) for _ in range(2)]
    # Solve ||a + gain*b||² = ||x||² including both fades and both channels.
    a = [(1-w)*s for w, s in zip(weight, x)]
    b = [w*(s+(10**(db/20)-1)*v) for w, s, v in zip(weight, x, band)]
    aa = sum(s*s for s in a)
    ab = sum(map(operator.mul, a, b))
    bb = sum(s*s for s in b)
    power = sum(s*s for s in x)
    gain = (math.sqrt(ab*ab+bb*(power-aa))-ab)/bb
    out = [round(u+gain*v) for u, v in zip(a, b)]
    if abs(10*math.log10(sum(s*s for s in out)/power)) > .001:
        raise ValueError('Unmatched attack')
    return b''.join(s.to_bytes(3, 'little', signed=True) for s in out)


def compare(render):
    directory = fx.parent/'Examples/Media/Steinway-B'
    with (directory/'index.csv').open() as index:
        row = next(r for r in csv.DictReader(index) if r['File'] == 'mfC6.aiff')
    ref = directory/row['File']
    offset, metrics, _ = recording(ref, row['SHA256'])
    clips = {(84, 'mf', 'Steinway'): (ref, offset, *metrics)}
    with wave.open(str(render)) as wav:
        if wav.getparams()[:3] != (2, 3, RATE) or render.name != 'AT-Measure.wav':
            raise ValueError('Use AT-Measure.wav (48 kHz stereo 24-bit)')
        start, levels = model(wav, (84-21)*len(LEVELS)+list(LEVELS).index('mf'))
        wav.setpos(round(start*RATE))
        raw = wav.readframes(2*RATE)
    x = [int.from_bytes(raw[i:i+3], 'little', signed=True)
         for i in range(0, 6*(FRAMES+RADIUS), 3)]
    low = lowpass(x, 840)
    high = [s-v for s, v in zip(x, lowpass(x, 1250))]
    original = (render, start, *levels)
    clips[84, 'mf', 'AT'] = original
    for label, band, db in [('AU', high, 14), ('AV', high, -18),
                            ('AW', low, 12), ('AX', low, -18)]:
        if label == 'AW':
            clips[84, 'mf', 'AT repeat'] = original
        path = render.parent/f'C6-{label}.wav'
        head = edit(x[:2*FRAMES], band, db)
        with wave.open(str(path), 'wb') as out:
            out.setparams((2, 3, RATE, 0, 'NONE', ''))
            out.writeframes(bytes(480*6)+head+raw[len(head):])
        clips[84, 'mf', label] = (path, .010, *levels)
    project(render.parent, 'C6-Onset', (84,), FOCUS, clips, set(), True,
            tuple(key[2] for key in clips), ('mf',))


if __name__ == '__main__':
    compare(Path(sys.argv[1]).resolve())
