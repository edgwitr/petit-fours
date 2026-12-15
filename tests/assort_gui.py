"""Open the printed RPP in a fresh REAPER tab. Check the footer, close, run --clean.
Simulates mouse input and menu choices at the JSFX boundary only.
"""
from pathlib import Path
import sys
import tempfile

fx = Path(__file__).resolve().parents[1]/'Effects'
fixture = fx/'assort-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Assort QA\n'):
        fixture.unlink()
    sys.exit()

src = (fx/'assort.jsfx').read_text().replace('desc:Petit Fours - Assort','desc:Assort QA')
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('gfx_showmenu(menu)','qa_menu')
for key in ('x','y','cap'):
    src = src.replace('mouse_'+key,'qa_'+key)
start = ['qa_frame+=1; qa_s=min(gfx_w/860,gfx_h/650); qa_menu=qa_cap=0;']
end = []
def click(x,y,check,menu=0,dy=0):
    for cap,offset in [(1,0),(1,dy),(0,dy)]:
        i = len(start)+5
        start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')
    print(i,check)

click(450,24,'patch[1]')
click(530,70,'patch[32]==6',6)
click(502,165,'patch[35]==8 && patch[36]<0',9)
click(795,470,'slider11>40',dy=-80)
click(502,121,'patch[34]<0.9',dy=35)
click(680,70,'patch[33]')
click(780,70,'patch[44]==6 && patch[47]==8 && !patch[32]',4)
click(820,635,'patch[3]')
click(220,20,'patch[1] && patch[44]==3 && patch[3]',2)
click(220,20,'!patch[1] && patch[8]==4',3)
click(220,20,'!patch[8] && !patch[20] && !patch[32]',4)
click(220,20,'patch[8]==1 && patch[20]==2',1)
click(130,380,'patch[5]==4',5)
click(240,380,'patch[4]>0.5',dy=-25)
click(187,164,'patch[14]==9',10)
src = src.replace('@gfx 860 650','@gfx 860 650\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
qa_frame==3 ? (
  pf_box_patch(100000,4);
  pf_box_set(100008,6);
  100000[11]=1; 100000[12]=-1; 100064[1]=1;
  qa.pf_box_tick(100000,100080,100064,size,1,1,-1);
  abs(qa.left-pf_gain(-36))<0.00001 && qa.right==-qa.left ? qa_pass+=1 : strcat(#qa_fail," gain");
  100000[1]=1; 100000[2]=0.5;
  qa.pf_box_tick(100000,100080,100064,size,1,1,-1);
  abs(qa.left-0.5*(1+pf_gain(-36)))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," blend");
  100064[1]=0;
  qa.pf_box_tick(100000,100080,100064,size,1,1,-1);
  qa.left==1 && qa.right==-1 ? qa_pass+=1 : strcat(#qa_fail," unity");
);
ui_ink(); sprintf(#qa_msg,"QA %d/TOTAL   Fail%s",qa_pass,#qa_fail);
ui_text(480,635,#qa_msg,1,1);
'''.replace('TOTAL',str(len(end)+3))
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='AssortQA',delete=False) as f:
    f.write("""<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/assort-check.jsfx" ""
        0 0 100 0 0 0 0 0 0 0 0
      >
    >
  >
>
""")
    print(f.name)
