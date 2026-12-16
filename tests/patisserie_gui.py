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
panel=tail.split('@gfx 974 694')[1]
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
@gfx 974 694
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
  trio.pf_bank_sort();
  check(trio.order[0]==qa_c && trio.order[1]==qa_b && trio.order[2]==qa_a,"trio");
  qa_v[0]=0.25; qa_v[1]=0.5; qa_v[2]=0.25;
  qa_y=trio.pf_bank_tick(qa_v,110/srate,12);
  check(abs(qa_y-0.25)<0.000001 && abs((qa_v[0]-0.25)*srate-440)<0.001,"chain");
  check(abs((qa_v[1]-0.5)*srate-220)<0.001 && abs((qa_v[2]-0.25)*srate-5)<0.001,"once");
  check(!qa_w[0] && !qa_w[1] && !qa_w[2],"isolate");
  qa_old=qa_v[0];
  trio.pf_bank_tick(qa_w,220/srate,12);
  check(qa_v[0]==qa_old && abs(qa_w[0]*srate-220)<0.001,"voices");
  pf_bank_route(qa_a,0,0); pf_bank_route(qa_b,qa_a,1); pf_bank_route(qa_c,qa_a,1);
  trio.pf_bank_sort();
  check(trio.order[0]==qa_a && trio.order[1]==qa_b && trio.order[2]==qa_c && qa_v[0]==qa_old,"stable");
  check(qa_bank[pf_bank_size(3,2)]==123,"size");

  // Enumerate every discrete host state. Keep the oracle independent
  // of the cache key and restore the initial instrument before clicking.
  qa_bad=qa_i=0;
  loop(2592,
    slider28=floor(qa_i/648)%2; slider29=floor(qa_i/1296);
    slider26=qa_i%2; slider25=floor(qa_i/2)%3; slider24=floor(qa_i/6)%2;
    slider18=floor(qa_i/12)%3; slider11=floor(qa_i/36)%2;
    slider6=floor(qa_i/72)%3; slider1=floor(qa_i/216)%3;
    pastry_plan();
    qa_fm=slider1 && slider6 && slider18;
    !patch_ok || mix_a!=(slider1==2) || mix_b!=(slider6==2) ||
      direct!=(!slider29 && slider26) || audio_target!=(slider26 && (!slider29 || slider11)) ||
      env_pitch!=(slider28 && (slider1 || slider6)) || env_target!=(slider28 && slider29 && slider25==2) ||
      gate_target!=(slider29 ? slider25==1 : slider26) || env_gate!=(slider28 && slider24) || fm_active!=qa_fm ||
      (qa_fm && (bank.order[0]==osc_b)!=(slider18==2)) ? qa_bad+=1;
    qa_i+=1;
  );
  check(!qa_bad,"states");
  slider1=slider6=slider18=slider28=slider29=0; slider11=slider24=slider26=1; slider25=2;
);
qa_cap=0; qa_scale=min(gfx_w/974,gfx_h/694);
'''
steps=[
    (0,0,0,'pf_midi_event(144,69,127); check(!slider1 && !render(2048),"empty");'),
    (0,0,0,'qa_i=qa_bad=0; loop(24,board_load(qa_i); board_save(); slider30!=qa_i ? qa_bad+=1; qa_i+=1;); check(!qa_bad,"layouts"); slider30=0;'),
    (540,388,1,'check(slider1==1 && board[3]==0,"place");'),
    (686,321,1,'check(moving==4,"move");'),
    (215,173,1,'check(!moving && board[0]==0 && slider30==0,"emptyMove");'),
    (360,80,1,'check(!slider1,"discard");'),
    (125,146,1,'check(slider1==1 && !render(2048),"add");'),
    (198,233,1,'check(slider2==2,"wave");'),
    (354,233,1,'check(slider1==2 && render(4096)>0.05,"link");'),
    (890,269,1,'render(ceil(srate*0.1)); check(!slider26 && !render(256),"cutDirect");'),
    (890,269,1,'check(direct && !env_gate && render(4096)>0.05,"direct");'),
    (705,440,1,'check(slider29 && !slider28 && gate_target && !direct && render(4096)>0.05,"addVCA");'),
    (745,396,1,'check(slider28 && env_target && render(4096)>0.05,"addEnv");'),
    (360,322,1,'render(ceil(srate*0.1)); check(!slider28 && gate_target && !env_max && render(512)>0.05,"dropEnv");'),
    (770,322,1,'check(!slider29 && direct && render(4096)>0.05,"dropVCA");'),
    (0,0,0,'pf_midi_event(128,69,0); render(ceil(srate*0.1)); check(!render(256) && !0[0],"directEnd"); pf_midi_event(144,69,127);'),
    (128,438,1,'check(slider28 && env_pitch && direct && render(4096)>0.05,"pitchOnly");'),
    (0,0,0,'slider27=12;'),
    (0,0,0,'render(ceil(srate*0.1)); qa_before=bank.phases[0]; render(1); check(abs((bank.phases[0]-qa_before+1-floor(bank.phases[0]-qa_before+1))*srate-880)<0.01,"directPitch"); slider27=0;'),
    (705,440,1,'check(slider29 && env_target && !direct && render(4096)>0.05,"insert");'),
    (348,267,1,'render(ceil(0.1*srate)); check(slider1==1 && !render(200),"unlink");'),
    (398,267,1,'check(slider1==2 && render(4096)>0.05,"relink");'),
    (707,147,1,'check(slider6==1 && slider1==2,"addB");'),
    (274,80,1,'qa_key=patch_key; qa_phase=bank.phases[0];'),
    (625,167,1,'check(board[0]==1 && board[1]==0 && slider30==1 && patch_key==qa_key && bank.phases[0]==qa_phase,"swap");'),
    (0,0,0,'check(board[1]==0 && slider2==2 && slider1==2 && render(4096)>0.05,"keep");'),
    (685,80,1,''),
    (632,165,1,'check(!moving && board[1]==0,"cancel");'),
    (685,80,1,''),
    (215,167,1,'check(board[0]==0 && board[1]==1 && slider30==0,"return");'),
    (540,233,1,'check(slider7==1 && slider2==2,"waveB");'),
    (767,233,1,'check(slider6==2 && render(4096)>0.05,"mix");'),
    (350,267,1,'check(slider1==1 && render(4096)>0.03,"soloB");'),
    (596,494,1,'render(ceil(srate*0.1)); check(!slider11 && !render(512) && cv_max>0.99,"outOff");'),
    (746,494,1,'check(slider11 && render(4096)>0.035,"outOn");'),
    (897,269,1,'render(ceil(srate*0.1)); check(!slider26 && !render(256) && cv_max>0.99,"vcaOut");'),
    (897,307,1,'check(slider26 && render(4096)>0.03,"vcaOn");'),
    (505,398,1,'render(ceil(srate*0.1)); check(!slider25 && !render(256) && env_max>0.99,"off");'),
    (625,398,1,'check(slider25==1 && render(4096)>0.03,"gate");'),
    (170,494,1,'render(ceil(srate*0.2)); check(!slider24 && !env_max && render(256)>0.03,"gateOnly");'),
    (749,397,1,'render(ceil(srate*0.1)); check(slider25==2 && !render(256),"noGate"); slider20=100; slider21=100; slider22=25; slider23=100;'),
    (339,494,1,'render(floor(srate*0.05)); check(abs(env_max-0.5)<0.002,"attack"); render(ceil(srate*0.2)); check(abs(env_max-0.25)<0.002,"decay");'),
    (0,0,0,'pf_midi_event(176,64,127); pf_midi_event(128,69,0); render(ceil(srate*0.1)); check(abs(env_max-0.25)<0.002,"pedal");'),
    (0,0,0,'pf_midi_event(176,64,0); render(ceil(srate*0.1)); check(env_max>0.0002 && env_max<0.0003,"release"); render(ceil(srate*0.1)); check(!render(256) && !0[0],"free");'),
    (72,399,2,'check(slider20==4,"resetAtk");'),
    (168,399,2,'check(slider21==120,"resetDec");'),
    (264,399,2,'check(slider22==100,"resetSus");'),
    (360,399,2,'check(slider23==85,"resetRel"); slider27=12;'),
    (625,398,1,'pf_midi_event(144,69,127); render(ceil(srate*0.1)); qa_before=bank.phases[1]; render(1); check(abs((bank.phases[1]-qa_before+1-floor(bank.phases[1]-qa_before+1))*srate-880)<0.01,"envPitch");'),
    (878,600,2,'check(!slider27,"resetPitch");'),
    (745,396,1,'render(ceil(srate*0.1)); check(slider25==2 && cv_max>0.99,"envCV");'),
    (0,0,0,'slider10=12;'),
    (770,158,2,'check(slider10==50,"resetB");'),
    (624,115,1,'render(ceil(srate*0.1)); check(slider15==1 && !render(256) && !pastry_live(),"low");'),
    (350,267,1,'check(slider1==2 && render(4096)>0.04,"carrier");'),
    (750,267,1,'check(slider6==1,"dryB");'),
    (254,615,1,'render(ceil(srate*0.1)); check(slider18==2 && depth>0.49 && !osc_b[5],"modB");'),
    (0,0,0,'preview_phase[0]=0; preview_phase[1]=0.5; bank.pf_bank_tick(preview_phase,440/srate,depth); check(abs(preview_phase[0]*srate-440*pf_semitones(0.5))<0.01 && abs((preview_phase[1]-0.5)*srate-5)<0.01,"pitch");'),
    (684,115,1,'check(slider15==2 && abs(osc_b[1]*srate-tempo/60)<0.001,"sync");'),
    (214,115,1,'check(slider12==1 && !pastry_live(),"freeA");'),
    (565,115,1,'check(slider15==0,"noteB");'),
    (750,267,1,'check(slider6==2 && render(4096)>0.03,"hearB");'),
    # A is a rising saw. At phase 0.75 its value is +0.5, so depth 0.5 adds 0.25 st.
    (153,615,1,'preview_phase[0]=0.75; preview_phase[1]=0; bank.pf_bank_tick(preview_phase,440/srate,depth); check(slider18==1 && abs(preview_phase[1]*srate-440*pf_semitones(0.25))<0.01,"pitchB");'),
    (0,0,0,'slider13=220;'),
    (0,0,0,'check(abs(osc_a[1]*srate-220)<0.01 && osc_a[4]>0,"fast");'),
    (157,114,1,'check(!slider12,"noteA");'),
    (350,267,1,'check(slider1==1,"dryA");'),
    (770,80,1,'render(ceil(srate*0.1)); check(!slider18 && !slider6 && !render(200),"removeB");'),
    (350,267,1,'check(slider1==2 && render(4096)>0.05,"soloA");'),
    (360,80,1,'render(ceil(0.1*srate)); check(!slider1 && !render(200),"remove"); pf_midi_event(128,69,0);'),
    (125,146,1,'check(slider1==1 && !slider2 && !slider3,"reset"); render(ceil(0.25*srate));'),
    (354,233,1,'check(slider1==2 && !render(2048),"quiet");'),
    (899,444,1,'check(render(4096)>0.05,"test"); render(ceil(srate)); check(!render(64),"tail");'),
    (0,0,0,'slider20=100; slider23=200;'),
    (899,444,1,'render(floor(srate*0.05)); check(abs(preview[9]-0.5)<0.002,"testAtk"); render(ceil(srate*0.5)); check(preview[9]>0.03 && preview[9]<0.034,"testRel"); render(ceil(srate*0.4)); check(!preview[0],"testEnd");'),
    (354,233,1,'check(slider1==1,"button");'),
    (928,678,1,'check(slider5,"light");'),
    (354,233,1,'check(slider1==2,"restore");'),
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
