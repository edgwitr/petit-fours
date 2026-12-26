"""Open each muted project, leave the FX visible until Done. Inspect Edit >
Undo History after closing the FX window. Slider 1 selects the workload.
Use --scope /path/to/saved/UndoMediaLoad.RPP for edit scope tests.
"""
from probe_project import LocalProject, fx_block
from pathlib import Path
import sys

fx = Path(__file__).resolve().parents[1]/'Effects'
probe = 'undo-media-check.jsfx'
title = 'desc:Rocky Road Undo QA'
control = 'undo-control-check.jsfx'
control_title = 'desc:Undo control QA'
src = title+'\n'+(fx/'rocky-road.jsfx').read_text().split('\n',1)[1]
src = src.split('@gfx ')[0].replace('tir_file();','''qa_start=time_precise();
tir_file();
file_avail(0)<0 ? (qa_writes+=1; qa_ms=1000*(time_precise()-qa_start););''')
src += '''@gfx 680 180
function qa_noise(id) local(t,i) (
  t=tir_tape(id); t[0]=tir_limit(); t[1]=48000; tir_channels(id)[0]=2;
  i=2; loop(2*tir_limit(), t[i]=floor(rand(65536))/32768-1; i+=1;);
);
ui_begin(680,180,"UNDO QA","ROCKY ROAD",1,0.75,0.55,0.6,0.2,0.1);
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
qa_frame>=48 && (qa_frame-48)%48==0 && qa_frame<=144 && slider1==-11 ? (
  slider5+=1; sliderchange(slider5); slider_automate(slider5,1);
);
ui_caption(18,74,qa_frame>=(slider1==-12 ? 270 : slider1==-11 ? 180 : 110) ? "Done" : "Measuring");
ui_ink(); gfx_setfont(1,"Arial",16); gfx_x=16; gfx_y=103;
gfx_printf("Zones %d    Pan %d    Writes %d    Last tir_file %.2f ms    Macro %d   Tape 2 %.6f",model[1],tir_mix(model,1)[1],qa_writes,qa_ms,slider5,tir_tape(3)[2]);
'''
trial = LocalProject('UndoMedia')
folder = trial.folder

trial.effect(probe,src)
if '--scope' in sys.argv:
    # Reuse an identical saved PCM payload in each project. Only the active
    # editor changes. Close its window once before reading Undo History.
    source = Path(sys.argv[-1]).read_text()
    state = source[source.index('      <JS_SER'):].split('\n      >',1)[0]+'\n      >\n'
    trial.effect(control,control_title+'''
@serialize
file_var(0,edits);
@sample
spl0=spl1=0;
@gfx 420 100
qa_frame+=1;
qa_frame>=48 && (qa_frame-48)%48==0 && qa_frame<=144 ? (
  edits+=1; sliderchange(-1);
);
gfx_set(1,1,1); gfx_setfont(1,"Arial",17); gfx_x=gfx_y=12;
gfx_printf("%s  Edits %d",qa_frame>=180 ? "Done" : "Measuring",edits);
''')
    def track(slots,show):
        return f'  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW {show}\n      LASTSEL {max(0,show-1)}\n'+slots+'    >\n  >\n'
    large = fx_block(probe,-15,state)
    small = fx_block(control,-15,'')
    for label,tracks in [('Base',track(large,1)),('Macro',track(fx_block(probe,-11,state),1)),
                         ('Chain',track(large+small,2)),('Other',track(large,0)+track(small,1))]:
        project = folder/f'UndoMedia{label}.RPP'
        project.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n'+tracks+'>\n')
        print(project)
    sys.exit()

for i,label in enumerate(('Load','Pan','Swap','Slow')):
    trial.muted('UndoMedia'+label,[fx_block(probe,-15+i,'')])
