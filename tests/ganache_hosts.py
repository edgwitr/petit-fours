"""Open in REAPER, inspect all three FX, save and reopen. Use --swap PATH
on the printed project (96 kHz). With --drop use a new project, check Embedded 1,
save and reopen for Saved 1. Move Walls.wav away and verify the embedded IR still plays.
Use --drop --list to simulate returning to the file list. Expect List 1 and the existing IR until a replacement succeeds.
With --pantry use media_lab/receive.lua then --check-pantry PATH on the saved RPP.
For a normal run, inspect the automatic reload in each QA."""
from probe_project import LocalProject
from native_source import fx, host_sections
from pathlib import Path
import sys, struct, wave

names=('baked-alaska','dobos-torte','sweets')
def sound(folder,swap):
    with wave.open(str(folder/'Walls.wav'),'wb') as wav:
        wav.setparams((2,2,96000,0,'NONE',''))
        wav.writeframes(struct.pack('<hh',8192,4096)+bytes(4*95998)+
                        struct.pack('<hh',-4096 if swap else 4096,-8192))

if '--check-pantry' in sys.argv:
    import base64, re, shutil
    project=Path(sys.argv[-1]).resolve()
    root=project.parent
    assert root.name.startswith('Walls-') and project.name=='Walls.RPP'
    assert (root/'results').read_text().endswith('PASS\n')
    wav,=(root/'Media/IR').glob('*.wav')
    data=wav.read_bytes()
    assert data==(root/'Pool/IR'/wav.name).read_bytes()==(root/'Moved/Pantry/IR'/wav.name).read_bytes()
    link=('Pantry/IR/'+wav.name).encode()
    linked=struct.pack('<ffI',7341022,0,len(link))+link+bytes(-len(link)%4)+struct.pack('<ff',len(link),7341022)
    embedded=struct.pack('<5f',7341021,48000,48000,2,0)+data[44:]+struct.pack('<ff',96000,7341021)
    def states(path):
        raw=re.findall(rb'<JS_SER\s+([^>]+)>',path.read_bytes())
        assert len(raw)==3
        return [base64.b64decode(v) for v in raw]
    for before,after in zip(states(root/'pending.rpp'),states(project)):
        assert before.endswith(embedded) and after.endswith(linked)
    # Give each project only its new pool (empty for the mid-transfer save).
    for label,rpp in [('Pending',root/'pending.rpp'),('Restored',project)]:
        copy=LocalProject(label)
        if label=='Restored':
            shutil.copytree(root/'Moved/Pantry',copy.folder/'Pantry')
        scope='PFMove'+copy.folder.name.split('-')[-1]
        for src in (root/'Effects').iterdir():
            code=src.read_text().replace((root/'scope').read_text(),scope)
            code=code.replace(str(root),str(copy.folder))
            code=code.replace(str(root).removeprefix('/private'),str(copy.folder))
            assert root.name not in code
            if src.suffix=='.jsfx':
                assert 'gmem='+scope in code
                code=code.replace('@init',f'''@init
strcpy(#qa_pool,"{copy.folder}/Pantry");
qa_pos=0; gmem[40]=strlen(#qa_pool);
loop(gmem[40],gmem[41+qa_pos]=str_getchar(#qa_pool,qa_pos); qa_pos+=1;);
''',1)
            (copy.effects/src.name).write_text(code)
        out=copy.folder/(label+'.RPP')
        out.write_bytes(rpp.read_bytes().replace(b'      SHOW 0',b'      SHOW 1',1))
        print(out)
    sys.exit()

if '--swap' in sys.argv:
    folder=Path(sys.argv[-1]).resolve().parent
    assert folder.name.startswith('Walls-') and (folder/'Walls.wav').is_file()
    sound(folder,True)
    (folder/'reload').touch()
    sys.exit()
trial=LocalProject('Walls')
folder=trial.folder
pantry='--pantry' in sys.argv
scope='PFWalls'+folder.name.split('-')[-1]
drops='--drop' in sys.argv
blocks=[]
for name,num in zip(names,(5,12,15)):
    path=f'{name}-walls-check.jsfx'
    header='desc:Walls QA '+name
    src=header+'\n'+host_sections(fx/(name+'.jsfx')).split('\n',1)[1]
    src,gui=src.split('@gfx ')
    if not drops:
        src=src.replace(f'file_open(slider{num})',f'file_open("{folder}/Walls.wav")')
    if name!='baked-alaska':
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
        sources='src' if name=='dobos-torte' else 'fx_src'
        state='state' if name=='dobos-torte' else 'fx_state'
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
    if name=='sweets':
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
        x,y={'baked-alaska':(90,100),'dobos-torte':(120,350),'sweets':(990,365)}[name]
        gui=gui.replace('ui_read_drop();',f'''ui_read_drop();
!qa_injected ? (
  qa_injected=1; qa_saved=pf_ir_external();
  !qa_saved && !qa_restored ? (
    ui_x={x}; ui_y={y}; ui_dropped=1; strcpy(#drop_path,"{folder}/Walls.wav");
  );
);''')
        if '--list' in sys.argv:
            x,y={'baked-alaska':(186,168),'dobos-torte':(385,305),'sweets':(1270,335)}[name]
            gui=gui.replace('ui_read_drop();',f'''ui_read_drop();
qa_frame+=1;
qa_frame==10 ? (ui_x={x}; ui_y={y}; ui_click=1;);''')
        src=src.split('@gfx ')[0]+'@gfx '+gui+'''
gfx_set(0,0,0); gfx_rect(0,0,gfx_w,45);
gfx_x=gfx_y=10; gfx_set(1,1,1); gfx_setfont(1,"Arial",16);
gfx_printf("Embedded %d   List %d   Saved %d   IR %d   Plan errors %d   Reload %d   Last %.4f",pf_ir_external(),ir_browse,qa_saved,pf_ir_length,qa_wrong,qa_swapped,qa_last);
'''
    if pantry:
        assert not drops
        src=src.replace('gmem=PetitFoursTheme','gmem='+scope)
        assert 'gmem='+scope in src
        src=src.replace('@block',f'''@block
gmem[3] && qa_requested!=1+gmem[953] && strncmp(#ir_link,"Pantry/",7) ? (
  qa_requested=1+gmem[953]; pf_ir_read_list();
);
gmem[{950+len(blocks)}]=listing.pantry_ticket ? 1 :
  !strncmp(#ir_link,"Pantry/",7) && pf_ir_length==srate && qa_i>=srate && qa_err<0.000001 && qa_last>0 ? 2 : 0;
''')
    values='1 0 100 0 - 0' if num==5 and not drops else '-'
    blocks.append(trial.block(path,src,values))
if pantry:
    (folder/'Pool').mkdir()
    (folder/'scope').write_text(scope)
    trial.ir_menu(folder/'Walls.wav')
sound(folder,False)
trial.muted('Walls',blocks)
