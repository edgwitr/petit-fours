"""Construct small serialized graphs independently of demo songs."""
import struct,base64,textwrap
# The demo rows use display positions. Negative IDs identify permanent sources.
BOWL,GATE,PITCH,VELOCITY=-1,-2,-3,-4
def port(src):
    if isinstance(src, tuple): return list(src)
    return [-2,-src-1] if src<=GATE else [src,1]

def records(rows,patterns=(),output=BOWL,links=(),tables=None,ids=None,version=4,cv=0,gate=0):
    ids=list(range(1,len(rows)+1)) if ids is None else ids
    assert len(rows)==len(ids)==len(set(ids)) and all(i>0 for i in ids)
    values=[version,len(rows),*ids,*port(output)]
    if version>=5 or cv or gate:
        values[0]=max(5,version)
        values+=port(cv)+port(gate)
    patterns=iter(patterns)
    for i,row in enumerate(rows,1):
        k=row[0]
        inputs=0 if k in (7,11,12,15) else 1 if k in (2,14,24,25,26) else 5 if k==18 else 3 if k in (13,27) else 2
        if k in (1,8) and version>=4:
            inputs=3
            if len(row)==12: row=[*row,0]
        assert len(row)==12+max(0,inputs-2)
        values += [k,*row[3:12]]
        for src in (row[1:3]+row[12:])[:inputs]:
            assert isinstance(src, tuple) or VELOCITY<=src<=len(rows)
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

key_rows=[
    [8,0,0,0,75,25,0,0,5,1,0.5,50],
    [2,GATE,0,0,75,4,440,25,330,0,0,0],
    [9,1,2,0,100,0,600,15,2.5,0,0,0],
    [3,3,2,1,100,0,0,0,0,0,0,0],
]
links=[(1,5,1,64),(3,6,1,24),(2,6,2,20),(2,8,2,24)]

# PF Honey Steps. Song clock, 3 of 8, C3 / C4, selector, asymmetric glide, triangle.
honey_steps=records([
    [15,0,0,0,75,1,0.5,50,0,0,0,0],
    [22,1,0,0,75,8,3,0,0,0,0,0],
    [14,0,0,0,75,0,0,48,12,0,0,0],
    [14,0,0,0,75,0,0,60,12,0,0,0],
    [27,3,4,0,75,0,0,0,0,0,0,0,2],
    [24,5,0,0,75,420,940,0,0,0,0,0],
    [1,6,0,1,75,1,0,0,5,1,0.5,0],
],links=[(2,6,1,4),(6,5,2,25),(6,6,2,20)])
