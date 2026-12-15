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
start = ['qa_frame+=1; qa_s=min(gfx_w/860,gfx_h/740); qa_menu=qa_cap=0;']
end = []
def click(x,y,check,menu=0,dy=0):
    for cap,offset in [(1,0),(1,dy),(0,dy)]:
        i = len(start)+5
        start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y+offset}*qa_s; qa_cap={cap}; qa_menu={menu};);')
    end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')
    print(i,check)

click(450,24,'patch[1]')
click(750,70,'patch[32]==6 && patch[158]==3',6)
click(70,395,'patch[35]==8 && patch[36]<0',9)
click(795,560,'slider11>40',dy=-80)
click(60,355,'patch[34]<0.9',dy=35)
click(700,100,'patch[33]')
click(780,100,'patch[154]==3 && !patch[158] && patch[35]==8',3)
click(355,160,'patch[153]==3 && patch[154]==2',1)
click(355,130,'patch[153]==2 && patch[154]==3',2)
click(355,130,'patch[153]==3 && !patch[20]',4)
click(820,725,'patch[3]')
click(220,20,'patch[1] && patch[32]==3 && patch[3]',2)
click(220,20,'!patch[1] && patch[8]==4',3)
click(220,20,'!patch[8] && !patch[20] && !patch[32] && !patch[164]',4)
click(220,20,'patch[8]==1 && patch[20]==2',1)
click(530,330,'patch[166]==4',5)
click(640,330,'patch[165]>0.5',dy=-25)
click(187,395,'patch[14]==9',10)
click(750,300,'patch[170]')
click(70,395,'patch[11]==11',12)
click(820,330,'!patch[164] && !patch[14] && !patch[26] && patch[11]==11',1)
click(187,395,'patch[14]==11',11)
click(750,300,'patch[164] && !patch[26]')
for i in range(4):
    click(350,70,f'patch[{154+i}]=={3+i}',6)
click(350,70,'pf_lane_count(patch+152)==6 && !patch[158]',2)
click(350,250,'patch[158]==6 && !patch[157]',3)
click(220,20,'patch[8]==1 && patch[20]==2',1)
src = src.replace('@gfx 860 740','@gfx 860 740\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
qa_frame==3 ? (
  pf_box_patch(100000,4);
  pf_lane_add(100000,100152,6);
  100000[11]=1; 100000[12]=-1; 100184[1]=1;
  qa.pf_box_tick(100000,100208,100184,size,1,1,-1);
  abs(qa.left-pf_gain(-36))<0.00001 && qa.right==-qa.left ? qa_pass+=1 : strcat(#qa_fail," gain");
  100000[1]=1; 100000[2]=0.5;
  qa.pf_box_tick(100000,100208,100184,size,1,1,-1);
  abs(qa.left-0.5*(1+pf_gain(-36)))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," blend");
  100184[1]=0;
  qa.pf_box_tick(100000,100208,100184,size,1,1,-1);
  qa.left==1 && qa.right==-1 ? qa_pass+=1 : strcat(#qa_fail," unity");
  qa_j=0; loop(5,pf_lane_add(100000,100152,6); qa_j+=1;);
  100000[1]=0; 100000[70]=0.5;
  qa.pf_box_tick(100000,100208,100184,size,1,1,-1);
  abs(qa.left-pf_gain(-18))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," sixth");
  pf_lane_edit(100000,100152,100158,5,3);
  100000[1]=1; 100000[2]=1;
  qa.pf_box_tick(100000,100208,100184,size,1,1,-1);
  abs(qa.left-pf_gain(-18))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," send");
  pf_lane_edit(100000,100158,100152,0,4);
  pf_lane_add(100000,100158,6);
  qa.pf_box_tick(100000,100208,100184,size,0.001,1,-1);
  qa.left==1 ? qa_pass+=1 : strcat(#qa_fail," reuse");
);
ui_ink(); sprintf(#qa_msg,"QA %d/TOTAL   Fail%s",qa_pass,#qa_fail);
ui_text(480,725,#qa_msg,1,1);
'''.replace('TOTAL',str(len(end)+6))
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
