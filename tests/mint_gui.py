"""Build a temporary REAPER fixture. Replay logical input at the JSFX
boundary only, then monitor real mouse input and display what JSFX receives.
Menu results are simulated throughout. No system mouse events. Run with --clean after closing the test project.
"""
from pathlib import Path
import re
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
fixture = fx / 'mint-gui-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Mint GUI check\n'):
        fixture.unlink()
    sys.exit()

frames = []
def click(x,y,test='',menu=0,button=1,dy=0):
    frames.append((x,y,button,menu,''))
    if dy:
        frames.append((x,y+dy,button,0,''))
    frames.append((x,y+dy,0,0,test))

click(164,575,'ui_page==1')
click(261,575,'ui_page==2')
click(357,575,'ui_page==3')
click(234,658,'rates[1]==1 && ui_selected==17')
click(209,681,'rates[1]==2',dy=-40)
click(273,681,'synced[1]==1')
click(234,659,'shapes[3]==4',menu=5)
click(448,575,'ui_arm')
click(622,146,'grid[170]==25 && !ui_arm && slider13==2400')
click(63,734,'grid[170]==45',dy=-20)
click(63,778,'via[90]==19',menu=20) # C, D, E
click(276,606,'rates[1]==2 && grid[170]==45',menu=2)
click(276,606,'!rates[1] && !synced[1] && !shapes[3] && !grid[170] && !via[90]',menu=1)
click(234,658,'rates[1]==1 && !grid[170]')
click(209,681,'rates[1]==4',dy=-80)
click(209,681)
click(209,681,'rates[1]==1')
click(448,575,'ui_arm')
click(727,146,'grid[171]==25')
click(149,734,'!grid[171]',button=2)
click(420,606,'!rates[2] && !grid[160] && !via[80] && grid[216]==45 && grid[217]==-45',menu=1)
click(234,630,'ui_selected==17')
click(448,575,'ui_arm')
click(727,146,'grid[171]==25 && rates[1]==1')
click(149,778,'via[91]==13',menu=6)
click(273,681,'synced[1]==1')
click(209,681,'rates[1]==2',dy=-40)
click(234,659,'shapes[3]==1',menu=2)

src = (fx/'mint.jsfx').read_text().replace('desc:Petit Fours - Mint','desc:Mint GUI check')
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src = re.sub(r'gfx_showmenu\([^)]*\)', 'qa_menu', src)
src = src.replace('mouse_x','qa_x').replace('mouse_y','qa_y').replace('mouse_cap','qa_cap')
start = ['qa_frame+=1; qa_x=mouse_x; qa_y=mouse_y; qa_cap=mouse_cap; qa_menu=0;',
         'mouse_cap&3 ? (qa_seen+=1; qa_lastx=mouse_x; qa_lasty=mouse_y;);',
         'qa_s=min(gfx_w/900,gfx_h/830);']
end = []
for i,(x,y,b,m,check) in enumerate(frames,10):
    start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y}*qa_s; qa_cap={b}; qa_menu={m};);')
    if check:
        end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')
        print(i,check)
src = src.replace('@gfx 900 830','@gfx 900 830\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
ui_ink();
sprintf(#qa_msg,"QA %d/%d   Fail%s   Mouse %d,%d  presses %d at %d,%d",qa_pass,TOTAL,#qa_fail,mouse_x,mouse_y,qa_seen,qa_lastx,qa_lasty);
ui_text(435,813,#qa_msg,3,1);
'''.replace('TOTAL',str(len(end)))
with fixture.open('x') as f:
    f.write(src)
project = (root/'Examples/MintRack.RPP').read_text().replace('MAINSEND 1','MAINSEND 0')
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='MintGUI',delete=False) as f:
    f.write(project.replace('dotfiles/mint.jsfx','dotfiles/'+fixture.name))
    print(f.name)
