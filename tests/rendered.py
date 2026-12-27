"""Play one product, and any effects behind it, offline in REAPER and return its two channels."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from listen import audio
from native_source import fx


def render(product, values, events, length, rate, behind=None):
    """Events are (second, status, data 1, data 2). Releases come before blows at the same time."""
    chain = '\n'.join(f'''      BYPASS 0 0 0
      <JS "<Project>/{name}.jsfx" ""
        {setting}
      >
      WAK 0 0''' for name, setting in [(product, values)]+(behind or []))
    tick, lines = 0, []
    for second, status, a, b in sorted(events, key=lambda e: (round(e[0]*1920), e[1] == 0x90)):
        at = round(second*1920)
        lines.append(f'E {at-tick} {status:02x} {a:02x} {b:02x}')
        tick = at
    lines.append(f'E {round(length*1920)-tick} b0 7b 00')
    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder).resolve()
        shutil.copytree(fx, folder/'Effects')
        (folder/'Notes.RPP').write_text(f'''<REAPER_PROJECT 0.1 "7.0" 0
  TEMPO 120 4 4
  SAMPLERATE {rate} 1 0
  RENDER_FILE "{folder}"
  RENDER_PATTERN "Notes"
  RENDER_FMT 0 2 {rate}
  RENDER_RANGE 1 0 0 18 1000
  <RENDER_CFG
    ZXZhdxgAAA==
  >
  <TRACK
    <FXCHAIN
{chain}
    >
    <ITEM
      POSITION 0
      LENGTH {length}
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        {(chr(10)+' '*8).join(lines)}
      >
    >
  >
>
''')
        reaper = os.environ.get('REAPER') or shutil.which('reaper') or '/Applications/REAPER.app/Contents/MacOS/REAPER'
        subprocess.run([reaper, '-nosplash', '-renderproject', str(folder/'Notes.RPP')], capture_output=True, timeout=300)
        got, left, right = audio(folder/'Notes.wav')
    assert got == rate and len(left) > 0.99*length*rate
    return left, right
