# -*- coding: utf-8 -*-
import sys, json, re, hashlib, collections, time
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parents[1]
sys.path.insert(0, str(MOD / '句法讀題'))
sys.path.insert(0, str(MOD))
import 構式讀題 as K
A = K.A
A.US = A.unitset()
from 積木架構 import 回歸 as R0
import importlib.util
cfg = R0.解設定('+分層核心_寬')
S, st = R0._裝掃描器(cfg, None)
spec = importlib.util.spec_from_file_location('驗卡', str(MOD / '讀題統合v2_視窗Claude' / '正版卡_驗卡.py'))
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
t0 = time.time()
raw = json.loads((HERE / '正版卡_構式教材_可槽化.json').read_text(encoding='utf-8'))['題']
import 範圍守門 as G
keep = {p for p, _ in G.過濾([(p, d['q']) for p, d in raw.items()])}
gold = K.gold()
D = {}
for pid, d in raw.items():
    if pid not in keep:
        continue
    D[pid] = {'id': pid, 'q': d['q'], '句': d['句'], '行': K.parse_lines(d['lines']), 'lines': d['lines'], '標答': gold.get(pid), '名': frozenset(A.problem_names(d['句']))}
ids = sorted(D)
print('卡題', len(ids), '（守門擋', len(raw) - len(ids), '）', flush=True)
F = {p: K.features_problem(D[p], D[p]['行']) for p in ids}
labels = {p: D[p]['行'] for p in ids}
bad_cnt = collections.Counter()
for p in ids:
    qn = K.qn_of(D[p])
    for n, f in F[p].items():
        if n == qn:
            continue
        L = K.facts(labels[p].get(n, []))
        if not L:
            bad_cnt['無事實行'] += 1
            continue
        tpl, bad = K.to_template(L, f)
        bad_cnt['不可槽化' if bad else '可槽化'] += 1

def to_card(rp, sents):
    Qm, _ = K.qmod()
    ls = list(rp['lines']) + [Qm.ask_line(rp['ask'], sents[rp['qn'] - 1], rp['qn'])]
    out = []
    for l in ls:
        m = re.match('^(.*?)\\s+"(.*)"\\s+#(\\d+)\\s*$', l.strip())
        out.append(f'{m.group(1)} #{m.group(3)}' if m else l)
    return out

def evaluate(R, P, tag):
    c = collections.Counter()
    rows = {}
    for p in P:
        d = D[p]
        qn = K.qn_of(d)
        rp = K.read_problem(d['句'], d['名'], R, qn)
        per = rp['逐句']
        nfact = len(per)
        nread = sum((1 for x in per if x['讀'] is not None))
        c['句'] += nfact
        c['句讀出'] += nread
        c['題'] += 1
        full = rp['缺口'] == 0
        row = {'逐句讀出': f'{nread}/{nfact}', '整題讀出': full, 'ask': rp['ask'] is not None, '逐句': per}
        if full:
            c['整題讀出'] += 1
        if full and rp['ask'] is not None:
            c['讀出且有ask'] += 1
            card = to_card(rp, d['句'])
            res = V.驗({p: card})[p]
            row['卡'] = card
            row['判'] = res['判']
            c['判_' + res['判']] += 1
        else:
            row['判'] = '未讀出'
            c['判_未讀出'] += 1
        rows[p] = row
    return (c, rows)

def fold_of(pid):
    return int(hashlib.sha1((pid + '#fold').encode()).hexdigest(), 16) % 5
tot = collections.Counter()
allrows = {}
nrules = []
rules_all = {}
for k in range(5):
    te = [p for p in ids if fold_of(p) == k]
    tr = [p for p in ids if fold_of(p) != k]
    Rk = K.train_reader(D, tr, labels, F)
    nrules.append(len(Rk.rules))
    c, rows = evaluate(Rk, te, '折%d' % k)
    tot.update(c)
    allrows.update(rows)
    print('折', k, '學', len(tr), '讀', len(te), '規則', len(Rk.rules), dict(c), flush=True)
    for kk, r in Rk.rules.items():
        rules_all[kk] = r
Rfull = K.train_reader(D, ids, labels, F)
DS = K.load(K.OUTD / '資料_標準.json')
Dold = K.load()
oids = sorted((p for p in Dold if p not in D), key=lambda s: int(s.split('-')[1]))
labs = {p: DS[p]['行'] for p in oids if p in DS}
oids = [p for p in oids if p in labs]
Fo = {p: K.features_problem(Dold[p], labs[p]) for p in oids}
K.MIN_PREC = 0.9
Rold = K.train_reader(Dold, oids, labs, Fo)
co, rowso = evaluate(Rold, ids, '舊')
print('舊教材', len(oids), '題學 規則', len(Rold.rules), dict(co), flush=True)
blind = {json.loads(l)['題號'] for l in (HERE.parent / '盲寫25' / '正版卡_視窗Claude_盲寫25.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()}
bte = [p for p in ids if p in blind]
btr = [p for p in ids if p not in blind]
Rb = K.train_reader(D, btr, labels, F)
cb, rowsb = evaluate(Rb, bte, '盲25')
print('盲寫25組 學', len(btr), '讀', len(bte), '規則', len(Rb.rules), dict(cb), flush=True)
ex = None
for p, r in {**allrows}.items():
    for x in r['逐句']:
        if x['讀'] is not None:
            ex = {'題號': p, '原句': x['原子句'], '構式': x['構式'], '規則': x['規則'], '讀': x['讀'], '卡上寫': [l for l in D[p]['lines'] if l.rstrip().endswith('#%d' % x['句號'])]}
            break
    if ex:
        break
out = {'盲寫25組': {'學': len(btr), '讀': len(bte), '規則數': len(Rb.rules), '統計': dict(cb), '自讀率': f"{cb['判_對']}/{len(bte)}", '逐句讀出': f"{cb['句讀出']}/{cb['句']}"}, '例子': ex, '作者': 'Claude子代理-組合1構式學正版卡', '日期': '2026-11-29', '卡題': len(ids), '設定': '5 折；MIN_PROB=3 MIN_PREC=0.9（構式讀題預設）；句子用原句不過解壓；標籤＝卡原樣（沒過正規化）', '正版卡_5折合計': dict(tot), '正版卡_5折規則數': nrules, '正版卡_全118學規則數': len(Rfull.rules), '正版卡_程式自讀率': f"{tot['判_對']}/{len(ids)}", '正版卡_逐句讀出率': f"{tot['句讀出']}/{tot['句']}", '舊教材_學題數': len(oids), '舊教材_規則數': len(Rold.rules), '舊教材_讀同118題': dict(co), '舊教材_程式自讀率': f"{co['判_對']}/{len(ids)}", '舊教材_逐句讀出率': f"{co['句讀出']}/{co['句']}", '事實句可槽化統計(118題全部)': dict(bad_cnt), '規則例(全118學)': Rfull.dump()[:12], '逐題_正版卡5折': {p: {k: v for k, v in r.items()} for p, r in allrows.items()}, '逐題_舊教材': {p: {k: v for k, v in r.items()} for p, r in rowso.items()}, '秒': round(time.time() - t0)}
(HERE / 'result_可槽化量測.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print(json.dumps({k: v for k, v in out.items() if not k.startswith('逐題') and k != '規則例(全118學)'}, ensure_ascii=False, indent=1))
