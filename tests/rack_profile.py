"""Profile default rack slots on the graphics thread. Never monitor the probe."""
from native_source import fx, racks
from probe_project import LocalProject

trial = LocalProject('RackProfile')
host = (fx/'dobos-torte.jsfx').read_text()
imports = host[host.index('import '):host.index('import panel.jsfx-inc')]
code = '''desc:Petit Fours rack profile
options:maxmem=65011712
''' + imports + '''
@init
p=0; src=pf_box_size(); st=src+24; slot=pf_slot(st,0);
results=slot+320512; timings=src+16; size=ceil(0.03*srate)+4; slew=pf_slew(0.008);
@sample
spl0=spl1=0;
@gfx 1010 575
done<COUNT ? (
  t=done+1;
  pf_box_patch(p,4); pf_lane_add(p,p+296,t); pf_box_reset(p,st);
  memset(slot,0.37,320512);
  pf_box_plan(p,st,src);
  // One warmup, then insertion-sort five timings. Exclude setup and scan.
  n=0; loop(6,
    start=time_precise();
    loop(4096, box.pf_box_audio(p,st,src,size,slew,0.25,-0.125););
    elapsed=(time_precise()-start)*1000000/16;
    n ? (
      j=n-1;
      while(j>0 && timings[j-1]>elapsed) (timings[j]=timings[j-1]; j-=1;);
      timings[j]=elapsed;
    );
    n+=1;
  );
  // Largest modified offset + 1, not resident memory or an allocation bound.
  j=320512; while(j>0 && slot[j-1]===0.37) (j-=1;);
  results[done*2]=timings[2]; results[done*2+1]=j;
  done+=1;
);
done==COUNT && !tested ? (
  // Force a second instance down the full path even during initial mono
  // and silence. Compare through the first key, stereo split and tail.
  i=0; memset(slot,0,512); slot[257]=2; slot[258]=1;
  j=0; hz=115;
  loop(12,
    s=slot+259+13*j; s[11]=pf_sift_g(hz); s[12]=pf_svf_den(s[11],0.38);
    j+=1; hz*=1.47;
  );
  loop(4096,
    key=i>=900 && i<2200 ? sin(i*0.09) : 0;
    blend=i>=1300 && i<2700 ? 75 : 0;
    a.pf_vocoder(slot,0.25,-0.125,110,68,90,blend,6,key);
    b.pf_vocoder(slot+256,0.25,-0.125,110,68,90,blend,6,key);
    err=max(err,pf_peak(a.left-b.left,a.right-b.right)); i+=1;
  );
  tested=1; i=0; memset(slot,0,pf_amp_cells());
  loop(4096,
    amp.pf_amplifier(slot,0,0.3*sin(i*0.17),50,5400,100,45,-2,0);
    bleed=max(bleed,abs(amp.left)); i+=1;
  );
  i=0; memset(slot,0,pf_amp_cells());
  loop(4096,
    amp.pf_amplifier(slot,0.1,0.3*sin(i*0.17),50,5400,0,45,-2,0);
    dry=max(dry,abs(amp.right-(i<48 ? 0 : 0.3*sin((i-48)*0.17)))); i+=1;
  );
);
gfx_set(0.09,0.07,0.08); gfx_rect(0,0,gfx_w,gfx_h);
gfx_setfont(1,"Arial",16); gfx_set(1,0.92,0.8);
gfx_x=10; gfx_y=10;
gfx_printf("%d / COUNT   %d Hz     Median us / 256      Slot span (cells)      Lava Cake leak %.8f   dry %.8f   Vocoder %.8f",done,srate,bleed,dry,err);
i=0; loop(done,
  x=12+333*floor(i/19); y=45+27*(i%19);
  gfx_x=x; gfx_y=y; gfx_drawstr(pf_fx_short(i+1));
  gfx_x=x+137; gfx_y=y; gfx_printf("%.1f",results[2*i]);
  gfx_x=x+216; gfx_y=y; gfx_printf("%d",results[2*i+1]); i+=1;
);
'''.replace('COUNT',str(len(racks())))
trial.muted('Profile',[trial.block('profile.jsfx',code)])
