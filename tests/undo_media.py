"""Open each muted project, leave the FX visible until Done. Inspect Edit >
Undo History after closing the FX window. Close all four before --clean. Slider 1 selects the workload.
"""
from pathlib import Path
import sys
import tempfile

fx = Path(__file__).resolve().parents[1]/'Effects'
probe = fx/'undo-media-check.jsfx'
title = 'desc:Tiramisu Undo QA'
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(title+'\n'):
        probe.unlink()
    sys.exit()

src = title+'\n'+(fx/'tiramisu.jsfx').read_text().split('\n',1)[1]
src = src.split('@gfx ')[0].replace('tir_file();','''qa_start=time_precise();
tir_file();
file_avail(0)<0 ? (qa_writes+=1; qa_ms=1000*(time_precise()-qa_start););''')
src += '''@gfx 680 180
function qa_noise(id) local(t,i) (
  t=tir_tape(id); t[0]=tir_limit(); t[1]=48000; tir_channels(id)[0]=2;
  i=2; loop(2*tir_limit(), t[i]=floor(rand(65536))/32768-1; i+=1;);
);
ui_begin(680,180,"UNDO QA","TIRAMISU",1,0.75,0.55,0.6,0.2,0.1,4);
qa_frame+=1;
qa_frame==8 && model[1]!=7 ? (
  tir_factory(model,1); model[1]=7; qa_i=1;
  loop(7,
    qa_noise(qa_i+1); tir_meta(model,qa_i)[0]=qa_i;
    pf_zone_set(tir_row(model,qa_i),qa_i+1,16*qa_i-16,16*qa_i-1,1,127,60,0,0);
    qa_i+=1;
  );
  rebind=1; revision+=1; ui_changed();
);
qa_frame>=24 && qa_frame<=72 && (qa_frame-24)%12==0 && slider1>=-14 && slider1<=-13 ? (
  tir_mix(model,1)[1]+=1; revision+=1; ui_changed();
);
qa_frame==90 && slider1==-13 ? (
  qa_noise(3); rebind=1; revision+=1; ui_changed();
);
qa_frame>=48 && (qa_frame-48)%48==0 && qa_frame<=240 && slider1==-12 ? (
  tir_mix(model,1)[1]+=1; revision+=1; ui_changed();
);
ui_caption(18,74,qa_frame>=(slider1==-12 ? 270 : 110) ? "Done" : "Measuring");
ui_ink(); gfx_setfont(1,"Arial",16); gfx_x=16; gfx_y=103;
gfx_printf("Zones %d    Pan %d    Writes %d    Last tir_file %.2f ms    Tape 2 %.6f",model[1],tir_mix(model,1)[1],qa_writes,qa_ms,tir_tape(3)[2]);
'''
folder = Path(tempfile.mkdtemp(prefix='UndoMedia-'))

with probe.open('x') as f:
    f.write(src)
for i,label in enumerate(('Load','Pan','Swap','Slow')):
    project = folder/f'UndoMedia{label}.RPP'
    project.write_text(f'''<REAPER_PROJECT 0.1 "7.35" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{probe.name}" ""
        {-15+i}
      >
      WAK 0 0
    >
  >
>
''')
    print(project)
