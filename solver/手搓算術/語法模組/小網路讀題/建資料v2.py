# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import hashlib
import json
import random
import re
import sys
from fractions import Fraction
from pathlib import Path
import spacy
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
SRC = MOD / '資訊句'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SRC))
import 前端 as F
import 建資料 as B1
import 讀題_LLM as R
import 程式腦
import 讀題_提示v7 as V7
V5_FULL = SRC / '探索模式全量_正式_W70全量_v5_B10語意守門_20261126.json'
WIN = Path('__internal__/視窗AI(APP)用\\視窗DeepSeek試讀')
CODEX_CARDS = Path(sys.argv[sys.argv.index('--codex') + 1]) if '--codex' in sys.argv else None
OUT = HERE / '資料v2.json'
TARGETS = [re.match('(\\w+)', t).group(1) for t in V7.ASK_TARGETS]
FACTS = B1.FACTS
CONCEPTS = ['none'] + FACTS + ['ask', 'unread']
SLOTS = B1.SLOTS
ASK_ROLES = {'have': ['主體', '物', '值', '時點'], 'partof': ['主體', '基準', '物'], 'differ': ['主體', '基準', '物', '值'], 'quantity': ['值', '單位', '物'], 'shortfall': ['主體', '物'], 'cost': ['主體', '物', '值'], 'revenue': ['主體'], 'profit': ['主體'], 'worth': ['主體', '物'], 'output': ['主體', '單位'], 'age': ['主體'], 'subset': ['主體', '物'], 'lost': ['主體', '物'], 'split': ['值', '值', '物', '主體'], 'chance': ['物'], 'duration': ['主體', '物', '值', '單位'], 'area': ['物'], 'each': ['主體', '物', '值'], 'goal': ['主體', '物', '值'], 'share': ['主體', '值', '值']}
for t, r in ASK_ROLES.items():
    B1.ROLES['ask_' + t] = r

def concept_of(node):
    if node is None or 'f' not in node:
        return ('unread', None, 0, None)
    f = node['f']
    if f == 'ask':
        inner = node['args'][0] if node['args'] else None
        if inner and inner.get('f') in TARGETS:
            return ('ask', inner['args'], 0, inner['f'])
        return ('ask', None, 0, None)
    if f in FACTS:
        c, args, sign = B1.concept_of(node)
        return (c, args, sign, None)
    return ('unread', None, 0, None)

def norm_text(q):
    return re.sub('\\s+', ' ', q.lower()).strip()

def lines_from_reply(reply):
    out = collections.defaultdict(list)
    for x in R.last_attempt(reply or ''):
        m = R.LINE_RE.match(x)
        if m and m.group(2).strip().lower().rstrip('.') != 'skip':
            out[int(m.group(1))].append(m.group(2).strip().strip('`'))
    return out

def v5_source(qs, gold):
    h = {k: hashlib.sha1(v.encode()).hexdigest()[:10] for k, v in R.PROMPTS_V5.items()}
    d = json.loads(V5_FULL.read_text(encoding='utf-8'))['題']
    out = {}
    for t in d:
        i = t['id']
        if t['final']['status'] != 'ok' or i not in gold:
            continue
        if R.to_frac(t['final']['value']) != R.to_frac(gold[i]):
            continue
        c = R.cache_get(f"{i}|A|{h['A']}")
        if c and (not c.get('err')):
            out[i] = lines_from_reply(c['reply'])
    return out

def window_source(qs, gold):
    from 混合入口 import 一讀
    res = {}
    for pack in [WIN] + sorted(WIN.glob('第*包'), key=lambda p: int(re.sub('\\D', '', p.name) or 0)):
        idf = pack / '題號.json'
        if not idf.exists():
            continue
        ids = json.loads(idf.read_text(encoding='utf-8'))
        reply = '\n'.join((f.read_text(encoding='utf-8') for f in sorted(pack.glob('3*回覆*.txt'))))
        parts = re.split('(?:^|\\n)[#=\\s]*題\\s*(\\d+)[^\\n]*', reply)
        blocks = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
        for k, pid in enumerate(ids, 1):
            txt = blocks.get(k, '')
            if not txt.strip() or pid not in qs:
                continue
            sents = R.sentences(qs[pid])
            objs, _ = R.build(sents, txt)
            try:
                r = 程式腦.solve(objs)
            except Exception:
                continue
            if r.get('status') != 'ok':
                continue
            if R.unused_literals(sents, objs, r['prefix']) or (R.ABLATE and R.unused_fact(objs, r['value'])) or Fraction(r['value']).denominator != 1:
                continue
            res[pid] = (r['value'], lines_from_reply(txt))
    return {i: ls for i, (v, ls) in res.items() if R.to_frac(v) == R.to_frac(gold.get(i))}

def harvest_source():
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    for x in B1.DETAIL.read_text(encoding='utf-8').split('\n'):
        if x.strip():
            r = json.loads(x)
            out[r['題號']][r['號']] += [l.rstrip('.') for l in r['資訊句']]
    return out

def samples_for(P, lines_by_n, stat):
    names = set(P['人名'])
    samples = []
    for row in P['列']:
        toks, n = (row['tok'], row['n'])
        nk = max(1, row['子句數'])
        per_k = collections.defaultdict(list)
        for l in lines_by_n.get(n, []):
            node = B1.parse_expr(l)
            c, args, sign, tgt = concept_of(node)
            score = collections.Counter()
            for a in B1.atoms_of(node):
                for i in B1.match_atom(a, toks, names):
                    score[toks[i]['子句']] += 1
            if c == 'ask':
                qk = [t['子句'] for t in toks if t['原形'] in ('how', 'what', 'which')]
                if qk:
                    score[qk[0]] += 3
            k = max(0, score.most_common(1)[0][0]) if score else 0
            per_k[k].append((l, c, args, sign, tgt))
            stat['行'] += 1
        for k in range(nk):
            got = per_k.get(k, [])
            if not got:
                samples.append({'n': n, 'k': k, '概念': 'none', '符號': 0, '槽': ['無'] * len(toks), '行': None, '巢狀': False, '目標': None})
                stat['none子句'] += 1
                continue
            l, c, args, sign, tgt = got[0]
            same = [g for g in got if g[1] == c and g[4] == tgt]
            stat['丟行'] += len(got) - len(same)
            lab, nested = (['無'] * len(toks), False)
            if args is not None and c != 'unread':
                cname = 'ask_' + tgt if c == 'ask' else c
                for g in same:
                    lb, ns = B1.label_clause(g[2], cname, toks, k, names)
                    nested |= ns
                    lab = [a if a != '無' else b for a, b in zip(lab, lb)]
                l = ' '.join((g[0] for g in same))
            elif c == 'ask':
                nested = True
                stat['ask整條算式（目標不學）'] += 1
            stat['巢狀'] += nested
            stat['子句:' + c] += 1
            if tgt:
                stat['目標:' + tgt] += 1
            samples.append({'n': n, 'k': k, '概念': c, '符號': sign, '槽': lab, '行': l, '巢狀': nested, '目標': tgt})
    return samples

def main():
    qs = {}
    for x in R.UNSOLVED.read_text(encoding='utf-8').split('\n'):
        if x.strip():
            r = json.loads(x)
            qs[r['id']] = r['question']
    gold = R.load_gold('未解')
    import v5全量 as V
    shadow = set(V.front1000())
    excluded = shadow | set(R.V5_EXAMPLE_IDS)
    stat = collections.Counter()
    v5 = v5_source(qs, gold)
    win = window_source(qs, gold)
    hv = harvest_source()
    stat.update({'來源v5答對': len(v5), '來源視窗DeepSeek答對': len(win), '來源v1收割': len(hv), 'v5答對在影子批': sum((i in shadow for i in v5))})
    src = {}
    for i, ls in hv.items():
        src[i] = ('v1收割', ls)
    for i, ls in win.items():
        src[i] = ('視窗DeepSeek', ls)
    for i, ls in v5.items():
        src[i] = ('v5', ls)
    src = {i: v for i, v in src.items() if i not in excluded and i in qs}
    codex_ids, codex_norm = (set(), set())
    if CODEX_CARDS and CODEX_CARDS.exists():
        for x in CODEX_CARDS.read_text(encoding='utf-8').split('\n'):
            if x.strip():
                c = json.loads(x)
                codex_ids.add(c['id'])
                codex_norm.add(norm_text(c.get('question', '')))
    stat['Codex卡題號跟標籤題重疊'] = sum((i in codex_ids or norm_text(qs[i]) in codex_norm for i in src))
    seen, keep = ({}, {})
    order = {'v5': 0, '視窗DeepSeek': 1, 'v1收割': 2}
    for i in sorted(src, key=lambda i: (order[src[i][0]], int(i.split('-')[1]))):
        k = norm_text(qs[i])
        if k in seen:
            stat['同文去重'] += 1
            continue
        seen[k] = i
        keep[i] = src[i]
    nlp = spacy.load('en_core_web_sm')
    probs = []
    for pid in sorted(keep, key=lambda x: int(x.split('-')[1])):
        P = F.problem(nlp, pid, qs[pid])
        P['樣本'] = samples_for(P, keep[pid][1], stat)
        P['來源'] = keep[pid][0]
        P['gold'] = str(gold.get(pid))
        P['標籤行'] = {str(n): ls for n, ls in keep[pid][1].items()}
        probs.append(P)
    stat.update(collections.Counter(('題來源:' + p['來源'] for p in probs)))
    ex1 = {json.loads(x)['題號'] for x in B1.EXAMPLES.read_text(encoding='utf-8').split('\n') if x.strip()}
    ids = [p['id'] for p in probs]
    pool = sorted((i for i in ids if i not in ex1))
    ev = set(random.Random(1126).sample(pool, round(0.2 * len(ids))))
    rest = sorted((i for i in ids if i not in ev))
    va = set(random.Random(1127).sample(rest, round(0.1 * len(rest))))
    for p in probs:
        p['切'] = '驗收' if p['id'] in ev else '調參' if p['id'] in va else '訓練'
    stat.update({'題': len(probs), '驗收題': len(ev), '調參題': len(va), '訓練題': len(probs) - len(ev) - len(va), '排除影子批與例題': len(excluded)})
    meta = {'概念': CONCEPTS, '槽': SLOTS, '目標': TARGETS, '統計': dict(stat), '說明': __doc__.split('\n')[0]}
    OUT.write_text(json.dumps({'meta': meta, '題': probs}, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(dict(stat), ensure_ascii=False, indent=0))
if __name__ == '__main__':
    main()
