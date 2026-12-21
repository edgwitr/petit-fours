"""Open the printed RPP in a fresh REAPER tab. Check the footer, close, run --clean.
Simulates mouse input and menu choices at the JSFX boundary only.
"""
from pathlib import Path
from native_source import probe_source
import sys
import tempfile

fx = Path(__file__).resolve().parents[1]/'Effects'
stripe='--stripe' in sys.argv
fixture = fx/('assort-stripe-check.jsfx' if stripe else 'assort-check.jsfx')
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Assort QA\n'):
        fixture.unlink()
    sys.exit()

src = probe_source((fx/'assort.jsfx').read_text(), 'desc:Assort QA')
src = src.replace('import assort-panel.jsfx-inc','').replace('@init',(fx/'assort-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import pattern-panel.jsfx-inc','').replace('@init',(fx/'pattern-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import link-panel.jsfx-inc','').replace('@init',(fx/'link-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import impulse-panel.jsfx-inc','').replace('@init',(fx/'impulse-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('gfx_showmenu(items)','qa_menu')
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

click(470,332,'box_edit==1')
click(515,474,'patch[585]==90',dy=-90)
click(762,340,'patch[586]==1')
click(750,474,'patch[586]==3')
click(790,300,'!box_edit')
click(450,24,'patch[1]==2')
click(220,24,'patch[1]==3')
click(150,255,'patch[340]<0.8',dy=40)
click(630,24,'patch[1]==7')
click(220,24,'patch[1]==6')
click(630,24,'patch[1]==2')
click(350,70,'patch[32]==6 && patch[302]==3',6)
click(70,395,'patch[35]==8 && patch[36]<0',9)
click(48,395,'patch[35]==8 && patch[36]==-0.4',0)
click(48,395,'patch[35]==2 && patch[36]==-0.4',3)
click(48,395,'!patch[35] && !patch[36]',1)
click(48,395,'patch[35]==8 && patch[36]==-0.4',9)
click(135,395,'layer_pair==35 && !layer_synth')
click(260,330,'layer_extra[0]==1',2)
click(490,333,'layer_extra[1]>0',dy=-50)
click(260,375,'layer_extra[2]==9',10)
click(645,288,'patch[35]==1 && layer_extra[0]==9 && !layer_extra[2]')
click(630,220,'!layer_pair')
click(70,395,'layer_pair==35')
click(644,335,'patch[35]==1 && !layer_extra[0]')
click(630,220,'!layer_pair')
click(70,395,'patch[35]==8',9)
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
click(750,300,'patch[326]',1)
click(70,395,'patch[11]==11',12)
click(820,330,'!patch[320] && !patch[14] && !patch[26] && patch[11]==11',1)
click(187,395,'patch[14]==11',11)
click(750,300,'patch[320] && !patch[26]',1)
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
click(70,395,'patch[346]==1 && pf_box_hidden(5,0,1) && !pf_box_hidden(5,5,1) && pf_box_hidden(5,5,0) && pf_box_hidden(16,2,0) && pf_box_hidden(7,1,3)',2)
click(350,305,'!candy_page')
click(236,634,'targets_macro==1 && target_count==1')
click(353,136,'!targets_macro && selected==1 && candy_page')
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
click(100,635,'patch[8]==10 && patch[344]==1 && patch[20]==18 && patch[32]==17',6)
click(252,305,'!patch[344]')
click(252,305,'patch[344]')
click(115,305,'patch[8]==16 && !patch[344]',16)
click(252,305,'patch[344]')
click(350,305,'candy_page')
click(205,355,'patch[348]>0.4',dy=-50)
click(115,305,'patch[8]==17 && !candy_page',17)
click(115,305,'patch[8]==18',18)
click(100,635,'patch[344]==1',6)
click(100,635,'patch[8]==22 && patch[20]==19 && patch[32]==21 && patch[44]==24 && patch[1]==2',7)
click(350,305,'candy_page')
click(70,355,'patch[345]<0.75',dy=40)
click(100,635,'patch[8]==20 && patch[20]==23 && patch[32]==24 && patch[356]==3',8)
for t in range(19,51):
    click(115,305,f'patch[8]=={t}',t)
click(100,635,'patch[8]==29 && patch[20]==26 && patch[32]==28 && patch[44]==31 && patch[50]==4',9)
click(100,635,'patch[8]==45 && patch[20]==43 && patch[32]==44 && patch[44]==47 && patch[53]==4',menu=11)
click(740,95,'selected==4')
click(85,355,'patch[46]==1',2)
click(85,355,'patch[46]==0',1)
click(100,635,'patch[8]==34 && patch[20]==35 && patch[32]==41 && patch[44]==39 && patch[50]==4',10)
click(379,560,"slider7>50 && pf_box_mixed(patch+49,pf_box_more(patch,4,1),src)>=0.5",dy=-110)
click(379,560,"slider7<50 && pf_box_mixed(patch+49,pf_box_more(patch,4,1),src)<0.5",dy=110)
click(100,635,'!patch[8]',4)
click(140,70,'patch[8]==1',1)
click(750,300,'box_edit==1 && patch[320]==2 && patch[587]==8',2)
click(475,337,'patch[587]==16',16)
click(460,460,'patch[588]<-0.8')
click(780,338,'!patch[588]')
click(461,370,'patch[588]>0.9')
click(790,300,'!box_edit')
click(750,300,'box_edit==2 && patch[653]==9 && patch[654]==1',4)
click(470,366,'patch[653]==8',9)
click(470,366,'patch[653]==9',10)
click(698,366,'patch[654]==5',6)
click(600,438,'patch[655]==4')
click(470,404,'!patch[655]')
click(790,300,'!box_edit')
click(70,395,'patch[11]==10',11)
click(750,300,'box_edit==3 && patch[723]==64',3)
click(456,370,'patch[725]>0.9')
click(790,300,'!box_edit')
click(820,330,'!patch[653] && patch[654]==5 && patch[11]==10',1)
click(820,330,'!patch[11] && !patch[12] && patch[326]==3',1)
click(100,635,'patch[11]==10 && patch[14]==11 && patch[653]==9 && patch[654]==1',12)
click(236,634,'targets_macro==1 && target_count==1')
click(353,136,'!targets_macro && box_edit==2')
click(790,300,'!box_edit')
click(236,634,'targets_macro==1')
click(557,75,'targets_macro==8 && !target_count')
click(785,75,'!targets_macro')
click(236,634,'target_count==1')
click(785,75,'!targets_macro')
click(134,395,'layer_pair==11')
click(280,331,'layer_extra[0]==2',3)
click(631,218,'!layer_pair')
click(70,395,'layer_pair==11')
if stripe:
    click(631,218,'!layer_pair')
    click(236,634,'targets_macro==1')
    click(196,75,'targets_macro==2 && target_count==1')
    click(353,136,'!targets_macro && selected==1')
    click(70,395,'layer_pair==11 && layer_extra[0]==2')
    click(510,332,'layer_extra[1]<-0.56',dy=13)
src = src.replace('@gfx 860 740','@gfx 860 740\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
qa_frame==4 ? (
  // Opposing depths cancel before clamping. Exercise the final More field.
  qa_pair=pf_box_field(100000,24,5)+1; qa_extra=pf_box_more(100000,24,5);
  qa_pair[-1]=0.75; qa_pair[0]=1; qa_pair[1]=0.75;
  qa_extra[0]=2; qa_extra[1]=-0.5; qa_extra[2]=3; qa_extra[3]=-0.5;
  qa_extra[4]=14; qa_extra[5]=0.125; memset(101856,1,15);
  qa_extra+6==101856 && pf_layer_valid(qa_pair,qa_extra,14) &&
    pf_box_mixed(qa_pair-1,qa_extra,101856)==0.625 ? qa_pass+=1 : strcat(#qa_fail," sum");
  pf_layer_clear(qa_pair,qa_extra,1,2);
  qa_pair[0]==3 && qa_pair[1]==-0.5 && qa_extra[0]==14 && !qa_extra[2] &&
    !qa_extra[4] ? qa_pass+=1 : strcat(#qa_fail," compact");
  qa_extra[2]=3; pf_layer_restore(qa_pair,qa_extra,14);
  qa_pair[0]==3 && !qa_extra[0] && !qa_extra[2] ? qa_pass+=1 : strcat(#qa_fail," restore");
  qa_i=1; qa_ok=pf_box_size()==1856;
  loop(12,pf_box_patch(100000,qa_i); qa_ok*=pf_box_valid(100000); qa_i+=1;);
  qa_ok ? qa_pass+=1 : strcat(#qa_fail," banks");
  qa_lane=pf_box_lane(100000,0); qa_other=pf_box_lane(100000,1);
  qa_other[0]=1; !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," duplicate");
  qa_other[0]=0; qa_lane[0]=25; !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," range");
  qa_lane[0]=1.5; !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," fractional");
  qa_lane[0]=0; !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," orphan");
  qa_lane[1]=1; !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," gap");
  qa_lane[1]=0; qa_lane[0]=2; !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," empty");
  qa_lane[0]=1; 100000[8]=pf_fx_count()+1;
  !pf_box_valid(100000) ? qa_pass+=1 : strcat(#qa_fail," unknown");
  pf_box_patch(100000,12); memset(101856,0,24); memset(101880,0,6);
  pf_box_clock(100000,101880,101856); memset(101880,0,6);
  101856[1]=0.5; pf_box_mod_tick(100000,101880,101856);
  101856[10]==0.5 && pf_box_mixed(100010,pf_box_more(100000,1,0),101856)==0.715 ? qa_pass+=1 : strcat(#qa_fail," product");
  101880[0]=0.125; 101880[2]=0.5; pf_box_mod_tick(100000,101880,101856);
  101856[10]==-0.3 && 101856[11]==1 ? qa_pass+=1 : strcat(#qa_fail," phase");
  !pf_box_input_valid(100000,1,10) && !pf_box_input_valid(100000,1,11) &&
    pf_box_input_valid(100000,1,9) ? qa_pass+=1 : strcat(#qa_fail," cycle");
  pf_box_patch(100000,4); pf_box_mod(100000,5,1);
  pf_box_plan(100000,101880,101856); pf_box_mod_tick(100000,101880,101856);
  qa_m=101856[14]; pf_box_mod(100000,5,0);
  pf_box_plan(100000,101880,101856); pf_box_mod_tick(100000,101880,101856);
  qa.pf_box_render(100000,101880,101856,size,1,2,-2,1,-1,0.25);
  qa_m && !101856[14] && !101880[5] && !101880[14] && qa.left==1.25 && qa.right==-1.25 ?
    qa_pass+=1 : strcat(#qa_fail," empty");
  memset(101856,0,24); memset(101880,0,512);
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
  loop(512,qa.pf_box_audio(100000,101880,101856,size,1,1,-1););
  abs(qa.left)<0.00001 && abs(qa.right)<0.00001 ? qa_pass+=1 : strcat(#qa_fail," HP");
  100000[16]=0;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  qa.left==1 && qa.right==-1 ? qa_pass+=1 : strcat(#qa_fail," dry");
  qa_i=7;
  loop(5,
    pf_box_set(100000,1,qa_i);
    qa_diff=qa_peak=0;
    loop(512,
      qa.pf_box_audio(100000,101880,101856,size,1,0.4,-0.4);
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
  100000[11]=1; 100000[12]=-1; 101856[1]=1;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  abs(qa.left-pf_gain(-36))<0.00001 && qa.right==-qa.left ? qa_pass+=1 : strcat(#qa_fail," gain");
  100000[1]=1;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  abs(qa.left-0.5*(1+pf_gain(-36)))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," blend");
  101856[1]=0;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  qa.left==1 && qa.right==-1 ? qa_pass+=1 : strcat(#qa_fail," unity");
  qa_j=0; loop(5,pf_lane_add(100000,100296,6); qa_j+=1;);
  100000[1]=0; 100000[70]=0.5;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  abs(qa.left-pf_gain(-18))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," sixth");
  !pf_lane_add(100000,100302,0) && !pf_lane_add(100000,100302,pf_fx_count()+1) &&
    !100302[0] && !100000[80] ? qa_pass+=1 : strcat(#qa_fail," invalid");
  qa_id=pf_lane_add(100000,100302,6);
  !pf_lane_edit(100000,100302,100296,0,3) && qa_id==7 && 100302[0]==7 &&
    100296[5]==6 && !pf_lane_add(100000,100296,1) ? qa_pass+=1 : strcat(#qa_fail," full");
  !pf_lane_edit(100000,100302,100302,0,3) && !pf_order_add(100302,6,7) &&
    pf_lane_count(100302)==1 ? qa_pass+=1 : strcat(#qa_fail," same");
  pf_lane_edit(100000,100302,100296,0,4);
  pf_lane_edit(100000,100296,100302,5,3);
  100000[1]=1; 100000[340]=0;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  abs(qa.left-pf_gain(-18))<0.00001 ? qa_pass+=1 : strcat(#qa_fail," send");
  qa_rev=100000[79]; 100394[9]=1;
  pf_lane_edit(100000,100302,100296,0,4);
  !100394[9] && !100000[68] && 100000[79]==qa_rev && pf_lane_add(100000,100302,6)==6 &&
    100000[79]==qa_rev+1 ? qa_pass+=1 : strcat(#qa_fail," revision");
  qa.pf_box_audio(100000,101880,101856,size,0.001,1,-1);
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
    qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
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
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  !qa.left && !qa.right ? qa_pass+=1 : strcat(#qa_fail," zero");
);
qa_frame==5 ? (
  pf_box_patch(100000,4); memset(101880,0,512);
  pf_lane_add(100000,100296,12); 100344[0]=8;
  qa.pf_box_audio(100000,101880,101856,size,1,0.7,-0.2);
  abs(qa.left+0.2)<0.00001 && abs(qa.right-0.7)<0.00001 ? qa_pass+=1 : strcat(#qa_fail," swap");
  pf_box_set(100000,1,15); 100000[16]=0; 100000[1]=1;
  pf_lane_add(100000,100308,15); 100000[28]=0;
  pf_box_plan(100000,101880,101856)==32 && 101880[497]==16 ? qa_pass+=1 : strcat(#qa_fail," plan");
  qa_i=qa_err=0;
  loop(70,
    qa.pf_box_audio(100000,101880,101856,size,1,qa_i==0,0);
    qa.pf_box_mix(101880,qa_i==0,-(qa_i==0),0.5);
    qa_err+=abs(qa.left-(qa_i==32))+abs(qa.right+0.5*qa.left);
    qa_i+=1;
  );
  qa_err<0.00001 ? qa_pass+=1 : strcat(#qa_fail," align");
  100000[9]=1;
  pf_box_plan(100000,101880,101856)==16 ? qa_pass+=1 : strcat(#qa_fail," bypass");
);
qa_frame==6 || qa_frame==7 ? (
  pf_box_patch(100000,4); memset(101880,0,512);
  pf_lane_add(100000,100296,qa_frame==6 ? 13 : 14);
  100000[16]=1; 100344[0]=0; 100000[10]=0;
  qa_i=qa_peak=0;
  qa_at=qa_frame==6 ? floor(srate*15/max(1,tempo)) : floor(1423*srate/48000+0.5);
  qa_early=0;
  loop(min(qa_at+50,180000),
    qa.pf_box_audio(100000,101880,101856,size,1,qa_i==0,0);
    qa_i<qa_at ? qa_early+=abs(qa.left) : qa_peak=max(qa_peak,abs(qa.left));
    qa_i+=1;
  );
  !qa_early && qa_peak>0.001 ? qa_pass+=1 : strcat(#qa_fail,qa_frame==6 ? " echo" : " room");
);
qa_frame==8 ? (
  memset(101880,0,512); memset(101856,0,15);
  pf_box_patch(100000,4); pf_lane_add(100000,100296,16);
  qa.pf_box_audio(100000,101880,101856,size,1,0.0001,0);
  abs(qa.left-0.0000001)<0.00000001 ? qa_pass+=1 : strcat(#qa_fail," floor");
  loop(1000,qa.pf_box_audio(100000,101880,101856,size,1,0.1,-0.5););
  qa.right< -0.49 && abs(qa.right+5*qa.left)<0.00001 ? qa_pass+=1 : strcat(#qa_fail," gate");
  qa.pf_box_audio(100000,101880,101856,size,1,0.0001,0);
  qa.left>0.000099 ? qa_pass+=1 : strcat(#qa_fail," hold");
  memset(190000,0,4);
  abs(pf_shell(190000,0.01,-20,60,2,1,0,1,1)-0.1)<0.000001 ? qa_pass+=1 : strcat(#qa_fail," expand");
  pf_box_set(100000,1,17);
  qa.pf_box_audio(100000,101880,101856,size,1,4,-2);
  abs(qa.left-pf_gain(-1))<0.00001 && qa.left==-2*qa.right ? qa_pass+=1 : strcat(#qa_fail," limit");
  qa.pf_box_audio(100000,101880,101856,size,1,0.4,0);
  qa.left>0.08 && qa.left<0.1 ? qa_pass+=1 : strcat(#qa_fail," release");
  pf_box_set(100000,1,18);
  qa.pf_box_audio(100000,101880,101856,size,1,4,-0.2);
  abs(qa.left-pf_gain(-1))<0.00001 && qa.right==-0.2 ? qa_pass+=1 : strcat(#qa_fail," hard");
  abs(pf_shard(-1,1,0.5)+0.875)<0.00001 && pf_shard(2,1,1)==1 ? qa_pass+=1 : strcat(#qa_fail," soft");
  pf_box_set(100000,1,10); 100344[0]=1;
  pf_box_plan(100000,101880,101856);
  spl2=spl3=0;
  qa.pf_box_audio(100000,101880,101856,size,1,1,-1);
  qa.left==1 ? qa_pass+=1 : strcat(#qa_fail," silentkey");
  spl3=1;
  loop(4096,qa.pf_box_audio(100000,101880,101856,size,1,0.1,-0.1););
  qa.left<0.03 && qa.right==-qa.left ? qa_pass+=1 : strcat(#qa_fail," duck");
  pf_box_set(100000,1,15); pf_lane_add(100000,100302,10);
  100354[0]=1; 100000[1]=1; pf_lane_edit(100000,100302,100308,0,3);
  memset(101880,0,512); pf_box_plan(100000,101880,101856);
  qa.pf_box_audio(100000,101880,101856,size,1,0,0);
  spl3=0;
  loop(15,qa.pf_box_audio(100000,101880,101856,size,1,0,0););
  !101880[41] ? qa_pass+=1 : strcat(#qa_fail," earlykey");
  qa.pf_box_audio(100000,101880,101856,size,1,0,0);
  101880[41]>0 && !qa.left && !qa.right ? qa_pass+=1 : strcat(#qa_fail," keydelay");
);
qa_frame>=9 && qa_frame<=14 ? (
  qa_type=qa_frame+10;
  pf_box_patch(100000,4); memset(101880,0,512); memset(101856,0,15);
  pf_lane_add(100000,100296,qa_type);
  100000[16]=0;
  qa.pf_box_audio(100000,101880,101856,size,1,0.3,-0.2);
  qa.left==0.3 && qa.right==-0.2 ? qa_pass+=1 : strcat(#qa_fail," dryFX");
  pf_box_set(100000,1,qa_type); 100000[16]=1;
  qa_peak=qa_diff=qa_i=0;
  loop(ceil(0.05*srate),
    qa_signal=sin(qa_i*2*$pi*337/srate)*0.65;
    qa.pf_box_audio(100000,101880,101856,size,1,qa_signal,-qa_signal);
    qa_i>0.025*srate ? (
      qa_peak=max(qa_peak,abs(qa.left));
      qa_diff=max(qa_diff,abs(qa.left-qa_signal));
    );
    qa_i+=1;
  );
  qa_peak>0.01 && qa_peak<2 && qa_diff>0.01 ? qa_pass+=1 : (
    sprintf(#qa_bad," wet%d",qa_type); strcat(#qa_fail,#qa_bad);
  );
);
qa_frame==15 ? (
  pf_wavefold(1.5)==0.5 && pf_wavefold(-2.5)==0.5 && pf_wavefold(4)==0 ?
    qa_pass+=1 : strcat(#qa_fail," fold");
  memset(190000,0,10); memset(190016,1,size*2);
  qa_i=qa_early=0;
  loop(101,
    comb.pf_comb(190000,190016,size,qa_i==0,0,srate/100,-0.75);
    qa_i<100 ? qa_early+=abs(comb.left)+abs(comb.right);
    qa_i+=1;
  );
  qa_early<0.000001 && abs(comb.left-1)<0.000001 && !comb.right ?
    qa_pass+=1 : strcat(#qa_fail," comb");
  loop(100,comb.pf_comb(190000,190016,size,0,0,srate/100,-0.75););
  abs(comb.left+0.75*pf_soft(1))<0.000001 ? qa_pass+=1 : strcat(#qa_fail," feedback");
);
qa_frame==16 ? (
  memset(190000,0,128);
  qa_err=qa_i=0;
  loop(512,
    qa_l=sin(qa_i*0.39); qa_r=cos(qa_i*0.18);
    qa_low.pf_crossover(190000,qa_l,qa_r,qa_i/512,0.5,0);
    qa_high.pf_crossover(190016,qa_l,qa_r,qa_i/512,0,0.5);
    qa_err=max(qa_err,pf_peak(qa_low.left+qa_high.left-qa_l,qa_low.right+qa_high.right-qa_r));
    qa_i+=1;
  );
  qa_err<0.000001 ? qa_pass+=1 : strcat(#qa_fail," split");
  qa_enc.pf_mid_side(0.71,-0.3,0.5,0.5);
  qa_dec.pf_mid_side(qa_enc.left,qa_enc.right,0.5,0.5);
  pf_peak(qa_dec.left-0.71,qa_dec.right+0.3)<0.000001 ? qa_pass+=1 : strcat(#qa_fail," MS");
  qa_test.pf_transient(190064,0.5,0,0.8,0.5,1);
  qa_test.left>0.7 && !qa_test.right ? qa_pass+=1 : strcat(#qa_fail," onset");
  qa_i=0; qa_err=0; memset(190096,1,size*2);
  loop(10,
    qa_test.pf_stereo_delay(190080,size,!qa_i,!qa_i,0,375/srate);
    qa_err+=pf_peak(qa_test.left-(!qa_i),qa_test.right-0.5*(qa_i==7 || qa_i==8));
    qa_i+=1;
  );
  qa_err<0.000001 ? qa_pass+=1 : strcat(#qa_fail," taps");
);
qa_frame==17 ? (
  memset(190000,0,128); qa_i=0;
  loop(ceil(srate*0.1),
    qa_sig=sin(2*$pi*3000*qa_i/srate);
    qa_b.pf_two_band(190000,0.7,0.7,0.5,0.5,1,0.5,0.4);
    qa_q.pf_dynamic_eq(190016,qa_sig,0,log(100)/log(600),0.4,0.5,1/3);
    qa_s.pf_deess(190032,qa_sig,0,0,0.5,0.5);
    qa_mono.pf_mono_bass(190048,1,0,0.5,1);
    qa_i+=1;
  );
  qa_b.left<0.3 && qa_b.left>0.01 && qa_b.left==qa_b.right ? qa_pass+=1 : strcat(#qa_fail," comp");
  190016[4]>6 && !qa_q.right ? qa_pass+=1 : strcat(#qa_fail," bell");
  190032[4]>6 && !qa_s.right ? qa_pass+=1 : strcat(#qa_fail," ess");
  pf_peak(qa_mono.left-0.5,qa_mono.right-0.5)<0.00001 ? qa_pass+=1 : strcat(#qa_fail," bass");
);
// Verify actual sample positions and shifted spectral bins, independently
// of the standalone/rack parity test. Dirty history must remain inaudible.
qa_frame==18 ? (
  qa_bf=210000; memset(qa_bf,0,64); memset(qa_bf+64,1,320000);
  qa_i=qa_err=0;
  loop(130,
    qa_tm.pf_delay(qa_bf,!qa_i,0,64.5*1000/srate,0,100);
    qa_err+=pf_peak(qa_tm.left-0.5*(qa_i==64 || qa_i==65),qa_tm.right);
    qa_i+=1;
  );
  qa_err<0.00001 ? qa_pass+=1 : strcat(#qa_fail," delay");
  memset(qa_bf,0,64); qa_i=qa_err=0;
  loop(200,
    qa_tm.pf_multitap(qa_bf,!qa_i,!qa_i,50*1000/srate,0,100,100*1000/srate,150*1000/srate,100);
    qa_err+=pf_peak(qa_tm.left-(2*(qa_i==50)+(qa_i==100))/3,
                    qa_tm.right-(2*(qa_i==150)+(qa_i==100))/3);
    qa_i+=1;
  );
  qa_err<0.00001 ? qa_pass+=1 : strcat(#qa_fail," taps3");
  memset(qa_bf,0,64); qa_i=qa_err=0;
  loop(512,
    qa_tm.pf_reverse(qa_bf,qa_i/512,0,128*1000/srate,0,100);
    qa_i==320 ? qa_err=abs(qa_tm.left-191/512);
    qa_i+=1;
  );
  qa_err<0.00001 ? qa_pass+=1 : strcat(#qa_fail," reverse");
);
qa_frame>=19 && qa_frame<=22 ? (
  qa_bf=210000; memset(qa_bf,0,64);
  qa_i=qa_re=qa_im=qa_other=qa_quadrature=0;
  qa_t=qa_frame==19 ? 36 : qa_frame==20 ? 37 : qa_frame==21 ? 38 : 41;
  qa_freq=qa_t==37 ? 1100 : 2000;
  loop(floor(srate*0.2),
    qa_x=sin(2*$pi*1000*qa_i/srate);
    qa_t==36 ? qa_tm.pf_pitch_shift(qa_bf,qa_x,0,12,20,100) :
    qa_t==37 ? qa_tm.pf_frequency_shift(qa_bf,qa_x,0,100,100) :
    qa_t==38 ? qa_tm.pf_harmony(qa_bf,qa_x,0,12,-12,100,20,7,4,0) :
      qa_tm.pf_live_grains(qa_bf,qa_x,0,20,12,100,40,0);
    qa_i>=srate*0.1 ? (
      qa_ang=2*$pi*qa_i/srate;
      qa_re+=qa_tm.left*cos(qa_ang*qa_freq); qa_im+=qa_tm.left*sin(qa_ang*qa_freq);
      qa_freq2=qa_t==38 ? 500 : 900;
      qa_other+=qa_tm.left*cos(qa_ang*qa_freq2); qa_quadrature+=qa_tm.left*sin(qa_ang*qa_freq2);
    );
    qa_i+=1;
  );
  qa_energy=sqrt(qa_re*qa_re+qa_im*qa_im)*20/srate;
  qa_side=sqrt(qa_other*qa_other+qa_quadrature*qa_quadrature)*20/srate;
  qa_energy>(qa_t==38 ? 0.45 : 0.9) && (qa_t==38 ? qa_side>0.45 : qa_side<0.04) &&
    !qa_tm.right ? qa_pass+=1 : (sprintf(#qa_bad," hz%d",qa_t); strcat(#qa_fail,#qa_bad););
);
qa_frame==23 || qa_frame==24 ? (
  qa_t=qa_frame==23 ? 39 : 40; qa_bf=210000; memset(qa_bf,0,64);
  qa_i=qa_err=0; qa_len=ceil(0.1*srate);
  loop(3*qa_len,
    qa_input=qa_i<qa_len ? 0.4 : 0;
    qa_hold=qa_i>=qa_len && qa_i<2.5*qa_len ? 100 : 0;
    qa_t==39 ? qa_tm.pf_repeat(qa_bf,qa_input,0,0.125,qa_hold,100) :
      qa_tm.pf_freeze(qa_bf,qa_input,0,40,qa_hold,100,0);
    qa_i==2*qa_len ? qa_err=abs(qa_tm.left-0.4);
    qa_i+=1;
  );
  qa_err<0.00001 && !qa_tm.left && !qa_bf[4] ? qa_pass+=1 : strcat(#qa_fail," hold");
);
// Cab uses direct taps only. Switching to an empty File must pass dry.
qa_frame==25 ? (
  qa_bf=8388611; memset(qa_bf,0,512);
  qa_i=qa_err=qa_leak=0;
  loop(2048,
    qa_conv.pf_impulse(qa_bf,qa_i==511,qa_i==517,0,0,100);
    qa_l=qa_i>=511 && qa_i<511+qa_bf[2] ? qa_bf[64+qa_i-511] : 0;
    qa_r=qa_i>=517 && qa_i<517+qa_bf[2] ? qa_bf[64+qa_i-517] : 0;
    qa_err=max(qa_err,pf_peak(qa_l-qa_conv.left,qa_r-qa_conv.right));
    qa_i+=1;
  );
  qa_err<0.000001 && !qa_bf[13] && !qa_bf[21] && qa_bf[2]==min(512,ceil(srate*0.01)) ? qa_pass+=1 : strcat(#qa_fail," cab");
  pf_ir_reset(); qa_conv.pf_impulse(qa_bf,0.35,-0.45,1,0,100);
  qa_conv.left==0.35 && qa_conv.right==-0.45 ? qa_pass+=1 : strcat(#qa_fail," reset");
);
qa_frame==26 ? (
  qa_bf=210003; memset(qa_bf,0,512);
  qa_i=qa_peak=qa_err=0;
  loop(4096,
    qa_v=sin(qa_i*2*$pi*220/srate);
    qa_unit.pf_vocoder(qa_bf,qa_v,0,110,68,100,100,6,qa_i<1024 ? 0 : qa_v);
    qa_i<1024 ? qa_err+=abs(qa_unit.left);
    qa_peak=max(qa_peak,abs(qa_unit.left)); qa_i+=1;
  );
  !qa_err && qa_peak>0.01 && !qa_unit.right ? qa_pass+=1 : strcat(#qa_fail," vocoder");
  pf_box_patch(100000,11); memset(101880,0,512);
  pf_box_plan(100000,101880,101856)==16 && !101880[13] ? qa_pass+=1 : strcat(#qa_fail," amp");
  memset(qa_bf,0,512); qa_i=qa_err=0;
  loop(50,
    qa_unit.pf_amplifier(qa_bf,!qa_i,0,12,3200,0,45,0);
    qa_err+=abs(qa_unit.left-(qa_i==16)); qa_i+=1;
  );
  !qa_err ? qa_pass+=1 : strcat(#qa_fail," dryamp");
  pf_ir_reset(); qa_version=pf_ir_version;
  pf_ir_changed(0) ? pf_ir_select(0,-1);
  !pf_ir_changed(0) && pf_ir_changed(1) && !pf_ir_length && !pf_ir_truncated &&
    pf_ir_version==qa_version+1 ? qa_pass+=1 : strcat(#qa_fail," irSelect");
  pf_ir_reload=1;
  pf_ir_changed(0) ? qa_pass+=1 : strcat(#qa_fail," reload");
  pf_ir_select(0,-1);
  !pf_ir_changed(0) && pf_ir_version==qa_version+2 && !pf_ir_length ? qa_pass+=1 : strcat(#qa_fail," missing");

  memset(190000,0,20); candy_stats(12,190000,1);
  !strcmp(#stats,"L -120.0 dB    R -120.0 dB    Corr +0.00") ? qa_pass+=1 : strcat(#qa_fail," silentMeter");
  qa_patch=patch; qa_selected=selected; patch=100000; selected=4;
  pf_box_row(patch,selected)[2]=1;
  pf_ir_length=pf_ir_limit(); pf_ir_truncated=1;
  candy_stats(47,0,1); sprintf(#qa_limit,"IR truncated to %d samples",pf_ir_limit());
  !strcmp(#stats,#qa_limit) ? qa_pass+=1 : strcat(#qa_fail," shortIR");
  candy_stats(47,0,0); sprintf(#qa_limit,"File truncated to %d samples.",pf_ir_limit());
  !strcmp(#stats,#qa_limit) ? qa_pass+=1 : strcat(#qa_fail," fullIR");
  patch=qa_patch; selected=qa_selected; pf_ir_reset();
  !strcmp(pf_mode_menu(1),"Low pass|Band pass|High pass") && pf_mode_default(13)==3 &&
    !strcmp(pf_mode_label(13,3),"1/8 dot") && !strcmp(pf_mode_label(16,1),"Expand") ?
    qa_pass+=1 : strcat(#qa_fail," mode");
  pf_rack_label(pf_box_format(1,0),pf_box_default(1,0));
  !strcmp(#val,"2400 Hz") ? qa_pass+=1 : strcat(#qa_fail," cutoff");
  pf_rack_label(pf_box_format(5,5),pf_box_default(5,5));
  !strcmp(#val,"2.00 beats") ? qa_pass+=1 : strcat(#qa_fail," cycle");
  pf_rack_label(pf_box_format(7,2),pf_box_default(7,2));
  !strcmp(#val,"1.00") ? qa_pass+=1 : strcat(#qa_fail," Q");
);
ui_ink(); sprintf(#qa_msg,"QA %d/TOTAL   Fail%s",qa_pass,#qa_fail);
ui_text(480,725,#qa_msg,1,1);
'''.replace('TOTAL',str(len(end)+110))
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
""".replace("assort-check.jsfx",fixture.name))
    print(f.name)
