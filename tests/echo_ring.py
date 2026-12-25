"""Compare the interleaved production delay with independent planar taps.
Use stale memory, fractional startup, tempo changes and repeated ring wraps.
"""
from probe_project import LocalProject

trial=LocalProject('EchoRing')
code='''desc:Stereo echo regression
import math.jsfx-inc
import delay.jsfx-inc
@init
function compare(n,ping) local(pos,age,a,b,fade,dl,dr,i,l,r,lp,rp,mid) (
  pos=age=fade=i=lp=rp=0; a=b=11.75;
  echo.pos=echo.age=echo.fade=echo.lp_l=echo.lp_r=0;
  memset(0,0.619,2*n); memset(2*n,0,2*n);
  loop(n*3+257,
    i==74 ? b=n-2.25;
    i==n+173 ? b=1;
    i==2*n+180 ? b=63.5;
    l=sin(i*0.041); r=cos(i*0.029);
    echo.a=a; echo.b=b;
    echo.pf_echo(0,n,1/64,0.7,0.34,ping,0.86,l,r);
    dl=pf_echo_read(2*n,pos,n,a,age); dr=pf_echo_read(3*n,pos,n,a,age);
    a!=b ? (
      fade+=1/64;
      dl+=fade*(pf_echo_read(2*n,pos,n,b,age)-dl);
      dr+=fade*(pf_echo_read(3*n,pos,n,b,age)-dr);
      fade>=1 ? (a=b; fade=0;);
    );
    lp+=0.34*(dl-lp); rp+=0.34*(dr-rp);
    mid=(l+r)*0.5;
    0[2*n+pos]=l+ping*(mid-l)+0.7*(lp+ping*(rp-lp));
    0[3*n+pos]=(1-ping)*r+0.7*(rp+ping*(lp-rp));
    error=max(error,pf_peak(echo.left-pf_fade(l,lp,0.86),echo.right-pf_fade(r,rp,0.86)));
    pos=pf_advance(pos,n); age=min(age+1,n); i+=1;
  );
  frames+=i;
);
@sample
spl0=spl1=0;
@gfx 690 130
!done ? (
  compare(257,0); compare(65537,0.37); compare(160000,1);
  done=1;
);
gfx_setfont(1,"Arial",18); gfx_set(1,1,1); gfx_x=12; gfx_y=30;
gfx_printf("%s  %d frames   Max error %.12f",error<0.000000001 ? "PASS" : "FAIL",frames,error);
'''
trial.muted('Echo',[trial.block('echo-ring.jsfx',code)])
