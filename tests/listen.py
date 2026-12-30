"""Blind listening loop: render, compare, score, keep the scores.

  listen.py make bonbon-piano --label "bass 40 partials" --notes 24,36,48
  listen.py log SESSION

make renders the committed and the edited instrument, then writes Blind.RPP
and Scores.csv. Numbers only catch broken renders. The ear decides.
"""
import argparse
import array
import csv
import datetime
import hashlib
import io
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import wave

from native_source import PRODUCTS, fx, libraries

ROOT = fx.parent
LOG = ROOT/'Design/Listening.csv'
FIELDS = ['Date', 'Product', 'Note', 'Velocity', 'Variant', 'Label', 'Source', 'Settings', 'Score', 'Comment']
SCORES = ['Trial', 'Note', 'Velocity', 'Sample', 'Score', 'Comment']
DYNAMICS = {'pp': 40, 'mf': 90, 'ff': 127}
NAMES = 'C C# D D# E F F# G G# A A# B'.split()
HOST = {'darwin': '/Applications/REAPER.app/Contents/MacOS/REAPER',
        'win32': r'C:\Program Files\REAPER (x64)\reaper.exe'}
RATE = 48000
LEVEL = -24


def note_name(note):
    return f'{NAMES[note%12]}{note//12-1}'


# Variants. Each has its own Effects tree, so shared files may differ too.
def sources(product, revision):
    with tempfile.TemporaryDirectory() as folder:
        directory = fx
        if revision:
            data = subprocess.run(['git', 'archive', revision, 'Effects'], cwd=ROOT, check=True,
                                  stdout=subprocess.PIPE).stdout
            tarfile.open(fileobj=io.BytesIO(data)).extractall(folder, filter='data')
            directory = Path(folder)/'Effects'
        main = directory/f'{product}.jsfx'
        if not main.is_file():
            raise SystemExit(f'{product}.jsfx is not in {revision}')
        paths = [main, *libraries(main.name, main.read_text(), directory)]
        return {path.name: path.read_bytes() for path in paths}


def digest(files):
    total = hashlib.sha256()
    for name in sorted(files):
        total.update(name.encode()+b'\0'+files[name]+b'\0')
    return total.hexdigest()[:10]


def write_render(folder, product, files, plan, settings):
    # A bare name would load the installed instrument in both projects.
    (folder/'Effects').mkdir(parents=True)
    for name, data in files.items():
        (folder/'Effects'/name).write_bytes(data)
    events, clock = [], 0
    # 120 BPM and 480 ticks per quarter: 960 ticks per second.
    for i, (note, velocity) in enumerate(plan['trials']):
        start = round((i*plan['slot']+.125)*960)
        hold = round(plan['seconds']*960)
        for tick, event in ((start, f'90 {note:02x} {velocity:02x}'), (start+hold, f'80 {note:02x} 00'),
                            (start+hold+480, 'b0 78 00')):
            events.append(f'        E {tick-clock} {event}')
            clock = tick
    length = len(plan['trials'])*plan['slot']
    (folder/'Render.RPP').write_text(f'''<REAPER_PROJECT 0.1 "7.86" 0
  TEMPO 120 4 4
  SAMPLERATE {RATE} 1 0
  RENDER_FILE "{folder}"
  RENDER_PATTERN "Render"
  RENDER_FMT 0 2 {RATE}
  RENDER_RANGE 1 0 0 18 1000
  RENDER_DITHER 0
  <RENDER_CFG
    ZXZhdxgAAA==
  >
  <TRACK
    MAINSEND 1 0
    <FXCHAIN
      SHOW 0
      BYPASS 0 0 0
      <JS "<Project>/{product}.jsfx" ""
        {settings}
      >
      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH {length}
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 480 QN
{chr(10).join(events)}
        E {round(length*960)-clock} b0 7b 00
      >
    >
  >
>
''')


# Audio. Always (rate, left, right) in floats.
def integers(raw, width, little):
    size = len(raw)//width
    if width not in (2, 3, 4):
        raise SystemExit('Use 16, 24 or 32-bit PCM')
    data = bytearray(4*size)
    for i in range(width):
        data[(4-width+i if little else 3-i)::4] = raw[i::width]
    out = array.array('i', bytes(data))
    if sys.byteorder == 'big':
        out.byteswap()
    return out


def aiff(raw):
    chunks, pos = {}, 12
    while pos+8 <= len(raw):
        size = int.from_bytes(raw[pos+4:pos+8], 'big')
        chunks[raw[pos:pos+4]] = raw[pos+8:pos+8+size]
        pos += 8+size+size%2
    comm, sound = chunks[b'COMM'], chunks[b'SSND']
    if raw[8:12] != b'AIFF':
        raise SystemExit('Convert compressed AIFF to WAV')
    exponent = int.from_bytes(comm[8:10], 'big')-16383-63
    rate = round(int.from_bytes(comm[10:18], 'big')*2.0**exponent)
    skip = 8+int.from_bytes(sound[:4], 'big')
    return rate, int.from_bytes(comm[:2], 'big'), int.from_bytes(comm[6:8], 'big')//8, sound[skip:], False


def audio(path):
    raw = path.read_bytes()
    if raw[:4] == b'FORM':
        rate, channels, width, pcm, little = aiff(raw)
    else:
        with wave.open(io.BytesIO(raw)) as wav:
            rate, channels, width = wav.getframerate(), wav.getnchannels(), wav.getsampwidth()
            pcm, little = wav.readframes(wav.getnframes()), True
    data = integers(pcm[:len(pcm)//(width*channels)*width*channels], width, little)
    sides = [array.array('d', (v/2**31 for v in data[c::channels])) for c in range(min(2, channels))]
    return rate, sides[0], sides[-1]


def cut(sound, start, seconds):
    rate, *sides = sound
    first = max(0, round(start*rate))
    return (rate, *(side[first:first+round(seconds*rate)] for side in sides))


def onset(sound):
    """The first strong 5 ms, then back to where that attack begins."""
    rate, left, right = sound
    size = round(.005*rate)
    peaks = [max(max(map(abs, left[i:i+size])), max(map(abs, right[i:i+size])))
             for i in range(0, len(left), size)]
    # A reference may hold several takes. Judge the level by its opening.
    top = max(peaks[:1200], default=0)
    if not top:
        raise ValueError('silent')
    block = next(i for i, v in enumerate(peaks) if v > .2*top)
    stop = max(0, block-100)
    while block > stop and peaks[block-1] > .02*top:
        block -= 1
    return max(0, block*.005-.010)


def loudness(sound):
    """ITU-R BS.1770 K-weighting without gating, over the first second."""
    rate, *sides = sound
    k, q, high = math.tan(math.pi*1681.974450955533/rate), .7071752369554196, 10**(3.999843853973347/20)
    band = high**.4996667741545416
    a = 1+k/q+k*k
    shelf = ((high+band*k/q+k*k)/a, 2*(k*k-high)/a, (high-band*k/q+k*k)/a, 2*(k*k-1)/a, (1-k/q+k*k)/a)
    k, q = math.tan(math.pi*38.13547087602444/rate), .5003270373238773
    a = 1+k/q+k*k
    passes = shelf, (1, -2, 1, 2*(k*k-1)/a, (1-k/q+k*k)/a)
    power = 0
    for side in sides:
        side = side[:rate]
        for b0, b1, b2, a1, a2 in passes:
            s1 = s2 = 0
            out = array.array('d')
            for x in side:
                y = b0*x+s1
                s1 = b1*x-a1*y+s2
                s2 = b2*x-a2*y
                out.append(y)
            side = out
        power += sum(v*v for v in side)/max(1, len(side))
    return -.691+10*math.log10(max(1e-12, power))


def write_clip(path, sound, gain):
    rate, left, right = sound
    n, fade = len(left), round(.1*rate)
    data = array.array('h')
    for i in range(n):
        g = 32767*gain*min(1, (n-i)/fade)
        data.extend((round(left[i]*g), round(right[i]*g)))
    if sys.byteorder == 'big':
        data.byteswap()
    with wave.open(str(path), 'wb') as wav:
        wav.setparams((2, 2, rate, 0, 'NONE', ''))
        wav.writeframes(data.tobytes())


def references(directory, trials):
    """index.csv: MIDI, Dynamic (pp, mf, ff or a velocity), File, optional Start."""
    if not directory:
        return {}
    found = {}
    with (directory/'index.csv').open(newline='') as index:
        for row in csv.DictReader(index):
            dynamic = row['Dynamic']
            pair = int(row['MIDI']), DYNAMICS[dynamic] if dynamic in DYNAMICS else int(dynamic)
            if pair in trials:
                found.setdefault(pair, (directory/row['File'], row.get('Start')))
    return found


def mix(session):
    key = json.loads((session/'key.json').read_text())
    if (session/'Blind.RPP').exists():
        raise SystemExit('This session is already mixed. Make a new one')
    trials = [tuple(pair) for pair in key['trials']]
    seconds, slot = key['seconds'], key['slot']
    refs = references(key['reference'] and Path(key['reference']), trials)
    renders = {}
    for name in key['variants']:
        path = session/name/'Render.wav'
        if not path.is_file():
            raise SystemExit(f'Render {session/name/"Render.RPP"} in REAPER first')
        renders[name] = audio(path)
        if len(renders[name][1]) < round(((len(trials)-1)*slot+.125+seconds)*renders[name][0]):
            raise SystemExit(f'Incomplete render: {path}')
    if len({sound[1].tobytes() for sound in renders.values()}) < len(renders):
        raise SystemExit('Both renders are identical. The change does not reach these notes')
    # Reject broken takes before writing anything.
    takes = {}
    for i, (note, velocity) in enumerate(trials):
        for name, sound in renders.items():
            take = takes[i, name] = cut(sound, i*slot+.125, seconds)
            peak = max(max(map(abs, side)) for side in take[1:])
            if peak < 1e-4 or peak >= .9999:
                raise SystemExit(f'{name} {note_name(note)} v{velocity} is {"silent" if peak < 1e-4 else "clipped"}')
    chance = random.SystemRandom()
    order = list(range(len(trials)))
    chance.shuffle(order)
    (session/'Clips').mkdir()
    answers, items, markers, rows, position = {}, [], [], [], 0
    for number, slot_index in enumerate(order, 1):
        note, velocity = trials[slot_index]
        label = f'{number} {note_name(note)} v{velocity}'
        letters = list(renders)
        chance.shuffle(letters)
        clips = [(chr(65+i), takes[slot_index, name]) for i, name in enumerate(letters)]
        answers[number] = dict(note=note, velocity=velocity, samples=dict(zip('ABCDEFGH', letters)))
        if (note, velocity) in refs:
            path, start = refs[note, velocity]
            sound = audio(path)
            clips.insert(0, ('Ref', cut(sound, float(start) if start else onset(sound), seconds)))
        elif key['reference']:
            print(f'No reference for {note_name(note)} v{velocity}')
        gains = [10**((LEVEL-loudness(sound))/20) for _, sound in clips]
        # Lower the whole trial rather than change the balance inside it.
        peak = max(g*max(max(map(abs, side)) for side in sound[1:]) for g, (_, sound) in zip(gains, clips))
        markers.append(f'  MARKER {number} {position:g} "{label}" 0 0 1 B 0')
        for (letter, sound), gain in zip(clips, gains):
            path = session/'Clips'/f'{number:02d}-{letter}.wav'
            write_clip(path, sound, gain*min(1, .98/peak))
            items.append(f'''    <ITEM
      POSITION {position:g}
      LENGTH {len(sound[1])/sound[0]:g}
      LOOP 0
      NAME "{label} {letter}"
      <SOURCE WAVE
        FILE "Clips/{path.name}"
      >
    >''')
            position += seconds+.4
            if letter != 'Ref':
                rows.append([number, note_name(note), velocity, letter, '', ''])
        position += .8
    with (session/'Scores.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(SCORES)
        writer.writerows(rows)
    key['answers'] = answers
    (session/'key.json').write_text(json.dumps(key, indent=1))
    (session/'Blind.RPP').write_text('\n'.join([
        '<REAPER_PROJECT 0.1 "7.86" 0', '  TEMPO 120 4 4', f'  SAMPLERATE {RATE} 1 0', *markers,
        '  <TRACK', '    NAME "Blind"', '    MAINSEND 1 0', *items, '  >', '>', '']))
    print(f'Listen: {session/"Blind.RPP"}\nScore 0 to 100: {session/"Scores.csv"}\n'
          f'Then: python3 -B tests/listen.py log "{session}"')


def make(args):
    if args.product not in PRODUCTS:
        raise SystemExit(f'Unknown product: {args.product}')
    if not (.5 <= args.seconds <= 20):
        raise SystemExit('--seconds must be 0.5 to 20')
    old, new = sources(args.product, args.old), sources(args.product, None)
    old_settings = args.old_settings or args.settings
    if digest(old) == digest(new) and old_settings == args.settings:
        raise SystemExit(f'No difference from {args.old}. Edit the instrument or choose --old')
    trials = [(n, v) for n in args.notes for v in args.velocities]
    # Read the index now. A typing error should not wait for the render.
    reference = args.reference.resolve() if args.reference else None
    references(reference, trials)
    revision = subprocess.run(['git', 'rev-parse', '--short', args.old], cwd=ROOT, check=True, text=True,
                              stdout=subprocess.PIPE).stdout.strip()
    stamp = datetime.datetime.now()
    session = (args.folder/f'{args.product}-{stamp:%Y%m%d-%H%M%S}').resolve()
    key = dict(product=args.product, date=f'{stamp:%Y-%m-%d}', trials=trials, seconds=args.seconds,
               slot=args.seconds+1.5, reference=reference and str(reference), variants=dict(
                   Old=dict(label=args.old, source=f'{revision} {digest(old)}', settings=old_settings),
                   New=dict(label=args.label, source=digest(new), settings=args.settings)))
    for name, files in ('Old', old), ('New', new):
        write_render(session/name, args.product, files, key, key['variants'][name]['settings'])
    (session/'key.json').write_text(json.dumps(key, indent=1))
    host = os.environ.get('REAPER') or shutil.which('reaper') or HOST.get(sys.platform, '')
    if not Path(host).is_file():
        print(f'REAPER not found. Render Old/Render.RPP and New/Render.RPP in {session}\n'
              f'Then: python3 -B tests/listen.py mix "{session}"')
        return
    for name in key['variants']:
        subprocess.run([host, '-nosplash', '-renderproject', str(session/name/'Render.RPP')], check=True, timeout=1800)
    mix(session)


def log(session, path=LOG):
    key = json.loads((session/'key.json').read_text())
    if key.get('logged'):
        raise SystemExit('Already logged')
    if 'answers' not in key:
        raise SystemExit('Mix and listen first')
    seen, rows = {}, []
    with (session/'Scores.csv').open(newline='', encoding='utf-8-sig') as scores:
        for row in csv.DictReader(scores):
            text = row['Score'].strip()
            if not text:
                continue
            trial, letter = row['Trial'], row['Sample']
            answer = key['answers'][trial]
            name, score = answer['samples'][letter], float(text)
            if not 0 <= score <= 100 or name in seen.setdefault(trial, {}):
                raise SystemExit(f'Check trial {trial} {letter}')
            seen[trial][name] = score
            variant = key['variants'][name]
            rows.append([key['date'], key['product'], note_name(answer['note']), answer['velocity'], name,
                         variant['label'], variant['source'], variant['settings'], f'{score:g}', row['Comment'] or ''])
    if not rows:
        raise SystemExit('No scores yet')
    # A trial scored by half would reveal the names without a comparison.
    if any(len(marks) != len(key['variants']) for marks in seen.values()):
        raise SystemExit('Score every sample in a trial, or leave the whole trial empty')
    fresh = not path.exists()
    with path.open('a', newline='', encoding='utf-8') as out:
        writer = csv.writer(out, lineterminator='\n')
        if fresh:
            writer.writerow(FIELDS)
        writer.writerows(rows)
    key['logged'] = True
    (session/'key.json').write_text(json.dumps(key, indent=1))
    ranked = sorted(seen, key=lambda t: (key['answers'][t]['note'], key['answers'][t]['velocity']))
    for trial in ranked:
        marks, answer = seen[trial], key['answers'][trial]
        print(f'{note_name(answer["note"]):4} v{answer["velocity"]:<4} Old {marks["Old"]:5g}  New {marks["New"]:5g}'
              f'  {marks["New"]-marks["Old"]:+g}')
    changes = [marks['New']-marks['Old'] for marks in seen.values()]
    print(f'Mean {sum(changes)/len(changes):+.1f}. Better {sum(c > 0 for c in changes)}, '
          f'worse {sum(c < 0 for c in changes)}, same {changes.count(0)}. Added to {path}')


def values(lo, hi):
    def parse(text):
        found = [int(v) for v in text.split(',')]
        if not all(lo <= v <= hi for v in found) or len(set(found)) != len(found):
            raise argparse.ArgumentTypeError(f'use different values from {lo} to {hi}')
        return found
    return parse


def settings(text):
    if not re.fullmatch(r'(-|-?\d+(\.\d+)?)( (-|-?\d+(\.\d+)?))*', text):
        raise argparse.ArgumentTypeError('list slider values separated by spaces')
    return text


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest='command', required=True)
    p = commands.add_parser('make')
    p.add_argument('product')
    p.add_argument('--label', required=True, help='what changed, kept with the scores')
    p.add_argument('--old', default='HEAD', help='Git revision to compare with')
    p.add_argument('--notes', type=values(0, 127), default=[36, 48, 60, 72])
    p.add_argument('--velocities', type=values(1, 127), default=[90])
    p.add_argument('--seconds', type=float, default=2)
    p.add_argument('--settings', type=settings, default='-', help='slider values, for example "88 35 4.2"')
    p.add_argument('--old-settings', type=settings)
    p.add_argument('--reference', type=Path, help='folder with index.csv')
    p.add_argument('--folder', type=Path, default=ROOT/'Examples/Media/Listening')
    for name in 'mix', 'log':
        commands.add_parser(name).add_argument('session', type=Path)
    args = parser.parse_args()
    if args.command == 'make':
        make(args)
    else:
        (mix if args.command == 'mix' else log)(args.session.resolve())
