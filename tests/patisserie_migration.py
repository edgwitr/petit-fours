"""Compare v2 demo voices with the pre-migration revision in a muted REAPER tab.
Wait for As Wired, close FX, save, undo Edit FX and save, redo and save.
Use --check RPP with timestamped Backups. Run --clean after closing both tabs.
"""
import base64
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import native_source

fx=Path(__file__).resolve().parents[1]/'Effects'
fixture=fx/'patisserie-migration-check.jsfx'
header='desc:Patisserie Migration QA'
if '--clean' in sys.argv:
    if fixture.exists() and fixture.read_text().startswith(header):
        fixture.unlink()
    sys.exit()

def demo(name):
    return (fx.parent/'Examples'/(name+'.RPP')).read_text()

def chunk(text):
    return base64.b64decode(re.search(r'<JS_SER\s+([^>]+)>',text)[1])

if '--check' in sys.argv:
    project=Path(sys.argv[sys.argv.index('--check')+1])
    backups=sorted((project.parent/'Backups').glob(project.stem+'-*.rpp-bak'))
    name=re.search(r'NAME "Migration (Patisserie|Clockwork)"',project.read_text())[1]
    original=chunk(demo(name))
    assert len(backups)>=3
    for f,v in zip(backups[-3:]+[project],(2,3,2,3)):
        assert chunk(f.read_text())==struct.pack('<f',v)+original[4:],f
    print(name,'v2 -> v3 -> undo -> redo payloads OK')
    sys.exit()

# Run the previous planner and renderer against the same restored modules.
# Supply identical noise to Flour on both passes. All DSP runs on the GUI thread.
def previous(part):
    text=subprocess.check_output(['git','show','21e75e6:Effects/patisserie-'+part+'.jsfx-inc'],
                                 cwd=fx,text=True)
    return re.sub(r'pastry_(plan|transport|voice|tick)\(',r'old_\1(',text)

source=native_source.host_sections(fx/'patisserie.jsfx').replace('desc:Petit Fours - Patisserie',header)
init,rest=source.split('@serialize')
serialize=rest.split('@block')[0]
panel=rest.split('@gfx 974 668')[1]
noise=re.search(r'function pf_noise_tick.*?\n\);',(fx/'generator.jsfx-inc').read_text(),re.S)[0]
noise=noise.replace('pf_noise()','(qa_seed=(qa_seed*16807)%2147483647; qa_seed/1073741824-1;)')
src=init+previous('plan')+previous('voice')
src=src.replace('pf_noise_tick(','qa_noise_tick(').replace('function pastry_voice(',noise.replace('pf_noise_tick','qa_noise_tick')+'\nfunction pastry_voice(')
src+='''
qa_ref=pf_reserve(ceil(srate));
@serialize
'''+serialize+'''
@sample
spl0=spl1=0;
@gfx 974 668
qa_frame+=1;
qa_frame==1 ? (
  qa_run=qa_max=qa_error=0;
  loop(2,
    memset(0,0,events); memset(snapshot,0,solo+stride-snapshot);
    age=auto_mode=running=qa_i=0; qa_seed=rebuild=1;
    gain=pf_gain(slider1);
    qa_run ? (pastry_transport(1); pastry_plan(1);) :
             (old_transport(1); old_plan(1););
    !slider3 ? pf_midi_event(144,57,72);
    loop(ceil(srate),
      !slider3 && qa_i==floor(srate*0.25) ? pf_midi_event(128,57,0);
      qa_run ? qa_error=max(qa_error,abs(pastry_tick()-qa_ref[qa_i])) : (
        qa_ref[qa_i]=old_tick(); qa_max=max(qa_max,abs(qa_ref[qa_i]));
      );
      qa_i+=1;
    );
    qa_run+=1;
  );
  qa_ok=classic && patch_ok && qa_max>0.001 && qa_max<1 && qa_error<0.000000001;
);
selected=pastry_midi();
'''+panel.replace('ui_edit_begin();','ui_edit_begin(); qa_frame==90 && qa_ok ? pastry_playback(0);')+'''
sprintf(#result,"%s  Peak %.5f  Diff %.10f",qa_ok ? "PASS" : "FAIL",qa_max,qa_error);
ui_ink(); ui_text(313,26,#result,3,1);
'''
with fixture.open('x') as f:
    f.write(src)
for name in ('Patisserie','Clockwork'):
    track=demo(name).split('    <ITEM')[0].split('  <TRACK')[1].split('\n  >')[0]
    track=track.replace('NAME "Patisserie"',f'NAME "Migration {name}"').replace('MAINSEND 1','MAINSEND 0')
    with tempfile.NamedTemporaryFile(mode='w',prefix='Migration'+name,suffix='.RPP',delete=False) as f:
        f.write('<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 100 4 4\n  <TRACK'+
                track.replace('patisserie.jsfx',fixture.name)+'\n  >\n>\n')
        print(f.name)
