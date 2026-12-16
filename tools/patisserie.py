"""Generate Patisserie's patch metadata and controls. IDs are saved, not menu positions."""
from dataclasses import dataclass, replace
import sys
import re

sys.dont_write_bytecode = True
from rack import Dial, read_dials, root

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
    name: str
    role: str
    output: int  # Primary output, also the default Bowl send.
    inputs: tuple
    params: dict  # Saved cell ID -> dial or choice.
    extra_outputs: tuple = ()


def read_choice(name, index):
    text = (root / (name.lower()+'.jsfx')).read_text()
    spec = re.search(f'^slider{index}' + r':(\d+)<0,(\d+),1[{]([^}]+)[}]>', text, re.M)
    assert spec, (name, index)
    labels = tuple(spec[3].split(','))
    assert len(labels) == int(spec[2])+1
    return Choice(labels, int(spec[1]))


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
    return Module(name, role, CV, (), {
        5: Choice(('Note', 'Song'), song),
        6: replace(read_dials(name)[1], unit='beats'),
    })


modules = {
    1: Module('Sugar', 'OSC', AUDIO | CV, (pitch, Port('Contour', CV)), {
        **tonal, 5: Choice(('Sine', 'Tri', 'Saw', 'Pulse')),
        11: Dial('Contour', 0, -24, 24, 0.01, 'st'),
    }),
    # Per-voice ADSR times and defaults differ from standalone Yeast.
    2: Module('Yeast', 'ADSR', CV, (Port('Gate', GATE | CV, 14),), {
        5: Dial('Attack', 4, 1, 2000, 1, 'ms', True),
        6: Dial('Decay', 120, 1, 3000, 1, 'ms', True),
        7: Dial('Sustain', 100, 0, 100, 1, '%'),
        8: Dial('Release', 85, 1, 4000, 1, 'ms', True),
    }),
    3: Module('Salt', 'VCA', AUDIO, (audio, Port('Control', CV | GATE, 14)), {
        4: replace(read_dials('Salt')[1], label='Level', step=1, unit='%'),
    }),
    7: Module('Flour', 'Noise', AUDIO | CV, (), {
        4: replace(tonal[4], default=20),
        5: Choice(('Soft', 'White', 'Air'), 2),
        6: read_dials('Flour')[2],
    }),
    8: Module('Cinnamon', 'Wavetable', AUDIO | CV, (pitch, Port('Position', CV)), {
        **tonal, 5: cinnamon[1], 11: Dial('Scan', 50, -100, 100, 1, '%'),
    }),
    9: Module('Sift', 'Filter', AUDIO, (audio, Port('Cutoff', CV)), {
        4: sift[3], 5: Choice(('Low pass', 'Band pass', 'High pass')),
        6: sift[1], 7: replace(sift[2], label='Reso'),
        8: Dial('Depth', 2, -4, 4, 0.01, 'oct'),
    }),
    10: Module('Ratio', 'Math', CV, (Port('Input A', CV), Port('Input B', CV)), {
        5: Choice(('A x B', 'A + B', 'A - B', 'Min', 'Max', 'Mean')),
        6: Dial('Amount A', 100, -100, 100, 0.1, '%'),
        7: Dial('Amount B', 100, -100, 100, 0.1, '%'),
    }),
    11: pattern('Wafer', 'Step', 1),
    12: pattern('Icing', 'Draw LFO', 0),
    13: Module('Fold', 'Crossfade', AUDIO, (
        Port('Audio A', AUDIO), Port('Audio B', AUDIO), Port('Blend', CV)), {
        4: replace(read_dials('Fold')[1], unit='%'),
        5: Dial('Depth', 50, -100, 100, 0.1, '%'),
    }),
    14: Module('Pearl', 'Quantizer', CV, (Port('CV', CV),), {
        5: read_choice('Pearl', 4),
        6: read_choice('Pearl', 5),
        7: pearl[2],
        8: pearl[3],
    }),
    15: Module('Whisk', 'Clock', CV | GATE, (), {
        5: Choice(('Note', 'Song'), 1),
        6: whisk[1],
        7: whisk[2],
    }),
    16: Module('Cutter', 'Comparator', CV | GATE, (
        Port('Signal', CV | GATE), Port('Ref', CV | GATE)), {
        5: read_choice('Cutter', 4),
        6: cutter[3],
    }),
    17: Module('Sprinkle', 'S&H', CV, (
        Port('Input', CV | GATE), Port('Clock', CV | GATE)), {
        5: Choice(('Random', 'Hold'), 1),
    }),
}
# Bowl sends use the dedicated send bit, outside the ordinary input ports.
fixed = {
    4: Module('Bowl', 'Mixer', AUDIO, (), {}),
    5: Module('MIDI', 'Keyboard', GATE, (), {}, (Port('Pitch', CV), Port('Velocity', CV))),
    6: Module('Plate', 'Output', 0, (audio,), {}),
}
nodes = {**fixed, **modules}


def bounds(control):
    if isinstance(control, Choice):
        return 0, len(control.labels)-1
    return control.lo, control.hi


def render():
    assert not fixed.keys() & modules.keys()
    assert len({m.name for m in nodes.values()}) == len(nodes)
    for m in nodes.values():
        assert len({p.name for p in m.inputs}) == len(m.inputs)
        for port in m.inputs:
            assert 0 < port.mask <= AUDIO | CV | GATE
            if port.source:
                assert port.source == 14 and port.mask & fixed[5].output
    for m in modules.values():
        assert (root/(m.name.lower()+'.jsfx')).is_file(), f"Build standalone {m.name} before registration"
    lines = ['// Generated by tools/patisserie.py. Edit the definitions there.', '@init']

    def lookup(signature, pairs, fallback='0'):
        lines.append(f'function {signature} (')
        lines.extend(f'  {cond} ? {value} :' for cond, value in pairs)
        lines.extend([f'  {fallback};', ');'])

    lines.append(f'function pastry_menu_size() ({len(modules)};);')
    lookup('pastry_menu_kind(j)', [(f'j=={j}', k) for j,k in enumerate(modules)])
    lookup('pastry_module(k)', [(f'k=={k}', 1) for k in modules])
    lookup('module_name(k)', [(f'k=={k}', f'"{m.name}"') for k,m in nodes.items()], '""')
    lookup('module_role(k)', [(f'k=={k}', f'" / {m.role}"') for k,m in nodes.items() if m.role], '""')
    lines.append(f'function pastry_max_inputs() ({max(len(m.inputs) for m in nodes.values())};);')
    lines.append(f'function pastry_max_outputs() ({1+max(len(m.extra_outputs) for m in nodes.values())};);')
    outputs = [(f'k=={k} && p=={i}',port) for k,m in nodes.items() if m.output
               for i,port in enumerate((Port('Gate' if m.output==GATE else 'Out',m.output),*m.extra_outputs),1)]
    lookup('pastry_outputs(k)', [(f'k=={k}', 1+len(m.extra_outputs)) for k,m in nodes.items() if m.output])
    lookup('pastry_output_mask(k,p)', [(test,port.mask) for test,port in outputs])
    lookup('pastry_output_name(k,p)', [(test,f'"{port.name}"') for test,port in outputs], '""')
    lines.append('function pastry_cap(k) (pastry_output_mask(k,1););')
    lookup('pastry_inputs(k)', [(f'k=={k}', len(m.inputs)) for k,m in nodes.items() if m.inputs])
    ports = [(f'k=={k} && p=={i}', port) for k,m in nodes.items()
             for i,port in enumerate(m.inputs, 1)]
    lookup('pastry_accept(k,p)', [(test, port.mask) for test,port in ports])
    lookup('pastry_input_name(k,p)', [(test, f'"{port.name}"') for test,port in ports], '""')

    defaults, checks, knobs, labels = [], [], [], []
    for k,m in modules.items():
        assert all(4<=i<=11 for i in m.params), m
        init = {i:p.source for i,p in enumerate(m.inputs,1) if p.source}
        assert all(i<=2 for i in init), "Only the first two inputs have automatic connections"
        # Preserve the unused level cell of control-only records in v1.
        init[4] = 75
        tests = []
        for i,c in sorted(m.params.items()):
            lo,hi = bounds(c)
            assert lo<=c.default<=hi and hi>lo, c
            init[i] = c.default
            cond = f'k=={k} && cell=={i}'
            # REAPER serializes 0.01 Hz as a single-precision float.
            lower = '0.00999' if lo==0.01 else f'{lo:g}'
            tests.append(f'r[{i}]>={lower} && r[{i}]<={hi:g}')
            if isinstance(c, Choice):
                tests.append(f'floor(r[{i}])==r[{i}]')
                labels.extend((f'{cond} && v=={j}', f'"{label}"') for j,label in enumerate(c.labels))
            else:
                assert c.step>0 and (not c.log or lo>0), c
                fmt = '%.3f' if c.step==0.125 else c.display()
                if c.label in ('Tune','Contour'):
                    fmt = fmt.replace('%+', '%')
                knobs.append((cond, f'ui_knob(-r-cell,x,y,"{c.label}","{fmt}",'
                              f'{lo:g},{hi:g},{c.step:g},{c.default:g},{int(c.log)})'))
        defaults.append((f'k=={k}', '(' + ' '.join(f'r[{i}]={v:g};' for i,v in init.items()) + ')'))
        checks.append((f'k=={k}', '(' + ' &&\n    '.join(tests) + ')'))
    lookup('pastry_defaults(k,r)', defaults)
    lookup('pastry_params_valid(k,r)', checks)
    lookup('pastry_choice(k,cell,v)', labels, '""')
    lookup('pastry_knob(k,r,cell,x,y)', knobs)
    return '\n'.join(lines)+'\n'


if __name__=='__main__':
    path = root/'patisserie-catalog.jsfx-inc'
    code = render()
    if '--check' in sys.argv:
        assert path.read_text()==code, 'Run python3 tools/patisserie.py'
    else:
        path.write_text(code)
