# -*- coding: utf-8 -*-
import collections, json, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 逐句多路 as M
K, R = M._K()
A = K.A
B = A.B
D = K.load()
ids = sorted(D, key=lambda s: int(s.split('-')[1]))
tr, te = K.split_ids(ids)
RID = sys.argv[1]
items = json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))

def j(v, g):
    if v is None:
        return '拒'
    return '對' if Fraction(str(v)) == Fraction(str(g)) else '錯'
res, rows = ({}, {})
for on in (False, True):
    B._RULE_FORCE[RID] = on
    A._SOLVE.clear()
    c, r = (collections.Counter(), {})
    for pid in ids:
        d = D[pid]
        jj, _ = K.judge(K.read_problem(d['句'], d['名'], R, K.qn_of(d)), d['句'], d['標答'])
        part = '學' if pid in set(tr) else '驗'
        c[f'構式1577{part}:{jj}'] += 1
        r['1577', pid] = jj
    for x in items:
        s = K.atomize(x['q'])
        jj, _ = K.judge(K.read_problem(s, A.problem_names(K.sentences(x['q'])), R), s, Fraction(str(x['標答'])))
        c[f"構式考卷{x['型']}:{jj}"] += 1
        r['構式考卷', x['id']] = jj
        m = M.讀(x['q'])
        jm = j(m['value'], x['標答']) if m['status'] == 'ok' else '拒'
        c[f"多路考卷{x['型']}:{jm}"] += 1
        r['多路考卷', x['id']] = (jm, m['value'], m['拒因'])
    res['開' if on else '關'] = dict(sorted(c.items()))
    rows[on] = r
    print('開' if on else '關', json.dumps(res['開' if on else '關'], ensure_ascii=False), flush=True)
res['變化'] = [{'集': k[0], '題': k[1], '前': rows[False][k], '後': rows[True][k]} for k in rows[False] if rows[False][k] != rows[True][k]]
(HERE / f'result_{RID}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print(json.dumps(res['變化'], ensure_ascii=False, default=str))
