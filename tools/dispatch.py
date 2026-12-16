"""Compile Recipe rack processors inline, without per-sample metadata lookups."""
from itertools import groupby
from pathlib import Path
import re
from textwrap import indent

tools = Path(__file__).resolve().parent


def condition(items, var='t'):
    ids = [item.rack.id for item in items]
    if len(ids) > 2 and ids[-1] - ids[0] == len(ids) - 1:
        return f'{var}>={ids[0]} && {var}<={ids[-1]}'
    return ' || '.join(f'{var}=={i}' for i in ids) or '0'


def latency_groups(items):
    groups = {}
    for item in items:
        if item.rack.latency:
            groups.setdefault(item.rack.latency, []).append(item)
    return groups.items()


def plan(items):
    for delay, group in latency_groups(items):
        yield f'({condition(group, "q[0]")}) && !q[1] ? n+={delay};'
    for select, action in [
        (lambda r: r.ir, ' ? st[13]=1;'),
        (lambda r: r.key == 'audio', ' ? external=1;'),
        (lambda r: r.key == 'peak', ' && pf_box_extra(p,lane[j])[0] ? external=1;'),
    ]:
        for item in items:
            if select(item.rack):
                yield f'q[0]=={item.rack.id} && !q[1]'+action


def resets(group):
    # Collapse consecutive equal sizes into thresholds within this branch.
    runs = [(size, list(rows)[-1].rack.id) for size, rows in
            groupby(group, key=lambda item: item.rack.clear)]
    if not any(size for size, end in runs):
        return ''
    expr = ''.join(f't<={end} ? {size} : ' for size, end in runs[:-1])
    return f'fresh ? memset(slot,0,{expr}{runs[-1][0]});\n'


def processor(item):
    return item.rack.processor or item.name


def dispatch(items):
    source = (tools/'processors.eel').read_text()
    parts = re.split(r'^// @processor (\w+)\n', source, flags=re.M)
    adapters = dict(zip(parts[1::2], parts[2::2]))
    assert len(adapters) == len(parts)//2, 'Duplicate processor'
    for item in items:
        if getattr(item.product,'family',None):
            assert item.name not in adapters
            adapters[item.name] = item.product.adapter()
    required = {processor(item) for item in items}
    assert required == adapters.keys(), required ^ adapters.keys()
    branches = []
    for name, rows in groupby(items, key=processor):
        group = list(rows)
        params = {item.name: item.rack.id for item in items}
        params['sidechain'] = condition(i for i in group if i.rack.key == 'audio')
        params['ir'] = condition(i for i in group if i.rack.ir)
        body = adapters[name].strip()
        lag = []
        prefix = resets(group)
        for delay, delayed in latency_groups(group):
            if delayed == group:
                prefix = f'lag+={delay};\n'+prefix
            else:
                assert '{lag}' in body, name
                lag.append(f'{condition(delayed)} ? lag+={delay};')
        body = body.format_map(dict(params, lag='\n'.join(lag)))
        branches.append(condition(group)+' ? (\n'+indent(prefix+body,'  ')+'\n)')
    return ' : '.join(branches)+';'


def render(items):
    code = (tools/'assort.eel').read_text()
    for marker, block in [('      // @plan', '\n'.join(plan(items))),
                          ('        // @dispatch', dispatch(items))]:
        assert code.count(marker) == 1, marker
        code = code.replace(marker, indent(block, marker.split('//')[0]))
    return code
