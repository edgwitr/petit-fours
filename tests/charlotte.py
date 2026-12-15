"""Validate the Charlotte bank and build a self-contained MIDI demo with --demo."""
from pathlib import Path
import base64
import struct
import textwrap
import re
import sys
root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
s = (fx / 'charlotte.jsfx').read_text()
bank = (fx / 'charlotte-bank.jsfx-inc').read_text()
for name in re.findall(r'^import (.+)',s,re.M):
    assert (fx/name).exists()
params = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',s,re.M)
assert [int(r[0]) for r in params] == list(range(1,49))
assert "slider40:0<0,1,1{Chocolat,Whipped Cream}>-Theme" in s
for i in range(1,9):
    assert f"slider{40+i}:0<0,100,0.1>-Macro {i}" in s
midi = (fx/'midi.jsfx-inc').read_text()
assert 'event_limit=pf_next_cell=pf_midi_end()' in midi and 'write_at < event_limit' in midi
layout = re.findall(r'(\w+)=pf_reserve\((\d+)\)',s)
assert [k for k,n in layout[:7]] == ['grid','via','shapes','rates','synced','env_params','mods']
assert sum(int(n) for k,n in layout[:7]) == 812 and layout[7][0]=='bias'
assert 512+32768*4+sum(int(n) for k,n in layout) <= 8388608
assert s.count('file_mem(0,pf_midi_end(),812)') == 2
assert 'fmt_version==5' in s and 'file_mem(0,pf_midi_end(),812)!=812' in s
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
    return encode_state(maps[name])

def encode_state(grid):
    assert len(grid)<=812
    values=[5]+grid+[0]*(812-len(grid))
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
    return intro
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
    events = []
    for note in [57,60,64,59]:
        events.extend(['        E 0 b0 01 00',f'        E 0 90 {note:02x} 58'])
        for i in range(1,33):
            events.append(f'        E {960 if i==1 else 60} b0 01 {round(i*127/32):02x}')
        events.extend([f'        E 720 80 {note:02x} 00','        E 300 b0 01 00'])
    name = 'Wheel vibrato and Macro 5 pulse'
    if rack_state:
        name = 'Rack - C x E and H'
        chunk = rack_state
        events = []
        for note in [57,64,60,67]:
            events.extend([f'        E 0 90 {note:02x} 58',f'        E 3540 80 {note:02x} 00','        E 300 b0 01 00'])
    midi = '\n'.join(events)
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
{midi}
        E 0 b0 7b 00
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

def envelope_demo():
    # Env C opens the filter, Env D fades in vibrato on both oscillators.
    depths, via = [0]*220, [0]*140
    depths[160], depths[2], depths[3] = 48, 3, 3
    via[2] = via[3] = 18
    payload = depths+via+[0]*8+[-1,-1]+[0]*10
    payload += [220,560,22,300,870,400,82,240]+[0]*16
    song = expression(encode_state(payload)).replace('Rack - C x E and H','Petals - two envelopes')
    events = []
    for chord in [(57,60,64),(53,57,64),(55,59,62),(52,59,64)]:
        for i,note in enumerate(chord):
            events.append(f'        E {360 if i else 0} 90 {note:02x} 48')
        for i,note in enumerate(chord):
            events.append(f'        E {300 if i else 2220} 80 {note:02x} 00')
        events.append('        E 300 b0 01 00')
    return re.sub(r'        E .*?(?=        E 0 b0 7b)', '\n'.join(events)+'\n',song,flags=re.S)

petals = root/'Examples/CharlottePetals.RPP'
if '--demo' in sys.argv:
    petals.write_text(envelope_demo())
assert petals.read_text()==envelope_demo()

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
if '--demo' in sys.argv:
    mosaic.write_text(mosaic_demo())
assert mosaic.read_text()==mosaic_demo()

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
    return expression(encode_state(data),rack_only=True).replace('Rack - C x E and H','Orchard - Macro 5 sub')

orchard=root/'Examples/CharlotteOrchard.RPP'
if '--demo' in sys.argv:
    orchard.write_text(orchard_demo())
assert orchard.read_text()==orchard_demo()

rack = root/'Examples/CharlotteRack.RPP'
if '--demo' in sys.argv:
    rack.write_text(rack_demo())
assert rack.read_text()==rack_demo()

motion = root/'Examples/CharlotteExpression.RPP'
if '--demo' in sys.argv:
    motion.write_text(expression())
assert motion.read_text()==expression()

demo=root/'Examples/CharlotteGarden.RPP'
if '--demo' in sys.argv:
    demo.write_text(project())
assert demo.read_text()==project()
def parfait_demo():
    # Eight bars. The oscillator rack answers a slowly opening pad.
    header='<REAPER_PROJECT 0.1 "7.35/OSX-arm64" 0\n  TEMPO 100 4 4\n'
    chords=[(57,60,64),(53,60,64),(55,59,62),(52,59,62),
            (53,57,64),(55,60,64),(52,59,62),(57,60,64)]
    for i,(source,name,level) in enumerate([(envelope_demo(),"Petals",0.32),
                                            (orchard_demo(),"Orchard",0.42)]):
        track=source[source.index('  <TRACK'):].removesuffix('>\n')
        track=re.sub('NAME "[^"]+"',f'NAME "Parfait / {name}"',track)
        track=track.replace('VOLPAN 0.72',f'VOLPAN {level}').replace('LENGTH 9.6','LENGTH 19.2')
        if i:
            track=track.replace('SHOW 1','SHOW 0')
            params=track.split('charlotte.jsfx" ""\n        ')[1].splitlines()[0]
            values=params.split()
            values[44]='48'  # Macro 5 brings in the lower oscillator.
            track=track.replace(params,' '.join(values))
        events=[]
        for bar,chord in enumerate(chords):
            if not i:
                notes=[(j*100,n,3380,61) for j,n in enumerate(chord)]
            else:
                notes=[(480,chord[0]-12,1440,78),(2400,chord[2]-12,960,67)]
            for offset,n,duration,velocity in notes:
                start=bar*3840+offset
                events.extend([(start,0x90,n,velocity),(start+duration,0x80,n,0)])
        events.append((8*3840,0xb0,123,0))
        lines=[]
        last=0
        for tick,status,n,v in sorted(events):
            lines.append(f'        E {tick-last} {status:02x} {n:02x} {v:02x}')
            last=tick
        header+=re.sub(r'        E .*?(?=      >\n)', '\n'.join(lines)+'\n',track,flags=re.S)
    return header+'>\n'

parfait=root/'Examples/CharlotteParfait.RPP'
if '--demo' in sys.argv:
    parfait.write_text(parfait_demo())
assert parfait.read_text()==parfait_demo()
def pollen_demo():
    # C feeds D and E but is not mixed directly. F fades the modulator.
    def slot(*cells):
        return list(cells)+[0]*(68-len(cells))
    mods=(slot(5,0,20,0,1,12,0,0,0,48,0,0,0,1)
          +slot(5,0,0,0,1,0,42,-35,0,0,0,1,1)
          +slot(5,0,0,0,1,7,46,35,0,0,0,1,2)
          +slot()+slot()+slot())
    data=[0]*368+[1,1,1,-1,0,0]+[0]*6+[0]*12+[8,760,14,310]+[0]*8+mods
    return expression(encode_state(data),rack_only=True).replace('Rack - C x E and H','Pollen - phase and ring')

pollen=root/'Examples/CharlottePollen.RPP'
if '--demo' in sys.argv:
    pollen.write_text(pollen_demo())
assert pollen.read_text()==pollen_demo()
print('31 patches and eight Charlotte demos verified')


def read_states(text):
    for chunk in re.findall(r'<JS_SER(.*?)>',text,re.S):
        buf = base64.b64decode(chunk)
        yield list(struct.unpack(f'<{len(buf)//4}f',buf))

# Macro 5 is source 13. Check the two indirect links in the shipped patch.
mosaic_state, = read_states(mosaic.read_text())
payload = mosaic_state[1:]
assert payload[17*10+9] == -100 and payload[220+9*10+9] == 13
assert payload[404+5*68:404+5*68+4] == [4,20,13,0] and payload[215] == 35
assert max(payload[404+68+4:404+68+12]) == 1

for example in (demo,motion,rack,petals,mosaic,orchard,parfait,pollen):
    states=list(read_states(example.read_text()))
    assert len(states)==(3 if example==demo else 2 if example==parfait else 1)
    assert all(len(v)==813 and v[0]==5 for v in states)
wheel,=read_states(motion.read_text())
assert wheel[221+2]==6 and wheel[221+10]==13 and wheel[361+1]==1
if '--check-rack' in sys.argv:
    saved = Path(sys.argv[sys.argv.index('--check-rack')+1])
    original = root/'Examples'/saved.name
    assert original in (demo,motion,rack,petals,mosaic,orchard,parfait,pollen) and not saved.samefile(original)
    expected = list(read_states(original.read_text()))
    assert expected and list(read_states(saved.read_text()))==expected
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
            assert min(left,right)>20 and max(left,right)<32767,(name,left,right)
            assert peak(audio[-rate*width//4:])<8,name
            print(name,left,right)
