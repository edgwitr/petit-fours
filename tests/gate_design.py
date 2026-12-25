"""Compare candidate connections and edge policies, without loading REAPER."""
from collections import Counter
from itertools import permutations
from math import exp, floor
import re

from native_source import fx

# One instance per kind. Compare type compatibility before graph cycle checks.
recipe = (fx/'recipe-pastry.jsfx-inc').read_text()
inputs, outputs = {}, {}
addable = []
for line in recipe.splitlines():
    node = re.match(r'node\(\d+,"([^"]+)","[^"]+",\d+,(\d+)\);', line)
    if node:
        owner = node[1]
        if int(node[2]):
            addable.append(owner)
    port = re.match(r'(inlet|outlet)\(\d+,"([^"]+)",(\d+)', line)
    if port:
        ports = inputs if port[1] == 'inlet' else outputs
        assert (owner, port[2]) not in ports
        ports[owner, port[2]] = int(port[3])


def merged(mask):
    return mask & ~4 | (2 if mask & 4 else 0)


def pairs(convert, ports=inputs):
    return {(src, dst) for src, out in outputs.items() for dst, accept in ports.items()
            if src[0] != dst[0] and convert(out) & convert(accept)}


current = pairs(lambda mask: mask)
relaxed = pairs(merged)
added = relaxed - current
assert current <= relaxed
assert (('MIDI', 'Gate'), ('Butter', 'Pitch')) in added
assert (('MIDI', 'Velocity'), ('Plate', 'Gate')) in added
assert (('Kitchen Timer', 'Out'), ('Butter', 'Pitch')) in current
assert (('MIDI', 'Gate'), ('Cream Puff', 'Control')) in current
print('Compatible pairs:', len(current), '->', len(relaxed))
assert all(src == ('MIDI', 'Gate') or dst == ('Plate', 'Gate') for src, dst in added)
print('Added from MIDI Gate:', sum(src == ('MIDI', 'Gate') for src, dst in added))
print('Added by input:', Counter(dst[1] for src, dst in added))


# Compare a receiver-only change with relabelling MIDI Gate as CV everywhere.
midi = ('MIDI', 'Gate')
ratio = {('Kitchen Scale', 'Input A'), ('Kitchen Scale', 'Input B')}
assert all(inputs[dst] == 6 for dst in ratio)
assert outputs['Kitchen Scale', 'Out'] == 2
before = pairs(lambda mask: mask, {**inputs, **dict.fromkeys(ratio, 2)})
assert current == before | {(midi, dst) for dst in ratio}
assert (('Kitchen Scale', 'Out'), ('Plate', 'Gate')) not in current
send_cv = {(src, dst) for src, dst in added if src == midi}
receive_cv = added - send_cv
assert all(dst == ('Plate', 'Gate') for src, dst in receive_cv)
assert (midi, ('Chiffon Cake', 'Audio')) in send_cv
assert (midi, ('Plate', 'Audio')) not in relaxed
print('Before Kitchen Scale accepted Gate:', len(before), 'MIDI Gate as CV:', len(current | send_cv))


def edges(values, high, low):
    on = False
    rises = 0
    for value in values:
        if not on and value > high:
            on = True
            rises += 1
        elif on and value <= low:
            on = False
    return rises


# The 1 ms slew and clamp mirror pastry_voice for a live release tail.
for rate in (48000, 96000):
    value = 1
    tail = []
    while value > 0:
        value *= exp(-1 / (0.001 * rate))
        if value < 0.00001:
            value = 0
        tail.append(value)
    short = [1] + tail[:rate//200] + [1]
    assert edges(short, 0, 0) == 1
    assert edges([1, 0, 1], 0, 0) == 2
    print(rate, 'Hz: smoothed gate reaches zero after', len(tail), 'samples')

# Plate Gate latches any positive sample of a held voice for one block.
# Compare direct CV and Measuring Spoon Above 50% with an unconnected Ref.
def plate_gate(values, block, threshold):
    return [int(any(x > threshold for x in values[i:i+block]))
            for i in range(0, len(values), block)]


pulse = [0.001] * 128 + [1] + [0.001] * 255
assert plate_gate(pulse, 128, 0) == [1, 1, 1]
assert plate_gate(pulse, 128, 0.5) == [0, 1, 0]
assert plate_gate(pulse, 64, 0.5) == [0, 0, 1, 0, 0, 0]
assert plate_gate([0.5, 0.5], 1, 0.5) == [0, 0]
# A 50% threshold would also discard legitimate quiet gates.
assert plate_gate([0, 0.25, 0], 1, 0) == [0, 1, 0]
assert plate_gate([0, 0.25, 0], 1, 0.5) == [0, 0, 0]

# If a receiver sees only final state, Off and On in one sample lose the edge.
assert edges([1, 1], 0, 0) == 1
for name, values, expected in [('near zero', [0, 0.001, 0, 0.001], (2, 0, 0)),
                     ('quiet pulse', [0, 0.25, 0], (1, 0, 0)),
                     ('around 0.5', [0, 0.51, 0.49, 0.51], (1, 2, 1))]:
    actual = (edges(values, 0, 0), edges([int(v >= 0.5) for v in values], 0, 0),
              edges(values, 0.5, 0.1))
    assert actual == expected
    print(name, 'rises (>0, >=0.5, hysteresis):', actual)

# All current numeric ports can hypothetically connect. Count by receiver role.
universal = pairs(lambda mask: 1)
extra = universal - relaxed
assert relaxed <= universal
assert (('Butter', 'Raw'), ('Plate', 'Audio')) in universal - relaxed
assert (('Butter', 'Raw'), ('Chiffon Cake', 'Audio')) in current
assert (('Chiffon Cake', 'Out'), ('Plate', 'Audio')) in current
# Pre-v6 reconstruction uses the Audio bit to distinguish Out from Raw.
assert not inputs['Butter', 'FM'] & 1 and inputs['Chiffon Cake', 'Audio'] & 1
print('All numeric ports:', len(universal), 'beyond CV/Gate:', len(extra))
print('Added by input mask:', Counter(inputs[dst] for src, dst in extra))
dual = {name for (name, port), mask in outputs.items() if port == 'Raw'}
print('Pre/Post Level:', sorted(dual))
assert (('Butter', 'Out'), ('Chiffon Cake', 'Audio')) in current
assert (('Butter', 'Out'), ('Cream', 'FM')) in current
assert (('Chiffon Cake', 'Out'), ('Cream', 'FM')) in current
assert (('Pastry Brush', 'Out'), ('Chiffon Cake', 'Audio')) in current
assert (('Kitchen Scale', 'Out'), ('Plate', 'Audio')) in extra

assert len(dual) == 7
for name in dual:
    assert outputs[name, 'Raw'] == 2 and outputs[name, 'Out'] == 3
    assert ((name, 'Raw'), ('Plate', 'Audio')) not in current
    assert ((name, 'Raw'), ('Chiffon Cake', 'Audio')) in current

# Compatibility by position alone would map a waveform control to table position.
def ports(name):
    return [port for owner, port in inputs if owner == name]


assert ports('Butter') == ['Pitch', 'Contour', 'FM']
assert ports('Cream') == ['Pitch', 'Position', 'FM']
assert ports('Chocolate')[1:3] == ['FM', 'Pitch']

# Ordered replacements. Mask overlap is a candidate, never a transfer rule.
same = different = moved = 0
for old, new in permutations(addable, 2):
    left, right = ports(old), ports(new)
    for a, b in zip(left, right):
        if inputs[old, a] & inputs[new, b]:
            same += a == b
            different += a != b
    moved += sum(label in right and right.index(label) != i for i, label in enumerate(left))
print('Replacement pairs:', len(addable)*(len(addable)-1),
      'same slot with overlapping masks (same/different labels):', same, different,
      'same label in another slot:', moved)

# One 8/3 cycle, no rotation or reset. A new voice first reads the second
# clock pulse while high. A shared clock alone does not share the step count.
def millet_hits(start):
    return [pulse for pulse in range(start, 8) if ((pulse-start)*3) % 8 < 3]


assert millet_hits(0) == [0, 3, 6]
assert millet_hits(1) == [1, 4, 7]
assert [pulse for pulse in millet_hits(0) if pulse >= 1] == [3, 6]
print('Pie Divider 8/3, joining on pulse 2 (one-based):',
      'per voice', [i+1 for i in millet_hits(1)], 'shared', [i+1 for i in millet_hits(0) if i >= 1])

# Compare block-local phase and whole cycles with absolute sample positions.
# Binary-exact increments isolate step indexing from host tempo rounding.
for start in (-1025, 0, 384, 101, 384, -23):
    beat = start / 256
    cycle = floor(beat / 0.5)
    phase = beat / 0.5 - cycle
    for sample in range(start, start + 2048):
        step = cycle - floor(cycle / 8) * 8
        gate = phase < 0.5 and step * 3 % 8 < 3
        pulse, offset = divmod(sample, 128)
        assert step == pulse % 8
        assert gate == (pulse % 8 in (0, 3, 6) and offset < 64)
        phase += 1 / 128
        cycle += floor(phase)
        phase -= floor(phase)

# Replace keys are opt-in. Shared voice fields implicitly use their Recipe ID.
keys = dict(re.findall(r'\b(\w+_(?:in|field))=(\d+);', recipe))
transfers = {}
signatures = {}
for body in re.split(r'^node\(', recipe, flags=re.M)[1:]:
    name = body.split('"')[1]
    if name not in addable:
        continue
    ins, fields = {}, {}
    for slot, key in re.findall(r'^carry_input\((\d+),(\w+)\);', body, re.M):
        i = int(slot)
        assert 1 <= i <= len(ports(name)) and keys[key] not in ins and i not in ins.values()
        ins[keys[key]] = i
    for source, slot, key in re.findall(r'^(voice_dial|carry_field)\((\d+),(\w+)\);', body, re.M):
        if source == 'carry_field':
            # Choices share all items. Local dials share label, unit, limits and steps.
            choice = re.search(r'^choice\('+slot+r',\d+\);((?:\nitem\(.*?\);)+)', body, re.M)
            signature = choice[1] if choice else re.search(r'^dial\('+slot+r',(.*)', body, re.M)[1]
            key = keys[key]
            assert signatures.setdefault(key, signature) == signature
        assert key not in fields and slot not in fields.values()
        fields[key] = slot
    transfers[name] = ins, fields


def routes(old, new, index):
    left, right = transfers[old][index], transfers[new][index]
    return {left[key]: right[key] for key in left.keys() & right.keys()}


for old, new in permutations(addable, 2):
    for i, j in routes(old, new, 0).items():
        assert inputs[old, ports(old)[i-1]] & inputs[new, ports(new)[j-1]]
    assert all(4 <= int(i) <= 11 for i in routes(old, new, 1).values())
assert routes('Butter', 'Cream', 0) == {1: 1, 3: 3}
assert routes('Butter', 'Cream', 1) == {str(i): str(i) for i in (4, 6, 7, 8, 9, 10)}
assert routes('Butter', 'Chocolate', 0) == {1: 3, 3: 2}
assert routes('Butter', 'Chocolate', 1) == {'4': '4', '6': '5'}
assert routes('Decorating Pen', 'Chocolate', 0) == {1: 1}
