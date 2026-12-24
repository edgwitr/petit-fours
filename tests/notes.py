"""Executable Notes design examples. No MIDI output or REAPER dependency."""
from collections import defaultdict, deque
from itertools import count, permutations


class Notes:
    """Keyboard -> interval expansion -> bounded voice IDs, in sample order."""
    def __init__(self, capacity=8):
        self.capacity = capacity
        self.ids = count(1)
        self.pressed = defaultdict(deque)
        self.children = {}
        self.active = {}
        self.last = -1

    def event(self, at, channel, key, velocity, intervals=(0,)):
        assert at >= self.last
        self.last = at
        queue = self.pressed[channel, key]
        if velocity:
            parent = next(self.ids)
            queue.append(parent)
            children = self.children[parent] = []
            for offset in intervals:
                pitch = key + offset
                if 0 <= pitch <= 127:
                    children.append((next(self.ids), channel, pitch))
        elif queue:
            children = self.children.pop(queue.popleft())
        else:
            return []
        result = []
        for uid, ch, pitch in children:
            if velocity:
                if len(self.active) == self.capacity:
                    del self.active[next(iter(self.active))]
                self.active[uid] = ch, pitch
            elif self.active.pop(uid, None) is None:
                continue
            result.append((at, uid, ch, pitch, velocity))
        return result


# Two parent keys share a child pitch. Release the newer parent first.
n = Notes()
a = n.event(0, 1, 60, 83, (0, 4, 7))
b = n.event(0, 1, 64, 87)
assert [(at, ch, key, v) for at, _, ch, key, v in a] == [
    (0, 1, 60, 83), (0, 1, 64, 83), (0, 1, 67, 83)]
assert n.event(1, 1, 64, 0) == [(1, b[0][1], 1, 64, 0)]
assert a[1][1] in n.active
assert n.event(2, 1, 60, 0) == [(2, uid, ch, key, 0) for _, uid, ch, key, _ in a]
assert not n.active

# A rejected press must still consume its own release. Keep channels apart.
assert not n.event(3, 0, 126, 91, ())
x, = n.event(3, 0, 126, 92, (0, 4))
y, = n.event(3, 1, 126, 93)
assert not n.event(4, 0, 126, 0)
assert n.event(4, 1, 126, 0)[0][1] == y[1]
assert n.event(4, 0, 126, 0)[0][1] == x[1]
assert not n.active and not n.children

# The ninth press steals the first slot. Its old release cannot stop the new voice.
n = Notes()
for i in range(9):
    n.event(i, 15, 0, 100)
assert not n.event(9, 15, 0, 0) and len(n.active) == 8
for i in range(8):
    assert len(n.event(10+i, 15, 0, 0)) == 1
assert not n.active and not n.children
print('Notes model OK: shared pitch, reverse release, filtering, channels, FIFO, stealing')


def compare(keys, releases):
    """Project identical transformed events onto MIDI 1 and MIDI with a private ID.

    Stay below voice capacity so the only difference is how Off finds its On.
    Velocity identifies the parent for the observer, never for the receiver.
    """
    notes = Notes()
    fifo = defaultdict(deque)
    tagged = {}
    for i, (ch, key, offsets) in enumerate(keys):
        for _, uid, out_ch, pitch, vel in notes.event(0, ch, key, 81+i, offsets):
            fifo[out_ch, pitch].append(vel)
            tagged[uid] = vel
    assert len(tagged) <= 8
    same = True
    for t, index in enumerate(releases, 1):
        ch, key, _ = keys[index]
        for _, uid, out_ch, pitch, _ in notes.event(t, ch, key, 0):
            actual = fifo[out_ch, pitch].popleft()
            expected = tagged.pop(uid)
            assert expected == 81+index
            same &= actual == expected
    assert not tagged and not any(fifo.values())
    return same

# Three sources. All permutations of release order.
cases = [
    ('direct', [(0, 60, (0,)), (0, 64, (0,)), (0, 67, (0,))], 6),
    ('distinct channels', [(ch, 64, (0,)) for ch in range(3)], 6),
    ('one shared pitch', [(0, 60, (0, 4, 7)), (0, 64, (0,)), (0, 69, (0,))], 3),
    ('three to one', [(0, 63, (1,)), (0, 64, (0,)), (0, 65, (-1,))], 1),
]
for name, keys, expected in cases:
    matches = sum(compare(keys, order) for order in permutations(range(3)))
    assert matches == expected, name
    print(f'{name}: FIFO matched the parent in {matches}/6 orders, no pending presses')
