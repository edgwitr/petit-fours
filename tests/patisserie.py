"""Build and verify serialized Patisserie examples."""
from pathlib import Path
import math,sys,struct,base64,textwrap
import scores
path=Path(__file__).resolve().parents[1]/'Examples/Patisserie.RPP'
project=path.read_text()
start=project.index('\n',project.index('<JS "petit-fours/patisserie.jsfx"'))+1
end=project.index('      WAK',start)

def header(rows):
    assert len(rows)<=12 and all(len(row)==12 for row in rows)
    unused=12-len(rows)
    return [1,13,*range(1,len(rows)+1),*[0]*unused]+sum(rows,[])+[0]*(12*unused)

def patch(values,auto=False):
    encoded=base64.b64encode(struct.pack(f'<{len(values)}f',*values)).decode()
    settings='-16 0 1' if auto else '-16 0'
    return f'        {settings}\n      >\n      <JS_SER\n'+''.join('        '+s+'\n' for s in textwrap.wrap(encoded,128))+'      >\n'

def autonomous(name,rows,*patterns,output=13):
    payload=header(rows)
    payload[1]=output
    for points in patterns:
        assert 1<=len(points)<=16
        payload += [2,0,0,len(points),*points,*[0]*(64-len(points))]
    item=project.index('    <ITEM')
    shell=project[:start]+patch(payload,True)+project[end:item]+'  >\n'+project[project.index('  <TRACK',item):]
    demo=scores.arrange(name,shell)
    out=path.with_name(name+'.RPP')
    if '--demo' in sys.argv:
        out.write_text(demo)
    assert out.read_text()==demo and '<ITEM' not in demo.split('  <TRACK')[1]
    print(name,'autonomous patch and drums OK')

# A and D feed separate VCAs. G moves A, J shapes the filter rhythm via I, K bends the attack.
rows=[
    [8,11,7,0,65,40,0,0,5,1,0.35,35],
    [2,14,0,0,75,5,180,35,220,0,0,0],
    [3,8,2,1,100,0,0,0,0,0,0,0],
    [7,0,0,0,12,2,3800,0,0,0,0,0],
    [2,14,0,0,75,1,60,0,60,0,0,0],
    [3,4,5,1,100,0,0,0,0,0,0,0],
    [1,0,0,0,50,0,0,1,5,1,0.5,0],
    [9,1,9,0,100,0,1250,38,2.5,0,0,0],
    [10,2,10,0,0,0,100,100,0,0,0,0],
    [11,0,0,0,75,1,2,0,0,0,0,0],
    [12,0,0,0,75,0,1,0,0,0,0,0],
]
values=header(rows)
assert len(values)==158
values += [2,0,0,16,1,-0.3,0.2,0.7,-0.5,0.1,0.8,-0.4,0.6,0,-0.2,0.9,-0.3,0.45,-0.1,0.25]+[0]*48
values += [3,0,0,64]+[math.cos(i*math.pi/9)*math.exp(-i/7) for i in range(64)]
block=patch(values)
if '--demo' in sys.argv:
    path.write_text(project[:start]+block+project[end:])
else:
    assert project[start:end]==block
print('Patisserie dual path and eleven module records OK')

# Fold A receives Cinnamon B and Flour C. Wafer D controls Blend.
# MIDI Pitch -> Sift E, Velocity -> Cinnamon position, Gate -> Yeast F.
rows=[
    [13,2,3,0,38,35,0,0,0,0,0,0],
    [8,0,46,0,76,8,0,0,5,1,0.5,85],
    [7,0,0,0,18,2,2400,0,0,0,0,0],
    [11,0,0,0,75,1,2,0,0,0,0,0],
    [9,1,30,0,100,0,650,38,3,0,0,0],
    [2,14,0,0,75,3,180,55,180,0,0,0],
    [3,5,6,1,100,0,0,0,0,0,0,0],
]
payload=header(rows)
payload += [4] + [2,0,0,8,-1,0.7,-0.6,1,-0.8,0.2,1,-0.5]+[0]*56
block=patch(payload)
demo=scores.arrange('Marbling',project[:start]+block+project[end:])
out=path.with_name('Marbling.RPP')
if '--demo' in sys.argv:
    out.write_text(demo)
assert out.read_text()==demo
print('Marbling keyboard outputs and three-input Fold OK')

# Clockwork: only Biscuit needs a MIDI item. Wafer A gates Yeast, B plays
# Cinnamon in semitones relative to A2. Yeast shapes both Salt and Sift.
rows=[
    [11,0,0,0,75,1,4,0,0,0,0,0],
    [11,0,0,0,75,1,8,0,0,0,0,0],
    [8,2,4,0,84,22,-12,0,5,1,12,47],
    [2,1,0,0,75,3,168,22,85,0,0,0],
    [9,3,4,0,100,0,440,36,3,0,0,0],
    [3,5,4,1,100,0,0,0,0,0,0,0],
]
gate=[1,0,0,1,0,0,1,0,0,0,1,0,0,1,1,0]
notes=[0,0,3,3,7,10,7,7,-5,-5,0,0,10,7,3,3]
autonomous('Clockwork',rows,gate,[n/12 for n in notes])

# One pitch bus for two octaves. The raw 15-step contour drifts
# against the 16-step gate. Pearl snaps it to A minor pentatonic.
rows=[
    [14,2,0,0,75,3,9,57,14,0,0,0],
    [11,0,0,0,75,1,3.75,0,0,0,0,0],
    [11,0,0,0,75,1,4,0,0,0,0,0],
    [8,1,6,1,69,21,0,3,5,1,1,58],
    [1,1,0,1,52,1,-12,3,5,1,1,0],
    [2,3,0,0,75,4,155,24,98,0,0,0],
    [9,13,6,0,100,0,670,25,3,0,0,0],
    [3,7,6,0,100,0,0,0,0,0,0,0],
]
contour=[0.04,0.04,0.24,0.44,0.48,-0.13,-0.1,0.65,0.68,0.81,0.45,0.2,-0.39,-0.35,-0.12]
pulse=[1,0,0,1,0,1,0,0,1,1,0,1,0,0,1,0]
autonomous('PearlDrift',rows,contour,pulse,output=8)

# Sugar sweeps continuously. Only the pulses that clear the reference
# advance Sprinkle and fire Yeast. Pearl turns the held contour into notes.
rows=[
    [15,0,0,0,75,1,0.25,46,0,0,0,0],
    [16,1,3,0,75,0,30,0,0,0,0,0],
    [11,0,0,0,75,1,4,0,0,0,0,0],
    [1,0,0,0,0,1,0,2,5,3.5,0.5,0],
    [17,4,2,0,75,1,0,0,0,0,0,0],
    [14,5,0,0,75,3,2,57,12,0,0,0],
    [8,6,8,0,80,22,0,3,5,1,1,61],
    [2,2,0,0,75,3,150,30,75,0,0,0],
    [9,7,8,0,100,0,640,34,3,0,0,0],
    [3,9,8,1,100,0,0,0,0,0,0,0],
]
reference=[0.1,0.95,0.55,0.15,0.9,0.4,0.92,0.18,0.85,0.52,0.14,0.88,0.32,0.82,0.25,0.95]
autonomous('SugarPulse',rows,reference,output=10)

# Praline Keys. The factory patch shares a contour between Sift and Salt.
keys=header([
    [8,0,0,0,75,25,0,0,5,1,0.5,50],
    [2,14,0,0,75,4,440,25,330,0,0,0],
    [9,1,2,0,100,0,600,15,2.5,0,0,0],
    [3,3,2,1,100,0,0,0,0,0,0,0],
])
links=[0]*192
for node,cell,macro,amount in [(1,5,1,64),(3,6,1,24),(2,6,2,20),(2,8,2,24)]:
    offset=(node-1)*16+2*(cell-4)
    links[offset:offset+2]=[macro,amount]
keys+=links
target=path.with_name('PralineKeys.RPP')
chunk=patch(keys).replace('-16 0','-16 0 0 35 20 0 0 0 0 0 0')
song=scores.arrange(target.stem,project[:start]+chunk+project[end:]).replace('NAME "Patisserie"','NAME "Praline Keys"')
if '--demo' in sys.argv:
    target.write_text(song)
assert target.read_text()==song
if '--check-keys' in sys.argv:
    for saved in sys.argv[sys.argv.index('--check-keys')+1:]:
        raw=Path(saved).read_text().split('<JS_SER')[1].split('>')[0]
        data=base64.b64decode(raw)
        expected=keys if len(data)==350*4 else keys+[5]+[0]*11
        assert list(struct.unpack(f'<{len(expected)}f',data))==expected
    print('Praline Keys macro assignments and object data verified')
