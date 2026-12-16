"""Exercise registration errors and compare Charlotte's hand-written menu with Recipe."""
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

host = recipes['Charlotte'].text
for empty, occupied in [(True, False), (False, True), (False, False)]:
    menu = '|'.join(('#' if (empty and g.cells) or (occupied and g == rack_input) else '') + g.label
                    for g in generators)
    assert '"'+menu+'"' in host, menu
print('Recipe registration and generator menus OK')

# Check that one change to a standalone reaches the plan and the sample loop.
drive = recipes['Caramel']
source = drive.text.replace('pdc_delay = 16;', 'pdc_delay = 8;').replace('0, 384);', '0, 320);')
changed = bind_rack(replace(drive, text=source), drive.rack)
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
reject(bind_rack, replace(drive, text=source.replace('memset', 'missing')), changed)
reject(bind_rack, recipes['Press'], replace(recipes['Press'].rack, key=''))
reject(compile_with, drive, replace(changed, processor='missing'))
print('Rack dispatch, standalone reset sizes, sidechains and latency OK')
