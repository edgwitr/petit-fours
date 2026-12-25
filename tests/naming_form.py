"""Check the standalone ballot against Naming.md. Use --update after editing the tables."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[1] / 'Design'
lines = []
for line in (root / 'Naming.md').read_text().splitlines():
    if line.startswith('## '):
        title = re.sub(r' \d+ 種$', '', line[3:])
        lines.append('#' + title.replace('ラックシンセ・ドラムマシン・物理モデル', '楽器とシリーズ'))
    if line.startswith('| ') and not line.startswith(('| 機能 |', '| ---')):
        cells = [x.strip() for x in line.strip('|').split('|')]
        assert len(cells) == 5
        lines.append('|'.join(cells))
data = '\n'.join(lines)
assert not any(c in data for c in ('<', '`', '$', '\\'))
rows = [x.split('|') for x in lines if not x.startswith('#')]
assert len(rows) == len({r[0] for r in rows}) == 93
for column in range(1, 5):
    names = [r[column] for r in rows if r[column] != '未選定']
    assert len(names) == len(set(names)) == (90 if column == 1 else 93)
    assert not set(names).intersection(('Patisserie', 'Assort', 'Waffle', 'Petit Fours'))
page = root / 'Naming.html'
before, body = page.read_text().split('const source = `\n')
old, after = body.split('\n`;\n', 1)
if '--update' in sys.argv:
    page.write_text(before + 'const source = `\n' + data + '\n`;\n' + after)
else:
    assert old == data, 'Run python3 tests/naming_form.py --update'
print('93 roles, 369 nominations checked')
