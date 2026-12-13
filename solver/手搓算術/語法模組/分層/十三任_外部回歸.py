# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')

def _同(a, g):
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        da, dg = (re.findall('\\d+(?:\\.\\d+)?', str(a)), re.findall('\\d+(?:\\.\\d+)?', str(g)))
        return bool(da) and da == dg

def main():
    import 引擎
    出 = open(sys.argv[sys.argv.index('--出') + 1], 'w', encoding='utf-8')
    c = Counter()
    for l in open(HERE / 'GPT外部回歸_1208.jsonl', encoding='utf-8'):
        if not l.strip():
            continue
        d = json.loads(l)
        r = 引擎.解(d['題目'])
        v = r.get('答') if r.get('欄') == '主' else None
        g = d['標答']
        if g == '拒':
            判 = '對拒' if v is None else '錯'
        else:
            判 = '拒' if v is None else '對' if _同(v, g) else '錯'
        c[判] += 1
        出.write(json.dumps({'題號': d['題號'], '判': 判, '答': None if v is None else str(v), '標': g, '路': r.get('路')}, ensure_ascii=False) + '\n')
    print(dict(c))
if __name__ == '__main__':
    main()
