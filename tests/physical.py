"""Generate muted REAPER checks from the real instrument sample loops."""
from pathlib import Path
import sys
import tempfile
from native_source import PHYSICAL, host_sections

fx = Path(__file__).resolve().parents[1]/'Effects'
rate = int(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1]!='--clean' else 0
for name in PHYSICAL:
    dest = fx/(name+'-pitch-check.jsfx')
    if '--clean' in sys.argv:
        if dest.exists() and dest.read_text().startswith('desc:Physical QA'):
            dest.unlink()
        continue
    code = host_sections(fx/(name+'.jsfx')).split('@gfx')[0]
    header, rest = code.split('@block')
    block, sample = rest.split('@sample')
    # No host MIDI in @gfx. Inject notes using the production voice allocator.
    attack = 'slider4' if 'pf_layer_block(slider4,' in block else '1'
    block = block.replace(f'pf_layer_block({attack},10,100,slider5,slider6);',
                          f'layer_attack=pf_env_attack({attack}); layer_hold=1; layer_release=pf_env_release(80); layer_target=layer_gain;')
    sample = sample.replace('spl0=spl1=', 'qa_out=')
    header = header.replace(code.splitlines()[0], 'desc:Physical QA '+name)
    # Check the body independently of the string and the release envelope.
    body_tick = 'bowed_body' if 'function bowed_body(' in header else 'pf_body_tick'
    body = f"""
    qa_i=qa_tail=qa_late=0;
    loop(ceil(0.4*srate),
      qa_ring=abs({body_tick}(qa_i==0));
      qa_i>0.01*srate ? qa_tail=max(qa_tail,qa_ring);
      qa_i>0.35*srate ? qa_late=max(qa_late,qa_ring);
      qa_i+=1;
    );
    !(qa_tail>0.00001 && qa_late<0.000001) ? qa_bad=1;
    """ if 'pf_body_init(' in header or 'function bowed_body(' in header else ''
    expression = ''
    if name == 'financier':
        expression = """
    qa_i=qa_wet=0;
    pf_midi_event(144,60,90);
    pf_midi_event(177,64,127);
    loop(ceil(0.9*srate),
      qa_i==floor(0.1*srate) ? pf_midi_event(176,64,127);
      qa_i==floor(0.2*srate) ? pf_midi_event(128,60,0);
      qa_i==floor(0.5*srate) ? pf_midi_event(176,64,0);
      qa_i==floor(0.6*srate) ? pf_midi_event(176,64,127);
      qa_i==floor(0.65*srate) ? pf_midi_event(176,64,0);
      """+sample+"""
      qa_i<0.1*srate && abs(resonance)>0.000001 ? qa_bad=1;
      qa_i>0.3*srate && qa_i<0.5*srate ? qa_wet=max(qa_wet,abs(resonance));
      qa_i>0.82*srate && abs(qa_out)>0.00001 ? qa_bad=1;
      qa_i+=1;
    );
    !(qa_wet>0.01 && qa_wet<1) ? qa_bad=1;
    pf_midi_event(177,64,0);
"""
    elif name == 'cello':
        # G2, then a stopped E3 on the D string, then A3 after a rest.
        expression = """
    qa_i=0;
    loop(ceil(0.65*srate),
      qa_i==0 ? pf_midi_event(144,43,100);
      qa_i==floor(0.12*srate) ? pf_midi_event(144,52,100);
      qa_i==floor(0.2*srate) ? pf_midi_event(176,123,0);
      qa_i==floor(0.6*srate) ? pf_midi_event(144,57,100);
      """+sample+"""
      qa_i==floor(0.16*srate) ? (
        qa_carry=stride[10];
        !(qa_carry>0.5 && muting[2]>0.99 && muting[0]+muting[1]+muting[3]<0.001) ? qa_bad=1;
      );
      qa_i==floor(0.6*srate) ? (
        qa_rest=0[10];
        !(qa_rest<0.001 && muting[2]<0.001) ? qa_bad=1;
      );
      qa_i+=1;
    );
    pf_voice_silence(0);
"""
    elif 'pf_wind_envelope(' in sample:
        expression = """
    qa_v=0; qa_prev=0;
    loop(3,
      qa_i=qa_power=0;
      pf_midi_event(144,67,qa_v==0 ? 20 : qa_v==1 ? 52 : 100);
      loop(ceil(0.6*srate),
        qa_i==floor(0.35*srate) ? pf_midi_event(128,67,0);
        """+sample+"""
        qa_i>=0.15*srate && qa_i<0.35*srate ? qa_power+=qa_out*qa_out;
        qa_i+=1;
      );
      qa_rms=sqrt(qa_power/(0.2*srate));
      !(qa_rms>max(0.0001,qa_prev*1.1)) ? qa_bad=1;
      qa_results[6+qa_v]=qa_prev=qa_rms; qa_v+=1;
    );
"""
    test = header+'''
qa_results=pf_reserve(9);
@gfx 620 270
gfx_setfont(1,"Arial",16);
gfx_set(0.12,0.08,0.09); gfx_rect(0,0,gfx_w,gfx_h);
gfx_set(1,0.87,0.76);
qa_row=0;
loop(3,
  !qa_done ? (
    pf_voice_silence(0);
    qa_note=40+24*qa_row;
    qa_hz=440*2^((qa_note-69)/12);
    qa_i=qa_re=qa_im=qa_peak=0;
    pf_midi_event(144,qa_note,112);
    '''+block+'''
    loop(ceil(srate*0.95),
      qa_i==floor(0.5*srate) ? pf_midi_event(128,qa_note,0);
      '''+sample+'''
      qa_peak=max(qa_peak,abs(qa_out));
      qa_i>0.9*srate && abs(qa_out)>0.00001 ? qa_bad=1;
      qa_i>=0.1*srate && qa_i<0.5*srate ? (
        qa_t=qa_i/srate;
        qa_a=qa_t*qa_hz*2*$pi;
        qa_w=0.5-0.5*cos(2*$pi*(qa_t-0.1)/0.2);
        qa_re+=qa_w*qa_out*cos(qa_a); qa_im-=qa_w*qa_out*sin(qa_a);
        qa_i==floor(0.3*srate)-1 ? (
          qa_x=qa_re; qa_y=qa_im; qa_re=qa_im=0;
        );
      );
      qa_i+=1;
    );
    qa_drift=atan2(qa_im*qa_x-qa_re*qa_y,qa_re*qa_x+qa_im*qa_y);
    qa_cents=1200*log(1+qa_drift/(0.4*$pi*qa_hz))/log(2);
    !(abs(qa_cents)<3 && qa_peak<1 && min(qa_x^2+qa_y^2,qa_re^2+qa_im^2)>1) ? qa_bad=1;
    qa_results[qa_row]=qa_cents; qa_results[qa_row+3]=qa_peak;
  );
  gfx_x=20; gfx_y=62+40*qa_row;
  gfx_printf("MIDI %d     %.3f cents     peak %.4f",40+24*qa_row,qa_results[qa_row],qa_results[qa_row+3]);
  qa_row+=1;
);
!qa_done ? (
    '''+body+'''
    pf_voice_silence(0);
    qa_i=qa_chord=0;
    '''+block+'''
    loop(ceil(srate*0.75),
      qa_i==0 ? (qa_n=0; loop(8, pf_midi_event(144,45+qa_n*4,90); qa_n+=1;););
      qa_i==floor(0.12*srate) ? pf_midi_event(144,45,100);
      qa_i==floor(0.18*srate) ? pf_midi_event(128,45,0);
      qa_i==floor(0.25*srate) ? pf_midi_event(176,123,0);
      '''+sample+'''
      qa_chord=max(qa_chord,abs(qa_out));
      qa_i>0.7*srate && abs(qa_out)>0.00001 ? qa_bad=1;
      qa_i+=1;
    );
    !(qa_chord>0.001 && qa_chord<1) ? qa_bad=1;
    '''+expression+'''
);
gfx_x=20; gfx_y=188; gfx_printf("8 voices + retrigger: %.4f peak",qa_chord);
gfx_x=20; gfx_y=213;
'''+('gfx_printf("Body impulse: %.6f at 10+ ms, %.8f at 350+ ms",qa_tail,qa_late);' if body else '')+'''
gfx_x=20; gfx_y=238;
'''+('gfx_printf("CC64 sympathetic peak %.4f",qa_wet);' if name=='financier' else
     'gfx_printf("Bow motion: connected %.4f, after rest %.4f",qa_carry,qa_rest);' if name=='cello' else
     'gfx_printf("Velocity 20/52/100 RMS %.5f %.5f %.5f",qa_results[6],qa_results[7],qa_results[8]);' if expression else '')+'''
qa_done=1; gfx_x=20; gfx_y=20;
gfx_printf("'''+name+'''   %d Hz    pitch / release   %s",srate,qa_bad ? "FAIL" : "PASS");
'''
    if name in ('cello','violin'):
        notes = '36+12*qa_row' if name=='cello' else '62+14*qa_row'
        test = test.replace('40+24*qa_row',notes)
    with dest.open('x') as f:
        f.write(test)
    with tempfile.NamedTemporaryFile(mode='w',suffix='.RPP',prefix=name,delete=False) as f:
        f.write(f'''<REAPER_PROJECT 0.1 "7.35" 0
  SAMPLERATE {rate} {int(bool(rate))} 0
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{dest.name}" ""
        -
      >
    >
  >
>
''')
        print(f.name)
