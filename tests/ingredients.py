"""Open the muted RPP in REAPER. Check both panels, save, reopen."""
from probe_project import LocalProject
from native_source import fx

trial = LocalProject('Ingredients')
blocks = []
for host in ('confiserie','patisserie'):
    title = 'desc:Ingredients QA '+host
    source = (fx/(host+'.jsfx')).read_text()
    source = title+'\n'+source.split('\n',1)[1]
    head,tail = source.split('@block')
    panel = tail[tail.index('@gfx'):]
    setup,add,play,restore = ('''
qa_loaded=pf_stack_count(lane)==3 && pf_stack_valid(lane);
qa_i=0; loop(3,qa_loaded &= pf_stack_row(lane,1+qa_i)[0]==8+qa_i; qa_i+=1;);
qa_loaded &= pf_stack_row(lane,1)[6]==8 && pf_stack_row(lane,2)[6]==4;
''','''
memset(lane,0,pf_stack_size()); confiserie_add(8+qa_j);
pf_stack_row(lane,1)[6]=qa_code;
qa_n=pf_stack_compile(lane,lane_plan,lane_states,lane_src+1,lane_watch);
qa_count=pf_osc_compile(osc_links,lane_plan,qa_n,osc_plan);
''','''
pf_osc_render(osc_plan,qa_count,0,qa_case+1,pf_note_step(60,base_hz),table_base,smooth);
qa_gen.pf_stack_render(lane_plan,qa_n,0,qa_case+1,pf_note_step(60,base_hz),smooth);
qa_v=qa_gen.left;
''','''
memset(lane,0,pf_stack_size()); confiserie_add(8); confiserie_add(9); confiserie_add(10);
pf_stack_row(lane,1)[6]=8; pf_stack_row(lane,2)[6]=4; gen_sel=0;
''') if host=='confiserie' else ('''
qa_loaded=pastry_count(model)==3 && pastry_valid(model);
qa_i=0; loop(3,qa_loaded &= pastry_kind(model,1+qa_i)==19+qa_i; qa_i+=1;);
qa_loaded &= pastry_row(model,1)[9]==8 && pastry_row(model,2)[9]==4;
''','''
pastry_empty(model); qa_id=pastry_add(19+qa_j);
pastry_row(model,1)[9]=qa_code;
pastry_wire(model,pastry_bowl(),qa_id,qa_id);
rebuild=1; pastry_plan(0); memset(0,0,voices*stride); pf_midi_event(144,60,127);
''','''
qa_v=pastry_tick();
''','''
pastry_empty(model); selected=pastry_add(19); pastry_add(20); pastry_add(21);
pastry_row(model,1)[9]=8; pastry_row(model,2)[9]=4;
pastry_wire(model,pastry_bowl(),1,1); rebuild=1; pastry_plan(0);
''')
    code = head+'@sample\nspl0=spl1=0;\n'+panel+'''
!qa_done ? (
  qa_done=1;
  '''+setup+'''
  qa_stereo=pf_clip(5);
  qa_stereo[0]=0; qa_stereo[1]=1; qa_stereo[2]=0; qa_stereo[3]=1;
  qa_mono=pf_grain_tick(qa_stereo+4,qa_stereo,2,0,2,1,1,2);
  qa_sums=pf_reserve(9); qa_case=0;
  loop(19,
    qa_j=floor(qa_case/9); qa_code=qa_case%9;
    '''+add+'''
    qa_sum=qa_peak=0;
    loop(4096,
      '''+play+'''
      qa_sum+=abs(qa_v);
      qa_peak=max(qa_peak,abs(qa_v));
    );
    qa_unique=1; qa_i=0; loop(qa_code,
      abs(qa_sum-qa_sums[qa_i])<0.00001 ? qa_unique=0; qa_i+=1;
    );
    qa_sums[qa_code]=qa_sum;
    qa_unique && qa_peak>0.0001 && qa_peak<3 && (qa_j!=2 || abs(qa_mono-0.5)<0.000001) ? qa_pass+=1;
    qa_code==0 ? (sprintf(#one," %.5f",qa_peak); strcat(#peaks,#one););
    qa_case+=1;
  );
  '''+restore+'''
  sliderchange(-1);
);
gfx_set(0,0,0); gfx_rect(0,0,430,42); gfx_set(1,1,1);
gfx_setfont(1,"Arial",16); gfx_x=8; gfx_y=10;
gfx_printf("%s  %d/19   Sugar, Filo, Rice:%s",qa_loaded?"Reload":"New",qa_pass,#peaks);
'''
    blocks.append(trial.block(host+'-ingredients-check.jsfx', code))
trial.muted('Ingredients', blocks)
