# -*- coding: utf-8 -*-
import collections
import json
import sys
import time
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (MOD / '資訊句', MOD / '句法讀題', MOD):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import 共用前處理 as P

def 構式(variant):
    import 構式讀題 as K
    import 構式逐句混合 as X
    A, Z = (K.A, K.Z)
    A.US = A.unitset()
    Z.省略開 = False
    K.MIN_PREC = 0.7
    K.WNUM = P.數字詞表() if variant == 'U1' else P.數字詞表(大=P.大數_舊['構式'], 量詞=P.量詞_舊['構式'])
    K.開關['數字詞守門'] = variant == 'U4'
    K._DOC.clear()
    K._ATOM.clear()
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    trs = set(tr)
    lab = {p: DS[p]['行'] for p in ids}
    F = {p: K.features_problem(D[p], lab[p]) for p in ids}
    R = K.train_reader(D, tr, lab, F)
    rows, c = ({}, collections.Counter())
    for pid in ids:
        d = D[pid]
        rp = K.read_problem(d['句'], d['名'], R, K.qn_of(d))
        j, _ = K.judge(rp, d['句'], d['標答'])
        part = '學' if pid in trs else '驗'
        c[f'純程式{part}:{j}'] += 1
        c[f'讀出句{part}'] += sum((1 for x in rp['逐句'] if x['讀'] is not None))
        allow = set(json.loads((K.OUTD / '逐句混合_句型' / 'result.json').read_text(encoding='utf-8'))['放行表（學習集定、驗收集量）']['構式'])
        r = X.mix_problem(d, R, allow=allow)
        k, _ = X.classify(r)
        c[f'混合{part}:{k}'] += 1
        rows[pid] = (j, k)
    for x in json.loads((HERE / '考卷.json').read_text(encoding='utf-8')):
        sents = K.atomize(x['q'])
        rp = K.read_problem(sents, A.problem_names(K.sentences(x['q'])), R)
        j, _ = K.judge(rp, sents, Fraction(str(x['標答'])))
        c[f"考卷{x['型']}:{j}"] += 1
        c[f"考卷讀出句{x['型']}"] += sum((1 for y in rp['逐句'] if y['讀'] is not None))
        rows[x['id']] = (j, None)
    return ({'規則數': len(R.rules), '計數': dict(sorted(c.items()))}, rows)

def 填表(variant):
    import 填表讀題 as T
    import 填表_改錯 as E
    import 填表_選擇題 as C
    if variant == 'U3':
        old = T.lemma_phrase

        def lemma_phrase(w):
            w0 = old(w)
            parts = str(w or '').strip().lower().split()
            if not parts or w0 in ('', '-', '?') or len(w0.split()) != len(parts) or (not parts[-1].isalpha()):
                return w0
            return ' '.join(w0.split()[:-1] + [P.原形(parts[-1])])
        T.lemma_phrase = lemma_phrase
        T._LEM.clear()
    side = C._side()
    tabs = {k: T.出表(v['q']) for k, v in side['題'].items()}
    runs = {name: E.跑全(side, E._rep(name)) for name in E.讀者}
    S, gold, s351 = C._gold()
    rows, c = ({}, collections.Counter())
    for name, r in runs.items():
        C._評(side, r, S, gold, s351)
        for k, x in r.items():
            c[f"{name}:{x.get('判')}"] += 1
            rows[f'{name}|{k}'] = (x.get('判'), str(x.get('value')))
    units = {k: [(n['id'], n['單位']) for n in t['數字']] + [('候選', t['候選']['things'])] for k, t in tabs.items()}
    return ({'計數': dict(sorted(c.items()))}, rows, units)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    part = sys.argv[1]
    res, allrows = ({'作者': 'Claude子代理-程式讀題整合研究', '日期': '2026-11-28'}, {})
    t0 = time.time()
    variants = ('基準', 'U1', 'U4') if part == '構式' else ('基準', 'U3')
    for v in variants:
        if part == '構式':
            s, rows = 構式(v)
        else:
            s, rows, units = 填表(v)
            s['單位'] = units
        res[v] = {k: x for k, x in s.items() if k != '單位'}
        allrows[v] = (rows, s.get('單位'))
        print(v, json.dumps(res[v], ensure_ascii=False), round(time.time() - t0), flush=True)
    base = allrows['基準'][0]
    for v in variants[1:]:
        rows = allrows[v][0]
        ch = [{'鍵': k, '前': base[k], '後': rows[k]} for k in base if base[k] != rows.get(k)]
        cnt = collections.Counter()
        for x in ch:
            a, b = (x['前'][0], x['後'][0])
            cnt[f'{a}→{b}'] += 1
            if part == '構式' and x['前'][1] != x['後'][1]:
                cnt[f"混合 {x['前'][1]}→{x['後'][1]}"] += 1
        res[v + ' 變化'] = {'計數': dict(cnt), '題': ch[:60]}
        if part == '填表':
            u0, u1 = (allrows['基準'][1], allrows[v][1])
            diff = [(k, u0[k], u1[k]) for k in u0 if u0[k] != u1[k]]
            res[v + ' 出表單位變化'] = {'題數': len(diff), '例': diff[:8]}
    (HERE / f'result_統一_{part}.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if '變化' in k}, ensure_ascii=False, default=str)[:3000])
