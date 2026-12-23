"""Open printed RPP, inspect both QA headers, save/reload, close and --clean."""
from native_source import fx,host_sections
import sys,tempfile,struct,wave
from pathlib import Path
folder=None if '--clean' in sys.argv else Path(tempfile.mkdtemp(prefix='Slice-'))
if folder:
    with wave.open(str(folder/'stereo.wav'),'wb') as wav:
        wav.setparams((2,2,48000,0,'NONE',''))
        wav.writeframes(struct.pack('<hh',16384,-8192)*256)
names=[]
for name in ('patisserie','charlotte'):
    path=fx/(name+'-slice-check.jsfx')
    header='desc:Slice QA '+name
    if not folder:
        if path.exists() and path.read_text().startswith(header):
            path.unlink()
        continue
    names.append(path.name)
    src=host_sections(fx/(name+'.jsfx'))
    src=header+'\n'+src.split('\n',1)[1].replace('gmem=PetitFoursTheme','gmem=RackQA')
    head,tail=src.split('@block')
    size,panel=tail.split('@gfx ')[1].split('\n',1)
    src=head+'@sample\nspl0=spl1=0;\n@gfx '+size+'\n'+panel+'''
function verify(ok,msg) (
  total+=1; ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,msg););
);
pf_clip_commit();
!checked ? (
  checked=1; tape=pf_clip(1); loaded=tape[0]!=0;
  verify(pf_next_cell<8000000 && pf_clip(5)+4+2*pf_clip_limit()<=10485760,"bounds");
  !loaded ? (
    pf_clip_stage(OWNER,"FOLDER/stereo.wav"); pf_clip_commit();
    pf_clip_stage(2,"FOLDER/stereo.wav"); pf_clip_commit();
    verify(pf_clip_refs()[2]==1 && pf_clip_refs()[OWNER]==1,"shared");
    pf_clip_drop(2); verify(pf_clip_refs()[OWNER]==1,"isolated");
  );
  verify(tape[0]==256 && tape[1]==48000 && tape[2]==2 && tape[4]==0.5 && tape[5]==-0.25,"pcm");
'''
    if name=='patisserie':
        src+='''
  !loaded ? (
    pastry_reset(); pastry_add(18); pastry_wire(model,1,3,midi_pitch); pastry_wire(model,pastry_bowl(),1,1); pf_clip_refs()[1]=1; qa=pastry_row(model,1); pastry_plan(0);
    pf_midi_event(144,72,127);
    loop(48,qa_peak=max(qa_peak,abs(pastry_tick())););
    verify(qa_peak>0.00001 && abs(states[4]-96*48000/srate)<0.01,"octave");
    pf_midi_event(176,120,0);
    qa[8]=0; qa[7]=1;
    pastry_wire(model,1,3,0); pastry_wire(model,1,2,midi_velocity);
  );
  qa=pastry_row(model,1); selected=1; rebuild=1; pastry_plan(0);
  verify(pastry_valid(model) && patch_ok && qa[0]==18 && pf_clip_refs()[1]==1 && qa[7]==1,"patch");
  pf_midi_event(144,40,127); loop(300,pastry_tick(););
  verify(states[0]==256 && abs(states[4]-(600*48000/srate)%256)<1.01 && signals[1]==0.125,"speed");
  pf_midi_event(176,120,0); qa[1]=0; pastry_plan(0);
  pf_midi_event(144,60,127); pastry_tick(); verify(!states[0],"unplug");
  qa[1]=midi_gate; pf_midi_event(176,120,0);
'''
    else:
        src+='''
  !loaded ? (
    memset(lane,0,pf_stack_size()); charlotte_add(7);
    qa=pf_stack_row(lane,1); qa[4]=1;
  );
  qa=pf_stack_row(lane,1);
  verify(pf_stack_valid(lane) && qa[0]==7 && pf_clip_refs()[1]==1 && qa[4]==1,"lane");
  qa_n=pf_stack_compile(lane,lane_plan,lane_states,fx_src+1,lane_watch);
  loop(300,qa_gen.pf_stack_render(lane_plan,qa_n,0,1,pf_note_step(60,base_hz),smooth););
  verify(qa_gen.left==0.375 && qa_gen.right==-0.1875,"stereo");
  qa_gen.pf_stack_render(lane_plan,qa_n,1,2,pf_note_step(72,base_hz),smooth);
  verify(abs(lane_plan[7][<? printf("%d",voice_cells+4); ?>]-2*48000/srate)<0.0001,"pitch");
  pf_clip_drop(1); qa_n=pf_stack_compile(lane,lane_plan,lane_states,fx_src+1,lane_watch);
  qa_gen.pf_stack_render(lane_plan,qa_n,0,3,pf_note_step(60,base_hz),smooth);
  verify(lane_plan[7][0]==57600,"cup"); pf_clip_refs()[1]=1;
'''
    src+='''
  qa_b=pf_clip(5); pf_clip_start(qa_b,OWNER,3,0,0.25,0.75);
  verify(qa_b[0]==128 && qa_b[4]==127 && qa_b[5]<0,"reverse");
  qa_out.pf_clip_tick(qa_b,128*srate/48000,3,0); verify(qa_b[4]==127,"loop");
  pf_clip_start(qa_b,OWNER,0,0.4,0,1); verify(qa_b[4]==102,"start");
  qa_out.pf_clip_tick(qa_b,1,4,0.8); verify(qa_b[4]==204,"scrub");
  qa_out.pf_clip_tick(qa_b,1,4,0.2); verify(qa_b[4]==51,"back");
  tape[3]+=1;
  verify(!qa_out.pf_clip_tick(qa_b,1,0,0) && !qa_b[0],"stale");
  !loaded ? (
    wave[0]=1; qa_i=0;
    loop(64,wave[1+qa_i]=sin(2*$pi*qa_i/64); qa_i+=1;);
    sliderchange(-1);
  );
  verify(wave[0]==1 && wave[17]==1 && wave[49]==-1 && drawing+68<=10485760,"wave");

);
gfx_set(0,0,0); gfx_rect(0,0,gfx_w,48);
gfx_set(1,1,1); gfx_x=gfx_y=10; gfx_setfont(2);
gfx_printf("Slice %s %d/%d  %s",loaded?"reload":"new",passed,total,#errors);
'''
    with path.open('x') as f:
        f.write(src.replace('FOLDER',str(folder)).replace('OWNER','1'))
if folder:
    project=folder/'SliceQA.RPP'
    project.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW 1\n      LASTSEL 0\n'+
        ''.join('      BYPASS 0 0 0\n      <JS "petit-fours/'+name+'" ""\n        -\n      >\n      WAK 0 0\n' for name in names+['patisserie.jsfx','charlotte.jsfx'])+'    >\n  >\n>\n')
    print(project)
