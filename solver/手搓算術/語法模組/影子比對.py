# -*- coding: utf-8 -*-
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import api

def compare(row):
    ctx = api.units.UnitContext()
    for name, amount, unit, ev in row.get('defs', []):
        ctx.problem.define(name, Fraction(amount), unit, evidence=ev)
    try:
        r = api.units.convert(Fraction(row['value']), row['unit'], row['target'], ctx)
    except api.Refusal as exc:
        return ('module_refused', exc.as_dict())
    if r['value'] != Fraction(row['old_value']):
        return ('diff', {'module': str(r['value']), 'old': row['old_value'], 'prefix': r['prefix']})
    if row.get('old_prefix') and row['old_prefix'] != r['prefix']:
        return ('same_value', {'module_prefix': r['prefix'], 'old_prefix': row['old_prefix']})
    return ('same', None)
REASONABLE = '合理拒答'

def load_reviewed(path):
    if not path:
        return {}
    data = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    return {k: v for k, v in data.items() if isinstance(v, dict) and v.get('判定') == REASONABLE}

def evaluate(rows, reviewed):
    kinds, report = (Counter(), [])
    for row in rows:
        kind, info = compare(row)
        if kind == 'module_refused':
            kind = 'refused_reviewed' if str(row.get('id')) in reviewed else 'refused_unreviewed'
        kinds[kind] += 1
        if kind != 'same':
            report.append({'id': row.get('id'), 'family': row.get('family'), 'kind': kind, 'info': info})
    passed = kinds['diff'] == 0 and kinds['refused_unreviewed'] == 0
    return (kinds, report, passed)

def main(argv):
    rows = [json.loads(line) for line in Path(argv[0]).read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    reviewed = load_reviewed(argv[argv.index('--reviewed') + 1] if '--reviewed' in argv else None)
    kinds, report, passed = evaluate(rows, reviewed)
    print(dict(kinds), '驗收通過' if passed else '驗收未完成（有數值差異，或舊版能答、新版拒答但沒在確認清單標『合理拒答』）')
    if '--out' in argv:
        Path(argv[argv.index('--out') + 1]).write_text(json.dumps({'counts': kinds, 'passed': passed, 'rows': report}, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0 if passed else 1
if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
