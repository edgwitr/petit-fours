"""Recipe: read standalone JSFX first, then attach each supported host contract."""
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Optional
import re
import sys

sys.dont_write_bytecode = True
from fx import rack_rows

root = Path(__file__).resolve().parents[1] / "Effects"


@dataclass(frozen=True)
class Dial:
    label: str
    default: float
    lo: float
    hi: float
    step: float
    unit: str
    log: bool = False

    def normalized(self):
        assert self.lo <= self.default <= self.hi and self.hi > self.lo, self
        if self.log:
            assert self.lo > 0
            return f'log({self.default:g}/{self.lo:g})/log({self.hi:g}/{self.lo:g})'
        return f'{self.default-self.lo:g}/{self.hi-self.lo:g}'

    def value(self):
        if self.unit in ('bits','beats'):
            return f'{self.lo:g}+{self.step:g}*floor({(self.hi-self.lo)/self.step:g}*v+0.5)'
        if self.log:
            return f'{self.lo:g}*({self.hi:g}/{self.lo:g})^v'
        return f'{self.lo:g}+{self.hi-self.lo:g}*v'

    def display(self):
        digits={1:0,0.1:1,0.01:2,0.25:2}[self.step]
        sign='+' if self.lo < 0 < self.hi and self.label != 'Angle' else ''
        return f'%{sign}.{digits}f {self.unit.replace("%","%%")}'.rstrip()

# The host automation curve and rack drag curve are deliberately independent.
log_dials={('Sift',1),('Ripple',1),('Bonbon',1),('Press',3),('Press',4),('Twist',1)}
extras={'rate':Dial('Rate',1,0.05,20,0.01,'Hz',True),
        'mix':Dial('Mix',100,0,100,1,'%')}
slider=re.compile(r'^slider(\d+):([-\d.]+)<([-\d.]+),([-\d.]+),([\d.]+)(:log)?>-([^()\n]+?)(?: \(([^)]+)\))?$',re.M)

def read_dials(name):
    text=recipes[name].text
    result={}
    for idx,default,lo,hi,step,log,label,unit in slider.findall(text):
        idx=int(idx)
        label={'Stereo phase':'Phase'}.get(label,label)
        unit=unit or {'Ratio':': 1','Gain':'%','Bits':'bits'}.get(label,'')
        result[idx]=Dial(label,*map(float,(default,lo,hi,step)),unit,bool(log) or (name,idx) in log_dials)
    return result

AUDIO, CV, GATE = 1, 2, 4


@dataclass(frozen=True)
class Port:
    name: str
    mask: int
    source: int = 0


@dataclass(frozen=True)
class Choice:
    labels: tuple
    default: int = 0


@dataclass(frozen=True)
class Module:
    role: str
    output: int  # Primary output, also the default Bowl send.
    inputs: tuple
    params: dict  # Saved cell ID -> dial or choice.
    extra_outputs: tuple = ()
    name: str = ""
    state: int = 0
    processor: str = ""


def read_choice(name, index):
    text = recipes[name].text
    spec = re.search(f'^slider{index}' + r':(\d+)<0,(\d+),1[{]([^}]+)[}]>', text, re.M)
    assert spec, (name, index)
    labels = tuple(spec[3].split(','))
    assert len(labels) == int(spec[2])+1 and int(spec[1]) < len(labels)
    return Choice(labels, int(spec[1]))


@dataclass(frozen=True)
class Rack:
    id: int
    title: str
    slots: tuple = ()
    mode: int = 0
    # FX generated from fx.py already supply normalized controls and format IDs.
    fields: tuple = ()
    processor: str = ''  # Defaults to the product's own adapter.
    shared_state: bool = False  # Reuse standalone initialization for the private slot.
    # Derived by bind_rack from the standalone, never specified in register().
    clear: int = 0
    latency: int = 0
    key: str = ''  # External sidechain: mode-selected peak or audio.
    ir: bool = False


@dataclass(frozen=True)
class Generator:
    kind: int
    label: str
    cells: tuple = ()  # Audio processors need an upstream signal.
    state: int = 0


@dataclass(frozen=True)
class Recipe:
    order: int
    name: str
    caption: str
    shortcut: str
    role: str
    controls: Optional[int]
    inputs: dict
    outputs: dict
    text: str
    rack: Optional[Rack] = None
    generator: Optional[Generator] = None
    pastry_id: int = 0
    pastry: Optional[Module] = None


def definition(path):
    text = path.read_text()
    lines = text.splitlines()
    name = lines[0].split(" - ")[1]
    spec, caption = lines[1].split(" | ")
    _, marker, order, key, role, *ports = spec.split()
    assert marker == "Studio" and name.lower() == path.stem, path
    assert role in ("instrument", "layer", "source", "fx", "bus", "sample", "rack", "meter")
    assert len(key) == 1 and '"' not in key + caption
    sliders = {}
    for line in lines:
        m = re.match(r"slider(\d+):.*>-(\w+)", line)
        if m:
            sliders.setdefault(m[2].lower(), []).append(int(m[1])-1)
    links = {}
    for prefix, field in (("", "input"), ("+", "out")):
        pairs = {}
        for port in ports:
            if port.startswith("+") != bool(prefix):
                continue
            label = port.lstrip("+")
            indices = sliders[label.lower()]
            # A repeated label can be disambiguated by its complete slider name.
            if len(indices) > 1:
                indices = [i for i in indices if any(
                    line.startswith(f"slider{i+1}:") and line.lower().endswith(">-"+label.lower())
                    for line in lines)]
            assert len(indices) == 1, (path, port)
            assert label not in pairs, (path, label)
            pairs[label] = indices[0]
        links[field] = pairs
    controls = sliders["theme"][0] if role not in ("instrument", "rack") else None
    return Recipe(int(order), name, caption, key, role, controls, links["input"], links["out"], text)


def discover(directory):
    result = {}
    orders, keys = set(), set()
    for path in sorted(directory.glob("*.jsfx")):
        if path.name.endswith("-check.jsfx"):
            continue
        item = definition(path)
        assert item.name not in result and item.order not in orders, path
        assert item.shortcut not in keys, (path, item.shortcut)
        orders.add(item.order)
        keys.add(item.shortcut)
        result[item.name] = item
    return result


recipes = discover(root)


def bind_rack(item, rack):
    """Read fixed latency and opt-in private slot initialization from the standalone."""
    source = re.sub(r'//[^\n]*|/\*.*?\*/', '', item.text, flags=re.S)
    init = source.split('@init', 1)[1].split('@', 1)[0]
    delays = re.findall(r'\bpdc_delay\s*=\s*([^;]+);', source)
    assert len(delays) <= 1, item.name
    latency = int(delays[0]) if delays else 0
    clear = 0
    if rack.shared_state:
        resets = re.findall(r'memset\(0,\s*0,\s*(\d+)\);', init)
        assert len(resets) == 1, f'{item.name}: ambiguous standalone state'
        clear = int(resets[0])
        assert clear > 0, item.name
    assert ('in_pin:Key L' in source) == ('in_pin:Key R' in source) == bool(rack.key), item.name
    return replace(rack, clear=clear, latency=latency)


def register(name, *, rack=None, generator=None, pastry_id=0, pastry=None):
    assert name in recipes, f"Build standalone {name} before registration"
    item = recipes[name]
    assert not (item.rack or item.generator or item.pastry), f"Duplicate registration: {name}"
    assert rack or generator or pastry, name
    if rack:
        rack = bind_rack(item, rack)
    recipes[name] = replace(item, rack=rack, generator=generator, pastry_id=pastry_id,
                            pastry=replace(pastry, name=name) if pastry else None)


# Read compatible dials from the same slider declarations as Assort.
# The voice oscillator starts at 5 Hz. Its audio level is linear, not dB.
pearl = read_dials('Pearl')
whisk = read_dials('Whisk')
cutter = read_dials('Cutter')
sift = read_dials('Sift')
cinnamon = read_dials('Cinnamon')
pitch = Port('Pitch', CV)
audio = Port('Audio', AUDIO)
tonal = {
    4: Dial('Level', 75, 0, 100, 1, '%'),
    6: cinnamon[2],
    7: Choice(('Note', 'Free', 'Sync', 'Absolute')),
    8: replace(read_dials('Sugar')[2], default=5),
    9: Dial('Beats', 1, 0.125, 8, 0.125, '', True),
    10: Dial('Pitch', 0.5, 0, 24, 0.01, 'st'),
}


def pattern(name, role, song):
    return Module(role, CV, (), {
        5: Choice(('Note', 'Song'), song),
        6: replace(read_dials(name)[1], unit='beats'),
    }, state=2, processor='clock')


# One entry per hosted product. IDs belong to the saved host format, never
# to the order of the files or Studio shortcuts. Keep menu order independent.
register('Sugar', generator=Generator(1, 'Oscillator', state=3),
    pastry_id=1,
    pastry=Module('OSC', AUDIO | CV, (pitch, Port('Contour', CV)), {
        **tonal, 5: Choice(('Sine', 'Tri', 'Saw', 'Pulse')),
        11: Dial('Contour', 0, -24, 24, 0.01, 'st'),
    }, state=1, processor='tonal'))
register('Yeast', pastry_id=2,
    pastry=Module('ADSR', CV, (Port('Gate', GATE | CV, 14),), {
        5: Dial('Attack', 4, 1, 2000, 1, 'ms', True),
        6: Dial('Decay', 120, 1, 3000, 1, 'ms', True),
        7: Dial('Sustain', 100, 0, 100, 1, '%'),
        8: Dial('Release', 85, 1, 4000, 1, 'ms', True),
    }, state=3))
register('Salt', rack=Rack(8, 'VCA', (1,)),
    pastry_id=3,
    pastry=Module('VCA', AUDIO, (audio, Port('Control', CV | GATE, 14)), {
        4: replace(read_dials('Salt')[1], label='Level', step=1, unit='%'),
    }))
register('Flour', generator=Generator(2, 'Noise'),
    pastry_id=7,
    pastry=Module('Noise', AUDIO | CV, (), {
        4: replace(tonal[4], default=20),
        5: Choice(('Soft', 'White', 'Air'), 2),
        6: read_dials('Flour')[2],
    }, state=2))
register('Cinnamon', pastry_id=8,
    pastry=Module('Wavetable', AUDIO | CV, (pitch, Port('Position', CV)), {
        **tonal, 5: cinnamon[1], 11: Dial('Scan', 50, -100, 100, 1, '%'),
    }, state=1, processor='tonal'))
register('Sift', rack=Rack(1, 'Filter', (1, 2, 3), mode=4),
    generator=Generator(3, 'Sift', (1, 2, 4), state=4),
    pastry_id=9,
    pastry=Module('Filter', AUDIO, (audio, Port('Cutoff', CV)), {
        4: sift[3], 5: Choice(('Low pass', 'Band pass', 'High pass')),
        6: sift[1], 7: replace(sift[2], label='Reso'),
        8: Dial('Depth', 2, -4, 4, 0.01, 'oct'),
    }, state=2))
register('Ratio', pastry_id=10,
    pastry=Module('Math', CV, (Port('Input A', CV), Port('Input B', CV)), {
        5: Choice(('A x B', 'A + B', 'A - B', 'Min', 'Max', 'Mean')),
        6: Dial('Amount A', 100, -100, 100, 0.1, '%'),
        7: Dial('Amount B', 100, -100, 100, 0.1, '%'),
    }))
register('Wafer', pastry_id=11,
    pastry=pattern('Wafer', 'Step', 1))
register('Icing', pastry_id=12,
    pastry=pattern('Icing', 'Draw LFO', 0))
register('Fold', pastry_id=13,
    pastry=Module('Crossfade', AUDIO, (
        Port('Audio A', AUDIO), Port('Audio B', AUDIO), Port('Blend', CV)), {
        4: replace(read_dials('Fold')[1], unit='%'),
        5: Dial('Depth', 50, -100, 100, 0.1, '%'),
    }))
register('Pearl', pastry_id=14,
    pastry=Module('Quantizer', CV, (Port('CV', CV),), {
        5: read_choice('Pearl', 4),
        6: read_choice('Pearl', 5),
        7: pearl[2],
        8: pearl[3],
    }, state=3))
register('Whisk', pastry_id=15,
    pastry=Module('Clock', CV | GATE, (), {
        5: Choice(('Note', 'Song'), 1),
        6: whisk[1],
        7: whisk[2],
    }, state=2, processor='clock'))
register('Cutter', pastry_id=16,
    pastry=Module('Comparator', CV | GATE, (
        Port('Signal', CV | GATE), Port('Ref', CV | GATE)), {
        5: read_choice('Cutter', 4),
        6: cutter[3],
    }))
register('Sprinkle', pastry_id=17,
    pastry=Module('S&H', CV, (
        Port('Input', CV | GATE), Port('Clock', CV | GATE)), {
        5: Choice(('Random', 'Hold'), 1),
    }, state=3))
register('Ripple', rack=Rack(2, 'Chorus', (1, 2, 3)))
register('Swirl', rack=Rack(3, 'Rotate', (1, None, 2)))
register('Bonbon', rack=Rack(4, 'Ring', (1, None, 2)))
register('Turntable', rack=Rack(5, 'Pan', ('rate', 1, 'mix', 2, 3, 4)))
register('Pinch', rack=Rack(6, 'Trim', (1, None, 'mix')))
register('Coulis', rack=Rack(7, 'EQ', (1, 2, 3), mode=4), generator=Generator(5, 'Coulis', (1, 2, 3), state=4))
register('Crumb', rack=Rack(9, 'Crusher', (1, 2, 3)))
register('Press', rack=Rack(10, 'Compressor', (1, 2, 6, 3, 4, 5), mode=7, key='peak'))
register('Twist', rack=Rack(11, 'Phaser', (1, 2, 4, 3)))
register('Spatula', rack=Rack(12, 'Stereo', (1, 2)))
register('Popcorn', rack=Rack(13, 'Sync delay', (2, 3, 5, 4), mode=1))
register('Mousse', rack=Rack(14, 'Reverb', (1, 2, 4, 3)))
register('Caramel', rack=Rack(15, 'Drive', (1, 3, 4, 5), mode=2, shared_state=True))
register('Shell', rack=Rack(16, 'Gate', (1, 2, 3, 4, 5, 6), mode=7))
register('Crown', rack=Rack(17, 'Limiter', (1, 2, 3), processor='limit'))
register('Shard', rack=Rack(18, 'Clipper', (1, 2, 3), processor='limit'))
register('Flan', rack=Rack(19, 'Flanger', (1, 2, 3, 4), processor='motion', shared_state=True))
register('Jelly', rack=Rack(20, 'Vibrato', (1, 2, 3), processor='motion', shared_state=True))
register('Honeycomb', rack=Rack(21, 'Comb', (1, 2, 3), processor='motion', shared_state=True))
register('Palmier', rack=Rack(22, 'Wavefolder', (1, 2, 3, 4), processor='motion', shared_state=True))
register('Cassata', rack=Rack(23, 'Wow + Flutter', (1, 2, 3, 4), processor='motion', shared_state=True))
register('Toffee', rack=Rack(24, 'Tape', (1, 2, 3, 4), processor='motion', shared_state=True))
register('Strudel', rack=Rack(25, 'Crossover', (1, 2, 3), processor='bands', shared_state=True))
register('Nougat', rack=Rack(26, 'Two-band comp', (1, 2, 3, 4, 5), processor='bands', shared_state=True))
register('Quince', rack=Rack(27, 'Dynamic EQ', (1, 2, 3, 4), processor='bands', shared_state=True))
register('Sherbet', rack=Rack(28, 'De-esser', (1, 2, 3), processor='bands', shared_state=True))
register('Brittle', rack=Rack(29, 'Transient', (1, 2, 3), processor='bands', shared_state=True))
register('Domino', rack=Rack(30, 'M/S matrix', (1, 2), processor='bands', shared_state=True))
register('Fondant', rack=Rack(31, 'Mono bass', (1, 2), processor='bands', shared_state=True))
register('Taffy', rack=Rack(32, 'Stereo delay', (1, 2), processor='bands', shared_state=True))

for index, (name, title, fields) in enumerate(rack_rows(), 33):
    register(name, rack=Rack(index, title, fields=tuple(fields), processor='mapped',
        shared_state=True,
        key='audio' if name == 'Chantilly' else '', ir=name == 'Ganache'))

# These are wiring endpoints, not standalone products.
rack_input = Generator(4, 'Rack input')
fixed = {
    4: Module('Mixer', AUDIO, (), {}, name='Bowl'),
    5: Module('Keyboard', GATE, (), {}, (Port('Pitch', CV), Port('Velocity', CV)), name='MIDI'),
    6: Module('Output', 0, (audio,), {}, name='Plate'),
}


def validate(items):
    seen = set()
    names = {m.name for m in fixed.values()}
    for item in items:
        r, g, m = item.rack, item.generator, item.pastry
        assert bool(r) == (item.role == 'fx'), f"Missing or incompatible stereo rack: {item.name}"
        if r:
            assert isinstance(r.clear, int) and 0 <= r.clear <= 512, item.name
            # 24 serial slots must fit the 400-sample alignment ring.
            assert isinstance(r.latency, int) and 0 <= r.latency * 24 < 400, item.name
            assert r.key in ('', 'peak', 'audio'), item.name
            assert r.key != 'peak' or r.mode, item.name
            assert bool(r.fields) == (r.processor == 'mapped'), item.name
            assert r.id > 0 and bool(r.fields) != bool(r.slots), item.name
            assert 1 <= len(r.fields or r.slots) <= 6, item.name
        if g:
            assert g.kind > 0 and type(g.state) is int and g.state >= 0, item.name
        if g and not g.cells:
            assert item.role in ('source', 'layer', 'sample'), item.name
            if m:
                assert m.output & AUDIO and not any(p.mask & AUDIO for p in m.inputs), item.name
        if g and g.cells:
            assert len(g.cells) == len(read_dials(item.name)), item.name
            assert r and len(set(g.cells)) == len(g.cells) and all(1 <= i <= 6 for i in g.cells), item.name
        assert bool(m) == bool(item.pastry_id), item.name
        if m:
            assert type(m.state) is int and m.state >= 0, item.name
            assert m.name == item.name and m.name not in names, item.name
            names.add(m.name)
            assert item.pastry_id > 0 and item.pastry_id not in fixed, item.name
            assert 0 < m.output <= AUDIO | CV | GATE, item.name
            assert len({p.name for p in m.inputs}) == len(m.inputs), item.name
            for port in m.inputs + m.extra_outputs:
                assert 0 < port.mask <= AUDIO | CV | GATE, (item.name, port)
                if port.source:
                    assert port.source == 14 and port.mask & fixed[5].output
        for host, number in [('rack', r and r.id), ('generator', g and g.kind), ('pastry', item.pastry_id)]:
            if number:
                assert (host, number) not in seen, (host, number, item.name)
                seen.add((host, number))
    assert ('generator', rack_input.kind) not in seen
    for host in ('rack', 'generator'):
        ids = sorted(i for h, i in seen if h == host)
        if host == 'generator':
            ids = sorted(ids + [rack_input.kind])
        assert ids == list(range(1, len(ids)+1)), (host, ids)


validate(recipes.values())
racks = sorted((r for r in recipes.values() if r.rack), key=lambda r: r.rack.id)
generators = sorted([r.generator for r in recipes.values() if r.generator] + [rack_input],
                    key=lambda g: g.kind)
modules = {r.pastry_id: r.pastry for r in sorted(recipes.values(), key=lambda r: r.pastry_id) if r.pastry}
