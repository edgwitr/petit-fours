"""Open the muted project, select each FX until Done.
Time production DSP on the graphics thread, never stall the audio callback.
"""
from native_source import fx
import re
from probe_project import LocalProject

rack = '''
pf_box_patch(patch,4);
qa_case==1 ? pf_box_mod(patch,5,1);
qa_case>=2 ? (
  qa_j=0; loop(24,pf_lane_add(patch,pf_box_lane(patch,floor(qa_j/6)),qa_case==2 ? 1 : 46); qa_j+=1;);
);
reset_state=1;
'''
# Eight held notes through 8 saws, then 8 more with a filter between them.
layers = '''
pf_midi_event(176,120,0); memset(lane,0,pf_stack_size());
loop(8*qa_case,pf_stack_add(lane,1); qa_case==2 && pf_stack_count(lane)<16 ? pf_stack_add(lane,3););
pf_groups_init(groups); lane_reset=1;
qa_j=0; loop(8,pf_midi_event(144,48+qa_j,100); qa_j+=1;);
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
    setup = {'patisserie':pastry,'confiserie':layers}.get(name,rack)
    size = 'state+pf_box_cells()' if name=='glacerie' else 'pf_next_cell'
    labels = {'patisserie':['Empty','12 loose','Reconnect'],'confiserie':['Empty','8 saws','16 filtered saws']}.get(name,
        ['Empty','F only','24 Chiffon Cake','24 Conversation Tart'])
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
    qa_done=qa_case=={len(labels)};
  );
);
gfx_x=12; gfx_y=48; gfx_printf("Reserved low cells %d   sum %.5f",{size},qa_sum);
''' + ''.join(f'gfx_x=12; gfx_y={84+34*i}; gfx_printf("{label} / 256    %.2f us",qa_times[{i}]);\n' for i,label in enumerate(labels))

trial = LocalProject('LoadQA')
blocks = []
for name in ('glacerie','confiserie','patisserie'):
    title='desc:Load QA '+name+'\n'
    body=(fx/(name+'.jsfx')).read_text().split('\n',1)[1].split('@gfx')[0]
    init,run=bench(name,body)
    init=init.split('@serialize')[0]
    code = (title+init+'''
qa_times=8300000; memset(qa_times,0,4);
@sample
spl0=spl1=0;
@gfx 650 230
gfx_setfont(1,"Arial",18); gfx_set(1,1,1);
'''+run+'''
gfx_x=12; gfx_y=12; gfx_printf("%s   %d Hz",qa_done ? "Done" : "Running",srate);
''')
    blocks.append(trial.block(name+'-load-check.jsfx', code))
trial.muted('LoadQA', blocks, show=True)
