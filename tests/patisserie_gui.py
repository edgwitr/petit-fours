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
panel=tail.split('@gfx 974 774')[1]
block=block.replace('pf_layer_block(slider20,slider21,slider22,slider23,slider4);','''layer_attack=pf_env_attack(slider20); layer_decay=pf_env_decay(slider21);
layer_hold=slider22*0.01; layer_release=pf_env_release(slider23); layer_target=pf_gain(slider4);''')
src+='''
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
@gfx 974 774
qa_frame+=1; qa_cap=0; qa_scale=min(gfx_w/974,gfx_h/774);
'''
steps=[
    (0,0,0,'pf_midi_event(144,69,127); check(!slider1 && !render(2048),"empty");'),
    (165,175,1,'check(slider1==1 && !render(2048),"add");'),
    (195,228,1,'check(slider2==2,"wave");'),
    (385,115,1,'check(slider1==2 && render(4096)>0.05,"link");'),
    (380,156,1,'render(ceil(0.1*srate)); check(slider1==1 && !render(200),"unlink");'),
    (458,156,1,'check(slider1==2 && render(4096)>0.05,"relink");'),
    (165,368,1,'check(slider6==1 && slider1==2,"addB");'),
    (125,441,1,'check(slider7==1 && slider2==2,"waveB");'),
    (385,323,1,'check(slider6==2 && render(4096)>0.05,"mix");'),
    (385,156,1,'check(slider1==1 && render(4096)>0.03,"soloB");'),
    (620,263,1,'render(ceil(srate*0.1)); check(!slider11 && !render(512) && cv_max>0.99,"outOff");'),
    (705,300,1,'check(slider11 && render(4096)>0.035,"outOn");'),
    (790,263,1,'render(ceil(srate*0.1)); check(!slider26 && !render(256) && cv_max>0.99,"vcaOut");'),
    (889,263,1,'check(slider26 && render(4096)>0.03,"vcaOn");'),
    (705,151,1,'render(ceil(srate*0.1)); check(!slider25 && !render(256) && env_max>0.99,"off");'),
    (705,185,1,'check(slider25==1 && render(4096)>0.03,"gate");'),
    (172,670,1,'render(ceil(srate*0.2)); check(!slider24 && !env_max && render(256)>0.03,"gateOnly");'),
    (705,219,1,'render(ceil(srate*0.1)); check(slider25==2 && !render(256),"noGate"); slider20=100; slider21=100; slider22=25; slider23=100;'),
    (80,668,1,'render(floor(srate*0.05)); check(abs(env_max-0.5)<0.002,"attack"); render(ceil(srate*0.2)); check(abs(env_max-0.25)<0.002,"decay");'),
    (0,0,0,'pf_midi_event(176,64,127); pf_midi_event(128,69,0); render(ceil(srate*0.1)); check(abs(env_max-0.25)<0.002,"pedal");'),
    (0,0,0,'pf_midi_event(176,64,0); render(ceil(srate*0.1)); check(env_max>0.0002 && env_max<0.0003,"release"); render(ceil(srate*0.1)); check(!render(256) && !0[0],"free");'),
    (274,684,2,'check(slider20==4,"resetAtk");'),
    (412,684,2,'check(slider21==120,"resetDec");'),
    (550,684,2,'check(slider22==100,"resetSus");'),
    (688,684,2,'check(slider23==85,"resetRel"); slider27=12;'),
    (705,185,1,'pf_midi_event(144,69,127); render(ceil(srate*0.1)); qa_before=0[7]; render(1); check(abs((0[7]-qa_before+1-floor(0[7]-qa_before+1))*srate-880)<0.01,"envPitch");'),
    (863,684,2,'check(!slider27,"resetPitch");'),
    (705,218,1,'render(ceil(srate*0.1)); check(slider25==2 && cv_max>0.99,"envCV");'),
    (0,0,0,'slider10=12;'),
    (524,368,2,'check(slider10==50,"resetB");'),
    (211,324,1,'render(ceil(srate*0.1)); check(slider15==1 && !render(256) && !pastry_live(),"low");'),
    (385,156,1,'check(slider1==2 && render(4096)>0.04,"carrier");'),
    (385,368,1,'check(slider6==1,"dryB");'),
    (254,550,1,'render(ceil(srate*0.1)); check(slider18==2 && depth>0.49 && !b.gain,"modB");'),
    (0,0,0,'preview[0]=0; preview[1]=0.5; pastry_pair(preview,440/srate); check(abs(preview[0]*srate-440*pf_semitones(0.5))<0.01 && abs((preview[1]-0.5)*srate-5)<0.01,"pitch");'),
    (272,324,1,'check(slider15==2 && abs(b.fixed*srate-tempo/60)<0.001,"sync");'),
    (212,112,1,'check(slider12==1 && !pastry_live(),"freeA");'),
    (150,324,1,'check(slider15==0,"noteB");'),
    (385,368,1,'check(slider6==2 && render(4096)>0.03,"hearB");'),
    # A is a rising saw. At phase 0.75 its value is +0.5, so depth 0.5 adds 0.25 st.
    (153,550,1,'preview[0]=0.75; preview[1]=0; pastry_pair(preview,440/srate); check(slider18==1 && abs(preview[1]*srate-440*pf_semitones(0.25))<0.01,"pitchB");'),
    (0,0,0,'slider13=220;'),
    (0,0,0,'check(abs(a.fixed*srate-220)<0.01 && a.volume>0,"fast");'),
    (150,112,1,'check(!slider12,"noteA");'),
    (385,156,1,'check(slider1==1,"dryA");'),
    (265,290,1,'render(ceil(srate*0.1)); check(!slider18 && !slider6 && !render(200),"removeB");'),
    (385,156,1,'check(slider1==2 && render(4096)>0.05,"soloA");'),
    (265,82,1,'render(ceil(0.1*srate)); check(!slider1 && !render(200),"remove"); pf_midi_event(128,69,0);'),
    (165,175,1,'check(slider1==1 && !slider2 && !slider3,"reset"); render(ceil(0.25*srate));'),
    (385,115,1,'check(slider1==2 && !render(2048),"quiet");'),
    (889,368,1,'check(render(4096)>0.05,"test"); render(ceil(srate)); check(!render(64),"tail");'),
    (0,0,0,'slider20=100; slider23=200;'),
    (889,368,1,'render(floor(srate*0.05)); check(abs(preview[9]-0.5)<0.002,"testAtk"); render(ceil(srate*0.5)); check(preview[9]>0.03 && preview[9]<0.034,"testRel"); render(ceil(srate*0.4)); check(!preview[0],"testEnd");'),
    (385,115,1,'check(slider1==1,"button");'),
    (928,758,1,'check(slider5,"light");'),
    (385,115,1,'check(slider1==2,"restore");'),
]
checks=[]
for i,(x,y,cap,test) in enumerate(steps):
    frame=6+i*3
    src+=f'qa_frame=={frame} ? (qa_x={x}*qa_scale; qa_y={y}*qa_scale; qa_cap={cap};);\n'
    checks.append(f'qa_frame=={frame} ? ({test});')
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
