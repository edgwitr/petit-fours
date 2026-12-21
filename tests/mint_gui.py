"""Open the printed RPP in a new REAPER tab, wait 4 seconds, check footer.
The test track has no master send. Close the tab before running --clean.
"""
from pathlib import Path
import sys
import tempfile

fx = Path(__file__).resolve().parents[1]/'Effects'
fixture = fx/'mint-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Cassata QA\n'):
        fixture.unlink()
    sys.exit()

src = (fx/'mint.jsfx').read_text().replace('desc:Petit Fours - Cassata','desc:Cassata QA')
src = src.replace('import panel.jsfx-inc','').replace('import poly.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n'+(fx/'poly.jsfx-inc').read_text()+'\n',1)
src=src.replace('gfx_showmenu(items)','qa_menu')
for key in ('x','y','cap'):
    src = src.replace('mouse_'+key,'qa_'+key)
start = ['!(play_state&1) && !qa_time ? qa_frame+=1; qa_s=min(gfx_w/940,gfx_h/780); qa_menu=qa_cap=0;']
end = []
def click(x,y,check,menu=0,dy=0,button=1):
    for cap,offset in [(button,0),(button,dy),(0,dy)]:
        i = len(start)+5
        start.append(f'!qa_time && qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    end.append(f'!qa_time && qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')

click(275,25,'page && slider5==5 && slider11==5 && grid[176]==55')
click(150,323,'grid[0]==4 && !ui_cell',dy=-40,button=9)
click(150,323,'grid[0]==4 && !ui_cell')
click(150,323,'!grid[0] && !ui_cell')
click(150,323,'grid[0]==35',dy=-35)
click(150,323,'grid[0]==35',button=2)
click(150,323,'grid[0]==35')
click(150,323,'!grid[0]')
click(885,598,'grid[191]==-40',dy=40)
click(885,75,'slider38==4')
click(760,681,'slider43>10',dy=-55)
click(170,25,'!page')
click(121,130,'slider1==4')
click(860,112,'slider30>50',dy=-35)
click(860,112,'slider30>50')
click(860,112,'slider30==50')
click(440,25,'!slider43 && !grid[191] && slider1==3 && slider5==1',1)
click(440,25,'slider1==4 && grid[176]==55',33)
click(440,25,'slider5==5 && slider11==5 && grid[176]==55',32)
click(275,25,'page')
# Drive the embedded branch at three aspect ratios inside REAPER.
src=src.replace('gfx_ext_flags&1 ?', 'qa_embed ?')
start.append('qa_embed=0;')
for w,h,cols in [(320,64,4),(128,128,2),(72,180,1)]:
    for n in range(4):
        x=(n%cols+.5)*w/cols
        y=(n//cols+.5)*h*cols/4
        i=len(start)+5
        for cap,offset in [(1,0),(1,-36),(0,-36)]:
            start.append(f'qa_frame=={i} ? (qa_embed=1; qa_w={w}; qa_h={h}; qa_x={x}; qa_y={y+offset}; qa_cap={cap};);')
            i+=1
        end.append(f'qa_frame=={i-1} ? (abs(slider({40+n})-30)<0.01 ? qa_pass+=1 : strcat(#qa_fail," {i-1}"); slider({40+n})=0;);')
before,embedded=src.split('function pf_embed_macros',1)
embedded,after=embedded.split('\npf_midi_init',1)
src=before+'function pf_embed_macros'+embedded.replace('gfx_w','qa_w').replace('gfx_h','qa_h')+'\npf_midi_init'+after
src=src.replace('@gfx 940 780','@gfx 940 780\n'+'\n'.join(start))
src+='\n'+'\n'.join(end)+'''
ui_ink(); sprintf(#qa_msg,"GUI %d/TOTAL  failed %s",qa_pass,#qa_fail);
ui_text(350,761,#qa_msg,1,0);
'''.replace('TOTAL',str(len(end)))
project=(fx.parent/'Examples/CassataRush.RPP').read_text().split('  <TRACK\n')[1]
project=project.replace('MAINSEND 1','MAINSEND 0').replace('mint.jsfx',fixture.name)
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='MintGUI',delete=False) as f:
    f.write('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n'+project+'>\n')
    print(f.name)
