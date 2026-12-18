"""Validate the Charlotte bank and build a self-contained MIDI demo with --demo."""
from pathlib import Path
import native_source
import scores
import base64
import math
import struct
import textwrap
import re
import sys
root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
s = native_source.source(fx / 'charlotte.jsfx')
bank = (fx / 'charlotte-bank.jsfx-inc').read_text()
for name in re.findall(r'^import (.+)',s,re.M):
    assert (fx/name).exists()
params = re.findall(r'^slider(\d+):([^<\n]+)<([^,]+),([^,]+),([\d.]+)',s,re.M)
assert [int(r[0]) for r in params] == list(range(1,50))
assert "slider40:0<0,1,1{Chocolat,Whipped Cream}>-Theme" in s
for i in range(1,9):
    assert f"slider{40+i}:0<0,100,0.1>-Macro {i}" in s
midi = (fx/'midi.jsfx-inc').read_text()
assert 'event_limit=pf_next_cell=pf_midi_end()' in midi and 'write_at < event_limit' in midi
assert 'patch=pf_reserve(pf_box_size());' in s
# Account for every reservation, including expressions such as named_drag's
# 9*40. Fail on new unknown expressions instead of silently dropping a buffer.
stack = (fx/'recipe-stack-rows.jsfx-inc').read_text()
width = max(8, 1+max(map(int,re.findall(r'^generator\(\d+,"[^"]+",(\d+),',stack,re.M))))
banks = re.findall(r'^table_entry\((\d+),',(fx/'recipe-tables.jsfx-inc').read_text(),re.M)
box = (fx/'assort.jsfx-inc').read_text()
header,slots,stride = map(int,re.search(r'function pf_box_cells\(\) \((\d+)\+(\d+)\*(\d+);',box).groups())
assert f'function pf_slot(st,id) (st+{header}+id*{stride};' in box and slots==24
ir_start = int(re.search(r'function pf_ir_pool\(\) \((\d+);',(fx/'impulse.jsfx-inc').read_text())[1])
sizes = {'pf_box_size()':1856, 'pf_stack_size()':824, 'pf_groups_size()':118,
         '2*pf_stack_watch_size()':2*(1+16*48), 'pf_box_cells()':header+slots*stride,
         'pf_table_cells()':(1+max(map(int,banks)))*25*5*129,
         '<? printf("%d",21*row_cells); ?>':21*(1+8*width)}
expanded=s
for expr,size in sizes.items():
    expanded=expanded.replace('pf_reserve('+expr+')',f'pf_reserve({size})')
layout = []
for name,expr in re.findall(r'(\w+)\s*=\s*pf_reserve\((.*?)\);',expanded):
    assert re.fullmatch(r'\d+(?:\s*\*\s*\d+)*',expr), (name,expr)
    layout.append((name,math.prod(map(int,expr.split('*')))))
assert len(layout)==s.count('pf_reserve(')
assert [k for k,n in layout[:7]] == ['grid','via','shapes','rates','synced','env_params','mods']
assert sum(n for k,n in layout[:7]) == 812 and layout[7:10]==[('patch',1856),('lane',824),('groups',118)]
free_cells=ir_start-(512+32768*4+sum(n for k,n in layout))
assert free_cells>=0, free_cells
print(f'Charlotte: {len(layout)} reservations, {free_cells} cells free before IR pool')
assert s.count('file_mem(0,pf_midi_end(),812)') == 2
assert 'fmt_version==7' in s and 'file_mem(0,pf_midi_end(),812)!=812' in s
patches = {}
maps = {}
def performance(name, body, values):
    grid = [0]*160
    recipe = re.findall(r'charlotte_perform\(([^)]+)\)',body)
    if name == 'Init':
        assert not recipe
        return grid
    assert len(recipe)==1, name
    tone,reso,a,b,width = map(int,recipe[0].split(','))
    grid[80] = tone
    grid[119] = -100
    if values[0] == values[6] == '0':
        assert width == b == 0 and 0 < int(values[26])+a < 100
        grid[91],grid[108] = reso,a
    else:
        assert width > 0 and a*b < 0
        assert 0 < int(values[2])+a <= 100 and 0 < int(values[8])+b <= 100
        assert -100 <= int(values[3])-width < int(values[9])+width <= 100
        grid[81],grid[94],grid[95],grid[106],grid[107] = reso,a,b,-width,width
    assert all(-100 <= x <= 100 for x in grid)
    assert all(any(grid[i:i+10]) for i in range(80,120,10))
    assert not any(grid[120:])
    return grid

def serialized(name):
    vals=patches[name]
    order=[i for i,j in [(1,0),(2,6),(3,26)] if float(vals[j])]+[4]
    return encode_state(maps[name],order=[] if name=='Init' else order)

def encode_state(grid,fx_patch=(),order=(1,2,4),rows=None,tail=(),groups=None,layers=None,osc=None):
    assert len(grid)<=812
    lane=list(order)+[0]*(184-len(order))
    for i in order:
        if i>=6:
            assert rows and i in rows
            continue
        lane[16+8*(i-1):16+8*i]=[[1,3,0,50,0,1,9,1],[2,20,3800,1,0,0,0,1],
                                  [3,2400,18,0,100,0,0,1],[4,0,0,0,0,0,0,1]][max(0,i-2)]
    for i,row in (rows or {}).items():
        assert i>=6 and len(row)==8
        lane[16+8*(i-1):16+8*i]=row
    values=[7]+grid+[0]*(812-len(grid))+list(fx_patch or [4]+[0]*339+[1]*4+[0]*240)+lane+list(tail)
    if groups is not None:
        assert len(values)==2149 and len(groups)==118
        values[0]=9
        values+=groups
    if layers is not None:
        synth,fx=layers
        assert len(values)==2267 and len(synth)==480 and len(fx)==864
        values[0]=10
        values+=synth+fx
    if osc is not None:
        assert len(values)==3611 and len(osc)==84
        values[0]=11
        values+=osc
    payload = struct.pack(f'<{len(values)}f',*values)
    lines = textwrap.wrap(base64.b64encode(payload).decode(),128)
    return '      <JS_SER\n'+''.join('        '+x+'\n' for x in lines)+'      >'


for name,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',bank,re.S):
    rows = re.findall(r'charlotte_(\w+)_params\(([^)]+)\)',body)
    assert [k for k,v in rows] == ['osc','osc','filter','env','env','motion']+['route']*4
    values = ','.join(v for k,v in rows).split(',')
    assert len(values)==39
    for v,(i,default,lo,hi,inc) in zip(values,params):
        assert float(lo)<=float(v)<=float(hi),(name,i,v)
        tick=(float(v)-float(lo))/float(inc)
        assert abs(tick-round(tick))<1e-6,(name,i,v)
    assert name not in patches and values not in patches.values()
    maps[name]=performance(name,body,values)
    patches[name]=values
assert patches['Init']==[p[1] for p in params[:39]]
assert len(patches)==31
songs=['Pad - Peppermint','Pluck - Lime','Bass - Cocoa']
def project():
    intro,*tracks=(root/'Examples/Sprout.RPP').read_text().split('  <TRACK\n')
    assert len(tracks)==3
    for i,(track,name) in enumerate(zip(tracks,songs)):
        track=re.sub('NAME "[^"]+"',f'NAME "0{i+1}  {name}"',track)
        state=' '.join(patches[name]+['0']*9+['-']*16)
        track=track[:track.index('      BYPASS')]+f'''      BYPASS 0 0 0
      <JS "petit-fours/charlotte.jsfx" ""
        {state}
      >
{serialized(name)}
      WAK 0 0
    >
'''+track[track.index('    <ITEM'):]
        if not i:
            track=track.replace('SHOW 0','SHOW 1')
        intro+='  <TRACK\n'+track
    return scores.arrange("CharlotteGarden",intro)
def expression(rack_state=None,rack_only=False):
    # Init with a playable wheel crescendo, independent of the factory bank.
    params = patches['Init'].copy()
    if rack_only:
        params[0]=params[6]='0'
        assert params[26]=='0'
    params[24:26] = ['5.25','1']
    depths = [0]*220
    via = [0]*140
    depths[2] = depths[3] = 3   # 36 cents at full wheel
    via[2] = via[3] = 6
    depths[10],via[10] = 32,13  # LFO B cutoff via Macro 5
    state = ' '.join(params+['0']*9+['-']*16)
    chunk = encode_state(depths+via+[0,1])
    name = 'Wheel vibrato and Macro 5 pulse'
    if rack_state:
        name = 'Rack - C x E and H'
        chunk = rack_state
    return f'''<REAPER_PROJECT 0.1 "7.35/OSX-arm64" 0
  TEMPO 100 4 4
  <TRACK
    NAME "Charlotte - {name}"
    VOLPAN 0.72 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      DOCKED 0
      BYPASS 0 0 0
      <JS "petit-fours/charlotte.jsfx" ""
        {state}
      >
{chunk}
      WAK 0 0
    >
    <ITEM
      POSITION 0
      LENGTH 9.6
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
      >
    >
  >
>
'''

def rack_demo():
    # Sparse slots C, E and H. E controls C's filter sweep, H moves the
    # oscillators in opposite directions. The original A/B remain free.
    depths, via = [0]*220, [0]*140
    depths[160], via[80] = 46, 19
    depths[216], depths[217] = 45, -45
    shapes = [0,0,1,0,0,0,0,0]
    rates = [1,0,8,0,0,0.33]
    sync = [1,0,1,0,0,0]
    state = encode_state(depths+via+shapes+rates+sync)
    return expression(state)

def envelope_demo(parfait=False):
    # Env C opens the filter, Env D fades in vibrato on both oscillators.
    depths, via = [0]*220, [0]*140
    depths[160], depths[2], depths[3] = 48, 3, 3
    via[2] = via[3] = 18
    payload = depths+via+[0]*8+[-1,-1]+[0]*10
    payload += [220,560,22,300,870,400,82,240]+[0]*16
    fx_patch = []
    if parfait:
        # Macro 1 opens the synth filter and increases Ripple's wet mix.
        payload[80] = 42
        fx_patch = [0]*584
        fx_patch[0] = 4
        fx_patch[8:20] = [2,0,0.52,0,0,0.6,0,0,0.08,1,0.62,1]
        fx_patch[296] = 1
        fx_patch[340:344] = [1]*4
    song = expression(encode_state(payload,fx_patch)).replace('Rack - C x E and H','Petals - two envelopes')
    return song

def check_demo(path,template):
    song=scores.arrange(path.stem,template)
    if '--demo' in sys.argv and (not path.exists() or path.read_text()!=song):
        path.write_text(song)
    assert path.read_text()==song

petals = root/'Examples/CharlottePetals.RPP'
check_demo(petals,envelope_demo())


def mosaic_demo():
    # C clocks new noise values. D and E are mixed by F. G samples E and
    # H multiplies F by a macro for a second, performable route.
    import math
    depths, via = [0]*220, [0]*140
    depths[166],depths[167] = -26,26
    # Macro 5 also gates both oscillators on positive Step D accents.
    depths[179],via[99] = -100,13
    depths[190],depths[201],depths[215] = 44,12,35
    def module(kind,a=0,b=0,op=0,points=()):
        return [kind,a,b,op]+list(points)+[0]*(64-len(points))
    steps = [1,-.6,0,.65,-.35,.3,-.7,.6]
    curve = [.6*math.sin(i*math.pi/32)+.35*math.sin(i*math.pi/8) for i in range(64)]
    mods = (module(1)+module(2,op=8,points=steps)+module(3,op=64,points=curve)
            +module(4,18,19,5)+module(1,19)+module(4,20,13))
    data = depths+via+[0]*8+[2,.25,4,1,.75,1]+[0,1,1,0,1,0]+[0]*24+mods
    return expression(encode_state(data)).replace('Rack - C x E and H','Mosaic - play Macro 5')

mosaic=root/'Examples/CharlotteMosaic.RPP'
check_demo(mosaic,mosaic_demo())


def orchard_demo():
    # No fixed oscillator or noise. The two rack oscillators are the only
    # sound sources. D plays semitone offsets, E pans C and F opens it.
    import math
    def slot(*args):
        return list(args)+[0]*(68-len(args))
    steps = [0,7,12,7,3,10,7,15]
    mods = (slot(5,18,20,19,2,0,0,0,12,56,72)
            +slot(2,0,0,8,*(x/12 for x in steps))
            +slot(3,0,0,64,*(math.sin(i*math.pi/32) for i in range(64)))
            +slot()+slot(5,0,13,0,1,-12,22,0,12,45,50)+slot())
    data = [0]*368+[1,.5,4,-1,1,0]+[0,1,1,0,0,0]+[0]*12+[130,500,74,350]+[0]*8+mods
    return expression(encode_state(data,order=(5,4)),rack_only=True).replace('Rack - C x E and H','Orchard - Macro 5 sub')

orchard=root/'Examples/CharlotteOrchard.RPP'
check_demo(orchard,orchard_demo())


rack = root/'Examples/CharlotteRack.RPP'
check_demo(rack,rack_demo())


motion = root/'Examples/CharlotteExpression.RPP'
check_demo(motion,expression())


demo=root/'Examples/CharlotteGarden.RPP'
if '--demo' in sys.argv:
    demo.write_text(project())
assert demo.read_text()==project()
def parfait_demo():
    # Eight bars. The oscillator rack answers a slowly opening pad.
    header='<REAPER_PROJECT 0.1 "7.35/OSX-arm64" 0\n  TEMPO 100 4 4\n'
    for i,(source,name,level) in enumerate([(envelope_demo(parfait=True),"Petals",0.32),
                                            (orchard_demo(),"Orchard",0.42)]):
        track=source[source.index('  <TRACK'):].removesuffix('>\n')
        track=re.sub('NAME "[^"]+"',f'NAME "Parfait / {name}"',track)
        track=track.replace('VOLPAN 0.72',f'VOLPAN {level}').replace('LENGTH 9.6','LENGTH 19.2')
        params=track.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
        values=params.split()
        if i:
            track=track.replace('SHOW 1','SHOW 0')
            values[44]='48'  # Macro 5 brings in the lower oscillator.
        else:
            values[40]='52'
            values[48]='100'
        track=track.replace(params,' '.join(values))
        header+=track
    return header+'>\n'

parfait=root/'Examples/CharlotteParfait.RPP'
check_demo(parfait,parfait_demo())

def pollen_demo():
    # C feeds D and E but is not mixed directly. F fades the modulator.
    def slot(*cells):
        return list(cells)+[0]*(68-len(cells))
    mods=(slot(5,0,20,0,1,12,0,0,0,48,0,0,0,1)
          +slot(5,0,0,0,1,0,42,-35,0,0,0,1,1)
          +slot(5,0,0,0,1,7,46,35,0,0,0,1,2)
          +slot()+slot()+slot())
    data=[0]*368+[1,1,1,-1,0,0]+[0]*6+[0]*12+[8,760,14,310]+[0]*8+mods
    return expression(encode_state(data,order=(5,4)),rack_only=True).replace('Rack - C x E and H','Pollen - phase and ring')

pollen=root/'Examples/CharlottePollen.RPP'
check_demo(pollen,pollen_demo())

def pollen_gen_demo():
    grid=[0]*812
    grid[371]=-1
    grid[392:396]=[8,760,14,310]
    grid[194]=48  # F drives Osc A level.
    osc=[0]*84
    osc[3]=1
    osc[4:8]=[1,1,100,0]
    osc[20:24]=[1,2,100,0]
    state=encode_state(grid,order=(1,2,6,4),rows={6:[1,1,7,46,35,1,9,1]},
                       tail=[0]*568,groups=[0]*22+[10,450,65,350,0,0]*16,
                       layers=([0]*480,[0]*864),osc=osc)
    song=expression(state,True).replace('Rack - C x E and H','Pollen GEN - phase and ring')
    params=song.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
    return song.replace(params,'1 12 0 0 1 9 1 0 42 -35 1 9 '+' '.join(params.split()[12:]))

pollen_gen=root/'Examples/CharlottePollenGen.RPP'
check_demo(pollen_gen,pollen_gen_demo())


def ribbon_demo():
    # One clock drives wavetable position, the synth filter and post-voice Sift.
    rack=[0]*584
    rack[0]=4
    rack[8:20]=[1,0,0.56,10,0.34,0.32,11,0.16,1,0,0,1]
    rack[296]=1
    rack[320:329]=[2,7/63,0,4,7/63,0,3,31/63,0]
    rack[340:344]=[1]*4
    mods=[0]*408
    mods[:12]=[2,0,0,8,1,-0.45,0.35,-0.6,0.72,0.1,-0.4,0.55]
    mods[68:72]=[4,9,1,0]
    mods[136:204]=[3,0,0,64]+[1-abs(2*i/32-2) for i in range(64)]
    state=encode_state([],rack,(6,4),{6:[6,43,0,70,0,0,0,1]},[10,0.46]+[0]*94+mods)
    song=expression(state,True).replace('Rack - C x E and H','Ribbon / Ratio B')
    params=song.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
    v=params.split()
    v[12:20]=['3600','16','0','-10','6','410','73','170']
    v[27:30]=['10','0','22']
    v[40]='78'
    v[48]='100'
    drums=(root/'Examples/Marbling.RPP').read_text().split('  <TRACK\n')[-1]
    return song.replace(params,' '.join(v)).removesuffix('>\n')+'  <TRACK\n'+drums

ribbon=root/'Examples/CharlotteRibbon.RPP'
check_demo(ribbon,ribbon_demo())
def duo_demo():
    # A short ceramic strike through Sift over a slowly blooming wavetable.
    groups=[0]*22+[10,450,65,350,0,0]*16
    groups[7]=1
    groups[27]=-22
    groups[28:34]=[155,640,72,1150,-3,20]
    rows={6:[8,0,90,0,0,0,0,1],7:[6,28,0,46,0,0,0,1]}
    links=[0]*160
    links[10:12]=[1,0.55]
    state=encode_state([],order=(6,4,7),rows=rows,tail=links+[0]*408,groups=groups)
    song=expression(state,True).replace('Rack - C x E and H','Duo / A Cup + B Cinnamon')
    params=song.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
    v=params.split()
    v[12:20]=['5200','12','0','-10','1','145','0','60']
    v[40]='35'
    drums=(root/'Examples/Marbling.RPP').read_text().split('  <TRACK\n')[-1]
    return song.replace(params,' '.join(v)).removesuffix('>\n')+'  <TRACK\n'+drums

duo=root/'Examples/CharlotteDuo.RPP'
check_demo(duo,duo_demo())
def sorbet_demo():
    # Independent note clocks sweep Cinnamon and open Sift. Integer
    # breakpoints keep the curve reproducible after a float32 round-trip.
    data=[0]*812
    data[160]=46
    data[368]=1.5
    data[374]=1
    data[404:408]=[3,0,3,64]
    peaks=[16,4,-8,-14,2,-6,-12,-15,-16,-16,-15,-16,-16,-16,-15,-9,16]
    for j in range(64):
        k,r=divmod(j,4)
        data[408+j]=((4-r)*peaks[k]+r*peaks[k+1])/64
    links=[23,0.75]+[0]*158
    state=encode_state(data,order=(6,4),rows={6:[6,8,0,57,0,0,0,1]},
                       tail=links+[0]*408,groups=[0]*22+[10,450,65,350,0,0]*16)
    song=expression(state,True).replace('Rack - C x E and H','Sorbet / Draw C - Note vs Free')
    params=song.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
    v=params.split()
    v[12:20]=['980','19','0','-10','4','490','70','410']
    drums=(root/'Examples/Marbling.RPP').read_text().split('  <TRACK\n')[-1]
    return song.replace(params,' '.join(v)).removesuffix('>\n')+'  <TRACK\n'+drums

sorbet=root/'Examples/CharlotteSorbet.RPP'
check_demo(sorbet,sorbet_demo())
def glaze_demo():
    # Cup scrub is unpitched. Cinnamon carries the harmony below it.
    rack=[0]*584
    rack[0]=4
    rack[8:20]=[1,0,0.48,9,0.18,0.24,0,0,1,0,0,1]
    rack[296]=1
    rack[320:323]=[1,0.34,0]
    rack[340:344]=[1]*4
    rows={6:[8,0,35,0,4,0,32,1],7:[6,28,0,45,0,0,0,1]}
    links=[0]*160
    links[8:10]=[9,0.16]
    synth,fx=[0]*480,[0]*864
    synth[24:30]=[17,0.34,1,-0.12,19,0.10]
    fx[:2]=[1,0.25]
    state=encode_state([],rack,(6,7),rows,links+[0]*408,
                       [0]*22+[10,450,65,350,0,0]*16,(synth,fx))
    song=expression(state,True).replace('Rack - C x E and H','Glaze / Scrub + Sift')
    params=song.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
    v=params.split()
    v[15:24]=['-12','5','380','64','290','75','460','18','300']
    v[40]='32'
    v[48]='100'
    drums=(root/'Examples/Marbling.RPP').read_text().split('  <TRACK\n')[-1]
    return song.replace(params,' '.join(v)).removesuffix('>\n')+'  <TRACK\n'+drums

glaze=root/'Examples/CharlotteGlaze.RPP'
check_demo(glaze,glaze_demo())
def prism_demo():
    # Macro 1 opens the first low-pass and lowers the second high-pass.
    grid=[0]*220
    grid[80]=62
    # Macro 2 fades in the octave and air while opening the stereo image.
    grid[94:99]=[-16,26,-50,50,7]
    links=[1,-0.55]+[0]*158
    state=encode_state(grid,order=(1,2,3,4,6),
                       rows={6:[3,960,18,2,100,0,0,1]},
                       tail=links+[0]*408,groups=[0]*22+[10,450,65,350,0,0]*16,
                       layers=([0]*480,[0]*864))
    song=expression(state).replace('Rack - C x E and H','Prism / Two Sifts')
    params=song.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
    v=params.split()
    v[3]='0'
    v[6:10]=['2','12','0','0']
    v[12:15]=['760','24','0']
    v[27:30]=['3','0','15']
    v[40]='50'
    v[4:6]=['2','8']
    v[15:24]=['-8','4','290','58','135','6','270','12','160']
    def effect(name,params):
        return f'''      BYPASS 0 0 0
      <JS "petit-fours/{name}.jsfx" ""
        {params}
      >
      WAK 0 0
'''
    def backing(name,level,pan,chain):
        return f'''  <TRACK
    NAME "{name}"
    VOLPAN {level} {pan} -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW 0
      LASTSEL 0
      DOCKED 0
{chain}    >
    <ITEM
      POSITION 0
      LENGTH 48
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
      >
    >
  >
'''
    sections=['Pickup','Prism','Lift','Half time','Full band','Last call']
    markers=''.join(f'  MARKER {i+1} {8*i} "{name}" 0 0 1 B 0 0\n'
                    for i,name in enumerate(sections))
    song=song.replace('TEMPO 100 4 4\n','TEMPO 120 4 4\n  ZOOM 21 0 0\n'+markers)
    song=song.replace('LENGTH 9.6','LENGTH 48').replace(params,' '.join(v))
    song=song.replace('      WAK 0 0\n','      WAK 0 0\n'+effect('popcorn','3 28 3900 100 19 0'))
    bass=effect('sprout','2 2 19 600 13 1.8 3 175 66 68 -6 0 4 0 0')
    keys=effect('sprout','1 11 0 940 13 1.4 8 180 26 165 -16 1 4 28 0')
    room=effect('mousse','19 1.9 4500 24 0')
    drums=effect('biscuit','95 82 60 48 48 77 71 59 46 47 0 0 -8 0 0 0 1 1 2')
    return (song.removesuffix('>\n')+backing('Sprout / Bass',0.82,0,bass)
            +backing('Sprout / Chops',0.65,-0.13,keys+room)
            +backing('Biscuit / Backbeat',0.8,0,drums)+'>\n')

prism=root/'Examples/CharlottePrism.RPP'
check_demo(prism,prism_demo())
print('31 patches and fourteen Charlotte demos verified')



def read_states(text):
    for chunk in re.findall(r'<JS_SER(.*?)>',text,re.S):
        buf = base64.b64decode(chunk)
        yield list(struct.unpack(f'<{len(buf)//4}f',buf))

shared,=read_states(ribbon.read_text())
assert len(shared)==2085 and shared[1397:1399]==[6,4]
assert shared[1581]==shared[813+11]==10 and shared[1745:1749]==[4,9,1,0]
# Macro 5 is source 13. Check the two indirect links in the shipped patch.
mosaic_state, = read_states(mosaic.read_text())
payload = mosaic_state[1:]
assert payload[17*10+9] == -100 and payload[220+9*10+9] == 13
assert payload[404+5*68:404+5*68+4] == [4,20,13,0] and payload[215] == 35
assert max(payload[404+68+4:404+68+12]) == 1

for example in (demo,motion,rack,petals,mosaic,orchard,parfait,pollen):
    states=list(read_states(example.read_text()))
    assert len(states)==(3 if example==demo else 2 if example==parfait else 1)
    for i,v in enumerate(states):
        assert v[0]==7 and len(v)==1581
        if example==parfait and i==0:
            fx=v[813:1397]
            assert len(fx)==584 and fx[0]==4 and fx[296]==1
            assert v[81]==42 and fx[8]==2 and fx[17]==1 and abs(fx[18]-0.62)<1e-6
        else:
            assert v[813]==4
        assert v[1397] in (1,3,5)
wheel,=read_states(motion.read_text())
assert wheel[221+2]==6 and wheel[221+10]==13 and wheel[361+1]==1
def current_state(v):
    if v[0] in (10,11,12):
        return v
    if v[0]==7:
        v=v+[0]*(2085-len(v))
        links=sum((v[i:i+6]+[0]*4 for i in range(1581,1677,6)),[])
        v=[8]+v[1:1581]+links+v[1677:]
    if v[0]==8:
        v=v+[0]*(2149-len(v))+[0]*22+[10,450,65,350,0,0]*16
    else:
        assert v[0]==9
    return [10]+v[1:2267]+[0]*1344+v[2267:]

for path in (ribbon,duo,sorbet,prism,glaze):
    state,=read_states(path.read_text())
    migrated=current_state(state)
    assert len(migrated)==3611 and current_state(migrated)==migrated
    if path!=glaze:
        assert not any(migrated[2267:])
assert migrated[1589]==migrated[824]==9
assert migrated[2291:2297:2]==[17,1,19] and migrated[2747:2749]==[1,0.25]
assert migrated[2292]>0 and migrated[2294]<0 and migrated[2296]>0

if '--check-links' in sys.argv:
    # Save the GUI fixture after its last frame, reopen with Charlotte, then resave.
    saved = Path(sys.argv[sys.argv.index('--check-links')+1])
    state, = read_states(saved.read_text())
    assert len(state)==3699 and state[0]==12 and state[1397:1401]==[6,4,7,0]
    assert state[3695:]==[45,3,0,0] and state[1742:1744]==[90,3] and state[1135]==2
    assert state[2149:2171]==[0]*7+[1]+[0]*14
    assert state[2177:2183]==[188,450,65,350,0,0]
    assert state[1591:1593]==[17,0.25] and state[1133]==1
    assert state[405:410]==[3,90,3,64,-0.5] and state[1593:1595]==[23,0.25]
    assert state[2297:2303]==[1,0.25,9,0.25,0,0]
    print('Group B attack, Cinnamon Mod ADSR and shared LFO retained')
if '--check-shared' in sys.argv:
    # Save Assort QA and charlotte_gui.py --shared together after both finish.
    saved = Path(sys.argv[sys.argv.index('--check-shared')+1])
    standalone, synth = read_states(saved.read_text())
    assert len(standalone)==1856 and len(synth)==3611
    embedded = synth[813:1397] + synth[1741:2149] + synth[2747:3611]
    assert standalone[:3]==embedded[:3] and standalone[4:]==embedded[4:]
    assert standalone[320:329:3]==[2,4,3] and standalone[652:656]==[4,9,1,0]
    assert standalone[11]==10 and standalone[14]==11 and standalone[992]==2
    assert synth[1601:1603]==[standalone[11],0.25]
    print('Shared Mille Stripe modulation verified')
if '--check-rack' in sys.argv:
    saved = Path(sys.argv[sys.argv.index('--check-rack')+1])
    original = root/'Examples'/saved.name
    assert original in (demo,motion,rack,petals,mosaic,orchard,parfait,pollen,pollen_gen,ribbon,duo,sorbet,glaze,prism) and not saved.samefile(original)
    expected = [current_state(v) for v in read_states(original.read_text())]
    actual=list(read_states(saved.read_text()))
    if original in (ribbon,duo,sorbet,glaze,prism):
        # REAPER adds Biscuit's initial pattern to the MIDI drum track.
        assert len(actual)==2 and len(actual.pop())==160
    assert expected and actual==expected
    print(saved.name, 'rack state verified')

# Render this temporary RPP as a master mix without normalization, 48 kHz PCM.
# Each patch has its own three seconds. All Sound Off isolates the tail.
def audition():
    song = '<REAPER_PROJECT 0.1 "7.35/OSX-arm64" 0\n  SAMPLERATE 48000 1 0\n  TEMPO 120 4 4\n'
    for idx,(name,values) in enumerate(patches.items()):
        state=' '.join(values+['0']+['-']*24)
        key=45 if name.startswith('Bass') else 60
        song+=f'''  <TRACK
    NAME "{name}"
    VOLPAN 0.8 0 -1 -1 1
    MAINSEND 1 0
    <FXCHAIN
      SHOW {int(idx==1)}
      LASTSEL 0
      DOCKED 0
      BYPASS 0 0 0
      <JS "petit-fours/charlotte.jsfx" ""
        {state}
      >
{serialized(name)}
      WAK 0 0
    >
    <ITEM
      POSITION {idx*3}
      LENGTH 3
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        E 0 90 {key:02x} 60
        E 960 90 {key+7:02x} 48
        E 480 b0 01 50
        E 480 80 {key:02x} 00
        E 480 80 {key+7:02x} 00
        E 2880 b0 78 00
        E 480 b0 7b 00
      >
    >
  >
'''
    return song+'>\n'

if '--audition' in sys.argv:
    out=Path(sys.argv[sys.argv.index('--audition')+1])
    with out.open('x') as f:
        f.write(audition())

if '--check-wav' in sys.argv:
    import wave
    with wave.open(sys.argv[sys.argv.index('--check-wav')+1]) as wav:
        rate=wav.getframerate()
        width=wav.getsampwidth()
        assert wav.getnchannels()==2 and width in (2,3)
        for name in patches:
            audio=wav.readframes(rate*3)
            assert len(audio)==rate*6*width
            # Read the top 16 bits of every eighth stereo frame.
            def peak(data):
                return max(abs(int.from_bytes(data[i:i+2],'little',signed=True))
                           for i in range(width-2,len(data),width*16))
            left=peak(audio)
            right=peak(audio[width:])
            if name=="Init":
                assert left==right==0
                continue
            assert min(left,right)>20 and max(left,right)<32767,(name,left,right)
            assert peak(audio[-rate*width//4:])<8,name
            print(name,left,right)
