# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import re
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 構式讀題 as K
import 構式逐句混合 as X
A, Z = (K.A, K.Z)
OUT = K.OUTD / '名字對齊'
FOCUS = ('持||人:n', '持|倍同|人:倍', '價|$每|物:$')
SLN = {'主': '主詞抓錯', '物': '物名不同', '時': '時點選錯'}

def _a(ps):
    pos = X._args(ps)
    return (ps[0], [ps[i] if i is not None else '…' for i in pos])

def cat(got, ds):
    if not got and ds:
        return '讀成空'
    if len(got) != len(ds):
        return '行數不同'
    cs = set()
    for p, d in zip(sorted(got, key=A.render), sorted(ds, key=A.render)):
        hp, ap = _a(p)
        hd, ad = _a(d)
        if hp != hd:
            cs.add('謂詞不同')
            continue
        for k, idx in X.SLOTS.get(hp, {}).items():
            for i in idx:
                if i < len(ap) and i < len(ad) and (ap[i] != ad[i]):
                    cs.add(SLN[k])
        if not cs and A.render(p) != A.render(d):
            cs.add('數或其他')
    return '＋'.join(sorted(cs)) or '同字'

def run(D, P, R, ok0):
    cons = collections.defaultdict(collections.Counter)
    whole = collections.Counter()
    cats = collections.defaultdict(collections.Counter)
    exs = collections.defaultdict(list)
    for pid in P:
        if pid not in ok0:
            continue
        d = D[pid]
        r = X.mix_problem(d, R)
        k, _ = X.classify(r)
        whole['題'] += 1
        whole[k] += 1
        whole['取代句'] += r['換']
        whole['事實句'] += r['事實句']
        for n, s in r['singles'].items():
            c = cons[s['構式']]
            c['句'] += 1
            c['不變'] += s['不變']
            if s['構式'] in FOCUS and (not s['不變']):
                x = next((y for y in r['逐句'] if y['句號'] == n))
                got = [A.pieces(t) for t in x['讀']]
                ds = d['行'].get(n, [])
                cc = cat(got, ds)
                cats[s['構式']][cc] += 1
                if len(exs[s['構式']]) < 6:
                    exs[s['構式']].append({'題號': pid, '句': x['原子句'], '程式': x['讀'], 'DeepSeek': [A.render(p) for p in ds], '分類': cc})
    return (cons, whole, cats, exs)

def summ(cons, whole):
    tot = sum((c['句'] for c in cons.values()))
    ok = sum((c['不變'] for c in cons.values()))
    return {'單句代換不變率（全部）': round(ok / max(tot, 1), 4), '讀出句': tot, **{f'{k}': {'句': cons[k]['句'], '不變率': round(cons[k]['不變'] / max(cons[k]['句'], 1), 3)} for k in FOCUS}, '整題不變率': round(whole['不變'] / max(whole['題'], 1), 4), '整題': dict(whole)}

def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    A.US = A.unitset()
    K.MIN_PREC = 0.7
    Z.省略開 = False
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab = {p: DS[p]['行'] for p in ids}
    F = {p: K.features_problem(D[p], lab[p]) for p in ids}
    R = K.train_reader(D, tr, lab, F)
    ok0 = {p for p in ids if X.same(X.solve(D[p]['句'], D[p]['行'])[0], D[p]['標答'])}
    res = {'作者': K.WHO, '日期': '2026-11-27', '門檻': 0.7, '學習集': {}}
    confs = {'關': (False, False), '只時點': (False, True), '只名字對齊': (True, False), '對齊＋時點': (True, True)}
    best, bestv = (None, None)
    for nm, (al, tp) in confs.items():
        X.對齊開, X.時點開 = (al, tp)
        cons, whole, cats, exs = run(D, tr, R, ok0)
        sm = summ(cons, whole)
        sm['變的句子分類'] = {k: dict(v.most_common()) for k, v in cats.items()}
        if nm == '關':
            sm['變的句子例'] = exs
        res['學習集'][nm] = sm
        print(nm, json.dumps({k: v for k, v in sm.items() if k not in ('變的句子例', '整題')}, ensure_ascii=False), flush=True)
        score = (sm['單句代換不變率（全部）'], sm['整題不變率'])
        if best is None or (score[0] > bestv[0] and score[1] >= res['學習集']['關']['整題不變率']):
            best, bestv = (nm, score)
    res['選定（學習集）'] = best
    X.對齊開, X.時點開 = confs[best]
    cons, whole, cats, exs = run(D, te, R, ok0)
    sm = summ(cons, whole)
    sm['變的句子分類'] = {k: dict(v.most_common()) for k, v in cats.items()}
    sm['變的句子例'] = exs
    X.對齊開, X.時點開 = (False, False)
    c0, w0, cat0, _ = run(D, te, R, ok0)
    res['驗收集'] = {'關': {**summ(c0, w0), '變的句子分類': {k: dict(v.most_common()) for k, v in cat0.items()}}, best: sm}
    X.對齊開, X.時點開 = confs[best]
    chg = []
    for pid in tr:
        if pid not in ok0 or len(chg) >= 12:
            continue
        d = D[pid]
        ctx = K.Ctx(d['名'])
        by = {n: list(v) for n, v in d['行'].items()}
        for n, s in enumerate(d['句'], 1):
            f = K.特徵(s, ctx)
            got, _ = R.read(f) if n != K.qn_of(d) else (None, None)
            ctx.see(f, d['行'].get(n, []) if got is None else got)
            if got:
                g2, why = X.align(got, s, X.vocab_of(by, n), d['名'])
                if why:
                    chg.append({'題號': pid, '句': s, '原讀': [A.render(p) for p in got], '對齊後': [A.render(p) for p in g2], 'DeepSeek': [A.render(p) for p in d['行'].get(n, [])]})
    res['對齊改寫例（學習集）'] = chg
    res['秒'] = round(time.time() - t0)
    (OUT / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('選定', best)
    print('驗收集', json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ('變的句子例', '整題')} for k, v in res['驗收集'].items()}, ensure_ascii=False))
if __name__ == '__main__':
    main()
