"""Build a muted, temporary REAPER project for the three hosts and rack QA.

Open the printed path in a fresh tab. Select each FX until its checks finish.
Close the tab before --clean. No demo or user project is overwritten.
"""
from pathlib import Path
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
cases = [('assort_gui',), ('charlotte_gui',), ('patisserie_gui',),
         ('patisserie_gui','--wide'), ('fx_parity',), ('rack_stress',)]


def run(case, *args):
    script, *flags = case
    return subprocess.check_output([sys.executable, '-B', str(here/(script+'.py')),
                                    *flags, *args], text=True)


def build():
    blocks = []
    made = []
    try:
        for case in cases:
            path = Path(run(case).splitlines()[-1])
            made.append(case)
            try:
                project = path.read_text()
            finally:
                path.unlink()
            # Preserve the exact parameter and serialized data of each fixture.
            start = project.index('      BYPASS ')
            end = project.index('\n    >',start)
            block = project[start:end].split('\n      WAK ')[0]
            assert block.count('<JS "') == 1 and '-check.jsfx"' in block, case
            blocks.append(block)
        for name in ('patisserie','charlotte','assort','ganache'):
            blocks.append(f'      BYPASS 0 0 0\n      <JS "petit-fours/{name}.jsfx" ""\n        -\n      >')
        with tempfile.NamedTemporaryFile(mode='w',prefix='PetitHosts-',suffix='.RPP',delete=False) as out:
            out.write('<REAPER_PROJECT 0.1 "7.35" 0\n  TEMPO 120 4 4\n  <TRACK\n    MAINSEND 0 0\n    <FXCHAIN\n      SHOW 1\n      LASTSEL 0\n')
            for block in blocks:
                out.write(block+'\n      WAK 0 0\n')
            out.write('    >\n  >\n>\n')
            print(out.name)
    except Exception:
        for case in made:
            run(case,'--clean')
        raise


if __name__ == '__main__':
    if '--clean' in sys.argv:
        for case in cases:
            run(case,'--clean')
    else:
        build()
