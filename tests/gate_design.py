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


def pairs(convert):
    return {(src, dst) for src, out in outputs.items() for dst, accept in inputs.items()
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

# If a receiver sees only final state, Off and On in one sample lose the edge.
assert edges([1, 1], 0, 0) == 1
for name, values, expected in [('near zero', [0, 0.001, 0, 0.001], (2, 0, 0)),
                     ('quiet pulse', [0, 0.25, 0], (1, 0, 0)),
                     ('around 0.5', [0, 0.51, 0.49, 0.51], (1, 2, 1))]:
    actual = (edges(values, 0, 0), edges([int(v >= 0.5) for v in values], 0, 0),
              edges(values, 0.5, 0.1))
    assert actual == expected
    print(name, 'rises (>0, >=0.5, hysteresis):', actual)
