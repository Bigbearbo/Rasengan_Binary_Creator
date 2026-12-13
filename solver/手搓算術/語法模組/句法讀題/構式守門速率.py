# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import sys
import time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 構式讀題 as K
import 構式逐句混合 as X
import 取代守門 as G4
A, Z = (K.A, K.Z)
OUT = K.OUTD / '守門速率'
FOCUS = ('持||人:n', '持|倍同|人:倍', '價|$每|物:$')

def run(D, P, R, ok0):
    cons = collections.defaultdict(collections.Counter)
    whole = collections.Counter()
    hits = collections.Counter()
    ex = []
    for pid in P:
        if pid not in ok0:
            continue
        d = D[pid]
        r = X.mix_problem(d, R)
        k, _ = X.classify(r)
        whole['題'] += 1
        whole[k] += 1
        for n, s in r['singles'].items():
            c = cons[s['構式']]
            c['句'] += 1
            c['不變'] += s['不變']
            if s['規則'].startswith('速'):
                hits['命中'] += 1
                hits['單句不變'] += s['不變']
                hits['讀法同DeepSeek'] += s['讀法同DeepSeek']
                if len(ex) < 8:
                    x = next((y for y in r['逐句'] if y['句號'] == n))
                    ex.append({'題號': pid, '句': x['原子句'], '程式': x['讀'], 'DeepSeek': x['DeepSeek讀'], '單句不變': s['不變']})
    tot = sum((c['句'] for c in cons.values()))
    ok = sum((c['不變'] for c in cons.values()))
    return {'單句代換不變率（全部）': round(ok / max(tot, 1), 4), '讀出句': tot, **{k: {'句': cons[k]['句'], '不變率': round(cons[k]['不變'] / max(cons[k]['句'], 1), 3)} for k in FOCUS}, '整題不變率': round(whole['不變'] / max(whole['題'], 1), 4), '整題': dict(whole), '速率構式命中': dict(hits), '速率構式例': ex}

def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    A.US = A.unitset()
    K.MIN_PREC = 0.7
    Z.省略開 = False
    X.對齊開 = True
    G4.模式 = 'keep'
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab = {p: DS[p]['行'] for p in ids}
    F = {p: K.features_problem(D[p], lab[p]) for p in ids}
    R = K.train_reader(D, tr, lab, F)
    ok0 = {p for p in ids if X.same(X.solve(D[p]['句'], D[p]['行'])[0], D[p]['標答'])}
    confs = {'速率關': (False, '主'), '速率開（持有者＝主詞）': (True, '主'), '速率開（持有者＝-）': (True, '-')}
    res = {'作者': K.WHO, '日期': '2026-11-27', '設定': '門檻 0.7、名字對齊開、取代守門 keep', '學習集': {}}
    for nm, (on, own) in confs.items():
        K.開關['速率'], K.速率持有者 = (on, own)
        res['學習集'][nm] = run(D, tr, R, ok0)
        print(nm, json.dumps({k: v for k, v in res['學習集'][nm].items() if k != '速率構式例'}, ensure_ascii=False), flush=True)
    base = res['學習集']['速率關']
    best = max(confs, key=lambda k: (res['學習集'][k]['單句代換不變率（全部）'], res['學習集'][k]['整題不變率']))
    if res['學習集'][best]['整題不變率'] < base['整題不變率']:
        best = '速率關'
    res['選定（學習集）'] = best
    res['驗收集'] = {}
    for nm in dict.fromkeys(['速率關', best]):
        K.開關['速率'], K.速率持有者 = confs[nm]
        res['驗收集'][nm] = run(D, te, R, ok0)
    K.開關['速率'] = False
    res['秒'] = round(time.time() - t0)
    (OUT / 'result_速率.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('選定', best)
    print('驗收集', json.dumps({k: {kk: vv for kk, vv in v.items() if kk != '速率構式例'} for k, v in res['驗收集'].items()}, ensure_ascii=False))
if __name__ == '__main__':
    main()
