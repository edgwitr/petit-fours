"""Open printed project in a new REAPER tab. Save and reopen, then --clean."""
from native_source import fx, host_sections
from native_source import probe_source
from pathlib import Path
import sys, tempfile, wave, struct

fixture=fx/'tiramisu-check.jsfx'
title='desc:Tiramisu QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(title):
        fixture.unlink()
    sys.exit()
if '--undo' in sys.argv:
    src=probe_source((fx/'tiramisu.jsfx').read_text(), title)
    src=src.replace('tir_panel();', """qa_frame+=1;
qa_frame==60 ? (ui_click=1; ui_x=990; ui_y=220; cuts[0]=36;);
tir_panel();""")
    with fixture.open('x') as f:f.write(src)
    from probe_project import project as make_project
    song=make_project('tiramisu.jsfx')
    project=Path(tempfile.mkdtemp(prefix='TirUndo-'))/'TirUndo.RPP'
    project.write_text(song.replace('tiramisu.jsfx',fixture.name).replace('MAINSEND 1','MAINSEND 0'))
    print(project)
    sys.exit()
folder=Path(tempfile.mkdtemp(prefix='Tir-'))
with wave.open(str(folder/'coffee.wav'),'wb') as wav:
    wav.setparams((2,2,32000,0,'NONE',''))
    wav.writeframes(struct.pack('<hh',24576,-8192)*256)
(folder/'linked.wav').write_bytes((folder/'coffee.wav').read_bytes())
with wave.open(str(folder/'long.wav'),'wb') as wav:
    wav.setparams((2,2,48000,0,'NONE',''))
    wav.writeframes(struct.pack('<hh',16384,-8192)*576000)
src=probe_source(host_sections(fx/'tiramisu.jsfx'), title)
src=src.replace('gmem=PetitFoursTheme','gmem=PetitFoursTiramisuQA')
src=src.replace("import link-panel.jsfx-inc","").replace("@init",(fx/"link-panel.jsfx-inc").read_text()+chr(10),1)
src=src.replace('import panel.jsfx-inc','').replace('@init',(fx/'panel.jsfx-inc').read_text()+'\n',1)
src=src.replace('mouse_', 'qa_')
src=src.replace('gfx_showmenu(items)','qa_menu')
head,gui=src.split('@gfx 1080 720')
src=head.split('@block')[0]+'''@block
@sample
spl0=spl1=0;
@gfx 1080 720
function test(ok,tag) (
  total+=1;
  ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,tag););
);
qa_wheel=qa_menu=qa_cap=qa_x=qa_y=0;
!frame ? (
  attack=pf_env_attack(3); release=pf_env_release(180); target=gain;
  read_at=write_at=events; tir_block();
  tir_tape(2)[0] ? (
    test(tir_play(plan,31)[1]==20 && tir_play(plan,31)[2]==3,"playback");
    test(tir_touch(plan,31)[1]>0 && tir_touch(plan,31)[0]==1 && !tir_play(plan,31)[0],"touch");
    test(model[1]==32 && tir_refs(model,2)==30,"restore");
    test(tir_row(plan,31)[0]==10 && tir_tape(10)[0]==57600,"glass");
    test(tir_tape(2)[1]==32000 && tir_channels(2)[0]==2 && tir_tape(2)[512]==0.75 && tir_tape(2)[513]==-0.25,"pcm");
    tir_note(0,0,90,0); test(abs(readers[5]-32000/srate*pf_semitones(-60))<0.00001,"rate");
    test(tir_meta(model,32)[1]==4 && tir_meta(model,32)[2]==-12,"links");
    test(tir_row(model,32)[0]==3 && tir_row(model,32)[6]==64,"trim");
    fd=file_open("FOLDER/linked.wav");
    fd>=0 ? (
      file_close(fd);
      test(tir_mode(3)[0]==1 && tir_tape(3)[2]==0.75 && tir_tape(3)[3]==-0.25,"linked");
    ) : (
      test(tir_mode(3)[0]==2 && !tir_row(plan,32)[0],"offline");
      relink=3; test(!tir_stage("FOLDER/coffee.wav",32,0),"relink"); tir_block();
      test(tir_mode(3)[0]==1 && tir_row(plan,32)[6]==64,"recovered");
    );
    frame=100;
  ) : (
    test(model[1]==3 && tir_refs(model,1)==3,"factory");
    strcpy(902,"FOLDER/coffee.wav"); tir_mode(2)[0]=2;
    tir_channels(2)[0]=1; tir_tape(2)[0]=256; tir_tape(2)[1]=32000;
    rebind=1; tir_block(); test(tir_mode(2)[0]==2,"channel mismatch");
    qa_time=time_precise();
    test(!tir_stage("FOLDER/long.wav",1,0),"long"); tir_block();
    qa_ms=1000*(time_precise()-qa_time);
    test(tir_tape(2)[0]==576000 && tir_tape(2)[1152001]==-0.25,"last");
    tir_factory(model,2); revision+=1; tir_block();
    tir_event(144,59,127); test(0[6]==1 && readers[11]==1,"low");
    tir_event(144,60,89); test(16[6]==1 && tir_first(16)[11]==2,"soft");
    tir_event(144,60,90); test(32[6]==2 && tir_first(32)[11]==2 && tir_first(32)[tir_reader_size()+11]==3,"hard");
    test(abs(tir_first(32)[5]-48000/srate)<0.00001,"pitch");
    loop(500,tir_sample(); peak=max(peak,abs(spl0));); test(peak>0.01 && peak<1,"audio");
    tir_event(176,64,127); tir_event(128,60,0);
    test(!16[11] && 32[11] && 16[0]!=4,"repeat");
    tir_event(176,64,0); test(16[0]==4 && 32[0]!=4,"pedal");
    panic=1; tir_block(); j=0;
    loop(8,tir_event(144,60+j,100); j+=1;);
    test(112[6]==2 && 112[1]==67,"chord");
    tir_event(144,70,100); test(0[1]==70 && 0[6]==2,"steal");
    test(pf_next_cell<=__memtop(),"capacity");
    tir_event(144,60,110); tir_event(128,60,0);
    test(16[11] && 16[0]!=4,"stolen key");
    tir_event(128,60,0); test(16[0]==4,"new key");
    panic=1; tir_block();
    tir_row(plan,1)[3]=80;
    tir_event(144,55,60); tir_event(144,55,100); tir_event(144,55,0);
    test(0[11] && 0[0]!=4,"silent hit");
    tir_event(128,55,0); test(0[0]==4,"audible hit");
    tir_factory(model,4); revision+=1; panic=1; tir_block();
    tir_event(144,60,99); qa_stamp=follow_stamp;
    preview=60+128*99; tir_block();
    test(hits[1]==1 && follow_stamp==qa_stamp,"preview first");
    tir_event(144,60,99); test(hits[1]==2 && follow_id==2,"midi second");
    preview=60+128*99; tir_block(); test(hits[1]==2,"preview second");
    panic=1; tir_block();
    preview=60+128*99; tir_block(); test(hits[1]==1,"preview reset");
    preview=-1; tir_block();
    test(tir_choose(60,99,turns)==2 && hits[0]==4 && hits[1]==1,"rr1");
    test(tir_choose(60,99,turns)==2 && hits[1]==2,"rr2");
    test(tir_choose(61,99,turns)==2 && hits[1]==1,"key turn");
    test(tir_choose(60,99,turns)==2 && hits[1]==3,"rr3");
    test(tir_choose(60,99,turns)==2 && hits[1]==1,"cycle");
    tir_row(plan,2)[3]=110;
    test(tir_choose(60,99,turns)==2 && hits[1]==3,"skip");
    tir_note(60,0,99,0); loop(32000,tir_sample(););
    test(0[6]==2 && readers[0] && readers[7]==3840,"sustain");
    tir_event(128,60,0); loop(ceil(0.5*srate),tir_sample();); test(!0[0],"release");
    tir_factory(model,5); revision+=1; panic=1; tir_block();
    test(tir_valid_map(plan),"affogato");
    test(tir_choose(60,72,turns)==4,"four layers");
    tir_event(144,60,72); loop(240,tir_sample(););
    qv=tir_reader_size(); qoff=readers+3*qv;
    test(0[6]==4 && qoff[12]==2 && !qoff[4],"armed");
    test(abs(readers[8]^2+readers[qv+8]^2+readers[2*qv+8]^2-1)<0.0001,"power");
    tir_event(176,64,127); tir_event(128,60,0); tir_sample();
    test(!qoff[4],"wait");
    tir_event(176,64,0); tir_sample();
    test(qoff[4]>0 && qoff[12]==1 && readers[13]==4 && readers[qv+13]!=4,"key up");
    loop(ceil(0.42*srate),tir_sample(););
    test(!readers[0] && !qoff[0] && readers[qv] && 0[0],"one shot");
    loop(ceil(0.88*srate),tir_sample();); test(!0[0],"finished");
    tir_event(144,60,72); tir_event(176,120,0); tir_sample(); test(!0[0],"silence");
    tir_factory(model,1); revision+=1; panic=1; tir_block();
    xfade=tir_touch(model,1); xfade[1]=xfade[2]=48; xfade[3]=xfade[4]=35;
    tir_add(model,1,1,20); next_fade=tir_touch(model,2);
    test(xfade[1]==20 && !xfade[2] && !next_fade[1] && next_fade[2]==48 && next_fade[3]==35,"edges");
    tir_add(model,2,3,72);
    test(!next_fade[4] && !tir_touch(model,3)[3] && tir_touch(model,3)[4]==35,"vel seam");
    test(pf_zone_fade(71,1,71,next_fade[3],next_fade[4])==1 &&
         pf_zone_fade(72,72,127,tir_touch(model,3)[3],tir_touch(model,3)[4])==1,"gain");
    tir_factory(model,1); revision+=1; tir_block();
    probe[0]=72; probe[1]=111;
  );
);
frame+=1;
frame==1 ? (qa_cap=1; qa_x=980; qa_y=225;);
frame==3 ? (qa_cap=1; qa_x=980; qa_y=264;);
frame==5 ? (qa_cap=1; qa_x=923; qa_y=74;);
frame==7 ? (qa_cap=1; qa_x=272; qa_y=361;);
frame==9 ? (qa_cap=1; qa_x=1008; qa_y=74;);
frame==11 ? (qa_cap=1; qa_x=1030; qa_y=700;);
frame==13 ? (qa_cap=1; qa_x=74; qa_y=430;);
frame==15 ? (qa_cap=1; qa_x=985; qa_y=192;);
frame==17 ? (qa_cap=1; qa_x=868; qa_y=225;);
frame==18 ? (qa_cap=1; qa_x=868; qa_y=215;);
frame==20 ? (qa_cap=1; qa_x=30; qa_y=532;);
frame==21 ? (qa_cap=1; qa_x=158; qa_y=532;);
frame==23 ? (qa_cap=1; qa_x=500; qa_y=24;);
frame==24 ? (qa_cap=1; qa_x=500; qa_y=8;);
frame==26 ? (qa_cap=1; qa_x=721; qa_y=78;);
frame==28 ? (qa_cap=1; qa_x=292; qa_y=655;);
frame==30 ? (qa_cap=1; qa_x=598; qa_y=180;);
frame==32 ? (qa_cap=1; qa_x=755; qa_y=320;);
frame==34 ? (qa_cap=1; qa_x=675; qa_y=220;);
frame==36 ? (qa_cap=1; qa_x=598; qa_y=250;);
frame==38 ? (qa_cap=1; qa_x=598; qa_y=220;);
frame==40 ? (qa_cap=1; qa_x=597; qa_y=74;);
frame==42 ? (qa_cap=1; qa_x=637; qa_y=201;);
frame==44 ? (qa_cap=1; qa_x=151; qa_y=174;);
frame==46 ? (qa_cap=1; qa_x=980; qa_y=310;);
frame==48 ? (qa_cap=1; qa_x=843; qa_y=448;);
frame==50 ? (qa_cap=1; qa_menu=5; qa_x=910; qa_y=448;);
frame==52 ? (qa_cap=1; qa_menu=4; qa_x=1000; qa_y=448;);
frame==54 ? (qa_cap=1; qa_menu=2; qa_x=860; qa_y=485;);
frame==56 ? (qa_cap=1; qa_x=866; qa_y=546;);
frame==57 ? (qa_cap=1; qa_x=866; qa_y=521;);
frame==58 ? (qa_cap=1; qa_x=597; qa_y=74;);
frame==60 ? (qa_cap=1; qa_x=246; qa_y=72;);
frame==62 ? (qa_wheel=120; qa_x=220; qa_y=125;);
frame==64 ? (qa_cap=1; qa_x=310; qa_y=73;);
frame==66 ? (tir_event(144,0,65); tir_event(144,24,104); tir_sample(););
frame==68 ? (tir_event(144,123,80); tir_sample(););
frame==70 ? (qa_cap=1; qa_x=245; qa_y=73;);
frame==72 ? (qa_cap=1; qa_x=620; qa_y=155;);
frame==74 ? (tir_event(144,1,84); tir_sample(););
frame==76 ? (qa_cap=1; qa_x=210; qa_y=73;);
// U in the fixture performs exactly one drag through the production editor.
gfx_getchar()==117 ? undo_drag=1;
undo_drag==1 ? (qa_cap=1; qa_x=30; qa_y=550;);
undo_drag==2 ? (qa_cap=1; qa_x=86; qa_y=550;);
undo_drag ? (undo_drag+=1; undo_drag>3 ? undo_drag=0;);
qa_x*=min(gfx_w/1080,gfx_h/720); qa_y*=min(gfx_w/1080,gfx_h/720);
'''+gui+'''
tir_block();
frame==2 ? test(selected==2 && tir_row(plan,1)[2]==59,"key");
frame==4 ? test(selected==3 && tir_row(plan,3)[3]==90,"velocity");
frame==6 ? test(selected==4 && tir_mix(plan,4)[0]==-12,"layer");
frame==7 ? test(128[0]==1 && 128[6]==2 && 128[1]==60,"preview");
frame==8 ? test(128[0]==4,"stop");
frame==10 ? (
  test(model[1]==3,"remove");
  loop(3,tir_add(model,3,0,0););
  test(!tir_add(model,3,0,0) && model[1]==6,"depth");
  test(!tir_stage("FOLDER/coffee.wav",3,0),"load"); tir_block();
  tir_listen(2); loop(80,tir_sample(););
  test(spl0>0 && abs(spl0+3*spl1)<0.00001,"stereo");
  probe_v=tir_first(128);
  pf_sampler_start(probe_v,tir_tape(2)+2,8,2,1);
  pf_sampler_loop(probe_v,2); probe_v[4]=7;
  tir_tape(2)[16]=0.25;
  qa_gen.pf_sampler_tick(probe_v,1);
  test(qa_gen.left==0.5 && qa_gen.right==-0.25 && probe_v[4]==2,"xfade");
  tir_tape(2)[16]=0.75; qa_gen.pf_sampler_tick(probe_v,101);
  test(probe_v[4]>=2 && probe_v[4]<8,"wrap");
  test(tir_refs(model,1)==5 && tir_refs(model,2)==1,"shared");
  test(tir_stage("FOLDER/missing.wav",3,0)==4 && !pending,"missing");
  tir_factory(model,1); tir_row(model,1)[0]=2;
  j=1; loop(31,tir_add(model,j,1,j); j+=1;);
  test(tir_valid_map(model) && model[1]==32 && !tir_add(model,32,1,32),"full");
  revision+=1; sliderchange(-1);
);
frame==12 ? test(slider4==1,"light");
frame==14 ? (
  test(!notice && cuts[1]==90,"fixed");
  saved_rev=revision;
);
frame==16 ? test(cuts[1]==probe[1] && cuts[0]==60 && revision==saved_rev,"capture");
frame==19 ? test(cuts[0]==70 && revision==saved_rev,"drag");
frame==22 ? test(tir_row(plan,3)[6]==64 && revision==saved_rev+1,"wave");
frame==25 ? test(slider2>3 && !ui_active,"amp");
frame==27 ? (
  test(sources_tab,"tab");
  test(!tir_stage("FOLDER/linked.wav",32,1),"second"); tir_block(); tir_select(32);
  tir_row(model,32)[6]=64;
  pf_link_set(tir_meta(model,32)+1,4,-12,0); slider8=100;
  revision+=1; panic=1; tir_block();
  tir_note(60,0,90,0); test(abs(readers[8]-pf_gain(-12))<0.0001,"macro");
  test(tir_remove(plan,1) && tir_meta(plan,31)[0]==32 && tir_meta(plan,31)[1]==4,"stable");
  revision+=1;
);
frame==29 ? (
  test(tir_mode(3)[0]==1 && !tir_mode(2)[0],"mixed"); sliderchange(-1);
);
frame==29 ? (saved_rev=revision; panic=1; tir_block(););
frame==30 || frame==36 || frame==38 ? (
  expected=frame==30?9:frame==36?11:10;
  test(tir_first(128)[3]==tir_tape(expected)+2 && !tir_first(128)[11],"listen");
  peak=0; loop(4096,tir_sample(); peak=max(peak,abs(spl0)););
  test(peak>0.005 && peak<1,"audible");
);
frame==31 ? test(revision==saved_rev && selected==32 && tir_row(model,32)[0]==3,"isolated");
frame==33 ? (test(selected==1 && revision==saved_rev,"refs"); tir_select(31););
frame==35 ? test(tir_row(plan,31)[0]==10 && tir_refs(plan,2)==30 && tir_valid_map(model),"assign");
frame==43 ? test(!sources_tab && selected==32,"list");
frame==45 ? test(selected==31 && probe[0]==30,"map");
frame==53 ? test(tir_play(plan,31)[0]==1 && tir_play(plan,31)[1]==20 && tir_play(plan,31)[2]==3,"controls");
frame==59 ? test(tir_touch(plan,31)[0]==1 && !tir_play(plan,31)[0] && tir_touch(plan,31)[1]>0,"mode");
frame==61 ? test(key_w==8 && map_end-map_start==64,"zoom");
frame==63 ? test(map_start==0,"scroll");
frame==67 ? test(selected==25 && page==2 && tir_lit(1) && tir_lit(25),"chord view");
frame==69 ? test(selected==32 && page==3 && map_end==128,"follow");
frame==75 ? test(!follow && selected==31 && map_start<=30,"manual");
frame==77 ? test(key_w==4 && !map_start,"reset");
frame==79 ? (
  follow=1; relink=2; tir_event(144,5,93);
);
frame==80 ? (test(selected==31,"edit lock"); relink=follow=0;);
gfx_set(0,0,0); gfx_rect(0,0,gfx_w,48);
gfx_set(1,1,1); gfx_x=10; gfx_y=10; gfx_setfont(2);
gfx_printf("Tiramisu QA %d/%d    %d Hz   %.2f ms   %d cells   Fail%s",passed,total,srate,qa_ms,pf_next_cell,#errors);
'''
with fixture.open('x') as f:
    f.write(src.replace('FOLDER',folder.as_posix()))
project=folder/'PFTir.RPP'
project.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW 1\n      LASTSEL 0\n'+
    ''.join('      BYPASS 0 0 0\n      <JS "petit-fours/'+name+'.jsfx" ""\n        -\n      >\n      WAK 0 0\n' for name in ('tiramisu-check','tiramisu'))+'    >\n  >\n>\n')
print(project)
