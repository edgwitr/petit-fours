"""Muted REAPER probe. Save the tab, run --check PATH, then --clean."""
from pathlib import Path
import base64, math, re, struct, sys, tempfile, wave, textwrap

fx=Path(__file__).resolve().parents[1]/'Effects'
probe=fx/'cinnamon-check.jsfx'
title='desc:Cinnamon QA'
if '--clean' in sys.argv:
    if probe.exists() and probe.read_text().startswith(title):
        probe.unlink()
    sys.exit()
if '--check' in sys.argv:
    text=Path(sys.argv[sys.argv.index('--check')+1]).read_text()
    buf=base64.b64decode(re.search(r'<JS_SER(.*?)>',text,re.S)[1])
    state=struct.unpack('<130f',buf)
    assert state[:2]==(1,2) and abs(state[18]-.5)<.001 and abs(state[66]-.5)<.001
    print('Two editable frames embedded OK')
    sys.exit()

if '--check-rates' in sys.argv:
    for rate in (44100,96000):
        with wave.open(str(Path(sys.argv[-1])/f'Wave{rate}.wav'),'rb') as f:
            assert f.getframerate()==rate and f.getsampwidth()==3 and f.getnchannels()==2
            peaks=[]
            for start in (0.2,0.8,1.4):
                f.setpos(round(start*rate))
                b=f.readframes(rate//5)
                data=[int.from_bytes(b[i:i+3],'little',signed=True)/8388608 for i in range(0,len(b),6)]
                def strength(hz):
                    return abs(sum(x*complex(math.cos(t),math.sin(t)) for i,x in enumerate(data)
                                   for t in [2*math.pi*i*hz/rate]))/len(data)
                assert strength(440)>10*max(strength(435),strength(445),0.0001)
                peaks.append(strength(880)/strength(440))
            assert peaks[1]>0.2 and max(peaks[0],peaks[2])<0.01,peaks
            print(rate,'Hz, A4 and CC1 harmonic ratios',peaks)
    sys.exit()

folder=Path(tempfile.mkdtemp(prefix='Cinnamon-'))
if set(sys.argv) & {'--demo','--hosts','--rates'}:
    # Generate an editable study in a temporary project, never a factory sample.
    points=[]
    for j in range(9):
        p=j/8
        for i in range(64):
            t=2*math.pi*i/64
            v=math.sin(t+0.65*p*math.sin(2*t))+p*(0.36*math.sin(2*t)+0.22*math.sin(5*t+2*p))
            points.append(v)
    gain=0.98/max(map(abs,points))
    points=[x*gain for x in points]
    if '--hosts' in sys.argv:
        # Reuse the short Biscuit arrangements. Store editable points once per synth.
        for preset,name in [('PralineKeys','PralineWaves'),('CharlotteSorbet','SorbetWaves')]:
            song=(fx.parent/'Examples'/(preset+'.RPP')).read_text()
            match=re.search(r'<JS_SER(.*?)>',song,re.S)
            buf=base64.b64decode(match[1])
            state=list(struct.unpack(f'<{len(buf)//4}f',buf))
            if preset=='PralineKeys':
                assert state[8]==8 and state[22]==0
                state[0]=3
                state[22]=6
            else:
                assert state[1397:1400]==[6,4,0]
                state[1397:1400]=[6,7,4]
                state[1453:1469]=[5,8,0,50,-18,6,0,1,5,76,12,17,22,6,0,1]
            state+=[-1801]+[0]*64+[9]+points
            encoded=base64.b64encode(struct.pack(f'<{len(state)}f',*state)).decode()
            song=song[:match.start(1)]+'\n'+''.join('        '+line+'\n' for line in textwrap.wrap(encoded,128))+'      '+song[match.end(1):]
            project=folder/(name+'.RPP')
            project.write_text(song)
            print(project)
        sys.exit()
    buf=struct.pack(f'<{2+len(points)}f',1,9,*points)
    data='\n'.join('        '+line for line in textwrap.wrap(base64.b64encode(buf).decode(),112))
    song=(fx.parent/'Examples/Candles.RPP').read_text()
    song=song.replace('Petit Fours / Candles','Cinnamon / Silky Layers').replace('0 0 370 620 78 920 -22 0 5','0 0 8 480 70 230 -19 0 0')
    song=song.replace('      WAK','      <JS_SER\n'+data+'\n      >\n      WAK',1)
    if '--rates' in sys.argv:
        # Isolate 440 Hz across the whole wheel, on one note.
        song=song.split('    <ITEM')[0]+"""    <ITEM
      POSITION 0
      LENGTH 2.4
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        E 0 90 45 70
        E 960 b0 01 7f
        E 960 b0 01 00
        E 960 80 45 00
        E 960 b0 7b 00
      >
    >
  >
>
"""
        for rate in (44100,96000):
            name=f'Wave{rate}'
            render=f'''
  SAMPLERATE {rate} 1 0
  RENDER_FILE "{folder}"
  RENDER_PATTERN "{name}"
  RENDER_FMT 0 2 {rate}
  RENDER_RANGE 1 0 0 18 1000
  RENDER_DITHER 0
  <RENDER_CFG
    ZXZhdxgAAA==
  >
'''
            project=folder/(name+'.RPP')
            project.write_text(song.replace('SHOW 1','SHOW 0').replace('  <TRACK',render+'  <TRACK'))
            print(project)
        sys.exit()
    project=folder/'CinnamonLayers.RPP'
    project.write_text(song)
    print(project)
    sys.exit()

def wav(name,values,ch=1):
    with wave.open(str(folder/(name+'.wav')),'wb') as f:
        f.setparams((ch,2,32000,0,'NONE',''))
        f.writeframes(struct.pack(f'<{len(values)}h',*values))
def cycle(n,h,offset=0):
    return [round(16384*math.sin(2*math.pi*i*h/n+offset)+4096) for i in range(n)]
wav('one',cycle(301,1))
wav('pair',cycle(256,1)+cycle(256,2,math.pi/2)+[2]*7)
wav('flat',[4096]*128)
wav('stereo',cycle(256,1),2)
wav('long',cycle(256,1)*26)
wav('full',cycle(4096,1)*25)
source=title+'\n'+(fx/'cinnamon.jsfx').read_text().split('\n',1)[1]
for part in ('panel','wavetable-panel','pattern-panel','cinnamon-panel'):
    name=part+'.jsfx-inc'
    source=source.replace('import '+name,'').replace('@init\npf_layer_init',(fx/name).read_text()+'\n@init\npf_layer_init')
for axis in ('x','y','cap'):
    source=source.replace('mouse_'+axis,'qa_'+axis)
source=source.replace('@gfx 660 486','''@gfx 660 486
function check(ok,tag) (
  total+=1; ok ? passed+=1 : (strcat(#errors," "); strcat(#errors,tag););
);
qa+=1; qa_cap=0;
qa==23 ? (qa_x=560; qa_y=270; qa_cap=1;);
qa==26 ? (qa_x=380; qa_y=78; qa_cap=1;);
qa==29 ? (qa_x=180; qa_y=105; qa_cap=1;);
qa==30 ? (qa_x=627; qa_y=243; qa_cap=1;);
qa==34 ? (qa_x=464; qa_y=78; qa_cap=1;);
qa==37 ? (qa_x=590; qa_y=78; qa_cap=1;);
qa==40 ? (qa_x=65; qa_y=108; qa_cap=1;);
qa==43 ? (qa_x=65; qa_y=136; qa_cap=1;);
qa_x*=min(gfx_w/660,gfx_h/486); qa_y*=min(gfx_w/660,gfx_h/486);
qa==25 ? check(editing && !frame,"edit");
qa==28 ? check(frame==2 && wave[0]==3 && slider1==100,"copy");
qa==33 ? check(wave[129]==1 && wave[192]==-1 && abs(wave[161]+1/63)<0.001,"draw");
qa==36 ? check(wave[0]==2 && frame==1,"delete");
qa==39 ? check(!editing,"done");
qa==42 ? check(!using_wave,"factory");
qa==45 ? check(using_wave,"user");
qa==5 ? (
  cycle=0; cinnamon_drop(file_open("FOLDER/one.wav"),0,cycle);
  check(!wave_error && wave[0]==1 && abs(wave[17]-0.5)<0.001 && abs(wave[1])<0.001,"mono");
);
qa==9 ? (
  check(using_wave && !span && abs(pf_table_read(active_bank,0.25,0)-0.48)<0.001,"single");
  cinnamon_drop(file_open("FOLDER/flat.wav"),0,cycle); check(wave_error==5,"DC");
  cinnamon_drop(file_open("FOLDER/stereo.wav"),0,cycle); check(wave_error==2,"stereo");
  cinnamon_drop(-1,0,cycle); check(wave_error==1,"bad");
  cycle=256; cinnamon_drop(file_open("FOLDER/long.wav"),0,cycle); check(wave_error==3,"long");
  check(wave[0]==1 && abs(wave[17]-0.5)<0.001,"preserve");
  cycle=4096; cinnamon_drop(file_open("FOLDER/full.wav"),0,cycle);
  check(!wave_error && wave[0]==25 && abs(wave[24*64+17]-0.5)<0.001,"full");
);
qa==14 ? (
  started=time_precise();
  loop(5,pf_wave_build(wave,next_bank););
  build_ms=(time_precise()-started)*200;
  // Sweep position at audio rate. The third harmonic must disappear above Nyquist.
  staging[0]=25; j=0;
  loop(25,
    i=0; loop(64,
      t=2*$pi*i/64;
      staging[1+64*j+i]=(0.2+j/80)*sin(t)+0.4*sin(3*t);
      i+=1;
    );
    j+=1;
  );
  pf_wave_build(staging,next_bank);
  check(abs(pf_table_read(next_bank,0.25,0)+0.192)<0.001,"third");
  wave_raw[0]=i=err=0;
  loop(1000,
    pos=(i%49)/48;
    expected=0.96*(0.2+0.3*pos)*sin(2*$pi*wave_raw[0]);
    err=max(err,abs(pf_table_tick(wave_raw,next_bank,0.25,pos)-expected));
    i+=1;
  );
  check(err<0.00001,"sweep");
  cycle=256; cinnamon_drop(file_open("FOLDER/pair.wav"),0,cycle);
  check(!wave_error && wave[0]==2 && wave_tail==7,"pair");
);
qa==19 ? (
  check(abs(pf_table_read(active_bank,0,span)-0.48)<0.001,"last");
  check(abs(pf_table_read(active_bank,0,span/2)-0.24)<0.001,"blend");
  check(abs(pf_table_read(active_bank+12900,0,span))<0.001,"band");
  check(active_bank[0]==active_bank[128],"seam");
);
'''.replace('FOLDER',str(folder)))
source+='\nui_ink(); sprintf(#qa,"QA %d/%d  25 frames %.2f ms %s",passed,total,build_ms,#errors); ui_text(285,470,#qa,3,0);\n'
with probe.open('x') as f: f.write(source)
project=folder/'CinnamonQA.RPP'
project.write_text((fx.parent/'Examples/Cinnamon.RPP').read_text().replace('cinnamon.jsfx','cinnamon-check.jsfx').replace('MAINSEND 1','MAINSEND 0'))
print(project)
