"""Render the Waffle layout study with the two real theme palettes."""
from html import escape
from pathlib import Path
from build import palette, NAMES

HERE = Path(__file__).parent
tracks = [
    ('Sugar Sky', 'Mint', 'Ripple', 'mint', -4, 1),
    ('Glass Current', 'Bloom', 'Assort', 'berry', -8, 0),
    ('Velvet Bass', 'Mint', 'Caramel', 'apricot', -5, 0),
    ('Soft Keys', 'Sprout', 'Mousse', 'sky', -9, 0),
    ('Ice Halo', 'Mint', 'Popcorn', 'lavender', -7, 0),
    ('Room', 'Mousse', 'Sift', 'pistachio', -12, 0),
]

def draw(index):
    roles = {k:'#'+v.hex() for k,v in palette(index)[0].items()}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="790" viewBox="0 0 1200 790">',
           '<title>Waffle / '+NAMES[index]+' — REAPER layout study</title>',
           '<style>text{font-family:Helvetica,Arial,sans-serif;font-variant-numeric:tabular-nums}</style>']
    def rect(x,y,w,h,c='panel',r=3,opacity=1):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{roles[c]}" opacity="{opacity}"/>')
    def txt(x,y,s,c='ink',size=12,weight=500,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{roles[c]}">{escape(str(s))}</text>')
    def key(x,y,w,label,active=None):
        rect(x,y,w,22,active or 'panel')
        txt(x+w/2,y+15,label,'base' if active else 'ink',11,700,'middle')
    def meter(x,y,h,level):
        for j in range(2):
            rect(x+j*5,y,4,h,'base',1)
            for n in range(level-j):
                rect(x+j*5,y+h-4*(n+1),4,3,'mint' if n<h/5 else 'apricot',0)
    rect(0,0,1200,790,'base',0)
    txt(16,29,'PETIT FOURS', 'mint',14,700)
    txt(134,29,'Waffle',size=20,weight=700)
    txt(211,29,'/   '+NAMES[index],'soft',14)
    txt(1182,28,'REAPER  7     /     LAYOUT STUDY     01','soft',11,700,'end')
    key(12,48,72,'GRID  ¼')
    key(88,48,64,'SNAP','mint')
    key(156,48,62,'RIPPLE')
    key(222,48,74,'LOCK')
    for bar in range(8):
        x=308+110*bar
        rect(x,48,108,22,'paper')
        txt(x+8,63,str(bar+1)+'.1','soft',11,600)
    for i,(name,fx,insert,col,db,sel) in enumerate(tracks):
        y=76+60*i
        rect(12,y,284,58,'selected' if sel else 'paper')
        rect(12,y,4,58,col,1)
        txt(23,y+21,'0'+str(i+1),'soft',11,600)
        txt(47,y+21,name,size=14,weight=700)
        for n,label in enumerate(('REC','M','S','FX')):
            key([157,195,223,251][n],y+5,[34,24,24,28][n],label,'berry' if n==0 and i==1 else 'mint' if n==3 else None)
        rect(23,y+41,96,3,'line')
        rect(23,y+41,90+db*3,3,col)
        rect(109+db*3,y+35,7,15,'ink',2)
        txt(127,y+47,str(db)+'.0','soft',11)
        key(157,y+31,49,'PAN')
        key(210,y+31,31,'I/O')
        key(245,y+31,34,'ENV')
        meter(283,y+5,48,11+i%2-i//3)
        rect(308,y,880,58,'selected' if sel else 'alternate' if i%2 else 'paper',0)
        for j in range(32):
            rect(308+27.5*j,y,1,58,'line',0,.62 if j%4==0 else .17)
        if i==5: continue
        blocks=[[(0,3),(4,4)],[(1,2),(3,2),(6,2)],[(0,4),(4,4)],[(0,2),(2,2),(5,3)],[(2,4),(6,2)]][i]
        for start,length in blocks:
            x=310+start*110
            rect(x,y+4,length*110-4,50,col,4,.22)
            rect(x,y+4,length*110-4,3,col,1)
            txt(x+7,y+20,name,col,11,600)
            for j in range(length):
                for t,p,d in [[(0,2,3),(4,1,2),(7,4,5),(14,3,1)],[(0,1,7),(0,3,7),(0,5,7),(9,2,5),(9,4,5)],
                              [(0,4,6),(7,1,2),(10,4,4)],[(0,1,12),(0,3,12),(0,5,12)],[(0,4,6),(4,2,7),(9,0,6)]][i]:
                    rect(x+4+110*j+t*6.7,y+24+(p+j%2)*4,6.7*d,2.5,col,1)
    rect(748,48,2,388,'mint',0)
    for n,label in enumerate(('|◀','■','▶','●','↻')):
        key(12+45*n,452,41,label, 'mint' if n==2 else None)
    txt(260,472,'5.1.00', 'mint',24,700)
    txt(351,471,'0:07.500','soft',17)
    txt(526,469,'SELECTION','soft',10,700)
    txt(608,470,'1.1.00    —    9.1.00',size=14)
    txt(1180,471,'128 BPM      4 / 4       RATE  1.00','ink',15,600,'end')
    # The six channels and master use identical y coordinates.
    for i,(name,fx,insert,col,db,sel) in enumerate(tracks+[('MASTER','Caramel','Glaze','mint',0,0)]):
        x=12+i*168
        rect(x,492,164,284,'selected' if sel else 'paper')
        rect(x,492,164,4,col,1)
        txt(x+10,517,name,size=14,weight=700)
        txt(x+152,517,('0'+str(i+1)) if i<6 else 'Σ',col,12,700,'end')
        for j,label in enumerate((fx,insert)):
            rect(x+8,527+24*j,148,21,'panel')
            rect(x+14,535+24*j,5,5,col)
            txt(x+26,542+24*j,label)
        key(x+8,579,43,'FX','mint')
        key(x+55,579,43,'I/O')
        key(x+102,579,54,'ENV')
        rect(x+38,616,3,112,'line')
        for j in range(11): rect(x+51,620+j*10,9 if j%2 else 5,1,'soft')
        rect(x+23,625-db*4,32,15,'soft')
        rect(x+23,632-db*4,32,2,'base')
        meter(x+77,616,112,25+db//2)
        txt(x+150,633,str(db)+'.0','ink',14,700,'end')
        key(x+100,648,56,'PAN')
        key(x+100,676,56,'REC' if i<6 else 'MONO','berry' if i==1 else None)
        key(x+8,744,72,'MUTE')
        key(x+84,744,72,'SOLO')
    return '\n'.join(out+['</svg>'])

if __name__=='__main__':
    for i,slug in enumerate(('dark','light')):
        (HERE/('waffle-'+slug+'.svg')).write_text(draw(i)+'\n')
