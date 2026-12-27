"""Read declarative Recipe rows for offline tests and demo fixtures only."""
from pathlib import Path
import re

fx = Path(__file__).resolve().parents[1]/'Effects'


def dependencies(code):
    """Direct import/include edges in declaration order."""
    return re.findall(r'^[ \t]*import[ \t]+(\S+)|include\("([^"]+)"\)', code, re.M)


def libraries(name, code, directory=fx):
    """Resolve nested dependencies once, reporting the path to a missing file."""
    seen = set()

    def visit(text, chain):
        for imported, included in dependencies(text):
            lib = imported or included
            if lib in seen:
                continue
            path = directory/lib
            if not re.fullmatch(r'[\w.-]+\.jsfx-inc', lib) or not path.is_file():
                raise FileNotFoundError(' -> '.join((*chain, lib)))
            seen.add(lib)
            yield path
            yield from visit(path.read_text(), (*chain, lib))

    yield from visit(code, (name,))


# Former Theme slots stay vacant so automation and parameter links keep their IDs.
HOLES = {'baked-alaska':[4], 'cream-horn':[8], 'macaron':[14],
             'pastry-brush':[2], 'patisserie':[2], 'muffin-tin':[2], 'decorating-pen':[9], 'cookie-cutter':[6],
             'butter':[5], 'piping-bag':[5], 'whisk':[5], 'measuring-spoon':[5], 'rocky-road':[4],
             'kitchen-scale':[4], 'kitchen-timer':[4], 'cookie-scoop':[4], 'truffle':[4], 'thermometer':[4]}


# The public table connects product titles, filenames and host-local names.
catalog = re.findall(r'^\| \[([\w ]+)\]\(([\w-]+)\.jsfx\) \| ([^|]+) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|$',
                     (fx/'Recipe.md').read_text(), re.M)
PRODUCTS = {stem:title for title,stem,*_ in catalog}
STEMS = {title:stem for stem,title in PRODUCTS.items()}
assert len(catalog)==len(PRODUCTS)==len(STEMS)
PHYSICAL = {stem:title.split(" ", 1)[1] for stem,title in PRODUCTS.items() if title.startswith('Bonbon ')}


DISPLAY_NAMES = {
    stem: f'Petit Fours {role} - {title}' for title, stem, role, *_ in catalog
}


def product_name(stem):
    return PRODUCTS[stem]


def probe_source(code, header):
    """Replace the complete JSFX description, including its searchable role."""
    assert code.startswith('desc:') and header.startswith('desc:')
    return header+'\n'+code.split('\n',1)[1]


def host_parts(column):
    parts = {}
    for title,stem,role,rack,voice,node in catalog:
        cell = {'Confiserie':voice, 'Patisserie':node}[column]
        if cell == '—': continue
        number,label = cell.split(' · ')[0].split(maxsplit=1)
        assert int(number) not in parts
        parts[int(number)] = label
    return parts


def racks():
    names = []
    for lib in re.findall(r'include\("([^"]+)"\)', (fx/'recipe-rack.jsfx-inc').read_text()):
        definition = (fx/lib).read_text()
        number,name = re.findall(r'^unit\((\d+),"([^"]+)"',definition,re.M)[0]
        assert int(number)==len(names)+1 and name not in names, lib
        names.append(name)
    return names


def voice_fields():
    rows = (fx/'recipe-voice.jsfx-inc').read_text()
    return {key: args.split(',') for key,args in re.findall(r'^voice_field\((\w+),(.+)\);', rows, re.M)}


def source(path):
    """Expose parameters and Init to the existing MIDI and parity oracles."""
    code = host_sections(path)
    ref = re.search(r'include\("(recipe-[^"]+)"\)',code)
    if ref and ref[1] != 'recipe-'+path.stem+'.jsfx-inc': ref = None
    body = (fx/ref[1]).read_text() if ref else code
    if 'voice_slider(' in body:
        fields = voice_fields()
        def slider(m):
            n,key,label,options,default = m.groups()
            field = fields[key]
            if default==key+'[2]': default=field[2]
            return f'control({n},{label},{default},{",".join(field[3:6])},{options});'
        body = re.sub(r'^voice_slider\((\d+),(\w+),("[^"]+"),("[^"]*"),([^)]+)\);',slider,body,flags=re.M)
    if path.stem=='cream-horn':
        entries=re.findall(r'^table_entry\((\d+),"([^"]+)"\);',(fx/'recipe-tables.jsfx-inc').read_text(),re.M)
        assert [int(i) for i,_ in entries]==list(range(len(entries)))
        names=[name for _,name in entries]
        assert names[:6]==['Classic','Harmonic Rise','Sine Bloom','Odd Harmonics','Peak Sweep','Tiered Pulse']
        assert 'printf("slider9:0<0,%d,1{",table_count-1);' in body
        body+='\ncontrol(9,"Table",0,0,'+str(len(names)-1)+',1,"{'+','.join(names)+'}");'
    rows = re.findall(r'^control\((\d+),"([^"]+)",([-.\d]+),([-.\d]+),([-.\d]+),([-.\d]+),"([^"]*)"\);',body,re.M)
    ids = [int(r[0]) for r in rows]
    assert ids == [n for n in range(1, max(ids)+1) if n not in HOLES.get(path.stem,[])], path
    header = []
    for i,label,v,lo,hi,step,choices in rows:
        assert float(lo)<=float(v)<=float(hi) and float(step)>0, (path,i)
        header.append(f'slider{i}:{v}<{lo},{hi},{step}{choices}>-{label}')
    def init(m):
        return 'ui_entry("Init"); '+''.join(f'ui_param({r[2]}); ' for r in rows[:int(m[1])])+'ui_end_entry();'
    code = re.sub(r'<\? initial\((\d+)\); \?>',init,code)
    if ref:
        props = re.search(r'^unit\(\d+,"[^"]+","[^"]+",(\d+),(\d+),',body,re.M)
        for j in (2,3):
            code = code.replace('<? printf("%d",current['+str(j)+']); ?>',props[j-1])
    return code.replace('<? include("recipe.jsfx-inc");','\n'.join(header)+'\n<?',1)


def host_sections(path):
    """Expose native host sections to simulated input and block instrumentation."""
    if path.stem in ('truffle','rice-pudding'):
        return path.read_text().replace('<? include("capture.jsfx-inc"); ?>', (path.parent/'capture.jsfx-inc').read_text())
    if path.stem in ('bonbon-violin','bonbon-viola','bonbon-cello','bonbon-contrabass'):
        return re.sub(r'<\? include\("(bowed(?:-panel)?\.jsfx-inc)"\); \?>',
                      lambda m: (path.parent/m[1]).read_text(),path.read_text())
    pattern = r'<\? include\("(' + path.stem + r'-[a-z-]+\.jsfx-inc)"\); \?>'
    return re.sub(pattern, lambda match: (path.parent / match[1]).read_text(), path.read_text())


def preset_bank(path):
    """Check slider slots and any expected serialized patch. Output parameters must stay unset."""
    from base64 import b64decode
    bank = path.with_suffix('.jsfx.rpl')
    lines = iter(bank.read_text().splitlines())
    assert next(lines) == f'<REAPER_PRESET_LIBRARY "JS: {DISPLAY_NAMES[path.stem]}"', bank
    sliders = re.findall(r'^slider(\d+):[^<]+<([^,]+),([^,]+),', source(path), re.M)
    controls = []
    for i, lo, hi in sliders:
        if int(i) != len(controls)+1:
            break
        controls.append((float(lo), float(hi)))
    rows = {}
    for line in lines:
        if line == '>':
            assert rows and not list(lines), bank
            return rows
        name = re.fullmatch(r'  <PRESET `PF ([^`]+)`', line)[1]
        assert name not in rows, (bank, name)
        data = []
        for part in lines:
            if part == '  >':
                break
            data.append(part.strip())
        header,sep,payload = b64decode(''.join(data), validate=True).partition(b'\0')
        assert sep, bank
        raw = header.decode() + '\0'
        values, _, title = raw.partition(' "')
        assert title == f'PF {name}"\0', (bank, name)
        slots = values.split()
        assert len(slots)==64, (bank, name)
        if path.stem=='patisserie':
            import struct
            from patisserie import honey_steps
            assert name=='Clocked Steps' and slots==['-18','-','1']+['0']*8+['-']*53
            assert payload==struct.pack(f'<{len(honey_steps)}f',*honey_steps)
        else:
            assert not payload and all(v=='-' for v in slots[len(controls):]), (bank, name)
        for v, (lo, hi) in zip(slots, controls):
            assert lo <= float(v) <= hi, (bank, name, v)
        rows[name] = slots[:len(controls)]
    raise AssertionError(bank)
