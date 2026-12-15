"""Open the printed RPP in a new REAPER tab, check GUI 24/24 before playback.
Play Unfold to check the peak and wheel maximum. Playback resets the GUI count.
The test track has no master send. Close the tab before running --clean.
"""
from pathlib import Path
import sys
import tempfile

fx = Path(__file__).resolve().parents[1]/'Effects'
fixture = fx/'bloom-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Bloom QA\n'):
        fixture.unlink()
    sys.exit()

src = (fx/'bloom.jsfx').read_text().replace('desc:Petit Fours - Bloom','desc:Bloom QA')
src = src.replace('import panel.jsfx-inc','').replace('import poly.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n'+(fx/'poly.jsfx-inc').read_text()+'\n',1)
src = src.replace('gfx_showmenu(#ui_menu)','qa_menu')
for key in ('x','y','cap'):
    src = src.replace('mouse_'+key,'qa_'+key)
start = ['!(play_state&1) ? qa_frame+=1; qa_s=min(gfx_w/940,gfx_h/780); qa_menu=qa_cap=0;']
end = []
def click(x,y,check,menu=0,dy=0,button=1):
    for cap,offset in [(button,0),(button,dy),(0,dy)]:
        i = len(start)+5
        start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')

click(244,25,'page==1 && slider44==5 && grid[158]==100')
for n in range(6):
    click(75+n*152,80,f'slider55=={n}')
click(230,80,'slider55==1')
click(638,207,'slider58>10',dy=-44)
click(80,344,'slider57==1')
click(340,24,'page==2')
click(151,323,'grid[0]==35',dy=-35)
click(151,323,'!grid[0]',button=2)
click(223,209,'extended')
click(642,598,'grid[323]==-40',dy=40)
click(190,681,'slider40>10',dy=-42)
click(160,25,'!page')
click(115,375,'slider44==4')
click(858,362,'slider51>50',dy=-40)
click(858,362,'slider51==50',button=2)
click(470,22,'!slider40 && !slider44 && !grid[323]',1)
click(470,22,'slider55==1 && slider44==5 && grid[158]==100',9)
click(240,25,'page==1')
click(160,25,'page==0')
src=src.replace('@gfx 940 780','@gfx 940 780\n'+'\n'.join(start))
src+='\n'+'\n'.join(end)+'''
ui_ink(); sprintf(#qa_msg,"GUI %d/TOTAL %s   Wheel %.2f   Peak %.3f",qa_pass,#qa_fail,qa_most,qa_peak);
ui_text(340,762,#qa_msg,1,0);
'''.replace('TOTAL',str(len(end)))
src=src.replace('@gfx 940 780','''play_state&1 ? qa_most=max(qa_most,wheel_smooth[0]);
qa_peak=max(qa_peak,abs(spl0));
@gfx 940 780''')
project=(fx.parent/'Examples/Unfold.RPP').read_text()
project=project.replace('MAINSEND 1','MAINSEND 0').replace('bloom.jsfx',fixture.name)
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='BloomGUI',delete=False) as f:
    f.write(project)
    print(f.name)
