"""Executable Notes design examples. No MIDI output or REAPER dependency."""
from collections import defaultdict, deque
from itertools import count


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
