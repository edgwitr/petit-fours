"""Exercise the real panel and audio methods in an isolated REAPER tab."""
from pathlib import Path
import sys
import tempfile

fx=Path(__file__).resolve().parents[1]/'Effects'
fixture=fx/'patisserie-check.jsfx'
header='desc:Patisserie QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()
src=(fx/'patisserie.jsfx').read_text().replace('desc:Petit Fours - Patisserie',header)
src=src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
for key in ('x','y','cap'):
    src=src.replace('mouse_'+key,'qa_'+key)
# Keep all test voice state on the drawing thread. No host MIDI or output.
src,tail=src.split('@block')
block,tail=tail.split('@sample')
panel=tail.split('@gfx 974 540')[1]
block=block.replace('pf_layer_block(slider20,slider21,slider22,slider23,slider4);','''layer_attack=pf_env_attack(slider20); layer_decay=pf_env_decay(slider21);
layer_hold=slider22*0.01; layer_release=pf_env_release(slider23); layer_target=pf_gain(slider4);''')
src+='''
qa_bank=pf_reserve(pf_bank_size(3,2)+1);
qa_store=pf_reserve(pf_patch_size(4,5));
function check(ok,tag) (
  qa_total+=1;
  ok ? qa_pass+=1 : (strcat(#fail," "); strcat(#fail,tag););
);
function render(n) local(v,maximum) (
  maximum=0;
  loop(n,v=pastry_tick(); maximum=max(maximum,abs(v)););
  maximum;
);
@sample
spl0=spl1=0;
@gfx 974 540
qa_frame+=1;
// Test the port contract independently of the product adapter.
qa_frame==1 ? (
  g.pf_patch_init(qa_store,4,5);
  g.pf_patch_node(1,3); g.pf_patch_node(2,2); g.pf_patch_node(3,2);
  g.pf_patch_port(1,1,2); g.pf_patch_port(2,2,2); g.pf_patch_port(3,3,2);
  g.pf_patch_port(4,4,1); g.pf_patch_port(5,4,4);
  check(!g.pf_patch_link(1,1) && !g.pf_patch_link(1,5) && !g.pf_patch_link(2,4),"type");
  check(!g.pf_patch_link(0,1) && !g.pf_patch_link(5,1) && !g.pf_patch_link(1,6) && !g.pf_patch_link(1,2.5),"ids");
  check(g.pf_patch_link(1,4) && g.pf_patch_link(1,3),"fan");
  check(!g.pf_patch_link(2,3) && g.pf_patch_source(3)==1,"busy");
  check(g.pf_patch_link(3,2) && g.pf_patch_compile() && g.rank[2]>g.rank[3] && g.rank[3]>g.rank[1],"order");
  check(g.pf_patch_link(2,1) && !g.pf_patch_compile(),"cycle");
  g.pf_patch_init(qa_store,4,5);
  check(!g.pf_patch_source(1) && g.pf_patch_compile(),"clear");

  // Three instances, two independent voices, one reversed C -> B -> A chain.
  qa_bank[pf_bank_size(3,2)]=123;
  trio.pf_bank_init(qa_bank,3,2);
  qa_a=trio.pf_bank_slot(0); qa_b=trio.pf_bank_slot(1); qa_c=trio.pf_bank_slot(2);
  qa_v=trio.pf_bank_voice(0); qa_w=trio.pf_bank_voice(1);
  check(trio.pf_bank_slot(3)==-1 && trio.pf_bank_voice(-1)==-1,"bounds");
  pf_bank_set(qa_a,1,0,12,25,0);
  pf_bank_set(qa_b,0,1,0,0,0);
  pf_bank_set(qa_c,0,0,0,0,5/srate);
  trio.pf_bank_smooth(1);
  pf_bank_route(qa_a,qa_b,2); pf_bank_route(qa_b,qa_c,1); pf_bank_route(qa_c,0,0);
  pf_bank_depth(qa_a,12); pf_bank_depth(qa_b,12); trio.pf_bank_smooth(1);
  trio.pf_bank_sort();
  check(trio.order[0]==qa_c && trio.order[1]==qa_b && trio.order[2]==qa_a,"trio");
  qa_v[0]=0.25; qa_v[1]=0.5; qa_v[2]=0.25;
  qa_y=trio.pf_bank_tick(qa_v,110/srate);
  check(abs(qa_y-0.25)<0.000001 && abs((qa_v[0]-0.25)*srate-440)<0.001,"chain");
  check(abs((qa_v[1]-0.5)*srate-220)<0.001 && abs((qa_v[2]-0.25)*srate-5)<0.001,"once");
  check(!qa_w[0] && !qa_w[1] && !qa_w[2],"isolate");
  qa_old=qa_v[0];
  trio.pf_bank_tick(qa_w,220/srate);
  check(qa_v[0]==qa_old && abs(qa_w[0]*srate-220)<0.001,"voices");
  pf_bank_route(qa_a,0,0); pf_bank_route(qa_b,qa_a,1); pf_bank_route(qa_c,qa_a,1);
  trio.pf_bank_sort();
  check(trio.order[0]==qa_a && trio.order[1]==qa_b && trio.order[2]==qa_c && qa_v[0]==qa_old,"stable");
  check(qa_bank[pf_bank_size(3,2)]==123,"size");

  osc_a=bank.pf_bank_slot(0); osc_b=bank.pf_bank_slot(1);
  osc_c=bank.pf_bank_slot(2); osc_d=bank.pf_bank_slot(3);
  // Check all four-oscillator source selections, including cycles.
  slider1=slider6=slider34=slider41=2;
  qa_i=qa_ok=qa_bad=0;
  loop(625,
    slider18=qa_i%5; slider31=floor(qa_i/5)%5;
    slider32=floor(qa_i/25)%5; slider33=floor(qa_i/125);
    pastry_plan();
    qa_cycle=qa_j=0;
    loop(4,qa_cycle|=pastry_cycle(qa_j,slider(osc_source(qa_j))-1); qa_j+=1;);
    patch_ok==qa_cycle || (!patch_ok && audio_target) ? qa_bad+=1;
    qa_ok+=patch_ok; qa_i+=1;
  );
  check(qa_ok==125 && !qa_bad,"forest");
  slider31=slider32=slider33=slider34=slider41=0;
  // Enumerate every two-oscillator state. Keep the oracle independent
  // of the cache key and restore the initial instrument before clicking.
  qa_bad=qa_i=0;
  loop(2592,
    slider28=floor(qa_i/648)%2; slider29=floor(qa_i/1296);
    slider26=qa_i%2; slider25=floor(qa_i/2)%3; slider24=floor(qa_i/6)%2;
    qa_route=floor(qa_i/12)%3; slider18=qa_route==2 ? 2 : 0; slider31=qa_route==1; slider11=floor(qa_i/36)%2;
    slider6=floor(qa_i/72)%3; slider1=floor(qa_i/216)%3;
    pastry_plan();
    qa_fm=slider1 && slider6 && qa_route;
    !patch_ok || pf_bank_audible(osc_a)!=(slider1==2) || pf_bank_audible(osc_b)!=(slider6==2) ||
      direct!=(!slider29 && slider26) || audio_target!=(slider26 && (!slider29 || slider11)) ||
      env_pitch!=(slider28 && (slider1 || slider6)) || env_target!=(slider28 && slider29 && slider25==2) ||
      gate_target!=(slider29 ? slider25==1 : slider26) || env_gate!=(slider28 && slider24) || (osc_a[6] || osc_b[6])!=qa_fm ||
      (qa_fm && (osc_a[9]>osc_b[9])!=(slider18==2)) ? qa_bad+=1;
    qa_i+=1;
  );
  check(!qa_bad,"states");
  slider1=slider6=slider18=slider31=slider28=slider29=0; slider11=slider24=slider26=1; slider25=2;
);
qa_cap=0; qa_scale=min(gfx_w/974,gfx_h/540);
'''
steps=[
    (0,0,0,'pf_midi_event(144,69,127); check(!slider1 && !render(2048),"empty");'),
    (0,0,0,'qa_i=qa_bad=0; loop(720,board_load(qa_i); board_save(); slider30!=qa_i ? qa_bad+=1; qa_i+=1;); check(!qa_bad,"layouts"); slider30=0;'),
    (180,84,1,'check(adding,"menu");'),
    (180,84,1,'check(!adding,"cancel");'),
    (180,84,1,''),
    (120,155,1,'check(selected==1 && board[0]==1 && slider6==1,"place");'),
    (180,450,1,'check(!slider6 && selected==6,"discard");'),
    (440,270,1,'check(slider1==1 && !render(2048),"add");'),
    (510,325,1,'check(slider2==2,"wave");'),
    (890,394,1,'check(slider1==2 && render(4096)>0.05,"link");'),
    (120,382,1,''),
    (890,170,1,'render(ceil(srate*0.1)); check(!slider26 && !render(256),"cutDirect");'),
    (890,170,1,'check(direct && !env_gate && render(4096)>0.05,"direct");'),
    (180,84,1,''),
    (120,283,1,'check(slider29 && !slider28 && gate_target && !direct && render(4096)>0.05,"addVCA");'),
    (891,267,1,'check(slider28 && env_target && render(4096)>0.05,"addEnv");'),
    (120,187,1,''),
    (180,450,1,'render(ceil(srate*0.1)); check(!slider28 && gate_target && !env_max && render(512)>0.05,"dropEnv");'),
    (120,155,1,''),
    (180,450,1,'check(!slider29 && direct && render(4096)>0.05,"dropVCA");'),
    (0,0,0,'pf_midi_event(128,69,0); render(ceil(srate*0.1)); check(!render(256) && !0[0],"directEnd"); pf_midi_event(144,69,127);'),
    (180,84,1,''),
    (120,251,1,'check(slider28 && env_pitch && direct && render(4096)>0.05,"pitchOnly");'),
    (0,0,0,'slider27=12;'),
    (0,0,0,'render(ceil(srate*0.1)); qa_before=bank.phases[0]; render(1); check(abs((bank.phases[0]-qa_before+1-floor(bank.phases[0]-qa_before+1))*srate-880)<0.01,"directPitch"); slider27=0;'),
    (180,84,1,''),
    (120,283,1,'check(slider29 && env_target && !direct && render(4096)>0.05,"insert");'),
    (120,123,1,''),
    (890,394,1,'render(ceil(0.1*srate)); check(slider1==1 && !render(200),"unlink");'),
    (709,394,1,'check(slider1==2 && render(4096)>0.05,"relink");'),
    (180,84,1,''),
    (120,155,1,'check(slider6==1 && slider1==2,"addB");'),
    (120,219,1,'qa_key=patch_key; qa_phase=bank.phases[0];'),
    (53,450,1,'check(selected==1 && board[2]==1,"up");'),
    (53,450,1,''),
    (53,450,1,'check(selected==1 && board[0]==1 && board[1]==0 && patch_key==qa_key && bank.phases[0]==qa_phase,"swap");'),
    (0,0,0,'check(board[1]==0 && slider2==2 && slider1==2 && render(4096)>0.05,"keep");'),
    (105,450,1,''),
    (105,450,1,''),
    (105,450,1,'check(board[0]==0 && board[3]==1 && selected==1,"return");'),
    (414,325,1,'check(slider7==1 && slider2==2,"waveB");'),
    (890,394,1,'check(slider6==2 && render(4096)>0.05,"mix");'),
    (120,336,1,''),
    (890,170,1,'check(slider1==1 && render(4096)>0.03,"soloB");'),
    (890,394,1,'render(ceil(srate*0.1)); check(!slider11 && !render(512) && cv_max>0.99,"outOff");'),
    (120,187,1,''),
    (890,170,1,'check(slider11 && render(4096)>0.035,"outOn");'),
    (890,394,1,'render(ceil(srate*0.1)); check(!slider26 && !render(256) && cv_max>0.99,"vcaOut");'),
    (120,382,1,''),
    (890,170,1,'check(slider26 && render(4096)>0.03,"vcaOn");'),
    (120,187,1,''),
    (738,267,1,'render(ceil(srate*0.1)); check(!slider25 && !render(256) && env_max>0.99,"off");'),
    (810,267,1,'check(slider25==1 && render(4096)>0.03,"gate");'),
    (120,155,1,''),
    (890,170,1,'render(ceil(srate*0.2)); check(!slider24 && !env_max && render(256)>0.03,"gateOnly");'),
    (120,187,1,''),
    (891,267,1,'render(ceil(srate*0.1)); check(slider25==2 && !render(256),"noGate"); slider20=100; slider21=100; slider22=25; slider23=100;'),
    (120,155,1,''),
    (890,170,1,'render(floor(srate*0.05)); check(abs(env_max-0.5)<0.002,"attack"); render(ceil(srate*0.2)); check(abs(env_max-0.25)<0.002,"decay");'),
    (0,0,0,'pf_midi_event(176,64,127); pf_midi_event(128,69,0); render(ceil(srate*0.1)); check(abs(env_max-0.25)<0.002,"pedal");'),
    (0,0,0,'pf_midi_event(176,64,0); render(ceil(srate*0.1)); check(env_max>0.0002 && env_max<0.0003,"release"); render(ceil(srate*0.1)); check(!render(256) && !0[0],"free");'),
    (316,350,2,'check(slider20==4,"resetAtk");'),
    (412,350,2,'check(slider21==120,"resetDec");'),
    (508,350,2,'check(slider22==100,"resetSus");'),
    (604,350,2,'check(slider23==85,"resetRel"); slider27=12;'),
    (120,187,1,''),
    (810,267,1,'pf_midi_event(144,69,127); render(ceil(srate*0.1)); qa_before=bank.phases[1]; render(1); check(abs((bank.phases[1]-qa_before+1-floor(bank.phases[1]-qa_before+1))*srate-880)<0.01,"envPitch");'),
    (120,155,1,''),
    (888,394,1,'check(slider25==2 && env_target,"envFromIO");'),
    (888,394,1,'check(slider25==1 && gate_target,"gateFromIO");'),
    (820,292,2,'check(!slider27,"resetPitch");'),
    (120,187,1,''),
    (891,267,1,'render(ceil(srate*0.1)); check(slider25==2 && cv_max>0.99,"envCV");'),
    (0,0,0,'slider10=12;'),
    (120,219,1,''),
    (459,414,2,'check(slider10==50,"resetB");'),
    (447,169,1,'render(ceil(srate*0.1)); check(slider15==1 && !render(256) && !pastry_live(),"low");'),
    (120,123,1,''),
    (890,394,1,'check(slider1==2 && render(4096)>0.04,"carrier");'),
    (120,219,1,''),
    (890,394,1,'check(slider6==1,"dryB");'),
    (740,328,1,'render(ceil(srate*0.1)); check(slider18==2 && osc_a[11]>0.49 && !osc_b[5],"modB");'),
    (0,0,0,'preview_phase[0]=0; preview_phase[1]=0.5; bank.pf_bank_tick(preview_phase,440/srate); check(abs(preview_phase[0]*srate-440*pf_semitones(0.5))<0.01 && abs((preview_phase[1]-0.5)*srate-5)<0.01,"pitch");'),
    (587,169,1,'check(slider15==2 && abs(osc_b[1]*srate-tempo/60)<0.001,"sync");'),
    (120,123,1,''),
    (443,169,1,'check(slider12==1 && !pastry_live(),"freeA");'),
    (120,219,1,''),
    (334,169,1,'check(slider15==0,"noteB");'),
    (890,394,1,'check(slider6==2 && render(4096)>0.03,"hearB");'),
    (740,328,1,'check(!slider18,"unlinkPitch");'),
    (740,258,1,'render(ceil(srate*0.1)); preview_phase[0]=0.75; preview_phase[1]=0; bank.pf_bank_tick(preview_phase,440/srate); check(slider31==1 && abs(preview_phase[1]*srate-440*pf_semitones(0.25))<0.01,"pitchB");'),
    (0,0,0,'slider13=220;'),
    (0,0,0,'check(abs(osc_a[1]*srate-220)<0.01 && osc_a[4]>0,"fast");'),
    (120,123,1,''),
    (325,169,1,'check(!slider12,"noteA");'),
    (890,394,1,'check(slider1==1,"dryA");'),
    (120,219,1,''),
    (180,450,1,'render(ceil(srate*0.1)); check(!slider18 && !slider31 && !slider6 && !render(200),"removeB");'),
    (120,123,1,''),
    (890,394,1,'check(slider1==2 && render(4096)>0.05,"soloA");'),
    (180,450,1,'render(ceil(0.1*srate)); check(!slider1 && !render(200),"remove"); pf_midi_event(128,69,0);'),
    (180,84,1,''),
    (120,123,1,'check(slider1==1 && !slider2 && !slider3,"reset"); render(ceil(0.25*srate));'),
    (890,394,1,'check(slider1==2 && !render(2048),"quiet");'),
    (744,518,1,'check(render(4096)>0.05,"test"); render(ceil(srate)); check(!render(64),"tail");'),
    (0,0,0,'slider20=100; slider23=200;'),
    (744,518,1,'render(floor(srate*0.05)); check(abs(preview[9]-0.5)<0.002,"testAtk"); render(ceil(srate*0.5)); check(preview[9]>0.03 && preview[9]<0.034,"testRel"); render(ceil(srate*0.4)); check(!preview[0],"testEnd");'),
    (890,394,1,'check(slider1==1,"button");'),
    (931,524,1,'check(slider5,"light");'),
    (890,394,1,'check(slider1==2,"restore");'),
    (120,382,1,'check(selected==7,"output");'),
    (459,235,2,'check(slider4==-18,"level");'),
    (120,155,1,'check(selected==4,"envelope");'),
    (180,84,1,''),
    (120,155,1,'check(selected==1 && !slider31,"newB");'),
    (180,84,1,''),
    (120,187,1,'check(selected==2 && slider34==1,"newC");'),
    (180,84,1,''),
    (120,219,1,'check(selected==3 && slider41==1,"newD");'),
    (889,394,1,'check(osc_d[4]==0.5 && slider41==2,"mixD");'),
    (900,260,1,'check(slider33==3,"CtoD");'),
    (120,251,1,'check(selected==2,"selectC");'),
    (818,328,1,'check(slider31==3 && slider33==3,"fanout");'),
    (120,219,1,'check(selected==1,"selectB");'),
    (738,328,1,'check(slider18==2 && osc_a[6]==osc_b && osc_b[6]==osc_c,"cascade");'),
    (120,251,1,''),
    (738,260,1,'check(!slider32 && patch_ok,"preventCycle"); slider48=12; slider50=6; slider19=3;'),
    (744,518,1,'check(render(ceil(srate*0.1))>0.02 && abs(osc_b[11]-12)<0.01 && abs(osc_d[11]-6)<0.01 && abs(osc_a[11]-3)<0.01,"amounts");'),
    (120,219,1,''),
    (180,450,1,'check(!slider6 && !slider18 && !slider31 && slider33==3 && patch_ok,"prune");'),
    (890,308,1,'check(slider41==1 && slider1==2,"cutD");'),
    (120,251,1,'check(selected==3,"last");'),
]
checks=[]
for i,(x,y,cap,test) in enumerate(steps):
    frame=6+i*3
    src+=f'qa_frame=={frame} ? (qa_x={x}*qa_scale; qa_y={y}*qa_scale; qa_cap={cap};);\n'
    if test: checks.append(f'qa_frame=={frame} ? ({test});')
src+=panel+'\n'+block+'\n'+'\n'.join(checks)+'''
ui_ink(); sprintf(#result,"QA %d/%d   Fail%s",qa_pass,qa_total,#fail);
ui_text(362,26,#result,3,1);
'''
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',prefix='PastryQA',suffix='.RPP',delete=False) as f:
    f.write('''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/patisserie-check.jsfx" ""
        -
      >
    >
  >
>
''')
    print(f.name)
