"""Generate the two voice loops from Recipe. No runtime registry lookup."""
from pathlib import Path
from textwrap import indent
import re
import sys

sys.dont_write_bytecode = True
import targets
from recipe import generators, modules, rack_input, recipes, root

tools = Path(__file__).resolve().parent


def layout(pastries, rows, voices):
    # Patisserie: one row per voice, 12 stable object IDs, plus audition/Auto.
    width = max(m.state for m in pastries.values())
    assert width > 0
    pastry = dict(width=width, stride=12*width)
    # Charlotte: one generation counter per ID and one note stamp per voice.
    # Retain the existing eight-cell minimum even when a patch uses only noise.
    width = max(8, 1+max(g.state for g in rows))
    row = 1+voices*width
    assert voices > 0
    return pastry, dict(width=width, stamp=width-1, row=row, total=21*row)


def sections(file):
    parts = re.split(r'^// @(\w+) (\w+)\n', (tools/file).read_text(), flags=re.M)
    result = dict(voice={}, defaults={}, prepare={})
    for phase, name, code in zip(parts[1::3], parts[2::3], parts[3::3]):
        assert name not in result[phase] and code.strip(), (phase, name)
        result[phase][name] = code.strip()
    return result


def cases(bodies, conditions, ids, padding):
    assert bodies.keys() == conditions.keys(), bodies.keys() ^ conditions.keys()
    branches = []
    for name, body in bodies.items():
        body = body.format_map(ids)
        test = conditions[name]
        if not test:
            assert name == 'Salt' and name == list(bodies)[-1]
        prefix = test+' ? ' if test else ''
        if name == 'RackInput':
            branches.append(prefix+'('+body+')')
        else:
            branches.append(prefix+'(\n'+indent(body,'  ')+'\n)')
    return indent(' : '.join(branches)+';', ' '*padding)


def insert(code, marker, block):
    assert code.count(marker) == 1, marker
    return code.replace(marker, block)


def stack_phases(code, ids):
    parts = sections('generators.eel')
    defaults = targets.row_defaults()
    assert not defaults.keys() & parts['defaults'].keys()
    parts['defaults'].update(defaults)
    for r in recipes.values():
        if r.generator and r.generator.cells:
            assert r.name not in parts['defaults']
            parts['defaults'][r.name] = f'pf_{r.name.lower()}_row(q)'
    for phase in ('defaults', 'prepare'):
        rows = parts[phase]
        assert rows.keys() == ids.keys() - {'RackInput'}, phase
        branches = []
        for name in sorted(rows, key=ids.get):
            value = rows[name]
            if value.endswith(';'):
                value = '(\n'+indent(value,'      ')+'\n    )'
            branches.append(f'kind=={ids[name]} ? '+value)
        code = insert(code, '    // @'+phase, '    '+' :\n    '.join(branches)+';')
    tests = {key:f'k=={value}' for key,value in ids.items()}
    return insert(code, '    // @voices', cases(parts['voice'], tests, dict(ids, **targets.control_indices()), 4))


def region(code, name, generated):
    start, end = f'// BEGIN Recipe {name}\n', f'// END Recipe {name}\n'
    assert code.count(start) == code.count(end) == 1, name
    head, tail = code.split(start)
    return head+start+generated.rstrip()+'\n'+end+tail.split(end)[1]


def menu(empty=False, occupied=False):
    return '|'.join(('#' if (empty and g.cells) or (occupied and g == rack_input) else '') + g.label
                    for g in generators)


def outputs(pastries=modules, layout_rows=generators):
    charlotte = targets.headers(recipes['Charlotte'].product.render())
    for key, value in (*targets.panels(), *targets.arcs(), *targets.defaults()):
        charlotte = region(charlotte, key, value)
    voices = recipes['Charlotte'].product.voices
    pastry, stack = layout(pastries, layout_rows, voices)
    ids = {m.name:k for k,m in pastries.items()}
    conditions = {}
    for k,m in pastries.items():
        key = m.processor or m.name
        conditions.setdefault(key, []).append(k)
    assert all(len(v) == 1 or k in ('tonal', 'clock') for k,v in conditions.items())
    assert conditions['tonal'] == [ids['Sugar'], ids['Cinnamon']]
    assert conditions['clock'] == [ids['Wafer'], ids['Icing'], ids['Whisk']]
    tests = {key:f'k=={keys[0]}' for key, keys in conditions.items()}
    tests.update(tonal='pastry_tonal(k)', clock=f'k=={ids["Whisk"]} || pastry_has_pattern(k)', Salt='')
    body = (tools/'pastry.eel').read_text().format(**ids, **pastry)
    body = insert(body, '      // @voices', cases(sections('voices.eel')['voice'], tests, ids, 6))
    host = region(recipes['Patisserie'].product.render(), 'voice', body)
    yield 'patisserie.jsfx', region(host, 'state', f"states=pf_reserve({pastry['stride']}*(voices+1));")

    ids = {r.name:r.generator.kind for r in recipes.values() if r.generator}
    ids['RackInput'] = rack_input.kind
    code = (tools/'stack.eel').read_text().format(**ids, **stack, last=len(generators))
    yield 'stack.jsfx-inc', stack_phases(code, ids)

    total = stack['total']
    charlotte = region(charlotte, 'state', f'''lane_plan=pf_reserve(144); lane_states=pf_reserve({total});
memset(lane_states,0,{total});''')
    charlotte = region(charlotte, 'reset', f'lane_reset ? (memset(lane_states,0,{total}); lane_reset=0;);')
    yield 'charlotte.jsfx', region(charlotte, 'menu', f'''    m=candy_menu(196,84,!n ? "{menu(empty=True)}" :
      q[0] ? "{menu(occupied=True)}" : "{menu()}");''')


if __name__ == '__main__':
    for name, code in list(outputs()):
        path = root/name
        if not path.exists() or code != path.read_text():
            if '--check' in sys.argv:
                sys.exit(f'Stale {name}. Run python3 tools/build.py')
            path.write_text(code)
