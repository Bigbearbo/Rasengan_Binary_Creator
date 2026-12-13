# -*- coding: utf-8 -*-
import collections, json, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '句法讀題'))
import 構式讀題 as K
A, Z = (K.A, K.Z)
A.US = A.unitset()
Z.省略開 = False
K.MIN_PREC = 0.6
D = K.load()
DS = K.load(K.OUTD / '資料_標準.json')
ids = sorted(D, key=lambda s: int(s.split('-')[1]))
tr, te = K.split_ids(ids)
lab = {p: DS[p]['行'] for p in ids}
F = {p: K.features_problem(D[p], lab[p]) for p in ids}
R = K.train_reader(D, tr, lab, F)
items = json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))
res, rows = ({}, {})
for on in (False, True):
    K.開關['數字詞守門'] = on
    c, r = (collections.Counter(), {})
    for pid in ids:
        d = D[pid]
        j, _ = K.judge(K.read_problem(d['句'], d['名'], R, K.qn_of(d)), d['句'], d['標答'])
        c[('學' if pid in set(tr) else '驗') + j] += 1
        r[pid] = j
    for x in items:
        s = K.atomize(x['q'])
        j, _ = K.judge(K.read_problem(s, A.problem_names(K.sentences(x['q'])), R), s, Fraction(str(x['標答'])))
        c['考卷' + x['型'] + j] += 1
        r[x['id']] = j
    res['守門開' if on else '守門關'] = dict(sorted(c.items()))
    rows[on] = r
res['變化'] = [(k, rows[False][k], rows[True][k]) for k in rows[False] if rows[False][k] != rows[True][k]]
(HERE / 'result_統一_守門06.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(res, ensure_ascii=False))
