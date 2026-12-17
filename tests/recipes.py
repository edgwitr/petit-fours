"""Check rack routing, native adapters and state limits before opening REAPER."""
from native_source import fx, racks, source, voice_fields
import re

registry = racks()
for i,name in enumerate(registry,1):
    path=fx/(name.lower()+'.jsfx')
    text=source(path)
    lib='recipe-'+name.lower()+'.jsfx-inc'
    assert 'include("'+lib+'")' in text
    recipe=(fx/lib).read_text()
    params=re.findall(r'^unit\((\d+),"([^"]+)","[^"]+",(\d+),(\d+),(\d+),(\d+)\);',recipe,re.M)
    assert len(params)==1 and params[0][:2]==(str(i),name)
    clear,lag,key,ir=map(int,params[0][2:])
    assert 0<=clear<=512 and 0<=lag*24<400 and key in (0,1,2)
    assert bool(key)==('in_pin:Key L' in text)==('in_pin:Key R' in text)
    assert bool(ir)==('/amp_models:' in text)
    if clear: assert re.search(r'memset\(0,\s*0,\s*'+str(clear)+r'\)',text),name
    if lag: assert f'pdc_delay={lag};' in text
    cells=set()
    for j,n,fmt in re.findall(r'field\((\d+),(\d+),"[^"]+",(-?\d+),',recipe):
        assert int(j)<6 and j not in cells and int(fmt)!=0,name
        assert f'control({n},' in recipe
        cells.add(j)
    assert cells and recipe.count('finish();')==1,name
    for fn in re.findall(r'\b(?:unit|motion|bands)\.(pf_\w+)\(',recipe):
        assert 'fx.'+fn+'(' in text, (name,fn)
    if 'modes(' in recipe:
        idx,labels=re.search(r'modes\((\d+),"([^"]+)"',recipe).groups()
        count=len(labels.split('|'))
        assert count<=7 and len(re.findall(r'^option\(',recipe,re.M))==count
        assert f'<0,{count-1},1{{' in re.search(r'^slider'+idx+r':.*',text,re.M)[0]
print(len(registry),'rack definitions, processors, reset sizes, sidechains and latency OK')

pastry = (fx/'recipe-pastry.jsfx-inc').read_text()
fields = voice_fields()
assert fields['wt_position'][2:]==['25','0','100','0.1','0']
assert fields['osc_tune'][2:]==['0','-24','24','1','0']
assert fields['osc_level'][2:]==['75','0','100','1','0']
pastry = re.sub(r'^voice_dial\((\d+),(\w+)\);',
                lambda m: 'dial('+m[1]+','+','.join(fields[m[2]])+');',pastry,flags=re.M)
nodes = re.split(r'^node\(', pastry, flags=re.M)[1:]
kinds = set()
for block in nodes:
    header, body = block.split(');', 1)
    kind, name, role, width, addable = header.split(',')
    assert kind not in kinds and 0 < int(kind) < 256
    kinds.add(kind)
    assert 0 <= int(width) and addable in ('0','1')
    if int(addable):
        assert (fx/(name.strip('"').lower()+'.jsfx')).is_file(), name
    for port in ('inlet','outlet'):
        ports = re.findall(r'^'+port+r'\((\d+),"[^"]+",(\d+)', body, re.M)
        assert len(ports) <= 3 and len(ports) == body.count(port+'(')
        for i,(number,mask) in enumerate(ports,1):
            assert int(number)==i and 0<int(mask)<=7, (name,port)
    fields = re.findall(r'^(?:dial|choice)\((\d+),',body,re.M)
    assert len(set(fields))==len(fields) and all(4<=int(n)<12 for n in fields)
    for line in body.splitlines():
        if line.startswith('dial('):
            v,lo,hi,step,curve = map(float,line[:-2].rsplit(',',5)[1:])
            assert lo<=v<=hi and step>0 and (not curve or lo>0),line
    for default, items in re.findall(r'choice\(\d+,(\d+)\);((?:\s*item\("[^"]+"\);)*)',body):
        assert int(default)<items.count('item('), name
assert len(kinds)==17
stack = (fx/'recipe-stack.jsfx-inc').read_text()
rows = re.findall(r'^generator\((\d+),"([^"]+)",(\d+),([01])\);',stack,re.M)
assert [int(row[0]) for row in rows]==list(range(1,8))
assert len({row[1] for row in rows})==len(rows)
targets = (fx/'recipe-targets.jsfx-inc').read_text()
columns = re.findall(r'^target\((\d+),"([^"]+)",(\d+)\);',targets,re.M)
assert [int(row[0]) for row in columns]==list(range(10))
assert len({row[2] for row in columns})==len(columns)
charlotte = source(fx/'charlotte.jsfx')
for _,name,slider in columns:
    assert f'slider{slider}:' in charlotte, name
print(len(kinds),'Patisserie kinds,',len(rows),'Charlotte generators and',len(columns),'targets OK')
