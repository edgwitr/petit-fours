"""Check independent JSFX installation and the tracked distribution."""
import base64
from urllib.parse import unquote
from posixpath import normpath
from pathlib import Path
import unicodedata
import native_source
import struct
import re
import subprocess

root = Path(__file__).resolve().parents[1]
subprocess.run(["python3", "tests/halfband.py"], cwd=root, check=True)
subprocess.run(["python3", "tests/recipes.py"], cwd=root, check=True)
subprocess.run(["python3", "tests/products.py"], cwd=root, check=True)
files = set(subprocess.check_output(
    ['git', 'ls-files', '-z'], cwd=root, text=True).split('\0'))
# An empty module still compiles, so a panel can vanish without an error.
for name in sorted(files):
    if name.startswith('Effects/') and (root/name).is_file():
        assert (root/name).stat().st_size, ('empty file', name)
# Every parameter of an instrument needs a knob or a button.
for path in sorted((root/'Effects').glob('bonbon-*.jsfx')):
    source = path.read_text()
    shown = source.split('@gfx', 1)[1]
    for module in re.findall(r'include\("([^"]+)"\)', shown):
        shown += (root/'Effects'/module).read_text()
    if 'play_row(' in shown:
        shown += (root/'Effects/play-keys.jsfx-inc').read_text()
    for number, label in re.findall(r'^control\((\d+),"([^"]*)"', source, re.M):
        assert re.search(rf'\b(?:dial|knob|ui_choice)\({number},', shown), (path.name, 'has no control for', label)
# Check literal UI calls before launching REAPER. Ignore commas inside
# strings and nested calls. Generated calls are covered by host probes.
def check_buttons(name, source):
    tokens = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*', '', source)
    for call in re.finditer(r'\b(?:ui_button|candy_button)\s*\(', tokens):
        depth, count = 1, 1
        for char in tokens[call.end():]:
            if char == '(':
                depth += 1
            elif char == ')':
                depth -= 1
                if not depth:
                    break
            elif char == ',' and depth == 1:
                count += 1
        expected = 6 if call[0].startswith('ui_button') else 5
        assert depth == 0 and count == expected, (name, tokens.count('\n',0,call.start())+1, count)

input_panels = set()
for name in files:
    if name.startswith('Effects/') and name.endswith(('.jsfx','.jsfx-inc')):
        source = (root/name).read_text()
        check_buttons(name,source)
        if re.search(r"\bgfx_(?:getdropfile|showmenu)\s*\(", source):
            input_panels.add(name)
        for lib in native_source.libraries(name, source):
            assert 'Effects/'+lib.name in files, (name,lib)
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
# The test fixture is self-contained and carries the same graph as PF Clocked Steps.
chain = (root/'tests/Honey Room.RfxChain').read_text()
assert re.findall(r'<JS "petit-fours/(.+?\.jsfx)"', chain) == ['patisserie.jsfx', 'angel-cake.jsfx']
bank = (fx/'patisserie.jsfx.rpl').read_text()
preset = base64.b64decode(re.search(r'<PRESET `PF Clocked Steps`([^>]+)>', bank)[1])
assert base64.b64decode(re.search(r'<JS_SER([^>]+)>', chain)[1]) == preset.split(b'\0', 1)[1]
# Check the public module table against the shipped files and stable rack IDs.
menu = native_source.racks()
assert all(stem=='bonbon-'+instrument.lower() for stem,instrument in native_source.PHYSICAL.items())
assert sorted(stem+'.jsfx' for stem in native_source.PRODUCTS) == sorted(modules)
rack_ids = [(int(slot.split()[0]),label) for label,_,_,slot,*_ in native_source.catalog if slot[0].isdigit()]
assert sorted(rack_ids) == list(enumerate(menu,1))
index = (fx/'Names.md').read_text().split('## 現在の名前')[1].split('## 名前の由来')[0]
assert sorted(word for row in index.splitlines() if row.startswith('| ') and not row.startswith(('| 役割 |','| ---')) for word in row.split('|')[2].strip().split('、')) == sorted(native_source.STEMS)
assert not re.search(r'spl[01]\s*[-+*/]?=',native_source.source(fx/'rainbow-cake.jsfx'))
# A shared display must not pull the convolution engine into unrelated FX.
# Only top-level libraries belong to the catalog. Waffle has its own players.
used = {lib.name for name in modules for lib in native_source.libraries(name, (fx/name).read_text())}
shipped = {Path(path).name for path in files if Path(path).parent == Path("Effects") and path.endswith(".jsfx-inc")}
assert used == shipped, sorted(shipped ^ used)
print(len(used), 'shared libraries reachable from',len(modules),'products')

def dependents(library):
    return {name for name in modules if fx/library in
            native_source.libraries(name, (fx/name).read_text())}


assert dependents('capture.jsfx-inc') == {'truffle.jsfx','rice-pudding.jsfx'}
assert dependents('impulse.jsfx-inc') == {
    'madeleine.jsfx', 'glacerie.jsfx'}
for name in modules:
    source = native_source.source(fx / name)
    assert re.search(r'^options:.*gmem=PetitFoursTheme$',source,re.M), name
    assert '>-Theme' not in source and 'ui_local_theme' not in source, name
    label = native_source.product_name(Path(name).stem)
    if label in {"Patisserie", "Confiserie", "Glacerie", "Macaron", "Palmier", "Pastry Brush", "Muffin Tin", "Churro", "Cream Horn", "Rocky Road"}:
        gfx = source.split("@gfx")[-1]
        assert gfx.count("ui_edit_begin();") == gfx.count("ui_edit_end();") == 1, name
        assert gfx.index("ui_edit_begin();") < gfx.index("ui_begin(") < gfx.index("ui_edit_end();"), name
        assert "sliderchange(-1)" not in gfx, name
    assert source.splitlines()[0] == 'desc:'+native_source.DISPLAY_NAMES[Path(name).stem], name
    title = label.upper()
    if Path(name).stem in native_source.PHYSICAL:
        title = native_source.PHYSICAL[Path(name).stem].upper()+'","BONBON'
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
    for part, _ in native_source.dependencies(source):
        if not part: continue
        assert part.endswith('.jsfx-inc') and 'Effects/' + part in files, (name, part)
        check_functions((fx/part).read_text(), part)
    check_functions(source, name)
    if name in ('truffle.jsfx','rice-pudding.jsfx'):
        assert ('pf_grain_tick' in defined)==(name=='rice-pudding.jsfx'), name
        assert ('pf_sampler_tick' in defined)==(name=='truffle.jsfx'), name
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
        expected = (set(native_source.PHYSICAL)-{'bonbon-violin','bonbon-viola','bonbon-contrabass','bonbon-electric','bonbon-bass','bonbon-bow','bonbon-harpsichord','bonbon-harp','bonbon-strings','bonbon-saxophone','bonbon-kick','bonbon-snare','bonbon-hat','bonbon-cymbal'} if path.endswith('Octet.RPP')
                    else {'bonbon-violin','bonbon-viola','bonbon-cello'})
        assert len(tracks) == len(expected)
        for stem in expected:
            track, = [t for t in tracks if f'<JS "petit-fours/{stem}.jsfx"' in t]
            assert f'NAME "{native_source.product_name(stem)} / ' in track and ' 90 ' in track
    for ref in re.findall(r'<JS "([^"]+)"', project):
        if path=='Examples/Soundcheck.RPP' and ref=='analysis/loudness_meter':
            continue
        assert ref in {'petit-fours/' + name for name in modules}, (path, ref)
    for media in re.findall(r'^\s*FILE "([^"]+)"', project, re.M):
        assert 'Examples/'+media in files, (path, media)

# Only tracked libraries ship. Validate their decoded values and catalog order.
banks = {Path(name).stem for name in files if name.startswith('Effects/') and name.endswith('.rpl')}
assert banks <= modules
native_count = 0
catalog = readme.split('## FACTORY プリセット')[1].split('## Whisk')[0]
rows = re.findall(r'^\| ([\w ]+) \| (.+) \|$', catalog, re.M)[1:]
listed = dict(rows)
assert len(rows) == len(listed)
total = 0
for filename in sorted(modules):
    label = native_source.product_name(Path(filename).stem)
    body = native_source.host_sections(fx/filename)
    for lib, _ in native_source.dependencies(body):
        if not lib: continue
        body += '\n'+(fx/lib).read_text()
    names = [n for n in re.findall(r'ui_entry\("([^"]+)"',body) if n!='Init']
    if filename in ('muffin-tin.jsfx', 'pastry-brush.jsfx'):
        call = r'pattern_bank\(' + ('q' if filename=='muffin-tin.jsfx' else '1')
        names = list(re.search(call+r',"([^"]+)","([^"]+)"\);',body).groups())
    if filename in banks:
        assert not names and 'import preset.jsfx-inc' not in body
        names = list(native_source.preset_bank(fx/filename))
        native_count += len(names)
    if label =='Rocky Road':
        names = re.search(r'ui_popup\(\d+,\d+,"Init\|([^"]+)"',body)[1].split('|')
    if not names:
        continue
    total += len(names)
    row = listed.pop(label)
    assert names == row.split(', '), (label,names,row)
assert not listed, listed
print(len(banks), 'REAPER libraries,', native_count, 'native presets checked')
rack = re.search(r'"(Filter Bloom\|[^"]+)"',(fx/'glacerie-panel.jsfx-inc').read_text())[1]
presets = [n.split(' (')[0] for n in rack.split('|') if n and n!='Empty rack']
assert '、'.join(presets) in catalog

# Check names independent of the JSFX description and of the preset bank prefix.
def name_key(name):
    return ''.join(c for c in unicodedata.normalize('NFKD', name.casefold()) if c.isalnum())


decisions = {}
for line in (root/'Design/NamingDecision.md').read_text().splitlines():
    if line.startswith('| ') and '**' in line:
        role, title = line.split('|')[1:3]
        decisions.update(zip(re.split(' → | ＋ ', role.strip()),
                             re.split(' → | ＋ ', title.strip(' *'))))
assert len(decisions) == 93
roles = {role.casefold(): name for role, name in decisions.items()}
roles.update({'oscillator': decisions['基本波形素材'], 'stereo fx rack': decisions['ステレオ FX ラック'],
              'drum machine': decisions['ドラムマシン'], 'rack synth': 'Confiserie', 'modular synth': 'Patisserie'})
for title, stem, role, *_ in native_source.catalog:
    if stem in native_source.PHYSICAL:
        assert title == decisions['物理モデル（11 楽器共通）']+' '+native_source.PHYSICAL[stem]
    else:
        assert title == roles[role.casefold().removesuffix(' source')], stem
materials = [name for role, name in decisions.items() if role.endswith('素材')]
for host, slots in [('Confiserie', (1,2,5,7,8,9,10)), ('Patisserie', (1,7,8,18,19,20,21))]:
    parts = native_source.host_parts(host)
    assert [parts[i] for i in slots] == materials
for player in ('clip_player', 'clip_audio', 'clip_monitor'):
    assert re.fullmatch(r'desc:Petit Fours .+ - Waffle', (fx/'waffle'/player).read_text().splitlines()[0])
reserved = set(decisions.values()) | set(native_source.STEMS) | {'Petit Fours','Waffle'}
taken = {name_key(n) for n in reserved}
sounds = [s for _, values in rows for s in values.split(', ')] + presets
for sound in sounds:
    assert name_key(sound) not in taken, sound
    taken.add(name_key(sound))
print(len(sounds), 'distinct preset names, no product collisions')
assert f'全{len(modules)}種。Init を除く{total}種類の FACTORY プリセットと、{len(presets)}種類の共有ラックプリセット' in readme,total
print(len(demos),'projects,',total,'factory and',len(presets),'rack presets checked')
# PLINK indexes the compact parameter list, not the JSFX slider slots.
for demo_path in demos:
    for chain in (root/demo_path).read_text().split('<FXCHAIN')[1:]:
        sources = []
        for block in chain.split('<JS "petit-fours/')[1:]:
            src = native_source.source(fx/block.split('"')[0])
            sources.append(re.findall(r'^slider\d+:.*?>-(.*)$', src, re.M))
            for origin, offset, index in re.findall(r'PLINK 1 (\d+):(-?\d+) (\d+) 0', block):
                assert int(origin) == len(sources)-1+int(offset), demo_path
                assert sources[int(origin)][int(index)] in ('Out (%)','Tune (st)'), demo_path
# Both modulation demos target Blend and start in crossfade mode.
for song in ('Sesame','SugarYeast'):
    section=(root/'Examples'/(song+'.RPP')).read_text().split('<JS "petit-fours/hand-mixer.jsfx" ""')[1]
    assert section.split('>')[0].split()==['0','50','50','0']+['-']*60
    assert '<PROGRAMENV 0 0' in section.split('WAK')[0]
assert native_source.preset_bank(fx/'hand-mixer.jsfx')=={
    'Direct A':['0','100','0','1'], 'Parallel':['20','80','20','1'],
    'Center':['50','50','50','0'], 'Branch B':['100','50','50','0']}
# RPP PARAMBASE uses the target's native units. Zero adds two octaves to Tune.
demo=(root/'Examples/SugarKeys.RPP').read_text()
assert re.findall(r'<JS "petit-fours/([\w-]+)\.jsfx"',demo)==[
    'muffin-tin','cookie-cutter','kitchen-timer','measuring-spoon','cream-horn','cream-puff','macaron']
assert re.findall(r'<PROGRAMENV (\d+) 0\s+PARAMBASE (-?\d+)\s+PLINK 1 (\d+:-\d+) (\d+) 0',demo)==[
    ('0','0','0:-1','1'),('0','0','2:-1','3'),('1','0','0:-3','1'),
    ('1','-24','1:-3','6'),('0','0','3:-2','4')]
demo=(root/'Examples/Sesame.RPP').read_text()
assert re.findall(r'<JS "petit-fours/([\w-]+)\.jsfx"',demo)==['muffin-tin','cream-horn','egg-separator','creme-brulee','whisk','hand-mixer']
assert re.findall(r'PLINK 1 (\d+):-1 (\d+) 0',demo)==[('0','1'),('4','4')]
wafer=struct.unpack('<68f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert wafer[:4]==(2,0,0,8) and [round(50*(v+1)) for v in wafer[4:12]]==[10,85,35,60,15,95,45,70]
demo=(root/'Examples/SugarYeast.RPP').read_text()
assert re.findall(r'<JS "petit-fours/([\w-]+)\.jsfx"',demo)==['butter','cream-horn','egg-separator','creme-brulee','piping-bag','hand-mixer']
assert re.findall(r'PLINK 1 (\d+):-1 (\d+) 0',demo)==[('0','4'),('4','4')]
demo = (root/'Examples/GingerSnap.RPP').read_text()
assert demo.index('macaron.jsfx') < demo.index('glacerie.jsfx')
patch=struct.unpack('<584f',base64.b64decode(demo.split('<JS_SER')[1].split('>')[0]))
assert patch[0:2]==(4,0) and patch[296:320:6]==(1,2,3,4)
assert [menu[int(t)-1] for t in patch[8:56:12]]==['Gingersnap','Whoopie Pie','Mousse','Mud Pie']
assert [patch[i] for i in (11,26,38,50)]==[1,2,3,4]
for project, kit in [('Biscuit',0), ('Soundcheck',0)]:
    demo = (root/'Examples'/f'{project}.RPP').read_text()
    _, drums = demo.split('<JS "petit-fours/macaron.jsfx"')
    settings = list(map(float, drums.splitlines()[1].split()))
    assert settings[10]==kit and settings[14]==(project=='Biscuit'), project
    if project=='Soundcheck':
        assert settings[16:]==[2,1]+[0]*8
        assert re.findall(r'<JS "petit-fours/([\w-]+)\.jsfx"',demo)==['macaron','shortbread','hummingbird-cake','blancmange','rainbow-cake']
        assert demo.count('<JS "analysis/loudness_meter"')==1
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
for name in ('pastry-brush','muffin-tin','sugar-plum','baklava'):
    dsp,gui=native_source.source(fx/(name+'.jsfx')).split('@gfx')
    def writes(code):
        return set(re.findall(r'\b(\w+)\s*[+*/-]?=(?!=)',code))
    shared=writes(dsp.split('@block')[-1])&writes(gui)
    assert not shared,(name,shared)
for name in ('sugar-plum','baklava',*native_source.PHYSICAL,'butter','piping-bag','thermometer','decorating-pen','truffle','rice-pudding','pastry-brush','muffin-tin','cookie-cutter','kitchen-timer','measuring-spoon','sugar-shaker','kitchen-scale','cream-puff','egg-separator','hand-mixer','macaron','fudge','fortune-cookie','fondant','brownie','ribbon-candy','jelly','honeycomb-toffee','crepe-suzette','flan','swiss-roll','banana-split','whoopie-pie','souffle','mousse','gingersnap','battenberg','mud-pie','sandwich-cookie',*(native_source.STEMS[n] for n in menu[32:])):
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
