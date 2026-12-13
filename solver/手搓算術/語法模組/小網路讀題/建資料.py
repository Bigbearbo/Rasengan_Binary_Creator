# -*- coding: utf-8 -*-
from __future__ import annotations
import collections
import json
import random
import re
import sys
from fractions import Fraction
from pathlib import Path
import spacy
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
sys.path.insert(0, str(HERE))
import 前端 as F
DETAIL = MOD / '讀法收割' / '收割_明細.jsonl'
EXAMPLES = MOD / '讀法收割' / '提示例句.jsonl'
SRC = MOD / '資訊句'
GOLD_FILE = Path('__internal__/視窗AI(APP)用\\TRAIN未解_答案_離線驗收用_W70_20261125.jsonl')
UNS = Path('__internal__/視窗AI(APP)用\\TRAIN未解_開發題_W70_20261125.jsonl')
FACTS = ['have', 'change', 'transfer', 'differ', 'times', 'rate', 'price', 'partof', 'quantity', 'share', 'buy', 'cost', 'duration', 'sell', 'each']
ASKS = ['have', 'partof', 'differ', 'quantity']
CONCEPTS = ['none'] + FACTS + ['ask:' + a for a in ASKS] + ['unread']
SLOTS = ['無', '主體', '物', '值', '基準', '單位', '時點']
ROLES = {'have': ['主體', '物', '值', '時點'], 'change': ['主體', '物', '值', '時點'], 'transfer': ['主體', '基準', '物', '值', '時點'], 'differ': ['主體', '基準', '物', '值'], 'times': ['主體', '基準', '物', '值'], 'rate': ['主體', '物', '值', '單位'], 'price': ['物', '值', '單位'], 'partof': ['主體', '基準', '物'], 'quantity': ['值', '單位', '物'], 'share': ['主體', '物', '值'], 'buy': ['主體', '物', '值', '基準'], 'sell': ['主體', '物', '值', '基準'], 'cost': ['主體', '物', '值'], 'duration': ['主體', '物', '值', '單位'], 'each': ['主體', '物', '值']}
RESERVED = {'?', '-', '—', 'start', 'now', 'previous', 'original', 't1', 't2', 't3', 'end', 'later', 'all', 'item'}
USD = {'$', 'dollar', 'money', 'buck'}

def parse_expr(s):
    s = s.strip().rstrip('.').strip()
    pos = 0

    def ws():
        nonlocal pos
        while pos < len(s) and s[pos] == ' ':
            pos += 1

    def item():
        nonlocal pos
        ws()
        if pos < len(s) and s[pos] == '[':
            pos += 1
            lst = []
            while True:
                ws()
                if pos < len(s) and s[pos] == ']':
                    pos += 1
                    break
                lst.append(item())
                ws()
                if pos < len(s) and s[pos] == ',':
                    pos += 1
            return {'list': lst}
        if pos < len(s) and s[pos] == '"':
            e = s.index('"', pos + 1)
            t = s[pos + 1:e]
            pos = e + 1
            return {'atom': '"' + t + '"'}
        st = pos
        depth = 0
        while pos < len(s):
            c = s[pos]
            if c == '(':
                name = s[st:pos].strip()
                pos += 1
                args = []
                while True:
                    ws()
                    if pos < len(s) and s[pos] == ')':
                        pos += 1
                        break
                    args.append(item())
                    ws()
                    if pos < len(s) and s[pos] == ',':
                        pos += 1
                return {'f': name, 'args': args}
            if c in ',)]':
                break
            pos += 1
        return {'atom': s[st:pos].strip()}
    try:
        return item()
    except Exception:
        return None

def frac(x):
    try:
        return Fraction(str(x).replace(',', ''))
    except Exception:
        return None

def atoms_of(node):
    if node is None:
        return []
    if 'atom' in node:
        return [node['atom']]
    if 'list' in node:
        return [a for x in node['list'] for a in atoms_of(x)]
    return [a for x in node['args'] for a in atoms_of(x)]

def concept_of(node):
    if node is None or 'f' not in node:
        return ('unread', None, 0)
    f = node['f']
    if f == 'ask':
        inner = node['args'][0] if node['args'] else None
        if inner and inner.get('f') in ASKS:
            return ('ask:' + inner['f'], inner['args'], 0)
        return ('unread', None, 0)
    if f in FACTS:
        sign = 0
        if f == 'change' and len(node['args']) >= 3:
            v = node['args'][2]
            if v.get('f') == 'neg' or (frac(v.get('atom')) is not None and frac(v.get('atom')) < 0):
                sign = 1
        return (f, node['args'], sign)
    return ('unread', None, 0)

def match_atom(atom, toks, names):
    v = frac(atom)
    if v is not None:
        hits = []
        for i, t in enumerate(toks):
            tv = frac(t['值']) if t['值'] is not None else None
            if tv is None:
                continue
            pct = i + 1 < len(toks) and toks[i + 1]['原字'] in ('%',) or (i + 1 < len(toks) and toks[i + 1]['原形'] == 'percent')
            if tv == v or (pct and tv / 100 == v) or tv == -v:
                hits.append(i)
        return hits
    a = atom.strip('"').lower()
    if a in RESERVED or not a:
        return []
    if a == 'usd':
        return [i for i, t in enumerate(toks) if t['原字'] == '$' or t['原形'] in USD]
    words = set(re.split('[\\s_]+', a.replace('.', '')))
    hits = [i for i, t in enumerate(toks) if (t['原形'] in words or t['原字'].lower() in words) and t['原形'] not in ('the', 'a', 'an', 'of', 'and', 'in', 'to', 'for')]
    return hits

def label_clause(args, cname, toks, k_tok, names):
    roles = ROLES[cname.split(':')[-1]]
    lab = ['無'] * len(toks)
    nested = False
    for ai, node in enumerate(args[:len(roles)]):
        role = roles[ai]
        if node is None:
            continue
        if 'f' in node and node['f'] not in ('neg', 'price'):
            nested = True
        if 'f' in node and node['f'] == 'price' and (len(node['args']) >= 2):
            node = node['args'][1]
        if 'f' in node and node['f'] == 'neg':
            node = node['args'][0] if node['args'] else node
        for a in atoms_of(node) if 'list' in node or 'f' in node else [node['atom']]:
            hits = match_atom(a, toks, names)
            if 'f' in node and frac(a) is None:
                continue
            hits_in = [i for i in hits if toks[i]['子句'] == k_tok] or hits
            if not hits_in and frac(a) is None and (a.strip('"').lower() in names) and (role == '主體'):
                pr = [i for i, t in enumerate(toks) if t['原形'] in F.PRON and t['子句'] == k_tok]
                hits_in = pr[:1]
            for i in hits_in:
                if lab[i] == '無':
                    lab[i] = role
    return (lab, nested)

def load_sources(ids_files):
    gold = {}
    for line in GOLD_FILE.read_text(encoding='utf-8').split(chr(10)):
        if line.strip():
            d = json.loads(line)
            gold[d['id']] = str(d['answer'])
    uns = {}
    for line in UNS.read_text(encoding='utf-8').split(chr(10)):
        if line.strip():
            d = json.loads(line)
            uns[d['id']] = d['question']
    by_file = collections.defaultdict(set)
    for i, f in ids_files.items():
        by_file[f].add(i)
    out = {}
    for f, ids in by_file.items():
        d = json.loads((SRC / f).read_text(encoding='utf-8'))

        def walk(x, rid=None, g=None, q=None):
            if isinstance(x, dict):
                rid = x.get('id', rid)
                g = x.get('gold', g)
                q = x.get('q', q) or x.get('question', q)
                if rid in ids and q and (rid not in out):
                    out[rid] = {'q': q, 'gold': str(g) if g is not None else gold.get(rid)}
                for k, v in x.items():
                    if k not in ('lines', 'rows'):
                        walk(v, rid, g, q)
            elif isinstance(x, list):
                for v in x:
                    walk(v, rid, g, q)
        walk(d)
    for i in ids_files:
        if i not in out and i in uns:
            out[i] = {'q': uns[i], 'gold': gold.get(i)}
        if i in out and out[i]['gold'] is None:
            out[i]['gold'] = gold.get(i)
    return out

def main():
    rows = [json.loads(x) for x in DETAIL.read_text(encoding='utf-8').split(chr(10)) if x.strip()]
    ids_files = {}
    for r in rows:
        ids_files.setdefault(r['題號'], r['檔'])
    src = load_sources(ids_files)
    lines_by = collections.defaultdict(list)
    for r in rows:
        lines_by[r['題號'], r['號']].append(r)
    nlp = spacy.load('en_core_web_sm')
    stat = collections.Counter()
    probs = []
    for pid in sorted(ids_files, key=lambda x: int(x.split('-')[1])):
        if pid not in src or src[pid]['gold'] is None:
            stat['缺題目或標答'] += 1
            continue
        P = F.problem(nlp, pid, src[pid]['q'])
        names = set(P['人名'])
        samples = []
        for row in P['列']:
            toks = row['tok']
            n = row['n']
            harvested = lines_by.get((pid, n), [])
            if harvested and harvested[0]['原句'].strip() != row['原句'].strip():
                stat['原句對不上'] += 1
            infos = [l for h in harvested for l in h['資訊句']]
            nk = max(1, row['子句數'])
            per_k = collections.defaultdict(list)
            for l in infos:
                node = parse_expr(l)
                c, args, sign = concept_of(node)
                score = collections.Counter()
                for a in atoms_of(node):
                    for i in match_atom(a, toks, names):
                        score[toks[i]['子句']] += 1
                if c.startswith('ask:'):
                    qk = [t['子句'] for t in toks if t['原形'] in ('how', 'what', 'which')]
                    if qk:
                        score[qk[0]] += 3
                k = score.most_common(1)[0][0] if score else 0
                if k < 0:
                    k = 0
                per_k[k].append((l, c, args, sign))
                stat['行'] += 1
            for k in range(nk):
                got = per_k.get(k, [])
                if not got:
                    samples.append({'n': n, 'k': k, '概念': 'none', '符號': 0, '槽': ['無'] * len(toks), '行': None, '巢狀': False})
                    stat['none子句'] += 1
                    continue
                l, c, args, sign = got[0]
                same = [g for g in got if g[1] == c]
                stat['丟行'] += len(got) - len(same)
                stat['同概念多行併入'] += len(same) - 1
                if args is not None and c != 'unread':
                    lab, nested = (['無'] * len(toks), False)
                    for g in same:
                        lb, ns = label_clause(g[2], c, toks, k, names)
                        nested |= ns
                        lab = [a if a != '無' else b for a, b in zip(lab, lb)]
                    l = ' '.join((g[0] for g in same))
                else:
                    lab, nested = (['無'] * len(toks), False)
                stat['巢狀'] += nested
                stat['子句:' + c] += 1
                samples.append({'n': n, 'k': k, '概念': c, '符號': sign, '槽': lab, '行': l, '巢狀': nested})
        P['樣本'] = samples
        P['gold'] = src[pid]['gold']
        P['收割行'] = {str(n): [l for h in lines_by.get((pid, n), []) for l in h['資訊句']] for n in range(1, len(P['句']) + 1)}
        probs.append(P)
    ex_ids = {json.loads(x)['題號'] for x in EXAMPLES.read_text(encoding='utf-8').split(chr(10)) if x.strip()}
    ids = [p['id'] for p in probs]
    pool = [i for i in ids if i not in ex_ids]
    rnd = random.Random(1126)
    ev = set(rnd.sample(pool, round(0.2 * len(ids))))
    rest = [i for i in ids if i not in ev]
    va = set(random.Random(1127).sample(rest, round(0.1 * len(rest))))
    for p in probs:
        p['切'] = '驗收' if p['id'] in ev else '調參' if p['id'] in va else '訓練'
    stat.update({'題': len(probs), '驗收題': len(ev), '調參題': len(va), '訓練題': len(probs) - len(ev) - len(va), '提示例句題號': len(ex_ids)})
    meta = {'概念': CONCEPTS, '槽': SLOTS, '統計': dict(stat), '說明': __doc__.split('\n')[0]}
    (HERE / '資料.json').write_text(json.dumps({'meta': meta, '題': probs}, ensure_ascii=False), encoding='utf-8')
    (HERE / '驗收題.jsonl').write_text(''.join((json.dumps({'id': p['id'], 'question': p['q']}, ensure_ascii=False) + '\n' for p in probs if p['切'] == '驗收')), encoding='utf-8')
    print(json.dumps(dict(stat), ensure_ascii=False, indent=0))
if __name__ == '__main__':
    main()
