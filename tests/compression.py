"""Open the three muted RPPs. Check the transfer curve and both real hosts."""
from native_source import fx, probe_source
from probe_project import LocalProject

trial = LocalProject('Compression')
trial.muted('Curve', [trial.block('curve-check.jsfx','''desc:Compression QA
import math.jsfx-inc
import dynamics.jsfx-inc
import delay.jsfx-inc
import filter.jsfx-inc
import bands.jsfx-inc
@init
function check(ok,label) (
  total+=1;
  ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,label););
);
function level(db,up,down,expected) local(x,g) (
  memset(0,0,3); x=pf_gain(db);
  g=pf_bidir(0,x,-36,-18,up,down,1,1);
  check(abs(g-expected)<0.000001,"curve");
);
@sample
spl0=spl1=0;
@gfx 610 174
!done ? (
  done=1;
  level(-96,1,1,0); level(-65,1,1,24);
  level(-48,0.5,0.5,6); level(-36,0.5,0.5,0.375);
  level(-27,0.5,0.5,0); level(-18,0.5,0.5,-0.375);
  level(-6,0.5,0.5,-6); level(-48,-0.5,-0.5,-6); level(-6,-0.5,-0.5,6);
  level(-60,1,1,24);
  check(pf_bidir(0,1,-36,-18,1,1,0.001,0.001)<=0,"hit");
  memset(0,0,128);
  loop(4096,
    x=sin(i*0.15); y=cos(i*0.53);
    dry.pf_trifle(0,x,y,0,1,1,1,1,0.5);
    flat.pf_trifle(16,x,y,1,0,0,0,0.5,0.5);
    linked.pf_trifle(32,x,-x*0.25,1,0.5,1,1,0.5,0.5);
    silent.pf_trifle(48,0,0,1,0.5,1,1,1,1);
    err=max(err,pf_peak(dry.left-x,dry.right-y));
    err=max(err,pf_peak(flat.left-x,flat.right-y));
    err=max(err,abs(linked.right+linked.left*0.25));
    err=max(err,pf_peak(silent.left,silent.right)); i+=1;
  );
  check(err==0,"neutral/link/silence");
  fast.pf_trifle(64,1,1,1,0,1,1,0.5,0.5);
  slow.pf_trifle(80,1,1,1,1,1,1,0.5,0.5);
  check(fast.treble<slow.treble && slow.treble<0,"time");
  i=0;
  loop(5,
    hz=i==0 ? 45 : i==1 ? 120 : i==2 ? 500 : i==3 ? 2500 : 9000;
    memset(96,0,13); j=0;
    loop(ceil(srate/5),
      x=0.5*sin(2*$pi*hz*j/srate);
      band.pf_trifle(96,x,0,1,0.5,0.75,0.8,0.5,0.5);
      j+=1;
    );
    check(!band.right && (i==0 ? band.bass<band.mid :
      i==1 ? abs(band.bass-band.mid)<0.5 :
      i==2 ? band.mid<min(band.bass,band.treble) :
      i==3 ? abs(band.mid-band.treble)<0.5 : band.treble<band.mid),"split");
    i+=1;
  );
);
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=15; gfx_y=22;
gfx_printf("Compression  %d / %d    Neutral / stereo error %.9f",passed,total,err);
gfx_x=15; gfx_y=68; gfx_printf("Failed%s",#errors);
''')])

for stem in ('assort','charlotte'):
    code = probe_source((fx/(stem+'.jsfx')).read_text(),'desc:Dynamics QA '+stem)
    # Let the actual host configure, smooth and process both slots.
    code = code.replace('@block','''@block
!qa_started ? (
  pf_box_patch(patch,4);
  pf_lane_add(patch,patch+296,52);
  pf_lane_add(patch,patch+296,53);
  qa_started=1;
);
''',1)
    inputs = 'yl=qa_x; yr=-qa_x/2;' if stem=='charlotte' else 'spl0=qa_x; spl1=-qa_x/2;'
    code = code.replace('box.pf_box_render(','''qa_n=floor(srate/3);
qa_x=qa_i<qa_n ? pf_gain(-48) : pf_gain(-6);
'''+inputs+'\nbox.pf_box_render(',1)
    # -48 -> -42 -> -40.2, -6 -> -12 -> -13.92. For DC only the low band remains. Measure before Sweets's ceiling.
    code = code.split('@gfx')[0]+'''
spl0=spl1=0;
qa_i<2*qa_n ? (
  qa_i+=1;
  qa_i==qa_n ? qa_quiet=pf_db(box.left);
  qa_i==2*qa_n ? qa_loud=pf_db(box.left);
  qa_err=max(qa_err,abs(box.right+0.5*box.left));
);
@gfx 640 148
qa_menu=!strcmp(pf_fx_short(52),"Marshmallow") && !strcmp(pf_fx_short(53),"Nanaimo Bar")
  && match("*Up-down comp - Marshmallow|OTT comp - Nanaimo Bar*",pf_fx_menu());
qa_ok=qa_menu && qa_i==2*qa_n && abs(qa_quiet+40.2)<0.01 && abs(qa_loud+13.92)<0.01 && !qa_err;
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=14; gfx_y=18;
gfx_printf("HOST   %s    Low %.4f dB    High %.4f dB",qa_ok?"PASS":"CHECK",qa_quiet,qa_loud);
gfx_x=14; gfx_y=62; gfx_printf("Stereo error %.9f    Menu %d",qa_err,qa_menu);
'''.replace('HOST',stem)
    trial.muted(stem,[trial.block(stem+'-dynamics-check.jsfx',code)])
