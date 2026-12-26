"""Run muted MIDI event comparisons on the same held notes. Inspect the last FX."""
from probe_project import LocalProject, fx_block
from native_source import fx, probe_source

trial = LocalProject('MidiCompare')
src = (fx/'cookie-cutter.jsfx').read_text()
# Feed a collision, two simultaneous notes, and a separate channel. No instrument.
send = trial.block('input-check.jsfx', '''desc:QA input
@block
play_state&1 ? (
  !sent ? (
    midisend(0,145,61,83); midisend(0,145,62,87); midisend(0,146,61,96);
    sent=1;
  );
  sent==1 && play_position>=1 ? (
    midisend(0,129,61,10); midisend(0,145,62,0); midisend(0,130,61,17);
    midisend(0,177,64,127); midisend(0,177,64,0);
    sent=2;
  );
) : sent=0;
''')
trial.effect('output-check.jsfx', '''desc:QA output
options:gmem=PetitFoursMidiQA
slider1:0<0,10,1>Case
@init
mem_set_values(0,145,62,83,146,62,96,145,62,0,130,62,17,177,64,127,177,64,0);
@block
play_state&1 && !started ? count=bad=0;
started=play_state&1;
while(midirecv(t,m,k,v)) (
  started && ((m&240)!=176 || k==64) ? (
    count<12 ? (out=128+count*3; out[0]=m; out[1]=k; out[2]=v;);
    i=count*3; bad+=m!=i[0] || k!=i[1] || v!=i[2];
    count+=1;
  );
);
base=8+slider1*8;
gmem[base]=count; gmem[base+1]=bad;
idx=0; loop(6, gmem[base+2+idx]=128[idx]; idx+=1;);
@gfx 760 380
gfx_set(1,1,1); gfx_setfont(1,"Arial",16); gfx_x=gfx_y=10;
gfx_printf("Snap comparison   %s   %d events",count==6 && !bad && gmem[100]==1 ? "PASS" : "inspect",count);
j=0; loop(11,
  pos=8+j*8; gfx_x=245; gfx_y=38+j*22;
  gfx_printf("%2d     %3d events    %3d  %3d  %3d     %3d  %3d  %3d",j,gmem[pos],gmem[pos+2],gmem[pos+3],gmem[pos+4],gmem[pos+5],gmem[pos+6],gmem[pos+7]); j+=1;
);
i=0; loop(min(count,12),gfx_x=10; gfx_y=38+i*22; out=128+3*i;
gfx_printf("%d    %d    %d",out[0],out[1],out[2]);i+=1;);
''')
modes = [
    ('MIDI/midi_maptokey','0 0 0 127'), ('MIDI/midi_arp','1 1 1'),
    ('MIDI/midi_chorderizer','4 7'), ('schwa/midi_humanizer','-'),
    ('MIDI/midi_delay','50'), ('MIDI/midi_note_repeater','1'),
    ('MIDI/midi_velocitycontrol','0.5'), ('MIDI/midi_note_filter','62 127 1'),
    ('MIDI/midi_note2channel','61 4'), ('MIDI/sequencer_megababy','-')]
checks = """
function expect(result,want) (failed+=result!=want;);
expect(tapioca_route(15,159,61,81,1,0,2741),62);
expect(tapioca_route(15,175,61,45,0,1,4095),62);
expect(tapioca_route(15,159,61,90,0,1,4095),-1);
expect(tapioca_route(0,159,61,80,0,0,4095),61);
expect(tapioca_route(0,159,61,90,0,0,4095),61);
expect(tapioca_route(0,143,61,0,1,0,2741),61);
expect(tapioca_route(0,159,61,0,1,0,2741),61);
expect(tapioca_route(15,143,61,0,0,1,4095),-1);
expect(tapioca_route(15,143,61,0,0,1,4095),62);
expect(tapioca_route(15,159,61,90,1,0,2741),62);
expect(tapioca_route(15,191,123,0,0,0,4095),123);
expect(tapioca_route(15,159,61,90,0,0,4095),61);
expect(tapioca_route(15,143,61,0,0,0,4095),61);
gmem[100]=failed+1;
"""
source = probe_source(src,'desc:Cookie Cutter QA').replace('gmem=PetitFoursTheme','gmem=PetitFoursMidiQA')
trial.effect('pearl-check.jsfx',source.replace('@block',checks+'@block'))
tracks = []
for name,params in [('pearl-check.jsfx','50 60 12 1 0 - - - 1')]+modes:
    monitor = fx_block('output-check.jsfx',str(len(tracks)),'')
    show = '      SHOW 3\n      LASTSEL 2' if not tracks else '      SHOW 0'
    tracks.append(f'''  <TRACK
    NAME "{name}"
    MAINSEND 0 0
    <FXCHAIN
{show}
{send}{fx_block(name,params,'')}{monitor}    >
  >
''')
path=trial.folder/'MIDI.RPP'
path.write_text('<REAPER_PROJECT 0.1 "7.86" 0\n  TEMPO 120 4 4\n  MARKER 1 4 "End" 0 0 1 B 0\n'+''.join(tracks)+'>\n')
print(path)

# Preview both palettes without touching the user's theme settings.
panels = []
for width, height in [(520,344),(390,258)]:
    for theme in (1,2):
        panel = source.replace('@gfx 520 344', f'@gfx {width} {height}\ngmem[0]={theme};')
        panels.append(trial.block(f'panel-{width}-{theme}.jsfx',panel,
                                  f'50 60 12 1 0 - - - {theme%2}'))
trial.muted('SnapTest', panels)
