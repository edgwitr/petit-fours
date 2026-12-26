"""Exercise the real panel and audio methods in an isolated REAPER tab."""
from probe_project import LocalProject
from native_source import fx
from native_source import probe_source
import native_source
import sys

wide='--wide' in sys.argv
header='desc:Patisserie Wide QA' if wide else 'desc:Patisserie QA'
src=probe_source(native_source.host_sections(fx/'patisserie.jsfx'), header)
# Test multi-node patches through the same reset and routing operations.
cases="""function pastry_bind(id,cell,source,depth) local(v) (
  v=pastry_link(model,id,cell); v[0]=source; v[1]=depth;
);
function qa_patch(pick) local(a,b,c,d,r) (
  pastry_reset();
  pick==2 ? (
    // Praline Keys: a single envelope controls both brightness and loudness.
    a=pastry_add(8); b=pastry_add(2); c=pastry_add(9); d=pastry_add(3);
    r=pastry_row(model,b); r[6]=440; r[7]=25; r[8]=330;
    r=pastry_row(model,c); r[6]=600; r[8]=2.5;
    pastry_wire(model,c,1,a); pastry_wire(model,c,2,b);
    pastry_wire(model,d,1,c); pastry_wire(model,d,2,b); pastry_wire(model,pastry_bowl(),d,d);
    pastry_bind(a,5,1,64); pastry_bind(c,6,1,24);
    pastry_bind(b,6,2,20); pastry_bind(b,8,2,24);
    ui_patch_value(4,35); ui_patch_value(5,20);
  ) : pick==3 ? (
    // Marble Pinwheel Cookie: complementary oscillators share a moving crossfade.
    a=pastry_add(1); b=pastry_add(8); c=pastry_add(12); d=pastry_add(13);
    r=pastry_row(model,b); r[5]=70; r[6]=12;
    r=pastry_row(model,c); r[5]=1; r[6]=4;
    r=pastry_row(model,d); r[4]=10; r[5]=0;
    pastry_wire(model,d,1,a); pastry_wire(model,d,2,b); pastry_wire(model,d,3,c);
    pastry_wire(model,pastry_bowl(),d,d);
    pastry_bind(d,4,1,80); pastry_bind(d,5,2,24);
    ui_patch_value(4,50); ui_patch_value(5,65);
  ) : pick==4 ? (
    a=pastry_add(18);
    pastry_wire(model,a,3,midi_pitch); pastry_wire(model,pastry_bowl(),a,a);
    pastry_bind(a,5,1,25);
  );
  selected=pick==2 || pick==4 ? a : pick==3 ? d : pastry_bowl();
  rebuild=1; ui_changed();
);
"""
src=src.replace('function macro_count',cases+'function macro_count').replace(
    '&& ui_popup(454,41,"Clear patch") ? pastry_reset();','? qa_patch(qa_pick);')
for part in ('cream-horn-panel','sample-bank-panel','patisserie-file','patisserie-patch','patisserie-catalog','wavetable-panel','pattern-panel','pulse-panel','pitch-panel','link-panel','ingredient-panel','panel'):
    name=part+'.jsfx-inc'
    src=src.replace('import '+name,'').replace('@init',(fx/name).read_text()+'\n',1)
if wide:
    assert src.count('pastry_slots=12;')==1
    src=src.replace('pastry_slots=12;', 'pastry_slots=64;')
src=src.replace('gfx_showmenu(items)','qa_pick')
# A separate reply to the confirmation popup in the same click.
src=src.replace('ui_popup(818,98,#swap_menu)==2', 'qa_confirm==2')
for key in ('x','y','cap'):
    src=src.replace('mouse_'+key,'qa_'+key)
# Keep all test voice state on the drawing thread. No host MIDI or output.
src=src.replace('play_state','qa_play')
# Count explicit host notifications independently of REAPER's own coalescing.
src=src.replace('sliderchange(-1)', '(qa_undo+=1;)')
# Observe the pitch passed to the grain engine, independent of grain position.
src=src.replace('pf_ice(b,i,dt,v,cv,c[6])','(qa_ice_step=dt; pf_ice(b,i,dt,v,cv,c[6]);)')
src,tail=src.split('@block')
block,tail=tail.split('@sample')
panel=tail.split('@gfx 974 668')[1]
block=block.replace('pf_midi_block();','')
src,serialize=src.rsplit('@serialize',1)
src+='''

qa_reference=pf_reserve(ceil(srate));
qa_store=pf_reserve(pf_patch_size(4,5));
function check(ok,tag) (
  qa_total+=1;
  ok ? qa_pass+=1 : (strcat(#fail," "); strcat(#fail,tag););
);
function render(n) local(v,maximum) (
  maximum=0;
  loop(n,v=pastry_tick(); maximum=max(maximum,abs(v)););
  maximum;
);
'''+ '@serialize'+serialize+'''
@sample
spl0=spl1=0;
@gfx 974 668
qa_frame+=1;
// Test the port contract independently of the product adapter.
qa_frame==1 ? (
  g.pf_patch_init(qa_store,4,5);
  g.pf_patch_node(1,3); g.pf_patch_node(2,2); g.pf_patch_node(3,2);
  g.pf_patch_port(1,1,2); g.pf_patch_port(2,2,2); g.pf_patch_port(3,3,2);
  g.pf_patch_port(4,4,1); g.pf_patch_port(5,4,4);
  check(!g.pf_patch_link(1,1) && !g.pf_patch_link(1,5) && !g.pf_patch_link(2,4),"type");
  check(!g.pf_patch_link(0,1) && !g.pf_patch_link(5,1) && !g.pf_patch_link(1,6) && !g.pf_patch_link(1,2.5),"ids");
  check(g.pf_patch_link(1,4) && g.pf_patch_link(1,3),"fan");
  check(!g.pf_patch_link(2,3) && g.pf_patch_source(3)==1,"busy");
  check(g.pf_patch_link(3,2) && g.pf_patch_compile() && g.rank[2]>g.rank[3] && g.rank[3]>g.rank[1],"order");
  check(g.pf_patch_link(2,1) && !g.pf_patch_compile(),"cycle");
  g.pf_patch_init(qa_store,4,5);
  check(!g.pf_patch_source(1) && g.pf_patch_compile(),"clear");

  qa_n=pastry_capacity();
  check(pastry_row(model,qa_n)+12==pastry_extra(model,1) &&
    pastry_extra(model,qa_n)+pastry_max_inputs()-2==model+pastry_plate_slot(2) &&
    model+pastry_plate_slot(3)+1==pastry_pattern(model,1) &&
    pastry_pattern(model,qa_n)+68==pastry_links(model,1) &&
    pastry_link(model,qa_n,11)+2==pastry_tables(model) &&
    pastry_tables(model)+qa_n==archive_base && archive_base+pastry_archive_size()==snapshot && states+(voices+1)*voice_width==preview,"layout");
  check(midi_gate==qa_n+2 && midi_pitch==2*qa_n+6 && midi_velocity==3*qa_n+10,"midiIds");
  snapshot[0]=5347;
  check(pastry_valid(model),"emptyModel");
  check(pastry_menu_size()==24 && !pastry_module(4) && !pastry_module(5) && !pastry_module(6),"catalog");
  qa_idx=0;
  loop(pastry_menu_size(),
    qa_kind=pastry_menu_kind(qa_idx);
    qa_i=1; qa_ok=1;
    loop(qa_n,qa_ok*=pastry_add(qa_kind)==qa_i; qa_i+=1;);
    check(qa_ok && !pastry_add(1) && pastry_count(model)==qa_n && pastry_valid(model),"capacity");
    qa_last=pastry_row(model,qa_n); qa_last[11]=71;
    pastry_remove(qa_n-1);
    check(!qa_last[0] && !qa_last[11] && pastry_add(qa_kind)==qa_n && pastry_valid(model),"lastSlot");
    model[3]=1; check(!pastry_valid(model),"dup"); model[3]=2;
    model[qa_n+1]=qa_n+1; check(!pastry_valid(model),"id"); model[qa_n+1]=qa_n;
    pastry_empty(model); qa_idx+=1;
  );
  check(snapshot[0]==5347,"guard"); snapshot[0]=0;
  // Kitchen Scale reads the same smoothed Gate as Cream Puff, without converting it to a trigger.
  pastry_add(1); pastry_add(10); pastry_add(3);
  check(pastry_try(2,1,midi_gate,1) && pastry_try(2,2,midi_velocity,1) &&
    pastry_try(3,1,1,1) && pastry_try(3,2,2,1) && pastry_try(pastry_bowl(),3,3,1) &&
    !pastry_try(pastry_plate(),3,2,0) && !pastry_try(2,1,2,1) &&
    pastry_input(model,2,1)==midi_gate && pastry_valid(model),"ratioGateRoute");
  pastry_plan(0); pf_midi_event(144,60,64); render(1);
  check(abs(signals[2]-gate_slew*64/127)<0.000001,"ratioGateRise");
  render(ceil(srate*0.1));
  check(abs(signals[2]-64/127)<0.000001 && abs(signals[3]-signals[1]*64/127)<0.000001,"ratioGateLevel");
  pf_midi_event(176,64,127); pf_midi_event(128,60,0); render(ceil(srate*0.02));
  check(signals[2]>0.5,"ratioGatePedal");
  pf_midi_event(176,64,0); render(ceil(srate*0.005));
  check(signals[2]>0 && signals[2]<0.01,"ratioGateFall");
  // Re-strike during the old voice's fade. The fresh slot has its own velocity.
  pf_midi_event(144,60,96); render(1);
  check(stride[0] && abs(signals[2]-gate_slew*96/127)<0.000001,"ratioGateRetrigger");
  pf_midi_event(128,60,0); render(ceil(srate*0.02));
  check(!0[0] && !stride[0] && !signals[2],"ratioGateOff");
  pf_midi_event(176,120,0); pastry_empty(model); rebuild=1;
  // Replace in a full rack. Preview must never touch tables, links or patterns.
  pastry_add(1); pastry_add(3); pastry_add(10);
  loop(qa_n-3,pastry_add(1););
  pastry_move(0,1);
  qa_src=pastry_row(model,1); qa_src[6]=7; qa_src[7]=2; qa_src[10]=3;
  pf_link_set(pastry_link(model,1,6),2,-40,0); pf_link_set(pastry_link(model,1,11),5,50,0);
  pastry_wire(model,1,1,midi_pitch); pastry_wire(model,1,2,midi_velocity);
  pastry_wire(model,1,3,midi_velocity); pastry_wire(model,2,1,1);
  pastry_wire(model,3,1,pastry_endpoint(1,2)); pastry_wire(model,pastry_plate(),1,1);
  pastry_wire(model,pastry_bowl(),1,1);
  qa_edit=edits[1]; qa_curve=pastry_pattern(model,1); qa_curve[4]=0.375;
  qa_undo=0; ui_edit_begin();
  check(!pastry_replace_preview(1,1) && !pastry_replace_preview(1,6) &&
    !pastry_replace_preview(pastry_bowl(),1) && pastry_replace_preview(1,11),"replacePreview");
  ui_edit_end();
  check(!qa_undo && qa_curve[4]==0.375 && edits[1]==qa_edit &&
    qa_src[0]==1 && qa_src[2]==midi_velocity && pastry_link(model,1,11)[0]==5 &&
    lost_outputs==4 && model[1]==1,"replaceCancel");
  check(pastry_replace_preview(1,8) && !lost_outputs && strlen(#lost_inputs) &&
    strlen(#lost_macros),"replaceCinnamon");
  qa_undo=0; ui_edit_begin(); pastry_replace_commit(1); ui_edit_end();
  check(qa_undo==1 && edits[1]==qa_edit+1 && pastry_count(model)==qa_n &&
    model[3]==1 && model[1]==1 && qa_src[0]==8 && qa_src[1]==midi_pitch &&
    !qa_src[2] && qa_src[3] && qa_src[5]==25 && qa_src[6]==7 && qa_src[7]==2 &&
    qa_src[10]==3 && qa_src[11]==50 && pastry_input(model,1,3)==midi_velocity &&
    pastry_input(model,2,1)==1 && pastry_input(model,3,1)==pastry_endpoint(1,2) &&
    !pastry_link(model,1,11)[0] && pastry_link(model,1,6)[0]==2 && pastry_valid(model),"replaceFull");
  pastry_tables(model)[0]=5;
  check(pastry_replace_preview(1,18) && pastry_tables(model)[0]==5,"replaceTable");
  pastry_replace_commit(1); qa_link=pastry_link(model,1,5);
  check(!pastry_tables(model)[0] && qa_src[1]==midi_gate && qa_src[2]==midi_velocity &&
    pastry_input(model,1,3)==midi_pitch && qa_src[5]==7 && qa_src[6]==12 &&
    qa_link[0]==2 && qa_link[1]==-40 && pastry_valid(model),"replaceOat");
  pf_clip_refs()[1]=1;
  check(pastry_replace_preview(1,21),"replaceIce"); pastry_replace_commit(1);
  check(pf_clip_refs()[1]==1 && pastry_replace_preview(1,12),"replaceClip");
  pastry_replace_commit(1);
  check(!pf_clip_refs()[1] && pf_pattern_valid(qa_curve,3) && !model[1] &&
    !pastry_input(model,2,1) && !pastry_input(model,3,1) && !qa_src[3] &&
    pastry_valid(model),"replaceDetach");
  check(pastry_replace_preview(2,26),"replacePeel"); pastry_replace_commit(2);
  pastry_wire(model,2,1,0);
  check(pastry_replace_preview(2,18),"replaceOff"); pastry_replace_commit(2);
  check(!pastry_input(model,2,1) && !pastry_input(model,2,2),"replaceNoGhost");
  pastry_empty(model); rebuild=1;
  // Same source feeds audio and modulation. Verify both taps in both sizes.
  pastry_add(1); pastry_add(9); pastry_add(8); pastry_add(12);
  qa_osc=pastry_row(model,1); qa_osc[4]=25;
  qa_raw_port=pastry_endpoint(1,2);
  check(pastry_try(2,1,1,1) && pastry_try(3,3,qa_raw_port,1) &&
    pastry_try(pastry_plate(),2,qa_raw_port,1) &&
    !pastry_try(pastry_plate(),1,qa_raw_port,0),"rawRoutes");
  pastry_plan(0); pf_midi_event(144,69,100); render(ceil(srate*0.1));
  qa_delta=qa_sum=0;
  loop(256,
    pastry_tick(); qa_sum+=abs(signals[1]);
    qa_delta+=abs(4*signals[1]-signals[qa_raw_port])+abs(export_cv-signals[qa_raw_port]);
  );
  check(qa_sum>1 && qa_delta<0.0001,"rawLevel");
  qa_osc[4]=0; pastry_plan(0); render(ceil(srate*0.1));
  qa_sum=0; loop(128,pastry_tick(); qa_sum+=abs(signals[qa_raw_port]););
  check(abs(signals[1])<0.000001 && qa_sum>1,"zeroLevelRaw");
  check(pastry_try(2,1,4,1) && pastry_try(3,3,2,1) &&
    !pastry_try(2,1,pastry_endpoint(3,2),0),"filterCV");
  qa_wave=pastry_pattern(model,4); qa_i=0;
  loop(64,qa_wave[4+qa_i]=0.25; qa_i+=1;);
  pastry_plan(0); render(ceil(srate*0.1));
  check(abs(signals[2]-0.25)<0.001 && pastry_input(snapshot,3,3)==2,"filteredSignal");
  pastry_remove(0);
  check(!model[pastry_plate_slot(2)] && pastry_valid(model),"dropRaw");
  pf_midi_event(176,120,0); pastry_empty(model); rebuild=1;
  pastry_add(1); pastry_add(3); pastry_add(8);
  pastry_try(2,1,1,1); pastry_try(3,3,qa_raw_port,1);
  check(pastry_insert_sift(2,1,0) && pastry_count(model)==3 &&
    !pastry_insert_sift(2,2,1) && !pastry_insert_sift(3,1,1),"insertPreview");
  qa_undo=0; ui_edit_begin(); qa_insert=pastry_insert_sift(2,1,1); ui_edit_end();
  check(qa_insert && qa_undo==1 && pastry_kind(model,4)==9 && pastry_input(model,4,1)==1 &&
    pastry_input(model,2,1)==4 && pastry_input(model,3,3)==qa_raw_port && pastry_valid(model),"insertBranch");
  loop(qa_n-4,pastry_add(1););
  check(!pastry_insert_sift(2,1,1) && pastry_input(model,2,1)==4,"insertFull");
  pastry_empty(model); rebuild=1;
  // Expected step sets also checked in tests/rhythm.lua. Sample the real
  // Kitchen Timer output high twice and low once, without waiting for host tempo.
  pastry_add(15); pastry_add(22); pastry_add(22); pastry_add(23);
  qa_m=pastry_row(model,2); qa_div=pastry_row(model,3); qa_op=pastry_row(model,4);
  qa_div[5]=4; qa_div[6]=1; qa_op[5]=2;
  check(pastry_try(2,1,1,1) && pastry_try(3,1,1,1) && pastry_try(4,1,2,1) &&
    pastry_try(4,2,3,1) && !pastry_try(2,2,4,1) && pastry_valid(model),"gateWire");
  check(qa_m[8] && qa_div[8],"defaultFollow");
  qa_div[8]=0; pastry_plan(0);
  coeff[13]=1; coeff[11]=0; render(1);
  check(coeff[20]==coeff+10 && !coeff[30] && coeff[26]==2 && !coeff[27],"silentSong");
  pf_midi_event(144,60,90); render(1);
  check(!signals[2] && signals[3] && coeff[36]==1,"joinSecond");
  coeff[13]=-1; coeff[11]=1-coeff[10]*0.5; render(1);
  check(coeff[26]==8 && !signals[2],"negativeStep");
  pf_midi_event(144,64,90); render(1);
  check(coeff[26]==1 && signals[2],"sharedWrap");
  coeff[13]=3; coeff[11]=0.1; render(1);
  check(coeff[26]==4 && signals[2],"seekFourth");
  coeff[11]=0.75; render(1); check(!signals[2],"songWidth");
  pf_midi_event(176,120,0);
  pastry_wire(model,2,2,midi_gate); pastry_plan(0); check(!coeff[20],"resetCountsEdges");
  pastry_wire(model,2,2,0); qa_clock=pastry_row(model,1);
  qa_clock[5]=0; pastry_plan(0); check(!coeff[20],"noteCountsEdges");
  qa_clock[5]=1; qa_m[8]=0;
  slider3=1; pastry_transport(1); pastry_plan(1);
  qa_i=0; qa_ok=1;
  loop(16,
    coeff[11]=0; render(2);
    qa_hit=qa_i%8==0 || qa_i%8==3 || qa_i%8==6;
    qa_ok*=signals[2]==qa_hit && signals[3]==(qa_i%4==0) && signals[4]==(qa_hit!=(qa_i%4==0));
    coeff[11]=0.75; render(1);
    qa_ok*=!signals[2] && !signals[3] && !signals[4]; qa_i+=1;
  );
  check(qa_ok,"poppyGate");
  qa_m[5]=13; qa_m[6]=5; qa_m[7]=-1;
  pastry_transport(0); pastry_plan(0); pastry_transport(1); pastry_plan(1);
  qa_i=0; qa_ok=1;
  loop(13,
    coeff[11]=0; render(1);
    qa_ok*=signals[2]==(qa_i==2 || qa_i==5 || qa_i==7 || qa_i==10 || qa_i==12);
    coeff[11]=0.75; render(1); qa_i+=1;
  );
  check(qa_ok,"rotation");
  qa_i=0; qa_ok=1;
  loop(4,
    qa_a=qa_i&1; qa_b=(qa_i>>1)&1;
    qa_ok*=pf_sieve(qa_a,qa_b,0)==(qa_a&qa_b) && pf_sieve(qa_a,qa_b,1)==(qa_a|qa_b)
      && pf_sieve(qa_a,qa_b,2)==(qa_a!=qa_b) && pf_sieve(qa_a,qa_b,3)==(qa_a && !qa_b)
      && pf_sieve(qa_a,qa_b,4)==!qa_a; qa_i+=1;
  );
  check(qa_ok && !pf_sieve(-1,0,1),"logic");
  memset(qa_reference,0,5);
  check(pf_millet(qa_reference,1,0,4,1,0) && !pf_millet(qa_reference,0,0,4,1,0)
    && pf_millet(qa_reference,1,1,4,1,0) && !pf_millet(qa_reference,0,1,4,1,0)
    && !pf_millet(qa_reference,1,1,4,1,0),"resetEdge");
  memset(qa_reference,0,5);
  slider3=0; pastry_transport(0); pastry_empty(model); rebuild=1;
  // Muffin Tin masks the clock. Adjacent hits still have separate rising edges.
  pastry_add(15); pastry_add(11); pastry_add(23); pastry_add(27);
  pastry_add(24); pastry_add(26); pastry_add(1); pastry_add(25); pastry_add(13);
  qa_seq=pastry_pattern(model,2); qa_seq[3]=4;
  qa_seq[4]=1; qa_seq[5]=0.5; qa_seq[6]=-1; qa_seq[7]=0;
  qa_sel=pastry_row(model,4); qa_fade=pastry_row(model,9); qa_fade[5]=100;
  qa_peel=pastry_row(model,6); qa_peel[8]=qa_peel[9]=qa_peel[10]=qa_peel[11]=2;
  check(pastry_try(3,1,1,1) && pastry_try(3,2,2,1) && pastry_try(4,1,2,1) &&
    pastry_try(4,2,1,1) && pastry_try(4,3,3,1) && pastry_try(5,1,4,1) &&
    pastry_try(6,1,3,1) && pastry_try(8,1,7,1) && pastry_try(9,1,7,1) &&
    pastry_try(9,3,3,1) && !pastry_try(8,1,5,0) && pastry_try(4,1,7,0) && !pastry_try(4,1,9,0) &&
    !pastry_try(4,3,5,0) && pastry_valid(model),"motionWire");
  slider3=1; pastry_transport(1); pastry_plan(1);
  coeff[10]=coeff[20]=0; coeff[11]=0.75; coeff[21]=0.55; render(1);
  check(signals[4]==-1 && signals[5]==-1 && !signals[6],"firstCV");
  coeff[21]=0.3; coeff[11]=0; render(1);
  check(signals[3] && signals[4]==1 && abs(signals[5]+1-12.5/srate)<0.000001 &&
    !signals[6] && !signals[9],"selectB");
  render(ceil(srate*0.001));
  check(signals[6]>0.49 && signals[6]<0.52 && signals[8]>0 && signals[8]<=1,"rise");
  coeff[11]=0.75; render(1);
  check(!signals[3] && signals[4]==0.5 && signals[9]==signals[7],"selectA");
  coeff[11]=0; coeff[21]=0.05; render(1);
  check(signals[3] && !signals[6],"retrigger");
  coeff[21]=0.55; qa_before=signals[5]; render(1);
  check(!signals[3] && signals[4]==-1 && abs(qa_before-signals[5]-12.5/srate)<0.000001,"fall");
  render(ceil(srate*0.009)); check(!signals[6],"oneShot");
  check(pf_ramp(0,1,0.3,0.1)==0.3 && pf_ramp(1,0,0.3,0.1)==0.9 &&
    pf_ramp(0.8,1,0.3,0.1)==1 && pf_ramp(0.02,0,0.3,0.1)==0,"slewLimits");
  slider3=0; pastry_transport(0); pastry_empty(model); rebuild=1;
  pastry_add(1); pastry_add(26); pastry_add(3);
  qa_peel=pastry_row(model,2); qa_peel[8]=qa_peel[9]=qa_peel[10]=qa_peel[11]=5;
  pastry_wire(model,3,1,1); pastry_wire(model,3,2,2); pastry_wire(model,pastry_bowl(),3,3);
  pastry_plan(0); pf_midi_event(144,60,100); render(10); pf_midi_event(128,60,0);
  render(ceil(srate*0.014)); check(signals[2]>0.6 && active_now,"peelTail");
  render(ceil(srate*0.03)); check(!active_now,"peelEnd");
  pastry_empty(model); rebuild=1;
  // Run between notes. Block targets follow the macro snapshot, not live edits.
  pastry_add(8); pastry_add(9); pastry_add(10); pastry_add(15);
  qa_osc=pastry_row(model,1); qa_filter=pastry_row(model,2);
  qa_ratio=pastry_row(model,3); qa_osc[5]=25; qa_filter[6]=1200;
  qa_ratio[6]=-50; qa_ratio[7]=80;
  pastry_plan(0);
  check(coeff[12]==1 && !coeff[14] && coeff[17]==0.25,"oscInit");
  check(coeff[20]==1200 && coeff[21]==pf_sift_d(qa_filter[7]) &&
    coeff[24]==qa_filter[4]*0.01 && coeff[25]==qa_filter[8],"siftInit");
  check(coeff[30]==-0.5 && coeff[31]==0.8 && coeff[42]==0.5,"ratioInit");
  qa_osc[6]=12; qa_filter[6]=2400; qa_filter[7]=60; qa_ratio[6]=50;
  qa_pair=pastry_link(model,1,5); qa_pair[0]=1; qa_pair[1]=50; slider4=100;
  pastry_plan(0); qa_ratio[6]=-100;
  check(coeff[12]==1 && coeff[17]==0.25 && coeff[20]==1200 && coeff[30]==-0.5,"keepState");
  qa_phase=coeff[41]; render(1);
  check(abs(coeff[12]-1-slew)<0.000001 && abs(coeff[14]-0.75*slew)<0.000001 &&
    abs(coeff[17]-0.25-0.5*slew)<0.000001,"macroSlew");
  check(abs(coeff[20]-1200-1200*slew)<0.000001 && coeff[22]==pf_sift_g(coeff[20]) &&
    abs(coeff[21]-pf_sift_d(15)-(pf_sift_d(60)-pf_sift_d(15))*slew)<0.000001,"siftSlew");
  check(abs(coeff[30]+0.5-slew)<0.000001 && coeff[31]==0.8,"snapshotSlew");
  check(coeff[41]==pf_lfo_tick(qa_phase,coeff[40]) && coeff[48]==qa_phase,"idleClock");
  slider4=0; pastry_empty(model); rebuild=1; pastry_plan(0);
  pastry_add(1); qa_sugar=pastry_row(model,1); qa_sugar[4]=100;
  check(pastry_try(pastry_bowl(),1,1,1),"bareRoute");
  pastry_plan(0); pf_midi_event(144,69,32); render(1);
  check(!qa_sugar[1] && !qa_sugar[7] && abs(states[0]*srate-440)<0.01,"bareNote");
  render(ceil(srate*0.06));
  qa_peak=render(ceil(srate*0.01));
  check(abs(signals[midi_velocity]-32/127)<0.00001 &&
    abs(qa_peak/gain-1)<0.01,"bareVelocity");
  pf_midi_event(128,69,0); render(ceil(srate*0.03));
  check(!0[0] && !render(128),"bareOff");

  // Same oscillator, now shaped by Butter -> Chiffon Cake -> Cream Puff -> Bowl.
  pastry_add(9); pastry_add(2); pastry_add(3);
  qa_env=pastry_row(model,3); qa_env[8]=500;
  check(qa_env[1]==midi_gate && pastry_input(model,4,2)==midi_gate,"initialGates");
  check(pastry_try(pastry_bowl(),1,0,1) && pastry_try(2,1,1,1) &&
    pastry_try(4,1,2,1) && pastry_try(4,2,3,1) &&
    pastry_try(pastry_bowl(),4,4,1),"envelopeRoute");
  pastry_plan(0); pf_midi_event(144,69,127); render(ceil(srate*0.06));
  pf_midi_event(128,69,0); render(ceil(srate*0.03));
  check(!signals[midi_gate] && 0[0]==4 &&
    signals[3]>0.5 && render(ceil(srate*0.01))>0.01,"bowlRelease");
  pf_midi_event(176,120,0);
  check(pastry_try(pastry_bowl(),1,1,1),"splitBowl");
  pastry_plan(0); pf_midi_event(144,69,127); render(ceil(srate*0.06));
  check(abs(signals[pastry_bowl()]-signals[1]-signals[4])<0.00001,"bothHeld");
  pf_midi_event(128,69,0); render(ceil(srate*0.03));
  pf_midi_event(176,120,0);
  // A raw split stays raw. Add a real Gate-controlled Cream Puff to stop
  // just that branch, leaving the other envelope untouched.
  check(audible[3] && !signals[midi_gate],"wiredPlan");
  pf_midi_event(144,69,32); render(ceil(srate*0.06));
  pf_midi_event(128,69,0); render(ceil(srate*0.03));
  qa_err=qa_raw=0;
  loop(256,
    qa_v=pastry_tick(); qa_raw+=abs(signals[1]);
    qa_err+=abs(qa_v/gain-signals[1]-signals[4]);
  );
  check(qa_raw>1 && qa_err<0.00001 && signals[3]>0.5,"wiredSplit");
  pf_midi_event(176,120,0);
  check(pastry_add(3)==5 && pastry_try(5,1,1,1) && pastry_try(5,2,midi_gate,1) &&
    pastry_try(pastry_bowl(),1,0,1) && pastry_try(pastry_bowl(),5,5,1),"wireBranch");
  pastry_plan(0); pf_midi_event(144,69,32); render(ceil(srate*0.06));
  check(abs(signals[5]-signals[1])<0.00001,"wiredGateHeld");
  pf_midi_event(128,69,0); render(ceil(srate*0.03));
  check(!signals[5] && signals[3]>0.5 && render(512)>0.01,"wiredGateTail");
  pf_midi_event(176,120,0);
  check(pastry_try(5,2,midi_velocity,1) && pastry_try(pastry_plate(),1,5,1),"wireVelocity");
  pastry_plan(0); pf_midi_event(144,69,32); render(ceil(srate*0.06));
  check(!audible[3] && abs(render(1024)/gain-32/127)<0.002,"velocityOnce");
  pf_midi_event(128,69,0); render(ceil(srate*0.03));
  check(!0[0] && !render(128),"unusedEnvelope");
  pastry_remove(4); pastry_try(pastry_plate(),1,pastry_bowl(),1);
  pastry_try(pastry_bowl(),1,1,1);
  // Repeat the same note, moving Piping Bag past Chiffon Cake during the second tail.
  // Capture one second: 500 ms to -60 dB, then down to the voice cutoff.
  qa_pass_index=0; qa_max_error=0;
  loop(2,
    rebuild=1; pastry_plan(0);
    pf_midi_event(144,69,127); render(ceil(srate*0.06));
    pf_midi_event(128,69,0); qa_i=qa_end=0;
    loop(ceil(srate),
      qa_i==ceil(srate*0.125) ? (
        qa_pass_index ? pastry_move(2,-1);
        pastry_plan(0);
      );
      qa_v=pastry_tick();
      qa_pass_index ? qa_max_error=max(qa_max_error,abs(qa_reference[qa_i]-qa_v))
                    : qa_reference[qa_i]=qa_v;
      !0[0] && !qa_end ? qa_end=qa_i+1;
      qa_i+=1;
    );
    !qa_pass_index ? qa_first_end=qa_end;
    qa_pass_index+=1;
  );
  check(model[3]==3 && qa_first_end>srate*0.75 && qa_first_end==qa_end,"sameLifetime");
  check(qa_max_error<0.000000001,"sameRelease");
  pastry_move(1,1);
  check(pastry_try(pastry_bowl(),1,0,1) && pastry_try(3,1,0,1),"unplugGate");
  pastry_move(2,-1); pastry_plan(0);
  pf_midi_event(144,69,127);
  check(model[3]==3 && !qa_env[1] && !render(ceil(srate*0.03)) &&
    signals[midi_gate] && !signals[3],"unplugStaysSilent");
  pf_midi_event(176,120,0);
  slider3=1; pastry_transport(1); pastry_plan(1);
  check(!render(128) && !signals[midi_gate] && !signals[midi_pitch] &&
    !signals[midi_velocity] && !qa_env[1],"unplugAuto");
  // A raw Auto send still gets the transport stop ramp.
  pastry_try(pastry_bowl(),1,1,1); pastry_plan(1); render(ceil(srate*0.03));
  pastry_transport(0);
  check(render(32)>0.001 && solo[0] && solo[14]<1,"autoFade");
  render(ceil(srate*0.03)); check(!solo[0] && !render(128),"autoSilent");
  slider3=0; pastry_transport(0);
  pastry_empty(model); rebuild=1; pastry_plan(0);
'''
common=src
src+='''
  pastry_add(1); pastry_add(2);
  pastry_remove(-1); pastry_remove(12); pastry_move(2,-1);
  check(model[1]==13 && model[2]==1 && model[3]==2 && !model[4] && pastry_valid(model),"bounds");
  check(!pastry_try(1,4,2,1) && !pastry_try(2,2,14,1) && !pastry_try(13,0,0,1),"unknownPort");
  qa_r=pastry_row(model,1);
  qa_r[8]=0.009999999776; check(pastry_valid(model),"floatRate");
  qa_r[7]=1.5; check(!pastry_valid(model),"choice"); qa_r[7]=0;
  qa_r[1]=14; check(!pastry_valid(model),"savedType"); qa_r[1]=0;
  model[1]=2; check(!pastry_valid(model),"savedPlate");
  pastry_empty(model);
  // One absolute CV drives six default voices. A connected zero is MIDI 0.
  pastry_add(14); pastry_add(1); pastry_add(8); pastry_add(19);
  pastry_add(20); pastry_add(21); pastry_add(18);
  qa_center=pastry_row(model,1);
  qa_j=2;
  loop(6,
    check(pastry_try(qa_j,qa_j==7 ? 3 : 1,1,1) && pastry_try(pastry_bowl(),qa_j,qa_j,1),"pitchWire");
    qa_j+=1;
  );
  qa_i=0;
  loop(3,
    qa_center[7]=qa_i==0 ? 60 : qa_i==1 ? 72 : 0;
    rebuild=1; memset(0,0,voices*stride); pastry_plan(0);
    pf_midi_event(144,69,127); pastry_tick();
    qa_hz=440*2^((qa_center[7]-69)/12);
    qa_j=2;
    loop(4,
      qa_phase=states+object_width*(qa_j-1);
      check(abs(qa_phase[0]*srate-qa_hz)<0.01,qa_j==2 ? "Butter" : qa_j==3 ? "Cream" : qa_j==4 ? "Sugar" : "Filo");
      qa_j+=1;
    );
    check(abs(qa_ice_step*srate-qa_hz)<0.01,"Rice");
    qa_cursor=states+object_width*6;
    check(abs(qa_cursor[4]*srate/48000*261.625565-qa_hz)<0.01,"Chocolate");
    pf_midi_event(176,120,0); qa_i+=1;
  );
  // Disconnect absolute Pitch. Full velocity at +12 st doubles A4.
  qa_j=2;
  loop(2,
    qa_r=pastry_row(model,qa_j); qa_r[10]=12;
    check(pastry_try(qa_j,1,0,1) && pastry_try(qa_j,3,midi_velocity,1),"fmWire");
    qa_j+=1;
  );
  rebuild=1; pastry_plan(0); pf_midi_event(144,69,127); render(ceil(srate*0.3));
  qa_s=states+object_width; qa_c=qa_s+object_width;
  qa_a=qa_s[0]; qa_b=qa_c[0]; pastry_tick();
  check(abs((qa_s[0]-qa_a+(qa_s[0]<qa_a))*srate-880)<0.1,"fmSugar");
  check(abs((qa_c[0]-qa_b+(qa_c[0]<qa_b))*srate-880)<0.1,"fmCinnamon");
  pf_midi_event(176,120,0);
  pastry_empty(model);
  // Four pitch sources: exactly 125 of the 625 possible graphs are DAGs.
  loop(4,pastry_add(1););
  qa_i=qa_ok=0;
  loop(625,
    qa_j=1; qa_val=qa_i;
    loop(4, pastry_wire(model,qa_j,1,qa_val%5); qa_val=floor(qa_val/5); qa_j+=1;);
    qa_ok+=trial.pastry_compile(model); qa_i+=1;
  );
  check(qa_ok==125,"forest");
  pastry_empty(model);
  check(pastry_try(15,2,midi_pitch,1) && pastry_try(15,3,midi_gate,1) &&
    !pastry_try(15,2,pastry_bowl(),0) && !pastry_try(15,3,midi_velocity,0),"outTypes");
  pastry_plan(0); gate_seen=0; pf_midi_event(144,69,127); render(8);
  check(abs(export_cv-69/127)<0.001 && gate_seen,"outFirst");
  pf_midi_event(144,48,127); render(8);
  check(abs(export_cv-48/127)<0.001,"outRecent");
  pf_midi_event(128,48,0); render(8);
  check(abs(export_cv-69/127)<0.001,"outReturn");
  pf_midi_event(128,69,0); render(8);
  check(!export_cv && gate_seen,"outPulse");
  gate_seen=0; render(16); check(!gate_seen,"outEnd");
  pf_midi_event(176,120,0);
  pastry_add(2); pastry_add(15);
  check(pastry_try(15,2,1,1) && pastry_try(15,3,2,1),"outWires");
  pastry_plan(0); pf_midi_event(144,60,127); render(ceil(srate*0.05));
  pf_midi_event(128,60,0); render(32);
  check(export_cv>0 && audible[1]==2,"outRelease");
  pastry_move(1,-1); pastry_remove(0); pastry_add(15);
  check(!pastry_input(model,15,3) && pastry_input(model,15,2)==1,"outReuse");
  pf_midi_event(176,120,0);
  pastry_empty(model); selected=13;
);
qa_cap=qa_pick=0; qa_scale=min(gfx_w/974,gfx_h/668);
'''
steps=[
    (0,0,0,'pf_midi_event(144,69,127); check(!render(256) && patch_ok,"empty");'),
    (0,0,0,'check(!pastry_try(15,1,1,0),"missing");'),
    (0,0,0,'selected=pastry_add(1); qa_confirm=1;'),
    (875,83,1,'check(selected==1 && pastry_kind(model,1)==1 && !qa_undo,"replaceMenuCancel"); qa_confirm=2;',5),
    (875,83,1,'check(selected==1 && pastry_kind(model,1)==8 && qa_undo==1,"replaceMenuApply");',5),
    (175,450,1,'check(!pastry_count(model),"replaceMenuClear");'),
    (0,0,0,'selected=pastry_add(20);'),
    (350,170,1,'check(pastry_row(model,1)[9]==2 && qa_undo==1,"harmonics");',3),
    (555,170,1,'check(pastry_row(model,1)[9]==5 && qa_undo==1,"tilt");',2),
    (350,170,1,'check(pastry_row(model,1)[9]==5 && !qa_undo,"cancelShape");'),
    (490,25,1,'check(!pastry_count(model),"clearAlmond");',1),
    (175,83,1,'check(adding,"menu");'),
    (370,385,1,'qa_slice=pastry_row(model,1); check(qa_slice[0]==18 && qa_slice[1]==midi_gate,"sliceAdd");'),
    (603,231,1,'check(qa_slice[7]==4,"scrub");'),
    (385,232,1,'check(qa_slice[7]==1,"loop");'),
    (490,25,1,'check(pastry_input(model,1,3)==midi_pitch && qa_slice[3],"cup");',4),
    (490,25,1,'check(!pastry_count(model),"emptyAgain");',1),
    (175,83,1,''),
    (175,83,1,'check(!adding,"cancel");'),
    (430,270,1,'check(qa_undo==1 && selected==2 && pastry_count(model)==2 && pastry_input(model,2,1)==1 && pastry_input(model,2,2)==midi_gate && !pastry_row(model,1)[3] && pastry_row(model,2)[3] && render(4096)>0.05,"startKeys");'),
    (855,211,1,'check(!pastry_input(model,2,2) && !render(256),"saltOff");',1),
    (55,450,1,'check(model[2]==2 && !pastry_input(model,2,2) && !render(256),"saltOffMove");'),
    (120,350,1,'check(!can_start_keys(),"protectPatch");'),
    (490,25,1,'check(can_start_keys(),"backToInit");',1),
    (730,25,1,'check(!can_start_keys(),"noAutoKeys");'),
    (655,25,1,'check(can_start_keys(),"midiKeys"); pf_midi_event(144,69,127);'),
    (430,410,1,'a=pastry_row(model,1); check(a[0]==1 && pastry_count(model)==1 && !render(256),"sugar");'),
    (505,310,1,'check(a[5]==2,"wave");'),
    (860,330,1,'check(a[3] && render(4096)>0.05,"sound");'),
    (0,0,0,'a[6]=12;'),
    (317,405,1,''),
    (317,405,1,'check(!a[6],"reset");'),
    (828,387,1,'check(model[1]==1 && render(512)>0.05,"routeOut");',1),
    (828,387,1,'check(!model[1] && !render(128),"unroute");',1),
    (0,0,0,'check(pastry_try(15,1,13,1),"mixOut");'),
    (120,350,1,'check(selected==13,"mixer");'),
    (350,180,1,'check(!a[3] && !render(512),"cut");'),
    (350,180,1,'check(a[3] && render(512)>0.05,"restore");'),
    (175,83,1,''),
    (370,177,1,'b=pastry_row(model,2); check(b[0]==2 && b[1]==14,"env");'),
    (175,83,1,''),
    (370,229,1,'c=pastry_row(model,3); check(c[0]==3 && c[2]==14,"vca");'),
    (855,165,1,'check(c[1]==1,"audioMenu");',2),
    (855,211,1,'check(c[2]==2,"cvMenu");',4),
    (862,330,1,'check(c[3] && !pastry_try(3,1,13,1) && c[1]==1,"noLoop");'),
    (120,123,1,''),
    (860,330,1,'check(!a[3] && render(4096)>0.05,"viaVCA");'),
    (175,83,1,''),
    (370,177,1,'d=pastry_row(model,4); check(d[0]==2 && d[5]==4,"env2"); d[5]=900;'),
    (175,83,1,''),
    (370,229,1,'e=pastry_row(model,5); check(e[0]==3 && !e[1] && e[2]==14,"vca2");'),
    (175,83,1,''),
    (140,177,1,'f=pastry_row(model,6); check(f[0]==1 && !f[5],"osc2");'),
    (0,0,0,'check(pastry_try(5,1,6,1) && pastry_try(5,2,4,1) && pastry_try(13,5,5,1),"parallel");'),
    (0,0,0,'render(ceil(srate*0.1)); check(states[object_width+1]>0.99 && states[3*object_width+1]<0.2 && states[3*object_width+1]>0.1,"separate");'),
    (50,450,1,'check(selected==6 && model[6]==6 && e[1]==6,"move");'),
    (100,450,1,'check(model[7]==6 && selected==6,"back");'),
    (0,0,0,'check(pastry_try(1,1,6,1) && !pastry_try(6,2,1,1) && pastry_try(1,2,4,1),"fm");'),
    (0,0,0,'check(pastry_try(2,1,1,0) && !pastry_try(15,1,2,1),"types");'),
    (175,83,1,''),
    (140,177,1,'check(selected==7 && page==1,"page");'),
    (50,450,1,'check(selected==7 && !page && model[7]==7 && model[8]==6 && e[1]==6 && a[1]==6,"crossPage");'),
    (108,450,1,'check(selected==7 && page && model[7]==6 && model[8]==7 && pastry_valid(model),"crossBack");'),
    (108,450,1,'check(selected==7 && page && model[8]==7 && !model[9],"lastRow");'),
    (180,313,1,'check(page==1 && selected==7,"endStop");'),
    (65,313,1,'check(!page && selected==1,"firstPage");'),
    (65,313,1,'check(!page && selected==1,"backPage");'),
    (180,313,1,'check(page && selected==7,"nextPage");'),
    (175,450,1,'check(!pastry_kind(model,7) && selected==13,"drop");'),
    (120,219,1,'check(selected==4,"pick");'),
    (175,450,1,'check(!e[2] && !a[2] && c[2]==2 && a[1]==6,"prune");'),
    (175,83,1,''),
    (140,177,1,'check(selected==4 && d[0]==1 && !d[1] && d[8]==5 && !states[3*object_width+1],"reuse");'),
    (0,0,0,'check(pastry_valid(model) && patch_ok,"valid"); pf_midi_event(176,64,127); pf_midi_event(128,69,0); check(render(2048)>0.02,"pedal");'),
    (0,0,0,'pf_midi_event(176,64,0); render(ceil(srate*0.25)); check(!render(128) && !0[0],"end");'),
    (804,515,1,'check(render(4096)>0.03,"preview"); render(ceil(srate)); check(!preview[0],"tail");'),
    (120,387,1,'check(selected==15,"output");'),
    (855,165,1,'check(!model[1],"off");',1),
    (855,165,1,'check(model[1]==13,"reconnect");',7),
    (0,0,0,'check(ui_light==(gmem[0]==2),"theme");'),
    (120,123,1,'check(selected==1,"first");'),
    (0,0,0,'pastry_empty(model); selected=13; page=0;'),
    (175,83,1,''),
    (140,229,1,'check(a[0]==7 && a[5]==2 && !pastry_try(1,1,14,0),"flour");'),
    (320,165,1,'check(!a[5],"soft");'),
    (862,330,1,'pf_midi_event(144,69,127); check(a[3] && render(4096)>0.001 && states[1]!=0,"noise");'),
    (450,165,1,'check(a[5]==1 && render(512)>0.01,"white");'),
    (585,165,1,'check(a[5]==2 && render(512)>0.01,"air");'),
    (0,0,0,'check(pastry_add(3)==2 && pastry_try(2,1,1,1) && pastry_try(13,2,2,1) && pastry_try(13,1,0,1),"noiseSalt");'),
    (0,0,0,'check(render(512)>0.01 && pastry_add(7)==3,"noise2");'),
    (0,0,0,'render(512); check(states[1]!=states[2*object_width+1],"noiseState");'),
    (175,83,1,''),
    (140,281,1,'check(d[0]==8 && d[4]==75 && d[5]==25 && !d[6] && d[11]==50,"table");'),
    (537,85,1,'check(pastry_tables(model)[3]==2 && pastry_tables(snapshot)[3]==pf_table_bank(table_base,2),"bank");',3),
    (0,0,0,'check(pastry_try(15,1,4,1),"direct");'),
    (0,0,0,'check(render(4096)>0.05,"tableAudio");'),
    (410,165,1,'check(d[7]==1 && !render(512),"slow");'),
    (560,165,1,'check(d[7]==2 && !render(512),"sync");'),
    (320,165,1,'check(!d[7] && render(512)>0.05,"note"); d[5]=88; d[6]=12; d[4]=33;'),
    (579,247,1,''),
    (579,247,1,'check(!d[6],"tune");'),
    (603,388,1,''),
    (603,388,1,'check(d[4]==75,"level");'),
    (315,388,1,''),
    (315,388,1,'check(d[5]==25,"position");'),
    (0,0,0,'check(pastry_add(8)==5 && pastry_try(4,2,pastry_endpoint(5,2),1) && !pastry_try(5,1,4,0),"scan"); e[5]=0; e[7]=1; e[4]=0; d[11]=-50;'),
    (0,0,0,'render(ceil(srate*0.15)); check(coeff[48]>0.6 && states[3*object_width]!=states[4*object_width] && pastry_tables(snapshot)[4]==table_base,"depth"); d[11]=101; check(!pastry_valid(model),"range"); d[11]=50;'),
    (0,0,0,'check(pastry_valid(model) && patch_ok && render(512)>0.05,"mixed");'),
    (0,0,0,'selected=4;'),
    (619,82,1,'check(wave_dialog==pastry_tables(model)+3,"wave dialog");'),
    (563,270,1,'check(editing && published==1 && pastry_tables(snapshot)[3]==user_bank,"user");'),
    (385,78,1,'check(published==2 && d[5]==100 && !e[5],"duplicate");'),
    (591,79,1,'check(!editing,"done");'),
    (88,270,1,'check(!wave_dialog,"close"); selected=5;'),
    (619,82,1,''),
    (92,135,1,'check(pastry_tables(snapshot)[3]==user_bank && pastry_tables(snapshot)[4]==user_bank,"share");'),
    (88,270,1,'pastry_remove(4);'),
    (0,0,0,'check(pastry_tables(snapshot)[3]==user_bank && render(1024)>0.01 && drawing+68<=10485760,"retain");'),
    (0,0,0,'pastry_empty(model); selected=13; page=0; pastry_add(1); pastry_add(2); a[4]=100; b[8]=500;'),
    (175,83,1,''),
    (370,281,1,'check(selected==3 && c[0]==9 && c[6]==2400 && c[7]==15 && !render(512),"sift");'),
    (855,165,1,'check(c[1]==1 && pastry_try(3,1,2,0),"siftIn");',2),
    (862,330,1,'check(c[3] && !pastry_try(3,1,13,0) && render(4096)>0.05,"siftSend"); c[6]=30;'),
    (0,0,0,'render(ceil(srate*0.15)); check(render(2048)<0.005,"low");'),
    (450,165,1,'check(c[5]==1 && render(2048)>0.005,"band");'),
    (570,165,1,'check(c[5]==2 && render(2048)>0.05,"high"); c[4]=0;'),
    (320,165,1,'render(ceil(srate*0.1)); check(!c[5] && abs(signals[3]-signals[1])<0.0001,"dry"); c[4]=100;'),
    (315,388,1,''),
    (315,388,1,'check(c[6]==2400,"cutReset");'),
    (855,211,1,'render(ceil(srate*0.12)); check(c[2]==2 && abs(coeff[38]-9600)<1,"envCut"); c[8]=-2;',4),
    (0,0,0,'render(ceil(srate*0.12)); check(abs(coeff[38]-600)<1,"negative"); c[8]=5; check(!pastry_valid(model),"cutRange"); c[8]=2;'),
    (0,0,0,'check(pastry_add(3)==4 && pastry_try(4,1,3,1) && pastry_try(4,2,2,1) && pastry_try(15,1,4,1) && !pastry_try(3,1,4,0),"siftVca");'),
    (0,0,0,'pf_midi_event(128,69,0); render(ceil(srate*0.03)); check(!0[14] && render(512)>0.01,"release");'),
    (0,0,0,'check(pastry_try(4,1,1,1) && pastry_try(3,1,4,1) && pastry_try(15,1,3,1),"vcaSift");'),
    (0,0,0,'check(render(512)>0.01 && pastry_valid(model),"tailSift");'),
    (0,0,0,'pf_midi_event(176,120,0); pastry_empty(model); selected=13; page=0; pastry_add(2); pastry_add(2); a[7]=80; b[7]=50; a[6]=b[6]=1;'),
    (175,83,1,''),
    (830,177,1,'check(selected==3 && c[0]==10 && !c[5] && c[6]==100 && c[7]==100,"ratio");'),
    (855,165,1,'check(c[1]==midi_gate && qa_undo==1,"ratioInputGate");',4),
    (100,419,1,'check(selected==midi_gate && midi_port==1,"ratioKeyboard");'),
    (828,387,1,'check(c[2]==midi_gate && qa_undo==1,"ratioSendGate");',4),
    (100,188,1,'check(selected==3,"ratioReturn");'),
    (855,211,1,'check(!c[2],"ratioDisconnect");',1),
    (855,165,1,'check(c[1]==1 && !c[2],"inputA");',2),
    (855,211,1,'pf_midi_event(144,69,127); render(ceil(srate*0.1)); check(c[2]==2 && abs(signals[3]-0.4)<0.001,"multiply");',3),
    (450,168,1,'render(1); check(c[5]==1 && signals[3]==1,"addClip");'),
    (580,168,1,'render(1); check(c[5]==2 && abs(signals[3]-0.3)<0.001,"subtract");'),
    (320,202,1,'render(1); check(c[5]==3 && abs(signals[3]-0.5)<0.001,"min");'),
    (450,202,1,'render(1); check(c[5]==4 && abs(signals[3]-0.8)<0.001,"max");'),
    (580,202,1,'render(1); check(c[5]==5 && abs(signals[3]-0.65)<0.001,"mean"); c[6]=-100;'),
    (320,168,1,'render(ceil(srate*0.1)); check(abs(signals[3]+0.4)<0.001,"signed");'),
    (367,393,1,''),
    (367,393,1,'check(c[6]==100 && !pastry_try(15,1,3,0) && !pastry_try(13,3,3,0) && pastry_try(3,2,midi_gate,0) && !pastry_try(15,3,3,0),"ratioCvOut");'),
    (0,0,0,'check(pastry_add(10)==4 && pastry_try(4,1,3,1) && pastry_try(4,2,2,1) && !pastry_try(3,2,4,0),"cascade");'),
    (0,0,0,'render(ceil(srate*0.1)); check(abs(signals[4]-0.2)<0.001,"chain"); d[5]=6; check(!pastry_valid(model),"badOp"); d[5]=0;'),
    (855,211,1,'render(1); check(!c[2] && !signals[3] && !signals[4],"offZero");',1),
    (0,0,0,'pastry_add(1); pastry_add(9); pastry_add(3); e[7]=1; pastry_try(3,2,pastry_endpoint(5,2),1); pastry_try(6,2,3,1); pastry_try(7,2,4,1); check(!pastry_try(5,2,4,0) && !pastry_try(3,1,6,0),"noFeedback");'),
    (0,0,0,'render(ceil(srate*0.15)); check(abs(signals[3]+0.8)<0.002 && coeff[68]<810 && coeff[68]>780,"sweep");'),
    (0,0,0,'pf_midi_event(128,69,0); render(ceil(srate*0.03)); check(!0[0] && !render(128) && pastry_valid(model),"gateTail");'),
    (0,0,0,'pastry_remove(4); check(!c[2] && c[1]==1 && d[1]==3,"pruneRatio");'),
    (0,0,0,'pastry_add(1); e[7]=1; pastry_try(3,2,pastry_endpoint(5,2),1); pf_midi_event(176,120,0); pf_midi_event(144,69,127);'),
    (0,0,0,'render(ceil(srate*0.15)); check(patch_ok && pastry_valid(model),"ratioRecall");'),
    (0,0,0,'pf_midi_event(176,120,0); pastry_empty(model); selected=13; page=0;'),
    (175,83,1,''),
    (600,177,1,'qa_step=pastry_pattern(model,1); check(selected==1 && a[0]==11 && a[5] && qa_step[3]==8,"wafer");'),
    (342,364,1,'check(qa_step[3]==16,"length");',16),
    (342,405,1,'check(!qa_step[4] && !qa_step[11],"clearStep");'),
    (632,206,1,'check(qa_step[19]==1,"lastStep");'),
    (632,206,1,'check(!qa_step[19],"resetStep");'),
    (282,206,1,'check(qa_step[4]==1 && !pastry_try(15,1,1,0) && !pastry_try(1,1,2,0),"stepCV");'),
    (175,83,1,''),
    (830,229,1,'qa_curve=pastry_pattern(model,2); check(selected==2 && b[0]==12 && b[5] && qa_curve[3]==64,"icing");'),
    (335,168,1,'check(!b[5],"icingNote");'),
    (638,302,1,'check(qa_curve[67]==-1 && qa_step[4]==1,"lastPoint");'),
    (0,0,0,'qa_curve[67]=1.1; check(!pastry_valid(model),"badCurve"); qa_curve[67]=-1; qa_step[3]=17; check(!pastry_valid(model),"badStep"); qa_step[3]=16;'),
    (0,0,0,'pastry_add(8); check(pastry_try(3,1,1,1) && pastry_try(3,2,2,1) && pastry_try(13,3,3,1),"patternRoutes");'),
    (0,0,0,'pf_midi_event(144,69,127); check(render(4096)>0.01 && states[object_width]>0,"playPattern"); pf_midi_event(144,72,127); render(1); check(states[voice_width+object_width]<states[object_width] && coeff[28]==0 && signals[2]==-1,"retrigger");'),
    (558,168,1,'coeff[21]=0.5; render(1); check(b[5] && coeff[28]==0.5 && signals[2]==1 && coeff[21]<0.5001,"shared");'),
    (335,168,1,'render(1); check(!b[5] && coeff[28]<0.01 && signals[2]<-0.9,"backNote");'),
    (50,450,1,'check(model[2]==2 && c[2]==2 && qa_curve[67]==-1,"movePattern");'),
    (175,450,1,'check(!c[2] && c[1]==1 && qa_step[3]==16,"removePattern");'),
    (175,83,1,''),
    (830,229,1,'check(selected==2 && qa_curve[67]>-1 && pastry_valid(model) && patch_ok,"reusePattern");'),
    (0,0,0,'pf_midi_event(176,120,0); pastry_empty(model); selected=13; page=0; pastry_add(8); pastry_add(7); pastry_add(11);'),
    (175,83,1,''),
    (370,333,1,'check(selected==4 && d[0]==13 && !d[4] && d[5]==50,"fold");'),
    (855,165,1,'check(d[1]==1,"foldA");',2),
    (855,211,1,'check(d[2]==2,"foldB");',3),
    (862,330,1,'pf_midi_event(144,60,80); check(render(4096)>0.01 && signals[4]==signals[1],"left"); d[4]=100;'),
    (0,0,0,'render(ceil(srate*0.1)); check(abs(signals[4]-signals[2])<0.00001,"right"); d[4]=50;'),
    (855,257,1,'check(pastry_input(model,4,3)==3 && !pastry_try(4,3,14,1) && !pastry_try(4,1,13,1),"foldCV");',6),
    (0,0,0,'render(ceil(srate*0.1)); check(abs(coeff[48]-(0.5+signals[3]*0.5))<0.0001 && pastry_valid(model),"waferMix");'),
    (855,257,1,'render(1); check(pastry_input(snapshot,4,3)==46 && abs(signals[46]-80/127)<0.0001 && abs(coeff[48]-(0.5+40/127))<0.0001,"vel");',8),
    (100,419,1,'check(selected==14 && midi_port==1,"keyboard");'),
    (330,265,1,'check(midi_port==2 && abs(signals[30]-60/127)<0.0001,"key");'),
    (828,387,1,'check(a[1]==30 && !pastry_try(15,1,30,0) && !pastry_try(1,2,17,0),"keySend");',1),
    (330,322,1,'check(midi_port==3,"velocity");'),
    (828,387,1,'check(!pastry_input(model,4,3) && a[1]==30,"velOff");',4),
    (0,0,0,'check(pastry_try(4,3,3,1) && !pastry_try(4,3,62,1) && !pastry_try(4,4,3,1),"badOut");'),
    (100,220,1,'check(selected==4,"pickFold");'),
    (50,450,1,'check(selected==4 && model[4]==4 && pastry_input(model,4,3)==3,"moveFold");'),
    (100,220,1,'check(selected==3,"pickSesame");'),
    (175,450,1,'check(!pastry_input(model,4,3) && d[1]==1 && d[2]==2 && pastry_valid(model),"dropSesame");'),
    (0,0,0,'pastry_add(2); pastry_add(3); pastry_try(5,1,1,1); pastry_try(5,2,3,1); pastry_try(4,1,5,1); check(!pastry_try(5,1,4,1),"foldCycle");'),
    (0,0,0,'render(4096); pf_midi_event(128,60,0); render(ceil(srate*0.015)); check(abs(signals[4]-0.5*(signals[5]+signals[2]))<0.0001 && audible[3],"wiredFold");'),
    (100,185,1,'check(selected==4 && patch_ok && pastry_valid(model),"foldFinal");'),
    (0,0,0,'pastry_empty(model); pastry_add(1); pastry_add(2); pastry_add(3); pastry_add(11); selected=2; pastry_try(3,1,1,1); pastry_try(3,2,2,1); pastry_try(13,3,3,1); pf_midi_event(144,57,127);'),
    (730,25,1,'check(auto_mode && !0[0] && !running && !render(128),"idle");'),
    (804,515,1,'check(running && !render(4096) && !signals[14] && !signals[30] && !signals[46],"noKeys");'),
    (855,165,1,'check(b[1]==4 && !pastry_try(2,1,3,0) && pastry_valid(model),"gateRoute");',4),
    (0,0,0,'coeff[41]=0; check(render(ceil(srate*0.012))>0.01 && signals[2]>0.99,"attack"); coeff[41]=0.125; render(128); check(signals[2]<0.99 && signals[2]>0,"release"); coeff[41]=0.25; render(ceil(srate*0.01)); check(signals[2]>0.99,"again");'),
    (804,515,1,'render(ceil(srate*0.03)); check(!running && !solo[0] && !render(64),"stop"); qa_play=1;'),
    (0,0,0,'coeff[41]=0; check(running && !manual_run && render(4096)>0.01,"transport"); qa_play=0;'),
    (0,0,0,'render(ceil(srate*0.03)); check(!running && !render(64),"transportStop");'),
    (655,25,1,'check(!auto_mode && !render(128),"backMidi"); pf_midi_event(144,57,127); coeff[41]=0; check(render(1024)>0.01,"keyCV"); pf_midi_event(128,57,0); render(ceil(srate*0.25)); check(!0[0] && !render(128),"keyEnd");'),
    (730,25,1,'check(auto_mode && !running && patch_ok,"autoFinal");'),
    (0,0,0,'pastry_empty(model); selected=13; pastry_add(11); pastry_add(1); pastry_add(8); qa_step=pastry_pattern(model,1); qa_step[4]=0.1; check(pf_snap_note(61,0,2741)==62 && pf_snap_note(60.99,0,2741)==60 && pf_snap_note(60.5,0,4095)==61,"tie"); check(pf_snap_note(-20,1,1193)==1 && pf_snap_note(130,0,1193)==127 && pf_snap_note(128,1,1193)==126,"edges");'),
    (175,83,1,''),
    (830,281,1,'check(selected==4 && d[0]==14 && d[7]==60 && d[8]==12,"pearlAdd");'),
    (855,165,1,'check(d[1]==1 && !pastry_try(15,1,4,0) && !pastry_try(4,1,14,0),"pearlType");',2),
    (410,168,1,'check(d[5]==1,"major");'),
    (100,156,1,'check(selected==2 && pastry_try(13,2,2,1),"sugarPitch");'),
    (804,515,1,'check(render(1024)>0.001 && !b[7],"unpatchedNote");'),
    (855,165,1,'coeff[11]=0; check(b[1]==4 && !pastry_try(4,1,2,0) && render(512)>0.01 && coeff[48]==62 && abs(pf_cv_note(signals[4])-62)<0.0001,"pearlOut");',5),
    (100,220,1,'check(selected==4,"returnTapioca");'),
    (600,168,1,'coeff[11]=0; render(1); check(d[5]==3 && coeff[48]==60,"scaleChange");'),
    (320,240,1,'coeff[11]=0; render(1); check(d[6]==1 && coeff[48]==61,"rootChange");'),
    (100,188,1,'check(selected==3 && pastry_try(3,1,4,1),"toTable");'),
    (0,0,0,'coeff[11]=0; qa_state=states+voice_width*voices; qa_state[object_width]=qa_state[2*object_width]=0; render(1); check(!c[7] && abs(qa_state[object_width]*srate-277.18263)<0.01 && qa_state[object_width]==qa_state[2*object_width],"unison");'),
    (655,25,1,'pastry_try(2,1,30,1);'),
    (0,0,0,'pf_midi_event(144,69,100); render(1); check(abs(states[object_width]*srate-440)<0.01,"keyAbsolute"); pf_midi_event(144,57,100); render(1); check(abs(states[voice_width+object_width]*srate-220)<0.01,"keyOctave"); pf_midi_event(176,120,0);'),
    (100,220,1,'check(pastry_valid(model) && patch_ok,"finalPitch");'),
    (0,0,0,'pastry_empty(model); selected=13; page=0; pastry_add(11); qa_step=pastry_pattern(model,1); qa_step[4]=0.6; qa_step[5]=-0.4;'),
    (175,83,1,''),
    (600,229,1,'check(selected==2 && b[0]==15 && b[5]==1 && b[6]==0.5 && b[7]==50,"whisk");'),
    (340,168,1,'check(!b[5],"local"); pf_midi_event(144,60,100); render(1); check(signals[2]==1,"open"); states[object_width]=0.5; render(1); check(!signals[2],"width"); pf_midi_event(176,120,0);'),
    (559,168,1,'check(b[5],"song");'),
    (175,83,1,''),
    (600,281,1,'check(selected==3 && c[0]==16 && !c[5],"cutter");'),
    (855,165,1,'check(c[1]==2 && !pastry_try(15,1,3,0),"cutIn");',3),
    (175,83,1,''),
    (830,333,1,'check(selected==4 && d[0]==17 && d[5]==1,"sprinkle");'),
    (855,165,1,'check(d[1]==1,"holdInput");',2),
    (855,211,1,'check(d[2]==3 && !pastry_try(3,2,4,0) && !pastry_try(13,4,4,0),"holdClock");',4),
    (730,25,1,''),
    (804,515,1,'coeff[11]=coeff[21]=0; render(1); check(signals[3]==1 && signals[4]==0.6,"capture"); coeff[11]=0.125; render(1); check(signals[1]==-0.4 && signals[4]==0.6,"sustain"); coeff[21]=0.5; render(1); check(!signals[3] && signals[4]==0.6,"fall"); coeff[21]=0; render(1); check(signals[4]==-0.4,"rise");'),
    (330,165,1,'coeff[21]=0; render(1); qa_value=signals[4]; render(128); check(!d[5] && abs(qa_value)<=1 && signals[4]==qa_value,"random");'),
    (560,165,1,'coeff[21]=0.7; render(1); check(!signals[4],"clearHeld");'),
    (100,186,1,'check(selected==3 && pastry_try(3,2,1,1),"ref");'),
    (560,165,1,'coeff[21]=0.7; coeff[11]=0; render(1); check(c[5] && signals[3] && signals[4]==0.6,"below"); c[6]=-60;'),
    (0,0,0,'coeff[21]=0.7; coeff[11]=0; render(1); check(!signals[3] && !pf_compare(0,0,0) && !pf_compare(0,0,1),"equal"); c[6]=0;'),
    (804,515,1,'check(!running && pastry_valid(model) && patch_ok,"triggers");'),
    (100,220,1,'check(selected==4 && d[2]==3,"finalHold");'),
    (490,25,1,'check(!pastry_count(model) && !slider3 && patch_ok,"init");',1),
    (490,25,1,'check(qa_undo==1,"oneFactory"); check(pastry_valid(model) && patch_ok && selected==4 && pastry_input(model,4,3)==3 && pastry_check_links(model)==2,"swirl");',3),
    (804,515,1,'check(!qa_undo,"noAuditionUndo"); check(render(4096)>0.001,"swirlAudio");'),
    (490,25,1,'check(pastry_valid(model) && patch_ok && selected==1 && pastry_check_links(model)==4,"keys");',2),
    (804,515,1,'check(render(4096)>0.001 && a[5]==25 && pastry_row(snapshot,1)[5]>47 && pastry_row(snapshot,3)[6]>600,"keysAudio");'),
    (682,515,1,'check(macro_arm==8,"arm");'),
    (315,388,1,'qa_link=pastry_link(model,1,5); check(qa_undo==1,"oneLink"); check(!macro_arm && qa_link[0]==8 && qa_link[1]==64,"assign"); slider11=100;'),
    (0,0,0,'check(pastry_row(snapshot,1)[5]==89 && a[5]==25,"macroMax"); qa_link[1]=-60;'),
    (0,0,0,'check(!pastry_row(snapshot,1)[5] && a[5]==25,"negativeClamp");'),
    (108,450,1,'check(model[3]==1 && qa_link[0]==8,"macroMove");'),
    (710,515,1,'check(targets_macro==8 && !qa_undo && macro_count(8)==1,"targets");'),
    (420,130,1,'check(!targets_macro && selected==1 && focus_id==1 && focus_cell==5 && qa_link[1]==-60 && !qa_undo,"jumpMoved");'),
    (806,607,1,'check(qa_undo==1 && !qa_link[0] && !qa_link[1] && !macro_count(8),"unlink");'),
    (59,515,1,''),
    (315,388,1,'check(qa_link[0]==1 && qa_link[1]==25,"newDepth");'),
    (148,515,1,'qa_link[1]=0;'),
    (315,388,1,'check(qa_link[0]==2 && !qa_link[1],"zeroDepth");'),
    (177,515,1,'check(macro_count(2)==3 && targets_macro==2 && !qa_undo,"zeroListed");'),
    (420,209,1,'check(selected==1 && focus_cell==5 && !qa_undo,"zeroJump");'),
    (175,450,1,'check(!qa_link[0] && pastry_add(8)==1 && !qa_link[0],"macroReuse");'),
    (490,25,1,'check(!pastry_count(model) && !pastry_check_links(model) && !slider11,"reset");',1),
    (490,25,1,'check(pastry_check_links(model)==4 && patch_ok,"recall"); qa_bad=pastry_link(model,1,7); qa_bad[0]=1; qa_bad[1]=50; check(pastry_check_links(model)==4 && !qa_bad[0],"ignoreChoice");',2),
    (710,515,1,'check(targets_macro==8 && !macro_count(8),"emptyTargets");'),
    (887,85,1,'check(!targets_macro && !qa_undo,"closeTargets"); qa_i=0; loop(8,qa_id=pastry_add(8); pastry_bind(qa_id,5,1,-20); qa_i+=1;);'),
    (88,515,1,'check(targets_macro==1 && macro_count(1)==10,"manyTargets");'),
    (592,458,1,'check(targets_page==1 && !qa_undo,"pageTargets");'),
    (427,170,1,'check(page==1 && selected==12 && focus_id==12 && focus_cell==5 && !qa_undo,"jumpLast");'),
    (88,515,1,''),
    (490,25,1,'check(!targets_macro && !targets_page && macro_count(1)==2,"resetTargets");',2),
    (537,85,1,'check(pastry_tables(model)[0]==5 && pastry_check_links(model)==4,"cake");',6),
]
if wide:
    src=common+'''
  check(qa_n==64 && pastry_ports()==387 && pastry_fixed()==834,"wide");
  loop(63,pastry_add(1);); pastry_add(2);
  check(pastry_input(model,64,1)==66 && pastry_valid(model),"defaultGate");
  model[65]=32; check(!pastry_valid(model),"highDuplicate"); model[65]=64;
  pastry_remove(63); pastry_add(1);
  check(pastry_try(64,1,midi_pitch,1) && pastry_try(64,2,midi_velocity,1) &&
    pastry_try(65,64,64,1) && !pastry_try(65,65,65,1),"lastRoute");
  selected=65;
);
qa_cap=qa_pick=0; qa_scale=min(gfx_w/974,gfx_h/668);
'''
    steps=[
        (0,0,0,'pf_midi_event(144,69,127); check(patch_ok && count==65 && render(1024)>0.001,"lastAudio");'),
        *[(615,465,1,f'check(mix_page=={i},"mixPage");') for i in range(1,6)],
        (490,215,1,'check(!pastry_row(model,64)[3],"mixOff");'),
        (490,215,1,'check(pastry_row(model,64)[3],"mixOn");'),
        *[(195,313,1,f'check(selected=={6*i+1},"listPage");') for i in range(1,11)],
        (80,218,1,'check(selected==64,"selectLast");'),
        (0,0,0,'check(pastry_valid(model) && patch_ok,"end");'),
    ]
checks=[]
if not wide:
    # One uninterrupted gesture, including a no-op press and two movements.
    frame=6+len(steps)*3
    for offset,(y,cap) in enumerate([(388,1),(388,0),(388,0),(388,1),(360,1),(340,1),(340,0),(340,0)]):
        src+=f'qa_frame=={frame+offset} ? (qa_x=315*qa_scale; qa_y={y}*qa_scale; qa_cap={cap}; ui_candidate=0;);\n'
        checks.append(f'qa_frame=={frame+offset} ? check(qa_undo=={int(offset==6)},"drag{offset}");')
    # Leave the target list visible for a visual check in the FX window.
    src+=f'qa_frame=={frame+10} ? (qa_x=88*qa_scale; qa_y=515*qa_scale; qa_cap=1;);\n'
    checks.append(f'qa_frame=={frame+11} ? check(targets_macro==1 && !qa_undo,"previewTargets");')
for i,(x,y,cap,test,*pick) in enumerate(steps):
    frame=6+i*3
    src+=f'qa_frame=={frame} ? (qa_x={x}*qa_scale; qa_y={y}*qa_scale; qa_cap={cap}; qa_pick={pick[0] if pick else 0};);\n'
    if test: checks.append(f'qa_frame=={frame} ? ({test});')
src+='qa_undo=0;\n'+panel+'\n'+block+'\n'+'\n'.join(checks)+'''
ui_ink(); sprintf(#result,"QA %d/%d   Fail%s",qa_pass,qa_total,#fail);
ui_text(362,26,#result,3,1);
'''
trial = LocalProject('PastryQA')
trial.muted('PastryQA', [trial.block('patisserie-wide-check.jsfx' if wide else 'patisserie-check.jsfx', src)])
