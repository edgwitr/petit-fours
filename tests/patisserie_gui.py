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
panel=tail.split('@gfx 804 500')[1]
block=block.replace('pf_layer_block(4,10,100,85,slider4);','''layer_attack=pf_env_attack(4); layer_decay=pf_env_decay(10);
layer_hold=1; layer_release=pf_env_release(85); layer_target=pf_gain(slider4);''')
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
@gfx 804 500
qa_frame+=1; qa_cap=0; qa_scale=min(gfx_w/804,gfx_h/500);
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
    (620,263,1,'render(ceil(srate*0.1)); check(!slider11 && !render(512),"outOff");'),
    (719,263,1,'check(slider11 && render(4096)>0.035,"outOn");'),
    (0,0,0,'slider10=12;'),
    (524,368,2,'check(slider10==50,"resetB");'),
    (265,290,1,'render(ceil(srate*0.1)); check(!slider6 && !render(200),"removeB");'),
    (385,156,1,'check(slider1==2 && render(4096)>0.05,"soloA");'),
    (265,82,1,'render(ceil(0.1*srate)); check(!slider1 && !render(200),"remove"); pf_midi_event(128,69,0);'),
    (165,175,1,'check(slider1==1 && !slider2 && !slider3,"reset"); render(ceil(0.25*srate));'),
    (385,115,1,'check(slider1==2 && !render(2048),"quiet");'),
    (719,368,1,'check(render(4096)>0.05,"test"); render(ceil(srate)); check(!render(64),"tail");'),
    (385,115,1,'check(slider1==1,"button");'),
    (760,484,1,'check(slider5,"light");'),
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
