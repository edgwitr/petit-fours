"""Build standalone products first, then all Recipe consumers."""
import argparse
from pathlib import Path
import subprocess
import sys


def matrix():
    from recipe import recipes, AUDIO, CV, GATE

    def signal(mask):
        return '/'.join(label for bit, label in [(AUDIO, 'Audio'), (CV, 'CV'), (GATE, 'Gate')] if mask & bit)

    rows = [
        '# Recipe ｜ モジュール対応表', '',
        '単体版と Studio にある全製品。数字はホストごとの保存 ID。共通ラックは Assort と Charlotte で使える。',
        'Charlotte 発音部は対応する行の種類を示す。Oscillator と Noise は単体版と設定範囲が異なる。'
        '固定端子の Rack input、Bowl、MIDI、Plate は表から除く。', '',
        '[登録表](../tools/recipe.py) から `python3 tools/build.py` で自動生成。', '',
        '| 単体版 | 役割 | 共通ラック | Charlotte 発音部 | Patisserie 入力 → 出力 |',
        '| --- | --- | --- | --- | --- |',
    ]
    for name, item in sorted(recipes.items()):
        r, g, m = item.rack, item.generator, item.pastry
        rack = f'{r.id} {r.title}' if r else '—'
        generator = f'{g.kind} {g.label}' if g else '—'
        patch = '—'
        if m:
            inputs = ', '.join(f'{p.name} ({signal(p.mask)})' for p in m.inputs)
            outputs = [signal(m.output)] + [f'{p.name} ({signal(p.mask)})' for p in m.extra_outputs]
            patch = f'{item.pastry_id} · {inputs or "なし"} → {", ".join(outputs)}'
        rows.append(f'| [{name}]({name.lower()}.jsfx) | {item.caption} | {rack} | {generator} | {patch} |')
    return '\n'.join(rows)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='verify without writing')
    check = parser.parse_args().check
    sys.dont_write_bytecode = True
    for tool in ('fx', 'standalone', 'catalog', 'rack', 'patisserie', 'voice'):
        command = [sys.executable, '-B', str(Path(__file__).with_name(tool+'.py'))]
        subprocess.run(command + (['--check'] if check else []), check=True)

    from recipe import root, recipes, racks, modules, generators
    path = root / 'Recipe.md'
    if check:
        if not path.exists() or path.read_text() != matrix():
            sys.exit('Stale Recipe.md. Run python3 tools/build.py')
    else:
        path.write_text(matrix())
    print(f'Recipe: {len(recipes)} standalone, {len(racks)} rack FX, '
          f'{len(modules)} Patisserie modules, {len(generators)} Charlotte row types')
