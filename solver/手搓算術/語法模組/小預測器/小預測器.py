# -*- coding: utf-8 -*-
from __future__ import annotations
import hashlib
import json
import re
import sys
import time
import zlib
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
INFO = HERE.parent / '資訊句'
sys.path.insert(0, str(INFO))
if str(HERE.parent) not in sys.path:
    sys.path.append(str(HERE.parent))
import 題文正規
WHO = 'Claude子代理-#353小預測器'
OUT = HERE / 'result.json'
MODEL = HERE / '模型.npz'
V5_LINES = INFO / '探索模式全量_探索_W70全量_v5_B10語意守門_20261126.json'
V5_JUDGE = INFO / '探索模式全量_判分_W70全量_v5_B10語意守門_20261126.json'
SIDE352 = INFO / '填表讀題' / '352_GPT匯出.json'
CACHE352 = INFO / '填表讀題' / '第2輪_初始快取.json'
Q_SRC = [Path('__internal__/視窗AI(APP)用\\TRAIN未解_開發題_W70_20261125.jsonl')]
W70 = Path('__internal__/gold-wave70-final18.json')
DIM = 1 << 15
LINE_RE = re.compile('^(.*?\\.)\\s+"(.*)"\\s+#(\\d+)\\s*$')

def 範圍():
    import 範圍守門 as G
    return G

def base_id(pid):
    return re.sub('-v\\d+$', '', pid)

def is_val(pid):
    return int(hashlib.md5(base_id(pid).encode()).hexdigest(), 16) % 5 == 0

def toks(s):
    return re.findall('[a-z]+|\\d+(?:[.,/:]\\d+)*|[$%]', s.lower())

def hfeat(names):
    return sorted({zlib.crc32(n.encode()) % DIM for n in names})

def text_feats(s, pre='w'):
    t = toks(s)
    t2 = ['#' if re.match('\\d', x) else x for x in t]
    f = [f'{pre}:{x}' for x in t2] + [f'{pre}2:{a}_{b}' for a, b in zip(t2, t2[1:])]
    return f + ['bias']

class Softmax:

    def __init__(self, k, dim=DIM, l2=0.0001):
        self.k, self.dim, self.l2 = (k, dim, l2)
        self.W = np.zeros((dim, k), dtype=np.float32)

    def _X(self, F):
        rows = np.repeat(np.arange(len(F)), [len(f) for f in F])
        cols = np.concatenate([np.array(f, dtype=np.int64) for f in F]) if F else np.zeros(0, np.int64)
        return (rows, cols)

    def logits(self, F):
        rows, cols = self._X(F)
        Z = np.zeros((len(F), self.k), dtype=np.float32)
        np.add.at(Z, rows, self.W[cols])
        return Z

    def proba(self, F):
        Z = self.logits(F)
        Z -= Z.max(1, keepdims=True)
        P = np.exp(Z)
        return P / P.sum(1, keepdims=True)

    def fit(self, F, Y, epochs=300, lr=0.05, w=None):
        rows, cols = self._X(F)
        Y = np.asarray(Y, dtype=np.float32)
        w = np.ones(len(F), np.float32) if w is None else np.asarray(w, np.float32)
        m = np.zeros_like(self.W)
        v = np.zeros_like(self.W)
        for t in range(1, epochs + 1):
            P = self.proba(F)
            G = (P - Y) * w[:, None] / w.sum()
            g = np.zeros_like(self.W)
            np.add.at(g, cols, G[rows])
            g += self.l2 * self.W
            m = 0.9 * m + 0.1 * g
            v = 0.999 * v + 0.001 * g * g
            self.W -= lr * (m / (1 - 0.9 ** t)) / (np.sqrt(v / (1 - 0.999 ** t)) + 1e-08)
        return self

def load_v5():
    G = 範圍()
    judge = dict(json.loads(V5_JUDGE.read_text(encoding='utf-8'))['題'])
    ex352 = {base_id(k) for k in json.loads(SIDE352.read_text(encoding='utf-8'))['題']}
    out, skip = ({}, Counter())
    for x in json.loads(V5_LINES.read_text(encoding='utf-8'))['題']:
        pid = x['id']
        if judge.get(pid, {}).get('探索') != '對':
            continue
        if not G.可用(pid):
            skip['範圍守門'] += 1
            continue
        if pid in ex352:
            skip['#352 題'] += 1
            continue
        out[pid] = x.get('lines') or []
    return (out, dict(skip))

def load_q():
    q = {}
    for p in Q_SRC:
        for s in p.read_text(encoding='utf-8').split('\n'):
            if s.strip():
                r = json.loads(s)
                q[r['id']] = r['question']
    for k, v in json.loads(W70.read_text(encoding='utf-8'))['datasets']['GSM8K-train']['answered'].items():
        q.setdefault(k, v['q'])
    return q

def parse_lines(lines):
    out = []
    for l in lines:
        m = LINE_RE.match(l)
        if m:
            out.append((m.group(1), m.group(2), int(m.group(3))))
    return out
A_TYPES = ['times', 'more', 'less', 'part', 'sum', 'product', 'diff', 'left', 'split', 'per', 'convert', 'same']

def fact_type(f):
    head = f.split('(', 1)[0]
    if head in ('ask', 'unread', 'default'):
        return None
    body = f[len(head):]
    hasref = '?' in body or 'ref(' in body
    if head == 'times':
        return 'times'
    if head == 'differ':
        return 'less' if re.search(',\\s*-\\s*[\\d(]', body) else 'more'
    if head in ('share', 'subset') or re.search('share\\(|\\d+/100', body):
        return 'part'
    if head == 'convert' or 'convert(' in body:
        return 'convert'
    if head == 'partof' or ('add(' in body and hasref):
        return 'sum'
    if re.search('mul\\(\\s*[\\d/.]+\\s*,\\s*(ref|have|rate|price)\\(', body):
        return 'times'
    if re.search('mul\\(\\s*(ref|have|rate|price|duration|quantity)\\(', body):
        return 'product'
    if re.search('div\\(', body) and hasref:
        return 'split'
    if re.search('sub\\(', body) and hasref:
        return 'diff'
    if head == 'change' and 'neg(' in body and hasref:
        return 'left'
    if head in ('rate', 'each', 'price') and hasref:
        return 'per'
    if head == 'have' and hasref and re.match('\\(\\s*[^,]+,[^,]+,\\s*(ref|have)\\(', body):
        return 'same'
    return None

def build_a(v5):
    data = []
    for pid, lines in v5.items():
        by = defaultdict(set)
        txt = {}
        for f, s, n in parse_lines(lines):
            if f.startswith('ask('):
                continue
            t = fact_type(f)
            txt[n] = s
            if t:
                by[n].add(t)
        for n, ts in by.items():
            data.append({'pid': pid, 'n': n, 'text': txt[n], 'y': sorted(ts)})
    return data
REL2TYPE = [('times', 'times'), ('more than', 'more'), ('less than', 'less'), ('part', 'part'), ('sum of', 'sum'), ('product of', 'product'), ('diff of', 'diff'), ('left of', 'left'), ('split', 'split'), ('per', 'per'), ('convert', 'convert'), ('same as', 'same')]

def rel_type(rel):
    r = rel.strip().lower()
    for k, t in REL2TYPE:
        if r.startswith(k) or (k in ('times', 'more than', 'less than') and k in r):
            return t
    return None
A_KW = [('times', '\\b(times|twice|double|triple|half|thrice|as (many|much))\\b'), ('more', '\\bmore\\b'), ('less', '\\b(less|fewer)\\b'), ('part', '(%|percent|\\bof (the|his|her|their|them|it)\\b|fraction|/)'), ('left', '\\b(left|remain|remaining|rest)\\b'), ('sum', '\\b(total|altogether|in all|combined|together|sum)\\b'), ('per', '\\b(per|each|every|an hour|a day|a week)\\b'), ('split', '\\b(split|divide|share|equally)\\b')]

def a_rule(text, prior):
    low = ' ' + text.lower() + ' '
    hit = [t for t, rx in A_KW if re.search(rx, low)]
    rest = [t for t in prior if t not in hit]
    return hit + rest

def a_feats(text):
    return hfeat(text_feats(text))
NUM_RE = re.compile('\\$?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?(?::\\d+)?[a-zA-Z]{0,3}%?|\\$?\\.\\d+')

def _vals_in(facts):
    vs = set()
    for f in facts:
        if f.startswith(('unread(', 'ask(')):
            continue
        for m in re.finditer('(?<![\\w.])(\\d+(?:\\.\\d+)?(?:/\\d+)?)', f):
            try:
                vs.add(Fraction(m.group(1)))
            except (ValueError, ZeroDivisionError):
                pass
            if '/' in m.group(1):
                a, b = m.group(1).split('/')
                if b == '100':
                    vs.add(Fraction(int(a)))
    return vs

def num_val(tok):
    s = tok.lstrip('$').rstrip('%').replace(',', '')
    s = re.sub('[a-zA-Z]+$', '', s)
    if ':' in s:
        s = s.split(':')[0]
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def b_feats(q, m):
    tok = m.group(0)
    pre = toks(q[max(0, m.start() - 30):m.start()])[-3:]
    post = toks(q[m.end():m.end() + 30])[:3]
    shape = re.sub('\\d', '9', tok)
    f = [f'shape:{shape}', f"len:{len(re.sub('[^0-9]', '', tok))}", 'bias']
    f += [f'p{i}:{w}' for i, w in enumerate(reversed(pre))] + [f'n{i}:{w}' for i, w in enumerate(post)]
    f += [f'p:{w}' for w in pre] + [f'n:{w}' for w in post]
    v = num_val(tok)
    if v is not None and v.denominator == 1 and (1900 <= v <= 2100):
        f.append('yearlike')
    if ':' in tok:
        f.append('colon')
    if re.search('\\d[a-zA-Z]', tok):
        f.append('alnum')
    if q[m.end():m.end() + 1] == '-' or q[max(0, m.start() - 1):m.start()] == '-':
        f.append('hyphen')
    return hfeat(f)

def build_b(v5, Q):
    data = []
    for pid, lines in v5.items():
        q = Q.get(pid)
        if not q:
            continue
        vs = _vals_in([f for f, _, _ in parse_lines(lines)])
        for m in NUM_RE.finditer(q):
            v = num_val(m.group(0))
            if v is None:
                continue
            data.append({'pid': pid, 'tok': m.group(0), 'ctx': q[max(0, m.start() - 25):m.end() + 25], 'y': int(v in vs), 'f': b_feats(q, m)})
    return data

def b_rule(tok):
    v = num_val(tok)
    if ':' in tok or (re.search('\\d[a-zA-Z]', tok) and (not re.search('\\d(st|nd|rd|th|s|k|m)$', tok, re.I))):
        return 0
    if v is not None and v.denominator == 1 and (1900 <= v <= 2100):
        return 0
    return 1
PRON_START = re.compile('^(he|she|his|her)\\b', re.I)
NOTPERSON = set('monday tuesday wednesday thursday friday saturday sunday january february march april may june july august september october november december the if each every there this that'.split())

def build_d(v5, Q):
    data = []
    for pid, lines in v5.items():
        pl = parse_lines(lines)
        if not pl:
            continue
        sents = {}
        owners = defaultdict(list)
        for f, s, n in pl:
            sents[n] = s
            m = re.match('\\w+\\(\\s*([a-z][a-z ]*?)\\s*,', f)
            if m and (not f.startswith(('ask(', 'unread('))):
                owners[n].append(m.group(1))
        seq = []
        allown = {o for os_ in owners.values() for o in os_}
        for n in sorted(sents):
            s = sents[n]
            if PRON_START.match(s) and owners.get(n):
                cands = list(dict.fromkeys((w for _, w in seq)))
                gold = owners[n][0]
                if len(cands) >= 2 and gold in cands:
                    feats, info = ([], [])
                    pron = s.split()[0].lower()
                    for c in cands:
                        last = max((k for k, (_, w) in enumerate(seq) if w == c))
                        dist = len(seq) - 1 - last
                        cnt = sum((1 for _, w in seq if w == c))
                        prev = [w for nn, w in seq if nn == max((x for x, _ in seq))]
                        prev_subj = bool(prev) and prev[0] == c
                        ff = [f'dist:{min(dist, 4)}', f'cnt:{min(cnt, 3)}', f'first:{seq[0][1] == c}', f'prevsubj:{prev_subj}', f'rank:{min(cands.index(c), 3)}', f'dist_pron:{min(dist, 4)}_{pron}', f'prevsubj_pron:{prev_subj}_{pron}']
                        feats.append(hfeat(ff))
                        info.append({'c': c, 'dist': dist})
                    data.append({'pid': pid, 'n': n, 's': s, 'cands': cands, 'y': cands.index(gold), 'f': feats, 'info': info})
            for w in re.findall('\\b[A-Z][a-z]+\\b', s):
                if w.lower() in allown and w.lower() not in NOTPERSON:
                    seq.append((n, w.lower()))
    return data

def split(data):
    tr = [d for d in data if not is_val(d['pid'])]
    va = [d for d in data if is_val(d['pid'])]
    return (tr, va)

def run_a(v5):
    data = build_a(v5)
    tr, va = split(data)
    K = len(A_TYPES)

    def Y(ds):
        y = np.zeros((len(ds), K), np.float32)
        for i, d in enumerate(ds):
            for t in d['y']:
                y[i, A_TYPES.index(t)] = 1 / len(d['y'])
        return y
    m = Softmax(K).fit([a_feats(d['text']) for d in tr], Y(tr))
    P = m.proba([a_feats(d['text']) for d in va])
    prior = [t for t, _ in Counter((t for d in tr for t in d['y'])).most_common()]
    prior += [t for t in A_TYPES if t not in prior]

    def acc(rank_fn):
        h1 = h2 = 0
        for i, d in enumerate(va):
            r = rank_fn(i, d)
            h1 += r[0] in d['y']
            h2 += bool(set(r[:2]) & set(d['y']))
        return (round(h1 / len(va), 4), round(h2 / len(va), 4))
    model_rank = lambda i, d: [A_TYPES[j] for j in np.argsort(-P[i])]
    res = {'樣本': {'train': len(tr), 'val': len(va), '題': len({d['pid'] for d in data})}, '標籤分布': dict(Counter((t for d in data for t in d['y'])).most_common()), 'val_top1_top2': {'小模型': acc(model_rank), '多數類': acc(lambda i, d: prior), '關鍵字規則': acc(lambda i, d: a_rule(d['text'], prior))}}
    ext = ext352_rows()
    if ext:
        Pe = m.proba([a_feats(e['text']) for e in ext])

        def eacc(rank_fn):
            h1 = sum((rank_fn(i, e)[0] == e['y'] for i, e in enumerate(ext)))
            h2 = sum((e['y'] in rank_fn(i, e)[:2] for i, e in enumerate(ext)))
            return (round(h1 / len(ext), 4), round(h2 / len(ext), 4))
        res['#352判對表的列（外部）'] = {'列': len(ext), '標籤分布': dict(Counter((e['y'] for e in ext))), '小模型': eacc(lambda i, e: [A_TYPES[j] for j in np.argsort(-Pe[i])]), '多數類': eacc(lambda i, e: prior), '關鍵字規則': eacc(lambda i, e: a_rule(e['text'], prior))}
    ex = va[0]
    res['例'] = {'題號': ex['pid'], '句': ex['text'], '標籤': ex['y'], '預測top3': [(A_TYPES[j], round(float(P[0][j]), 3)) for j in np.argsort(-P[0])[:3]]}
    return (m, prior, res)

def ext352_rows():
    if not CACHE352.exists():
        return []
    side = json.loads(SIDE352.read_text(encoding='utf-8'))['題']
    cache = json.loads(CACHE352.read_text(encoding='utf-8'))
    out = []
    for k, r in cache.items():
        if r.get('判') != '對':
            continue
        sents = _clauses_plain(side[k]['q'])
        for line in r.get('回覆', '').splitlines():
            p = [x.strip() for x in line.split('|')]
            if len(p) < 7 or not p[0].startswith('S') or p[3] != '?':
                continue
            t = rel_type(p[6])
            txt = clause_text(sents, p[0])
            if t and txt:
                out.append({'pid': k, 'rid': p[0], 'text': txt, 'y': t})
    return out

def _clauses_plain(q):
    return 題文正規.切句(q.strip(), '舊前瞻句首')

def clause_text(sents, rid, t=None):
    if t is not None:
        ids = {c['id']: c['text'] for c in t['子句']}
        for k in range(len(rid), 1, -1):
            if rid[:k] in ids:
                return ids[rid[:k]]
        if rid.startswith('Q'):
            return t['Q']
        sents = sents or t['sents']
    m = re.match('S(\\d+)', rid)
    if m and int(m.group(1)) <= len(sents):
        return sents[int(m.group(1)) - 1]
    return None

def run_b(v5, Q):
    data = build_b(v5, Q)
    tr, va = split(data)
    m = Softmax(2).fit([d['f'] for d in tr], np.eye(2)[[d['y'] for d in tr]], w=[3.0 if d['y'] == 0 else 1.0 for d in tr])
    P = m.proba([d['f'] for d in va])
    pred = (P[:, 1] >= 0.5).astype(int)
    y = np.array([d['y'] for d in va])
    rule = np.array([b_rule(d['tok']) for d in va])

    def rep(p):
        tp0 = int(((p == 0) & (y == 0)).sum())
        return {'準確率': round(float((p == y).mean()), 4), '抓not-math': f'{tp0}/{int((y == 0).sum())}', '誤判not-math': int(((p == 0) & (y == 1)).sum())}
    ex = next((d for i, d in enumerate(va) if d['y'] == 0 and pred[i] == 0), va[0])
    return {'樣本': {'train': len(tr), 'val': len(va), 'not-math比例': round(1 - float(np.mean([d['y'] for d in data])), 4)}, '小模型': rep(pred), '多數類（全進算式）': rep(np.ones_like(y)), '規則（年份／冒號／黏字母）': rep(rule), '例': {'題號': ex['pid'], '數字': ex['tok'], '上下文': ex['ctx'], '標籤': ex['y']}, '標籤說明': '1＝這個數值出現在判對讀法的事實行（非 unread）；0＝沒寫進任何事實（含寫成別的值，如 half→1/2 不算這裡）'}

def run_d(v5, Q):
    data = build_d(v5, Q)
    tr, va = split(data)
    w = np.zeros(DIM, np.float32)
    m_, v_ = (np.zeros_like(w), np.zeros_like(w))
    for t in range(1, 301):
        g = np.zeros_like(w)
        for d in tr:
            s = np.array([w[f].sum() for f in d['f']])
            p = np.exp(s - s.max())
            p /= p.sum()
            p[d['y']] -= 1
            for f, pi in zip(d['f'], p):
                g[f] += pi / len(tr)
        g += 0.0001 * w
        m_ = 0.9 * m_ + 0.1 * g
        v_ = 0.999 * v_ + 0.001 * g * g
        w -= 0.05 * (m_ / (1 - 0.9 ** t)) / (np.sqrt(v_ / (1 - 0.999 ** t)) + 1e-08)
    hit = sum((int(np.argmax([w[f].sum() for f in d['f']]) == d['y']) for d in va))
    near = sum((int(min(range(len(d['cands'])), key=lambda i: d['info'][i]['dist']) == d['y']) for d in va))
    first = sum((int(d['y'] == 0) for d in va))
    n = max(len(va), 1)
    ex = va[0] if va else None
    return {'樣本': {'train': len(tr), 'val': len(va)}, '小模型': round(hit / n, 4), '最近提及': round(near / n, 4), '第一個人名': round(first / n, 4), '例': ex and {'題號': ex['pid'], '句': ex['s'], '候選': ex['cands'], '答': ex['cands'][ex['y']]}}

def cmd_訓練():
    t0 = time.time()
    v5, skip = load_v5()
    Q = load_q()
    ma, prior, ra = run_a(v5)
    np.savez_compressed(MODEL, W=ma.W, types=np.array(A_TYPES), prior=np.array(prior))
    rb = run_b(v5, Q)
    rd = run_d(v5, Q)
    res = load_out()
    res.update({'作者': WHO, '日期': '2026-11-28', '單': '#353 小預測器 v0', '標籤來源': f'v5 探索（W70 全量）判對 {len(v5)} 題的資訊句；範圍守門／#352 排除 {skip}；train/val 依題號 md5%5', 'a_relation型': ra, 'b_數字進不進算式': rb, 'd_代名詞指誰': rd, 'c_第2輪問哪格': '資料不夠：#352 第 2 輪（首缺格 vs A12）兩份題包還沒有回覆，0 個「問了哪格→後來救回」標籤；要 ≥150 題有第 2 輪結果（兩策略各 ≥75）才能訓', '訓練秒': round(time.time() - t0, 1)})
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: res[k] for k in ('a_relation型', 'b_數字進不進算式', 'd_代名詞指誰')}, ensure_ascii=False, indent=1)[:5000])

def load_out():
    return json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
_MODEL = None

def 建議relation(text, k=2):
    global _MODEL
    if _MODEL is None:
        z = np.load(MODEL)
        m = Softmax(len(z['types']))
        m.W = z['W']
        _MODEL = (m, [str(x) for x in z['types']])
    m, ty = _MODEL
    p = m.proba([a_feats(text)])[0]
    return [ty[j] for j in np.argsort(-p)[:k]]

def 開關():
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('小預測器_relation', 0)))
    except Exception:
        return False

def operand_cands(ty, rid, rows, t, cap=40):
    idx = [r['id'] for r in rows].index(rid)
    prior = [r['id'] for r in rows[:idx] if not r['id'].startswith('Q')][-5:]
    used = set(re.findall('\\bN\\d+\\b', ' '.join((' '.join(r['cells']) for r in rows))))
    ns = [x['id'] for x in t['數字'] if rid.startswith(x['子句']) or x['子句'].startswith(rid)]
    free = [x['id'] for x in t['數字'] if x['id'] not in used]
    nn = list(dict.fromkeys([n for n in ns if n not in used] + ns + free))[:4]
    P = list(reversed(prior))
    out = []
    if ty in ('times', 'more', 'less', 'part'):
        fmt = {'times': '{n} times {s}', 'more': '{n} more than {s}', 'less': '{n} less than {s}', 'part': 'part {n} of {s}'}[ty]
        out = [fmt.format(n=n, s=s) for n in nn for s in P]
    elif ty in ('sum', 'product'):
        for k in range(2, min(len(P), 4) + 1):
            for c in combinations(sorted(P, key=prior.index), k):
                out.append(f'{ty} of ' + ', '.join(c))
    elif ty == 'diff':
        out = [f'diff of {a}, {b}' for a in P for b in P if a != b]
    elif ty == 'left':
        for a in P:
            later = [s for s in prior if prior.index(s) > prior.index(a)]
            for k in range(1, min(len(later), 3) + 1):
                for c in combinations(later, k):
                    out.append(f'left of {a} after ' + ', '.join(c))
    elif ty == 'split':
        out = [f'split {a} among {n}' for a in P for n in nn] + [f'split {a} among {b}' for a in P for b in P if a != b]
    elif ty == 'per':
        out = [f'per {s}' for s in P]
    elif ty == 'convert':
        out = ['convert']
    elif ty == 'same':
        out = [f'same as {s}' for s in P]
    return out[:cap]

def cmd_接線():
    import 填表讀題 as T
    import 讀法修補 as Mx
    T.數字表v2 = True
    side = json.loads(SIDE352.read_text(encoding='utf-8'))
    cache = json.loads(CACHE352.read_text(encoding='utf-8'))
    G = 範圍()
    z = np.load(MODEL)
    prior = [str(x) for x in z['prior']]
    targets = {}
    for k, r in cache.items():
        if r.get('判') == '對':
            continue
        er = [e['列'] for e in r.get('錯') or [] if e['問'].startswith('number is ? but relation is empty')]
        if er and G.可用(base_id(k)):
            targets[k] = list(dict.fromkeys(er))
    print('目標題', len(targets), '列', sum((len(v) for v in targets.values())), flush=True)
    runs = 0
    t0 = time.time()
    log = {}

    def trial(k, assign):
        nonlocal runs
        info = side['題'][k]
        t = T.出表(info['q'])
        base = T.解析表(cache[k]['回覆'])
        keys = list(assign)
        combos = [[]]
        for rid in keys:
            combos = [c + [x] for c in combos for x in assign[rid]][:120]
        res = []
        for c in combos:
            rows = []
            for r in base:
                r2 = {'id': r['id'], 'cells': list(r['cells']) + ['-'] * max(0, 6 - len(r['cells'])), '原': r['原']}
                if r['id'] in keys:
                    r2['cells'][5] = c[keys.index(r['id'])]
                rows.append(r2)
            try:
                o = T.跑(t, rows, 覆蓋線=False)
            except Exception as e:
                o = {'status': '例外', 'value': None, '拒答原因': str(e)[:80]}
            runs += 1
            res.append((c, o['status'], o.get('value')))
        return res

    def policy(k, order_fn, name):
        t = T.出表(side['題'][k]['q'])
        orders = {rid: order_fn(rid, t)[:2] for rid in targets[k]}
        plans = [{rid: o[0] for rid, o in orders.items()}]
        for rid, o in orders.items():
            if len(o) > 1:
                p = dict(plans[0])
                p[rid] = o[1]
                plans.append(p)
        rows = T.解析表(cache[k]['回覆'])
        for p in plans:
            assign = {rid: operand_cands(ty, rid, rows, t) for rid, ty in p.items()}
            if any((not v for v in assign.values())):
                continue
            ok = [(c, v) for c, s, v in trial(k, assign) if s == 'ok']
            if ok:
                vals = {str(v) for _, v in ok}
                if len(vals) == 1:
                    return {'採': 'ok', '值': ok[0][1], '型': p, '候選': ok[0][0], '過的候選數': len(ok), 'top2': orders}
                return {'採': '歧義拒', '值': None, '型': p, '過的值': sorted(vals)[:6], 'top2': orders}
        return {'採': '沒過', '值': None, 'top2': orders}

    def model_order(rid, t):
        txt = clause_text(_clauses_plain(t['q']), rid, t) or ''
        return 建議relation(txt, k=len(A_TYPES))
    up = {}
    for k in targets:
        t = T.出表(side['題'][k]['q'])
        rows = T.解析表(cache[k]['回覆'])
        allc = {rid: [c for ty in A_TYPES for c in operand_cands(ty, rid, rows, t, cap=25)] for rid in targets[k]}
        if any((not v for v in allc.values())):
            up[k] = {'過': [], '卡': Counter({'沒候選': 1})}
            continue
        rs = trial(k, allc)
        up[k] = {'過': sorted({str(v) for c, s, v in rs if s == 'ok'}), '過的候選': [c for c, s, v in rs if s == 'ok'][:6], '卡': Counter((s for c, s, v in rs))}
    print('上限 完成', runs, '次', round(time.time() - t0), '秒', flush=True)
    pols = {'小預測器top2': model_order, '多數類top2': lambda rid, t: prior, '關鍵字規則top2': lambda rid, t: a_rule(clause_text(_clauses_plain(t['q']), rid, t) or '', prior)}
    for name, fn in pols.items():
        log[name] = {}
        for k in targets:
            log[name][k] = policy(k, fn, name)
        print(name, '完成', runs, '次', round(time.time() - t0), '秒', flush=True)
    S = Mx.setup()
    gold = S.X.load_gold()
    side351 = T._載351()
    summ = {}
    for name, per in log.items():
        c = Counter()
        for k, x in per.items():
            if x['採'] != 'ok':
                x['判'] = '拒'
            else:
                g = gold.get(side['題'][k]['題號']) if side['題'][k]['批'] != '變形' else side351['變形'][side['題'][k]['題號']]['標答']
                x['判'] = '對' if S.judge(x['值'], g) == '對' else '錯'
            c[x['判']] += 1
            c['採:' + x['採']] += 1
        summ[name] = dict(c)

    def g_of(k):
        i = side['題'][k]
        return gold.get(i['題號']) if i['批'] != '變形' else side351['變形'][i['題號']]['標答']
    upc = Counter()
    for k, x in up.items():
        x['有候選對'] = any((S.judge(v, g_of(k)) == '對' for v in x['過']))
        upc['有任一候選能過'] += bool(x['過'])
        upc['有候選算出標答'] += x['有候選對']
        upc['全部候選都過不了'] += not x['過']
    summ['上限（12型全試，不採用、只看有沒有）'] = dict(upc)
    summ['全部候選都過不了的題：候選跑完的狀態'] = dict(sum((Counter(x['卡']) for x in up.values() if not x['過']), Counter()))
    ex = next(((k, x) for k, x in log['小預測器top2'].items() if x.get('判') == '對'), None) or next(((k, x) for k, x in log['小預測器top2'].items() if x.get('採') != '沒過'), None)
    res = load_out()
    res['接線'] = {'說明': '類 a 接 #352（只量不開）：第 1 輪回覆重編（新編譯器＋v2 數字表）後仍有「number=? 又沒寫 relation」且整題沒判對的題；該列 relation 用 top-2 型 × 程式列舉運算元（N＝該子句數字，S＝前 5 列）代入，編譯→程式腦→守門；同一型組合裡有過的候選且值一致才採用，值不一致＝歧義拒。凍結後判分。', '團隊參數': '小預測器_relation＝0（預設關）', '目標': {'題': len(targets), '列': sum((len(v) for v in targets.values()))}, '結果': summ, '跑次': runs, '秒': round(time.time() - t0), '例': ex and {'題號': ex[0], **{a: b for a, b in ex[1].items()}}, '上限逐題': {k: {a: dict(b) if isinstance(b, Counter) else b for a, b in x.items()} for k, x in up.items() if x['過']}, '逐題': log}
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    print(json.dumps(res['接線']['例'], ensure_ascii=False, default=str)[:1500])
if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--訓練', action='store_true')
    ap.add_argument('--接線', action='store_true')
    a = ap.parse_args()
    if a.訓練:
        cmd_訓練()
    if a.接線:
        cmd_接線()
