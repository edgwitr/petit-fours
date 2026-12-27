"""Recount the complete synth sets and the individual names from the ballots."""
from collections import Counter, defaultdict
from pathlib import Path
import re
import string
import unicodedata

root = Path(__file__).resolve().parents[1] / 'Design'


def table_rows(file):
    for line in (root / file).read_text().split('## 選考後に変えた名前')[0].splitlines():
        if line.startswith('| ') and not line.startswith('| ---'):
            yield [cell.strip() for cell in line.strip('|').split('|')]


votes = defaultdict(dict)
for file in ('Naming.md', 'NamingRunoff.md'):
    for role, *values in table_rows(file):
        if role == '機能':
            voters = values
            continue
        assert len(values) == len(voters) == 5
        for voter, name in zip(voters, values):
            assert voter not in votes[role] and name
            votes[role][voter] = name

roles = list(votes)
assert len(roles) == 93
assert set().union(*votes.values()) == set(string.ascii_uppercase[:25])
used = {'patisserie', 'waffle', 'sweets', 'petitfours'}
decided = []
split_votes = 0
counts = Counter()
for role, label, total, ids in table_rows('NamingDecision.md'):
    if role == '機能':
        continue
    group = re.split(' → | ＋ ', role)
    names = re.split(' → | ＋ ', label.strip('*'))
    assert len(group) == len(names)
    if len(group) > 1:
        assert group[0].endswith('素材')
    decided.extend(group)
    proposals = {v: [votes[r][v] for r in group] for v in sorted(votes[group[0]])}
    if len({tuple(proposals[v]) for v in 'ABCDE'}) == 5:
        split_votes += 1
        assert len(proposals) > 5, role
    matches = ''.join(v for v, proposal in proposals.items() if proposal == names)
    assert matches == ids and len(matches) == int(total) >= 2, role
    counts[len(matches)] += 1
    for name in names:
        key = re.sub('[^a-z]', '', unicodedata.normalize('NFD', name.casefold()))
        assert key and key not in used, name
        used.add(key)
assert decided == roles and sum(counts.values()) == 84
assert split_votes == 11
print('93 unique names, 84 selections, 11 split votes checked', dict(sorted(counts.items())))
