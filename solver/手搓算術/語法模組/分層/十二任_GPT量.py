# -*- coding: utf-8 -*-
import glob
import json
import sys
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, MOD / '英文階梯', HERE, MOD / '資訊句'):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
sys.stdout.reconfigure(encoding='utf-8')

def _參(名, 預=None):
    a = sys.argv
    return a[a.index(名) + 1] if 名 in a and a.index(名) + 1 < len(a) else 預

def _同(a, g):
    try:
        return abs(float(F(str(a))) - float(F(str(g).replace(',', '').replace('$', '').strip()))) < 1e-06
    except Exception:
        return False

def 題們():
    只 = _參('--只')
    out = []
    if 只 in (None, '回歸'):
        for l in open(HERE / 'GPT新題_1207.jsonl', encoding='utf-8'):
            if l.strip():
                d = json.loads(l)
                out.append(('回歸', d['題號'], d['題目'], d['標答']))
    if 只 in (None, '開發'):
        for p in sorted(glob.glob(str(MOD.parent.parent.parent / '封存' / 'GPT出題' / '開發_*.jsonl'))):
            for l in open(p, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    out.append(('開發', d['題號'], d['題目'], d['標答']))
    return out

def main():
    import 引擎
    出 = open(_參('--出'), 'w', encoding='utf-8')
    from collections import Counter
    c = Counter()
    for 尺, h, q, g in 題們():
        try:
            r = 引擎.解(q)
            v = r.get('答') if r.get('欄') == '主' else None
            路 = r.get('路')
        except Exception as e:
            v, 路 = (None, f'例外 {type(e).__name__}')
        判 = '拒' if v is None else '對' if _同(v, g) else '錯'
        c[尺, 判] += 1
        出.write(json.dumps({'尺': 尺, '題號': h, '判': 判, '答': None if v is None else str(v), '標': g, '路': 路}, ensure_ascii=False) + '\n')
        出.flush()
    for k in sorted(c):
        print(k, c[k])
if __name__ == '__main__':
    main()
