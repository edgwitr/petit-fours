"""Open the muted project, select each FX until Done, close, then --clean.
Time production DSP on the graphics thread, never stall the audio callback.
"""
from native_source import fx
from pathlib import Path
import re
import sys
import tempfile

rack = '''
pf_box_patch(patch,4);
qa_case==1 ? pf_box_mod(patch,5,1);
qa_case==2 ? (
  qa_j=0; loop(24,pf_lane_add(patch,pf_box_lane(patch,floor(qa_j/6)),1); qa_j+=1;);
);
reset_state=1;
'''
pastry = '''
!qa_case ? (
  pastry_empty(model); slider3=1; pastry_transport(1);
) : qa_case==1 ? (
  loop(12,pastry_add(1););
) : model[1]=12;
'''
def bench(name, body):
    init, tail = body.split('@block')
    block, sample = tail.split('@sample')
    block = block.replace('pf_midi_block();','').replace('play_state&1','1')
    sample = re.sub(r'\bspl([01])\b',r'qa_s\1',sample)
    setup = pastry if name=='patisserie' else rack
    size = 'state+pf_box_cells()' if name=='assort' else 'pf_next_cell'
    labels = ['Empty','12 loose','Reconnect'] if name=='patisserie' else ['Empty','F only','24 Sift']
    return init, f'''
!qa_done ? (
  !qa_pass ? ({setup});
  qa_start=time_precise();
  loop(16,
    {block}
    loop(256,
      qa_s0=0.1; qa_s1=-0.1;
      {sample}
      qa_sum+=abs(qa_s0);
    );
  );
  qa_elapsed=(time_precise()-qa_start)*1000000/16;
  qa_pass ? qa_times[qa_case]+=qa_elapsed/8;
  (qa_pass+=1)==9 ? (
    qa_case+=1; qa_pass=0;
    qa_done=qa_case==3;
  );
);
gfx_x=12; gfx_y=48; gfx_printf("Reserved low cells %d   sum %.5f",{size},qa_sum);
''' + ''.join(f'gfx_x=12; gfx_y={84+34*i}; gfx_printf("{label} / 256    %.2f us",qa_times[{i}]);\n' for i,label in enumerate(labels))

blocks=[]
for name in ('assort','charlotte','patisserie'):
    probe=fx/(name+'-load-check.jsfx')
    title='desc:Load QA '+name+'\n'
    if '--clean' in sys.argv:
        if probe.exists() and probe.read_text().startswith(title): probe.unlink()
        continue
    body=(fx/(name+'.jsfx')).read_text().split('\n',1)[1].split('@gfx')[0]
    init,run=bench(name,body)
    init=init.split('@serialize')[0]
    with probe.open('x') as out:
        out.write(title+init+'''
qa_times=8300000; memset(qa_times,0,3);
@sample
spl0=spl1=0;
@gfx 650 204
gfx_setfont(1,"Arial",18); gfx_set(1,1,1);
'''+run+'''
gfx_x=12; gfx_y=12; gfx_printf("%s   %d Hz",qa_done ? "Done" : "Running",srate);
''')
    blocks.append(f'      BYPASS 0 0 0\n      <JS "petit-fours/{probe.name}" ""\n        -\n      >\n      WAK 0 0\n')
if blocks:
    path=Path(tempfile.mkdtemp(prefix='Load-'))/'LoadQA.RPP'
    path.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW 1\n'+''.join(blocks)+'    >\n  >\n>\n')
    print(path)
