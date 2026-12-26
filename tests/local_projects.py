"""Smoke-test local REAPER generators without installing or loading any effects."""
from pathlib import Path
import base64
import struct
import wave
import os
import re
import subprocess
import sys
import tempfile

from native_source import fx, PRODUCTS, libraries
from probe_project import LocalProject, simulated_input

tests = Path(__file__).resolve().parent
cases = [
    'piano_attack', 'piano_attack --survey', 'piano_attack --focus', 'piano_attack --tail', 'piano_attack --strike', 'piano_attack --board', 'piano_load', 'physical 48000', 'physical 96000',
    'standalone', 'midi', 'load', 'source_parity HEAD', 'charlotte_groups',
    'charlotte_automation', 'charlotte_sift_undo', 'charlotte_gui',
    'charlotte_gui --light', 'assort_gui', 'assort_gui --stripe', 'cinnamon',
    'mint_gui', 'sprout_gui', 'patisserie_gui', 'patisserie_gui --wide', 'patisserie_file',
    'keys_gui', 'sources_gui', 'sources_gui --audio', 'biscuit_gui',
    'meter_gui', 'nougat_gui', 'pattern_gui',
    'cinnamon_undo', 'cinnamon_undo --replace', 'patisserie_undo', 'undo_media',
    'tiramisu_gui', 'tiramisu_gui --undo', 'drops', 'sampler_move', 'sampler_move --ice', 'sampler_move --mixed', 'slice_hosts', 'media',
    'ganache', 'ganache --fixed', 'ganache --baseline', 'ganache_hosts',
    'ganache_hosts --pantry', 'ganache_hosts --drop', 'ganache_hosts --drop --list', 'portable_ir',
    'shaper', 'pump', 'tape', 'band_lanes', 'band_lanes --stock', 'band_controls',
    'compression', 'duck', 'ribbon', 'ribbon --panel', 'fx_parity', 'rack_stress', 'rack_profile', 'live_rack', 'live_rack --long', 'live_rack --long --reselect', 'echo_ring', 'ir_cost', 'ir_transfer', 'drive_cost', 'fold_mix', 'fold_mix --panel', 'hosts', 'ingredients', 'midi_compare',
]


# The reference recordings are optional and never fetched during tests.
steinway = fx.parent/'Examples/Media/Steinway-B'
notes = {'C6': 84, 'E6': 88, 'A6': 93, 'C7': 96, 'E7': 100}
if all((steinway/f'mf{note}.aiff').is_file() for note in notes):
    cases.extend(['piano_attack --reference', 'piano_attack --ring'])
hold_notes = {'C6': 84, 'E6': 88, 'D6': 86, 'A5': 81, 'G6': 91}
board_labels = {'--hold': ('AB', 'AC'), '--knock': ('AC', 'AD'),
                '--width': ('AD', 'AE'), '--shimmer': ('AE', 'AF'),
                '--action': ('AF', 'AG'), '--contrast': ('AF', 'AH', 'AI')}
if all((steinway/f'mf{note}.aiff').is_file() for note in hold_notes):
    if (steinway/'mfE7.aiff').is_file():
        board_labels['--bloom'] = ('AF', 'AJ')
    cases.extend(f'piano_attack {option}' for option in board_labels)


unison_notes = {'E7': 100, 'C7': 96, 'A6': 93}
if all((steinway/f'mf{note}.aiff').is_file() for note in unison_notes):
    board_labels['--unison'] = ('AJ', 'AK', 'AL', 'AM')
    cases.append('piano_attack --unison')


rim_notes = {'C7': 96, 'E7': 100, 'C6': 84, 'E6': 88, 'A5': 81}
if all((steinway/f'mf{note}.aiff').is_file() for note in rim_notes):
    board_labels['--rim'] = ('AM', 'AN', 'AO')
    board_labels['--open'] = ('AO', 'AP', 'AQ')
    board_labels['--balance'] = ('AQ', 'AR', 'AS')
    cases.extend(['piano_attack --rim', 'piano_attack --open', 'piano_attack --balance'])


if all((steinway/f'{level}{note}.aiff').is_file() for note in rim_notes for level in ('pp', 'mf', 'ff')):
    cases.extend(['piano_attack --dynamics', 'piano_attack --touch'])


def snapshot():
    return {p.name: p.stat().st_mtime_ns for p in fx.iterdir() if p.is_file()}


def run(folder, name, *args):
    return subprocess.check_output(
        [sys.executable, '-B', tests/(name+'.py'), *args], cwd=tests.parent,
        env=dict(os.environ, TMPDIR=str(folder)), text=True).splitlines()


def check_move(folder, path):
    # Stand in for REAPER's save. Derive the expected floats from the WAV.
    wav = path.with_name('PF-portable-only.wav')
    with wave.open(str(wav)) as stream:
        count = stream.getnframes()
        samples = stream.readframes(count)
        header = struct.pack('<3f', count, stream.getframerate(), stream.getnchannels())
    pcm = b''.join(struct.pack('<f', v/32768) for v, in struct.iter_unpack('<h', samples))
    state = base64.b64encode(header+pcm).decode()
    path.write_text(path.read_text().replace('      WAK',f'      <JS_SER\n        {state}\n      >\n      WAK'))
    effects = path.parent/'Effects'
    # Ensure relocation uses the saved project's libraries, without extra files.
    with (effects/'math.jsfx-inc').open('a') as out:
        out.write('\n// local revision\n')
    (effects/'unrelated.wav').write_bytes(b'unrelated')
    moved = Path(run(folder,'portable_ir','--check',path)[-1])
    assert moved.parent != path.parent and moved.read_bytes() == path.read_bytes()
    assert not wav.exists() and wav.with_suffix('.offline').is_file()
    assert set(moved.parent.iterdir()) == {moved, moved.parent/'Effects'}
    assert {p.name:p.read_bytes() for p in (moved.parent/'Effects').iterdir()} == {
        p.name:p.read_bytes() for p in effects.iterdir() if p.suffix in ('.jsfx','.jsfx-inc')}


def check(case, folder):
    name, *args = case.split()
    output = run(folder, name, *args)
    paths = [Path(line) for line in output if line.endswith('.RPP')]
    assert paths, case
    local = paths[0].parent/'Effects'
    assert local.parent.parent.resolve() == folder.resolve() and local.is_dir(), local
    used = set()
    for path in paths:
        text = path.read_text()
        assert path.parent == local.parent
        assert 'MAINSEND 0' in text or name == 'piano_attack', case
        refs = re.findall(r'<JS "([^"]+)"', text)
        if name in ('keys_gui', 'sources_gui'):
            example = 'SugarKeys' if name == 'keys_gui' else 'Sesame'
            source = (fx.parent/'Examples'/(example+'.RPP')).read_text()
            products = (re.findall(r'<JS "([^"]+)"', source) if name == 'keys_gui'
                        else ['petit-fours/butter.jsfx', 'petit-fours/piping-bag.jsfx'])
            assert [r for r in refs if '/' in r] == products, case
            assert text.count('PLINK ') == (source.count('PLINK ')+4 if name == 'keys_gui' else 2)
            assert 'MAINSEND 1' not in text
            refs = [r for r in refs if '/' not in r]
        installed = {'PFTir.RPP': ['rocky-road'], 'SliceQA.RPP': ['patisserie','sweets'],
                     'Media.RPP': ['truffle','rice-pudding','baked-alaska','dobos-torte','sweets']}
        if path.name in installed:
            products = ['petit-fours/'+stem+'.jsfx' for stem in installed[path.name]]
            assert refs[-len(products):] == products, case
            refs = refs[:-len(products)]
        if path.name == 'MIDI.RPP':
            assert sum('/' in ref for ref in refs) == 10
            refs = [ref for ref in refs if '/' not in ref]
        if case == 'band_lanes --stock':
            assert refs[1:3] == ['loser/3BandSplitter','loser/3BandJoiner']
            refs = refs[:1]+refs[3:]
        if name == 'hosts':
            assert len(refs)==10 and refs[6:]==['petit-fours/'+p+'.jsfx'
                for p in ('patisserie','sweets','dobos-torte','baked-alaska')]
            refs = refs[:6]
        assert refs and all(Path(ref).name == ref for ref in refs), case
        used.update(refs)
    assert used == {p.name for p in local.glob('*.jsfx')}, case
    if name=='live_rack':
        assert 'NCHAN 4' in text and 'LENGTH 120' in text and text.count(' 90 ')==8
        assert 'LASTSEL 1' in text and refs==['key.jsfx','live.jsfx']
        ir=local.parent/'impulse.wav'
        frames=384000 if '--long' in args else 96000
        code=(local/'live.jsfx').read_text()
        assert ir.stat().st_size==44+4*frames and str(ir) in code
        if '--reselect' in args:
            assert 'QA_RESELECT' not in code and 'gmem=PFProbe' in code and str(ir) in (local/'impulse.jsfx-inc').read_text()
        assert 'pf_box_start(fx_state)' in code and 'qa_worst=max' in code
    if case.startswith('piano_attack ') and args[0] in ('--reference', '--ring', *board_labels):
        keys = hold_notes if args[0] in board_labels else notes
        if args[0] == '--bloom':
            keys = {**hold_notes, 'E7': 100}
        elif args[0] == '--unison':
            keys = unison_notes
        elif args[0] in ('--rim', '--open', '--balance'):
            keys = rim_notes
        order = list(reversed(keys)) if case.endswith('--ring') else list(keys)
        variants = {'--reference': ('W', 'AA'), '--ring': ('AA', 'AB'), **board_labels}[args[0]]
        labels = ('Steinway mf', *variants)
        tracks = text.split('  <TRACK')[1:]
        assert len(tracks) == len(labels)*len(keys)
        for i, track in enumerate(tracks):
            group, slot = divmod(i, len(labels))
            note = order[group]
            label = labels[slot]
            assert f'NAME "{note} {label}"' in track and f'POSITION {2*i}\n' in track
            if slot == 0:
                assert f'FILE "{steinway}/mf{note}.aiff"' in track and '<JS ' not in track
            else:
                assert f'E 0 90 {keys[note]:02x} 5a' in track
                first = len(variants)*group
                effect = (local/refs[first+slot-1]).read_text()
                assert ('piano_out-side' in effect) == ('AB' <= label <= 'AS')
                assert ('hold_rate=' in effect) == ('AC' <= label <= 'AS')
                assert ('frame+10,465,' in effect) == ('AD' <= label <= 'AS')
                assert ('side_low' in effect) == ('AE' <= label <= 'AS')
                assert ('voice+=6*transfer' in effect) == ('AF' <= label <= 'AH')
                assert ('1.58*(lateral-side_low)' in effect) == ('AF' <= label <= 'AH')
                assert ('action_mid=' in effect) == ('AG' <= label <= 'AI')
                assert ('side=(action_side+' in effect) == ('AG' <= label <= 'AI')
                assert ('9*mechanism' in effect) == (label in ('AH', 'AI'))
                assert ('voice+=23*transfer' in effect) == (label in ('AI', 'AJ', 'AK'))
                assert ('2.75*(lateral-side_low)' in effect) == ('AI' <= label <= 'AS')
                assert ('rim.pf_room_tick' in effect) == ('AN' <= label <= 'AS')
                assert ('drive-own[i]' in effect) == ('AP' <= label <= 'AS')
                assert ('pf_body_radiate(q,2,drive)' in effect) == ('AQ' <= label <= 'AS')
                if args[0] == '--balance':
                    baseline = (local/refs[first]).read_text().split('@init')[1]
                    candidate = effect.split('@init')[1]
                    assert candidate.count('0.05*0.59386*layer_gain*ring_') == (0 if label == 'AQ' else 2)
                    assert ('voice+=(2+8*max' in candidate) == (label == 'AS')
                    if label == 'AR':
                        assert candidate.replace('0.05*0.59386*layer_gain*ring_', '0.59386*layer_gain*ring_') == baseline
                elif label in ('AP', 'AQ'):
                    baseline = (local/refs[first]).read_text().split('@init')[1]
                    candidate = effect.split('@init')[1]
                    assert candidate.split('open_count=')[0] == baseline.split('@block')[0]
                    assert 'own[p[1]-first_open]+=voice;' in candidate
                    assert candidate.split('rim.pf_room_tick')[1] == baseline.split('rim.pf_room_tick')[1]
                if args[0] == '--rim' and label in ('AN', 'AO'):
                    dry = (local/refs[first]).read_text().split('@init')[1]
                    candidate = effect.split('@init')[1]
                    assert candidate.split('rim.pf_room_init')[0] == dry.split('@block')[0]
                    assert candidate.split('@block')[1].split('rim.pf_room_tick')[0] == dry.split('@block')[1].split('piano_gain=pf_crown')[0]
                    assert candidate.split('piano_gain=pf_crown')[1] == dry.split('piano_gain=pf_crown')[1]
                    assert 'import reverb.jsfx-inc' in effect
                    if label == 'AO':
                        mild = (local/refs[first+1]).read_text().split('@init')[1]
                        assert candidate != mild and candidate.replace('1.15*0.5*', '0.6*0.5*') == mild
                if label in ('AG', 'AH'):
                    baseline = (local/refs[first]).read_text()
                    # The direct pickup belongs after the bridge and board.
                    end = 'radiated=piano_board(sum+resonance+mechanism+impact,low_sum);'
                    assert end in effect and effect.split('@init')[1].split(end)[0] == baseline.split('@init')[1].split(end)[0]
                if args[0] == '--unison':
                    baseline = (local/refs[first]).read_text().split('@init')[1]
                    candidate = effect.split('@init')[1]
                    cap = '  spread=min(spread,2400/hz);\n'
                    taper = '(23-17*min(1,max(0,(p[1]-91)/9)))'
                    assert (cap in candidate) == (label in ('AK', 'AM'))
                    assert (taper in candidate) == (label in ('AL', 'AM'))
                    assert candidate.replace(cap, '').replace(taper, '23') == baseline
                elif label in ('AI', 'AJ'):
                    # AI vs AH and AJ vs AF differ only in the board settings.
                    close = (local/refs[first+slot-2]).read_text()
                    assert effect.split('@init')[1].replace('23*transfer', '6*transfer').replace(
                        '2.75*(lateral', '1.58*(lateral') == close.split('@init')[1]
    if case in ('piano_attack --dynamics', 'piano_attack --touch'):
        touch = args[0] == '--touch'
        label = 'AT' if touch else 'AS'
        expected = ['Piano-Touch-Tone.RPP', 'Piano-Touch.RPP'] if touch else ['Piano-Dynamics.RPP', 'Piano-Range.RPP']
        assert [p.name for p in paths] == expected
        matched = paths[0].read_text()
        assert re.sub('VOLPAN .*', '', matched) == re.sub('VOLPAN .*', '', text)
        trims = re.findall('VOLPAN .*', text)
        for i in range(0, 30, 6):
            assert trims[i:i+6] == trims[i:i+2]*3
        assert trims != re.findall('VOLPAN .*', matched)
        tracks = text.split('  <TRACK')[1:]
        assert len(tracks) == 30 and len(refs) == 15
        baseline = (local/refs[0]).read_text().split('@init')[1]
        assert 'voice+=(2+8*max' in baseline
        assert ('touch=pf_reserve(2*voices)' in baseline) == touch
        assert ('level*=touch[p/stride]' in baseline) == touch
        for i, ref in enumerate(refs):
            note = list(rim_notes)[i//3]
            level, velocity = [('pp', 40), ('mf', 90), ('ff', 127)][i%3]
            recorded, model = tracks[i*2:i*2+2]
            assert f'FILE "{steinway}/{level}{note}.aiff"' in recorded
            assert f'POSITION {4*i}\n' in recorded and f'POSITION {4*i+2}\n' in model
            assert f'NAME "{note} {label} {level} v{velocity}"' in model
            assert f'88 35 4.2 15 205 {-24 if touch else -12}' in model
            assert f'E 0 90 {rim_notes[note]:02x} {velocity:02x}' in model
            assert (local/ref).read_text().split('@init')[1] == baseline
    if case == 'piano_attack --survey':
        assert refs == ['AT.jsfx'] and 'touch=pf_reserve' in (local/refs[0]).read_text()
        assert 'RENDER_FMT 0 2 48000' in text and 'LENGTH 792' in text
        events = re.findall(r'E (\d+) 90 (..) (..)', text)
        assert events == [('12' if k == 21 and v == 40 else '72', f'{k:02x}', f'{v:02x}')
                          for k in range(21, 109) for v in (40, 90, 127)]
        assert text.count('E 36 b0 78 00') == 264
    if case == 'piano_attack --focus':
        assert path.name == 'C6-Measure.RPP' and 'LENGTH 324' in text
        assert refs == ['AT.jsfx'] and 'p[2]<8' in (local/refs[0]).read_text()
        events = re.findall(r'E (\d+) 9(.) (..) (..)', text)
        assert events == [('12' if (k,v,ch) == (83,40,0) else '72', f'{ch:x}', f'{k:02x}', f'{v:02x}')
                          for k in (83,84,86) for v in (40,90,127) for ch in range(12)]
        for ch in range(12):
            assert text.count(f'E 36 b{ch:x} 78 00') == 9
    if case == 'piano_attack --strike':
        tracks = text.split('  <TRACK')[1:]
        assert len(tracks) == 15
        for i, track in enumerate(tracks):
            label = 'WYZ'[i % 3]
            key = (84, 88, 93, 96, 100)[i // 3]
            assert f'NAME "{label} {key}"' in track and f'POSITION {2*i}\n' in track
            assert f'E 0 90 {key:02x} 5a' in track
            code = (local/refs[i]).read_text()
            assert ('96*bright*(n-1)^2' in code) == (label != 'W')
            assert ('upper_sum+=1.5*bite*transfer' in code) == (label == 'Z')
    if name == 'standalone':
        assert len(used) == len(PRODUCTS)
    for path in local.iterdir():
        for ref in re.findall(r'(?:^\s*import\s+|include\(")([^"\s]+)', path.read_text(), re.M):
            if case in ('shaper', 'band_controls', 'hosts', 'assort_gui', 'assort_gui --stripe', 'pattern_gui', 'biscuit_gui', 'nougat_gui', 'ribbon --panel', 'fold_mix --panel') and ref == 'panel.jsfx-inc':
                panel = (local/ref).read_text()
                assert panel == simulated_input((fx/ref).read_text()), case
                assert 'qa_cap' in panel and 'mouse_cap' not in panel and 'gfx_showmenu(' not in panel
            elif (case=='ganache_hosts --pantry' or (name=='live_rack' and '--reselect' in args)) and ref=='impulse.jsfx-inc':
                if name=='ganache_hosts':
                    ir=local.parent/'Walls.wav'
                    assert 'gmem=PFWalls' in path.read_text()
                assert (local/ref).read_text() == (fx/ref).read_text().replace(
                    'strcpy_fromslider(#ir_link,ir_selector);',f'strcpy(#ir_link,"{ir}");')
            elif name == 'drops' and ref == 'panel.jsfx-inc':
                panel = (local/ref).read_text()
                assert 'qa_event>0' in panel and 'gfx_getdropfile(0,#drop_path)' not in panel
            else:
                assert (local/ref).read_bytes() == (fx/ref).read_bytes(), (case, ref)
    if name == 'portable_ir':
        check_move(folder,paths[0])
    if name == 'undo_media':
        assert len(paths) == 4
        state = '      <JS_SER\n        AAAAAA==\n      >\n'
        load = paths[0]
        load.write_text(load.read_text().replace('      WAK', state+'      WAK'))
        variants = run(folder,name,'--scope',load)
        assert len(variants) == 4
        for variant in map(Path,variants):
            text = variant.read_text()
            assert text.count(state) == 1 and 'MAINSEND 1' not in text
            assert variant.parent != load.parent
            for ref in re.findall(r'<JS "([^"]+)"', text):
                assert (variant.parent/'Effects'/ref).is_file()
    return local


before = snapshot()
with tempfile.TemporaryDirectory(prefix='PF projects ') as tmp:
    folder = Path(tmp)
    lib = folder/'nested.jsfx-inc'
    lib.write_text('include("missing.jsfx-inc");')
    try:
        list(libraries('fixture', 'import nested.jsfx-inc', folder))
    except FileNotFoundError as error:
        assert str(error) == 'fixture -> nested.jsfx-inc -> missing.jsfx-inc'
    else:
        raise AssertionError('missing nested include accepted')
    trial = LocalProject('Conflict', parent=folder)
    trial.copy(lib)
    lib.write_text('different')
    try:
        trial.copy(lib)
    except ValueError:
        pass
    else:
        raise AssertionError('conflicting dependencies accepted')
    for case in cases:
        first = check(case, Path(tmp))
        assert first != check(case, Path(tmp))
        assert snapshot() == before, case
print(len(cases), 'local project cases generated twice, installed Effects unchanged')
