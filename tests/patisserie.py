"""Build and verify serialized Patisserie examples."""
from pathlib import Path
import math,sys,struct,base64,textwrap
import scores
path=Path(__file__).resolve().parents[1]/'Examples/Patisserie.RPP'
project=path.read_text()
start=project.index('\n',project.index('<JS "petit-fours/patisserie.jsfx"'))+1
end=project.index('      WAK',start)

# The demo rows use display positions. Negative IDs identify permanent sources.
BOWL,GATE,PITCH,VELOCITY=-1,-2,-3,-4
def port(src):
    return [-2,-src-1] if src<=GATE else [src,1]

def records(rows,patterns=(),output=BOWL,links=(),tables=None,ids=None,version=4):
    ids=list(range(1,len(rows)+1)) if ids is None else ids
    assert len(rows)==len(ids)==len(set(ids)) and all(i>0 for i in ids)
    values=[version,len(rows),*ids,*port(output)]
    patterns=iter(patterns)
    for i,row in enumerate(rows,1):
        k=row[0]
        inputs=0 if k in (7,11,12,15) else 1 if k in (2,14) else 5 if k==18 else 3 if k==13 else 2
        if k in (1,8) and version>=4:
            inputs=3
            if len(row)==12: row=[*row,0]
        assert len(row)==12+max(0,inputs-2)
        values += [k,*row[3:12]]
        for src in (row[1:3]+row[12:])[:inputs]:
            assert VELOCITY<=src<=len(rows)
            values+=port(src)
        if k in (11,12):
            points=next(patterns)
            assert 1<=len(points)<=16 if k==11 else len(points)==64
            values += [k-9,0,0,len(points),*points,*[0]*(64-len(points))]
        if k==8:
            values.append((tables or {}).get(i,0))
        assigned=sorted((cell,macro,amount) for node,cell,macro,amount in links if node==i)
        values.append(sum(1<<(cell-4) for cell,_,_ in assigned))
        for _,macro,amount in assigned:
            values += [macro,amount]
    assert next(patterns,None) is None
    return values+[-2]

def patch(values,auto=False):
    encoded=base64.b64encode(struct.pack(f'<{len(values)}f',*values)).decode()
    settings='-16 0 1' if auto else '-16 0'
    return f'        {settings}\n      >\n      <JS_SER\n'+''.join('        '+s+'\n' for s in textwrap.wrap(encoded,128))+'      >\n'

def autonomous(name,rows,*patterns,output=BOWL):
    payload=records(rows,patterns,output)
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
    [8,0,7,0,65,40,0,0,5,1,0.35,35,11],
    [2,GATE,0,0,75,5,180,35,220,0,0,0],
    [3,8,2,1,100,0,0,0,0,0,0,0],
    [7,0,0,0,12,2,3800,0,0,0,0,0],
    [2,GATE,0,0,75,1,60,0,60,0,0,0],
    [3,4,5,1,100,0,0,0,0,0,0,0],
    [1,0,0,0,50,0,0,1,5,1,0.5,0],
    [9,1,9,0,100,0,1250,38,2.5,0,0,0],
    [10,2,10,0,0,0,100,100,0,0,0,0],
    [11,0,0,0,75,1,2,0,0,0,0,0],
    [12,0,0,0,75,0,1,0,0,0,0,0],
]
values=records(rows,[
    [1,-0.3,0.2,0.7,-0.5,0.1,0.8,-0.4,0.6,0,-0.2,0.9,-0.3,0.45,-0.1,0.25],
    [math.cos(i*math.pi/9)*math.exp(-i/7) for i in range(64)],
])
block=patch(values)
if '--demo' in sys.argv:
    path.write_text(project[:start]+block+project[end:])
else:
    assert project[start:end]==block
print('Patisserie dual path and eleven module records OK')

# Fold A receives Cinnamon B and Flour C. Sesame D controls Blend.
# MIDI Pitch -> Sift E, Velocity -> Cinnamon position, Gate -> Yeast F.
rows=[
    [13,2,3,0,38,35,0,0,0,0,0,0,4],
    [8,0,VELOCITY,0,76,8,0,0,5,1,0.5,85],
    [7,0,0,0,18,2,2400,0,0,0,0,0],
    [11,0,0,0,75,1,2,0,0,0,0,0],
    [9,1,PITCH,0,100,0,650,38,3,0,0,0],
    [2,GATE,0,0,75,3,180,55,180,0,0,0],
    [3,5,6,1,100,0,0,0,0,0,0,0],
]
payload=records(rows,[[-1,0.7,-0.6,1,-0.8,0.2,1,-0.5]])
block=patch(payload)
demo=scores.arrange('Marbling',project[:start]+block+project[end:])
out=path.with_name('Marbling.RPP')
if '--demo' in sys.argv:
    out.write_text(demo)
assert out.read_text()==demo
print('Marbling keyboard outputs and three-input Fold OK')

# Clockwork: only Biscuit needs a MIDI item. Sesame A gates Yeast, B plays
# Cinnamon in semitones relative to A2. Yeast shapes both Salt and Sift.
rows=[
    [11,0,0,0,75,1,4,0,0,0,0,0],
    [11,0,0,0,75,1,8,0,0,0,0,0],
    [8,0,4,0,84,22,-12,0,5,1,12,47,2],
    [2,1,0,0,75,3,168,22,85,0,0,0],
    [9,3,4,0,100,0,440,36,3,0,0,0],
    [3,5,4,1,100,0,0,0,0,0,0,0],
]
gate=[1,0,0,1,0,0,1,0,0,0,1,0,0,1,1,0]
notes=[0,0,3,3,7,10,7,7,-5,-5,0,0,10,7,3,3]
autonomous('Clockwork',rows,gate,[n/12 for n in notes])

# One pitch bus for two octaves. The raw 15-step contour drifts
# against the 16-step gate. Tapioca snaps it to A minor pentatonic.
rows=[
    [14,2,0,0,75,3,9,57,14,0,0,0],
    [11,0,0,0,75,1,3.75,0,0,0,0,0],
    [11,0,0,0,75,1,4,0,0,0,0,0],
    [8,1,6,1,69,21,0,0,5,1,1,58],
    [1,1,0,1,52,1,-12,0,5,1,1,0],
    [2,3,0,0,75,4,155,24,98,0,0,0],
    [9,BOWL,6,0,100,0,670,25,3,0,0,0],
    [3,7,6,0,100,0,0,0,0,0,0,0],
]
contour=[0.04,0.04,0.24,0.44,0.48,-0.13,-0.1,0.65,0.68,0.81,0.45,0.2,-0.39,-0.35,-0.12]
pulse=[1,0,0,1,0,1,0,0,1,1,0,1,0,0,1,0]
autonomous('TapiocaDrift',rows,contour,pulse,output=8)

# Sugar sweeps continuously. Only the pulses that clear the reference
# advance Sprinkle and fire Yeast. Tapioca turns the held contour into notes.
rows=[
    [15,0,0,0,75,1,0.25,46,0,0,0,0],
    [16,1,3,0,75,0,30,0,0,0,0,0],
    [11,0,0,0,75,1,4,0,0,0,0,0],
    [1,0,0,0,0,1,0,2,5,3.5,0.5,0],
    [17,4,2,0,75,1,0,0,0,0,0,0],
    [14,5,0,0,75,3,2,57,12,0,0,0],
    [8,6,8,0,80,22,0,0,5,1,1,61],
    [2,2,0,0,75,3,150,30,75,0,0,0],
    [9,7,8,0,100,0,640,34,3,0,0,0],
    [3,9,8,1,100,0,0,0,0,0,0,0],
]
reference=[0.1,0.95,0.55,0.15,0.9,0.4,0.92,0.18,0.85,0.52,0.14,0.88,0.32,0.82,0.25,0.95]
autonomous('SugarPulse',rows,reference,output=10)

# Praline Keys. The factory patch shares a contour between Sift and Salt.
key_rows=[
    [8,0,0,0,75,25,0,0,5,1,0.5,50],
    [2,GATE,0,0,75,4,440,25,330,0,0,0],
    [9,1,2,0,100,0,600,15,2.5,0,0,0],
    [3,3,2,1,100,0,0,0,0,0,0,0],
]
links=[(1,5,1,64),(3,6,1,24),(2,6,2,20),(2,8,2,24)]
keys=records(key_rows,links=links)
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
        # The GUI suite ends with a Position drag from 25 to 57 percent.
        dragged=[row.copy() for row in key_rows]
        dragged[0][5]=57
        variants=[keys,records(key_rows,links=links,tables={1:5}),records(dragged,links=links,tables={1:5})]
        if len(data)>4*len(keys):
            tail=struct.unpack('<194f',data[4*len(keys):])
            assert tail[:66]==(-1801,)+(0,)*64+(2,) and tail[-128:-64]==tail[-64:] and max(tail[-64:])>0.4
            data=data[:4*len(keys)]
        assert data in [struct.pack(f'<{len(v)}f',*v) for v in variants]
    print('Praline Keys macro assignments and object data verified')


# A short upper note stays level. Velocity controls only the lower tail.
madeleine=records([
    [1,0,0,0,32,0,12,0,5,1,0.5,0],
    [3,1,GATE,1,100,0,0,0,0,0,0,0],
    [1,0,0,0,78,1,0,0,5,1,0.5,0],
    [2,GATE,0,0,75,24,320,60,950,0,0,0],
    [10,4,VELOCITY,0,0,0,100,100,0,0,0,0],
    [3,3,5,1,100,0,0,0,0,0,0,0],
])
madeleine_path=path.with_name('Madeleine.RPP')
shell=path.with_name('FirstKeys.RPP').read_text().replace('First Keys - Sugar and Salt','Madeleine - Gate and Velocity')
song=scores.arrange('Madeleine',shell.replace('        -18 0 0\n      >\n',patch(madeleine)))
if '--demo' in sys.argv:
    madeleine_path.write_text(song)
assert madeleine_path.read_text()==song
