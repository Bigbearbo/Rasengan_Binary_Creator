# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import io
import json
import re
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
A, Z = (K.A, K.Z)
WHO = K.WHO
OUT = K.OUTD / '第四包'
SH = [('倍數', '\\band\\b[^.]*\\b(\\w+ times|twice|thrice|double|triple)\\b'), ('分數', '\\band\\b[^.]*\\b(half|a third|a quarter|\\d+/\\d+)\\b'), ('比較', '\\band\\b[^.]*\\b(more|less|fewer)\\b'), ('每／換', '\\band\\b[^.]*\\b(for (a|an|each|every)|per|each)\\b'), ('並列數量', '\\band\\b[^.]*\\d')]

def shape(s):
    return next((nm for nm, rx in SH if re.search(rx, s, re.I)), None)

def rebuild(raw, on, tag):
    Z.省略開 = on
    buf = io.StringIO()
    with redirect_stdout(buf):
        newdata, stat, kinds, why, rec = M.build(raw)
    p = OUT / f'資料_解壓_{tag}.json'
    p.write_text(json.dumps({'_meta': {'作者': WHO, '省略開': on, '統計': stat}, '題': newdata}, ensure_ascii=False), encoding='utf-8')
    return (p, stat, kinds)

def pure_eval(D, P, R, keep=False):
    c = collections.Counter()
    rows = {}
    for pid in P:
        d = D[pid]
        sents = K.atomize(d['q'])
        names = A.problem_names(K.sentences(d['q']))
        rp = K.read_problem(sents, names, R)
        j, why = K.judge(rp, sents, d['標答'])
        c[j] += 1
        c['缺1句'] += rp['缺口'] == 1
        if keep:
            rows[pid] = {'判': j, '值或理由': why, 'ask': rp['ask'], '逐句': rp['逐句'], '缺口': rp['缺口']}
    return (dict(c), rows)

def var_eval(V, R):
    c = collections.Counter()
    rows = []
    for r in V:
        if r['型'] == 'a' and (not r['數字詞不變']):
            continue
        sents = K.atomize(r['q'])
        rp = K.read_problem(sents, A.problem_names(K.sentences(r['q'])), R)
        j, why = K.judge(rp, sents, A.frac(r['答']))
        c[r['型'] + j] += 1
        c[j] += 1
        rows.append({'id': r['id'], '型': r['型'], '判': j, '值或理由': why, 'ask': rp['ask'], '逐句': rp['逐句'], 'q': r['q'], '答': r['答']})
    return (dict(c), rows)

def net(c):
    return c.get('對', 0) - c.get('錯', 0)

def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    A.US = A.unitset()
    raw_all = json.loads(M.SRC.read_text(encoding='utf-8'))['題']
    keep = {p for p, _ in G.過濾([(p, d['q']) for p, d in raw_all.items()])}
    raw = {p: d for p, d in raw_all.items() if p in keep}
    prev = json.loads((K.OUTD / 'result.json').read_text(encoding='utf-8'))
    prec = float(prev['主設定（依學習集整題 對−錯 選）'].split('門檻')[1])
    K.MIN_PREC = prec
    V = K.load_variants()
    res = {'作者': WHO, '日期': '2026-11-27', '門檻': prec, '設定': {}}
    D0 = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D0, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    lab0 = {p: DS[p]['行'] for p in ids}
    Z.省略開 = False
    F0 = {p: K.features_problem(D0[p], lab0[p]) for p in ids}
    R0 = K.train_reader(D0, tr, lab0, F0)
    g1 = {}
    for part, P in (('學', tr), ('驗', te)):
        c = collections.Counter()
        n1 = 0
        ex = collections.defaultdict(list)
        for pid in P:
            d = D0[pid]
            rp = K.read_problem(d['句'], d['名'], R0, K.qn_of(d))
            if rp['缺口'] != 1:
                continue
            n1 += 1
            s = next((x for x in rp['逐句'] if x['讀'] is None))['原子句']
            sh = shape(s) or '其他'
            c[sh] += 1
            if len(ex[sh]) < 4:
                ex[sh].append(s)
        g1[part] = {'差1句題': n1, '形狀': dict(c), '並列省略類占比': round(sum((v for k, v in c.items() if k != '其他')) / max(n1, 1), 3), '例': dict(ex)}
    res['只差1句的形狀'] = g1
    print('只差1句', json.dumps({k: (v['差1句題'], v['形狀']) for k, v in g1.items()}, ensure_ascii=False), flush=True)
    wA, _, _ = K.whole_eval(D0, te, R0)
    wAl, _, _ = K.whole_eval(D0, tr, R0)
    res['設定']['A 第二包口徑（DeepSeek 對齊的原子句）'] = {'學': wAl, '驗': wA}
    readers = {}
    for tag, on in (('B省略關', False), ('C省略開', True)):
        p, stat, kinds = rebuild(raw, on, tag)
        D = K.load(p)
        lab = {q: D[q]['行'] for q in D}
        Z.省略開 = on
        F = {q: K.features_problem(D[q], lab[q]) for q in D}
        R = K.train_reader(D, tr, lab, F)
        readers[tag] = (R, D, on)
        wl, _ = pure_eval(D, tr, R)
        vc, _ = var_eval(V, R)
        res['設定'][tag] = {'解壓統計': stat, '並列省略原子句': kinds.get('並列省略', 0), '規則數': len(R.rules), '學': wl, '變形題': vc}
        print(tag, stat.get('原子句'), kinds.get('並列省略'), '學', wl, '變形', vc, f'{time.time() - t0:.0f}s', flush=True)
    b, c = (res['設定']['B省略關'], res['設定']['C省略開'])
    gain = net(c['學']) - net(b['學'])
    saved = c['學'].get('對', 0) - b['學'].get('對', 0)
    okC = saved >= 5 and gain > 0 and (net(c['變形題']) >= net(b['變形題']))
    res['C 比 B（學習集）'] = {'多對': saved, '多錯': c['學'].get('錯', 0) - b['學'].get('錯', 0), '淨': gain, '變形題淨差': net(c['變形題']) - net(b['變形題']), '收': okC}
    best = 'C省略開' if okC else 'B省略關'
    R, D, on = readers[best]
    Z.省略開 = on
    old = dict(K.開關)
    K.開關.update({'來源': True})
    K.來源嚴 = True
    wlD, _ = pure_eval(D, tr, R)
    vcD, _ = var_eval(V, R)
    K.開關.update(old)
    base = res['設定'][best]
    okD = wlD.get('對', 0) - base['學'].get('對', 0) >= 5 and net(wlD) > net(base['學']) and (net(vcD) >= net(base['變形題']))
    res['設定']['D ' + best + '＋H1嚴'] = {'學': wlD, '變形題': vcD, '收': okD}
    print('D', wlD, vcD, okD, flush=True)
    final = {}
    for tag in ('B省略關', 'C省略開'):
        R, D, on = readers[tag]
        Z.省略開 = on
        wv, rows = pure_eval(D, te, R, keep=True)
        vc, vrows = var_eval(V, R)
        final[tag] = {'驗_整題純程式': wv, '變形題': vc}
        if tag == best:
            sel_rows, sel_vrows = (rows, vrows)
    if okD:
        R, D, on = readers[best]
        Z.省略開 = on
        K.開關['來源'] = True
        wv, sel_rows = pure_eval(D, te, R, keep=True)
        vc, sel_vrows = var_eval(V, R)
        final['D'] = {'驗_整題純程式': wv, '變形題': vc}
    res['驗收集（最後量一次）'] = final
    res['主設定'] = best + ('＋H1嚴' if okD else '')
    bb, cc = (final['B省略關']['驗_整題純程式'], final['C省略開']['驗_整題純程式'])
    res['驗收集 C 比 B'] = {'多對': cc.get('對', 0) - bb.get('對', 0), '多錯': cc.get('錯', 0) - bb.get('錯', 0)}
    res['驗收集 vs 第二包口徑'] = {'第二包': wA, '主設定': final.get('D', final[best])['驗_整題純程式']}
    ex = {}
    for pid, r in sel_rows.items():
        if r['判'] == '對':
            k = '原題（驗收集，含並列省略拆句）' if any(('並列' in str(x) for x in [])) else '原題（驗收集）'
            ex.setdefault(k, {'題號': pid, '原題': D[pid]['q'], '逐句': r['逐句'], 'ask': r['ask'], '程式腦答': r['值或理由'], '標答': A.fstr(D[pid]['標答']), '判': '對'})
    for x in sel_vrows:
        if x['判'] == '對' and x['型'] == 'a':
            ex['變形題'] = {k: x[k] for k in ('id', '型', 'q', '逐句', 'ask', '值或理由', '答')}
            break
    if '變形題' not in ex:
        x = next((x for x in sel_vrows if x['判'] == '對'), None)
        if x:
            ex['變形題'] = {k: x[k] for k in ('id', '型', 'q', '逐句', 'ask', '值或理由', '答')}
    Z.省略開 = True
    ell = []
    for pid in te:
        for s in K.sentences(D0[pid]['q']):
            if K.is_q(s):
                continue
            a, m = Z.解壓詳(s)
            if m.get('種類') and '並列省略' in m['種類']:
                ell.append({'題號': pid, '原句': s, '拆': [x['text'] for x in a]})
    res['驗收集省略展開句數'] = len(ell)
    res['省略展開例（驗收集）'] = ell[:10]
    res['例'] = ex
    res['錯例（驗收集）'] = [{'題號': p, '值': r['值或理由'], 'ask': r['ask'], '逐句': [(y['原子句'], y['讀']) for y in r['逐句']]} for p, r in sel_rows.items() if r['判'] == '錯'][:8]
    res['秒'] = round(time.time() - t0)
    (OUT / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in res.items() if k not in ('例', '錯例（驗收集）', '省略展開例（驗收集）', '只差1句的形狀')}, ensure_ascii=False, indent=1, default=str))
if __name__ == '__main__':
    main()
