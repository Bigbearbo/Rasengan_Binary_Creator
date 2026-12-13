# -*- coding: utf-8 -*-
import collections
import json
import re
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(MOD / '句法讀題'))
sys.path.insert(0, str(MOD / '資訊句'))
import 構式讀題 as K
import 填表讀題 as T
A, Z = (K.A, K.Z)

def 填表人名(sents):
    q = ' '.join(sents)
    low_all = set(re.findall('\\b[a-z]+\\b', q))
    out = set()
    for s in sents:
        for t in T.nlp()(s):
            if T._is_name(t, low_all):
                out.add(t.text.lower())
    return out

def names_of(sents, base, on):
    return frozenset(set(base) | 填表人名(sents)) if on else base

def run(D, P, R, on):
    c = collections.Counter()
    rows = {}
    for pid in P:
        d = D[pid]
        nm = names_of(d['句'], d['名'], on)
        rp = K.read_problem(d['句'], nm, R, K.qn_of(d))
        j, why = K.judge(rp, d['句'], d['標答'])
        c[j] += 1
        c['原子句'] += len(rp['逐句'])
        c['讀出'] += sum((1 for x in rp['逐句'] if x['讀'] is not None))
        rows[pid] = j
    return (dict(c), rows)

def exam(items, R, on):
    c = {'原': collections.Counter(), '改': collections.Counter()}
    rows = {}
    for x in items:
        sents = K.atomize(x['q'])
        nm = names_of(K.sentences(x['q']), A.problem_names(K.sentences(x['q'])), on)
        rp = K.read_problem(sents, nm, R)
        j, why = K.judge(rp, sents, Fraction(str(x['標答'])))
        c[x['型']][j] += 1
        c[x['型']]['原子句'] += len(rp['逐句'])
        c[x['型']]['讀出'] += sum((1 for y in rp['逐句'] if y['讀'] is not None))
        rows[x['id']] = (j, [(y['原子句'], y['讀']) for y in rp['逐句']])
    return ({k: dict(v) for k, v in c.items()}, rows)

def main():
    t0 = time.time()
    A.US = A.unitset()
    Z.省略開 = False
    K.MIN_PREC = 0.7
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab = {p: DS[p]['行'] for p in ids}
    F = {p: K.features_problem(D[p], lab[p]) for p in ids}
    R = K.train_reader(D, tr, lab, F)
    items = json.loads((HERE / '考卷.json').read_text(encoding='utf-8'))
    res = {'作者': 'Claude子代理-程式讀題整合研究', '規則數': len(R.rules)}
    rows = {}
    for on in (False, True):
        nm = '人名統一開' if on else '現行'
        ex, er = exam(items, R, on)
        a, ra = run(D, tr, R, on)
        b, rb = run(D, te, R, on)
        res[nm] = {'共同考卷': ex, '1577學': a, '1577驗': b}
        rows[nm] = (er, ra, rb)
        print(nm, json.dumps(res[nm], ensure_ascii=False), round(time.time() - t0), flush=True)
    chg = {'考卷': [], '1577': []}
    for k in rows['現行'][0]:
        if rows['現行'][0][k][0] != rows['人名統一開'][0][k][0] or rows['現行'][0][k][1] != rows['人名統一開'][0][k][1]:
            chg['考卷'].append({'id': k, '前': rows['現行'][0][k], '後': rows['人名統一開'][0][k]})
    for i in (1, 2):
        for k, j in rows['現行'][i].items():
            if j != rows['人名統一開'][i][k]:
                chg['1577'].append({'id': k, '前': j, '後': rows['人名統一開'][i][k]})
    res['變化'] = {'考卷變的題數': len(chg['考卷']), '1577 判變': chg['1577'], '考卷例': chg['考卷'][:6]}
    (HERE / 'result_人名表統一.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(res['變化']['1577 判變'], ensure_ascii=False), len(chg['考卷']))
if __name__ == '__main__':
    main()
