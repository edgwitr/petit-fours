"""Charlotte's ten saved matrix columns and their generator controls."""
from dataclasses import dataclass, replace
import re

from recipe import read_dials


@dataclass(frozen=True)
class Target:
    column: int
    row: int  # Stable named generator ID. Zero is master output.
    cell: int
    slider: int
    name: str
    scale: str
    span: int = 0


# Column order is part of the RPP format, independent of panel order.
targets = (
    Target(0, 4, 1, 13, 'Cutoff', 'octaves', 4),
    Target(1, 4, 2, 14, 'Resonance', 'linear', 100),
    Target(2, 1, 2, 2, 'A tune', 'pitch', 12),
    Target(3, 2, 2, 8, 'B tune', 'pitch', 12),
    Target(4, 1, 3, 3, 'A level', 'percent'),
    Target(5, 2, 3, 9, 'B level', 'percent'),
    Target(6, 1, 4, 4, 'A pan', 'percent'),
    Target(7, 2, 4, 10, 'B pan', 'percent'),
    Target(8, 3, 1, 27, 'Noise', 'percent'),
    Target(9, 0, 0, 16, 'Volume', 'gain'),
)
host = read_dials('Charlotte')
by_cell = {(t.row, t.cell): t for t in targets}


def validate(items):
    assert [t.column for t in items] == list(range(10))
    for keys in ([t.name for t in items], [t.slider for t in items],
                 [(t.row, t.cell) for t in items]):
        assert len(set(keys)) == len(items)
    for t in items:
        assert t.name and not any(c in t.name for c in '|,"{}')
        dial = host[t.slider]
        assert t.scale in ('octaves', 'linear', 'pitch', 'percent', 'gain')
        assert (t.span > 0) == (t.scale in ('octaves', 'linear', 'pitch'))
        assert dial.log == (t.scale == 'octaves')
        if t.scale == 'percent':
            assert dial.hi == 100 and dial.lo in (-100, 0)
    # Named generator rows and output occupy fixed slots in Charlotte v7.
    assert [(t.row,t.cell) for t in items] == [
        (4,1), (4,2), (1,2), (2,2), (1,3), (2,3), (1,4), (2,4), (3,1), (0,0)]
    assert [t.scale for t in items] == ['octaves','linear','pitch','pitch'] + ['percent']*5 + ['gain']
    for cell in (2, 3, 4):
        a, b = [next(t for t in items if (t.row,t.cell) == (row,cell)) for row in (1,2)]
        assert b.column == a.column+1 and b.slider == a.slider+6
        assert (a.scale,a.span) == (b.scale,b.span)
        assert replace(host[b.slider], label='', default=0) == replace(host[a.slider], label='', default=0)


validate(targets)


def headers(code):
    # Keep all four host automation lists identical to the in-plugin menu.
    labels = ','.join(t.name for t in targets)
    code, count = re.subn(r'(?m)^(slider\d+:0<0,9,1\{)[^}]+(\}>-Route \d+ Target)$',
                          lambda m: m[1]+labels+m[2], code)
    assert count == 4
    return code


def modulation(t):
    dest, base = f'dest[{t.column}]', f'slider{t.slider}'
    if t.scale in ('octaves', 'linear'):
        key = read_dials('Sift')[t.cell].label.lower()
        value = f'pf_sift_{key}_mod({base},{dest})'
    elif t.scale == 'pitch':
        value = f'{base}+{t.span}*{dest}'
    elif t.scale == 'percent':
        d = host[t.slider]
        value = f'max({d.lo/100:g},min({d.hi/100:g},{base}*0.01+{dest}))'
    else:
        value = f'max(0,min(1,1+{dest}))'
    return f'{dest}={value};'


def knob(dial, address, x, y=160, target=None, helper=None):
    fmt = dial.display().replace('%+', '%')
    limits = f'{dial.lo:g},{dial.hi:g}'
    reset = f'{dial.default:g}'
    if helper:
        limits = f'{helper}_min(),{helper}_max()'
        reset = f'{helper}_init()'
    args = f'{address},{x},{y},"{dial.label}","{fmt}",{limits},{dial.step:g},{reset},{int(dial.log)}'
    if target is None:
        return f'ui_knob({args});'
    return f'charlotte_knob({args},{target});'


# New rows reset to a neutral oscillator, independent of the startup patch.
osc = [replace(host[i], label=label, default=reset, unit=unit)
       for i, label, reset, unit in [(2,'Tune',0,'st'), (3,'Level',50,'%'),
                                     (4,'Pan',0,''), (5,'Unison',1,''), (6,'Spread',9,'ct')]]
osc_defaults = [3] + [d.default for d in osc]
noise = replace(host[27], label='Level', unit='%', default=20)


def panels():
    named, extra = [], []
    for i, d in enumerate(osc[:3], 1):
        t = by_cell[1,i+1]
        named.append('        '+knob(d,f'base+{i}',273+107*i,target=f'id+{t.column-1}'))
        extra.append('        '+knob(d,f'base-{i}',273+107*i))
    yield 'osc', '\n'.join(['      id<=2 ? (', *named, '      ) : (', *extra, '      );',
        *['      '+knob(d,f'base+(id<=2 ? {i} : -{i})',273+107*i) for i,d in enumerate(osc[3:],4)]])
    t = by_cell[3,1]
    yield 'noise', ('      id==3 ? '+knob(noise,t.slider,410,target=t.column)[:-1]+
                    '\n            : '+knob(noise,'-q-1',410))
    lines = []
    for i,x in enumerate((480,610),1):
        t = by_cell[4,i]
        d = read_dials('Sift')[i]
        helper = 'pf_sift_'+d.label.lower()
        if i == 2:
            d = replace(d,label='Reso')
        lines.append('        '+knob(d,t.slider,x,target=t.column,helper=helper))
    yield 'sift', '\n'.join(lines)
    t = by_cell[0,0]
    yield 'output', '    '+knob(replace(host[t.slider],unit='dB'),t.slider,399,366,t.column)
    yield 'destinations', '\n'.join('    '+modulation(t) for t in targets)


def arcs():
    cutoff, reso, tune, other = targets[:4]
    volume = by_cell[0,0]
    percent = ' || '.join(f'target_id=={t.column}' for t in targets if t.scale == 'percent')
    yield 'arc', f'''  target_id=={cutoff.column} ? v=pf_sift_cutoff_mod(v,delta) :
  target_id=={reso.column} ? v=pf_sift_resonance_mod(v,delta) :
  target_id<={other.column} ? v+={tune.span}*delta :
  target_id=={volume.column} ? v+=20*log10(max(0.0001,min(1,1+delta))) :
  v+=100*delta;
  v=max(lo,min(hi,v));
  target_id=={cutoff.column} ? log(v/lo)/log(hi/lo) : (v-lo)/(hi-lo);'''
    yield 'live', f'''      {percent} ? actual*=100;
      target_id=={volume.column} ? actual=slider{volume.slider}+20*log10(max(0.0001,actual));'''


def defaults():
    # Named sliders and additional records use the same reset values.
    values = osc_defaults
    writes = [f'ui_write({addr},{value:g},1);' for addr,value in
              zip(['k','k+1','k+2','k+3','k+4','k+5'],values)]
    yield 'defaults', f'''      {" ".join(writes[:3])}
      {" ".join(writes[3:])}
    ) : id==3 ? ui_write({by_cell[3,1].slider},{noise.default:g},1) : id==4 ? (
      ui_write({by_cell[4,1].slider},pf_sift_cutoff_init(),1); ui_write({by_cell[4,2].slider},pf_sift_resonance_init(),1); ui_write(15,0,1);'''


def row_defaults():
    values = osc_defaults
    assignments = ' '.join(f'q[{i}]={v:g};' for i,v in enumerate(values,1) if v)
    return {'Sugar': '('+assignments+')', 'Flour': f'q[1]={noise.default:g}'}


def control_indices():
    return dict(tune=by_cell[1,2].column-1, level=by_cell[1,3].column-1,
                pan=by_cell[1,4].column-1, noise=by_cell[3,1].column,
                cutoff=by_cell[4,1].column, resonance=by_cell[4,2].column)
