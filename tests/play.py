"""Play every product once, all in one REAPER, and find what is broken.

python3 -B tests/play.py             every product, then what sounds different from main
python3 -B tests/play.py strings     only these

Each kind and way of playing on a panel gets a track, and so do all knobs at their lowest and at their
highest. They are read from the controls, so a new knob is covered as soon as it exists.
It asks what holds for any instrument: each key sounds, in tune, louder when hit harder, and falls silent.
The other products get all knobs at both ends, effects behind a guitar, and must not run away.
How anything should sound is left to the ear. The comparison with main tells which ones to listen to.
Close REAPER first. Set REAPER to the executable when it is not on PATH.
"""
from array import array
import cmath
from concurrent.futures import ProcessPoolExecutor
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from native_source import source

root = Path(__file__).resolve().parents[1]
RATE = 48000
# Keys that sound. Drums name each key, the others their lowest and highest.
KEYS = {
    'bass': (28, 60), 'brass': (52, 82), 'cymbal': [49, 51, 53], 'drum': (36, 60), 'Kick': [35, 36], 'Snare': [37, 38, 40], **dict.fromkeys(('Conga', 'Bongos', 'Darbuka', 'Djembe', 'Frame drum', 'Cajon'), [36, 38, 40, 41, 50]), 'electric': (40, 84),
    'epiano': (33, 93), 'flute': (60, 94), 'guitar': (40, 84), 'harp': (31, 95), 'harpsichord': (31, 86), 'hat': [42, 44, 46],
    'mallet': (53, 89), 'piano': (24, 104), 'reed': (52, 82), 'Oboe': (58, 88), 'English Horn': (52, 80), 'Bassoon': (34, 65), 'Alto Sax': (49, 80), 'Tenor Sax': (44, 75), 'Baritone Sax': (36, 66), 'strings': (55, 88),
    'Viola': (48, 81), 'Cello': (36, 72), 'Contrabass': (28, 55), 'Trombone': (40, 70), 'Tuba': (29, 58), 'Horn': (41, 74), 'Conch': (53, 77), 'Didgeridoo': (28, 48),
}
WAYS = (0, 2, 4, 5, 7, 9, 11)
CHANCE = '\n@init\nchance_now=0.37;\nfunction chance(top) (chance_now=chance_now*997.13+0.1234; chance_now-=floor(chance_now); chance_now*top;);\n'
STEP, HOLD, LENGTH = 1, 0.6, 15


def product(name, tree=root/'Effects'):
    """A Bonbon is called by its instrument, everything else by its file."""
    path = tree/f'bonbon-{name}.jsfx'
    return path if path.is_file() else tree/f'{name}.jsfx'


def ends(name):
    rows = {int(row[0]): row for row in re.findall(r'^slider(\d+):([-.\d]+)<([-.\d]+),([-.\d]+)', source(product(name)), re.M)}
    for title, column in (('low', 2), ('high', 3)):
        yield f'{name} {title}', (48, 84), ' '.join(rows[i][column] if i in rows else '-' for i in range(1, max(rows)+1)) if rows else '-', None


def tracks(name):
    """(title, keys, values, way) for the panel as it opens, each choice, and all knobs low and high."""
    if name not in KEYS:
        yield from ends(name)
        return
    code = product(name).read_text()
    rows = re.findall(r'^control\((\d+),"([^"]+)",([-.\d]+),([-.\d]+),([-.\d]+),[-.\d]+,"([^"]*)"\);', code, re.M)
    size = int(rows[-1][0])
    first = 12 if name == 'bass' else 24  # The key that chooses the first way to play.

    def values(change, end=None):
        out = ['-']*size
        for number, label, usual, low, high, choices in rows:
            knob = usual if end is None or choices.startswith('{') or label.startswith('Level') else (low, high)[end]
            out[int(number)-1] = change.get(number, knob)
        return ' '.join(out)

    yield name, KEYS[name], values({}), None
    for number, label, usual, low, high, choices in rows:
        for i, choice in enumerate(re.findall(r'[^{},]+', choices) if choices.startswith('{') else []):
            if i != float(usual):
                # Where low keys choose the way to play, a key does it here.
                by_key = label == 'Play' and 'play-keys.jsfx-inc' in code
                yield f'{name} {choice}', KEYS.get(choice, KEYS[name]), values({} if by_key else {number: str(i)}), first+WAYS[i] if by_key else None
    yield f'{name} low', KEYS[name], values({}, 0), None
    yield f'{name} high', KEYS[name], values({}, 1), None


def score(keys):
    """Five keys and one key at four strengths, one by one. Then two keys that overlap and a chord."""
    five = keys if isinstance(keys, list) else [keys[0]+round((keys[1]-keys[0])*i/4) for i in range(5)]
    middle = five[len(five)//2]
    blows = [(0.2+STEP*i, key, 90) for i, key in enumerate(five)]
    blows += [(5.2+STEP*i, middle, velocity) for i, velocity in enumerate((10, 40, 80, 127))]
    return blows, [(9.2, middle, 90), (9.6, five[-1] if isinstance(keys, list) else middle+2, 90)]+[(10.8, key, 127) for key in five[::2]]


def render(plan, effects):
    """Every track of the plan at once. Returns the samples of both channels, one after the other."""
    parts = []
    for number, (title, keys, values, way) in enumerate(plan):
        events = [e for blows in score(keys) for start, key, velocity in blows
                  for e in ((start, 0x90, key, velocity), (start+HOLD, 0x80, key, 0))]
        # The chord has the pedal, the wheel and the breath, which all must let go again.
        events += [(10.7, 0xb0, 64, 127), (10.7, 0xb0, 1, 90), (10.7, 0xb0, 11, 100), (12, 0xb0, 121, 0)]
        events += [(0.02, 0x90, way, 100), (0.06, 0x80, way, 0)] if way else []
        tick, lines = 0, []
        for second, status, key, velocity in sorted(events):
            at = round(second*1920)
            lines.append(f'E {at-tick} {status:02x} {key:02x} {velocity:02x}')
            tick = at
        lines.append(f'E {LENGTH*1920-tick} b0 7b 00')
        path = product(title.split()[0], effects)
        chain = [(path.name, values)]
        if title.split()[0] not in KEYS and 'in_pin:none' not in path.read_text():
            chain.insert(0, ('bonbon-guitar.jsfx', '-'))
        chain = '\n'.join(f'''      BYPASS 0 0 0
      <JS "<Project>/{file}" ""
        {setting}
      >
      WAK 0 0''' for file, setting in chain)
        parts.append(f'''  <TRACK
    NAME T{number}
    SEL 1
    <FXCHAIN
{chain}
    >
    <ITEM
      POSITION 0
      LENGTH {LENGTH}
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        {(chr(10)+' '*8).join(lines)}
      >
    >
  >''')
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder).resolve()
        shutil.copytree(effects, folder/'Effects')
        # The same chance every time, so that two versions of one code give the same samples.
        for path in (folder/'Effects').glob('*.jsfx*'):
            path.write_text(re.sub(r'\brand\(', 'chance(', path.read_text())+(CHANCE if path.name == 'math.jsfx-inc' else ''))
        (folder/'All.RPP').write_text(f'''<REAPER_PROJECT 0.1 "7.0" 0
  TEMPO 120 4 4
  SAMPLERATE {RATE} 1 0
  RENDER_FILE "{folder}"
  RENDER_PATTERN "$track"
  RENDER_FMT 0 2 {RATE}
  RENDER_RANGE 1 0 0 18 1000
  RENDER_STEMS 3
  <RENDER_CFG
    ZXZhdyAAAA==
  >
{chr(10).join(parts)}
>
''')
        reaper = os.environ.get('REAPER') or shutil.which('reaper') or '/Applications/REAPER.app/Contents/MacOS/REAPER'
        subprocess.run([reaper, '-nosplash', '-renderproject', str(folder/'All.RPP')], capture_output=True, timeout=600)
        return [samples(folder/f'T{number}.wav') for number in range(len(plan))]


def samples(path):
    data, at = path.read_bytes(), 12
    while data[at:at+4] != b'data':
        at += 8+int.from_bytes(data[at+4:at+8], 'little')
    return array('f', data[at+8:at+8+LENGTH*RATE*8])


def level(sound, start, end):
    part = sound[int(start*RATE)*2:int(end*RATE)*2]
    return 10*math.log10(sum(v*v for v in part)/len(part)+1e-20)


def cents(sound, start, key):
    """How far the first partials turn between two moments, weighted by their strength."""
    size, total, weight = int(0.2*RATE), 0, 0
    for k in (1, 2, 3):
        hz = k*440*2**((key-69)/12)
        ends = []
        for first in (int(start*RATE), int((start+0.1)*RATE)):
            turn, spin, found = cmath.exp(-2j*math.pi*hz*first/RATE), cmath.exp(-2j*math.pi*hz*4/RATE), 0
            for i in range(0, size, 4) if hz < 1500 else ():
                found += sum(sound[2*(first+i):2*(first+i)+8])*(0.5-0.5*math.cos(2*math.pi*i/size))*turn
                turn *= spin
            if hz >= 1500:
                spin = cmath.exp(-2j*math.pi*hz/RATE)
                for i in range(size):
                    found += (sound[2*(first+i)]+sound[2*(first+i)+1])*(0.5-0.5*math.cos(2*math.pi*i/size))*turn
                    turn *= spin
            ends.append(found)
        strength = abs(ends[0])*abs(ends[1])
        total += strength*(cmath.phase(ends[1]/ends[0]) if ends[0] else 0)/(2*math.pi*0.1)/hz
        weight += strength
    return 1731*total/weight if weight else 0


def judge(job):
    (title, keys, values, way), sound, usual = job
    wrong, (blows, _) = [], score(keys)
    if not all(map(math.isfinite, sound)):
        return title, ['the sound is not a number'], ''
    heard = [level(sound, start, start+0.5) for start, *_ in blows]
    top, rest = max(map(abs, sound)), level(sound, LENGTH-0.5, LENGTH)
    end, instrument = title.endswith((' low', ' high')), title.split()[0] in KEYS
    if instrument and max(heard) < -90:
        wrong.append('it is silent')
    if way and (level(sound, 0, 0.2) > -100 or sound == usual):
        wrong.append('the key that chooses the way to play sounds or does nothing')
    if top > (8 if instrument else 1000):
        wrong.append(f'it runs away to {top:.0f}')
    # Where Damp is a way to play, a released key rings on in the others and only has to fade.
    rings = instrument and 'Damp' not in title and ',Damp' in product(title.split()[0]).read_text()
    row = f'{min(heard):5.0f} to {max(heard):4.0f} dB, peak {top:.2f}, rest {rest:.0f} dB'
    if not end:
        # The softest blow may be too faint to hear, and at the ends some keys may be so.
        if min(v for v, (_, _, velocity) in zip(heard, blows) if velocity > 10) < -90:
            wrong.append('a key is silent')
        ladder = heard[-4:]
        # A harpsichord hardly obeys, so only a clear step down is wrong.
        first = blows[-4][0]
        if level(sound, first-0.2, first) > ladder[0]-6:
            ladder = ladder[1:]  # What was struck before still rings over the softest.
        if ladder[-1] < ladder[0]+1 or any(b < a-2 for a, b in zip(ladder, ladder[1:])):
            wrong.append('harder is not louder: '+' '.join(f'{v:.1f}' for v in ladder))
        if rest > (max(-50, level(sound, 12.5, 13)-2) if rings else -50):
            wrong.append(f'it does not fall silent, {rest:.0f} dB')
        if not isinstance(keys, list):
            off = [cents(sound, start+0.2, key) for start, key, _ in blows[:-4]]
            row += ', cents '+' '.join(f'{v:+.0f}' for v in off)
            if max(map(abs, off)) > 20:
                wrong.append('out of tune')
    return title, wrong, row


def audible(name, tree):
    """The code that can change what is heard: no comments, no spacing, no @gfx."""
    waiting, seen = [product(name, tree)], {}
    while waiting:
        path = waiting.pop()
        if path in seen or not path.is_file():
            continue
        text = re.sub(r'"(?:\\.|[^"\\\n])*"|//[^\n]*', lambda m: m[0] if m[0][0] == '"' else ' ', path.read_text())
        text = re.sub(r'^@gfx.*?(?=^@|\Z)', '', text, flags=re.S | re.M)
        seen[path] = path.name+' '.join(text.split())
        waiting += [tree/part for part in re.findall(r'[\w.-]+\.jsfx-inc', text)]
    return sorted(seen.values())


def main():
    names = sys.argv[1:] or sorted(path.stem.removeprefix('bonbon-') for path in (root/'Effects').glob('*.jsfx'))
    plan = [track for name in names for track in tracks(name)]
    sounds = render(plan, root/'Effects')
    first = {track[0]: sound for track, sound in zip(plan, sounds)}
    jobs = [(track, sound, first[track[0].split()[0]] if track[3] else None) for track, sound in zip(plan, sounds)]
    failed = 0
    with ProcessPoolExecutor(4) as pool:
        for title, wrong, row in pool.map(judge, jobs):
            print(f'{"FAIL" if wrong else "ok  "} {title:24} {"; ".join(wrong)+"  " if wrong else ""}{row}')
            failed += bool(wrong)
    with tempfile.TemporaryDirectory() as folder:
        tree = subprocess.run(['git', 'archive', 'origin/main', 'Effects'], cwd=root, capture_output=True)
        if tree.returncode:
            print('No origin/main to compare with')
        else:
            subprocess.run(['tar', 'x', '-C', folder], input=tree.stdout, check=True)
            old = Path(folder)/'Effects'
            fresh = [name for name in names if not product(name, old).is_file()]
            changed = [name for name in names if name not in fresh and audible(name, old) != audible(name, root/'Effects')]
            again = [(track, sound) for track, sound in zip(plan, sounds) if track[0].split()[0] in changed]
            before = render([track for track, _ in again], old) if again else []
            differ = {}
            for (track, new), was in zip(again, before):
                if new != was and max(map(abs, map(float.__sub__, new, was))) > 0.0001*max(map(abs, new)):
                    apart = max(abs(level(new, i/2, i/2+0.5)-level(was, i/2, i/2+0.5)) for i in range(2*LENGTH))
                    differ.setdefault(track[0].split()[0], []).append(f'{track[0]} {apart:.1f} dB')
            if fresh:
                print('Not on main:', *fresh)
            print('The rest sounds as on main' if fresh and not differ else 'Sounds as on main' if not differ else 'Listen to: '+'; '.join(', '.join(rows) for rows in differ.values()))
    print(f'{len(plan)} tracks, {failed} failed')
    sys.exit(bool(failed))


if __name__ == '__main__':
    main()
