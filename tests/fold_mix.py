"""Compare Hand Mixer with the two former mixer equations on four signals."""
import sys
from native_source import fx
from probe_project import LocalProject, fx_block

if '--panel' in sys.argv:
    trial=LocalProject('Hand Mixer')
    src=(fx/'hand-mixer.jsfx').read_text().replace('PetitFoursTheme','PFMixerTest')
    src=src.replace('ui_begin(520,230',"""!qa_frame ? qa_loaded=slider4;
qa_frame+=1;
qa_x=380; qa_y=65; qa_cap=!qa_loaded && qa_frame==5;
ui_begin(520,230""")
    src+="""
qa_frame>6 ? (
  ui_ink();
  ui_text(455,219,slider4==1 && slider1==35 && slider2==80 && slider3==20 ?
    (qa_loaded ? "Restored" : "Switched") : "FAIL",0,1);
);
"""
    trial.mouse_probe('batter-check.jsfx',src)
    trial.muted('Hand Mixer',[fx_block('batter-check.jsfx','35 80 20 0','')])
    sys.exit()

sample=(fx/'hand-mixer.jsfx').read_text().split('@sample')[1].split('@gfx')[0]
for i,field in enumerate(('blend','a','b','mode'),1):
    sample=sample.replace('slider'+str(i),field)

trial=LocalProject('FoldMix')
code=f'''desc:Fold and Hand Mixer comparison
import math.jsfx-inc
@init
function batter(first,second) instance(x,y) (
  x+=k*(first*0.01-x); y+=k*(second*0.01-y);
  spl0=pf_mix(spl0,spl2,x,y); spl1=pf_mix(spl1,spl3,x,y);
  spl2=spl3=0;
);
function fold(first) instance(x) (
  x+=k*(first*0.01-x);
  spl0=pf_fade(spl0,spl2,x); spl1=pf_fade(spl1,spl3,x);
  spl2=spl3=0;
);
function both(mode,blend,a,b) instance(x,y) (
  {sample}
);
function input4() (
  spl0=al; spl1=ar; spl2=bl; spl3=br;
);
function error4(l,r) (
  max(max(abs(l-spl0),abs(r-spl1)),max(abs(spl2),abs(spl3)));
);
k=pf_slew(0.005);
mix.x=mix.y=ref.x=ref.y=0.5;
single.x=linked.y=0; linked.x=1;
@sample
i<65536 ? (
  phase=floor(i/8192);
  al=((i%127)-63)/64; ar=sin(i*0.13);
  bl=phase==2 ? -al : cos(i*0.09); br=phase==2 ? -ar : ((i%97)-48)/48;
  blend=50+50*sin(i*0.001);
  a=phase==0 ? 0 : phase<3 ? 100 : 50+50*sin(i*0.003);
  b=phase==0 ? 0 : phase<3 ? 100 : phase==3 ? 25 : 50+50*cos(i*0.02);
  mode=phase<4 || (floor(i/257)%2);
  input4(); ref.batter(mode ? a : 100-blend,mode ? b : blend);
  l=spl0; r=spl1;
  input4(); mix.both(mode,blend,a,b);
  mix_error=max(mix_error,error4(l,r));
  i==8191 ? silence=max(abs(spl0),abs(spl1));
  i==16383 ? full=error4(al+bl,ar+br);
  i==24575 ? cancel=error4(0,0);
  input4(); single.fold(blend); l=spl0; r=spl1;
  input4(); linked.both(0,blend,a,b);
  blend_error=max(blend_error,error4(l,r));
  i+=1;
);
spl0=spl1=spl2=spl3=0;
@gfx 540 156
gfx_set(1,1,1); gfx_setfont(1,"Arial",17);
gfx_x=12; gfx_y=10;
gfx_printf("%d Hz     %d frames     PASS %d",srate,i,i==65536 && max(max(mix_error,blend_error),max(silence,max(full,cancel)))<0.000001);
gfx_x=12; gfx_y=50; gfx_printf("Hand Mixer and switch %.15f   Fold %.15f",mix_error,blend_error);
gfx_x=12; gfx_y=92; gfx_printf("Mute %.9f   Sum %.9f   Opposite %.9f",silence,full,cancel);
'''
trial.muted('FoldMix',[trial.block('mix-check.jsfx',code)],rate=48000)
path=trial.folder/'FoldMix.RPP'
path.write_text(path.read_text().replace('    MAINSEND','    NCHAN 4\n    MAINSEND'))
