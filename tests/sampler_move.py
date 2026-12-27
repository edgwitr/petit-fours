"""Open Samplers.RPP at 48 kHz, stopped. Run media_lab/receive.lua.
Use --move SOURCE.RPP, repeat on the fresh copy, then --check SOURCE.RPP COPY.RPP.
"""
import base64
import math
from pathlib import Path
import re
import shutil
import struct
import sys
import wave
from native_source import fx,host_sections
from probe_project import LocalProject

hosts=('truffle','rice-pudding','rocky-road','patisserie','sweets')

def saved(path):
    path=Path(path).resolve()
    root=path.parent
    assert root.name.startswith('Samplers-') and path.name=='Samplers.RPP'
    assert (root/'results').read_text().endswith('PASS\n'), (root/'results').read_text()
    slots=re.findall(rb'<JS_SER\s+([^>]+)>',path.read_bytes())
    assert len(slots)==len(hosts)+(root/'mixed').exists()
    ice=(root/'ice').exists()
    refs=[]
    for slot in slots:
        raw=base64.b64decode(slot)
        links=re.findall(rb'Pantry/Samples/[^/\x00]+?PF-[0-9a-f]{16}\.wav',raw)
        refs.append([ref.decode().split('/',1)[1] for ref in links])
        assert b'Original.wav' not in raw and b'Samplers-' not in raw
    assert refs[0]==refs[1] and len(refs[0])==len(refs[3])==len(refs[4])==1
    shared=refs[3][0]
    assert refs[2]==(refs[3]+refs[4] if ice else refs[3])
    refs={name for group in refs for name in group}
    assert len(refs)==(3 if ice else 2)
    if (root/'mixed').exists():
        ir=re.findall(rb'Pantry/IR/([^/\x00]+?PF-[0-9a-f]{16}\.wav)',base64.b64decode(slots[-1]))
        assert len(ir)==1 and 'Samples/'+ir[0].decode()==shared
        assert (root/'Pool/IR'/ir[0].decode()).read_bytes()==(root/'Pool/Samples'/ir[0].decode()).read_bytes()
        refs.add('IR/'+ir[0].decode())
    for name in refs:
        assert (root/'Pool'/name).read_bytes()==(root/'Media'/name).read_bytes()
    return root

def audio(root):
    with wave.open(str(root/'Response.wav'),'rb') as w:
        assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(2,3,48000)
        assert w.getnframes()>=480000
        return w.readframes(w.getnframes())

def pcm_peak(block):
    return max(abs(int.from_bytes(block[j:j+3],'little',signed=True)) for j in range(0,len(block),3))

if '--check' in sys.argv:
    a,b=map(saved,sys.argv[2:])
    assert a!=b and not list(b.rglob('Original.wav'))
    for flag in ('ice','mixed'): assert (a/flag).exists()==(b/flag).exists()
    for wav in (a/'Media').rglob('*.wav'):
        assert wav.read_bytes()==(b/'Pool'/wav.relative_to(a/'Media')).read_bytes()
    before,after=audio(a),audio(b)
    assert len(before)==len(after)
    for i,host in enumerate(hosts+(('dobos-torte',) if (a/'mixed').exists() else ())):
        if host=='dobos-torte': continue
        start=(2*i*48000+12000)*6
        block=before[start:start+12000*6]
        peak=pcm_peak(block)
        print(host,'peak',peak,'matches',block==after[start:start+len(block)])
        assert peak>1000
        if host=='rocky-road' and (a/'ice').exists():
            second=before[start+48000*6:start+60000*6]
            print('second zone peak',pcm_peak(second))
            assert second!=block and pcm_peak(second)>1000
    assert before==after
    print(len(before)//6,'stereo frames identical')
    sys.exit()

trial=LocalProject('Samplers')
folder=trial.folder
scope='PFSamplers'+folder.name.split('-')[-1]
(folder/'scope').write_text(scope)
(folder/'Pool').mkdir()
project=folder/'Samplers.RPP'
if '--move' in sys.argv:
    root=saved(sys.argv[-1])
    for flag in ('ice','mixed'):
        if (root/flag).exists(): (folder/flag).touch()
    shutil.copytree(root/'Media',folder/'Media')
    shutil.copyfile(root/project.name,project)
    for src in (root/'Effects').iterdir():
        code=src.read_text().replace((root/'scope').read_text(),scope)
        code=code.replace(str(root),str(folder)).replace(str(root).removeprefix('/private'),str(folder))
        assert root.name not in code
        (trial.effects/src.name).write_text(code)
    print(project)
    sys.exit()

mixed='--mixed' in sys.argv
if mixed: (folder/'mixed').touch()
ice=mixed or '--ice' in sys.argv
if ice:
    (folder/'ice').touch()
    (folder/'Second').mkdir()
    with wave.open(str(folder/'Second/Original.wav'),'wb') as w:
        w.setparams((2,2,44100,0,'NONE',''))
        w.writeframes((struct.pack('<hh',7000,-2000)*32+struct.pack('<hh',-7000,2000)*32)*750)
with wave.open(str(folder/'Original.wav'),'wb') as w:
    w.setparams((2,2,48000,0,'NONE',''))
    w.writeframes(b''.join(struct.pack('<hh',round(10000*math.sin(i*math.pi/64)),
                             round(5000*math.sin(i*math.pi/32))) for i in range(48000)))
tracks=[]
for i,host in enumerate(hosts+(('dobos-torte',) if mixed else ())):
    src=host_sections(fx/(host+'.jsfx')).split('@gfx ')[0]
    src=src.replace('gmem=PetitFoursTheme','gmem='+scope)
    assert 'gmem='+scope in src
    source=folder/'Original.wav'
    extra=''
    notes='E 480 90 3c 60\n        E 960 80 3c 00\n        E 2400 b0 7b 00'
    if i<2:
        stage='pf_tape_stage(#qa_file,1);'
        link='#tape_path'
        loaded='tape[0]==48000'
    elif i==2:
        stage='tir_factory(model,1); tir_stage(#qa_file,1,1);'
        link='902'
        loaded='tir_mode(2)[0]==1 && tir_tape(2)[0]==48000'
    else:
        stage=('pastry_empty(model); pastry_add(18); pastry_wire(model,1,3,midi_pitch); '
               'pastry_wire(model,pastry_bowl(),1,1); rebuild=1;' if i==3 else
               'memset(lane,0,pf_stack_size()); charlotte_add(7); lane_reset=1;')
        stage+=' pf_clip_stage(1,#qa_file);'
        link='901'
        loaded='pf_clip_refs()[1]==1 && pf_clip(1)[0]==48000'
    if ice and i==2:
        extra=f'''!pending && !strncmp(902,"Pantry/",7) && model[1]==1 && gmem[960]==2 ? (
  tir_add(model,1,1,64);
  tir_stage("{folder}/Second/Original.wav",2,1);
);'''
        loaded+=' && tir_mode(3)[0]==1 && tir_tape(3)[1]==44100 && !strncmp(903,"Pantry/",7)'
        notes='E 480 90 3c 60\n        E 960 80 3c 00\n        E 960 90 43 60\n        E 960 80 43 00\n        E 480 b0 7b 00'
    if ice and i==3:
        stage=stage.replace('pastry_add(18); pastry_wire(model,1,3','pastry_add(21); pastry_wire(model,1,1')
    if ice and i==4:
        stage=stage.replace('charlotte_add(7)','charlotte_add(10)')
        source=folder/'Second/Original.wav'
    if mixed and i==0:
        extra='''gmem[960]==3 && !gmem[956] ? (
  strcpy(#overflow,"Seventh.wav");
  overflow.pf_pantry_send(staging,2,srate,1,0,#overflow);
  gmem[956]=!overflow.pantry_ticket && overflow.pf_pantry_ready(#overflow) &&
    !strcmp(#overflow,"Seventh.wav") ? 1 : -1;
);'''
    if i==5:
        stage=f'''
  pf_box_patch(patch,4); pf_lane_add(patch,patch+296,47);
  patch[1]=patch[10]=patch[16]=1; patch[13]=0.6666666865348816; // float32(2/3) after RPP serialization
  reset_state=1;
  pf_ir_drop("{folder}/Original.wav");'''
        link='#ir_link'
        loaded='pf_ir_needed && pf_ir_length==48000 && !strncmp(#ir_link,"Pantry/IR/",10)'
    cancel='' if i not in (3,4) else f'''gmem[960]==1 && !qa_cancelled ? (
  pf_clip_stage(1,"{folder}/Original.wav");
  qa_slot=clip_transfer.slot; qa_ticket=clip_transfer.pantry_ticket;
  pf_clip_drop(1);
  gmem[{970+i}]=qa_ticket && !clip_pending && !gmem[qa_slot+4] && !gmem[qa_slot+5];
  qa_cancelled=1;
);'''
    src=src.replace('@block',f'''@block
{cancel}
gmem[960]==2 && !qa_sent && strncmp({link},"Pantry/",7) ? (
  qa_sent=1; strcpy(#qa_file,"{source}");
  {stage}
);
{extra}
''').replace('\n@sample\n',f'''
gmem[{950+i}]={"pending" if i<3 else "clip_pending" if i<5 else "(ir_pending && transfer.pantry_ticket)"} ? 3 : strncmp({link},"Pantry/",7) ? 0 : ({loaded}) ? 2 : 1;
@sample
''')
    assert src.count('\n@block\n')==src.count('\n@sample\n')==1
    block=trial.block(host+'-sampler-check.jsfx',src)
    tracks.append(f'''  <TRACK
    NAME "{host}"
    MAINSEND 0 0
    <FXCHAIN
      SHOW 0
{block}    >
    <ITEM
      POSITION {2*i}
      LENGTH 2
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        {notes}
      >
    >
  >
''')
project.write_text('''<REAPER_PROJECT 0.1 "7.86" 0
  TEMPO 120 4 4
  SAMPLERATE 48000 1 0
  RENDER_RANGE 0 0 10 0 1000
  RENDER_FMT 0 2 48000
  <RENDER_CFG
    ZXZhdxgAAQ==
  >
'''+''.join(tracks)+'>\n')
print(project)
