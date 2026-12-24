"""Round trip a muted RPP through both sizes in REAPER. Run --check on the saved copy."""
import base64
from pathlib import Path
from native_source import probe_source
import re
import struct
import sys
from probe_project import LocalProject

fx=Path(__file__).resolve().parents[1]/'Effects'
probe='pastry-file-check.jsfx'
title='desc:Patisserie 64 File QA'
from patisserie import GATE, PITCH, VELOCITY, records, patch, key_rows, links

def chunks(project):
    return [base64.b64decode(s) for s in re.findall(r'<JS_SER\s+([^>]+)>',project)]

def unpack(raw):
    return list(struct.unpack(f'<{len(raw)//4}f',raw))

def pack(data):
    return struct.pack(f'<{len(data)}f',*data)

cases=[records(key_rows,links=links)]
# Follow a clock with a later slot ID. Keep the older Note case below.
cases.append(records([[22,2,0,0,75,8,3,0,1,0,0,0],
                      [15,0,0,0,75,1,0.5,50,0,0,0,0]],gate=1,version=6))
for mode in (0,1):
    cases.append(records([[12,0,0,0,75,mode,2,0,0,0,0,0]],[[0]*64],cv=1,version=6))
cases.append(records([[15,0,0,0,75,1,0.25,50,0,0,0,0],
                      [22,1,0,0,75,13,5,-1,0,0,0,0],
                      [23,1,2,0,75,2,0,0,0,0,0,0]],links=[(2,6,1,25)]))
cases.append(records([[1,0,0,0,75,0,0,0,5,1,0.5,0],
                      [25,1,0,0,75,8,180,6,0,0,0,0],
                      [26,GATE,0,0,100,30,80,0,120,260,300,400],
                      [27,2,3,0,75,0,0,0,0,0,0,0,GATE],
                      [24,4,0,0,75,80,200,0,0,0,0,0]],links=[(3,4,1,-50),(3,11,2,40)]))
cases.extend([records([],cv=PITCH,gate=GATE),records(key_rows,cv=2,gate=GATE,ids=[7,2,11,1])])
empty=records([])
sparse=records(key_rows,links=links+[(4,4,8,-55)],tables={1:5},ids=[64,2,31,1])
small=records(key_rows,links=links,tables={1:4},ids=[7,2,11,1])
large=records([key_rows[0]]*13)
full=records([[11,0,0,0,75,1,2,0,0,0,0,0]]*64,[[1,-1]*8]*64)
cases.extend([empty,small,sparse,large,full])
# Direct MIDI starter, then a manually disconnected or re-routed Gate.
sugar=[1,0,0,0,75,0,0,0,5,1,0.5,0]
salt=[3,1,GATE,1,100,0,0,0,0,0,0,0]
cases.extend([records([sugar,salt]), records([sugar,[3,1,0,*salt[3:]]])])
for gate in (0,4):
    yeast=[2,gate,0,0,75,4,120,100,500,0,0,0]
    wafer=[11,0,0,0,75,1,2,0,0,0,0,0]
    cases.append(records([sugar,[3,1,3,*salt[3:]],yeast,wafer],[[1,-1]],ids=[1,3,2,4]))
# Both MIDI outlet orders must survive a v6 round trip in either rack size.
for a,b in ((GATE,VELOCITY),(VELOCITY,GATE)):
    ratio=[10,a,b,0,75,0,100,100,0,0,0,0]
    cases.append(records([sugar,ratio,[3,1,2,*salt[3:]]],version=6,cv=2))
# Replacement results: moved Tune link, remapped pitch/FM, and both Out and Raw consumers.
for source,tune in (([8,PITCH,0,1,75,25,7,2,5,1,3,50,VELOCITY],6),
                    ([18,GATE,VELOCITY,1,75,7,12,0,0,0,0,100,PITCH,0,0],5)):
    cases.append(records([source,salt,[10,(1,2),0,0,75,0,100,100,0,0,0,0]],
                         ids=[7,2,11],links=[(1,tune,2,-40)],output=1,version=6))
# Invalid IDs, broken final record, unknown version and invalid outlet.
broken=[records([],gate=PITCH),small[:2]+[2]+small[3:],small[:-2],[99]+small[1:],small[:7]+[9]+small[8:]]
# Legacy first cables are relative except in the former Absolute mode.
converted={}
for version in (2,3):
    for kind in (1,8):
        for mode in range(4):
            row=[kind,2,0,1,75,0,0,mode,5,1,0.5,0]
            pitch=[14,0,0,0,75,0,0,60,12,0,0,0]
            before=records([row,pitch],version=version)
            if mode==3: row[7]=0
            else: row[1]=0; row.append(2)
            converted[tuple(before)]=records([row,pitch])
            cases.append(before)
# A forward reference with a pre-Level control and post-Level audio.
for cv in (0, 2):
    before=records([[3,2,2,1,100,0,0,0,0,0,0,0],sugar],cv=cv)
    after=records([[3,2,(2,2),1,100,0,0,0,0,0,0,0],sugar],version=6,cv=(2,2) if cv else 0)
    converted[tuple(before)]=after
    cases.extend([before,after])
# v6 keeps the user's explicit choice of post-Level CV.
cases.append(records([sugar,[3,1,1,*salt[3:]]],version=6,cv=1))
expected=[]
chain=''
for wide in (False,True):
    for values in cases+broken:
        saved=converted.get(tuple(values),values).copy()
        if values in broken and values[0] in (4,5):
            saved=empty
        elif not wide and values[1:]==sparse[1:]:
            saved[2:6]=[1,2,3,4]
        if saved[0] in (4,5) and (wide or saved[1]<=12):
            if saved[0]==4:
                at=4+saved[1]
                saved[at:at]=[0,1,0,1]
            saved[0]=6
        expected.append(pack(saved))
        name=probe if wide else 'pastry-normal-check.jsfx'
        chain+=f'      BYPASS 0 0 0\n      <JS "{name}" ""\n'+patch(values)+'      WAK 0 0\n'

if '--check' in sys.argv:
    results=chunks(Path(sys.argv[sys.argv.index('--check')+1]).read_text())
    assert len(results)==len(expected),len(results)
    for i,(got,want) in enumerate(zip(results,expected)):
        assert got==want,(i,unpack(got)[:12],unpack(want)[:12],len(got),len(want))
    print(len(results),'REAPER round trips OK')
    sys.exit()

src=probe_source((fx/'patisserie.jsfx').read_text(), title)
catalog=(fx/'patisserie-catalog.jsfx-inc').read_text().replace('pastry_slots=12;', 'pastry_slots=64;')
# Keep function declaration order when inlining the capacity-dependent catalog.
for part in ('patisserie-file','patisserie-patch','patisserie-catalog'):
    name=part+'.jsfx-inc'
    body=catalog if part=='patisserie-catalog' else (fx/name).read_text()
    src=src.replace('import '+name,'').replace('@init',body+'\n',1)
trial=LocalProject('PastryFile')
trial.effect(probe,src)
trial.effect('pastry-normal-check.jsfx',(fx/'patisserie.jsfx').read_text())
trial.muted('PastryFile',[chain])
