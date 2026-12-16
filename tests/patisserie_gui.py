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
panel=tail.split('@gfx 740 344')[1]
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
@gfx 740 344
qa_frame+=1; qa_cap=0; qa_scale=min(gfx_w/740,gfx_h/344);
'''
steps=[
    (0,0,0,'pf_midi_event(144,69,127); check(!slider1 && !render(2048),"empty");'),
    (165,175,1,'check(slider1==1 && !render(2048),"add");'),
    (195,263,1,'check(slider2==2,"wave");'),
    (410,126,1,'check(slider1==2 && render(2048)>0.08,"link");'),
    (412,173,1,'render(ceil(0.1*srate)); check(slider1==1 && !render(200),"unlink");'),
    (508,174,1,'check(slider1==2 && render(2048)>0.08,"relink");'),
    (265,82,1,'render(ceil(0.1*srate)); check(!slider1 && !render(200),"remove"); pf_midi_event(128,69,0);'),
    (165,175,1,'check(slider1==1 && !slider2 && !slider3,"reset"); render(ceil(0.25*srate));'),
    (411,130,1,'check(slider1==2 && !render(2048),"quiet");'),
    (410,230,1,'check(render(4096)>0.05,"test"); render(ceil(srate)); check(!render(64),"tail");'),
    (410,128,1,'check(slider1==1,"button");'),
    (694,328,1,'check(slider5,"light");'),
    (410,128,1,'check(slider1==2,"restore");'),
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
