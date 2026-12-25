"""Check the standalone ballot against Naming.md. Use --update after editing the tables."""
from pathlib import Path
import json
import re
import sys

root = Path(__file__).resolve().parents[1] / 'Design'
lines = []
visions = []
for line in (root / 'Naming.md').read_text().splitlines():
    if line.startswith('**'):
        prefix, text = line.split('　', 1)
        assert prefix == f'**{"ABCDE"[len(visions)]} 案**'
        visions.append(text)
    if line.startswith('## '):
        title = re.sub(r' \d+ 種$', '', line[3:])
        lines.append('#' + title)
    if line.startswith('| ') and not line.startswith(('| 機能 |', '| ---')):
        cells = [x.strip() for x in line.strip('|').split('|')]
        assert len(cells) == 6
        lines.append('|'.join(cells))
assert len(visions) == 5
plans = json.dumps(visions, ensure_ascii=False, indent=2)
assert '<' not in plans
data = '\n'.join(lines)
assert not any(c in data for c in ('<', '`', '$', '\\'))
rows = [x.split('|') for x in lines if not x.startswith('#')]
assert len(rows) == len({r[0] for r in rows}) == 93
for column in range(1, 6):
    names = [r[column].casefold() for r in rows if r[column]]
    assert len(names) == len(set(names)) == 93
    assert not set(names).intersection(('patisserie', 'sweets', 'waffle', 'petit fours'))
page = root / 'Naming.html'
before, body = page.read_text().split('const source = `\n')
old, after = body.split('\n`;\n', 1)
left, rest = after.split('const visions=', 1)
old_plans, right = rest.split(';\nfunction showDesign', 1)
if '--update' in sys.argv:
    after = left + 'const visions=' + plans + ';\nfunction showDesign' + right
    page.write_text(before + 'const source = `\n' + data + '\n`;\n' + after)
else:
    assert old == data and old_plans == plans, 'Run python3 tests/naming_form.py --update'
print('93 roles, 465 nominations checked')
