"""Build and verify the serialized two-voice-path example."""
from pathlib import Path
import math,sys,struct,base64,textwrap
path=Path(__file__).resolve().parents[1]/'Examples/Patisserie.RPP'
project=path.read_text()
start=project.index('\n',project.index('<JS "petit-fours/patisserie.jsfx"'))+1
end=project.index('      WAK',start)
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
values=[1,13,*range(1,len(rows)+1),*[0]*(12-len(rows))]+sum(rows,[])+[0]*(12*(12-len(rows)))
assert len(values)==158
values += [2,0,0,16,1,-0.3,0.2,0.7,-0.5,0.1,0.8,-0.4,0.6,0,-0.2,0.9,-0.3,0.45,-0.1,0.25]+[0]*48
values += [3,0,0,64]+[math.cos(i*math.pi/9)*math.exp(-i/7) for i in range(64)]
encoded=base64.b64encode(struct.pack('<294f',*values)).decode()
block='        -16 0\n      >\n      <JS_SER\n'+''.join('        '+s+'\n' for s in textwrap.wrap(encoded,128))+'      >\n'
if '--demo' in sys.argv:
    path.write_text(project[:start]+block+project[end:])
else:
    assert project[start:end]==block
print('Patisserie dual path and eleven module records OK')

# Fold A receives Cinnamon B and Flour C. Wafer D controls Blend.
# MIDI Pitch -> Sift E, Velocity -> Cinnamon position, Gate -> Yeast F.
import scores
rows=[
    [13,2,3,0,38,35,0,0,0,0,0,0],
    [8,0,46,0,76,8,0,0,5,1,0.5,85],
    [7,0,0,0,18,2,2400,0,0,0,0,0],
    [11,0,0,0,75,1,2,0,0,0,0,0],
    [9,1,30,0,100,0,650,38,3,0,0,0],
    [2,14,0,0,75,3,180,55,180,0,0,0],
    [3,5,6,1,100,0,0,0,0,0,0,0],
]
payload=[1,13,*range(1,8),*[0]*5]+sum(rows,[])+[0]*60
payload += [4] + [2,0,0,8,-1,0.7,-0.6,1,-0.8,0.2,1,-0.5]+[0]*56
encoded=base64.b64encode(struct.pack('<227f',*payload)).decode()
block='        -16 0\n      >\n      <JS_SER\n'+''.join('        '+s+'\n' for s in textwrap.wrap(encoded,128))+'      >\n'
demo=scores.arrange('Marbling',project[:start]+block+project[end:])
out=path.with_name('Marbling.RPP')
if '--demo' in sys.argv:
    out.write_text(demo)
assert out.read_text()==demo
print('Marbling keyboard outputs and three-input Fold OK')
