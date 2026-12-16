"""Exercise registration errors and compare Charlotte's generated menu with Recipe."""
from dataclasses import replace
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from recipe import AUDIO, Port, generators, rack_input, recipes, register, validate, racks, bind_rack
import dispatch


def reject(fn, *args):
    try:
        fn(*args)
    except AssertionError:
        return
    raise AssertionError(f'{fn.__name__} accepted invalid registration')


def invalid(item, **changes):
    catalog = recipes.copy()
    catalog[item.name] = replace(item, **changes)
    reject(validate, catalog.values())


reject(register, 'MissingStandalone')
reject(register, 'Sift')
# A generator source can ship without a Patisserie adapter.
sugar = recipes['Sugar']
validate([replace(sugar, pastry_id=0, pastry=None) if r is sugar else r for r in recipes.values()])
sift = recipes['Sift']
invalid(sift, generator=replace(sift.generator, cells=()))
invalid(sift, rack=None)
invalid(sift, rack=replace(sift.rack, id=2))
invalid(sift, rack=replace(sift.rack, slots=(1,)*7))
invalid(sift, generator=replace(sift.generator, cells=(1, 1, 4)))
invalid(sift, generator=replace(sift.generator, kind=rack_input.kind))
invalid(sift, pastry_id=4)
invalid(sift, pastry_id=1)
invalid(sift, pastry=replace(sift.pastry, inputs=(Port('Wrong', 8),)))
invalid(sift, pastry=replace(sift.pastry, inputs=(Port('Wrong', AUDIO, 14),)))
invalid(sift, pastry=replace(sift.pastry, inputs=sift.pastry.inputs*2))

from voice import layout, outputs
host = dict(outputs())['charlotte.jsfx']
for empty, occupied in [(True, False), (False, True), (False, False)]:
    menu = '|'.join(('#' if (empty and g.cells) or (occupied and g == rack_input) else '') + g.label
                    for g in generators)
    assert '"'+menu+'"' in host, menu
print('Recipe registration and generator menus OK')

# Check that one change to a standalone reaches the plan and the sample loop.
drive = recipes['Caramel']
source = replace(drive.product, latency=8, clear=320)
assert 'pdc_delay = 8;' in source.render() and '0, 320);' in source.render()
changed = bind_rack(replace(drive, product=source), drive.rack)
assert (changed.latency, changed.clear) == (8, 320)


def compile_with(item, rack):
    return dispatch.render([replace(r, rack=rack) if r == item else r for r in racks])


code = compile_with(drive, changed)
assert '(q[0]==15) && !q[1] ? n+=8;' in code
assert 'lag+=8;' in code and 'fresh ? memset(slot,0,320);' in code
assert '(q[0]==45) && !q[1] ? n+=16;' in code and 't==45 ? lag+=16;' in code
assert recipes['Twist'].rack.clear == 0
assert recipes['Madeleine'].rack.clear == 64 and recipes['Ganache'].rack.clear == 512
invalid(drive, rack=replace(changed, latency=17))
invalid(drive, rack=replace(changed, clear=513))
reject(bind_rack, replace(drive, product=replace(source, clear=0)), changed)
reject(bind_rack, recipes['Press'], replace(recipes['Press'].rack, key=''))
reject(compile_with, drive, replace(changed, processor='missing'))
print('Rack dispatch, standalone reset sizes, sidechains and latency OK')

from recipe import modules

invalid(sift, pastry=replace(sift.pastry, state=-1))
invalid(sift, generator=replace(sift.generator, state=1.5))
# Simulate a wider filter without changing any production registration.
wide = dict(modules)
wide[9] = replace(wide[9], state=5)
rows = [replace(g, state=9) if g.kind == 3 else g for g in generators]
pastry, stack = layout(wide, rows, 8)
assert pastry == dict(width=5, stride=60)
assert stack == dict(width=10, stamp=9, row=81, total=1701)
built = dict(outputs(wide, rows))
patch = built['patisserie.jsfx']
assert 'states=pf_reserve(60*(voices+1))' in patch and 'states+60*voices' in patch
assert 'b=row+5*(i-1)' in patch and 'row=states+5*(i-1)' in patch
assert 'memset(row,0,5)' in patch and 'memset(row,0,60)' in patch and patch.count('row+=60') == 2
host, lane = built['charlotte.jsfx'], built['stack.jsfx-inc']
assert 'lane_states=pf_reserve(1701)' in host and host.count('memset(lane_states,0,1701)') == 2
assert 'states+(id-1)*81' in lane and 'memset(b,0,81)' in lane
assert 'b=q[7]+10*voice' in lane and 'memset(b,0,9); b[9]=stamp' in lane
for module in range(21):
    for voice in range(8):
        start = module*stack['row']+1+voice*stack['width']
        assert start+stack['stamp'] < (module+1)*stack['row'] <= stack['total']
print('Wider module layout, per-voice resets and audition row OK')

import targets
from unittest.mock import patch as override

columns = targets.targets
assert [t.slider for t in columns] == [13,14,2,8,3,9,4,10,27,16]
assert [t.name for t in columns] == ['Cutoff','Resonance','A tune','B tune','A level',
                                      'B level','A pan','B pan','Noise','Volume']
for change in (dict(column=1), dict(slider=14), dict(name='bad|name'), dict(cell=2), dict(span=0)):
    reject(targets.validate, (replace(columns[0], **change), *columns[1:]))

# A changed pitch range reaches DSP and the displayed arc together.
wider = tuple(replace(t,span=24) if t.scale == 'pitch' else t for t in columns)
targets.validate(wider)
with override.object(targets, 'targets', wider):
    host = dict(outputs())['charlotte.jsfx']
    assert 'slider2+24*dest[2]' in host and 'slider8+24*dest[3]' in host
    assert 'v+=24*delta' in host
assert targets.host[3].default == 72 and targets.host[9].default == 44
assert targets.osc[1].default == 50 and targets.noise.default == 20
assert 'q[3]=50;' in targets.row_defaults()['Sugar']
print('Charlotte v7 targets, modulation arcs and neutral resets OK')
