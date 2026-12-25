"""Open Transfer.RPP stopped at 48 kHz. Simulate live slices on the GUI thread.
No real Pantry service, file writes or master send. Each project has private gmem.
"""
import struct
import wave
from probe_project import LocalProject

trial = LocalProject('IRTransfer')
for seconds in (2,8):
    with wave.open(str(trial.folder/f'{seconds}.wav'),'wb') as wav:
        wav.setparams((2,2,48000,0,'NONE',''))
        wav.writeframes(struct.pack('<hh',8192,4096)+bytes(4*(seconds*48000-2))
                        +struct.pack('<hh',-1024,-4096))

code = '''desc:IR list read and Pantry copy
options:maxmem=17825792 gmem=PrivateIRScope
import math.jsfx-inc
import fft.jsfx-inc
import media.jsfx-inc
import pantry.jsfx-inc
import impulse.jsfx-inc
@init
ir_live=1;
@sample
spl0=spl1=0;
@gfx 940 340
qa_case<4 && srate==48000 ? (
  qa_on=qa_case%2; qa_sec=qa_case<2 ? 2 : 8;
  sprintf(#path,"FOLDER/%d.wav",qa_sec);
  !qa_rep ? (ir_frames=0; qa_total=qa_peak=qa_copy=0;);
  gmem[3]=qa_on; gmem[4]=gmem[5]=0;
  gmem[1024]=gmem[1023+qa_sec*96000]=0;
  qa_i=qa_max=qa_send=0;
  while(
    qa_start=time_precise();
    probe.remaining ? (
      qa_at=time_precise(); probe.pf_pantry_ready(#path);
      qa_send+=1000*(time_precise()-qa_at);
      probe.remaining && gmem[5] ? qa_partial+=1;
    );
    !qa_i ? pf_ir_list(0,file_open(#path),0) :
      ir_read ? pf_ir_read_chunk() : pf_ir_advance();
    // The product sends on the last read. Replace slider lookup with a known
    // path and omit sliderchange and all asynchronous Lua/file handling.
    !ir_read && !qa_sent ? (
      qa_sent=1; qa_at=time_precise();
      probe.pf_pantry_ir(pf_ir_raw(),ir_frames,ir_rate,ir_channels,#path,1);
      qa_send=1000*(time_precise()-qa_at);
    );
    qa_max=max(qa_max,1000*(time_precise()-qa_start));
    qa_i+=1;
    (ir_read || ir_work || probe.remaining) && qa_i<100;
  );
  qa_ok+=qa_sent && !ir_failed && pf_ir_length==qa_sec*48000 && ir_channels==2 &&
    (qa_on ? gmem[5]==1 && gmem[1024]==0.25 && gmem[1023+qa_sec*96000]==-0.125 : !gmem[5]);
  probe.pf_pantry_cancel(); qa_sent=0;
  qa_rep ? (
    qa_total+=qa_max; qa_copy+=qa_send; qa_peak=max(qa_peak,qa_max);
  );
  !qa_rep || qa_rep==5 ? (
    sprintf(#line,"%d s      %s     %s        %d             %.3f                 %.3f                 %.3f\\n",
      qa_sec,qa_on?"On ":"Off",qa_rep?"next 5":"first   ",qa_i,
      qa_rep?qa_copy/5:qa_send,qa_rep?qa_total/5:qa_max,qa_rep?qa_peak:qa_max);
    strcat(#log,#line);
  );
  (qa_rep+=1)==6 ? (qa_rep=0; qa_case+=1;);
);
qa_case==4 && !qa_checked ? (
  qa_checked=1; strcpy(#path,"source.wav");
  probe.pf_pantry_ir(pf_ir_raw(),ir_frames,ir_rate,2,#path,1);
  probe.pf_pantry_ready(#path);
  qa_guard+=probe.remaining==ir_frames-32768 && !gmem[5];
  gmem[3]=0;
  qa_guard+=probe.pf_pantry_ready(#path) && !gmem[4] && !probe.remaining;
  gmem[3]=1;
  probe.pf_pantry_ir(pf_ir_raw(),ir_frames,ir_rate,2,#path,1);
  gmem[9]=0;
  qa_guard+=probe.pf_pantry_ready(#path) && !gmem[4] && !gmem[5];
  probe.pf_pantry_ir(pf_ir_raw(),ir_frames,ir_rate,2,#path,1);
  gmem[4]=123;
  qa_guard+=probe.pf_pantry_ready(#path) && gmem[4]==123 && !strcmp(#path,"source.wav");
  qa_base=0;
  loop(6,gmem[qa_base+4]=123; gmem[qa_base+9]=time_precise()+5; qa_base+=1154048;);
  probe.pf_pantry_ir(pf_ir_raw(),ir_frames,ir_rate,2,#path,1);
  qa_guard+=!probe.pantry_ticket && gmem[4]==123;
  gmem[4]=0; gmem[1026]=42;
  probe.pf_pantry_ir(pf_ir_raw(),2,ir_rate,1,#path,0);
  qa_guard+=gmem[5]==1 && gmem[1025]==0.125 && gmem[1026]==42;
  probe.pf_pantry_cancel();
  qa_guard+=!gmem[4] && !gmem[5];
  probe.pf_pantry_ir(pf_ir_raw(),2,ir_rate,1,#path,0);
  gmem[5]=2;
  qa_guard+=probe.pf_pantry_ready(#path) && !strcmp(#path,"Pantry/IR/source.wav");
);
gfx_setfont(1,"Arial",18); gfx_set(1,1,1); gfx_x=gfx_y=12;
gfx_printf("48 kHz only    %d/24    GUI thread, ms    Private transfer buffer, no Lua",qa_ok);
gfx_x=12; gfx_y=50;
gfx_drawstr("IR      Send     Load         Slices        Avg send         Avg longest slice       Worst");
gfx_x=12; gfx_y=88; gfx_drawstr(#log);
gfx_x=12; gfx_y=292; gfx_printf("Early publications %d    Guards %d/8",qa_partial,qa_guard);
'''.replace('PrivateIRScope','PFProbe'+trial.folder.name.split('-')[-1]).replace('FOLDER',str(trial.folder))
trial.muted('Transfer',[trial.block('transfer.jsfx',code)],rate=48000)
