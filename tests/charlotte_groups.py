"""Open printed project, inspect results, save, reopen and inspect again, then --clean."""
from pathlib import Path
import sys
import tempfile
from native_source import fx,host_sections

probe=fx/'charlotte-groups-check.jsfx'
header='desc:Charlotte Group QA'
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(header):
        probe.unlink()
    sys.exit()

source=host_sections(fx/'charlotte.jsfx')
head,body=source.split('@block')
block,body=body.split('@sample')
sample,ui=body.split('@gfx 1330 830')
head=header+'\n'+head.split('\n',1)[1]
# Run the actual block and sample paths deterministically, with no live MIDI.
test=r'''
@sample
spl0=spl1=0;
@gfx 1330 830
function expect(ok,msg) (
  qa_total+=1;
  ok ? qa_pass+=1 : (strcat(#qa_error," "); strcat(#qa_error,msg););
);
!qa_done ? (
  qa_done=1;
  !lane[0] ? (
    charlotte_add(7); charlotte_add(3); charlotte_insert(5,1);
    pf_group_params(groups,0)[6]=1; pf_group_params(groups,1)[3]=1150;
    slider2=1; slider3=145; slider4=0; slider5=60;
  );
  qa_a=pf_group_params(groups,0); qa_b=pf_group_params(groups,1);
  expect(pf_groups_valid(groups,lane) && groups[3]==1 && qa_b[3]==1150,"restore");
  qa_a[5]=-100; qa_b[5]=100;
  BLOCK
  expect(group_n==2 && group_runs[1]==2 && group_runs[11]==1 && group_runs[9]==1 && !group_runs[19],"split");
  pf_midi_event(144,60,115); pf_midi_event(144,67,98);
  qa_phase=0; loop(3,
    qa_l=qa_r=0;
    loop(floor(srate*0.10),
      SAMPLE
      qa_l+=abs(spl0); qa_r+=abs(spl1);
    );
    !qa_phase ? (
      expect(qa_l>0.01 && qa_r>0.01 && 0[0] && 0[32],"chord");
      pf_midi_event(176,64,127); pf_midi_event(128,60,0); pf_midi_event(128,67,0);
    ) : qa_phase==1 ? (
      expect(0[0]!=4 && !0[11] && qa_r>0.01,"held");
      pf_midi_event(176,64,0);
    ) : expect(0[0]==4 && qa_r>0.01,"release");
    qa_phase+=1;
  );
  // Duo routes A direct and B through stereo Mousse. Test voices before its tail.
  qa_l=qa_r=0;
  loop(256,
    SAMPLE
    qa_l+=abs(bypass_l); qa_r+=abs(sum_r);
  );
  expect(!qa_l && qa_r>0.001 && !group_states[0] && group_states[24]==4,"separate");
  loop(ceil(2*srate), SAMPLE );
  expect(!0[0] && !0[32] && !spl0 && !spl1,"retire");
  qa_i=0; loop(9,pf_midi_event(144,50+qa_i,100); qa_i+=1;);
  loop(40, SAMPLE );
  expect(0[1]==58 && group_states[26]==0[3],"steal");
  pf_midi_event(176,120,0);
  loop(1, SAMPLE );
  expect(!bypass_l && !bypass_r && !sum_l && !sum_r && !display_age,"silence");
  qa_a[5]=-22; qa_b[5]=20;
  gen_sel=2; sliderchange(-1);
);
'''
with probe.open('x') as out:
    out.write(head+test.replace('BLOCK',block.replace('pf_midi_block();','')).replace('SAMPLE',sample)+ui+'''
ui_ink(); sprintf(#qa_report,"Group QA %d/%d %s",qa_pass,qa_total,#qa_error);
ui_text(512,813,#qa_report,3,1);
''')
song='''<REAPER_PROJECT 0.1 "7.86" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/charlotte.jsfx" ""
        -
      >
      WAK 0 0
    >
  >
>
'''
project=Path(tempfile.mkdtemp())/'GroupQA.RPP'
project.write_text(song.replace('MAINSEND 1','MAINSEND 0').replace('petit-fours/charlotte.jsfx','petit-fours/'+probe.name))
print(project)
