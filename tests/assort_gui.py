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
src = src.replace('import assort-panel.jsfx-inc','').replace('@init',(fx/'assort-panel.jsfx-inc').read_text()+'\n',1)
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

click(450,24,'patch[1]==2')
click(220,24,'patch[1]==3')
click(150,255,'patch[340]<0.8',dy=40)
click(630,24,'patch[1]==7')
click(220,24,'patch[1]==6')
click(630,24,'patch[1]==2')
click(350,70,'patch[32]==6 && patch[302]==3',6)
click(70,395,'patch[35]==8 && patch[36]<0',9)
click(795,560,'slider11>40',dy=-80)
click(60,355,'patch[34]<0.9',dy=35)
click(345,95,'patch[33]')
click(390,95,'patch[298]==3 && !patch[302] && patch[35]==8',3)
click(185,146,'patch[297]==3 && patch[298]==2',1)
click(185,122,'patch[297]==2 && patch[298]==3',2)
click(185,122,'patch[297]==3 && !patch[20]',6)
click(820,725,'patch[3]')
click(100,635,'patch[1] && patch[32]==3 && patch[3]',2)
click(100,635,'!patch[1] && patch[8]==4',3)
click(100,635,'!patch[8] && !patch[20] && !patch[32] && !patch[320]',4)
click(100,635,'patch[8]==1 && patch[20]==2',1)
click(530,330,'patch[322]==4',5)
click(640,330,'patch[321]>0.5',dy=-25)
click(187,395,'patch[14]==9',10)
click(750,300,'patch[326]')
click(70,395,'patch[11]==11',12)
click(820,330,'!patch[320] && !patch[14] && !patch[26] && patch[11]==11',1)
click(187,395,'patch[14]==11',11)
click(750,300,'patch[320] && !patch[26]')
for i in range(4):
    click(140,70,f'patch[{298+i}]=={3+i}',6)
click(140,70,'pf_lane_count(patch+296)==6 && !patch[302]',2)
click(185,225,'patch[302]==6 && !patch[301]',3)
click(390,95,'patch[314]==6 && !patch[302]',5)
click(815,95,'patch[308]==6 && !patch[314]',5)
click(100,635,'patch[1]==2 && patch[308]==3',2)
click(100,635,'patch[8]==1',1)
click(313,305,'patch[344]==2',3)
click(115,305,'patch[8]==7 && !patch[344]',7)
click(313,305,'patch[344]==3',4)
click(115,305,'patch[8]==5',5)
click(255,305,'patch[344]==1')
click(350,305,'candy_page')
click(70,395,'patch[346]==9',10)
click(820,330,'!patch[346]',1)
click(115,305,'patch[8]==8 && !candy_page',8)
click(115,305,'patch[8]==9',9)
click(115,305,'patch[8]==11',11)
click(115,305,'patch[8]==10',10)
click(350,305,'candy_page')
click(70,355,'patch[345]>0.8',dy=-45)
click(115,305,'patch[8]==7',7)
click(100,635,'patch[8]==15 && patch[20]==13 && patch[32]==14 && patch[44]==12 && patch[1]==2',5)
click(55,95,'selected==1')
click(252,305,'patch[344]==1',2)
click(350,305,'candy_page')
click(272,95,'selected==2 && patch[354]==3')
click(252,305,'patch[354]==4',5)
click(350,305,'candy_page')
click(480,95,'selected==3')
click(350,305,'candy_page')
click(70,355,'patch[365]>0.85',dy=-45)
click(690,95,'selected==4')
click(252,305,'patch[374]==1')
click(350,305,'patch[374]==17')
click(350,335,'patch[374]==19')
click(350,365,'patch[374]==23')
click(350,395,'patch[374]==31')
click(100,635,'!patch[374]',5)
src = src.replace('@gfx 860 740','@gfx 860 740\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
qa_frame==4 ? (
  qa_m=0;
  loop(4,
    memset(190000,0,10);
    pf_eq_prepare(190000,srate/48,6,1,qa_m);
    qa_peak=qa_i=0;
    loop(960,
      qa_y=pf_eq_tick(190000,190005,sin(qa_i*$pi/24));
      qa_i>=864 ? qa_peak=max(qa_peak,abs(qa_y));
      qa_i+=1;
    );
    abs(qa_peak-(qa_m==0 ? pf_gain(6) : qa_m==3 ? 0 : pf_gain(3)))<0.005 ?
      qa_pass+=1 : strcat(#qa_fail," EQ");
    qa_m+=1;
  );
  pf_box_patch(100000,4);
  pf_lane_add(100000,100296,1);
  100344[0]=2;
  loop(512,qa.pf_box_tick(100000,100608,100584,size,1,1,-1););
  abs(qa.left)<0.00001 && abs(qa.right)<0.00001 ? qa_pass+=1 : strcat(#qa_fail," HP");
  100000[16]=0;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  qa.left==1 && qa.right==-1 ? qa_pass+=1 : strcat(#qa_fail," dry");
  qa_i=7;
  loop(5,
    pf_box_set(100000,1,qa_i);
    qa_diff=qa_peak=0;
    loop(512,
      qa.pf_box_tick(100000,100608,100584,size,1,0.4,-0.4);
      qa_peak=max(qa_peak,abs(qa.left));
      qa_diff=max(qa_diff,abs(qa.left+qa.right));
    );
    qa_peak>0 && qa_peak<2 && (qa_i==11 ? qa_diff>0.001 : qa_diff<0.001) ? qa_pass+=1 : strcat(#qa_fail," rack");
    qa_i+=1;
  );
);
qa_frame==3 ? (
  pf_box_patch(100000,4);
  pf_lane_add(100000,100296,6);
  100000[11]=1; 100000[12]=-1; 100584[1]=1;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  abs(qa.left-pf_gain(-36))<0.00001 && qa.right==-qa.left ? qa_pass+=1 : strcat(#qa_fail," gain");
  100000[1]=1;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  abs(qa.left-0.5*(1+pf_gain(-36)))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," blend");
  100584[1]=0;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  qa.left==1 && qa.right==-1 ? qa_pass+=1 : strcat(#qa_fail," unity");
  qa_j=0; loop(5,pf_lane_add(100000,100296,6); qa_j+=1;);
  100000[1]=0; 100000[70]=0.5;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  abs(qa.left-pf_gain(-18))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," sixth");
  pf_lane_edit(100000,100296,100302,5,3);
  100000[1]=1; 100000[340]=0;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  abs(qa.left-pf_gain(-18))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," send");
  pf_lane_edit(100000,100302,100296,0,4);
  pf_lane_add(100000,100302,6);
  qa.pf_box_tick(100000,100608,100584,size,0.001,1,-1);
  qa.left==1 ? qa_pass+=1 : strcat(#qa_fail," reuse");
  pf_box_patch(100000,4);
  qa_j=0;
  loop(4,
    pf_lane_add(100000,100296+6*qa_j,6);
    100000[10+qa_j*12]=1-(qa_j+1)/10;
    qa_j+=1;
  );
  ga=pf_gain(-3.6); gb=pf_gain(-7.2); gc=pf_gain(-10.8); gd=pf_gain(-14.4);
  qa_j=0;
  loop(8,
    100000[1]=qa_j;
    qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
    expected=qa_j==0 ? ga*gb*gc*gd :
      qa_j==1 ? (ga+gb)*gc*gd/2 :
      qa_j==2 ? ga*(gb+gc)*gd/2 :
      qa_j==3 ? (ga+gb+gc)*gd/3 :
      qa_j==4 ? ga*gb*(gc+gd)/2 :
      qa_j==5 ? (ga+gb)*(gc+gd)/4 :
      qa_j==6 ? ga*(gb+gc+gd)/3 : (ga+gb+gc+gd)/4;
    abs(qa.left-expected)<0.00001 && qa.right==-qa.left ? qa_pass+=1 : strcat(#qa_fail," route");
    qa_j+=1;
  );
  100000[340]=100000[341]=100000[342]=100000[343]=0;
  qa.pf_box_tick(100000,100608,100584,size,1,1,-1);
  !qa.left && !qa.right ? qa_pass+=1 : strcat(#qa_fail," zero");
);
qa_frame==5 ? (
  pf_box_patch(100000,4); memset(100608,0,512);
  pf_lane_add(100000,100296,12); 100344[0]=8;
  qa.pf_box_tick(100000,100608,100584,size,1,0.7,-0.2);
  abs(qa.left+0.2)<0.00001 && abs(qa.right-0.7)<0.00001 ? qa_pass+=1 : strcat(#qa_fail," swap");
  pf_box_set(100000,1,15); 100000[16]=0; 100000[1]=1;
  pf_lane_add(100000,100308,15); 100000[28]=0;
  pf_box_plan(100000,100608)==32 && 100608[497]==16 ? qa_pass+=1 : strcat(#qa_fail," plan");
  qa_i=qa_err=0;
  loop(70,
    qa.pf_box_tick(100000,100608,100584,size,1,qa_i==0,0);
    qa_dry.pf_align(100608,4,qa_i==0,0);
    qa_err+=abs(qa.left-(qa_i==32))+abs(qa_dry.left-qa.left);
    qa_i+=1;
  );
  qa_err<0.00001 ? qa_pass+=1 : strcat(#qa_fail," align");
  100000[9]=1;
  pf_box_plan(100000,100608)==16 ? qa_pass+=1 : strcat(#qa_fail," bypass");
);
qa_frame==6 || qa_frame==7 ? (
  pf_box_patch(100000,4); memset(100608,0,512);
  pf_lane_add(100000,100296,qa_frame==6 ? 13 : 14);
  100000[16]=1; 100344[0]=0; 100000[10]=0;
  qa_i=qa_peak=0;
  qa_at=qa_frame==6 ? floor(srate*15/max(1,tempo)) : floor(1423*srate/48000+0.5);
  qa_early=0;
  loop(min(qa_at+50,180000),
    qa.pf_box_tick(100000,100608,100584,size,1,qa_i==0,0);
    qa_i<qa_at ? qa_early+=abs(qa.left) : qa_peak=max(qa_peak,abs(qa.left));
    qa_i+=1;
  );
  !qa_early && qa_peak>0.001 ? qa_pass+=1 : strcat(#qa_fail,qa_frame==6 ? " echo" : " room");
);
ui_ink(); sprintf(#qa_msg,"QA %d/TOTAL   Fail%s",qa_pass,#qa_fail);
ui_text(480,725,#qa_msg,1,1);
'''.replace('TOTAL',str(len(end)+32))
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
