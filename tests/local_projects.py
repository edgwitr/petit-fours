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
    'physical 48000', 'physical 96000',
    'standalone', 'midi', 'load', 'source_parity HEAD', 'confiserie_groups',
    'confiserie_automation', 'confiserie_sift_undo', 'confiserie_gui',
    'confiserie_gui --light', 'glacerie_gui', 'glacerie_gui --stripe', 'cinnamon',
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
        assert 'MAINSEND 0' in text, case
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
        installed = {'PFTir.RPP': ['rocky-road'], 'SliceQA.RPP': ['patisserie','confiserie'],
                     'Media.RPP': ['truffle','rice-pudding','baked-alaska','glacerie','confiserie']}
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
                for p in ('patisserie','confiserie','glacerie','baked-alaska')]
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
    if name == 'standalone':
        assert len(used) == len(PRODUCTS)
    for path in local.iterdir():
        for ref in re.findall(r'(?:^\s*import\s+|include\(")([^"\s]+)', path.read_text(), re.M):
            if case in ('shaper', 'band_controls', 'hosts', 'glacerie_gui', 'glacerie_gui --stripe', 'pattern_gui', 'biscuit_gui', 'nougat_gui', 'ribbon --panel', 'fold_mix --panel') and ref == 'panel.jsfx-inc':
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
