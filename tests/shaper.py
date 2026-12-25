"""Run Math and all three Draw FX. Save Draw after PASS, reopen for RESTORED."""
from native_source import fx, probe_source
from probe_project import LocalProject, simulated_input

trial=LocalProject('Shape')
trial.muted('Math',[trial.block('shape-math.jsfx','''desc:Shaper QA
import math.jsfx-inc
import saturation.jsfx-inc
@init
function check(ok,label) (
  total+=1;
  ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,label););
);
// Coherent bins. Compare the 3rd harmonic of a 5/16-rate input with
// direct lookup. At the host sample rate this folds down to 1/16.
function measure(kind,step) local(i,x,y,a,t,w,n) (
  pf_transfer_seed(3000,0,kind); memset(0,0,817);
  n=4800; i=-ceil(srate*0.4);
  mean=h2=h3=q2=q3=raw=0;
  loop(n-i,
    t=i*step*2*$pi; x=sin(t);
    sh.pf_marzipan(0,3000,x,0,0,0,1,0);
    i>=0 ? (
      y=sh.left;
      err=max(err,abs(sh.right)); mean+=y;
      h2+=y*sin(2*t); q2+=y*cos(2*t);
      h3+=y*sin(3*t); q3+=y*cos(3*t);
      raw+=pf_transfer(3000,x)*sin(3*t);
    );
    i+=1;
  );
  mean/=n; h2=2*sqrt(h2*h2+q2*q2)/n; h3=2*sqrt(h3*h3+q3*q3)/n;
  raw=abs(raw)*2/n;
);
// At 5/16 of srate only DC and the fundamental are in band. Project
// those out over whole cycles, then measure all remaining energy.
function residual(power,dc,si,co,n) (
  sqrt(max(0,power/n-(dc/n)^2-2*((si/n)^2+(co/n)^2)));
);
function spectrum(kind) local(n,i,t,x,y,z,sy,cy,sz,cz,py,pz,dy,dz) (
  memset(0,0,817);
  kind ? pf_transfer_seed(3000,0,kind);
  n=4800; i=-16*ceil(srate*0.4/16);
  sy=cy=sz=cz=py=pz=dy=dz=0;
  loop(n-i,
    t=i*5*$pi/8; x=sin(t);
    kind ? (
      sh.pf_marzipan(0,3000,x,0,0,0,1,0);
      z=pf_transfer(3000,x);
    ) : (
      sh.pf_sat_stereo(0,x,0,2,0,0,1-pf_lowpass(10),1,1,1,0);
      z=pf_shape(2*x,0,0);
    );
    i>=0 ? (
      y=sh.left;
      dy+=y; py+=y*y; sy+=y*x; cy+=y*cos(t);
      dz+=z; pz+=z*z; sz+=z*x; cz+=z*cos(t);
    );
    i+=1;
  );
  direct=residual(pz,dz,sz,cz,n);
  filtered=residual(py,dy,sy,cy,n);
  check(direct>0.01 && filtered<0.001 && filtered<direct && 2*sqrt(sy*sy+cy*cy)/n>0.1,"spectrum");
);
@sample
spl0=spl1=0;
@gfx 710 196
!done ? (
  done=1;
  pf_transfer_init(3000);
  i=0; loop(401,
    x=sin(i*0.121); m=i/400;
    sh.pf_marzipan(0,3000,x,0,0,0,1,m);
    a.pf_marzipan(1000,3000,x,0,0,0,1,0);
    b.pf_marzipan(2000,3000,x,0,0,0,1,1);
    peak=max(peak,abs(a.left-b.left));
    mixerr=max(mixerr,abs(pf_transfer_mix(293,x)-pf_fade(pf_transfer(3000,x),pf_transfer(3195,x),m)));
    i+=1;
  );
  check(peak>0.1,"endpoints");
  check(mixerr<0.000001,"morph");
  pf_transfer_seed(3000,1,4); pf_transfer_seed(3000,2,1);
  i=0; loop(4,
    loop(500,sh.pf_marzipan(0,3000,-0.5,0,0,0,1,i/3););
    frameerr=max(frameerr,abs(pf_transfer_mix(293,-0.5)-3000[65*i+16])); i+=1;
  );
  check(frameerr<0.000001,"frames");
  memset(0,0,817);
  pf_transfer_seed(3000,0,1);
  check(pf_transfer(3000,-2)==-1 && pf_transfer(3000,2)==1 &&
    pf_transfer(3000,-0.234)==-0.234 && !pf_transfer(3000,0),"linear");
  i=0; loop(128,
    sh.pf_marzipan(0,3000,i==0,0,12,0,0,0);
    dry=max(dry,abs(sh.left-(i==16))); i+=1;
  );
  check(!dry,"dry");
  measure(2,1/48); soft=h3;
  check(h2<0.00001 && soft>0.12 && soft<0.13,"soft");
  measure(4,1/48); even=h2; dc=mean;
  check(even>0.12 && abs(dc)<0.00001,"asym");
  measure(2,5/16); alias=h3;
  check(raw>0.12 && alias<0.01,"alias");
  check(!err,"leak");
  pf_transfer_seed(3000,0,1); memset(0,0,817);
  loop(80,sh.pf_marzipan(0,3000,1,0,0,0,1,0););
  3000[64]=-1; 3000[260]+=1;
  prev=sh.left;
  loop(ceil(srate*0.01),
    sh.pf_marzipan(0,3000,1,0,0,0,1,0);
    jump=max(jump,abs(sh.left-prev)); prev=sh.left;
  );
  check(jump<0.03 && sh.left<0,"edit");
  // Retarget before the previous 5 ms transition completes.
  i=0; repeat_jump=0;
  loop(ceil(0.05*srate),
    !(i%41) ? (3000[64]*=-1; 3000[260]+=1;);
    prev=sh.left; sh.pf_marzipan(0,3000,1,0,0,0,1,0);
    repeat_jump=max(repeat_jump,abs(sh.left-prev)); i+=1;
  );
  check(repeat_jump<0.03,"retarget");
  spectrum(2); soft_in=direct; soft_out=filtered;
  spectrum(3); fold_in=direct; fold_out=filtered;
  spectrum(0); silk_in=direct; silk_out=filtered;
);
gfx_set(1,1,1); gfx_setfont(1,"Arial",17); gfx_x=12; gfx_y=12;
gfx_printf("Shape %d / %d    H3 %.7f   H2 %.7f   DC %.9f",passed,total,soft,even,dc);
gfx_x=12; gfx_y=53;
gfx_printf("Alias %.7f -> %.7f    Edit %.7f    Failed%s",raw,alias,jump,#errors);
gfx_x=12; gfx_y=94;
gfx_printf("Residual RMS   Soft %.7f -> %.7f     Fold %.7f -> %.7f",soft_in,soft_out,fold_in,fold_out);
gfx_x=12; gfx_y=135;
gfx_printf("Silk %.7f -> %.7f    Repeated edit %.7f",silk_in,silk_out,repeat_jump);
''')])
blocks=[]
for stem,w,h,x,y in [('marzipan',560,396,0,0),('assort',860,740,14,284),('charlotte',1330,830,904,314)]:
    code=probe_source((fx/(stem+'.jsfx')).read_text(),'desc:Draw QA '+stem)
    rack=stem!='marzipan'
    q='pf_box_curve(patch,1)' if rack else '1000'
    init='''
  !qa_loaded ? (
    pf_box_patch(patch,15);
    qa_preset=patch[7] && patch[308]==1 && patch[8]==55 && patch[16]==0.4;
    pf_box_patch(patch,16);
    qa_preset*=patch[346]==1 && patch[347]==1;
    pf_lane_add(patch,patch+302,55);
    pf_transfer_seed(pf_box_curve(patch,2),0,3);
    selected=1; reset_state=1;
  );
''' if rack else ''
    events=[]
    if rack:
        events.append((x+350,y+19,1,0))
    ox,oy,width,amp=(x+150,y+89,245,47) if rack else (32,160,496,66)
    events += [(0,0,0,0),(ox+width*0.75,oy-amp/2,1,0),
               (ox+width,oy+amp/2,1,0),(0,0,0,0),
               (x+252 if rack else 470,y+19 if rack else 70,1,5),(0,0,0,0)]
    events += [(x+175 if rack else 365,y+19 if rack else 70,1,0),(0,0,0,0),
               (x+252 if rack else 470,y+19 if rack else 70,1,6),(0,0,0,0),
               (ox+width*0.75,oy+amp/4,1,0),(0,0,0,0)]
    for tab,kind in [(1,4),(2,1)]:
        events += [(x+34+50*tab if rack else 219+50*tab,y+19 if rack else 70,1,0),(0,0,0,0),
                   (x+252 if rack else 470,y+19 if rack else 70,1,kind),(0,0,0,0)]
    steps='\n'.join(f'qa_n=={i} ? (qa_x={a}*qa_s; qa_y={b}*qa_s; qa_cap={cap}; qa_menu={menu};);'
                    for i,(a,b,cap,menu) in enumerate(events,3))
    code=code.replace(f'@gfx {w} {h}',f'''@gfx 620 112
qa_q={q}; qa_n+=1; qa_cap=qa_menu=0; qa_s=min(gfx_w/{w},gfx_h/{h});
qa_n==1 ? (
  qa_loaded=qa_q[64]<0;
  {init}
);
!qa_loaded ? (
{steps}
);
''')
    extra='''
qa_other=pf_box_curve(patch,2);
qa_ok*=qa_other[48]==1 && patch[8]==55 && patch[20]==55 &&
  (qa_loaded || qa_preset) && match("*Shaper - Marzipan",pf_fx_menu());
''' if rack else ''
    code+='''
qa_ok=abs(qa_q[81]+0.175)<0.00001 && qa_q[146]==-0.5 && abs(qa_q[243]+0.25)<0.00001 && abs(qa_q[259]+0.5)<0.00001 &&
  abs(qa_q[48]-0.5)<0.00001 && abs(qa_q[64]+0.5)<0.00001 &&
  abs(qa_q[0]-0.5)<0.00001 && !qa_q[32] && !qa_q[56];
'''+extra+'''
gfx_set(0,0,0); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=12; gfx_y=18;
gfx_printf("HOST   %s   Left %.3f   X=0 %.3f   Right %.3f",
  qa_ok ? (qa_loaded ? "RESTORED" : "PASS") : "CHECK",qa_q[0],qa_q[32],qa_q[64]);
gfx_x=12; gfx_y=58; gfx_printf("A %.4f / B %.4f    Preset %d   PDC %d",qa_q[48],qa_q[243],qa_preset,pdc_delay);
'''.replace('HOST',stem)
    blocks.append(trial.block(stem+'-shape-qa.jsfx',code))
panel=trial.effects/'panel.jsfx-inc'
panel.write_text(simulated_input(panel.read_text()))
trial.muted('Draw',blocks)
