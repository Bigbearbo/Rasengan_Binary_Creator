# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import math
import random
import re
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / '資訊句'))
import 小預測器 as P
TYPES = P.A_TYPES + ['find']
NTYPES = {'times', 'more', 'less', 'part', 'split_n'}
BIG = P.DIM
題型規則 = [('比例／百分比', '(%|percent|\\bhalf\\b|\\bthird|\\bquarter|\\bfourth|\\bfraction|\\d/\\d)'), ('速率×時間', '\\b(per (hour|minute|day|week)|an hour|a day|a week|mph|miles per|each (hour|day|week|minute)|hours?\\b.*\\bminutes?)'), ('價格×數量', '(\\$|\\bcosts?\\b|\\bprice|\\bdollars?\\b|\\bcents?\\b|\\bsells?\\b|\\bbuys?\\b|\\bpays?\\b)'), ('剩下／移轉', '\\b(left|remain|remaining|rest|gave|gives|give|spent|spends|lost|loses|donat\\w+|ate|eats)\\b'), ('比較倍數', '\\b(times|twice|double|triple|more than|less than|fewer than|as many|as much)\\b'), ('單位換算', '\\b(dozen|feet|foot|inch|inches|yard|pound|ounce|gallon|quart|liter|meter|kilo\\w*)\\b'), ('週期', '\\b(every|each) (day|week|month|year|morning|night)\\b|\\b(daily|weekly|monthly|yearly)\\b')]

def 題型(q):
    low = q.lower()
    hit = [n for n, rx in 題型規則 if re.search(rx, low)]
    return hit[0] if hit else '其他（加減合計）'

def cands(rid, rows, t, cap_type=40):
    ids = [r['id'] for r in rows]
    idx = ids.index(rid)
    prior = [r['id'] for r in rows[:idx] if not r['id'].startswith('Q')][-6:]
    if rid.startswith('Q'):
        prior = [r['id'] for r in rows if r['id'] != rid and (not r['id'] == 'Q')][-6:]
    used = set(re.findall('\\bN\\d+\\b', ' '.join((' '.join(r['cells']) for r in rows if r['id'] != rid))))
    ns = [x['id'] for x in t['數字'] if rid.startswith(x['子句']) or x['子句'].startswith(rid)]
    free = [x['id'] for x in t['數字'] if x['id'] not in used]
    nn = list(dict.fromkeys(ns + free))[:5]
    Pv = list(reversed(prior))
    out = []

    def add(lst):
        out.extend(lst[:cap_type])
    for ty, fmt in (('times', '{n} times {s}'), ('more', '{n} more than {s}'), ('less', '{n} less than {s}'), ('part', 'part {n} of {s}')):
        add([(fmt.format(n=n, s=s), ty, [n], [s]) for n in nn for s in Pv])
    for ty in ('sum', 'product'):
        lst = []
        for k in range(2, min(len(prior), 4) + 1):
            for c in combinations(prior, k):
                lst.append((f'{ty} of ' + ', '.join(c), ty, [], list(c)))
        add(lst)
    add([(f'diff of {a}, {b}', 'diff', [], [a, b]) for a in Pv for b in Pv if a != b])
    lst = []
    for a in Pv:
        later = [s for s in prior if prior.index(s) > prior.index(a)]
        for k in range(1, min(len(later), 3) + 1):
            for c in combinations(later, k):
                lst.append((f'left of {a} after ' + ', '.join(c), 'left', [], [a, *c]))
    add(lst)
    add([(f'split {a} among {n}', 'split', [n], [a]) for a in Pv for n in nn] + [(f'split {a} among {b}', 'split', [], [a, b]) for a in Pv for b in Pv if a != b])
    add([(f'per {s}', 'per', [], [s]) for s in Pv])
    add([('convert', 'convert', [], [])])
    add([(f'same as {s}', 'same', [], [s]) for s in Pv])
    if rid.startswith('Q'):
        add([(f'find {s}', 'find', [], [s]) for s in Pv])
    return out

def n_feats(x, ty, used_elsewhere, in_clause):
    ctx = x.get('上下文', '').lower()
    m = re.search('\\[(.*?)\\]', ctx)
    pre = P.toks(ctx[:m.start()])[-2:] if m else []
    post = P.toks(ctx[m.end():])[:2] if m else []
    kind = x.get('種') or '?'
    v = x.get('值', '')
    shape = 'frac' if '/' in v else 'dec' if '.' in v else 'small' if v.isdigit() and int(v) <= 10 else 'big'
    f = [f'kind:{kind}', f'kind_ty:{kind}_{ty}', f'shape_ty:{shape}_{ty}', f"unit:{x.get('單位') is None}_{ty}", f"word:{not x.get('字', '').isdigit()}_{ty}", f"ctx:{x.get('語境')}_{ty}", f'used:{used_elsewhere}', f'used_ty:{used_elsewhere}_{ty}', f'inclause:{in_clause}', 'bias', f'bias_ty:{ty}']
    f += [f'pre_ty:{w}_{ty}' for w in pre] + [f'post_ty:{w}_{ty}' for w in post]
    return P.hfeat(f)

def build_n_v5(v5, Q):
    import 填表讀題 as T
    data = []
    for pid, lines in v5.items():
        q = Q.get(pid)
        if not q:
            continue
        try:
            t = T.出表(q, 鎖開=False)
        except Exception:
            continue
        pl = P.parse_lines(lines)
        by = defaultdict(list)
        for f, s, n in pl:
            by[n].append(f)
        for x in t['數字']:
            fs = by.get(x['句'], [])
            types = {P.fact_type(f) for f in fs} - {None}
            if not types:
                continue
            ty = sorted(types)[0]
            v = x['值']
            vv = [v] + ([str(int(v) * 1)] if v.isdigit() else [])
            rx_op = f'(times\\([^)]*,\\s*{re.escape(v)}\\)|mul\\(\\s*{re.escape(v)}\\s*,|differ\\([^)]*,\\s*-?{re.escape(v)}\\)|share\\([^)]*,\\s*{re.escape(v)}\\)|\\b{re.escape(v)}/100\\b)'
            rx_lit = f'\\(\\s*[^,()]+,\\s*[^,()]+,\\s*{re.escape(v)}\\s*[,)]'
            joined = ' '.join(fs)
            if re.search(rx_op, joined):
                y = 1
            elif re.search(rx_lit, joined):
                y = 0
            else:
                continue
            data.append({'pid': pid, 'f': n_feats(x, ty, False, True), 'y': y})
    return data

def s_feats(rows, rid, sid, ty, Pv):
    rr = {r['id']: r for r in rows}
    a, b = (rr[rid], rr.get(sid))
    cell = lambda r, i: (r['cells'][i] if r and len(r['cells']) > i else '-').lower()
    wa, wb = (set(cell(a, 3).split()), set(cell(b, 3).split()))
    rank = Pv.index(sid) if sid in Pv else 6
    lit = bool(re.match('n\\d', cell(b, 2)))
    f = [f'rank:{min(rank, 5)}', f'rank_ty:{min(rank, 5)}_{ty}', f'samewhat:{bool(wa & wb)}_{ty}', f'exactwhat:{cell(a, 3) == cell(b, 3)}', f'samewho:{cell(a, 0) == cell(b, 0)}', f'lit:{lit}_{ty}', f'act:{cell(b, 1)}_{ty}', f'sameact:{cell(a, 1) == cell(b, 1)}', f"isx:{bool(re.search('[x-z]$', sid))}", 'bias']
    return P.hfeat(f)

def build_s_352(cache, side, T, extra=()):
    data = []
    src = [(k, cache[k]['回覆']) for k, r in cache.items() if r.get('判') == '對'] + list(extra)
    for k, text in src:
        rows = T.解析表(text)
        for r in rows:
            if len(r['cells']) < 6:
                continue
            rel = r['cells'][5]
            ty = P.rel_type(rel) or ('find' if rel.startswith('find') else None)
            if not ty:
                continue
            ss = re.findall('\\b(S\\d+\\w*|Q\\w+)\\b', rel)
            ids = [x['id'] for x in rows]
            prior = [x for x in ids[:ids.index(r['id'])] if not x.startswith('Q')][-6:]
            if r['id'].startswith('Q'):
                prior = [x for x in ids if x not in (r['id'], 'Q')][-6:]
            Pv = list(reversed(prior))
            for s in ss:
                if s not in Pv or len(Pv) < 2:
                    continue
                data.append({'pid': k, 'f': [s_feats(rows, r['id'], c, ty, Pv) for c in Pv], 'y': Pv.index(s)})
    return data

def fit_rank(data, epochs=200):
    w = np.zeros(BIG, np.float32)
    m_, v_ = (np.zeros_like(w), np.zeros_like(w))
    for t in range(1, epochs + 1):
        g = np.zeros_like(w)
        for d in data:
            s = np.array([w[f].sum() for f in d['f']])
            p = np.exp(s - s.max())
            p /= p.sum()
            p[d['y']] -= 1
            for f, pi in zip(d['f'], p):
                g[f] += pi / max(len(data), 1)
        g += 0.001 * w
        m_ = 0.9 * m_ + 0.1 * g
        v_ = 0.999 * v_ + 0.001 * g * g
        w -= 0.05 * (m_ / (1 - 0.9 ** t)) / (np.sqrt(v_ / (1 - 0.999 ** t)) + 1e-08)
    return w

class Scorer:

    def __init__(self, v5n, s352):
        self.n = P.Softmax(2).fit([d['f'] for d in v5n], np.eye(2)[[d['y'] for d in v5n]]) if v5n else None
        self.ws = fit_rank(s352) if s352 else np.zeros(BIG, np.float32)
        z = np.load(P.MODEL)
        self.ty = P.Softmax(len(z['types']))
        self.ty.W = z['W']
        self.types = [str(x) for x in z['types']]

    def p_type(self, text):
        p = self.ty.proba([P.a_feats(text or '')])[0]
        d = {t: float(p[i]) for i, t in enumerate(self.types)}
        d['find'] = 0.5
        return d

    def score(self, c, rid, rows, t, clause):
        rel, ty, ns, ss = c
        s = math.log(self.p_type(clause).get(ty, 0.001) + 1e-06)
        used = set(re.findall('\\bN\\d+\\b', ' '.join((' '.join(r['cells']) for r in rows if r['id'] != rid))))
        nums = {x['id']: x for x in t['數字']}
        for n in ns:
            x = nums.get(n)
            if x and self.n is not None:
                inc = rid.startswith(x['子句']) or x['子句'].startswith(rid)
                s += math.log(float(self.n.proba([n_feats(x, ty, n in used, inc)])[0][1]) + 1e-06)
        if ss:
            ids = [r['id'] for r in rows]
            prior = [x for x in ids[:ids.index(rid)] if not x.startswith('Q')][-6:] if not rid.startswith('Q') else [x for x in ids if x not in (rid, 'Q')][-6:]
            Pv = list(reversed(prior))
            if Pv:
                sc = np.array([self.ws[s_feats(rows, rid, c_, ty, Pv)].sum() for c_ in Pv])
                pr = np.exp(sc - sc.max())
                pr /= pr.sum()
                s += float(np.mean([math.log(pr[Pv.index(x)] + 1e-06) for x in ss if x in Pv] or [0]))
        return s

def main():
    import 填表讀題 as T
    import 讀法修補 as Mx
    T.數字表v2 = True
    t0 = time.time()
    side = json.loads(P.SIDE352.read_text(encoding='utf-8'))
    cache = json.loads(P.CACHE352.read_text(encoding='utf-8'))
    G = P.範圍()
    v5, _ = P.load_v5()
    Q = P.load_q()
    v5n = build_n_v5(v5, Q)
    v5n_tr = [d for d in v5n if not P.is_val(d['pid'])]
    v5n_va = [d for d in v5n if P.is_val(d['pid'])]
    s352 = build_s_352(cache, side, T)
    print('N 樣本', len(v5n), 'S 樣本', len(s352), round(time.time() - t0), '秒', flush=True)
    sc = Scorer(v5n_tr, s352)
    pn = sc.n.proba([d['f'] for d in v5n_va])[:, 1]
    yv = np.array([d['y'] for d in v5n_va])
    n_val = {'train': len(v5n_tr), 'val': len(v5n_va), '準確率': round(float(((pn >= 0.5) == yv).mean()), 4), '多數類': round(float(max(yv.mean(), 1 - yv.mean())), 4), '運算數比例': round(float(yv.mean()), 4)}
    pids = sorted({d['pid'] for d in s352})
    hit = near = 0
    for pid in pids:
        w = fit_rank([d for d in s352 if d['pid'] != pid], epochs=120)
        for d in (d for d in s352 if d['pid'] == pid):
            hit += int(np.argmax([w[f].sum() for f in d['f']]) == d['y'])
            near += int(d['y'] == 0)
    s_val = {'樣本': len(s352), '題': len(pids), '留一題準確率': round(hit / max(len(s352), 1), 4), '基線（選最近一列）': round(near / max(len(s352), 1), 4)}
    print('N val', n_val, 'S val', s_val, flush=True)
    targets = {}
    for k, r in cache.items():
        if r.get('判') == '對' or not G.可用(P.base_id(k)):
            continue
        rows = T.解析表(r.get('回覆', ''))
        empty = list(dict.fromkeys((e['列'] for e in r.get('錯') or [] if e['問'].startswith('number is ? but relation is empty'))))
        qrows = [x['id'] for x in rows if len(x['cells']) > 2 and x['cells'][2] == '?']
        targets[k] = {'A': empty, 'B': qrows}
    runs = 0

    def run_rows(k, rid, cl):
        nonlocal runs
        t = T.出表(side['題'][k]['q'])
        base = T.解析表(cache[k]['回覆'])
        out = []
        for c in cl:
            rows = []
            for r in base:
                r2 = {'id': r['id'], 'cells': list(r['cells']) + ['-'] * max(0, 6 - len(r['cells'])), '原': r['原']}
                if r['id'] == rid:
                    r2['cells'][5] = c[0]
                rows.append(r2)
            try:
                o = T.跑(t, rows, 覆蓋線=False)
            except Exception:
                o = {'status': '例外'}
            runs += 1
            if o.get('status') == 'ok':
                out.append({'rid': rid, 'c': c, 'value': str(o['value']), 'rows': rows})
        return out
    search = {}
    for k, tg in targets.items():
        t = T.出表(side['題'][k]['q'])
        base = T.解析表(cache[k]['回覆'])
        for mode in ('A', 'B'):
            if not tg[mode]:
                continue
            ok = []
            for rid in tg[mode]:
                cl = cands(rid, base, t)
                ok += run_rows(k, rid, cl)
            search[k, mode] = ok
        if len(search) % 20 == 0:
            print('搜', len(search), runs, '次', round(time.time() - t0), '秒', flush=True)
    print('暴搜完', runs, '次', round(time.time() - t0), '秒', flush=True)

    def pick(scorer, k, ok):
        t = T.出表(side['題'][k]['q'])
        best = None
        for o in ok:
            clause = P.clause_text([], o['rid'], t) or ''
            s = scorer.score(o['c'], o['rid'], T.解析表(cache[k]['回覆']), t, clause)
            if best is None or s > best[0]:
                best = (s, o)
        return best[1]

    def decide(scorer):
        dec = {}
        for (k, mode), ok in search.items():
            vals = sorted({o['value'] for o in ok})
            if not vals:
                dec[k, mode] = {'標': '沒過', '值': None}
            elif len(vals) == 1:
                dec[k, mode] = {'標': '搜', '值': vals[0], '候選': ok[0]['c'][0], '列': ok[0]['rid']}
            else:
                o = pick(scorer, k, ok)
                dec[k, mode] = {'標': '猜', '值': o['value'], '候選': o['c'][0], '列': o['rid'], '值數': len(vals), '過的候選數': len(ok), '_o': o}
        return dec
    dec0 = decide(sc)
    S = Mx.setup()
    gold = S.X.load_gold()
    side351 = T._載351()

    def g_of(k):
        i = side['題'][k]
        return gold.get(i['題號']) if i['批'] != '變形' else side351['變形'][i['題號']]['標答']

    def ok_val(k, v):
        return S.judge(v, g_of(k)) == '對'

    def report(dec, tag):
        tab = defaultdict(Counter)
        for (k, mode), d in dec.items():
            if d['標'] == '沒過':
                d['判'] = '拒'
            else:
                d['判'] = '對' if ok_val(k, d['值']) else '錯'
            ty = 題型(side['題'][k]['q'])
            for key in (ty, '合計'):
                c = tab[mode, key]
                c['題'] += 1
                c[d['標']] += 1
                if d['標'] in ('搜', '猜'):
                    c[d['標'] + d['判']] += 1
                if d['標'] == '猜':
                    ok = search[k, mode]
                    c['_隨機候選期望'] += sum((ok_val(k, o['value']) for o in ok)) / len(ok)
                    vals = sorted({o['value'] for o in ok})
                    c['_隨機值期望'] += sum((ok_val(k, v) for v in vals)) / len(vals)
                    c['猜集合含標答'] += any((ok_val(k, v) for v in vals))
        out = {}
        for (mode, key), c in sorted(tab.items()):
            g = c['猜']
            out.setdefault(mode, {})[key] = {'題': c['題'], '搜(唯一值)': c['搜'], '搜對': c['搜對'], '搜錯': c['搜錯'], '要猜': g, '猜對': c['猜對'], '猜對率': round(c['猜對'] / g, 3) if g else None, '隨機挑候選基線': round(c['_隨機候選期望'] / g, 3) if g else None, '隨機挑值基線': round(c['_隨機值期望'] / g, 3) if g else None, '猜集合含標答': c['猜集合含標答'], '沒過': c['沒過']}
        return out
    r0 = report(dec0, '第0輪')
    fb_rows, fb_n = ([], [])
    for (k, mode), d in dec0.items():
        if d['標'] == '猜' and d['判'] == '對' and (not P.is_val(k)):
            o = d['_o']
            text = '\n'.join((f"{r['id']} | " + ' | '.join(r['cells']) for r in o['rows']))
            fb_rows.append((k + '#回饋', text))
            t = T.出表(side['題'][k]['q'])
            nums = {x['id']: x for x in t['數字']}
            for n in o['c'][2]:
                if n in nums:
                    fb_n.append({'pid': k, 'f': n_feats(nums[n], o['c'][1], False, True), 'y': 1})
    rounds = [{'輪': 0, '加了': 0, '表現': r0}]
    if fb_rows or fb_n:
        sc1 = Scorer(v5n_tr + fb_n * 5, build_s_352(cache, side, T, extra=fb_rows * 3))
        dec1 = decide(sc1)
        r1 = report(dec1, '第1輪')
        rounds.append({'輪': 1, '加了': {'S表': len(fb_rows), 'N樣本': len(fb_n), '來源題': [k for k, _ in fb_rows]}, '表現': r1})
        val_cmp = {}
        for (k, mode), d in dec0.items():
            if d['標'] == '猜' and P.is_val(k):
                val_cmp[f'{k}/{mode}'] = {'第0輪': d['判'], '第1輪': dec1[k, mode]['判']}
        rounds[-1]['val切分的猜（沒回饋）'] = val_cmp
    ex = next(((k, m, d) for (k, m), d in dec0.items() if d['標'] == '猜' and d['判'] == '對'), None) or next(((k, m, d) for (k, m), d in dec0.items() if d['標'] == '猜'), None)
    exo = None
    if ex:
        k, m, d = ex
        vals = Counter((o['value'] for o in search[k, m]))
        exo = {'題號': k, '集': m, '題': side['題'][k]['q'], '題型': 題型(side['題'][k]['q']), '過守門的值（候選數）': dict(vals), '網路挑': {'列': d['列'], 'relation': d['候選'], '值': d['值']}, '標答': g_of(k), '判': d['判']}
    detail = {f'{k}/{m}': {a: b for a, b in d.items() if a != '_o'} for (k, m), d in dec0.items()}
    res = P.load_out()
    res['v1猜測'] = {'依據': '', '做法': '程式暴搜（型×N#×S#，每型上限 40）→ 過守門依值分組：一個值＝搜；多個值＝小網路挑（型機率×N#選擇器×S#選擇器）＝猜。A＝空 relation 列；B＝每個 number=? 列輪流重搜。凍結後判分。「猜」不進正式欄；團隊參數 小預測器_猜測＝0。', 'N選擇器': n_val, 'S選擇器': s_val, '跑次': runs, '秒': round(time.time() - t0), '回饋輪': rounds, '例': exo, '逐題': detail}
    P.OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({'N': n_val, 'S': s_val, '輪': rounds, '例': exo}, ensure_ascii=False, indent=1, default=str)[:9000])
if __name__ == '__main__':
    main()
