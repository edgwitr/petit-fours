"""Open in REAPER, inspect all three FX, save and reopen. Use --swap PATH
on the printed project (96 kHz). With --drop use a new project, check Embedded 1,
save and reopen for Saved 1. Move Walls.wav away and verify the embedded IR still plays.
Use --drop --list to simulate returning to the file list. Expect List 1 and the existing IR until a replacement succeeds.
For a normal run, inspect the automatic reload in each QA. Close before --clean."""
from native_source import fx, host_sections
from pathlib import Path
import sys, struct, tempfile, wave

names=('ganache','assort','charlotte')
def sound(folder,swap):
    with wave.open(str(folder/'Walls.wav'),'wb') as wav:
        wav.setparams((2,2,96000,0,'NONE',''))
        wav.writeframes(struct.pack('<hh',8192,4096)+bytes(4*95998)+
                        struct.pack('<hh',-4096 if swap else 4096,-8192))

if '--swap' in sys.argv:
    folder=Path(sys.argv[-1]).resolve().parent
    assert folder.name.startswith('Walls-') and (folder/'Walls.wav').is_file()
    sound(folder,True)
    (folder/'reload').touch()
    sys.exit()
folder=Path(tempfile.mkdtemp(prefix='Walls-')) if '--clean' not in sys.argv else None
drops='--drop' in sys.argv
blocks=[]
for name,num in zip(names,(5,12,15)):
    path=fx/f'{name}-walls-check.jsfx'
    header='desc:Walls QA '+name
    if not folder:
        if path.exists() and path.read_text().startswith(header):path.unlink()
        continue
    src=header+'\n'+host_sections(fx/(name+'.jsfx')).split('\n',1)[1]
    src,gui=src.split('@gfx ')
    if not drops:
        src=src.replace(f'file_open(slider{num})',f'file_open("{folder}/Walls.wav")')
    if name!='ganache':
        src=src.replace('@block','''@block
!qa_ready ? (
  qa_ready=1;
  qa_restored=patch[8]==47 && patch[20]==47 && patch[1]==1;
  !qa_restored ? (
    pf_box_patch(patch,4);
    pf_lane_add(patch,patch+296,47); pf_lane_add(patch,patch+302,47);
    patch[1]=1; patch[10]=patch[22]=patch[16]=patch[28]=1;
    patch[13]=patch[25]=2/3; sliderchange(-1);
  );
);''')
        if drops:
            src=src.replace('patch[10]=patch[22]=patch[16]', 'patch[16]')
        sources='src' if name=='assort' else 'fx_src'
        state='state' if name=='assort' else 'fx_state'
        src=src.replace('pdc_bot_ch=0;',f'''!qa_plan ? (
  qa_plan=1; qa_a=patch[10]; qa_b=patch[22]; patch[10]=patch[22]=0;
  pf_box_plan(patch,{state},{sources}); qa_wrong={state}[13];
  patch[22]=1; patch[21]=1;
  pf_box_plan(patch,{state},{sources}); qa_wrong+={state}[13];
  patch[21]=0; pf_box_plan(patch,{state},{sources}); qa_wrong+=!{state}[13];
  patch[10]=qa_a; patch[22]=qa_b;
);
pdc_bot_ch=0;''')
    else:
        src=src.replace('@block','@block\nqa_restored=slider1==1;')
    src=src.replace('@block',f'''@block
!qa_swapped && pf_ir_length && qa_i>=pf_ir_length && (qa_poll+=1)%64==0 ? (
  qa_fd=file_open("{folder}/reload");
  qa_fd>=0 ? (file_close(qa_fd); qa_swapped=1; pf_ir_read_list(););
);''')
    src=src.replace('@sample','''@sample
qa_version!=pf_ir_version ? (
  qa_version=pf_ir_version; qa_i=qa_err=0;
);
spl0=spl1=!qa_i;
''').replace('yl=sum_l*out_gain*0.42; yr=sum_r*out_gain*0.42;','yl=yr=!qa_i;')
    if name=='charlotte':
        src+='\nspl0=yl; spl1=yr;\n'
    src+='''
qa_i<pf_ir_length ? (
  qa_err=max(qa_err,pf_peak(spl0-pf_ir_pool()[qa_i],spl1-pf_ir_pool()[qa_i+pf_ir_length]));
  qa_last=spl0; qa_i+=1;
);
spl0=spl1=0;
@gfx 690 175
gfx_set(0.09,0.08,0.09); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,0.93,0.83); gfx_setfont(1,"Arial",17);
gfx_x=12; gfx_y=14; gfx_printf("Stereo %d / %d     error %.9f    last %.4f     PDC %d",qa_i,pf_ir_length,qa_err,qa_last,pdc_delay);
gfx_x=12; gfx_y=52; gfx_printf("Restored %d     generation %d    rate %d",qa_restored,qa_version,srate);
gfx_x=12; gfx_y=110; gfx_printf("Reload %d    Plan errors %d    OK %d",qa_swapped,qa_wrong,!qa_wrong && qa_i==srate && qa_err<0.000001 && (qa_swapped ? qa_last<0 : qa_last>0));
'''
    if drops:
        x,y={'ganache':(90,100),'assort':(120,350),'charlotte':(990,365)}[name]
        gui=gui.replace('ui_read_drop();',f'''ui_read_drop();
!qa_injected ? (
  qa_injected=1; qa_saved=pf_ir_external();
  !qa_saved && !qa_restored ? (
    ui_x={x}; ui_y={y}; ui_dropped=1; strcpy(#drop_path,"{folder}/Walls.wav");
  );
);''')
        if '--list' in sys.argv:
            x,y={'ganache':(186,168),'assort':(385,305),'charlotte':(1270,335)}[name]
            gui=gui.replace('ui_read_drop();',f'''ui_read_drop();
qa_frame+=1;
qa_frame==10 ? (ui_x={x}; ui_y={y}; ui_click=1;);''')
        src=src.split('@gfx ')[0]+'@gfx '+gui+'''
gfx_set(0,0,0); gfx_rect(0,0,gfx_w,45);
gfx_x=gfx_y=10; gfx_set(1,1,1); gfx_setfont(1,"Arial",16);
gfx_printf("Embedded %d   List %d   Saved %d   IR %d   Plan errors %d   Reload %d   Last %.4f",pf_ir_external(),ir_browse,qa_saved,pf_ir_length,qa_wrong,qa_swapped,qa_last);
'''
    with path.open('x') as f:f.write(src)
    values='1 0 100 0 - 0' if num==5 and not drops else '-'
    blocks.append(f'      BYPASS 0 0 0\n      <JS "petit-fours/{path.name}" ""\n        {values}\n      >\n      WAK 0 0\n')
if folder:
    sound(folder,False)
    project=folder/'Walls.RPP'
    project.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW 1\n      LASTSEL 0\n'+''.join(blocks)+'    >\n  >\n>\n')
    print(project)
