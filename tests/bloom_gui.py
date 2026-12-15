"""Open the printed RPP in a new REAPER tab, check GUI 23/23 before playback.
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
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('gfx_showmenu(#ui_menu)','qa_menu')
for key in ('x','y','cap'):
    src = src.replace('mouse_'+key,'qa_'+key)
start = ['!(play_state&1) ? qa_frame+=1; qa_s=min(gfx_w/1000,gfx_h/730); qa_menu=qa_cap=0;']
end = []
def click(x,y,check,menu=0,dy=0,button=1):
    for cap,offset in [(button,0),(button,dy),(0,dy)]:
        i = len(start)+5
        start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')

for n in range(6):
    click(75+n*162,80,f'slider5=={n}')
click(230,174,'slider1==3')
click(99,355,'slider11==1')
click(265,25,'page==1')
click(760,85,'slider25==6')
click(210,128,'slider26==1')
click(909,106,'slider27>10',dy=-50)
click(464,462,'slider52>10',dy=-50)
click(350,24,'page==2')
click(742,610,'slider35==100')
click(640,610,'slider35==0')
click(500,610,'slider35>25',dy=-60)
click(500,610,'slider35==0',button=2)
click(935,284,'slider49<14000',dy=40)
click(265,386,'slider23==slider49')
click(490,25,'slider5==2 && slider35==30',6)
click(490,25,'slider5==1 && !slider35 && slider49==14000',1)
click(160,25,'page==0')
src=src.replace('@gfx 1000 730','@gfx 1000 730\n'+'\n'.join(start))
src+='\n'+'\n'.join(end)+'''
ui_ink(); sprintf(#qa_msg,"GUI %d/TOTAL %s   Bloom %.2f   Peak %.3f",qa_pass,#qa_fail,qa_most,qa_peak);
ui_text(340,715,#qa_msg,1,0);
'''.replace('TOTAL',str(len(end)))
src=src.replace('@gfx 1000 730','''play_state&1 ? qa_most=max(qa_most,display_morph);
qa_peak=max(qa_peak,abs(spl0));
@gfx 1000 730''')
project=(fx.parent/'Examples/Unfold.RPP').read_text()
project=project.replace('MAINSEND 1','MAINSEND 0').replace('bloom.jsfx',fixture.name)
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='BloomGUI',delete=False) as f:
    f.write(project)
    print(f.name)
