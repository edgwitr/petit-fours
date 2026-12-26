"""Muted REAPER probes for the tape head and both tempo-synced rack patches."""
from native_source import fx, probe_source
from probe_project import LocalProject

trial = LocalProject('Tape')
blocks = [trial.block('mochi-head.jsfx','''desc:Tape head QA
import math.jsfx-inc
import lfo.jsfx-inc
import delay.jsfx-inc
import time.jsfx-inc
@init
function check(ok,label) (
  total+=1;
  ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,label););
);
@sample
spl0=spl1=0;
@gfx 620 150
!done ? (
  done=1;
  memset(0,9,320065); memset(0,0,64);
  n=pf_time_size(); 0[0]=n-2;
  head.pf_tape_stop(0,0.5,-0.25,100,0,100,50);
  check(head.left==0.5 && head.right==-0.25 && head.speed==1,"live");
  ticks=floor(srate*0.1+0.5); i=0;
  loop(ticks,
    head.pf_tape_stop(0,0.5,-0.25,100,100,100,50);
    i+=1;
    i==floor(ticks/2) ? check(abs(head.speed-0.5)<0.001,"brake");
    jump=max(jump,abs(0.5*min(1,5*head.speed)-head.left));
    err=max(err,abs(head.left+2*head.right));
  );
  check(head.speed===0 && head.left===0 && head.right===0 && 0[3]===0,"stop");
  check(0[0]==ticks-1 && jump<0.000001,"wrap");
  head.pf_tape_stop(0,0.5,-0.25,100,100,25,50);
  check(head.left==0.375,"mix");
  i=0; loop(ceil(0.05*srate),
    head.pf_tape_stop(0,0.5,-0.25,100,0,100,50);
    i+=1;
    i==floor(ticks/4) ? check(abs(head.speed-0.5)<0.001,"start");
  );
  check(head.speed===1 && 0[3]===0 && head.left===0.5,"return");
  // A ramp makes the actual read position measurable, not just the speed meter.
  memset(0,0,64); i=0;
  loop(floor(ticks/2),
    i+=1; head.pf_tape_stop(0,i,-0.5*i,100,100,100,50);
  );
  check(abs(head.left-(i-i*(i+1)/(2*ticks)))<0.001,"position");
  // Force repeated direction changes near a tap handoff with distinct histories.
  memset(64,0.5,n); memset(64+n,-0.25,n);
  memset(64+n/2,-0.5,n/2); memset(64+n+n/2,0.25,n/2);
  0[0]=10000; 0[1]=n; 0[2]=0.5; 0[3]=n/2-1;
  prev=-0.5; i=0;
  loop(ceil(srate*0.015),
    head.pf_tape_stop(0,0.5,-0.25,100,i%2*100,100,100);
    delta=max(delta,abs(head.left-prev)); prev=head.left;
    err=max(err,abs(head.left+2*head.right)); i+=1;
  );
  check(0[3]<n/2 && head.left==0.5 && delta<0.01,"handoff");
  check(err<0.000001 && 0[320064]==9,"stereo/bounds");
);
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=12; gfx_y=18;
gfx_printf("Tape %d / %d    Handoff step %.7f    Error %.9f",passed,total,delta,err);
gfx_x=12; gfx_y=58; gfx_printf("Failed%s",#errors);
''')]

for stem in ('dobos-torte','sweets'):
    code=probe_source((fx/(stem+'.jsfx')).read_text(),'desc:Tape rack '+stem)
    feed='spl0=0.5; spl1=-0.25;' if stem=='dobos-torte' else 'yl=0.5; yr=-0.25;'
    code=code.replace('@block','''@block
!qa_phase || (qa_i>=qa_beat*2 && qa_phase<3) ? (
  qa_phase+=1; qa_i=0; reset_state=1;
  qa_beat=floor(srate*60/tempo+0.5);
  pf_box_patch(patch,qa_phase==1 ? 4 : 11+qa_phase);
  qa_phase==1 ? (
    pf_lane_add(patch,patch+296,54); patch[13]=1;
  ) : (
    !pf_pattern_valid(pf_box_record(patch,0),qa_phase==2 ? 3 : 2) ? qa_bad+=1;
  );
);
''',1)
    code=code.replace('box.pf_box_render(','''
qa_phase==1 && qa_i==qa_beat ? patch[13]=0;
'''+feed+'\nbox.pf_box_render(',1)
    code=code.split('@gfx')[0]+'''
spl0=spl1=0;
qa_i<2*qa_beat ? (
  qa_peak=max(qa_peak,abs(box.left));
  qa_err=max(qa_err,abs(box.left+2*box.right));
  qa_phase==1 ? (
    qa_i==qa_beat-1 ? qa_stop=box.left;
    qa_i==2*qa_beat-1 ? qa_live=box.left;
  ) : qa_phase==2 ? (
    !qa_i ? qa_min=box.left;
    qa_i==floor(qa_beat*0.9) ? qa_max=box.left;
  ) : (
    qa_i==floor(qa_beat*0.4) ? qa_on=box.left;
    qa_i==floor(qa_beat*0.9) ? qa_off=box.left;
  );
  qa_i+=1;
);
@gfx 620 150
qa_ok=qa_phase==3 && qa_i==2*qa_beat && !qa_bad && qa_peak<=0.500001 &&
  qa_err<0.000001 && !qa_stop && qa_live==0.5 && abs(qa_min-0.05)<0.00001 &&
  qa_max>0.499 && qa_on>0.499 && qa_off<0.001 &&
  match("*Tape Stop - Molasses Cookie*",pf_fx_menu());
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=12; gfx_y=18;
gfx_printf("HOST   %s    Stop %.5f    Live %.5f    Peak %.5f",qa_ok?"PASS":"CHECK",qa_stop,qa_live,qa_peak);
gfx_x=12; gfx_y=58; gfx_printf("Pump %.5f / %.5f    Gate %.5f / %.5f",qa_min,qa_max,qa_on,qa_off);
gfx_x=12; gfx_y=96; gfx_printf("Stereo %.9f   Patterns %d",qa_err,qa_bad);
'''.replace('HOST',stem)
    blocks.append(trial.block('mochi-'+stem+'.jsfx',code))
trial.muted('Tape',blocks)
