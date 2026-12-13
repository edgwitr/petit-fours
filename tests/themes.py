"""Inspect both generated archives, including references and contrast."""
from pathlib import Path
import re
from zipfile import ZipFile

def luminance(c):
    rgb = [(c >> shift & 255)/255 for shift in (0,8,16)]
    return sum(w*(v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4)
               for w,v in zip((0.2126,0.7152,0.0722),rgb))

for name in ['Chocolat', 'Whipped Cream']:
    title = 'Petit Fours - '+name
    path = Path(__file__).resolve().parents[1]/'Themes'/'build'/(title+'.ReaperThemeZip')
    with ZipFile(path) as z:
        assert z.testzip() is None
        text=z.read(title+'.ReaperTheme').decode('latin1')
        assert 'ui_img='+title in text
        rc=z.read(title+'/rtconfig.txt').decode('latin1')
        colors=dict(re.findall(r'^(\w+)=(-?\d+)',text,re.M))
        for front,back in [('col_main_text','col_main_bg'), ('col_tcp_text','col_seltrack'),
                           ('genlist_fg','genlist_bg'), ('genlist_selfg','genlist_selbg'),
                           ('midi_rulerfg','midi_rulerbg'), ('col_tr1_peaks','col_mi_bg'),
                           ('col_tr1_ps2','col_tr1_itembgsel'),('col_trans_fg','col_trans_bg')]:
            a,b=sorted(luminance(int(colors[k])) for k in (front,back))
            assert (b+.05)/(a+.05)>4.5,(title,front,back)
        for key in ('tcpBg','mcpBg','masterTcpBg','masterMcpBg','envcpBg','transBg','transStatus'):
            for ch in 'RGB':
                assert re.search('^define_parameter '+key+'Col'+ch+r'\s',rc,re.M)
        print(title,len(colors),'settings,',len(z.namelist()),'entries')
