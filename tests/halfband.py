"""Reproduce the two symmetric half-band filters with constrained least squares."""
import math
import re
from native_source import fx


def solve(matrix):
    for col in range(len(matrix)):
        pivot=max(range(col,len(matrix)),key=lambda i: abs(matrix[i][col]))
        matrix[col],matrix[pivot]=matrix[pivot],matrix[col]
        row=matrix[col]=[x/matrix[col][col] for x in matrix[col]]
        for i,other in enumerate(matrix):
            if i!=col:
                matrix[i]=[v-other[col]*x for v,x in zip(other,row)]
    return [row[-1] for row in matrix]


def fit(pairs,rate,edge):
    # DC gain 1, center 0.5. Odd symmetric pairs determine both bands.
    rows=[]
    for hz in range(0,edge+1,rate//3840):
        weight=0.05 if rate==96000 and hz>16000 else 1
        rows.append((weight,[2*math.cos((2*i+1)*math.tau*hz/rate) for i in range(pairs)]))
    gram=[]
    for i in range(pairs):
        row=[sum(w*a[i]*a[j] for w,a in rows) for j in range(pairs)]
        gram.append(row+[1,sum(w*a[i]*0.5 for w,a in rows)])
    gram.append([1]*pairs+[0,0.25])
    return solve(gram)[:-1]


source=(fx/'saturation.jsfx-inc').read_text()
for stage,pairs,rate,edge in [('outer',6,96000,20000),('inner',4,192000,24000)]:
    body=source.split(f'function pf_sat_{stage}_fir(p) (')[1].split(';')[0]
    actual=[float(s) for s in re.findall(r'[+-]?0\.\d+',body)]
    expected=fit(pairs,rate,edge)
    print(stage,', '.join(f'{v:.12f}' for v in expected))
    assert len(actual)==pairs and max(abs(a-b) for a,b in zip(actual,expected))<1e-11
