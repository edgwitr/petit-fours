"""Measure 2x and cascaded 4x at the same drive, including the fundamental.
At 48 kHz all tested symmetric curves fold their third harmonic above 8 kHz.
"""
from probe_project import LocalProject

trial=LocalProject('DriveCost')
code='''desc:Drive filter comparison
import math.jsfx-inc
import saturation.jsfx-inc
@init
// Previous 2x reference, reused by the longer outer filter.
function pf_fir(p) (
    0.313274088148 * (p[7] + p[8])
  - 0.091911008034 * (p[6] + p[9])
  + 0.042468063439 * (p[5] + p[10])
  - 0.020170804917 * (p[4] + p[11])
  + 0.008789360366 * (p[3] + p[12])
  - 0.003228999568 * (p[2] + p[13])
  + 0.000853939594 * (p[1] + p[14])
  - 0.000074639027 * (p[0] + p[15])
);

function ref_channel(x,offset,pos,drive,warm,hard,pole,mix,makeup,trim,curve) local(buf, even, odd, wet, dc) (
  buf = offset + pos;
  even = buf + 64;
  odd = buf + 128;
  buf[32] = buf[0] = x;
  curve ? (
    even[32]=even[0]=pf_transfer_mix(curve,buf[8]*drive);
    odd[32]=odd[0]=pf_transfer_mix(curve,2*pf_fir(buf)*drive);
  ) : (
    even[32]=even[0]=pf_shape(buf[8]*drive,warm,hard);
    odd[32]=odd[0]=pf_shape(2*pf_fir(buf)*drive,warm,hard);
  );
  wet = 0.5 * even[8] + pf_fir(odd + 1);
  dc = offset[193] = wet - offset[192] + pole * offset[193];
  offset[192] = wet;
  (buf[16] * (1 - mix) + dc * makeup * mix) * trim;
);

// Shared stereo stage, including the 16-sample dry delay.
function ref_stereo(b,l,r,drive,warm,hard,pole,mix,makeup,trim,curve)
instance(left,right) local(pos) (
  pos=b[388]=(b[388]-1)&31;
  left=ref_channel(l,b,pos,drive,warm,hard,pole,mix,makeup,trim,curve);
  right=ref_channel(r,b+194,pos,drive,warm,hard,pole,mix,makeup,trim,curve);
);
ALT
function cascade(b,p,x,drive,curve) local(q,e,o,f,v,y) (
  q=b+p; e=q+64; o=q+128; f=b+194;
  q[32]=q[0]=x;
  e[32]=e[0]=pf_sat_inner(f+((2*p)&7),q[8],drive,0,0,curve);
  v=2*pf_fir(q);
  o[32]=o[0]=pf_sat_inner(f+((2*p-1)&7),v,drive,0,0,curve);
  v=0.5*e[8]+pf_fir(o+1);
  y=b[193]=v-b[192]+pole*b[193]; b[192]=v;
  y;
);
function tick(x) local(p) (
  variant==3 ? (
    sh.alt_stereo(0,x,-x,drive,0,0,pole,1,1,1,curve);
    sh.left;
  ) : !variant ? (
    sh.ref_stereo(0,x,-x,drive,0,0,pole,1,1,1,curve);
    sh.left;
  ) : variant==1 ? (
    sh.pf_sat_stereo(0,x,-x,drive,0,0,pole,1,1,1,curve);
    sh.left;
  ) : (
    p=cursor=(cursor-1)&31;
    cascade(300,p,-x,drive,curve);
    cascade(0,p,x,drive,curve);
  );
);
function measure() local(i,t,x,y,si,co,en,dc,n,amp,res,tm,k,peak,at) (
  memset(0,0,600); cursor=i=peak=at=0;
  loop(64,y=abs(tick((i==0)*0.1/drive)); y>peak ? (peak=y; at=i;); i+=1;);
  at==(variant==2 ? 20 : 16) ? aligned+=1;
  n=4800; i=-19200; si=co=en=dc=0;
  loop(n-i,
    t=i*2*$pi*hz/srate; y=tick(sin(t));
    i>=0 ? (si+=y*sin(t); co+=y*cos(t); en+=y*y; dc+=y;);
    i+=1;
  );
  amp=2*sqrt(si*si+co*co)/n;
  res=sqrt(max(0,en/n-amp*amp/2-(dc/n)^2));
  tm=1000000; k=0;
  loop(5,
    start=time_precise();
    loop(4096,k+=1; tick((k&1)-0.5););
    tm=min(tm,(time_precise()-start)*62500);
  );
  sprintf(#value,"    %.5f / %.5f / %.1f",res,amp,tm);
  strcat(#line,#value);
);
pole=1-pf_lowpass(10);
pf_transfer_init(2000); pf_transfer_tick(800,2000,1);
@sample
spl0=spl1=0;
@gfx 1270 490
case_no<12 ? (
  curve=case_no<6 ? 800 : 0;
  drive=(case_no%6)<3 ? (curve ? 1 : 2) : 4;
  hz=case_no%3==0 ? 9000 : case_no%3==1 ? 15000 : 18000;
  sprintf(#line,"%s   x%d    %d",curve ? "Fold" : "Silk",drive,hz);
  variant=0; loop(4,measure(); variant+=1;);
  strcat(#log,#line); strcat(#log,"\\n"); case_no+=1;
);
gfx_setfont(1,"Menlo",15); gfx_set(1,1,1); gfx_x=12; gfx_y=12;
gfx_printf("Impulse peaks %d/48    %d Hz    residual RMS / fundamental / stereo us per 256",aligned,srate);
gfx_x=12; gfx_y=50;
gfx_drawstr("Mode    gain   Hz      2x 16 samples               4x 16 samples               4x 20 samples               2x tuned 16");
gfx_x=12; gfx_y=83; gfx_drawstr(#log);
'''
# Use the same reference rings and shaper for the 33-tap comparison.
source=code
alt=source[source.index('function ref_channel'):source.index('ALT')]
alt=alt.replace('ref_channel','alt_channel').replace('ref_stereo','alt_stereo').replace('pf_fir(','alt_fir(')
taps=[0.315585415311,-0.097935950037,0.050955158527,-0.028993756853,
      0.016548923555,-0.008736920823,0.004255506522,-0.001678376203]
formula=' '.join(f'{c:+.12f}*(p[{7-i}]+p[{8+i}])' for i,c in enumerate(taps))
code=code.replace('ALT','function alt_fir(p) ( '+formula[1:]+'; );\n'+alt)
trial.muted('Drive',[trial.block('drive-cost.jsfx',code)],rate=48000)
