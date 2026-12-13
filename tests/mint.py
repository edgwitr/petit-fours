"""Validate the Mint bank and build a self-contained MIDI demo with --demo."""
from pathlib import Path
import base64
import struct
import textwrap
import re
import sys
root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
s = (fx / 'mint.jsfx').read_text()
bank = (fx / 'mint-bank.jsfx-inc').read_text()
for name in re.findall(r'^import (.+)',s,re.M):
    assert (fx/name).exists()
params = re.findall(r'^slider(\d+):([^<]+)<([^,]+),([^,]+),([\d.]+)',s,re.M)
assert [int(r[0]) for r in params] == list(range(1,49))
assert "slider40:0<0,1,1{Chocolat,Whipped Cream}>-Theme" in s
for i in range(1,9):
    assert f"slider{40+i}:0<0,100,0.1>-Macro {i}" in s
assert "grid=131584;" in s
assert "write_at < 131584" in (fx/'midi.jsfx-inc').read_text()
assert s.count('file_mem(0,131584,160)') == 2
patches = {}
maps = {}
def performance(name, body, values):
    grid = [0]*160
    recipe = re.findall(r'mint_perform\(([^)]+)\)',body)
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
    # REAPER 7.35 stores the version and 160 float32 depths as base64.
    payload = struct.pack('<161f',1,*maps[name])
    lines = textwrap.wrap(base64.b64encode(payload).decode(),128)
    return '      <JS_SER\n'+''.join('        '+x+'\n' for x in lines)+'      >'


for name,body in re.findall(r'ui_entry\("([^"]+)"\);(.*?)ui_end_entry',bank,re.S):
    rows = re.findall(r'mint_(\w+)_params\(([^)]+)\)',body)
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
      <JS "dotfiles/mint.jsfx" ""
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
demo=root/'Examples/MintGarden.RPP'
if '--demo' in sys.argv:
    demo.write_text(project())
assert demo.read_text()==project()
print('31 patches including Init and three MIDI tracks verified')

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
      <JS "dotfiles/mint.jsfx" ""
        {state}
      >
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
