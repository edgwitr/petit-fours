"""Build and verify the serialized two-voice-path example."""
from pathlib import Path
import sys,struct,base64,textwrap
path=Path(__file__).resolve().parents[1]/'Examples/Patisserie.RPP'
project=path.read_text()
start=project.index('\n',project.index('<JS "petit-fours/patisserie.jsfx"'))+1
end=project.index('      WAK',start)
# A and D feed separate VCAs. G modulates A. I multiplies B and G for H, while B also shapes the level of C.
rows=[
    [8,0,7,0,65,40,0,0,5,1,0.5,35],
    [2,14,0,0,75,5,180,35,220,0,0,0],
    [3,8,2,1,100,0,0,0,0,0,0,0],
    [7,0,0,0,12,2,3800,0,0,0,0,0],
    [2,14,0,0,75,1,60,0,60,0,0,0],
    [3,4,5,1,100,0,0,0,0,0,0,0],
    [1,0,0,0,50,0,0,1,5,1,0.5,0],
    [9,1,9,0,100,0,1250,38,2.5,0,0,0],
    [10,2,7,0,0,0,100,100,0,0,0,0],
]
values=[1,13,*range(1,len(rows)+1),*[0]*(12-len(rows))]+sum(rows,[])+[0]*(12*(12-len(rows)))
encoded=base64.b64encode(struct.pack('<158f',*values)).decode()
block='        -16 0\n      >\n      <JS_SER\n'+''.join('        '+s+'\n' for s in textwrap.wrap(encoded,128))+'      >\n'
if '--demo' in sys.argv:
    path.write_text(project[:start]+block+project[end:])
else:
    assert project[start:end]==block
print('Patisserie dual path and nine module records OK')
