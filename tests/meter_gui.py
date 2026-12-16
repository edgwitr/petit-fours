"""Run synthetic meter and cleanup checks in an isolated REAPER project."""
from pathlib import Path
import sys
import tempfile

fx=Path(__file__).resolve().parents[1]/'Effects'
fixture=fx/'meter-check.jsfx'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Meter QA\n'):
        fixture.unlink()
    sys.exit()
src="""desc:Meter QA
import math.jsfx-inc
import delay.jsfx-inc
import filter.jsfx-inc
import dynamics.jsfx-inc
import bands.jsfx-inc
import cleanup.jsfx-inc
import fft.jsfx-inc
import loudness.jsfx-inc
@init
function check(ok,name) (
  total+=1;
  ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,name););
);
@gfx 690 260
frame+=1;
frame==1 ? (
  i=0; loop(4096,
    x=0.5*sin(2*$pi*85*i/4096);
    8192[2*i]=x; 8192[2*i+1]=-x; i+=1;
  );
  pf_spectrum(0,8192,123,4096,16384);
  amp=16384[85]; side=16384[86];
  check(abs(pf_db(16384[85])+6.0206)<0.001,"FFT");
  check(abs(16384[86]-0.25)<0.00001 && 16384[87]<0.000001,"window");
  pf_loud_init(0); i=0; n=floor(0.1*srate+0.5);
);
frame<=32 ? (
  loop(n,
    x=0.1*sin(2*$pi*997*i/srate);
    pf_loud_tick(0,x,x); i+=1;
  );
  frame==3 ? check(0[20]==-180 && 0[22]==-180,"early");
  frame==4 ? check(abs(0[20]+20)<0.06 && 0[21]==-180,"momentary");
  frame==30 ? (
    mi=0[22]; st=0[21]; tp=pf_db(0[23]);
    check(abs(mi+20)<0.06 && abs(st+20)<0.06,"LUFS");
    check(abs(tp+20)<0.25,"peak");
  );
);
frame>32 && frame<=52 ? (
  loop(n,pf_loud_tick(0,0,0););
  frame==52 ? (
    check(abs(0[22]-mi)<0.5 && 0[20]<-90,"gate");
    pf_loud_init(0); check(0[22]==-180 && !0[23],"reset");
    i=0; loop(400,pf_loud_tick(0,sin(i*$pi/2+$pi/4),0);i+=1;);
    inter=pf_db(0[23]); check(inter>-0.5 && !0[24],"inter-sample");
  );
);
frame>=53 && frame<=72 ? (
  frame==53 ? (memset(0,0,2048); i=err=0;);
  loop(n,
    test.pf_dc_cut(0,1,0,8,100);
    hum.pf_hum_notch(512,sin(2*$pi*50*i/srate),sin(2*$pi*100*i/srate),50,30,100,100);
    noise.pf_multiband_expander(1024,0.0001,0,-50,18,100,80);
    i+=1;
    frame>=71 ? err=max(err,pf_peak(hum.left,hum.right));
  );
  frame==72 ? (
    unity.pf_multiband_expander(1536,0.25,-0.75,-50,0,100,80);
    check(abs(unity.left-0.25)+abs(unity.right+0.75)<0.000001,"unity");
    check(abs(test.left)<0.000001 && !test.right,"DC");
    check(err<0.001,"hum");
    check(abs(pf_db(noise.left)+98)<0.1 && !noise.right,"noise");
    loop(n,noise.pf_multiband_expander(1024,0.5,0,-50,18,100,80););
    check(abs(noise.left-0.5)<0.0001,"open");
  );
);
gfx_set(0.09,0.08,0.1); gfx_rect(0,0,gfx_w,gfx_h);
gfx_setfont(1,"Arial",18); gfx_set(1,0.94,0.82); gfx_x=20; gfx_y=25;
gfx_printf("Meter and cleanup    %d of %d     %d Hz     frame %d",passed,total,srate,frame);
gfx_x=20; gfx_y=72; gfx_printf("997 Hz    I %.4f   S %.4f   TP %.4f     intersample %.4f",mi,st,tp,inter);
gfx_x=20; gfx_y=180; gfx_printf("FFT %.6f   Hann %.6f",amp,side);
gfx_x=20; gfx_y=130; gfx_printf("Residual hum %.8f     Failed%s",err,#errors);
"""
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='MeterQA',delete=False) as f:
    f.write("""<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/meter-check.jsfx" ""
        -
      >
      WAK 0 0
    >
  >
>
""")
    print(f.name)
