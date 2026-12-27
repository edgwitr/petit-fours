"""Check rack routing, native adapters and state limits before opening REAPER."""
from native_source import STEMS, host_parts, fx, racks, source, voice_fields
import re

registry = racks()
for i,name in enumerate(registry,1):
    path=fx/(STEMS[name]+'.jsfx')
    text=source(path)
    lib='recipe-'+STEMS[name]+'.jsfx-inc'
    assert 'include("'+lib+'")' in text
    recipe=(fx/lib).read_text()
    params=re.findall(r'^unit\((\d+),"([^"]+)","[^"]+",(\d+),(\d+),(\d+),(\d+)\);',recipe,re.M)
    assert len(params)==1 and params[0][:2]==(str(i),name)
    clear,lag,key,ir=map(int,params[0][2:])
    assert 0<=clear<=1045 and 0<=lag*24<1160 and key in (0,1,2)
    assert bool(key)==('in_pin:Key L' in text)==('in_pin:Key R' in text)
    assert bool(ir)==('/amp_models:' in text)
    if clear: assert re.search(r'memset\(0,\s*0,\s*'+str(clear)+r'\)',text),name
    if lag: assert f'pdc_delay={lag};' in text
    cells=set()
    for j,n,fmt in re.findall(r'field\((\d+),(\d+),"[^"]+",(-?\d+),',recipe):
        assert int(j)<6 and j not in cells and int(fmt)!=0,name
        assert re.search(rf'(?:control|voice_slider)\({n},',recipe,re.M)
        cells.add(j)
    # Lunettes packs five switches into mode. Baked Alaska delegates file and
    # channel selection to the host. Rack-only controls use IDs above 59.
    standalone=set(map(int,re.findall(r'^slider(\d+):',text,re.M)))
    exposed=set(map(int,re.findall(r'^field\(\d+,(\d+),',recipe,re.M)))
    exposed.update(map(int,re.findall(r'^modes\((\d+),',recipe,re.M)))
    assert standalone-exposed=={'Lunettes':{3,4,5,6,7},'Baked Alaska':{5,6}}.get(name,set()),name
    assert exposed-standalone=={'Panna Cotta':{60,62},'Pound Cake':{62}}.get(name,set()),name
    hidden = re.findall(r'^hidden_in\((\d+),(\d+)\);',recipe,re.M)
    assert len(set(hidden))==len(hidden)
    assert all(slot in cells for slot,_ in hidden)
    assert cells and recipe.count('finish();')==1,name
    for fn in re.findall(r'\b(?:unit|motion|bands)\.(pf_\w+)\(',recipe):
        assert 'fx.'+fn+'(' in text, (name,fn)
    if 'modes(' in recipe:
        idx,labels=re.search(r'modes\((\d+),"([^"]+)"',recipe).groups()
        count=len(labels.split('|'))
        assert all(int(mode)<count for _,mode in hidden)
        assert count<=7 and len(re.findall(r'^option\(',recipe,re.M))==count
        assert f'<0,{count-1},1{{' in re.search(r'^slider'+idx+r':.*',text,re.M)[0]
print(len(registry),'rack definitions, processors, reset sizes, sidechains and latency OK')

parts = host_parts('Patisserie')
pastry = (fx/'recipe-pastry.jsfx-inc').read_text()
assert pastry.count("?>")==1 and pastry.rstrip().endswith("?>") and pastry.startswith("<?")
voices = voice_fields()
addresses = re.findall(r'(\w+)=(\d+);',(fx/'recipe-voice.jsfx-inc').read_text())
assert {name for name,_ in addresses}==set(voices)
starts = sorted(int(addr) for _,addr in addresses)
assert starts[0]>=10000 and all(b-a>=8 for a,b in zip(starts,starts[1:]))
for key,params in voices.items():
    default,lo,hi,tick,curve = map(float,params[2:])
    assert lo<=default<=hi and tick>0 and curve in (0,1) and (not curve or lo>0),key
assert voices['wt_position'][2:]==['25','0','100','0.1','0']
assert voices['osc_tune'][2:]==['0','-24','24','1','0']
assert voices['osc_level'][2:]==['75','0','100','1','0']
pastry = re.sub(r'^voice_dial\((\d+),(\w+)\);',
                lambda m: 'dial('+m[1]+','+','.join(voices[m[2]])+');',pastry,flags=re.M)
nodes = re.split(r'^node\(', pastry, flags=re.M)[1:]
voice = (fx/'patisserie-voice.jsfx-inc').read_text()
views = (fx/'patisserie-views.jsfx-inc').read_text()
engines = re.findall(r'handles\(engine_(\w+)\)',voice)
panels = re.findall(r'^function (\w+)_view\(',views,re.M)
assert len(engines)==len(set(engines)) and len(panels)==len(set(panels))
mapping = (fx/'recipe-pastry-map.jsfx-inc').read_text()
constants = re.findall(r'^engine_(\w+)=(\d+);',mapping,re.M)
assert {key for key,_ in constants}==set(engines)|{'fixed'}
assert len({int(value) for _,value in constants})==len(constants)
used_engines,used_panels = set(),set()
oscillator = mapping.split('function oscillator_coefficients() (',1)[1].split('\n);',1)[0]
kinds = set()
for block in nodes:
    header, body = block.split(');', 1)
    kind, name, role, width, addable = header.split(',')
    assert kind not in kinds and 0 < int(kind) < 256
    kinds.add(kind)
    [(engine,view)] = re.findall(r'^adapter\(engine_(\w+),"(\w+)"\);',body,re.M)
    assert (engine in engines if int(addable) else engine=='fixed') and view in panels, name
    used_engines.add(engine)
    used_panels.add(view)
    assert 0 <= int(width) and 0<=int(addable)<=4
    if int(addable):
        assert parts.pop(int(kind)) == name.strip('"'), name
    inputs = dict(re.findall(r'^inlet\(\d+,"([^"]+)",(\d+)', body, re.M))
    if int(kind) in (1,8,18,19,20,21):
        assert inputs.get("Pitch") == "2", name
    if int(kind) in (1,8,18):
        assert inputs.get("FM") == "2" and '"Absolute"' not in body, name
    for port in ('inlet','outlet'):
        ports = re.findall(r'^'+port+r'\((\d+),"[^"]+",(\d+)', body, re.M)
        assert len(ports) <= (5 if port=="inlet" else 3) and len(ports) == body.count(port+'(')
        for i,(number,mask) in enumerate(ports,1):
            assert int(number)==i and 0<int(mask)<=7, (name,port)
    fields = re.findall(r'^(?:dial|choice)\((\d+),',body,re.M)
    assert len(set(fields))==len(fields) and all(4<=int(n)<12 for n in fields)
    # Check shared and local declarations together. Cells 8 and 9 are reserved.
    profile = body.replace('oscillator_coefficients();',oscillator)
    smoothing = re.findall(r'^[ ]*smooth\((\d+),"([^"]+)",(start_at_target|fade_from_zero)\);',profile,re.M)
    slots = [int(slot) for slot,_,_ in smoothing]
    assert len(set(slots))==len(slots)==profile.count('smooth(') and all(i<8 for i in slots), name
    for _,expr,_ in smoothing:
        assert set(re.findall(r'\bs\[(\d+)\]',expr)) <= set(fields), (name,expr)
    for line in profile.splitlines():
        if line.lstrip().startswith(('smooth(','per_sample(')):
            assert 'model' not in line, (name,line)
    for line in body.splitlines():
        if line.startswith('dial('):
            v,lo,hi,step,curve = map(float,line[:-2].rsplit(',',5)[1:])
            assert lo<=v<=hi and step>0 and (not curve or lo>0),line
    for default, items in re.findall(r'choice\(\d+,(\d+)\);((?:\s*item\("[^"]+"\);)*)',body):
        assert int(default)<items.count('item('), name
assert not parts, parts
assert len(kinds)==27
groups=[int(b.split(');',1)[0].split(',')[-1]) for b in nodes]
assert all(groups.count(i)==6 for i in range(1,5))
assert used_engines==set(engines)|{'fixed'} and used_panels==set(panels)
stack = (fx/'recipe-stack-rows.jsfx-inc').read_text()
rows = re.findall(r'^generator\((\d+),"([^"]+)",(\d+),([01]),"([^"]+)","(\w+)"\);',stack,re.M)
assert [int(row[0]) for row in rows]==list(range(1,11))
assert host_parts('Confiserie') == {int(r[0]):r[1] for r in rows}
assert len({row[1] for row in rows})==len(rows)
# Check the public FX table against the actual per-voice processors.
matrix = (fx/'FX.md').read_text().split('### 組み合わせて使えるもの')[0]
listed = re.findall(r'^\| [^|]+ \| \[([^]]+)\]\(([\w-]+)\.jsfx\)[^|]*\| [^|]+ \| ([^|]+) \|$',matrix,re.M)
assert sorted(name for name,_,_ in listed)==sorted(registry+['Rainbow Cake'])
assert all(STEMS[name]==stem for name,stem,_ in listed)
assert {name for name,_,gen in listed if gen=='同左'} == {r[1] for r in rows if r[3]=='1'}
lane = (fx/'confiserie-lane-panel.jsfx-inc').read_text()
views = re.findall(r'^function confiserie_(\w+)_view\(id,q,base\)',lane,re.M)
assert {r[5] for r in rows}==set(views) and len(views)==len(set(views))
assert all(r[1].upper()==r[4] for r in rows)
for row,block in zip(rows,re.split(r'^generator\(',stack,flags=re.M)[1:]):
    kind,label,width = row[:3]
    sections = re.findall(r'stack_section\(stack_(\w+)_pass\);',block)
    assert sections==['prepare','voice'], label
    assert block.count('stack_end();')==len(sections), label
    assert all(k==kind for k in re.findall(r'^stack_(?:field|hide)\((\d+),',block,re.M)), label
    voice_code = block.split('stack_section(stack_voice_pass);')[1]
    assert 'slider' not in voice_code and 'pf_stack_row' not in voice_code, label
    assert all(int(i)<int(width) for i in re.findall(r'\bb\[(\d+)\]',voice_code)), label
# The fourth knob has no modulation pair in the saved patch.
slots, cells = {}, set()
for args in re.findall(r'^stack_field\(([^)]+)\);',stack,re.M):
    parts = args.split(',')
    kind,slot,cell,x,span = map(int,parts[:5])
    assert 1<=kind<=len(rows) and 1<=cell<=6 and 0<=slot<5
    assert (kind,cell) not in cells and (kind,slot) not in slots
    assert (span>0 if slot<3 or kind==5 or kind>=7 else span==0)
    cells.add((kind,cell))
    key,default = parts[5:]
    slots[kind,slot] = key
    field = voices[key]
    value = field[2] if default==key+'[2]' else default
    assert float(field[3])<=float(value)<=float(field[4]),args
assert len(slots)==39 and {(k,s) for k,s in slots if s==3}=={(i,3) for i in range(5,11)}
for k,j in re.findall(r'^stack_hide\((\d+),(\d+),',stack,re.M):
    assert (int(k),int(j)) in slots
    assert stack.index(f'stack_field({k},{j},') < stack.index(f'stack_hide({k},{j},')
host = source(fx/'confiserie.jsfx')
assert 'named_' not in host and 'slider17' not in host
assert all(f'slider{i+6}:0<0,100,0.1>-Macro {i+1}' in host for i in range(8))
assert 'slider' not in stack
print(len(kinds),'Patisserie kinds and',len(rows),'uniform Confiserie modules OK')
