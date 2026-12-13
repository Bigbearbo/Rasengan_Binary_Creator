# -*- coding: utf-8 -*-
import json, sys, time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
SYN = Path('__internal__/句法讀題')
sys.path.insert(0, str(SYN))
import 構式讀題 as K
A, Z = (K.A, K.Z)
items = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
t0 = time.time()
A.US = A.unitset()
Z.省略開 = False
D = K.load()
DS = K.load(K.OUTD / '資料_標準.json')
ids = sorted(D, key=lambda s: int(s.split('-')[1]))
tr, te = K.split_ids(ids)
lab = {p: DS[p]['行'] for p in ids}
F = {p: K.features_problem(D[p], lab[p]) for p in ids}
print('特徵', round(time.time() - t0), flush=True)
res = {'在1577學習集': [x['id'] for x in items if x['型'] == '原' and x['id'] in set(tr)], '在1577驗收集': [x['id'] for x in items if x['型'] == '原' and x['id'] in set(te)]}
for prec in (0.7, 0.6):
    K.MIN_PREC = prec
    R = K.train_reader(D, tr, lab, F)
    sec = {}
    for x in items:
        sents = K.atomize(x['q'])
        names = A.problem_names(K.sentences(x['q']))
        rp = K.read_problem(sents, names, R)
        try:
            j, why = K.judge(rp, sents, Fraction(str(x['標答'])))
        except Exception as e:
            j, why = ('拒', f'例外 {type(e).__name__}')
        sec[x['id']] = {'判': j, '值或理由': why, '缺口': rp['缺口'], '原子句': len(rp['逐句']), '讀出': sum((1 for y in rp['逐句'] if y['讀'] is not None)), 'ask': rp['ask'], '逐句': rp['逐句']}
    res[f'門檻{prec}'] = {'規則數': len(R.rules), '逐題': sec}
    print(prec, len(R.rules), round(time.time() - t0), flush=True)
Path(sys.argv[2]).write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
