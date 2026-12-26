"""Silent impulse measurement. Open each project, expect PASS at 600 Hz / Q 1."""
import sys
from native_source import fx, probe_source
from probe_project import LocalProject, fx_block

trial = LocalProject('Cotton Candy')
if '--panel' in sys.argv:
    code = (fx/'cotton-candy.jsfx').read_text().replace('@gfx 420 236', '''@gfx 420 236
qa_frame+=1; qa_s=min(gfx_w/420,gfx_h/236);
qa_x=(qa_frame<8 ? 115 : 305)*qa_s;
qa_cap=qa_frame==4 || qa_frame==5 || qa_frame==9 || qa_frame==10;
qa_y=(112+(qa_frame==5 ? 25 : qa_frame==10 ? -25 : 0))*qa_s;
''')
    trial.mouse_probe('ribbon-panel-check.jsfx',code)
    trial.muted('Panel',[fx_block('ribbon-panel-check.jsfx','-','')])
    sys.exit()

for stem in ('cotton-candy', 'dobos-torte', 'sweets'):
    code = probe_source((fx/(stem+'.jsfx')).read_text(), 'desc:Cotton Candy QA '+stem)
    if stem != 'cotton-candy':
        # Configure the actual host before its first routing plan.
        code = code.replace('@block', '''@block
!qa_started ? (
  pf_box_patch(patch,4);
  pf_lane_add(patch,patch+296,51);
  qa_started=1;
);
''', 1)
        # Measure at the rack boundary, before Sweets's output saturation.
        start = 'box.pf_box_render'
        inputs = 'yl=qa_in; yr=0;' if stem=='sweets' else 'spl0=qa_in; spl1=0;'
        outputs = 'qa_y=box.left; qa_r=box.right;'
    else:
        start = 'fx.pf_ribbon'
        inputs = 'spl0=qa_in; spl1=0;'
        outputs = 'qa_y=spl0; qa_r=spl1;'
    assert code.count(start) == 1
    code = code.replace(start,'qa_in=qa_i==0; '+inputs+'\n'+start)
    # At its center a second-order allpass has response -1. For twelve
    # stages H=1, so the real part of the first moment gives group delay.
    code = code.split('@gfx')[0]+outputs+'''
spl0=spl1=0;
qa_i<srate/4 ? (
  qa_w=2*$pi*600/srate;
  qa_c=qa_y*cos(qa_i*qa_w);
  qa_gain+=qa_c; qa_delay+=qa_i*qa_c;
  qa_energy+=qa_y*qa_y; qa_leak=max(qa_leak,abs(qa_r));
  qa_i+=1;
);
@gfx 580 144
qa_expected=48/sin(qa_w);
qa_ok=qa_i>=srate/4 && abs(qa_energy-1)<0.0000001 && abs(qa_gain-1)<0.0000001 &&
  abs(qa_delay-qa_expected)<0.001 && !qa_leak;
gfx_set(1,1,1); gfx_setfont(1,"Arial",17); gfx_x=12; gfx_y=16;
gfx_printf("HOST   %s    Energy %.9f    Center %.9f",qa_ok?"PASS":"CHECK",qa_energy,qa_gain);
gfx_x=12; gfx_y=54;
gfx_printf("Delay %.5f / %.5f samples    Right %.8f",qa_delay,qa_expected,qa_leak);
'''.replace('HOST',stem)
    trial.muted(stem,[trial.block(stem+'-ribbon-check.jsfx',code)])
