"""Check Sprout preset layout and saved demo values with Python 3."""
from pathlib import Path
import native_source
import re

root = Path(__file__).resolve().parents[1]
source = native_source.source(root / 'Effects/sprout.jsfx')
sliders = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)', source, re.M)
assert [int(row[0]) for row in sliders] == list(range(1, 15))
presets = {}
for name, body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry', source, re.S):
    values = re.findall(r'ui_param\((.*?)\)', body)
    assert len(values) == 14
    assert len(values) == len(sliders)
    for value, (index, _, lo, hi, tick) in zip(values, sliders):
        assert float(lo) <= float(value) <= float(hi), (name, index)
        steps = (float(value) - float(lo)) / float(tick)
        assert abs(steps - round(steps)) < 1e-6, (name, index)
    assert name not in presets
    presets[name] = values
assert presets['Init'] == [row[1] for row in sliders]
assert len(presets)==20
assert {int(v[11]) for v in presets.values() if float(v[13])}==set(range(4))
assert {int(i) for i in re.findall(r'(?:ui_|<\? )(?:knob|choice)\((\d+),',source)}==set(range(1,15))
for demo in (root / 'Examples').glob('*.RPP'):
    for track in demo.read_text().split('<TRACK')[1:]:
        match = re.search(r'<JS "petit-fours/sprout.jsfx" ""\s+([^\n]+)', track)
        if not match:
            continue
        if demo.stem in ('SugarRush','CafeCreme','AfterDinner','CharlottePrism'):
            # Custom voices, independent of the factory preset bank.
            values = match[1].split()
            # Older scores include the retired display slot.
            assert len(values) in (len(sliders), len(sliders)+1)
            for value, (_, _, lo, hi, tick) in zip(values, sliders):
                assert float(lo) <= float(value) <= float(hi)
                steps = (float(value) - float(lo)) / float(tick)
                assert abs(steps - round(steps)) < 1e-6
            continue
        name = re.search(r'NAME "\d+\s+([^/"]+)', track)[1].strip()
        assert len(match[1].split()) == 64
        for actual, expected, row in zip(match[1].split(), presets[name], sliders):
            assert float(row[1] if actual == '-' else actual) == float(expected), (demo, name, row)
print(len(presets), 'Sprout presets including Init checked')

tracks=(root/'Examples/CandyRush.RPP').read_text().split('  <TRACK\n')[1:]
assert len(tracks)==8
for dry,wet in zip(tracks[:4],tracks[4:]):
    assert 'assort.jsfx' not in dry and 'assort.jsfx' in wet
    assert 'POSITION 0.0' in dry and 'POSITION 7.5' in wet
    assert dry.split('<SOURCE MIDI')[1].split('>')[0]==wet.split('<SOURCE MIDI')[1].split('>')[0]
    assert dry.split('sprout.jsfx')[1].split('>')[0]==wet.split('sprout.jsfx')[1].split('>')[0]
    active=set()
    ticks=0
    for delta,event,note in re.findall(r'E (\d+) (\w+) (\w+) ',dry):
        ticks+=int(delta)
        if event=='90':
            assert note not in active
            active.add(note)
        elif event=='80':
            active.remove(note)
    assert not active and ticks==16*960
print('Candy Rush dry and Assort phrases match')
