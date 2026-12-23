"""Open printed muted RPPs in REAPER. Read the FX, close, then run with --clean.
Measure on the GUI thread, not in the audio callback. One chord per frame.
"""
import argparse
import re
import tempfile
from pathlib import Path
from native_source import fx, preset_bank

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--velocity', type=int, default=127)
parser.add_argument('--clean', action='store_true')
args = parser.parse_args()
if not 1 <= args.velocity <= 127:
    parser.error('Velocity must be in 1..127')
probe = fx/'financier-load-check.jsfx'
title = 'desc:Piano load QA\n'
if args.clean:
    if probe.exists() and probe.read_text().startswith(title):
        probe.unlink()
    raise SystemExit

src = (fx/'financier.jsfx').read_text()
head, tail = src.split('@block')
block, sample = tail.split('@gfx')[0].split('@sample')
# Inject MIDI directly. Skip host I/O but keep the envelope and gain setup.
layer = (fx/'layer-voice.jsfx-inc').read_text().split('@init')[1]
head = head.replace('import layer-voice.jsfx-inc', '').replace('@init', '@init\n'+layer.replace('pf_midi_block();', ''))
sample = sample.replace('spl0=spl1=', 'qa_out=')
assert 'function pf_layer_block' in head and 'qa_out=' in sample
rows = preset_bank(fx/'financier.jsfx')
assert len(rows)==3
presets = ''
for i, (name, values) in enumerate(rows.items()):
    assert len(values)==6
    presets += f'qa_bank=={i} ? (strcpy(#qa_name,"{name}");' + ''.join(
        f'qa_param[{j}]={v};' for j,v in enumerate(values,1)) + ');\n'
block = re.sub(r'slider(\d)', r'qa_param[\1]', block)
sample = re.sub(r'slider(\d)', r'qa_param[\1]', sample)
with probe.open('x') as f:
    f.write(title+head.split('\n',1)[1]+'''
qa_velocity='''+str(args.velocity)+''';
qa_param=pf_reserve(7);
qa_keys=pf_reserve(8);
mem_set_values(qa_keys,0,7,12,16,19,23,26,31);
qa_result=pf_reserve(12);
memset(qa_result,0,12);
qa_case=qa_hit=qa_fail=0; pf_gain_limit=pf_gain(-0.999);
@sample
spl0=spl1=0;
@gfx 640 280
gfx_setfont(1,"Arial",17); gfx_set(1,0.87,0.76);
qa_case<6 ? (
  qa_bank=floor(qa_case/2);
  qa_down=qa_case%2;
  '''+presets+block+'''
  !qa_hit ? (
    pf_voice_silence(0); pf_midi_event(176,64,127*qa_down);
    qa_j=0; loop(24, sympathetic[4*qa_j+2]=sympathetic[4*qa_j+3]=0; qa_j+=1;);
    ring_left=0; layer_gain=layer_target; piano_gain=1;
  );
  // Same 8-note voicing over 12 roots. Discard one warmup chord for timing.
  qa_root=36+(qa_hit*7)%12;
  qa_i=0; qa_len=srate/8;
  qa_start=time_precise();
  loop(qa_len,
    qa_i==0 || qa_i==floor(qa_len*0.75) ? (
      qa_j=0;
      loop(8,
        pf_midi_event(qa_i==0 ? 144 : 128,qa_root+qa_keys[qa_j],qa_velocity);
        qa_j+=1;
      );
    );
    '''+sample+'''
    !(abs(qa_out)<=pf_gain_limit) ? qa_fail=1;
    qa_result[qa_case]=max(qa_result[qa_case],abs(qa_out));
    qa_i+=1;
  );
  qa_elapsed=time_precise()-qa_start;
  qa_hit ? qa_result[6+qa_case]+=qa_elapsed*800/12;
  (qa_hit+=1)==13 ? (
    !(qa_result[qa_case]>0.01) ? qa_fail=1;
    qa_case+=1; qa_hit=0;
  );
);
gfx_x=14; gfx_y=12;
gfx_printf("%d Hz    Vel %d    %s    peak / DSP time as %% of audio",srate,qa_velocity,
  qa_case<6 ? "Running" : qa_fail ? "FAIL" : "PASS");
qa_row=0;
loop(6,
  qa_bank=floor(qa_row/2);
  '''+presets+'''
  gfx_x=14; gfx_y=50+35*qa_row;
  gfx_printf("%s    CC64 %s",#qa_name,qa_row%2 ? "on" : "off");
  gfx_x=215;
  gfx_printf("%+.2f dBFS        %.2f %%",pf_db(qa_result[qa_row]),qa_result[6+qa_row]);
  qa_row+=1;
);
''')
folder = Path(tempfile.mkdtemp(prefix='Piano-'))
for rate in (48000,96000):
    path = folder/f'Piano{rate}.RPP'
    path.write_text(f'''<REAPER_PROJECT 0.1 "7.35" 0
  SAMPLERATE {rate} 1 0
  <TRACK
    MAINSEND 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
      BYPASS 0 0 0
      <JS "petit-fours/{probe.name}" ""
        -
      >
    >
  >
>
''')
    print(path)
