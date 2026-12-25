"""REAPER fixtures for installed products and project-local JSFX."""
from pathlib import Path
import tempfile

from native_source import libraries


class LocalProject:
    """Keep generated JSFX beside the RPP, out of the installed Effects tree."""

    def __init__(self, name, parent=None):
        self.folder = Path(tempfile.mkdtemp(prefix=name+'-', dir=parent))
        self.effects = self.folder/'Effects'
        self.effects.mkdir()

    def effect(self, name, code):
        if Path(name).name != name:
            raise ValueError(name)
        with (self.effects/name).open('x') as out:
            out.write(code)
        for path in libraries(name, code):
            self.copy(path)

    def ir_menu(self, path):
        """Use a known file in place of the host's Data menu in a local copy."""
        inc=self.effects/'impulse.jsfx-inc'
        code=inc.read_text()
        selector='strcpy_fromslider(#ir_link,ir_selector);'
        assert code.count(selector)==1
        inc.write_text(code.replace(selector,f'strcpy(#ir_link,"{path}");'))

    def mouse_probe(self, name, code):
        """Inject pointer input in the project's own panel, keeping import order."""
        self.effect(name, simulated_input(code))
        panel = self.effects/'panel.jsfx-inc'
        panel.write_text(simulated_input(panel.read_text()))

    def copy(self, path):
        dest = self.effects/path.name
        data = path.read_bytes()
        if dest.exists():
            if dest.read_bytes() != data:
                raise ValueError(f'Conflicting JSFX dependency: {path.name}')
        else:
            dest.write_bytes(data)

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


def simulated_input(code):
    for key in ('x', 'y', 'cap'):
        code = code.replace('mouse_'+key, 'qa_'+key)
    return code.replace('gfx_showmenu(items)', 'qa_menu')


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
