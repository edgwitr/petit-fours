"""Compare candidate connections and edge policies, without loading REAPER."""
from collections import Counter
from math import exp
import re

from native_source import fx

# One instance per kind. Compare type compatibility before graph cycle checks.
recipe = (fx/'recipe-pastry.jsfx-inc').read_text()
inputs, outputs = {}, {}
for line in recipe.splitlines():
    node = re.match(r'node\(\d+,"([^"]+)"', line)
    if node:
        owner = node[1]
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
assert (('MIDI', 'Gate'), ('Sugar', 'Pitch')) in added
assert (('MIDI', 'Velocity'), ('Plate', 'Gate')) in added
assert (('Poppy', 'Out'), ('Sugar', 'Pitch')) in current
assert (('MIDI', 'Gate'), ('Salt', 'Control')) in current
print('Compatible pairs:', len(current), '->', len(relaxed))
assert all(src == ('MIDI', 'Gate') or dst == ('Plate', 'Gate') for src, dst in added)
print('Added from MIDI Gate:', sum(src == ('MIDI', 'Gate') for src, dst in added))
print('Added by input:', Counter(dst[1] for src, dst in added))


# Compare a receiver-only change with relabelling MIDI Gate as CV everywhere.
midi = ('MIDI', 'Gate')
ratio = {('Ratio', 'Input A'), ('Ratio', 'Input B')}
assert all(inputs[dst] == 6 for dst in ratio)
assert outputs['Ratio', 'Out'] == 2
before = pairs(lambda mask: mask, {**inputs, **dict.fromkeys(ratio, 2)})
assert current == before | {(midi, dst) for dst in ratio}
assert (('Ratio', 'Out'), ('Plate', 'Gate')) not in current
send_cv = {(src, dst) for src, dst in added if src == midi}
receive_cv = added - send_cv
assert all(dst == ('Plate', 'Gate') for src, dst in receive_cv)
assert (midi, ('Sift', 'Audio')) in send_cv
assert (midi, ('Plate', 'Audio')) not in relaxed
print('Before Ratio accepted Gate:', len(before), 'MIDI Gate as CV:', len(current | send_cv))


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
# Compare direct CV and Cutter Above 50% with an unconnected Ref.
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
assert (('Sugar', 'Raw'), ('Plate', 'Audio')) in universal - relaxed
assert (('Sugar', 'Raw'), ('Sift', 'Audio')) in current
assert (('Sift', 'Out'), ('Plate', 'Audio')) in current
# Pre-v6 reconstruction uses the Audio bit to distinguish Out from Raw.
assert not inputs['Sugar', 'FM'] & 1 and inputs['Sift', 'Audio'] & 1
print('All numeric ports:', len(universal), 'beyond CV/Gate:', len(extra))
print('Added by input mask:', Counter(inputs[dst] for src, dst in extra))
dual = {name for (name, port), mask in outputs.items() if port == 'Raw'}
print('Pre/Post Level:', sorted(dual))
assert (('Sugar', 'Out'), ('Sift', 'Audio')) in current
assert (('Sugar', 'Out'), ('Cinnamon', 'FM')) in current
assert (('Sift', 'Out'), ('Cinnamon', 'FM')) in current
assert (('Icing', 'Out'), ('Sift', 'Audio')) in current
assert (('Ratio', 'Out'), ('Plate', 'Audio')) in extra

assert len(dual) == 7
for name in dual:
    assert outputs[name, 'Raw'] == 2 and outputs[name, 'Out'] == 3
    assert ((name, 'Raw'), ('Plate', 'Audio')) not in current
    assert ((name, 'Raw'), ('Sift', 'Audio')) in current

# Compatibility by position alone would map a waveform control to table position.
def ports(name):
    return [port for owner, port in inputs if owner == name]


assert ports('Sugar') == ['Pitch', 'Contour', 'FM']
assert ports('Cinnamon') == ['Pitch', 'Position', 'FM']
