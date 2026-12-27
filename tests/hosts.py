"""Build a muted, temporary REAPER project for the three hosts and rack QA.

Open the printed path in a fresh tab. Select each FX until its checks finish.
All six probes live beside the combined project.
"""
from pathlib import Path
from probe_project import LocalProject, fx_block
import os
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
cases = [('glacerie_gui',), ('confiserie_gui',), ('patisserie_gui',),
         ('patisserie_gui','--wide'), ('fx_parity',), ('rack_stress',)]


def build():
    trial = LocalProject('PetitHosts')
    blocks = []
    with tempfile.TemporaryDirectory() as tmp:
        for script, *flags in cases:
            output = subprocess.check_output(
                [sys.executable, '-B', here/(script+'.py'), *flags],
                env=dict(os.environ, TMPDIR=tmp), text=True)
            path = Path(output.splitlines()[-1])
            project = path.read_text()
            start = project.index('      BYPASS ')
            block = project[start:project.index('\n    >', start)]
            assert block.count('<JS "') == 1 and '-check.jsfx"' in block, script
            for dep in (path.parent/'Effects').iterdir():
                trial.copy(dep)
            blocks.append(block+'\n')
    for name in ('patisserie','confiserie','glacerie','baked-alaska'):
        blocks.append(fx_block('petit-fours/'+name+'.jsfx', '-', ''))
    trial.muted('Hosts', blocks)


if __name__ == '__main__':
    build()
