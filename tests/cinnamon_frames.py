"""Nine editable frames shared by the demo, host and Undo fixtures."""
import base64, math, struct, textwrap


def frames():
    points=[]
    for j in range(9):
        p=j/8
        for i in range(64):
            t=2*math.pi*i/64
            v=math.sin(t+0.65*p*math.sin(2*t))+p*(0.36*math.sin(2*t)+0.22*math.sin(5*t+2*p))
            points.append(v)
    gain=0.98/max(map(abs,points))
    points=[x*gain for x in points]
    return points


def study():
    points=frames()
    buf=struct.pack(f'<{2+len(points)}f',1,9,*points)
    data='\n'.join('        '+line for line in textwrap.wrap(base64.b64encode(buf).decode(),112))
    return '0 0 8 480 70 230 -19 0 0','      <JS_SER\n'+data+'\n      >\n'
