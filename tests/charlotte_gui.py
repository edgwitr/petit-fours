"""Build a temporary REAPER fixture. Replay logical input at the JSFX
boundary only, then monitor real mouse input and display what JSFX receives.
Menu results are simulated throughout. No system mouse events. Run with --clean after closing the test project.
"""
from pathlib import Path
from native_source import probe_source
import native_source
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
fx = root / 'Effects'
light='--light' in sys.argv
fixture = fx / ('charlotte-light-check.jsfx' if light else 'charlotte-routing-check.jsfx')
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith('desc:Charlotte GUI check\n'):
        fixture.unlink()
    sys.exit()

frames = []
def click(x,y,test='',menu=0,button=1,dy=0):
    frames.append((x,y,button,menu,''))
    if dy:
        frames.append((x,y+dy,button,0,''))
    frames.append((x,y+dy,0,0,test))

# Start from an empty host, no factory patch or external material.
click(130,181,'lane[0]==1')
click(238,72,'lane[1]==2',menu=1)
click(238,72,'lane[2]==3',menu=1)
click(380,233,'pf_stack_links(lane,3)[0]==1',menu=2)
click(420,233,'layer_pair==pf_stack_links(lane,3)')
click(580,337,'layer_pair[0]==65',menu=3)
click(475,377,'layer_pair[2]==3',menu=4)
click(855,262,'!layer_pair')
click(550,272,'osc_links[8]==2 && osc_links[9]==2',menu=7)
click(287,103,'lane[0]==2 && lane[1]==3 && osc_links[8]==2 && pf_stack_links(lane,3)[0]==65')
click(164,575,'ui_page==2')
click(747,574,'targets_macro==1 && target_count==1')
click(450,251,'!targets_macro && gen_sel==1')
click(210,136,'lane[0]==3 && osc_links[8]==2')
click(287,136,'!osc_links[8] && pf_stack_links(lane,3)[2]==3')
click(287,103,'!lane[0]')
click(238,72,'lane[0]==1',menu=5)
click(815,272,'osc_links[3]')
click(238,72,'lane[1]==2',menu=8)
click(550,272,'osc_links[4]==1 && osc_links[5]==3',menu=3)
click(238,72,'lane[2]==3',menu=9)
click(815,272,'osc_links[11]')
click(238,72,'lane[3]==4',menu=1)
click(550,272,'osc_links[12]==3 && osc_links[13]==2',menu=9)
click(238,72,'lane[4]==5',menu=10)
click(815,272,'osc_links[19]')
click(80,104,'!gen_sel')
click(550,272,'osc_links[0]==5 && osc_links[1]==3',menu=7)
click(80,134,'gen_sel==1')
click(540,72,'pf_stack_row(lane,2)[6]==1',menu=2)
click(780,72,'pf_stack_row(lane,2)[6]==7',menu=3)
click(540,72,'pf_stack_row(lane,2)[6]==7')
src = probe_source(native_source.host_sections(fx/'charlotte.jsfx'), 'desc:Charlotte GUI check')
src = src.replace('import cinnamon-panel.jsfx-inc','').replace('@init',(fx/'cinnamon-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import sample-bank-panel.jsfx-inc','').replace('@init',(fx/'sample-bank-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import assort-panel.jsfx-inc','').replace('@init',(fx/'assort-panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('import pattern-panel.jsfx-inc','').replace('@init',(fx/'pattern-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import wavetable-panel.jsfx-inc','').replace('@init',(fx/'wavetable-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import link-panel.jsfx-inc','').replace('@init',(fx/'link-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import impulse-panel.jsfx-inc','').replace('@init',(fx/'impulse-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import ingredient-panel.jsfx-inc','').replace('@init',(fx/'ingredient-panel.jsfx-inc').read_text()+'\n',1)
src = src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('gfx_showmenu(items)','qa_menu')
src = src.replace('mouse_x','qa_x').replace('mouse_y','qa_y').replace('mouse_cap','qa_cap')
start = ['qa_frame+=1; qa_x=mouse_x; qa_y=mouse_y; qa_cap=mouse_cap; qa_menu=0;',
         'mouse_cap&3 ? (qa_seen+=1; qa_lastx=mouse_x; qa_lasty=mouse_y;);',
         'qa_s=min(gfx_w/1330,gfx_h/830);']
end = []
for i,(x,y,b,m,check) in enumerate(frames,10):
    start.append(f'qa_frame=={i} ? (qa_x={x}*qa_s; qa_y={y}*qa_s; qa_cap={b}; qa_menu={m};);')
    if check:
        end.append(f'qa_frame=={i} ? (({check}) ? qa_pass+=1 : strcat(#qa_fail," {i}"););')
        print(i,check)
# Exercise the real rack functions on a separate pair of voice states.
end.append("""
qa_frame==5 ? (
  qa_n=pf_rack_env_prepare(1150000,1150010,1150040,1150080);
  1150000[0]=-1;
  1150010[0]=100; 1150010[1]=350; 1150010[2]=60; 1150010[3]=450;
  qa_n=pf_rack_env_prepare(1150000,1150010,1150040,1150080);
  loop(100,pf_rack_env_tick(qa_n,1150040,1150080,0,1,1,1150240););
  qa_first=1150240[0];
  pf_rack_env_tick(qa_n,1150040,1150080,1,1,2,1150240);
  qa_n==1 && qa_first>1150240[0] && 1150240[0]>0 ? qa_pass+=1 : strcat(#qa_fail," poly");
  pf_rack_env_tick(qa_n,1150040,1150080,0,4,1,1150240);
  1150240[0]<qa_first && 1150080[0]==4 && 1150080[3]==1 ? qa_pass+=1 : strcat(#qa_fail," off");
  pf_rack_env_tick(qa_n,1150040,1150080,0,1,3,1150240);
  1150080[0]==1 && 1150240[0]==1150080[4] ? qa_pass+=1 : strcat(#qa_fail," steal");
);
""")
end.append("""
qa_frame==6 ? (
  memset(1151000,0,800);
  1151000[0]=2; 1151000[3]=2; 1151000[4]=0.8; 1151000[5]=-0.2;
  pf_pattern(1151000,0.75)==-0.2 ? qa_pass+=1 : strcat(#qa_fail," step");
  1151000[0]=3;
  pf_pattern(1151000,0.5/64)==0.3 && pf_pattern(1151000,63.5/64)==0.4 ? qa_pass+=1 : strcat(#qa_fail," draw");
  1151000[68]=4; 1151000[69]=17; 1151000[70]=9;
  1151000[136]=4; 1151000[137]=18; 1151000[138]=9; 1151000[139]=1;
  1151000[204]=1; 1151000[205]=19;
  1151500[17]=0.6; 1151500[9]=0.5;
  qa_cnt=pf_processors(1151000,1151450,1151600);
  pf_process(qa_cnt,1151450,1151000,1151500,1151550,1151600,0,1);
  qa_cnt==3 && 1151500[19]==0.8 && 1151500[20]==0.8 ? qa_pass+=1 : strcat(#qa_fail," chain");
  1151500[9]=0;
  pf_process(qa_cnt,1151450,1151000,1151500,1151550,1151600,0,1);
  1151500[20]==0.8 ? qa_pass+=1 : strcat(#qa_fail," hold");
  1151550[3]=1;
  pf_process(qa_cnt,1151450,1151000,1151500,1151550,1151600,0,1);
  1151500[20]==0 ? qa_pass+=1 : strcat(#qa_fail," sample");
  1151720[0]=1; 1151720[1]=0.25; 1151000[68]=1;
  pf_rack_tick(1,1151720,1151740,1151750,1151760,1151000,1151770,1151785);
  qa_r=1151760[1];
  pf_rack_tick(1,1151720,1151740,1151750,1151760,1151000,1151770,1151785);
  memset(1220000,0,1000);
  qa_mod=1220000; qa_rate=1220410; qa_sync=1220420;
  qa_note=1220800; qa_states=1220600; qa_shapes=1220560; qa_o=1220570; qa_p=1220580;
  qa_rate[0]=qa_rate[1]=1; qa_sync[0]=1; qa_mod[1]=90; qa_mod[2]=3;
  qa_ctl=1220750; qa_free=1220840; qa_edge=1220880; qa_phase=1220590;
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  qa_clock.note_n==1 && qa_clock.free_n==1 && qa_free[0]==1 && qa_note[1]==2/srate && qa_free[1]==1/srate ?
    qa_pass+=1 : strcat(#qa_fail," clocks");
  qa_note[1]=0.25;
  pf_rack_note_tick(1,qa_note,qa_states,0,1,qa_mod,qa_shapes,qa_o,qa_p);
  qa_o[0]==1 && qa_p[0]==0.25 ? qa_pass+=1 : strcat(#qa_fail," offset");
  pf_rack_note_tick(1,qa_note,qa_states,0,1,qa_mod,qa_shapes,qa_o,qa_p);
  qa_first=qa_o[0];
  pf_rack_note_tick(1,qa_note,qa_states,1,2,qa_mod,qa_shapes,qa_o,qa_p);
  qa_first==0.5 && qa_o[0]==1 ? qa_pass+=1 : strcat(#qa_fail," chord");
  pf_rack_note_tick(1,qa_note,qa_states,0,1,qa_mod,qa_shapes,qa_o,qa_p);
  qa_first=qa_o[0];
  pf_rack_note_tick(1,qa_note,qa_states,0,3,qa_mod,qa_shapes,qa_o,qa_p);
  !qa_first && qa_o[0]==1 ? qa_pass+=1 : strcat(#qa_fail," restart");
  // H -> D -> C. Evaluate a later slot first and use its current sample.
  qa_rate[5]=1; qa_mod[2]=0; qa_shapes[1]=qa_shapes[5]=4;
  qa_ctl[0]=2; qa_ctl[1]=-0.5; qa_ctl[4]=6; qa_ctl[5]=0.5;
  !pf_clock_accept(qa_rate,qa_mod,qa_ctl,5,1) && !pf_clock_accept(qa_rate,qa_mod,qa_ctl,1,2) &&
    !pf_clock_accept(qa_rate,qa_mod,qa_ctl,0,4) ? qa_pass+=1 : strcat(#qa_fail," feedback");
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  qa_clock.free_n==3 && qa_free[0]==5 && qa_free[4]==1 && qa_free[8]==0 ?
    qa_pass+=1 : strcat(#qa_fail," dependency");
  qa_free[5]=0.125; qa_free[9]=0.25;
  pf_rack_tick(3,qa_free,qa_phase,qa_shapes,qa_o,qa_mod,1151770,qa_edge);
  qa_phase[1]==0.25 && qa_phase[0]==0.125 ? qa_pass+=1 : strcat(#qa_fail," rate");
  qa_ctl[20]=1; qa_ctl[21]=0.5;
  pf_clock_restore(qa_rate,qa_mod,qa_ctl);
  !qa_ctl[0] && !qa_ctl[1] && qa_ctl[4]==6 && qa_ctl[20]==1 ? qa_pass+=1 : strcat(#qa_fail," repair");
  qa_ctl[20]=7; qa_ctl[5]=1.2;
  pf_clock_restore(qa_rate,qa_mod,qa_ctl);
  !qa_ctl[20] && !qa_ctl[4] ? qa_pass+=1 : strcat(#qa_fail," malformed");
  qa_ctl[0]=2; qa_ctl[2]=1; qa_mod[1]=0; qa_shapes[0]=2;
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  pf_rack_tick(3,qa_free,qa_phase,qa_shapes,qa_o,qa_mod,1151770,qa_edge);
  qa_first=qa_o[0];
  pf_rack_tick(3,qa_free,qa_phase,qa_shapes,qa_o,qa_mod,1151770,qa_edge);
  qa_first==-1 && qa_phase[0]==4/srate ? qa_pass+=1 : strcat(#qa_fail," edge");
  qa_mod[2]=1; qa_rate[1]=-1; qa_ctl[2]=0; qa_ctl[1]=0.5;
  qa_clock.pf_rack_prepare(qa_rate,qa_sync,qa_mod,qa_ctl,120,qa_free,qa_note,qa_phase,qa_states,qa_edge);
  qa_note[1]=0.125; qa_o[1]=1;
  pf_rack_note_tick(1,qa_note,qa_states,0,10,qa_mod,qa_shapes,qa_o,qa_p);
  qa_o[1]=0;
  pf_rack_note_tick(1,qa_note,qa_states,1,11,qa_mod,qa_shapes,qa_o,qa_p);
  qa_states[1]==0.25 && qa_states[4]==0.125 ? qa_pass+=1 : strcat(#qa_fail," voice rates");
  qa_r!=0 && qa_r==1151760[1] && !1151770[1] ? qa_pass+=1 : strcat(#qa_fail," random");
);
""")
end.append("""
qa_frame==7 ? (
  // Exercise all audio input modes directly on the shared GEN oscillator.
  qa_b=1152000; qa_b[0]=0;
  pf_generator_tick(qa_b,1,0.125,1,0.5)==1 && qa_b[0]==0.125 ?
    qa_pass+=1 : strcat(#qa_fail," PM");
  qa_b[0]=0.25;
  pf_generator_tick(qa_b,1,0.125,2,0.5)==0.5 ? qa_pass+=1 : strcat(#qa_fail," RM");
  qa_b[0]=0; pf_generator_tick(qa_b,1,0.125,3,0.5);
  qa_b[0]==0.1875 ? qa_pass+=1 : strcat(#qa_fail," FM");
  pf_generator_tick(qa_b,1,0.125,4,pf_wrap_fraction(0.9375,0.125));
  qa_b[0]==0.0625 ? qa_pass+=1 : strcat(#qa_fail," Sync");
  qa_wave=1; qa_error=0;
  loop(4,
    memset(1152000,0,1000);
    loop(512,
      qa_ref=pf_osc_tick(1152950,qa_wave,1/97);
      qa_error=max(qa_error,abs(qa_ref-pf_osc_bank(qa_b,qa_wave,1/97,1,1,0,0,0)));
    );
    qa_wave+=1;
  );
  qa_error<0.000000001 ? qa_pass+=1 : strcat(#qa_fail," oscillator parity");
);
""")
# Exercise actual stereo signal flow and stable identities outside live memory.
end.append("""
qa_frame==8 ? (
  // Verify every frame and harmonic limit, including wrap and DC.
  qa_tab=table_base; qa_ok=1;
  loop(6*5*25,
    qa_dc=qa_amp=qa_j=0;
    loop(128,
      qa_dc+=qa_tab[qa_j]; qa_amp=max(qa_amp,abs(qa_tab[qa_j])); qa_j+=1;
    );
    qa_ok &= abs(qa_dc)<0.0001 && qa_amp>0.05 && qa_amp<=1 && qa_tab[128]==qa_tab[0];
    qa_tab+=129;
  );
  qa_ok && qa_tab==table_base+pf_table_cells() ? qa_pass+=1 : strcat(#qa_fail," frames");
);
""")
end.append("""
qa_frame==3 ? (
  qa_lane=1200000; qa_plan=1200900; qa_states=1201100;
  qa_ext=1204000; qa_links=1204100; qa_order=1204200;
  memset(qa_lane,0,5000);
  qa_i=1; loop(16,
    pf_stack_add(qa_lane,1); qa_q=pf_stack_row(qa_lane,qa_i); qa_q[1]=1; qa_q[3]=100;
    qa_v=pf_osc_link(qa_links,qa_i);
    qa_i<16 ? (qa_v[0]=qa_i+1; qa_v[1]=2; qa_v[2]=100;);
    qa_i+=1;
  );
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_count=pf_osc_compile(qa_links,qa_plan,qa_n,qa_order);
  qa_count==16 && qa_order[0]==pf_osc_record(qa_order,16) &&
    !pf_osc_accept(qa_lane,qa_links,16,1) && !pf_stack_add(qa_lane,1) ? qa_pass+=1 : strcat(#qa_fail," chain");
  pf_osc_render(qa_order,qa_count,0,9,0.125,table_base,smooth);
  pf_osc_render(qa_order,qa_count,1,10,0.25,table_base,smooth);
  pf_osc_render(qa_order,qa_count,0,9,0.125,table_base,smooth);
  qa_plan[7][0]==0.25 ? qa_pass+=1 : strcat(#qa_fail," voices");
  memset(qa_lane,0,5000);
  pf_stack_add(qa_lane,5); pf_stack_add(qa_lane,8);
  pf_stack_add(qa_lane,9); pf_stack_add(qa_lane,1); pf_stack_add(qa_lane,10);
  qa_links[3]=qa_links[11]=qa_links[19]=1;
  qa_links[4]=1; qa_links[5]=3; qa_links[6]=100;
  qa_links[12]=3; qa_links[13]=2; qa_links[14]=100;
  qa_links[0]=5; qa_links[1]=3; qa_links[2]=100;
  pf_stack_row(qa_lane,4)[1]=1;
  qa_v=pf_stack_links(qa_lane,4); qa_v[0]=1+(19<<5); qa_v[1]=1;
  qa_ext[0]=1; qa_ext[18]=0.5;
  pf_stack_restore(qa_lane); pf_osc_restore(qa_lane,qa_links);
  qa_n=pf_stack_compile(qa_lane,qa_plan,qa_states,qa_ext,1210000);
  qa_count=pf_osc_compile(qa_links,qa_plan,qa_n,qa_order);
  qa_count==5 && abs(qa_plan[29]-sqrt(2))<0.00001 &&
    !pf_osc_accept(qa_lane,qa_links,5,2) ? qa_pass+=1 : strcat(#qa_fail," via");
  qa_ext[18]=0; pf_stack_refresh(1210000+pf_stack_watch_size(),qa_ext);
  qa_plan[29]==1 ? qa_pass+=1 : strcat(#qa_fail," refresh");
  qa_ring=qa_fm=qa_grains=qa_leak=0; qa_phase=0; qa_dt=261.625565/srate;
  loop(4096,
    pf_osc_render(qa_order,qa_count,0,1,qa_dt,table_base,smooth);
    qa_gen.pf_stack_render(qa_plan,qa_n,0,1,qa_dt,smooth);
    qa_a=pf_osc_record(qa_order,1)[5]; qa_b=pf_osc_record(qa_order,2)[5];
    qa_c=pf_osc_record(qa_order,3)[5]; qa_d=pf_osc_record(qa_order,4)[5];
    qa_grains+=abs(pf_osc_record(qa_order,5)[5]);
    qa_ring+=abs(qa_d-0.5*qa_c*pf_osc_tick(1204500,1,qa_dt));
    qa_fm+=abs(qa_b-qa_plan[11]*pf_cacao(1204600,qa_dt*(1+qa_a),!qa_phase,qa_plan[13],qa_plan[14],qa_plan[15]));
    qa_leak+=abs(qa_gen.left-qa_b-qa_d); qa_phase+=1;
  );
  qa_grains>1 && qa_leak<0.001 ? qa_pass+=1 : strcat(#qa_fail," taps");
  qa_ring<0.001 ? qa_pass+=1 : strcat(#qa_fail," ring");
  qa_fm<0.001 ? qa_pass+=1 : strcat(#qa_fail," fm");
  pf_stack_unlink(qa_lane,19,19);
  !qa_v[0] ? qa_pass+=1 : strcat(#qa_fail," dropVia");
);
""")
src = src.replace('@gfx 1330 830','@gfx 1330 830\n'+'\n'.join(start))
src += '\n'+'\n'.join(end)+'''
ui_ink();
sprintf(#qa_msg,"QA %d/%d   Fail%s   Mouse %d,%d  presses %d at %d,%d",qa_pass,TOTAL,#qa_fail,mouse_x,mouse_y,qa_seen,qa_lastx,qa_lasty);
ui_text(435,813,#qa_msg,3,1);
'''.replace('TOTAL',str(sum(block.count('qa_pass+=1') for block in end)))
src=src.replace('gmem=PetitFoursTheme','gmem=CharlotteRoutingQA'+str(int(light)))
src=src.replace('@gfx 1330 830',('@gfx 985 615' if light else '@gfx 1330 830')+'\ngmem[0]='+str(2 if light else 1)+';')
with fixture.open('x') as f:
    f.write(src)
with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix='CharlotteGUI',delete=False) as f:
    f.write(f"""<REAPER_PROJECT 0.1 "7.86" 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{fixture.name}" ""
        -
      >
      WAK 0 0
    >
  >
>
""")
    print(f.name)
