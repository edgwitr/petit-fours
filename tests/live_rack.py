"""Play Live from zero at 48 kHz. Inspect the meter during each phase.
Use project-local copies and discard the project after the run.
"""
import struct
import sys
import wave

from native_source import fx
from probe_project import LocalProject

trial = LocalProject('LiveRack')
frames = 384000 if '--long' in sys.argv else 96000
ir = trial.folder/'impulse.wav'
with wave.open(str(ir),'wb') as out:
    out.setparams((2,2,48000,0,'NONE',''))
    # Opposite taps near the end keep both channels and the last partition.
    out.writeframes(struct.pack('<hh',16000,12000)+bytes(4*(frames-2))+struct.pack('<hh',-3000,4500))

host = (fx/'charlotte.jsfx').read_text().split('@gfx')[0]
reselect='--reselect' in sys.argv
if reselect:
    host=host.replace('gmem=PetitFoursTheme','gmem=PFProbe'+trial.folder.name.split('-')[-1])
    assert 'gmem=PFProbe' in host
init, body = host.split('@block')
block, sample = body.split('@sample')
block=block.replace('pf_ir_list(slider15,file_open(slider15),15);',
    f'(qa_read=time_precise(); pf_ir_list(slider15,file_open("{ir}"),{15 if reselect else 0}); qa_switch ? qa_ir_ms=(time_precise()-qa_read)*1000;);')
init = init.split('@serialize')[0]
code = 'desc:Charlotte playback check\n'+init.split('\n',1)[1]+'''
pf_box_patch(patch,4);
pf_stack_add(lane,1); pf_stack_add(lane,3);
pf_groups_init(groups);
qa_stats=pf_reserve(64);
memset(qa_stats,0,64);
qa_pass=qa_pick=0;
qa_loaded=qa_pos=qa_started=qa_bad=qa_gaps=qa_silent=qa_runmax=0;
qa_pending=qa_count=qa_worst=qa_over=qa_ir_ms=0;
qa_setup=qa_switch=qa_change=qa_slots=qa_l=qa_r=0;
@block
qa_run=play_state&1;
qa_run ? (
  qa_phase=play_position<30 ? 0 : play_position<90 ? 1 : 2;
  qa_row=qa_stats+16*qa_phase;
  qa_switch=qa_phase && !qa_loaded;
  qa_switch ? (
    qa_start=time_precise();
    pf_ir_read_list(); qa_pending=1;
    qa_j=0;
    loop(24,
      qa_kind=qa_j==0 ? 46 : qa_j==1 ? 55 : qa_j==2 ? 47 : 13;
      pf_lane_add(patch,pf_box_lane(patch,floor(qa_j/6)),qa_kind);
      qa_id=qa_j+1;
      qa_slots+=pf_box_row(patch,qa_id)[0]==qa_kind;
      qa_kind==46 ? pf_box_field(patch,qa_id,3)[0]=0.6;
      qa_kind==47 ? pf_box_field(patch,qa_id,0)[0]=1;
      qa_kind==13 ? pf_box_extra(patch,qa_id)[0]=5;
      qa_j+=1;
    );
    reset_state=qa_loaded=1;
    qa_setup=(time_precise()-qa_start)*1000;
  );
  QA_RESELECT && qa_pass<2 && play_position>=40+10*qa_pass ? (
    qa_pick=qa_stats+48+8*qa_pass;
    gmem[3]=qa_pass; qa_pass+=1; pf_ir_read_list();
  );
  qa_started && abs(play_position-qa_expect)>2/srate ? qa_gaps+=1;
  qa_expect=play_position+samplesblock/srate;
  qa_started=1;
  qa_n=samplesblock; qa_t=time_precise();
);
'''+block+'''
@sample
'''+sample+'''
qa_run ? (
  qa_switch && qa_n==samplesblock ? qa_first=(time_precise()-qa_t)*1000;
  qa_y=max(abs(spl0),abs(spl1));
  !(abs(spl0)<=1 && abs(spl1)<=1) ? qa_bad+=1;
  qa_silent=play_position>=2 && qa_phase<2 && qa_y<0.0000001 ? qa_silent+1 : 0;
  qa_runmax=max(qa_runmax,qa_silent);
  qa_delta=max(abs(spl0-qa_l),abs(spl1-qa_r));
  qa_l=spl0; qa_r=spl1;
  qa_row[0]+=1; qa_row[1]+=spl0*spl0+spl1*spl1;
  qa_row[2]=max(qa_row[2],qa_y);
  qa_row[3]=max(qa_row[3],qa_delta);
  qa_row[4]+=qa_delta>0.25;
  qa_row[5]=max(qa_row[5],abs(spl2));
  qa_block_peak=max(qa_block_peak,qa_y);
  qa_pos+=1;
  (qa_n-=1)==0 ? (
    qa_time=(time_precise()-qa_t)*1000;
    qa_pick ? (
      qa_pick[0]+=1; qa_pick[1]=max(qa_pick[1],qa_time);
      qa_pick[2]+=qa_time>1000*samplesblock/srate;
      !ir_read && !ir_work && pf_ir_length && !listing.remaining && !fx_state[5341] && !fx_state[5342] ? (
        qa_pick[3]=qa_pass==1 ? !gmem[5] : gmem[5]==1 && gmem[6]==ir_frames &&
          gmem[1024]==16000/32768 && gmem[1023+2*ir_frames]==4500/32768;
        qa_pick=0;
      );
    );
    qa_pending ? (
      qa_elapsed=qa_time+qa_switch*qa_setup;
      qa_worst=max(qa_worst,qa_elapsed); qa_over+=qa_elapsed>1000*samplesblock/srate;
      qa_count+=1;
      !ir_read && !ir_work && pf_ir_length && !fx_state[5341] && !fx_state[5342] ? qa_pending=0;
    );
    qa_switch ? qa_change=qa_setup+qa_time : (
      qa_time>qa_row[7] ? qa_row[12]=play_position;
      qa_row[6]+=qa_time;
      qa_row[7]=max(qa_row[7],qa_time);
      qa_row[8]+=qa_time>1000*samplesblock/srate;
      qa_row[10]+=1;
    );
    qa_j=qa_active=0;
    loop(voices,qa_active+=(qa_j*stride)[0]!=0; qa_j+=1;);
    qa_row[9]=max(qa_row[9],qa_active);
    qa_row[11]=qa_block_peak; qa_block_peak=0;
  );
);
spl0=spl1=0;
@gfx 980 370
gfx_setfont(1,"Arial",17); gfx_set(1,1,1);
gfx_x=12; gfx_y=12;
gfx_printf("%d Hz / %d    %.2f s   IR %d x %d   Setup %.2f ms   Invalid %d   Gaps %d",srate,samplesblock,qa_pos/srate,pf_ir_length,ir_file.channels,qa_setup,qa_bad,qa_gaps);
gfx_x=12; gfx_y=45;
gfx_drawstr("Phase        Voices     RMS       Peak       Step       >.25      Key       Avg ms    Max ms    Late     Blocks     Max at (s)");
qa_i=0;
loop(3,
  qa_a=qa_stats+16*qa_i;
  gfx_x=12; gfx_y=78+qa_i*34;
  gfx_printf("%s",qa_i==0 ? "Synth" : qa_i==1 ? "24 FX" : "Tail");
  gfx_x=118;
  gfx_printf("%d        %.5f    %.5f    %.5f     %d        %.3f      %.3f       %.3f       %d        %d         %.3f",
    qa_a[9],sqrt(qa_a[1]/max(2,2*qa_a[0])),qa_a[2],qa_a[3],qa_a[4],qa_a[5],
    qa_a[6]/max(1,qa_a[10]),qa_a[7],qa_a[8],qa_a[10],qa_a[12]);
  qa_i+=1;
);
gfx_x=12; gfx_y=192;
gfx_printf("0-30 s synth   /   30-90 s rack   /   90-120 s release       End peak %.8f      Slots %d",qa_stats[43],qa_slots);
gfx_x=12; gfx_y=222;
gfx_printf("Switch incl. setup %.3f ms    Budget %.3f ms    Longest silent run (2-90 s) %d samples",qa_change,1000*samplesblock/srate,qa_runmax);
gfx_x=12; gfx_y=256;
gfx_printf("First read %.3f ms    Patch %.3f ms    Other + first sample %.3f ms    Remaining %.3f ms",
  qa_ir_ms,qa_setup,qa_first-qa_ir_ms,qa_change-qa_setup-qa_first);
gfx_x=12; gfx_y=289;
gfx_printf("Through fade   %d blocks    %.2f ms    Worst %.3f ms    Late %d    Pending %d",
  qa_count,1000*qa_count*samplesblock/srate,qa_worst,qa_over,qa_pending);
QA_RESELECT ? (
  gfx_x=12; gfx_y=328; qa_i=0; loop(2,
    qa_a=qa_stats+48+8*qa_i;
    gfx_printf("Copy %s   %d blocks   Worst %.3f ms   Late %d   OK %d       ",qa_i?"On":"Off",qa_a[0],qa_a[1],qa_a[2],qa_a[3]);
    qa_i+=1;
  );
);
'''
code=code.replace('QA_RESELECT',str(int(reselect)))
# Independent test signal into the real 3/4 pins, silent after note-off.
key = '''desc:External key probe
in_pin:L
in_pin:R
out_pin:L
out_pin:R
out_pin:Key L
out_pin:Key R
@block
n=play_position*srate;
@sample
spl0=spl1=0;
spl2=spl3=n<90*srate ? 0.2*sin(2*$pi*375*n/srate) : 0;
n+=1;
'''
blocks = [trial.block('key.jsfx',key),trial.block('live.jsfx',code)]
if reselect:
    # Supply a known file instead of a host-specific Data menu.
    inc=trial.effects/'impulse.jsfx-inc'
    inc.write_text(inc.read_text().replace('strcpy_fromslider(#ir_link,ir_selector);',f'strcpy(#ir_link,"{ir}");'))
# Simultaneous voice allocation test. No monitoring or master send.
events=''.join(f'        E {0 if i else 1920} 90 {48+i:02x} 40\n' for i in range(8))
items='''    <ITEM
      POSITION 0
      LENGTH 120
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
'''+events+'''        E 170880 b0 7b 00
        E 57600 b0 7b 00
      >
    >
'''
trial.muted('Live',blocks,items=items,rate=48000)
path=trial.folder/'Live.RPP'
path.write_text(path.read_text().replace('    MAINSEND','    NCHAN 4\n    MAINSEND')
                .replace('SHOW 1','SHOW 2').replace('LASTSEL 0','LASTSEL 1'))
