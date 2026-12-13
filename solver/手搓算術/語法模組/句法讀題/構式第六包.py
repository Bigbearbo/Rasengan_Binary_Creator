# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import io
import json
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 構式讀題 as K
import 解壓量測 as M
import 範圍守門 as G
import 逗號切 as C
import 句型標記 as T
import 構式逐句混合 as X
import 構式第四包 as P4
A, Z = (K.A, K.Z)
OUT = K.OUTD / '第六包'
ORIG = Z.解壓詳
SPLIT = {'依存': ORIG, '逗號': C.逗號切詳, '合用': C.合用詳}
CMP = ('比', '較', '少', '同', '倍')

def use_split(nm):
    Z.解壓詳 = SPLIT[nm]
    K._ATOM.clear()

def pure(D, P, R):
    c = collections.Counter()
    for pid in P:
        d = D[pid]
        sents = K.atomize(d['q'])
        rp = K.read_problem(sents, A.problem_names(K.sentences(d['q'])), R)
        j, _ = K.judge(rp, sents, d['標答'])
        c[j] += 1
        c['缺1句'] += rp['缺口'] == 1
        c['原子句'] += len(rp['逐句'])
        c['讀出'] += sum((1 for x in rp['逐句'] if x['讀'] is not None))
    c = dict(c)
    c['讀出率'] = round(c.get('讀出', 0) / max(c.get('原子句', 1), 1), 4)
    return c

def part_a(raw, tr, te, V, res):
    out = {}
    for nm in SPLIT:
        t0 = time.time()
        use_split(nm)
        Z.省略開 = True
        buf = io.StringIO()
        with redirect_stdout(buf):
            newdata, stat, kinds, why, rec = M.build(raw)
        p = OUT / f'資料_{nm}.json'
        p.write_text(json.dumps({'_meta': {'作者': K.WHO, '切分': nm, '統計': stat}, '題': newdata}, ensure_ascii=False), encoding='utf-8')
        D = K.load(p)
        lab = {q: D[q]['行'] for q in D}
        F = {q: K.features_problem(D[q], lab[q]) for q in D}
        R = K.train_reader(D, tr, lab, F)
        vc, vrows = P4.var_eval(V, R)
        out[nm] = {'解壓統計': stat, '規則數': len(R.rules), '學': pure(D, tr, R), '驗': pure(D, te, R), '變形題': vc}
        if nm == '逗號':
            ex = [r for r in rec if r['種類'] and r['種類'][0] == '逗號'][:6]
            out[nm]['逗號切例'] = [{'題號': r['題號'], '原句': r['原句'], '原子句': r['原子句'], '資訊句': r['資訊句']} for r in ex]
        print('A', nm, json.dumps({k: v for k, v in out[nm].items() if k in ('學', '驗', '變形題', '規則數')}, ensure_ascii=False), f'{time.time() - t0:.0f}s', flush=True)
    use_split('依存')
    res['A 切分比較（純程式，門檻 0.6）'] = out
    base = out['依存']
    for nm in ('逗號', '合用'):
        x = out[nm]
        res[f'A {nm} 比 依存'] = {'學 多對': x['學'].get('對', 0) - base['學'].get('對', 0), '學 多錯': x['學'].get('錯', 0) - base['學'].get('錯', 0), '驗 多對': x['驗'].get('對', 0) - base['驗'].get('對', 0), '驗 多錯': x['驗'].get('錯', 0) - base['驗'].get('錯', 0), '變形 淨差': P4.net(x['變形題']) - P4.net(base['變形題']), '學 缺1句': (base['學'].get('缺1句'), x['學'].get('缺1句')), '學 讀出率': (base['學']['讀出率'], x['學']['讀出率'])}

def base_class(k):
    return k.split('|型:')[0]

def singles(D, P, R, ok0):
    cons = collections.defaultdict(collections.Counter)
    whole = collections.Counter()
    for pid in P:
        if pid not in ok0:
            continue
        r = X.mix_problem(D[pid], R)
        k, _ = X.classify(r)
        whole['題'] += 1
        whole[k] += 1
        for n, s in r['singles'].items():
            b = base_class(s['構式'])
            for g in [b] + (['比較類'] if any((m in b.split('|')[1] for m in CMP)) else []):
                cons[g]['句'] += 1
                cons[g]['不變'] += s['不變']
            cons['全部']['句'] += 1
            cons['全部']['不變'] += s['不變']
    pick = ('全部', '持||人:n', '比較類', '持|倍同|人:倍', '持|比|人:n', '得|比|人:n')
    return {**{k: {'句': cons[k]['句'], '不變率': round(cons[k]['不變'] / max(cons[k]['句'], 1), 3)} for k in pick}, '整題不變率': round(whole['不變'] / max(whole['題'], 1), 4), '整題': dict(whole)}

def part_b(res):
    K.MIN_PREC = 0.7
    Z.省略開 = False
    X.對齊開 = True
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab = {p: DS[p]['行'] for p in ids}
    ok0 = {p for p in ids if X.same(X.solve(D[p]['句'], D[p]['行'])[0], D[p]['標答'])}
    out = {}
    for on in (False, True):
        T.開 = on
        F = {p: K.features_problem(D[p], lab[p]) for p in ids}
        R = K.train_reader(D, tr, lab, F)
        nm = '句型標記開' if on else '句型標記關'
        out[nm] = {'規則數': len(R.rules), '學': singles(D, tr, R, ok0), '驗': singles(D, te, R, ok0)}
        print('B', nm, json.dumps(out[nm], ensure_ascii=False)[:900], flush=True)
    T.開 = False
    res['B 句型標記（單句代換，門檻 0.7、名字對齊、守門 keep）'] = out
    cnt = collections.Counter()
    closed = collections.Counter()
    ex = []
    nsent = 0
    for pid in ids:
        for s in K.sentences(D[pid]['q']):
            nsent += 1
            m = T.標記(s)
            for nm, _ in m['合']:
                closed[nm] += 1
            for nm, w, desc in m['開']:
                cnt[nm] += 1
                if len(ex) < 40:
                    ex.append({'題號': pid, '句': s, '句型': nm, '開頭詞': w, '缺的結尾': desc})
    seen, ex5 = (set(), [])
    for e in ex:
        if e['句型'] not in seen:
            seen.add(e['句型'])
            ex5.append(e)
    res['B 句型掃描（1,492 題原句）'] = {'句數': nsent, '合（句型確認）': dict(closed.most_common()), '只開沒合': dict(cnt.most_common()), '只開沒合 合計': sum(cnt.values()), '只開沒合例': (ex5 + [e for e in ex if e not in ex5])[:8]}
    m = T.標記('She eats 5 brownies on Monday and twice as many on Tuesday as on Monday.')
    res['B 標記例'] = {'句': 'She eats 5 brownies on Monday and twice as many on Tuesday as on Monday.', '標記': m}

def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    A.US = A.unitset()
    T.掛上(K)
    res = {'作者': K.WHO, '日期': '2026-11-27'}
    raw_all = json.loads(M.SRC.read_text(encoding='utf-8'))['題']
    keep = {p for p, _ in G.過濾([(p, d['q']) for p, d in raw_all.items()])}
    raw = {p: d for p, d in raw_all.items() if p in keep}
    ids = sorted(raw, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    K.MIN_PREC = 0.6
    V = K.load_variants()
    if '--只B' not in sys.argv:
        part_a(raw, tr, te, V, res)
    part_b(res)
    res['秒'] = round(time.time() - t0)
    (OUT / 'result_量測.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print('秒', res['秒'])
if __name__ == '__main__':
    main()
