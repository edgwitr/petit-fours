"""Check independent JSFX installation and the tracked distribution."""
import base64
from urllib.parse import unquote
from posixpath import normpath
from pathlib import Path
import native_source
import struct
import re
import subprocess

root = Path(__file__).resolve().parents[1]
subprocess.run(["python3", "tests/recipes.py"], cwd=root, check=True)
subprocess.run(["python3", "tests/products.py"], cwd=root, check=True)
files = set(subprocess.check_output(
    ['git', 'ls-files', '-z'], cwd=root, text=True).split('\0'))
input_panels = set()
for name in files:
    if name.startswith('Effects/') and name.endswith(('.jsfx','.jsfx-inc')):
        source = (root/name).read_text()
        if re.search(r"\bgfx_(?:getdropfile|showmenu)\s*\(", source):
            input_panels.add(name)
        for lib in re.findall(r'include\("([^"]+)"\)', source):
            assert 'Effects/'+lib in files, (name,lib)
    assert not name.lower().endswith(('.ini', '.reaperthemezip', '-check.jsfx', '-check.jsfx-inc', '.rpp-bak', '.reapeaks')), name
    if name.endswith('.md'):
        for target in re.findall(r'\]\(([^)#]+)', (root/name).read_text()):
            if ':' not in target:
                assert normpath(Path(name).parent / unquote(target)) in files, (name, target)
    assert not name.startswith('Actions/live/'), name

assert input_panels == {'Effects/panel.jsfx-inc'}, input_panels
fx = root / 'Effects'
assert 'ui_light=gmem[0]==2;' in (fx/'panel.jsfx-inc').read_text()
modules = {Path(name).name for name in files if name.startswith('Effects/') and name.endswith('.jsfx')}
# Check the public module table against the shipped files and stable rack IDs.
menu = native_source.racks()
rows = re.findall(r'^\| \[((?:Pudding )?\w+)\]\((\w+\.jsfx)\) \| [^|]+ \| ([^|]+) \|',
                  (fx/'Recipe.md').read_text(), re.M)
assert sorted(filename for _,filename,_ in rows) == sorted(modules)
assert all(label == native_source.product_name(Path(filename).stem) for label,filename,_ in rows)
rack_ids = [(int(slot.split()[0]),label) for label,_,slot in rows if slot[0].isdigit()]
assert sorted(rack_ids) == list(enumerate(menu,1))
index = (fx/'Names.md').read_text().split('## 現在の名前')[1].split('## 名前の由来')[0]
assert sorted(word for row in index.splitlines() if row.startswith('|') for word in re.findall(r'(?:Pudding )?[A-Za-z]+',row.split('|')[2])) == sorted(label for label,_,_ in rows)
for key in ('parfait','meringue'):
    assert not re.search(r'spl[01]\s*[-+*/]?=',native_source.source(fx/(key+'.jsfx')))
# A shared display must not pull the convolution engine into unrelated FX.
assert {name for name in modules if 'import impulse.jsfx-inc' in (fx/name).read_text()} == {
    'ganache.jsfx', 'charlotte.jsfx', 'assort.jsfx'}
for name in modules:
    source = native_source.source(fx / name)
    assert re.search(r'^options:.*gmem=PetitFoursTheme$',source,re.M), name
    assert '>-Theme' not in source and 'ui_local_theme' not in source, name
    label = native_source.product_name(Path(name).stem)
    if label in {"Patisserie", "Charlotte", "Assort", "Biscuit", "Sorbet", "Icing", "Wafer"}:
        gfx = source.split("@gfx")[-1]
        assert gfx.count("ui_edit_begin();") == gfx.count("ui_edit_end();") == 1, name
        assert gfx.index("ui_edit_begin();") < gfx.index("ui_begin(") < gfx.index("ui_edit_end();"), name
        assert "sliderchange(-1)" not in gfx, name
    assert source.splitlines()[0] == 'desc:Petit Fours - '+label, name
    title = label.upper()
    if Path(name).stem in native_source.PHYSICAL:
        title = native_source.PHYSICAL[Path(name).stem].upper()+'","PUDDING'
    assert re.search(r'ui_begin\(\d+,\d+,"'+title+'"', source), name
    if "import dynamics-panel.jsfx-inc" in source:
        assert source.index("import panel.jsfx-inc") < source.index("import dynamics-panel.jsfx-inc"), name
    # JSFX resolves shared DSP calls in import order. Detect missing or
    # shadowed functions even when the affected instrument has no demo.
    defined = set()
    def check_functions(body, origin):
        code = re.sub(r'//.*', '', body)
        provided = re.findall(r'function\s+(pf_\w+)\s*\(',code)
        assert len(provided)==len(set(provided)), origin
        assert not defined.intersection(provided), (name,origin,defined.intersection(provided))
        defined.update(provided)
        if origin=='rack-catalog.jsfx-inc':
            defined.update('pf_'+n for n in re.findall(r'^lookup\("(\w+)"',body,re.M))
            defined.update('pf_box_'+n for n in re.findall(r'^fields\("(\w+)"',body,re.M))
        missing = set(re.findall(r'\b(pf_\w+)\s*\(',code))-defined
        assert not missing, (name,origin,missing)
    for part in re.findall(r'^import (\S+)', source, re.M):
        assert part.endswith('.jsfx-inc') and 'Effects/' + part in files, (name, part)
        check_functions((fx/part).read_text(), part)
    check_functions(source, name)
assert '(Guide.md)' in (root/'README.md').read_text()
readme = (root/'Guide.md').read_text()
demos = sorted(path for path in files if path.endswith('.RPP'))
catalog = (root/'Examples/README.md').read_text()
assert sorted(re.findall(r'\]\((\w+\.RPP)\)',catalog)) == [Path(p).name for p in demos]
for path in demos:
    assert path.startswith('Examples/') and f'({path})' in readme, path
    project = (root/path).read_text()
    chunks = re.findall(r'^[ \t]*([<>])', project, re.M)
    assert chunks.count('<') == chunks.count('>') and project.rstrip().endswith('\n>'), path
    if path in ('Examples/Octet.RPP','Examples/Arco.RPP'):
        tracks = project.split('  <TRACK\n')[1:]
        expected = (set(native_source.PHYSICAL)-{'violin','croissant'} if path.endswith('Octet.RPP')
                    else {'violin','croissant','cello'})
        assert len(tracks) == len(expected)
        for stem in expected:
            track, = [t for t in tracks if f'<JS "petit-fours/{stem}.jsfx"' in t]
            assert f'NAME "{native_source.product_name(stem)} / ' in track and ' 90 ' in track
    for ref in re.findall(r'<JS "([^"]+)"', project):
        assert ref in {'petit-fours/' + name for name in modules}, (path, ref)
    for media in re.findall(r'^\s*FILE "([^"]+)"', project, re.M):
        assert 'Examples/'+media in files, (path, media)

# FACTORY names come from local entries, imported banks and two custom menus.
catalog = readme.split('## FACTORY プリセット')[1].split('## Milk')[0]
rows = re.findall(r'^\| ((?:Pudding )?\w+) \| (.+) \|$', catalog, re.M)[1:]
listed = dict(rows)
assert len(rows) == len(listed)
guide = [group+' - '+name for group,names in re.findall(
    r'^\| \d:\d\d \| (\w+) \| (.+) \|$',readme,re.M) for name in names.split('、')]
total = 0
for filename in sorted(modules):
    label = native_source.product_name(Path(filename).stem)
    body = native_source.host_sections(fx/filename)
    for lib in re.findall(r'^import (\S+)',body,re.M):
        body += '\n'+(fx/lib).read_text()
    names = [n for n in re.findall(r'ui_entry\("([^"]+)"',body) if n!='Init']
    if label in ('Patisserie','Tiramisu'):
        names = re.search(r'ui_popup\(\d+,\d+,"Init\|([^"]+)"',body)[1].split('|')
    if not names:
        continue
    total += len(names)
    row = listed.pop(label)
    if label in ('Sorbet','Charlotte'):
        assert names[:len(guide)] == guide, label
        extra = names[len(guide):]
        if label=='Sorbet':
            assert f'{len(guide)} 音色の再調整版と新作 {len(extra)} 音色' in row
            assert '、'.join(extra) in readme
        else:
            assert len(names)==len(guide)==6*5 and '6 種類 × 5 音色' in row
    else:
        assert names == row.split(', '), (label,names,row)
assert not listed, listed
rack = re.search(r'"(Peach Melba\|[^"]+)"',(fx/'assort-panel.jsfx-inc').read_text())[1]
presets = [n.split(' (')[0] for n in rack.split('|') if n and n!='Empty rack']
assert '、'.join(presets) in catalog
assert f'全{len(modules)}種。Init を除く{total}種類の FACTORY プリセットと、{len(presets)}種類の共有ラックプリセット' in readme,total
print(len(demos),'projects,',total,'factory and',len(presets),'rack presets checked')
# RPP PARAMBASE uses the target's native units. Zero adds two octaves to Tune.
demo=(root/'Examples/SugarKeys.RPP').read_text()
assert re.findall(r'<JS "petit-fours/(\w+)\.jsfx"',demo)==[
    'wafer','pearl','whisk','cutter','cinnamon','salt','biscuit']
assert re.findall(r'<PROGRAMENV (\d+) 0\s+PARAMBASE (-?\d+)\s+PLINK 1 (\d+:-\d+) (\d+) 0',demo)==[
    ('0','0','0:-1','2'),('0','0','2:-1','4'),('1','0','0:-3','2'),
    ('1','-24','1:-3','7'),('0','0','3:-2','5')]
demo=(root/'Examples/Wafer.RPP').read_text()
assert re.findall(r'<JS "petit-fours/(\w+)\.jsfx"',demo)==['wafer','cinnamon','flake','caramel','milk','fold']
assert re.findall(r'PLINK 1 (\d+):-1 (\d+) 0',demo)==[('0','2'),('4','5')]
wafer=struct.unpack('<68f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert wafer[:4]==(2,0,0,8) and [round(50*(v+1)) for v in wafer[4:12]]==[10,85,35,60,15,95,45,70]
demo=(root/'Examples/SugarYeast.RPP').read_text()
assert re.findall(r'<JS "petit-fours/(\w+)\.jsfx"',demo)==['sugar','cinnamon','flake','caramel','yeast','fold']
assert re.findall(r'PLINK 1 (\d+):-1 (\d+) 0',demo)==[('0','5'),('4','5')]
# The example must recall the intended rack, not silently fall back to Peach Melba.
demo = (root / 'Examples/Coulis.RPP').read_text().split('<JS "petit-fours/assort.jsfx"')[1]
chunk = demo.split('<JS_SER')[1].split('>')[0]
patch = struct.unpack('<584f', base64.b64decode(chunk))
assert patch[0] == 4 and patch[296:300] == (1, 2, 3, 0)
assert patch[8:44:12] == (1, 7, 11)  # Sift, Coulis, Twist
assert patch[344] == patch[354] == 2  # High pass and High shelf
assert patch[11] == 1 and patch[26] == 2  # Cutoff and Gain macros
demo = (root / 'Examples/PralineSundae.RPP').read_text().split('<JS "petit-fours/assort.jsfx"')[1]
patch = struct.unpack('<584f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert patch[0:2]==(4,2) and patch[296:320:6]==(1,2,3,4)
assert [menu[int(t)-1] for t in patch[8:56:12]]==['Caramel','Popcorn','Mousse','Spatula']
assert [patch[k] for k in (11,29,41,50)]==[1,2,3,4]
demo = (root/'Examples/SugarDip.RPP').read_text()
assert 'NCHAN 4' in demo and 'AUXRECV 0 0 1 0 0 0 0 0 2 -1:U' in demo
chunk = demo.split('<JS "petit-fours/assort.jsfx"')[1].split('<JS_SER')[1].split('>')[0]
patch = struct.unpack('<584f',base64.b64decode(chunk))
assert patch[344]==1 and patch[17:19]==(1,-1)
assert [menu[int(t)-1] for t in patch[8:44:12]]==['Press','Shard','Crown']
demo = (root/'Examples/GingerSnap.RPP').read_text()
assert demo.index('biscuit.jsfx') < demo.index('assort.jsfx')
patch=struct.unpack('<584f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert patch[0:2]==(4,0) and patch[296:320:6]==(1,2,3,4)
assert [menu[int(t)-1] for t in patch[8:56:12]]==['Brittle','Nougat','Sherbet','Fondant']
assert [patch[i] for i in (11,26,38,50)]==[1,2,3,4]
demo = (root/'Examples/Glasshouse.RPP').read_text()
assert demo.count('LAYOUTS "Waffle" "Waffle"') == demo.count("<TRACK") == 3
assert demo.split('<JS "petit-fours/ganache.jsfx"')[1].splitlines()[1].split()[0] == '0'
demo = (root/'Examples/CafeCreme.RPP').read_text()
patch=struct.unpack('<584f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert patch[0:2]==(4,0) and patch[296:320:6]==(1,2,3,4)
assert [menu[int(t)-1] for t in patch[8:56:12]]==['Brioche','Eclair','Roulade','Ganache']
assert patch[46]==0
assert [patch[i] for i in (11,23,35,53)]==[1,2,3,4]
demo = (root/'Examples/SugarRush.RPP').read_text()
patch=struct.unpack('<584f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert patch[0:2]==(4,2) and patch[296:320:6]==(1,2,3,4)
assert [menu[int(t)-1] for t in patch[8:56:12]]==['Millefeuille','Tatin','Confetti','Pralinette']
assert [patch[i] for i in (17,29,41,50)]==[1,2,3,4]
demo = (root/'Examples/HoneyTwist.RPP').read_text()
tracks = demo.split('<JS "petit-fours/assort.jsfx"')[1:]
assert len(tracks)==2
for track, effects, links, sources in zip(tracks,
        (['Palmier','Flan','Honeycomb','Toffee'],['Jelly','Cassata','Toffee']),
        (2,0), ((11,26,35,47),(14,26,356,35))):
    patch=struct.unpack('<584f',base64.b64decode(track.split('<JS_SER')[1].split('>')[0]))
    assert patch[0:2]==(4,links)
    assert [menu[int(patch[8+12*(int(i)-1)])-1] for i in patch[296:320] if i]==effects
    assert [patch[i] for i in sources]==[1,2,3,4]
for project, kit in [('Biscuit',0), ('Patisserie',0), ('Soundcheck',0), ('SugarRush',0), ('CafeCreme',0), ('HoneyTwist',0), ('SugarDip',0), ('PralineSundae',1)]:
    demo = (root/'Examples'/f'{project}.RPP').read_text()
    if project == 'Patisserie':
        subprocess.run(["python3","tests/patisserie.py"],cwd=root,check=True)
    _, drums = demo.split('<JS "petit-fours/biscuit.jsfx"')
    settings = list(map(float, drums.splitlines()[1].split()))
    assert settings[10]==kit and settings[14]==(project=='Biscuit'), project
    if project=='Soundcheck':
        assert settings[16:]==[2,1]+[0]*8
        assert re.findall(r'<JS "petit-fours/(\w+)\.jsfx"',demo)==['biscuit','skim','decaf','clarify','parfait','meringue']
    if project=='Biscuit':
        continue
    tick = 0
    hits = set()
    for delta, status, note, velocity in re.findall(r'E (\d+) (\w+) (\w+) (\w+)', drums):
        tick += int(delta)
        if status=='90' and int(velocity,16):
            hits.add((tick,int(note,16)))
    for start in range(0,4*3840,3840):
        assert {(start,36),(start+960,38),(start+2880,38)} <= hits, project
print(len(modules), 'standalone JSFX, dependencies and demo references checked')

# The gfx thread must not reuse audio accumulators or loop indices.
for name in ('icing','wafer','truffle','torte'):
    dsp,gui=native_source.source(fx/(name+'.jsfx')).split('@gfx')
    def writes(code):
        return set(re.findall(r'\b(\w+)\s*[+*/-]?=(?!=)',code))
    shared=writes(dsp.split('@block')[-1])&writes(gui)
    assert not shared,(name,shared)
for name in ('truffle','torte',*native_source.PHYSICAL,'sugar','yeast','syrup','peel','slice','granita','icing','wafer','pearl','whisk','cutter','sprinkle','ratio','salt','flake','batter','biscuit','fold','press','shell','crown','shard','flan','jelly','honeycomb','palmier','cassata','toffee','strudel','nougat','quince','sherbet','brittle','domino','fondant','taffy',*(n.lower() for n in menu[32:])):
    source=native_source.source(fx/(name+'.jsfx'))
    defaults=[]
    for i,value in re.findall(r'^slider(\d+):([^<]+)<',source,re.M):
        if int(i) != len(defaults)+1:
            break
        defaults.append(value)
    for preset,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',source,re.S):
        params=re.findall(r'ui_param\(([^)]+)\)',body)
        assert len(params)==len(defaults),(name,preset)
        if preset=='Init':
            assert params==defaults,name
print('New factory defaults and GUI variable isolation OK')
