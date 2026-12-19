"""Create a muted REAPER fixture. Select QA, save the project, run --check PATH.
Reopen after moving the test WAV to check offline links. Close before --clean.
"""
import base64
from pathlib import Path
import re
import struct
import sys
import tempfile
import wave

fx=Path(__file__).resolve().parents[1]/'Effects'
probe=fx/'media-check.jsfx'
title='desc:Media QA'
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(title):
        probe.unlink()
    sys.exit()

def pcm(values):
    return struct.pack(f'<{len(values)}f',*values)

def wav(path,rate,frame,size):
    with wave.open(str(path),'wb') as w:
        w.setparams((len(frame),2,rate,0,'NONE',''))
        w.writeframes(struct.pack('<'+'h'*len(frame),*frame)*size)

if '--check' in sys.argv:
    path=Path(sys.argv[sys.argv.index('--check')+1])
    chunks=[base64.b64decode(x) for x in re.findall(r'<JS_SER\s+([^>]+)>',path.read_text())]
    assert chunks[0].startswith(pcm([-1])) and b'berry' in chunks[0] and len(chunks[0])<512
    assert chunks[1]==pcm([4,32000,0.5,-0.5,0.25,-0.25])
    assert chunks[2]==pcm([0,0])
    print('Reference, embedded PCM and rejected short record OK')
    sys.exit()

folder=Path(tempfile.mkdtemp(prefix='PetitMedia-'))
wav(folder/'berry cake.wav',32000,(24576,-8192),256)
wav(folder/'long.wav',48000,(16384,),600000)
wav(folder/'silence.wav',48000,(0,),20)
wav(folder/'surround.wav',48000,(1,2,3),20)
source=title+'\noptions:maxmem=20971520\n'+(fx/'slice.jsfx').read_text().split('\n',1)[1]
source=source.replace('import sampler.jsfx-inc','''import sampler.jsfx-inc
import pool.jsfx-inc
import zones.jsfx-inc
import delay.jsfx-inc
import fft.jsfx-inc
import impulse.jsfx-inc''')
# The probe owns its audio state. Run the production block handler on demand.
source=source.split('@block')[0]+'''@block
spl0=spl1=0;
@sample
spl0=spl1=0;
@gfx 640 260
function check(ok,tag) (
  total+=1;
  ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,tag););
);
!ran ? (
  ran=1;
  strcpy(#berry,"FOLDER/berry cake.wav");
  strcpy(#missing,"FOLDER/absent.wav");
  linked ? (
    check(!strcmp(#tape_path,#berry),"path");
    pf_capture_block();
    file=file_open(#berry);
    file>=0 ? (
      file_close(file);
      check(tape[0]==256 && tape[1]==32000 && samples[0]==0.25,"restored");
    ) : check(!tape[0] && linked,"offline");
  ) : (
    check(exact.pf_media_read(file_open(#berry),staging,staging,256,0)==256 && !exact.truncated,"exact");
    check(shorter.pf_media_read(file_open(#berry),staging,staging,255,0)==255 && shorter.truncated,"limit");
    check(pf_tape_stage(#berry) && !tape[0],"stage");
    pf_capture_block();
    check(tape[0]==256 && tape[1]==32000 && samples[0]==0.25 && samples[255]==0.25,"stereo");
    check(!pf_tape_stage(#missing) && tape[0]==256 && !pending,"keep");
    check(!pf_tape_stage("FOLDER/surround.wav") && samples[0]==0.25,"channels");
    check(pf_sample_read(samples,1.5,256)==0.25 && !pf_sample_read(samples,256,256),"bounds");
    pf_midi_event(144,60,80); pf_midi_event(144,60,90); pf_midi_event(145,60,100);
    pf_midi_event(144,60,0);
    check(0[0]==4 && 16[11] && 32[11],"fifo");
    pf_midi_event(176,64,127); pf_midi_event(176,123,0);
    check(!16[11] && 16[0]!=4 && 32[11],"all notes");
    pf_midi_event(176,64,0); check(16[0]==4 && 32[11],"pedal");
    pf_midi_event(177,120,0); check(!32[0] && !presses[188],"silence");
    pf_midi_event(176,120,0);
    loop(9,pf_midi_event(144,61,91););
    pf_midi_event(128,61,0);
    check(0[11]==8 && 16[11]==1,"stolen");
    loop(8,pf_midi_event(128,61,0););
    check(0[0]==4 && 16[0]==4 && !presses[61],"retire");
    pf_midi_event(176,120,0);
    read_at=events; write_at=events+4; sample_at=0;
    events[0]=0; events[1]=176; events[2]=1; events[3]=127;
    pf_midi_events(); check(wheel[0]==1 && !wheel_smooth[0],"events");
    pf_midi_sample(0.25); check(wheel_smooth[0]==0.25,"wheel");
    pf_voice_start(60,0,127);
    pf_capture_tick(0,0,0,60,1);
    check(abs(0[7]-32000/srate)<0.00001 && 0[5]>0,"pitch");
    // One loaded tape, two simultaneous readers. Only the fixture edits PCM.
    bank=pf_reserve(2*pf_source_width());
    low=pf_reserve(3*pf_zone_width()); high=low+pf_zone_width(); layer=high+pf_zone_width();
    a=pf_reserve(pf_reader_width()); b=pf_reserve(pf_reader_width());
    pf_source_bind(bank,2,1,tape);
    check(pf_zone_set(low,1,0,59,1,127,48,0,128) &&
          pf_zone_set(high,1,60,127,1,127,60,128,0),"zones");
    check(pf_zone_next(low,2,0,59,1)==1 && pf_zone_next(low,2,0,60,127)==2 &&
          !pf_zone_next(low,2,0,60,0),"split");
    pf_zone_set(layer,1,60,72,90,127,72,64,128);
    check(pf_zone_next(low,3,2,60,90)==3 && !pf_zone_next(low,3,2,60,89) &&
          !pf_zone_next(low,3,3,60,127),"layers");
    check(pf_zone_start(a,bank,2,low,48) && pf_zone_start(b,bank,2,high,72) &&
          a[3]==samples && b[3]==samples+128 && a[0]==128 && b[0]==128,"shared");
    samples[128]=-0.5;
    check(pf_zone_tick(a,1)==0.25 && pf_zone_tick(b,1)==-0.5 &&
          abs(a[4]-32000/srate)<0.00001 && b[4]==2*a[4],"readers");
    check(!pf_zone_set(low,1,0,59,1,127,48,128,120) && low[6]==0,"invalid");
    pf_zone_set(low,1,0,59,1,127,36,16,64);
    check(a[3]==samples && a[0]==128 && b[3]==samples+128 && high[5]==60,"held");
    a[4]=127.5;
    check(pf_zone_tick(a,srate/32000)==0.125 && !a[0] && !pf_zone_tick(a,1),"edge");
    check(pf_zone_start(a,bank,2,low,48) && a[3]==samples+16 && a[0]==48 &&
          a[5]==b[5] && b[0]==128,"edit");
    check(!pf_source_bind(bank,2,3,tape) && !pf_source_bind(bank,2,0,tape),"bad ID");
    pf_source_bind(bank,2,2,tape);
    check(pf_zone_tick(a,1)==0.25 && b[0]==128,"other ID");
    pf_source_bind(bank,2,1,0);
    check(!pf_zone_tick(a,1) && !pf_zone_tick(b,1) && !a[0] && !b[0] &&
          !pf_zone_start(a,bank,2,low,48),"detach");
    samples[128]=0.25;
    pf_source_bind(bank,2,1,tape);
    check(pf_zone_start(b,bank,2,high,60) && pf_zone_tick(b,1)==0.25,"rebind");
    linked=1;
    sliderchange(-1);
    pf_ir_reset();
    pf_ir_select(0,file_open("FOLDER/long.wav"));
    check(pf_ir_length==pf_ir_limit() && pf_ir_truncated && !pf_ir_changed(0),"long");
    ver=pf_ir_version;
    pf_ir_reload=1;
    pf_ir_changed(0) ? pf_ir_select(0,file_open(#berry));
    check(pf_ir_length>0 && !pf_ir_truncated && pf_ir_version==ver+1,"reload");
    check(abs(mem_multiply_sum(-1,pf_ir_pool(),2*pf_ir_length)-2)<0.00001,"energy");
    conv.pf_impulse(3000000,1,1,1,0,100);
    check(conv.left>0 && abs(conv.left+3*conv.right)<0.00001,"stereo");
    pf_ir_mono=1;
    pf_ir_changed(0) ? pf_ir_select(0,file_open(#berry));
    check(ir_file.channels==1 && pf_ir_version==ver+2,"mono");
    conv.pf_impulse(3000000,1,-1,1,0,100);
    check(conv.left>0 && conv.left<1 && conv.right==-conv.left,"wet");
    pf_ir_select(0,file_open(#missing));
    conv.pf_impulse(3000000,0.3,-0.2,1,0,100);
    check(ir_failed && pf_ir_length>0 && !pf_ir_truncated && ir_channels==2,"keep on missing");
    pf_ir_select(2,file_open("FOLDER/silence.wav"));
    check(ir_failed && pf_ir_length>0,"keep on silence");
  );
);
gfx_set(1,1,1); gfx_setfont(1,"Arial",18);
gfx_x=12; gfx_y=28;
gfx_printf("Media QA %d/%d   Fail%s",passed,total,#errors);
gfx_x=12; gfx_y=72;
gfx_printf("Linked %d    Frames %d    Rate %d",linked,tape[0],tape[1]);
gfx_x=12; gfx_y=112; gfx_drawstr(#tape_path);
'''.replace('FOLDER',folder.as_posix())
if '--data' in sys.argv:
    path=Path(sys.argv[sys.argv.index('--data')+1])
    assert path.is_file() and '/REAPER/Data/' in path.as_posix()
    relative=path.as_posix().split('/REAPER/Data/')[1]
    shadow=folder/'REAPER'/'Data'/relative
    shadow.parent.mkdir(parents=True)
    # Preserve the format and change only the last frame of a PCM WAV.
    with wave.open(str(path),'rb') as original:
        params=original.getparams()
        data=bytearray(original.readframes(params.nframes))
    data[-1]^=1
    with wave.open(str(shadow),'wb') as other:
        other.setparams(params)
        other.writeframes(data)
    source=source.replace('    check(exact.',f'''
    strcpy(#absolute,"{path.as_posix()}");
    qa_n=qa.pf_media_load(file_open(#absolute),samples,staging,pf_tape_limit()/2,0,1);
    tape[0]=qa_n; tape[1]=qa.rate;
    check(qa_n && pf_media_absolute(#absolute) && pf_media_relative(#absolute,tape,qa.channels,staging) &&
      !strcmp(#absolute,"{relative}"),"relative");
    strcpy(#absolute,"{path.as_posix()}");
    samples[0]+=0.1;
    check(!pf_media_relative(#absolute,tape,qa.channels,staging) && pf_media_absolute(#absolute),"stale");
    strcpy(#other,"{shadow.as_posix()}");
    check(pf_tape_stage(#other),"shadow"); pf_capture_block();
    qa_last=samples[tape[0]-1];
    check(!pf_media_relative(#tape_path,tape,1,staging) && !strcmp(#tape_path,#other) &&
      samples[tape[0]-1]===qa_last && !pending,"collision");
    check(pf_tape_stage(#absolute),"mono stage"); pf_capture_block();
    check(pf_media_relative(#tape_path,tape,1,staging) && !strcmp(#tape_path,"{relative}"),"mono link");
    check(!pf_media_relative(#berry,tape,1,staging) && !strcmp(#berry,"{folder}/berry cake.wav"),"keep path");
    tape[0]=0;
    check(exact.''')
with probe.open('x') as out:
    out.write(source)
def block(name,values=None):
    chunk='      BYPASS 0 0 0\n      <JS "petit-fours/'+name+'.jsfx" ""\n        -\n      >\n'
    if values:
        chunk+='      <JS_SER\n        '+base64.b64encode(pcm(values)).decode()+'\n      >\n'
    return chunk+'      WAK 0 0\n'
project=folder/'Media.RPP'
project.write_text('<REAPER_PROJECT 0.1 "7.35" 0\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW 1\n      LASTSEL 0\n'+
    block('media-check')+block('slice',[4,32000,0.5,-0.5,0.25,-0.25])+block('granita',[8,44100,1])+
    ''.join(block(name) for name in ('ganache','assort','charlotte'))+'    >\n  >\n>\n')
print(project)
