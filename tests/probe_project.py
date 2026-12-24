"""REAPER fixtures for installed products and project-local JSFX."""
from pathlib import Path
import re
import tempfile

from native_source import fx


class LocalProject:
    """Keep generated JSFX beside the RPP, out of the installed Effects tree."""

    def __init__(self, name):
        self.folder = Path(tempfile.mkdtemp(prefix=name+'-'))
        self.effects = self.folder/'Effects'
        self.effects.mkdir()

    def effect(self, name, code):
        if Path(name).name != name:
            raise ValueError(name)
        with (self.effects/name).open('x') as out:
            out.write(code)
        self.dependencies(code)

    def dependencies(self, code):
        for lib in re.findall(r'(?:^[ \t]*import[ \t]+|include\(")([\w.-]+\.jsfx-inc)', code, re.M):
            dest = self.effects/lib
            if not dest.exists():
                data = (fx/lib).read_bytes()
                dest.write_bytes(data)
                self.dependencies(data.decode())

    def note(self, name, effect, code, state=''):
        block = self.block(effect, code, state=state)
        self.muted(name, [block], items=NOTE, tempo=100)

    def muted(self, name, blocks, rate=0, show=True, items='', tempo=120):
        path = self.folder/(name+'.RPP')
        window = '      SHOW 1\n      LASTSEL 0\n' if show else ''
        path.write_text(f"""<REAPER_PROJECT 0.1 "7.86" 0
  TEMPO {tempo} 4 4
  SAMPLERATE {rate} {int(bool(rate))} 0
  <TRACK
    MAINSEND 0 0
    <FXCHAIN
{window}{''.join(blocks)}    >
{items}  >
>
""")
        print(path)

    def block(self, name, code, params='-', state=''):
        self.effect(name, code)
        return fx_block(name, params, state)


def fx_block(name, params, state):
    return f'      BYPASS 0 0 0\n      <JS "{name}" ""\n        {params}\n      >\n{state}      WAK 0 0\n'


NOTE = """    <ITEM
      POSITION 0
      LENGTH 9.6
      LOOP 0
      <SOURCE MIDI
        HASDATA 1 960 QN
        E 0 90 3c 60
        E 960 80 3c 00
        E 14400 b0 7b 00
      >
    >
"""


def project(effect, params='-', state='', send=0):
    """A single note using the installed product, including for media tests."""
    return f"""<REAPER_PROJECT 0.1 "7.86" 0
  TEMPO 100 4 4
  <TRACK
    MAINSEND {send} 0
    <FXCHAIN
      SHOW 1
      LASTSEL 0
{fx_block('petit-fours/'+effect, params, state)}    >
{NOTE}  >
>
"""
