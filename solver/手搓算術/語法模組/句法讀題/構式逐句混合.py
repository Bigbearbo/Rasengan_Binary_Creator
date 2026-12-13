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
import 取代守門 as G4
A, Z = (K.A, K.Z)
OUT = K.OUTD / '逐句混合'
VDS = K.MOD / '資訊句' / '變形題' / 'ds讀結果.json'

def solve(sents, by):
    v, why = K.solve(sents, by)
    return (v, why)

def same(a, b):
    return a is not None and b is not None and (a == b)

def why_kind(why):
    w = str(why or '')
    return re.split('[：:（(，, ]', w)[0][:20] or '其他'
對齊開 = False
時點開 = False
SLOTS = {'have': {'主': [0], '物': [1], '時': [3]}, 'times': {'主': [0, 1], '物': [2]}, 'differ': {'主': [0, 1], '物': [2]}, 'price': {'物': [0, 2]}, 'rate': {'主': [0], '物': [1, 3]}, 'change': {'主': [0], '物': [1], '時': [3]}, 'transfer': {'主': [0, 1], '物': [2], '時': [4]}, 'partof': {'物': [2]}}
NONAME = {'?', '-', 'start', 'now', '.', 'total', 'usd'}
_W = re.compile("[a-z][a-z'-]*")

def _stem(w):
    w = w.lower()
    if len(w) > 4 and w.endswith('ies'):
        return w[:-3] + 'y'
    if len(w) > 4 and w.endswith(('ches', 'shes', 'sses', 'xes')):
        return w[:-2]
    if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')):
        return w[:-1]
    return w

def _sk(name):
    return tuple((_stem(w) for w in _W.findall(name.lower())))

def vocab_of(lines_by, skip):
    out = {}
    for n, L in lines_by.items():
        if n == skip:
            continue
        for ps in L:
            for i, t in enumerate(ps):
                if t in '()[],' or (i + 1 < len(ps) and ps[i + 1] == '(') or t in NONAME:
                    continue
                if A.frac(t) is not None or not re.match('^[a-z]', t):
                    continue
                out.setdefault(_sk(t), t)
    return out

def _args(ps):
    if len(ps) < 3 or ps[1] != '(':
        return []
    depth, idx, cur = (0, [], [])
    for i, t in enumerate(ps[1:], 1):
        if t in '([':
            depth += 1
            if depth == 1:
                continue
        if t in ')]':
            depth -= 1
            if depth == 0:
                idx.append(cur)
                break
        if t == ',' and depth == 1:
            idx.append(cur)
            cur = []
            continue
        cur.append(i)
    return [c[0] if len(c) == 1 else None for c in idx]
NOW_RE = re.compile('\\bnow\\b', re.I)
PRON_RE = re.compile('^\\s*(he|she)\\b', re.I)

def align(got, text, V, names=frozenset()):
    names = {n.lower() for n in names}
    if not got or not V:
        return (got, [])
    words = _W.findall(text.lower())
    spans = {}
    for L in range(4, 0, -1):
        for i in range(len(words) - L + 1):
            k = tuple((_stem(w) for w in words[i:i + L]))
            if k in V:
                spans.setdefault(k, V[k])
    new, chg = ([], [])
    for ps in got:
        ps = list(ps)
        sl = SLOTS.get(ps[0], {})
        pos = _args(ps)
        for kind, ids in sl.items():
            for j in ids:
                if j >= len(pos) or pos[j] is None:
                    continue
                i = pos[j]
                v = ps[i]
                if kind == '時':
                    if 時點開 and v == 'start' and NOW_RE.search(text):
                        ps[i] = 'now'
                        chg.append('時點')
                    continue
                if not 對齊開 or v in NONAME or _sk(v) in V:
                    continue
                vs = set(_sk(v))
                cands = [c for k, c in spans.items() if set(k) & vs or {K.lem(w) for w in c.split()} & set(v.split())]
                if kind == '主' and (not cands) and PRON_RE.match(text) and names:
                    ppl = sorted({V[k] for k in V if V[k] in names})
                    cands = ppl if len(ppl) == 1 else []
                cands = sorted(set(cands), key=lambda c: -len(c))
                if len(cands) == 1 or (cands and len(_sk(cands[0])) > len(_sk(cands[1]))):
                    ps[i] = cands[0]
                    chg.append(kind)
        new.append(ps)
    return (new, chg)

def mix_problem(d, R, allow=None):
    sents, qn = (d['句'], K.qn_of(d))
    K.docs(sents)
    ctx = K.Ctx(d['名'])
    by = {n: list(v) for n, v in d['行'].items()}
    v0, _ = solve(sents, by)
    reads = {}
    per = []
    for n, s in enumerate(sents, 1):
        f = K.特徵(s, ctx)
        if n == qn:
            ctx.see(f, d['行'].get(n, []))
            continue
        got, rk = R.read(f)
        if got is not None and allow is not None and (f['鍵']['類'] not in allow):
            got = None
        if got is not None and (對齊開 or 時點開):
            got, _ = align(got, s, vocab_of(by, n), d['名'])
        if got is not None:
            got, _ = G4.合併(got, d['行'].get(n, []), s, d['名'])
        if got is not None:
            reads[n] = (got, f['鍵']['類'], '｜'.join(rk))
        ctx.see(f, got if got is not None else d['行'].get(n, []))
        per.append({'句號': n, '原子句': s, '來源': '程式' if got is not None else 'DeepSeek', '讀': [A.render(x) for x in (got if got is not None else d['行'].get(n, []))], 'DeepSeek讀': [A.render(x) for x in d['行'].get(n, [])], '構式': f['鍵']['類']})
    mix = dict(by)
    for n, (got, _, _) in reads.items():
        mix[n] = got
    v1, why1 = solve(sents, mix)
    singles = {}
    for n, (got, cls, rk) in reads.items():
        b = dict(by)
        b[n] = got
        vs, ws = solve(sents, b)
        singles[n] = {'構式': cls, '規則': rk, '不變': same(vs, v0), '值': A.fstr(vs) if vs is not None else None, '理由': None if vs is not None else ws, '讀法同DeepSeek': K.canon(got) == K.canon(d['行'].get(n, [])), '差': diff_kind(got, d['行'].get(n, []))}
    nfact = sum((1 for n in range(1, len(sents) + 1) if n != qn))
    return {'v0': v0, 'v1': v1, 'why1': why1, '事實句': nfact, '換': len(reads), 'singles': singles, '逐句': per, 'qn': qn}

def diff_kind(got, ds):
    if not got and ds:
        return '程式讀成空（DeepSeek 有寫）'
    if got and (not ds):
        return '程式多寫（DeepSeek 空）'
    h1 = sorted((p[0] for p in got))
    h2 = sorted((p[0] for p in ds))
    return '同謂詞、槽不同' if h1 == h2 else '謂詞不同'

def classify(r):
    if same(r['v1'], r['v0']):
        return ('不變', None)
    kind = '變拒' if r['v1'] is None else '變錯'
    bad = [s for s in r['singles'].values() if not s['不變']]
    if not bad:
        cause = '單句換都不變、合起來才變'
    elif all((s['讀法同DeepSeek'] for s in bad)):
        cause = '程式讀法跟 DeepSeek 同字仍變（上下文）'
    else:
        b0 = next((s for s in bad if not s['讀法同DeepSeek']))
        cause = b0['差'] + '｜' + b0['構式']
    if kind == '變拒':
        cause = why_kind(r['why1']) + '｜' + cause
    return (kind, cause)

def main():
    global OUT, 對齊開, 時點開
    t0 = time.time()
    for x in sys.argv:
        if x.startswith('--守門='):
            G4.模式 = x.split('=', 1)[1]
    if '--句型' in sys.argv:
        import 句型標記 as T6
        T6.掛上(K)
        T6.開 = True
    if '--速率' in sys.argv:
        K.開關['速率'] = True
    if '--對齊' in sys.argv:
        對齊開 = True
        OUT = K.OUTD / ('逐句混合_對齊' + ('' if G4.模式 == 'off' else '_守門' + G4.模式) + ('_速率' if K.開關['速率'] else ''))
    for x in sys.argv:
        if x.startswith('--輸出='):
            OUT = K.OUTD / x.split('=', 1)[1]
    OUT.mkdir(parents=True, exist_ok=True)
    A.US = A.unitset()
    K.MIN_PREC = 0.7
    Z.省略開 = False
    D = K.load()
    DS = K.load(K.OUTD / '資料_標準.json')
    ids = sorted(D, key=lambda s: int(s.split('-')[1]))
    tr, te = K.split_ids(ids)
    trs = set(tr)
    lab = {p: DS[p]['行'] for p in ids}
    F = {p: K.features_problem(D[p], lab[p]) for p in ids}
    R = K.train_reader(D, tr, lab, F)
    print('讀題器', len(R.rules), f'{time.time() - t0:.0f}s', flush=True)
    res = {'作者': K.WHO, '日期': '2026-11-27', '門檻': 0.7, '規則數': len(R.rules), '名字對齊': 對齊開, '時點now': 時點開, '取代守門': G4.模式, '速率構式': K.開關['速率'], '說明': '基準＝DeepSeek 原讀法（原子句對齊）整題答案；混合＝讀得出的事實句換程式讀法、其餘留 DeepSeek。'}
    tot = {'學': collections.Counter(), '驗': collections.Counter()}
    kinds = collections.defaultdict(collections.Counter)
    cons = collections.defaultdict(collections.Counter)
    bad_ex = []
    ex = None
    for pid in ids:
        d = D[pid]
        part = '學' if pid in trs else '驗'
        r = mix_problem(d, R)
        ok0 = same(r['v0'], d['標答'])
        c = tot[part]
        c['題'] += 1
        c['DeepSeek讀對'] += ok0
        if not ok0:
            continue
        c['事實句'] += r['事實句']
        c['程式取代句'] += r['換']
        c['有取代的題'] += r['換'] > 0
        c['全部事實句都程式讀'] += r['換'] == r['事實句']
        k, cause = classify(r)
        c[k] += 1
        if r['換'] and k == '不變':
            c['有取代且不變'] += 1
        if k != '不變':
            kinds[part][k + '｜' + cause] += 1
            kinds[part + '粗'][k + '｜' + cause.split('｜')[-2 if cause.count('｜') >= 1 else 0]] += 1
            if len(bad_ex) < 12:
                bad_ex.append({'題號': pid, '判': k, '原因': cause, 'DeepSeek答': A.fstr(r['v0']), '混合答或理由': A.fstr(r['v1']) if r['v1'] is not None else r['why1'], '換掉的句': [{'句號': n, **s} for n, s in r['singles'].items()], '逐句': r['逐句']})
        for n, s in r['singles'].items():
            cc = cons[s['構式']]
            cc['句'] += 1
            cc['單句代換不變'] += s['不變']
            cc['讀法同DeepSeek'] += s['讀法同DeepSeek']
            cc['驗收集句'] += part == '驗'
            cc['驗收集不變'] += part == '驗' and s['不變']
        if ex is None and part == '驗' and (k == '不變') and (0 < r['換'] < r['事實句']) and (r['事實句'] >= 3):
            ex = {'題號': pid, '原題': d['q'], '逐句': r['逐句'], '問句': d['句'][r['qn'] - 1], '問句讀法（DeepSeek）': [A.render(x) for x in d['行'].get(r['qn'], [])], 'DeepSeek答': A.fstr(r['v0']), '混合答': A.fstr(r['v1']), '標答': A.fstr(d['標答'])}
    for part, c in tot.items():
        c = dict(c)
        c['取代比例（句）'] = round(c.get('程式取代句', 0) / max(c.get('事實句', 1), 1), 4)
        c['整題不變率'] = round(c.get('不變', 0) / max(c.get('DeepSeek讀對', 1), 1), 4)
        c['有取代的題裡不變率'] = round(c.get('有取代且不變', 0) / max(c.get('有取代的題', 1), 1), 4)
        res[f'1492題（{part}習集）' if part == '學' else '1492題（驗收集）'] = c
        res[f'變的題原因（{part}，粗分）'] = dict(kinds[part + '粗'].most_common())
        res[f'變的題原因（{part}，含構式）'] = dict(kinds[part].most_common(40))
    allc = tot['學'] + tot['驗']
    res['1492題（合計）'] = {'DeepSeek讀對': allc['DeepSeek讀對'], '事實句': allc['事實句'], '程式取代句': allc['程式取代句'], '取代比例（句）': round(allc['程式取代句'] / max(allc['事實句'], 1), 4), '整題不變': allc['不變'], '變錯': allc['變錯'], '變拒': allc['變拒'], '整題不變率': round(allc['不變'] / max(allc['DeepSeek讀對'], 1), 4), '全部事實句都程式讀的題': allc['全部事實句都程式讀']}
    rows = []
    for cls, cc in cons.items():
        rows.append({'構式': cls, '句': cc['句'], '單句代換不變率': round(cc['單句代換不變'] / cc['句'], 3), '讀法同DeepSeek率': round(cc['讀法同DeepSeek'] / cc['句'], 3), '驗收集句': cc['驗收集句'], '驗收集不變率': round(cc['驗收集不變'] / cc['驗收集句'], 3) if cc['驗收集句'] else None})
    rows.sort(key=lambda x: -x['句'])
    sent_tot = sum((x['句'] for x in rows))
    sent_ok = sum((cons[x['構式']]['單句代換不變'] for x in rows))
    res['單句代換（全部讀出句）'] = {'句': sent_tot, '不變': sent_ok, '不變率': round(sent_ok / max(sent_tot, 1), 4)}
    safe = [x for x in rows if x['句'] >= 5 and x['單句代換不變率'] >= 0.95]
    res['可放心交給程式的構式（句≥5、單句不變率≥95%）'] = {'構式數': len(safe), '涵蓋句': sum((x['句'] for x in safe)), '清單': safe[:40]}
    res['各構式（依句數）'] = rows[:80]
    allow = {c for c, cc in cons.items() if cc['句'] - cc['驗收集句'] >= 5 and (cc['單句代換不變'] - cc['驗收集不變']) / (cc['句'] - cc['驗收集句']) >= 0.95}
    pc = collections.Counter()
    for pid in te:
        d = D[pid]
        r = mix_problem(d, R, allow)
        if not same(r['v0'], d['標答']):
            continue
        pc['題'] += 1
        pc['事實句'] += r['事實句']
        pc['程式取代句'] += r['換']
        k, _ = classify(r)
        pc[k] += 1
    pc = dict(pc)
    pc['取代比例（句）'] = round(pc.get('程式取代句', 0) / max(pc.get('事實句', 1), 1), 4)
    pc['整題不變率'] = round(pc.get('不變', 0) / max(pc.get('題', 1), 1), 4)
    res['放行表（學習集定、驗收集量）'] = {'構式數': len(allow), '構式': sorted(allow), '驗收集': pc}
    print('放行表', len(allow), pc, flush=True)
    res['例'] = ex
    res['變的題例'] = bad_ex
    print(json.dumps({k: v for k, v in res.items() if k.startswith(('1492', '單句', '變的題原因'))}, ensure_ascii=False, indent=1), flush=True)
    V = K.load_variants()
    vds = json.loads(VDS.read_text(encoding='utf-8'))
    vc = collections.Counter()
    vk = collections.Counter()
    vp = collections.Counter()
    vex = None
    for r in V:
        x = vds.get(r['id'])
        if not x or not x.get('lines'):
            vc['沒有 DeepSeek 讀法'] += 1
            continue
        sents = K.sentences(r['q'])
        by = K.parse_lines(x['lines'])
        qns = [n for n, L in by.items() if any((ps and ps[0] == 'ask' for ps in L))]
        if not qns or max(by) > len(sents):
            vc['句號對不上'] += 1
            continue
        qn = qns[0]
        by = {n: list(v) for n, v in by.items()}
        v0, _ = solve(sents, by)
        gold = A.frac(r['答'])
        tag = r['型']
        vc[tag + '題'] += 1
        ok0 = same(v0, gold)
        vc[tag + 'DeepSeek讀對'] += ok0
        names = A.problem_names(sents)
        atoms_by = {}
        for n, s in enumerate(sents, 1):
            atoms_by[n] = [s] if n == qn or K.is_q(s) else [a['text'] for a in Z.解壓(s)]
        flat = [a for n in sorted(atoms_by) for a in atoms_by[n]]
        K.docs(flat)
        ctx = K.Ctx(frozenset(names))
        mix = dict(by)
        pmix = dict(by)
        per = []
        nf = nrep = 0
        for n, s in enumerate(sents, 1):
            if n == qn:
                continue
            nf += 1
            gots = []
            gok = []
            for a in atoms_by[n]:
                f = K.特徵(a, ctx)
                g, _ = R.read(f)
                if g is not None and (對齊開 or 時點開):
                    g, _ = align(g, a, vocab_of(by, n), names)
                ctx.see(f, g or [])
                gots.append(g)
                gok.append(g is not None and f['鍵']['類'] in allow)
            if all(gok):
                pm, _ = G4.合併([ps for g in gots for ps in g], by.get(n, []), s, names)
                if pm is not None:
                    pmix[n] = pm
            if all((g is not None for g in gots)):
                mm, _ = G4.合併([ps for g in gots for ps in g], by.get(n, []), s, names)
            if all((g is not None for g in gots)) and mm is not None:
                mix[n] = mm
                nrep += 1
                per.append({'句號': n, '句': s, '來源': '程式', '讀': [A.render(p) for p in mix[n]]})
            else:
                per.append({'句號': n, '句': s, '來源': 'DeepSeek', '讀': [A.render(p) for p in by.get(n, [])]})
        v1, why1 = solve(sents, mix)
        if not ok0:
            continue
        vp[tag + '題'] += 1
        vp[tag + '程式取代句'] += sum((1 for n in pmix if n != qn and pmix[n] is not by.get(n)))
        vp[tag + '事實句'] += nf
        vp[tag + ('不變' if same(solve(sents, pmix)[0], v0) else '變')] += 1
        vc[tag + '事實句'] += nf
        vc[tag + '程式取代句'] += nrep
        if same(v1, v0):
            vc[tag + '不變'] += 1
            if vex is None and 0 < nrep < nf and (tag == 'a'):
                vex = {'id': r['id'], 'q': r['q'], '逐句': per, '問句讀法（DeepSeek）': [A.render(p) for p in by[qn]], 'DeepSeek答': A.fstr(v0), '混合答': A.fstr(v1), '答': r['答']}
        else:
            k = '變拒' if v1 is None else '變錯'
            vc[tag + k] += 1
            vk[k + '｜' + (why_kind(why1) if v1 is None else '答案變')] += 1
    vres = dict(vc)
    for t in ('a', 'b'):
        vres[t + '取代比例（句）'] = round(vc[t + '程式取代句'] / max(vc[t + '事實句'], 1), 4)
        vres[t + '整題不變率'] = round(vc[t + '不變'] / max(vc[t + 'DeepSeek讀對'], 1), 4)
    vres['變的原因'] = dict(vk.most_common())
    res['251變形題（按原句換；DeepSeek讀對的才算）'] = vres
    res['251變形題（只換放行表構式）'] = dict(vp)
    res['變形題例'] = vex
    res['秒'] = round(time.time() - t0)
    (OUT / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(vres, ensure_ascii=False, indent=1))
    print('秒', res['秒'])
if __name__ == '__main__':
    main()
