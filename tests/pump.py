"""Silent sample-offset trigger checks. Both racks receive the same MIDI stream."""
from native_source import fx, probe_source
from probe_project import LocalProject

trial=LocalProject('Pump')
blocks=[trial.block('trigger-input.jsfx','''desc:Trigger input QA
@block
!sent ? (
  midisend(17,144,60,100);
  midisend(29,144,60,0);
  midisend(43,145,61,100);
  midisend(45,129,61,0);
  sent=1;
);
@sample
spl0=spl1=0;
''')]
for stem,state,src in [('dobos-torte','state','src'),('sweets','fx_state','fx_src')]:
    code=probe_source((fx/(stem+'.jsfx')).read_text(),'desc:Trigger QA '+stem)
    code=code.replace('@block','''@block
!qa_init ? (
  pf_box_patch(patch,18);
  qa_valid=pf_box_header(patch,0)[2]==2;
  pf_box_patch(patch,17);
  qa_valid*=pf_box_header(patch,0)[2]==1;
  pf_box_mod(patch,1,3);
  pf_box_header(patch,1)[1]=3/63;
  pf_box_header(patch,1)[2]=2;
  memcpy(pf_box_record(patch,1),pf_box_record(patch,0),68);
  qa_init=reset_state=1;
  qa_again=ceil(srate*0.04)+120;
  qa_end=qa_again+ceil(60*srate/tempo)+100;
);
''',1)
    code=code.replace('@sample','''@sample
spl2=qa_i>=7 && qa_i<100 ? 0.2 : 0;
spl3=qa_i==qa_again ? -0.1 : 0;
''',1)
    code=code.split('@gfx')[0]+'''
spl0=spl1=0;
qa_i<=qa_end ? (
  qa_a=SRC[9]; qa_m=SRC[10];
  qa_i==6 ? qa_valid*=!qa_a && !qa_m;
  qa_i==7 || qa_i==qa_again ? qa_valid*=qa_a==1;
  qa_i==16 ? qa_valid*=!qa_m;
  qa_i==17 || qa_i==43 ? qa_valid*=qa_m==1;
  qa_i==29 ? qa_valid*=qa_m<1;
  qa_a>0.999999 ? qa_audio+=1;
  qa_m>0.999999 ? qa_midi+=1;
  qa_i==qa_end ? qa_valid*=!qa_a && !qa_m && STATE[0]<0 && STATE[1]<0;
  qa_i+=1;
);
@gfx 570 100
gfx_set(1,1,1); gfx_setfont(1,"Arial",18); gfx_x=12; gfx_y=18;
gfx_printf("HOST   %s    Audio %d / 2   MIDI %d / 2   Timing %d",
  qa_i>qa_end && qa_valid && qa_audio==2 && qa_midi==2 ? "PASS":"CHECK",qa_audio,qa_midi,qa_valid);
'''.replace('HOST',stem).replace('SRC',src).replace('STATE',state)
    blocks.append(trial.block(stem+'-pump.jsfx',code))
trial.muted('Pump',blocks)
