# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter
from fractions import Fraction
import ast
import copy
import json
import operator
from pathlib import Path
import re
import sys
import time
HERE = Path(__file__).resolve().parent
SRC = HERE.parent
sys.path.insert(0, str(SRC))
import 缺口推薦v2 as G
import 重試受影響題 as RT
import 範圍守門
WHO = 'Claude子代理-#340自動放積木'
CARDS = HERE / '卡'
ISO = HERE / '隔離區'
CHECK = HERE / '驗收'
GSM_TRAIN = HERE / '資料' / 'gsm8k_train_官方.jsonl'
GSM_URL = 'https://raw.githubusercontent.com/openai/grade-school-math/master/grade_school_math/data/train.jsonl'
LAYERS = {'知識': '知識庫層', '句型': '讀題句型表', '組合': '程式腦組合層'}
EVENT = {'buy', 'transfer', 'change', 'repeat', 'split', 'sell', 'lost', 'mishap', 'subevent'}

def whitelist():
    import 解析
    w = set(解析.EN.values()) | set(解析.ZH.keys()) | {'wholeallocation'}
    return {x.lower() for x in w}

def heads(t):
    return [h.lower() for h in re.findall('([A-Za-z_]+)\\s*\\(', t)]

def card_actions(card):
    c = card.get('內容') or {}
    acts = []
    for s in c.get('句') or []:
        acts += list(s.get('動作') or [])
    if c.get('問'):
        acts.append(c['問']['動作'])
    if c.get('綁定'):
        acts.append(c['綁定'].get('問') or '')
    return acts

def place(card):
    why = []
    c = card.get('內容') or {}
    wl = whitelist()
    bad = sorted({h for a in card_actions(card) for h in heads(a) if h not in wl})
    if bad:
        return (None, [f'白名單外的動作 {bad}：需要新基本動作（核心層），v0 不自動放，交主線補積木'])
    if '選義' in c:
        lay = '知識'
    elif c.get('問') or c.get('綁定') or len(c.get('句') or []) > 1 or any((h in EVENT for a in card_actions(card) for h in heads(a))):
        lay = '組合'
    elif c.get('句'):
        lay = '句型'
    else:
        return (None, ['內容沒有 選義／句／問／綁定，放不進任何一層'])
    why.append(f'內容判定＝{lay}（{LAYERS[lay]}）')
    self_t = str(card.get('類型') or '')
    if self_t and (not self_t.startswith({'知識': '知識', '句型': '句型', '組合': '世界'}[lay])):
        why.append(f'提交者自報「{self_t}」與內容不符，照內容放')
    sig = card.get('缺口簽名')
    if sig:
        L = json.loads((SRC / '缺口清單_最新.json').read_text(encoding='utf-8'))['類']
        hit = [x for x in L if x['簽名'] == sig or x['簽名'].startswith(sig)]
        if hit and all((x['層'] == '守門' for x in hit)):
            return (None, why + [f'缺口簽名「{sig}」在守門層（程式刻意擋的多義），護欄：不補'])
        if hit:
            why.append(f"缺口簽名層＝{sorted({x['層'] for x in hit})}")
    return (lay, why)
NUMW = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'a': 1, 'an': 1}
TIMESW = {'twice': '2', 'double': '2', 'triple': '3', 'half': '1/2', 'half of': '1/2', 'three times': '3', 'four times': '4', 'five times': '5', 'two times': '2'}

def singular(w):
    w = w.lower().strip()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'sses', 'xes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def slot(kind, v):
    v = (v or '').strip()
    if kind == '名':
        return re.sub("[’']s$", '', v.split()[-1] if v.lower().startswith(('mr', 'mrs', 'ms', 'dr')) else v.split()[0]).lower()
    if kind == '名全':
        return re.sub("[’']s$", '', v).lower()
    if kind == '物':
        return ' '.join((singular(x) for x in v.split()))
    if kind in ('數', '負數'):
        x = v.replace('$', '').replace(',', '')
        x = str(NUMW.get(x.lower(), x))
        return '-' + x if kind == '負數' else x
    if kind == '倍':
        return TIMESW.get(v.lower(), v)
    return v

def fill(tmpl, env):

    def rep(m):
        k = m.group(1)
        if k not in env:
            raise KeyError(k)
        return str(env[k])
    return re.sub('\\{([^{}:]+)\\}', rep, tmpl)

def match_env(spec, text):
    m = re.search(spec['式'], text, re.I)
    if not m:
        return None
    env = {}
    for g, v in m.groupdict().items():
        if v is None:
            continue
        kind = (spec.get('槽') or {}).get(g, '')
        env[g] = slot(kind, v)
    for g, rule in (spec.get('正負') or {}).items():
        if env.get(rule['群'], '').lower() in rule['負']:
            env[g] = '-' + env[g]
    return env

def split_args(s):
    out, d, cur = ([], 0, '')
    for ch in s:
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
        if ch == ',' and d == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out

def top(body):
    m = re.match('^\\s*([A-Za-z_]+)\\s*\\((.*)\\)\\s*\\.?\\s*$', body)
    return (m.group(1).lower(), split_args(m.group(2))) if m else (None, [])

def rewrite(card, sents, reply):
    c = card.get('內容') or {}
    lines = G.R.last_attempt(reply)
    rows = []
    for x in lines:
        m = G.R.LINE_RE.match(x)
        rows.append((int(m.group(1)), m.group(2).strip()) if m else (None, x))
    hit = False
    env_all = {}
    plan = {}
    keep = {}
    if any((re.search(x, ' '.join(sents), re.I) for x in c.get('反式') or [])):
        return (reply, False)
    for spec in c.get('句') or []:
        for i, s in enumerate(sents, 1):
            env = match_env(spec, s)
            if env is None:
                continue
            try:
                plan[i] = plan.get(i, []) + [fill(a, env) for a in spec['動作']]
            except KeyError:
                continue
            if spec.get('模式') == '補':
                keep[i] = True
            env_all.update(env)
            hit = True
    if c.get('句') and (not hit):
        return (reply, False)
    if c.get('問'):
        q = c['問']
        qi = None
        for i in range(len(sents), 0, -1):
            env = match_env(q, sents[i - 1])
            if env is not None:
                qi = i
                break
        if qi is None:
            return (reply, False)
        try:
            plan[qi] = plan.get(qi, []) + [fill(q['動作'], {**env_all, **env})]
        except KeyError:
            return (reply, False)
        hit = True
    if c.get('綁定'):
        b = c['綁定']
        qi = None
        for i in range(len(sents), 0, -1):
            if re.search(b['問句式'], sents[i - 1], re.I):
                qi = i
                break
        if qi is None:
            return (reply, False)
        parsed = [(n, *top(body)) for n, body in rows if n is not None]
        least = b['速率'].get('至少', 2)
        R = [(n, h, a) for n, h, a in parsed if h == 'rate' and len(a) == 4 and (b['速率'].get('含無主體') or a[0] not in ('-', '—'))]
        groups = {}
        for n, h, a in R:
            groups.setdefault((a[1], a[3]), []).append(a)
        groups = {k: v for k, v in groups.items() if len({x[0] for x in v}) >= least and len(v) == len({x[0] for x in v})}
        if len(groups) != 1:
            return (reply, False)
        (num_u, den_u), rs = next(iter(groups.items()))
        tu = den_u if b.get('目標對') == '分母' else num_u
        T = [a for n, h, a in parsed if h == 'have' and len(a) >= 3 and (singular(a[1]) == singular(tu))]
        if len(T) != 1:
            return (reply, False)
        rate_terms = [f'rate({a[0]}, {a[1]}, ?, {a[3]})' for a in rs]
        s = rate_terms[0]
        for t in rate_terms[1:]:
            s = f"{b['合併']}({s}, {t})"
        tgt = f'have({T[0][0]}, {T[0][1]}, ?)'
        plan[qi] = [fill(b['問'], {'目標': tgt, '合併率': s})]
        drop = [] if least < 2 else [(n, body) for n, body in rows if n is not None and top(body)[0] == 'rate' and (top(body)[1][:1] in (['-'], ['—'])) and (singular(top(body)[1][1]) == singular(num_u))]
        rows = [r for r in rows if r not in drop]
        hit = True
    if not hit:
        return (reply, False)
    out, done = ([], set())
    for n, body in rows:
        if n in plan:
            if keep.get(n):
                out.append(f'#{n}: {body}')
            elif n not in done:
                out += [f'#{n}: {x}' for x in plan[n]]
                done.add(n)
            continue
        out.append(body if n is None else f'#{n}: {body}')
    for n in sorted(set(plan) - done):
        out += [f'#{n}: {x}' for x in plan[n]]

    def sigma(m):
        u = m.group(1).strip()
        hs = [top(re.sub('^#\\d+:\\s*', '', x)) for x in out]
        hs = [a for h, a in hs if h == 'have' and len(a) >= 3 and (singular(a[1]) == singular(u))]
        if not hs:
            raise KeyError(u)
        t = f'have({hs[0][0]}, {hs[0][1]}, ?)'
        for a in hs[1:]:
            t = f'add({t}, have({a[0]}, {a[1]}, ?))'
        return t
    try:
        out = [re.sub('\\{Σhave:([^{}]+)\\}', sigma, x) for x in out]
    except KeyError:
        return (reply, False)
    return ('\n'.join(out), True)

class mount_knowledge:

    def __init__(self, card):
        self.card = card

    def __enter__(self):
        if '選義' not in (self.card.get('內容') or {}):
            return self
        rs = G.B._rules()
        self.rid = self.card['id']
        rs[self.rid] = {'id': self.rid, '類型': '知識', '內容': {'種類': '選義', **self.card['內容']['選義']}, '開關': '開', '狀態': '未審', '依賴': []}
        return self

    def __exit__(self, *a):
        if getattr(self, 'rid', None):
            G.B._rules().pop(self.rid, None)
        return False

def knowledge_hit(card, sents):
    w = card['內容']['選義']['詞']
    return any((re.search(f'\\b{re.escape(w)}s?\\b', s, re.I) for s in sents))

def run_one(src, pid, sents, reads, card=None):
    trig = False
    if card is not None and '選義' not in (card.get('內容') or {}):
        new = []
        for v, rep in reads:
            r2, t = rewrite(card, sents, rep)
            trig |= t
            new.append((v, r2))
        reads = new
    elif card is not None:
        trig = knowledge_hit(card, sents)
    with mount_knowledge(card or {}):
        fin, bad, out = G.run_problem(src, pid, sents, reads)
    return ({'final': fin['status'], '值': fin.get('value'), '拒答原因': (bad or {}).get('拒答原因'), '資訊句': (out[0]['資訊句'] if out else [])[:20]}, trig, reads)
_GSM = None

def gsm():
    global _GSM
    if _GSM is None:
        if not GSM_TRAIN.exists():
            import urllib.request
            GSM_TRAIN.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(GSM_URL, GSM_TRAIN)
        _GSM = [json.loads(x) for x in GSM_TRAIN.read_text(encoding='utf-8').splitlines() if x.strip()]
    return _GSM
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}
NUM_IN = re.compile('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w])')

def ev(expr, mp):
    expr = expr.replace(',', '').replace('x', '*').replace('×', '*').replace('÷', '/')
    expr = re.sub('(\\d)\\s*%', '(\\1/100)', expr)

    def node(n):
        if isinstance(n, ast.Expression):
            return node(n.body)
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](node(n.left), node(n.right))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -node(n.operand)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            f = Fraction(str(n.value))
            return mp.get(f, f)
        raise ValueError('式子不支援')
    return node(ast.parse(expr, mode='eval'))

def chain_gold(pid, old, new):
    ans = gsm()[int(pid.split('-')[1])]['answer']
    steps = re.findall('<<([^=<>]+)=([^<>]+)>>', ans)
    if not steps:
        return None
    mp = {Fraction(old): Fraction(new)}
    used = False
    for ex, res in steps:
        try:
            r_old = Fraction(res.replace(',', '').strip())
            if any((Fraction(t) == Fraction(old) for t in NUM_IN.findall(ex.replace(',', '')))):
                used = True
            r_new = ev(ex, mp)
        except Exception:
            return None
        if r_new != r_old:
            if r_old in mp and mp[r_old] != r_new:
                return None
            mp[r_old] = r_new
    if not used:
        return None
    try:
        fin = Fraction(ans.split('####')[-1].strip().replace(',', ''))
    except Exception:
        return None
    return mp.get(fin, fin)
SKIPV = {1, 2, 7, 12, 24, 30, 52, 60, 100, 365, 1000}

def variants(pid, sents, reads, k=2):
    text = ' '.join(sents)
    nums = [x for x in NUM_IN.findall(text.replace(',', '')) if '.' not in x]
    cand = [int(x) for x in dict.fromkeys(nums) if nums.count(x) == 1 and int(x) not in SKIPV and (int(x) >= 3)]
    out = []
    for v in cand:
        for mul in (2, 3, 5):
            nv = v * mul + (1 if mul == 3 else 0)
            g = chain_gold(pid, v, nv)
            if g is None or g < 0 or g.denominator != 1:
                continue
            pat = re.compile(f'(?<![\\d/#])(?<!\\d[.,]){v}(?!\\d|[.,]\\d|/)')
            si = [i for i, s in enumerate(sents) if pat.search(s)]
            if len(si) != 1:
                break
            n = si[0] + 1
            s2 = list(sents)
            s2[n - 1] = pat.sub(str(nv), sents[n - 1])
            r2 = []
            for vv, rep in reads:
                ls = []
                for x in G.R.last_attempt(rep):
                    m = G.R.LINE_RE.match(x)
                    if m and int(m.group(1)) == n:
                        x = f'#{n}: ' + pat.sub(str(nv), m.group(2))
                    ls.append(x)
                r2.append((vv, '\n'.join(ls)))
            out.append({'換': f'{v}→{nv}', '句': s2, '讀': r2, '標答': str(g)})
            break
        if len(out) >= k:
            break
    return out
_SRC = None

def all_sources():
    global _SRC
    if _SRC is None:
        qs = G.questions()
        _SRC = [(s, p, se, rd) for s, p, se, rd in G.sources(('v5', 'ds')) if 範圍守門.可用(p, qs.get(p))]
    return _SRC

def judge(r, gold):
    if r['final'] != 'ok':
        return '拒'
    return RT.judge(r['值'], gold)
LAB = {('拒', '對'): '救題', ('拒', '錯'): '新錯', ('對', '錯'): '改壞', ('對', '拒'): '對變拒', ('錯', '對'): '修正', ('錯', '拒'): '錯變拒', ('錯', '錯'): '錯換錯'}

def verify(card, lay, snap=None):
    t0 = time.time()
    snap = snap or RT.DEFAULT_SNAP
    sig_keys = set()
    if card.get('缺口簽名'):
        P = json.loads(Path(snap).read_text(encoding='utf-8'))['題']
        sig_keys = set(RT.pick(P, card['缺口簽名'], prefix=True))
    rows, base_ok = ([], 0)
    pend = []
    for src, pid, sents, reads in all_sources():
        key = f'{src}|{pid}'
        if '選義' in (card.get('內容') or {}):
            trig = knowledge_hit(card, sents)
        else:
            trig = any((rewrite(card, sents, rep)[1] for _, rep in reads))
        if not trig and key not in sig_keys:
            continue
        r1, trig, new_reads = run_one(src, pid, sents, reads, card)
        r0, _, _ = run_one(src, pid, sents, reads, None)
        pend.append((key, src, pid, sents, reads, r0, r1, trig))
    gold = G.R.load_gold('未解')
    T = Counter()
    var_rows = []
    for key, src, pid, sents, reads, r0, r1, trig in pend:
        a, b = (judge(r0, gold.get(pid)), judge(r1, gold.get(pid)))
        base_ok += a == '對'
        lab = '不變' if a == b and r0['值'] == r1['值'] else LAB.get((a, b), f'{a}→{b}')
        T[lab] += 1
        row = {'鍵': key, '觸發': trig, '前': a, '後': b, '前值': r0['值'], '後值': r1['值'], '標答': gold.get(pid), '類': lab, '後拒答': r1['拒答原因']}
        if lab in ('新錯', '改壞', '對變拒', '救題', '修正'):
            row.update({'原文': ' '.join(sents)[:300], '後資訊句': r1['資訊句'][:10], '後拒答': r1['拒答原因']})
        if lab in ('救題', '修正'):
            vs = variants(pid, sents, reads)
            row['變形'] = []
            for v in vs:
                rv, _, _ = run_one(src, pid, v['句'], v['讀'], card)
                r0v, _, _ = run_one(src, pid, v['句'], v['讀'], None)
                jv = judge(rv, v['標答'])
                row['變形'].append({'換': v['換'], '標答': v['標答'], '卡值': rv['值'], '判': jv, 'HEAD判': judge(r0v, v['標答']), '拒答': rv['拒答原因'], '句': [s for s, s0 in zip(v['句'], sents) if s != s0]})
                var_rows.append((key, jv))
        rows.append(row)
    st = {'受影響': len(pend), '其中觸發': sum((1 for p in pend if p[7])), 'HEAD已對': base_ok, '救題': T['救題'], '修正': T['修正'], '新錯': T['新錯'], '改壞': T['改壞'], '對變拒': T['對變拒'], '其他': {k: v for k, v in T.items() if k not in ('救題', '修正', '新錯', '改壞', '對變拒')}}
    st['淨效益'] = st['救題'] + st['修正'] - st['新錯'] - st['改壞'] - st['對變拒']
    need = [r for r in rows if r['類'] in ('救題', '修正')]
    st['變形'] = {'要驗題': len(need), '造得出': sum((1 for r in need if r.get('變形'))), '變形數': len(var_rows), '過': sum((1 for _, j in var_rows if j == '對'))}
    st['秒'] = round(time.time() - t0, 1)
    return (st, rows)

def decide(st, rows):
    why = []
    if st['受影響'] == 0:
        return ('退件', ['沒有任何開發題觸發這張卡（觸發式太窄或寫錯）'], [])
    if st['救題'] + st['修正'] == 0 and st['新錯'] + st['改壞'] + st['對變拒'] == 0:
        still = Counter(((r.get('後拒答') or '')[:40] for r in rows if r['後'] == '拒')).most_common(2)
        if st['HEAD已對'] == st['受影響']:
            return ('退件', [f"先檢索：受影響 {st['受影響']} 題 HEAD 已全對＝主線已有積木覆蓋，不重複放"], [])
        return ('退件', [f"卡接上了但救不回：受影響 {st['受影響']} 題（HEAD 已對 {st['HEAD已對']}）掛卡後仍拒，卡在 {still}（下一層缺口，不是這張卡能補的）"], [])
    if st['新錯']:
        why.append(f"新錯 {st['新錯']}")
    if st['改壞'] or st['對變拒']:
        why.append(f"改壞 {st['改壞']}、對變拒 {st['對變拒']}")
    if st['淨效益'] <= 0:
        why.append(f"淨效益 {st['淨效益']} 不為正")
    v = st['變形']
    if v['造得出'] == 0:
        why.append('救題都造不出換數字變形（官方解答鏈不完整或數字撞值），沒辦法排除數字巧合')
    elif v['過'] < v['變形數']:
        why.append(f"變形 {v['過']}/{v['變形數']} 過")
    bad = [r for r in rows if r['類'] in ('新錯', '改壞', '對變拒')][:3]
    bad += [dict(r, 變形=[x for x in r['變形'] if x['判'] != '對']) for r in rows if any((x['判'] != '對' for x in r.get('變形') or []))][:3]
    return ('可轉正' if not why else '退件', why, bad)
SLOT_KINDS = {'名', '名全', '物', '數', '負數', '倍', ''}
CONTENT_KEYS = {'選義', '句', '問', '綁定', '反式'}
NEUTRAL = ['How many apples does Tom have now?', 'How many trips will it take to fill the tank?', 'Sam has 5 apples.', 'How much money does she spend in all?', 'How long will it take him?']

def _rx(x, where, errs):
    if not isinstance(x, str) or not x.strip():
        errs.append(f'{where} 要是非空字串（正規式）')
        return None
    try:
        return re.compile(x, re.I)
    except re.error as e:
        errs.append(f'{where} 正規式編譯不過：{e}')
        return None

def _holes(t):
    t = re.sub('\\{Σhave:(\\{[^{}]+\\}|[^{}]*)\\}', '\\1', t)
    return set(re.findall('\\{([^{}:]+)\\}', t))

def 格式檢查(card):
    errs = []
    if not isinstance(card, dict):
        return ['卡不是 JSON 物件']
    if not isinstance(card.get('id'), str) or not card['id'].strip():
        errs.append('缺 id（字串）')
    c = card.get('內容')
    if not isinstance(c, dict) or not c:
        return errs + ['缺 內容（物件）']
    extra = set(c) - CONTENT_KEYS
    if extra:
        errs.append(f'內容 有不認得的欄位 {sorted(extra)}（只准 {sorted(CONTENT_KEYS)}）')
    if not set(c) & {'選義', '句', '問', '綁定'}:
        errs.append('內容 至少要有 選義／句／問／綁定 其中一個')
    groups_all = set()
    if '句' in c:
        if not isinstance(c['句'], list) or not c['句']:
            errs.append('句 要是非空清單，每項 {式, 槽?, 動作: [..], 模式?}')
        else:
            for i, s in enumerate(c['句']):
                w = f'句[{i}]'
                if not isinstance(s, dict):
                    errs.append(f'{w} 要是物件')
                    continue
                r = _rx(s.get('式'), f'{w}.式', errs)
                g = set(r.groupindex) if r else set()
                groups_all |= g
                acts = s.get('動作')
                if not isinstance(acts, list) or not acts or (not all((isinstance(a, str) for a in acts))):
                    errs.append(f'{w}.動作 要是字串清單')
                    acts = []
                for a in acts:
                    miss = _holes(a) - g
                    if miss and r:
                        errs.append(f'{w}.動作 用到 {sorted(miss)}，但 {w}.式 沒有這些具名群組')
                sl = s.get('槽', {})
                if not isinstance(sl, dict) or any((v not in SLOT_KINDS for v in sl.values())):
                    errs.append(f"{w}.槽 只准 {{群名: {sorted(SLOT_KINDS - {''})}}}")
                if s.get('模式') not in (None, '補'):
                    errs.append(f'{w}.模式 只准 補 或不寫')
    if '問' in c:
        q = c['問']
        if not isinstance(q, dict):
            errs.append('問 要是物件 {式, 槽?, 動作: "ask(...)"}')
        else:
            r = _rx(q.get('式'), '問.式', errs)
            a = q.get('動作')
            if not isinstance(a, str) or not a.strip().lower().startswith('ask('):
                errs.append('問.動作 要是 ask(...) 字串')
            elif r:
                miss = _holes(a) - set(r.groupindex) - groups_all
                if miss:
                    errs.append(f'問.動作 用到 {sorted(miss)}，問.式／句.式 都沒有這些具名群組')
    if '綁定' in c:
        b = c['綁定']
        if not isinstance(b, dict):
            errs.append('綁定 要是物件 {問句式, 速率: {至少}, 合併: add|sub, 問}')
        else:
            _rx(b.get('問句式'), '綁定.問句式', errs)
            if not isinstance(b.get('速率'), dict):
                errs.append('綁定.速率 要是物件，例 {"至少": 2}')
            if b.get('合併') not in ('add', 'sub'):
                errs.append('綁定.合併 只准 add 或 sub')
            a = b.get('問')
            if not isinstance(a, str) or not a.strip().lower().startswith('ask('):
                errs.append('綁定.問 要是 ask(...) 字串')
            elif _holes(a) - {'目標', '合併率'}:
                errs.append(f"綁定.問 只准用 {{目標}} {{合併率}}，多了 {sorted(_holes(a) - {'目標', '合併率'})}")
    if '反式' in c:
        if not isinstance(c['反式'], list):
            errs.append('反式 要是正規式清單')
        else:
            for i, x in enumerate(c['反式']):
                r = _rx(x, f'反式[{i}]', errs)
                hit = [s for s in NEUTRAL if r and r.search(s)]
                if hit:
                    errs.append(f'反式[{i}]「{x}」太寬：連一般句「{hit[0]}」都擋（會擋掉所有題）')
    if '選義' in c and (not (isinstance(c['選義'], dict) and c['選義'].get('詞') and c['選義'].get('選'))):
        errs.append('選義 要有 詞、選')
    return errs

def intake(path):
    try:
        card = json.loads(Path(path).read_text(encoding='utf-8'), strict=False)
    except Exception as e:
        return ({'卡': Path(path).stem, '判': '退件', '退件原因': [f'格式：JSON 讀不了：{e}'], '放到': None, '統計': None}, None)
    errs = 格式檢查(card)
    if errs:
        rec = {'卡': card.get('id') if isinstance(card, dict) else Path(path).stem, '判': '退件', '放到': None, '統計': None, '退件原因': ['格式：' + e for e in errs]}
        return (rec, card)
    lay, why = place(card)
    rec = {'卡': card['id'], '來源': card.get('來源'), '自報類型': card.get('類型'), '放到': LAYERS.get(lay), '放置理由': why}
    if lay is None:
        rec.update(判='退件', 退件原因=why, 統計=None)
        return (rec, card)
    d = ISO / LAYERS[lay]
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{card['id']}.json").write_text(json.dumps({**card, '_放置': {'層': LAYERS[lay], '狀態': '隔離（未審）', '誰放': WHO, '時間': time.strftime('%m-%d %H:%M')}}, ensure_ascii=False, indent=1), encoding='utf-8')
    st, rows = verify(card, lay)
    verdict, reasons, bad = decide(st, rows)
    ex = next((r for r in rows if r['類'] == '救題' and r.get('變形')), None) or next((r for r in rows if r['類'] != '不變'), None)
    rec.update(判=verdict, 退件原因=reasons, 統計=st, 反例=bad, 例=ex)
    if verdict == '可轉正':
        rec['轉正指令'] = f'''python -B -X utf8 "{HERE / '自動放積木.py'}" 轉正 {card['id']}'''
    CHECK.mkdir(exist_ok=True)
    (CHECK / f"{card['id']}.json").write_text(json.dumps({**rec, '逐題': rows}, ensure_ascii=False, indent=1), encoding='utf-8')
    return (rec, card)

def promote(cid):
    v = json.loads((CHECK / f'{cid}.json').read_text(encoding='utf-8'))
    if v['判'] != '可轉正':
        raise SystemExit(f"{cid} 驗收結果是 {v['判']}，不能轉正")
    card = json.loads(next(ISO.glob(f'*/{cid}.json')).read_text(encoding='utf-8'))
    p = HERE / '轉正表.json'
    tab = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {'說明': '自動放積木 判可轉正、經 Claude 執行轉正的卡；主線接線見 自動放積木.套用', '卡': {}}
    tab['卡'][cid] = {**card, '_驗收': v['統計'], '_轉正': time.strftime('%m-%d %H:%M')}
    p.write_text(json.dumps(tab, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"{cid} → 轉正表.json（{v['放到']}）")
_TAB = {}

def 套用(sents, reply):
    p = HERE / '轉正表.json'
    if not p.exists():
        return reply
    mt = p.stat().st_mtime
    if _TAB.get('mt') != mt:
        _TAB.update(mt=mt, cards=list(json.loads(p.read_text(encoding='utf-8'))['卡'].values()))
    for card in _TAB['cards']:
        if '選義' not in (card.get('內容') or {}):
            reply, _ = rewrite(card, sents, reply)
    return reply

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('動作', choices=['進件', '全部', '轉正'])
    ap.add_argument('目標', nargs='?')
    ap.add_argument('--腦', default='HEAD')
    a = ap.parse_args()
    if a.動作 == '轉正':
        promote(a.目標)
        return
    G.load_brain(a.腦)
    paths = [Path(a.目標)] if a.動作 == '進件' else sorted(CARDS.glob('*.json'))
    out = []
    for p in paths:
        rec, card = intake(p)
        out.append(rec)
        st = rec['統計'] or {}
        print(f"{rec['卡']}：放到 {rec['放到']}；{rec['判']}；受影響 {st.get('受影響')} 救 {st.get('救題')} 修 {st.get('修正')} 新錯 {st.get('新錯')} 改壞 {st.get('改壞')} 對變拒 {st.get('對變拒')} 淨 {st.get('淨效益')} 變形 {st.get('變形')}；{'；'.join(rec['退件原因'])}")
    if a.動作 == '全部':
        (HERE / 'result.json').write_text(json.dumps({'作者': WHO, '程式腦': G.brain_id(a.腦), '時間': time.strftime('%Y-%m-%d %H:%M'), '卡': out}, ensure_ascii=False, indent=1), encoding='utf-8')
if __name__ == '__main__':
    main()
