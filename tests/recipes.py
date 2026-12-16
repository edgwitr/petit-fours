"""Exercise registration errors and compare Charlotte's hand-written menu with Recipe."""
from dataclasses import replace
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from recipe import AUDIO, Port, generators, rack_input, recipes, register, validate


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
