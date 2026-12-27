"""Open the muted RPP and select each FX.
Inject paths and logical pointer positions at the Finder boundary only.
"""
from probe_project import LocalProject
from native_source import fx, host_sections
import math, re, struct, wave

names = ('patisserie','confiserie','cream-horn','truffle','rice-pudding','rocky-road')
trial = LocalProject('PetitDrops')
folder = trial.folder
for channels in (1,2):
    with wave.open(str(folder/f'Wave {channels}.wav'),'wb') as wav:
        wav.setparams((channels,2,48000,0,'NONE',''))
        wav.writeframes(b''.join(struct.pack('<h',round(16384*math.sin(i*math.pi/128)))*channels
                                 for i in range(256)))

# Run one real panel frame per step, with audio commits under test control.
blocks = []
for name in names:
    src = host_sections(fx/(name+'.jsfx'))
    src = 'desc:Drop QA '+name+'\n'+src.split('\n',1)[1]
    head,gui = src.split('@gfx ')
    size,gui = gui.split('\n',1)
    head = head.split('@block')[0]
    setup = '0;'
    if name in ('patisserie','confiserie'):
        if name=='patisserie':
            setup = 'pastry_empty(model); selected=pastry_add(8); qa_slot=pastry_tables(model);'
            switch = 'selected=pastry_add(18); qa_owner=selected;'
            back = 'selected=1;'
        else:
            setup = 'memset(lane,0,pf_stack_size()); confiserie_add(5); qa_slot=pf_stack_row(lane,lane[gen_sel])+5;'
            switch = 'confiserie_add(7); qa_owner=lane[gen_sel];'
            back = 'gen_sel=0; table_zoom=lane[0];'
        setup += ' qa_slot[0]=2; cycle=64;'
        steps = [
            (1,10,10,'qa_slot[0]==2 && !wave[0]',''),
            (0,400,225,'!wave[0]',''),
            (2,400,225,'wave_error==2 && qa_slot[0]==2 && !wave[0]',''),
            (1,400,225,'qa_slot[0]==pf_table_count() && wave[0]==1 && abs(wave[17]-0.5)<0.001 && !wave_dialog && cycle==64 && !ui_dropped','pf_wave_commit(); '+switch),
            (2,400,225 if name=='confiserie' else 165,'clip_pending==qa_owner && !ui_dropped',back),
            (1,400,140 if name=='confiserie' else 225,'wave_error==6 && pf_clip(5)[2]==2','pf_clip_commit();'),
            (1,400,140 if name=='confiserie' else 225,'!wave_error && wave_pending && pf_clip_refs()[qa_owner]','pf_wave_commit(); wave_dialog=qa_slot;'),
            (1,400,225,'wave[0]==4 && !wave_error',''),
        ]
    elif name=='cream-horn':
        steps = [(1,30,30,'wave[0]==1 && wave[pf_wave_size()]==1','pf_wave_commit();'),
                 (2,30,30,'wave_error==2 && wave[0]==1 && abs(wave[17]-0.5)<0.001','')]
    elif name=='rocky-road':
        steps = [(2,30,30,'pending && drop_ch==2 && drop_row==selected && !follow','tir_block();'),
                 (0,30,30,'!pending && tir_tape(tir_row(model,selected)[0])[0]==256','')]
    else:
        setup = 'recording=1;'
        steps = [(1,30,30,'!pending','recording=0;'),
                 (2,30,30,'pending==256','pf_capture_block();'),
                 (0,30,30,'tape[0]==256 && tape[1]==48000 && abs(samples[64]-0.5)<0.001','')]
    # Keep the production hit test and dispatch, replacing the OS event source.
    code = head+'@sample\nspl0=spl1=0;\n@gfx '+size+'\n'
    code += 'qa_frame+=1; qa_frame==1 ? ('+setup+');\n'
    events = 'qa_event=0;\n'
    checks = ''
    for i,(ch,x,y,condition,post) in enumerate(steps,1):
        events += f'qa_frame=={i} ? (qa_event={ch}; ui_x={x}; ui_y={y};);\n'
        checks += f'qa_frame=={i} ? ((!qa_event && ({condition})) ? qa_ok+=1 : strcat(#fails," {i}"); {post} 0;);\n'
    events += f'sprintf(#drop_path,"{folder}/Wave %d.wav",qa_event); ui_down=0;\n'
    code += re.sub(r'(ui_begin\(.*?\);)',r'\1\n'+events,gui)+checks
    code += f'''gfx_set(0,0,0); gfx_rect(0,0,gfx_w,44);
gfx_x=gfx_y=10; gfx_set(1,1,1); gfx_setfont(1,"Arial",17);
gfx_printf("{name}   %d/{len(steps)}    Failed%s",qa_ok,#fails);
'''
    blocks.append(trial.block(f'{name}-drop-check.jsfx', code))

# Patch only the private copy shared by these six probes.
panel = trial.effects/'panel.jsfx-inc'
source = panel.read_text()
assert 'gfx_getdropfile(0,#drop_path)' in source
panel.write_text(source.replace('gfx_getdropfile(0,#drop_path)','qa_event>0')
                       .replace('gfx_getdropfile(-1)','qa_event=0'))
trial.muted('Drops', blocks)
