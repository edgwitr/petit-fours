"""Reopen a saved mouse probe with the unmodified product and no second gesture.
Save the printed project in REAPER, then run --check ORIGINAL SAVED.
"""
import base64
from pathlib import Path
import re
import sys

from native_source import fx
from probe_project import LocalProject

# File stem, persisted sliders, serialized float count. Pastry Brush's Out is live.
panels = {
    'nougat-check.jsfx': ('whoopie-pie', range(1, 6), 0),
    'pattern-check.jsfx': ('pastry-brush', (1, 4, 5, 6, 7, 8), 68),
    'biscuit-check.jsfx': ('macaron', range(1, 31), 160),
}


def read(path):
    text = path.read_text()
    assert re.findall(r'^    MAINSEND (\d+)', text, re.M) == ['0'], path
    (name, params), = re.findall(r'^      <JS "?([^" ]+)"? .*\n +([^\n]+)', text, re.M)
    _, slots, count = panels[name]
    values = params.split()
    chunks = re.findall(r'<JS_SER\s+([^>]+)>', text)
    assert len(chunks) == int(count > 0), path
    state = base64.b64decode(chunks[0]) if chunks else b''
    assert len(state) == count * 4, path
    return name, tuple(values[i-1] for i in slots), state


def restore(path):
    name, _, _ = read(path)
    stem = panels[name][0]
    trial = LocalProject('Restore')
    trial.effect(name, (fx/(stem+'.jsfx')).read_text())
    out = trial.folder/(stem+'.RPP')
    data = path.read_bytes()
    assert data.count(b'      SHOW 0') == 1, 'Close the FX chain before saving'
    out.write_bytes(data.replace(b'      SHOW 0', b'      SHOW 1', 1))
    print(out)


if __name__ == '__main__':
    if sys.argv[1] == '--check':
        original, saved = map(Path, sys.argv[2:])
        assert original.resolve() != saved.resolve()
        assert b'      SHOW 0' in saved.read_bytes(), 'Close the FX chain and save the restored project'
        assert read(original) == read(saved), saved
        print(saved.stem, 'controls and serialized data match')
    else:
        restore(Path(sys.argv[1]))
