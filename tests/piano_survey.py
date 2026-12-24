"""Measure the local AT prototype, then build 88-key Steinway comparisons.

Run piano_attack.py --survey, render AT-Measure.RPP in REAPER with its saved
settings, then run this script with that AT-Measure.wav. For the C6 study use
--focus and C6-Measure.wav instead. No audio is installed.
"""
import array
import csv
import hashlib
import math
import operator
from pathlib import Path
import sys
import wave

from native_source import fx, probe_source

KEYS = range(21, 109)
LEVELS = {'pp': 40, 'mf': 90, 'ff': 127}
PREVIEW = (21, 24, 33, 36, 45, 48, 60, 72, 81, 84, 96, 100, 108)
MISSING = {(21, 'pp'), (21, 'mf'), (22, 'mf'), (102, 'mf')}
# The first strong partials in ffA0 are spaced near 29 Hz, like ppBb0.
CHECK_PITCH = {(21, 'ff')}
HEADER = '<REAPER_PROJECT 0.1 "7.86" 0\n  TEMPO 120 4 4\n  SAMPLERATE 48000 1 0\n'


FOCUS = {83: 'B5', 84: 'C6', 86: 'D6'}
# Channel 11 repeats AT as a control. Channels 0..7 cover all combinations.
CONDITIONS = ('AT', 'No pickup', 'No extension', 'No pickup or extension',
              'Normal loss', 'Only extension', 'Only pickup', 'All three off',
              'No extra partials', 'No rise', 'No string side', 'Repeat AT')


def focus_probe(code):
    # The low three channel bits independently disable the delayed centre
    # pickup, longer centre fundamental and reduction in shared string loss.
    edits = [
        ('hold[voices+p/stride]=3.1*tail;', 'hold[voices+p/stride]=(p[2]<8 && (p[2]&1)) ? 0 : 3.1*tail;'),
        ('n==1 && j==1 ? 1+tail', 'n==1 && j==1 && !(p[2]<8 && (p[2]&2)) ? 1+tail'),
        ('p[22]*=1-0.8*tail;', '!(p[2]<8 && (p[2]&4)) ? p[22]*=1-0.8*tail;'),
        ('voice+=(2+8*max', 'voice+=(2+(p[2]==8 ? 0 : 8)*max'),
        ('rise[p/stride]=bloom*', 'rise[p/stride]=p[2]==9 ? 0 : bloom*'),
        ('side+=0.39*transfer', 'p[2]!=10 ? side+=0.39*transfer'),
    ]
    for old, new in edits:
        assert code.count(old) == 1, old
        code = code.replace(old, new)
    return code


def prepare(trial, code, focus=False):
    name = 'C6-Measure' if focus else 'AT-Measure'
    if focus:
        code = focus_probe(code)
    trial.effect('AT.jsfx', probe_source(code, 'desc:Pudding Piano AT calibration'))
    events = []
    channels = len(CONDITIONS) if focus else 1
    keys = FOCUS if focus else KEYS
    # 3 seconds per test. Stop the undamped treble before the next strike.
    for key in keys:
        for velocity in LEVELS.values():
            for ch in range(channels):
                events.extend([f'E {12 if not events else 72} 9{ch:x} {key:02x} {velocity:02x}',
                               f'E 180 8{ch:x} {key:02x} 00', f'E 36 b{ch:x} 78 00'])
    path = trial.folder/f'{name}.RPP'
    path.write_text(HEADER+f'''  RENDER_FILE "{trial.folder}"
  RENDER_PATTERN "{name}"
  RENDER_FMT 0 2 48000
  RENDER_RANGE 1 0 0 18 1000
  RENDER_DITHER 0
  <RENDER_CFG
    ZXZhdxgAAA==
  >
  <TRACK
    NAME "AT calibration"
    MAINSEND 1 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "AT.jsfx" ""
        88 35 4.2 15 205 -24
      >
      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH {3*len(keys)*len(LEVELS)*channels}
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 48 QN
        {chr(10).join(events)}
        E 60 b0 7b 00
      >
    >
  >
>
''')
    return path


def measure(samples, rate, bits):
    def rms(start, end):
        part = samples[2*round(start*rate):2*round(end*rate)]
        power = sum(map(operator.mul, part, part)) / len(part)
        return 10*math.log10(max(1, power)) - 20*math.log10(2**(bits-1))

    return round(rms(0, .7), 2), round(rms(.9, 1.4)-rms(0, .3), 2)


def recording(path, digest):
    raw = path.read_bytes()
    # Only the indexed Iowa files: stereo signed 16-bit big-endian, 44100 Hz.
    if (hashlib.sha256(raw).hexdigest() != digest or raw[8:16] != b'AIFFCOMM'
            or raw[20:22] != b'\0\2' or raw[26:32] != bytes.fromhex('0010400eac44')
            or raw[90:94] != b'SSND' or raw[98:106] != bytes(8)):
        raise ValueError(f'Unexpected Iowa recording: {path}')
    samples = array.array('h', raw[106:106+8*44100*4])
    if sys.byteorder == 'little':
        samples.byteswap()
    # Several bass takes have over four seconds of pre-roll.
    threshold = .20 * max(map(abs, samples[:6*44100*2]))
    start = next(i//2 for i, value in enumerate(samples) if abs(value) > threshold)
    clip = samples[2*start:2*(start+88200)]
    if start < 441 or len(clip) != 176400:
        raise ValueError(f'Check onset: {path}')
    return start/44100, measure(clip, 44100, 16), hashlib.sha256(clip).digest()


def model(wav, index):
    start = 3*index + .125
    wav.setpos(round(start*48000))
    raw = wav.readframes(96000)
    if len(raw) != 96000*6:
        raise ValueError(f'Incomplete render at slot {index}')
    # Extend 24-bit PCM to 32 bits by adding a zero low byte.
    data = bytearray(96000*8)
    for i in range(3):
        data[i+1::4] = raw[i::3]
    samples = array.array('i', data)
    if sys.byteorder == 'big':
        samples.byteswap()
    result = measure(samples, 48000, 32)
    if result[0] < -100 or max(map(abs, samples)) >= 2**31-256:
        raise ValueError(f'Silent or clipped AT slot {index}')
    return start, result


def project(folder, name, keys, names, clips, flagged, match, sources=('Steinway', 'AT'), levels=LEVELS):
    tracks = {source: [] for source in sources}
    markers = []
    position = 0
    for key in keys:
        for level in levels:
            pair = (key, level)
            label = f'{names[key]} {level}'
            if pair in MISSING:
                label += ' (AT only)'
            if pair in flagged:
                label += ' (check source)'
            markers.append(f'  MARKER {len(markers)+1} {position} "{label}" 0 0 1 B 0')
            for source, items in tracks.items():
                if source == 'Steinway' and pair in MISSING:
                    continue
                path, start, rms, _ = clips[key, level, source]
                anchor = rms if match else clips[key, 'ff', source][2]
                gain = 10**((-34-anchor)/20)
                items.append(f'''    <ITEM
      POSITION {position}
      LENGTH 2
      LOOP 0
      NAME "{label} {source}"
      VOLPAN {gain} 0 1 -1
      SOFFS {start-.010}
      FADEOUT 1 0.12 0 1 0 0 0
      <SOURCE WAVE
        FILE "{path}"
      >
    >''')
                position += 2
    lines = [HEADER.rstrip(), '  ZOOM 28 0 0', *markers]
    for source, items in tracks.items():
        lines.extend(['  <TRACK', f'    NAME "{source} - {name}"', '    TRACKHEIGHT 100 0 0 0 0 0',
                      '    MAINSEND 1 0', *items, '  >'])
    path = folder/f'Piano-{name}.RPP'
    path.write_text('\n'.join([*lines, '>', '']))
    print(path)


def focus_comparison(render, directory):
    clips = {}
    with (directory/'index.csv').open() as index:
        for row in csv.DictReader(index):
            key = int(row['MIDI'])
            if key in FOCUS:
                path = directory/row['File']
                start, metrics, _ = recording(path, row['SHA256'])
                clips[key, row['Dynamic'], 'Steinway'] = (path, start, *metrics)
    with wave.open(str(render)) as wav:
        if (wav.getnchannels(), wav.getframerate(), wav.getsampwidth()) != (2, 48000, 3):
            raise ValueError('Use the original 48 kHz stereo 24-bit render settings')
        slot = 0
        for key in FOCUS:
            for level in LEVELS:
                for name in CONDITIONS:
                    start, metrics = model(wav, slot)
                    clips[key, level, name] = (render, start, *metrics)
                    slot += 1
    with (render.parent/'C6-Focus.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['Key', 'Dynamic', 'Condition', 'RMS dBFS', 'Sustain dB'])
        for (key, level, name), (_, _, rms, sustain) in clips.items():
            writer.writerow([FOCUS[key], level, name, rms, sustain])
    project(render.parent, 'C6-Focus', (84, 83, 86), FOCUS, clips, set(), True,
            ('Steinway', 'AT', 'No pickup', 'No extension', 'No rise'), ('mf', 'pp', 'ff'))


def compare(render):
    directory = fx.parent/'Examples/Media/Steinway-B'
    if render.name == 'C6-Measure.wav':
        return focus_comparison(render, directory)
    names, clips, seen, flagged = {}, {}, {}, CHECK_PITCH.copy()
    with (directory/'index.csv').open() as index:
        for row in csv.DictReader(index):
            key, level = int(row['MIDI']), row['Dynamic']
            names[key] = row['Note']
            path = directory/row['File']
            start, metrics, fingerprint = recording(path, row['SHA256'])
            clips[key, level, 'Steinway'] = (path, start, *metrics)
            if fingerprint in seen:
                flagged.update([seen[fingerprint], (key, level)])
            seen[fingerprint] = (key, level)
    if {(k, l) for k in KEYS for l in LEVELS if (k, l, 'Steinway') not in clips} != MISSING:
        raise ValueError('Check the Steinway inventory before comparing')
    with wave.open(str(render)) as wav:
        if (wav.getnchannels(), wav.getframerate(), wav.getsampwidth()) != (2, 48000, 3):
            raise ValueError('Use the original 48 kHz stereo 24-bit render settings')
        for key in KEYS:
            for i, level in enumerate(LEVELS):
                start, metrics = model(wav, (key-21)*3+i)
                clips[key, level, 'AT'] = (render, start, *metrics)
    with (render.parent/'Piano-Survey.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['MIDI', 'Key', 'Dynamic', 'Velocity', 'Reference', 'Steinway RMS dBFS',
                         'AT RMS dBFS', 'Steinway sustain dB', 'AT sustain dB'])
        for k in KEYS:
            for l, velocity in LEVELS.items():
                ref = clips.get((k, l, 'Steinway'), (None, None, '', ''))
                at = clips[k, l, 'AT']
                status = 'missing' if (k, l) in MISSING else 'duplicate' if (k, l) in flagged else 'ok'
                if (k, l) in CHECK_PITCH:
                    status = 'check pitch'
                writer.writerow([k, names[k], l, velocity, status, ref[2], at[2], ref[3], at[3]])
    project(render.parent, 'All88', KEYS, names, clips, flagged, False)
    project(render.parent, 'Tone88', KEYS, names, clips, flagged, True)
    project(render.parent, 'Overview', PREVIEW, names, clips, flagged, False)


if __name__ == '__main__':
    compare(Path(sys.argv[1]).resolve())
