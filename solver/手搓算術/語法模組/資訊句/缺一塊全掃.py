# -*- coding: utf-8 -*-
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
import concurrent.futures as cf
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import pickle
import re
import sys
import threading
import time
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 缺口推薦v2 as G
import 錯答守門重放 as W
WHO = 'Claude子代理（缺一塊全掃）'
DATE = '20261126'
PKL = HERE / '缺一塊全掃_掃.pkl'
GAPS = HERE / '缺一塊全掃_缺口_20261126.json'
FIXP = HERE / '缺一塊全掃_補.pkl'
CACHE = HERE / '缺一塊全掃_快取.jsonl'
OUT = HERE / '缺一塊全掃_結果_20261126.json'
LIB = HERE / '缺口清單_缺一塊補錯_20261126.json'
KB = HERE.parent / '知識庫'
等級 = ('嚴', '中', '收斂', '寬')
MODE = '句註記'
COST_CAP = 0.6
R = B = X = V7G = None
REAL_DS = None

def setup(online=False):
    global R, B, X, V7G, REAL_DS
    G.load_brain('HEAD')
    R, B, X = (G.R, G.B, G.X)
    REAL_DS = R.ds
    W._block_net(R)
    import 讀題_提示v7 as V7
    import v7守門 as _V7G
    V7.install(R)
    V7G = _V7G
    R.ABLATE = True
    R.WHO = WHO
    R.REPAIR_WHO = WHO
    M = _主線()
    if M.裝(B):
        M.記讀(R)

def _主線():
    if str(HERE.parent) not in sys.path:
        sys.path.append(str(HERE.parent))
    from 積木架構 import 主線
    return 主線

def _積木欄(r):
    if not r.get('積木'):
        return {}
    M = _主線()
    名 = M.採用名(r)
    return {'積木採用': 名 or False, **({'積木證書': M.證書(r)} if 名 else {})}

def problem_final_主線(P, lv):
    M = _主線()
    return M.整題(P, lv, problem_final) if M.合併器(B) else problem_final(P, lv)

def _wrap_guards():
    orig = R.read_once_ext

    def read_once_ext(pid, variant, sents, *a, **k):
        r = orig(pid, variant, sents, *a, **k)
        if r['status'] == 'ok':
            g = X.語意守門(sents, r['objs']) + V7G.守門(sents, r.get('lines') or [])
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
        return r
    R.read_once_ext = read_once_ext
    return orig

def slim(r):
    return {'variant': r['variant'], 'status': r['status'], 'value': r.get('value'), 'prefix': r.get('prefix'), '拒答原因': r.get('拒答原因'), 'lines': r.get('lines') or [], 'objs': r.get('objs') or [], 'rows': r.get('rows') or [], '自修': r.get('自修') or [], **_積木欄(r)}

def evaluate(sents, objs, variant='A'):
    try:
        r = B.solve(objs)
    except Exception as e:
        r = {'status': 'refused', 'value': None, 'prefix': None, '拒答原因': f'例外：{type(e).__name__}: {e}'}
    lines = R.解析.render(objs, '英')
    if r['status'] == 'ok':
        miss = R.unused_literals(sents, objs, r['prefix'])
        if miss:
            r = dict(r, status='refused', value=None, 拒答原因=f"有字面數沒用到：{', '.join(map(str, miss[:3]))}")
        elif Fraction(r['value']).denominator != 1:
            r = dict(r, status='refused', value=None, 拒答原因=f"非整數答案：{r['value']}")
        else:
            g = X.語意守門(sents, objs) + V7G.守門(sents, lines)
            if g:
                r = dict(r, status='refused', value=None, 拒答原因=g[0])
    return {'variant': variant, 'status': r['status'], 'value': r.get('value'), 'prefix': r.get('prefix'), '拒答原因': r.get('拒答原因'), 'lines': lines, 'objs': objs, **_積木欄(r)}

def gap_info(read, sents, orig_ask=None):
    objs = read['objs']
    try:
        r = B.solve(objs)
    except Exception as e:
        r = {'status': 'refused', '拒答原因': f'例外：{type(e).__name__}: {e}', '拒答類': '資料不足', '缺口': []}
    lines = read['lines']
    if r['status'] == 'ok':
        x = {'拒答類': '答案守門', '拒答原因': read['拒答原因'], '缺口': [], '資訊句': lines, '未讀': []}
    else:
        x = {'拒答類': r.get('拒答類'), '拒答原因': r.get('拒答原因'), '缺口': r.get('缺口') or [], '資訊句': lines, '未讀': [{'句號': o.get('句號'), '原文': (o.get('參數') or [None])[0], '理由': (o.get('參數') or [None, None])[1]} for o in objs if o.get('概念') == '未讀']}
    if orig_ask:
        x['原ask'] = orig_ask
    return G.signatures(x, sents)

def real(r):
    return r is not None and R._真讀過(r)

def decide(src, a, b, lv):
    if src == '視窗DeepSeek':
        return (a['status'], a.get('value'), '一讀') if a['status'] == 'ok' else ('refused', None, None)
    bb = b if b is not None and R.要讀B(a, lv) else None
    use, tag, code = R.放行裁定(a, bb, lv)
    return ('ok', use['value'], tag) if use is not None else ('refused', None, code)

def problem_final(P, lv):
    for src in ('v5', 'v7', '視窗DeepSeek'):
        if src in P['源']:
            s = P['源'][src]
            st, v, tag = decide(src, s['A'], s.get('B'), lv)
            if st == 'ok':
                return {'status': 'ok', 'value': v, '源': src, '放行': tag}
    return {'status': 'refused', 'value': None}

def cmd_scan(a):
    t0 = time.time()
    setup()
    import 探索模式_全量 as F
    import 範圍守門
    qs = dict(範圍守門.過濾(F.all_problems()))
    v5 = [t['id'] for t in json.loads(W.V5F.read_text(encoding='utf-8'))['題']]
    v7 = [t['id'] for t in json.loads(W.V7F.read_text(encoding='utf-8'))['題']]
    ids5 = [i for i in v5 if i not in set(R.V5_EXAMPLE_IDS) and i in qs]
    ids7 = [i for i in v7 if i in qs]
    PR = {}
    orig = _wrap_guards()
    try:
        for prompt, ids in (('v5', ids5), ('v7', ids7)):
            R.use_prompt(prompt)
            for k, pid in enumerate(ids, 1):
                r = R.read_problem(pid, qs[pid], early_stop=False, 放行='嚴', 未用資訊=MODE)
                P = PR.setdefault(pid, {'id': pid, 'q': qs[pid], '句': r['句'], '源': {}})
                P['源'][prompt] = {'A': slim(r['A']), 'B': slim(r['B'])}
                if k % 1000 == 0:
                    print(f'{prompt} {k}/{len(ids)} {time.time() - t0:.0f}s', flush=True)
    finally:
        R.read_once_ext = orig
    R.use_prompt('v7')
    ask = G.ds_deformula()
    for pk, k, pid, txt in G.ds_packs():
        if not txt.strip() or pid not in qs:
            continue
        orig_ask = [re.sub('^\\s*#\\d+\\s*:\\s*', '', x) for x in txt.splitlines() if re.match('^\\s*#\\d+\\s*:\\s*ask\\(', x)]
        if pid in ask:
            txt = G.deformula(txt, ask[pid])
        sents = R.sentences(qs[pid])
        objs, rows = R.build(sents, txt)
        e = evaluate(sents, objs)
        e['rows'], e['自修'], e['原ask'], e['讀法'] = (rows, [], orig_ask, f'{pk}#{k}')
        P = PR.setdefault(pid, {'id': pid, 'q': qs[pid], '句': sents, '源': {}})
        P['源']['視窗DeepSeek'] = {'A': e, 'B': None}
    print(f'重放完 {len(PR)} 題 {time.time() - t0:.0f}s', flush=True)
    out, by_layer, by_sig = ({}, Counter(), Counter())
    base = {lv: Counter() for lv in 等級}
    for pid, P in PR.items():
        for lv in 等級:
            base[lv][problem_final_主線(P, lv)['status']] += 1
        f = problem_final_主線(P, '收斂')
        P['基準'] = {lv: problem_final_主線(P, lv) for lv in 等級}
        if f['status'] == 'ok':
            continue
        cands = []
        for src in ('v7', 'v5', '視窗DeepSeek'):
            if src not in P['源']:
                continue
            s = P['源'][src]
            A, Bb = (s['A'], s.get('B'))
            reads = []
            if src == '視窗DeepSeek':
                reads = [A] if A['status'] != 'ok' else []
            elif A['status'] == 'ok' and Bb is not None and (Bb['status'] == 'ok'):
                continue
            else:
                for x in (A, Bb):
                    if x is not None and x['status'] != 'ok' and real(x):
                        reads.append(x)
            need_b = src != '視窗DeepSeek' and (not real(Bb))
            sig = OrderedDict_union([gap_info(x, P['句'], A.get('原ask')) for x in reads])
            if not reads and need_b and (A['status'] == 'ok'):
                cands.append({'源': src, '簽名': '只差讀B', '層': '讀B', '讀': [], '缺口': None, '要讀B': True})
            elif len(sig) == 1:
                (k, (ly, g)), = sig.items()
                cands.append({'源': src, '簽名': k, '層': ly, '讀': [x['variant'] for x in reads], '缺口': g, '要讀B': need_b})
        if not cands:
            continue
        c = cands[0]
        g = c['缺口'] or {}
        n = g.get('句號')
        c.update({'句號': n, '原文': P['句'][n - 1] if isinstance(n, int) and 1 <= n <= len(P['句']) else g.get('原文') or '', '缺什麼': g.get('缺什麼'), '候選源': [x['源'] for x in cands]})
        P['缺一塊'] = c
        out[pid] = {k: v for k, v in c.items() if k != '缺口'}
        by_layer[c['層']] += 1
        by_sig[c['簽名']] += 1
    PKL.write_bytes(pickle.dumps(PR))
    doc = {'作者': WHO, '程式腦': G.brain_id('HEAD'), '題數': len(PR), '基準（不含答案）': {k: dict(v) for k, v in base.items()}, '只差一塊題數': len(out), '依層': dict(by_layer.most_common()), '依簽名': dict(by_sig.most_common()), '說明': '以放行＝收斂判拒答；同一題依 v7→v5→視窗DeepSeek 取第一個「拒答讀的缺口去重後只剩 1 種」的來源。只差讀B＝A 在 HEAD 已 ok、但 B 當年早停沒讀。', '題': out}
    GAPS.write_text(json.dumps(doc, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: doc[k] for k in ('題數', '基準（不含答案）', '只差一塊題數', '依層')}, ensure_ascii=False))
    for s, n in by_sig.most_common(30):
        print(f'  {n:>5} {s}')
    print(f'{time.time() - t0:.0f}s')

def OrderedDict_union(ds):
    from collections import OrderedDict
    o = OrderedDict()
    for d in ds:
        for k, v in d.items():
            o.setdefault(k, v)
    return o
HINTS = [(1, '\\b(the full|the whole|all of the)\\b', "'the full X' points back to an amount already written: ref(owner, X, start), never a new number."), (2, '\\b\\d+[^.]{0,12}\\bof (it|them)\\b', "'N of it/them' takes N from the amount named just before: change(owner, that item, -N)."), (3, '\\b(credit|owe|owes|owed|debt|loan)\\b', 'Spending on credit or owing is a debt that goes up; paying back makes it go down (item debt).'), (5, '\\b(the rest|remaining|the others|remainder)\\b', "'the rest / remaining' : ask for the remaining kind or group word; the program takes whole minus parts."), (6, '\\baverage\\b', "'average' of listed amounts: write each as its own fact; ask(div(add(...), count([a, b, c])))."), (7, '(% off|discount|percent off)', "'N% off': change(thing, usd, neg(share(now, ?, N/100))) after have(thing, usd, price, start)."), (8, '\\b(equally|evenly|split)\\b', "'split/share equally among N': ask(split(<total>, N, item, group)) with <total> a number of that line or a reference."), (9, '\\b(between|among)\\b', "'share X between A and B': the total is the parts of the named people: ask(partof(?, [a, b], item))."), (10, '\\b(pair|couple|dozen|score|twice|thrice|double|triple|half|quarter|every other)\\b', 'Hidden numbers count as written: pair/couple=2, dozen=12, score=20, twice/double=2, triple=3, half=1/2, quarter=1/4.'), (11, '\\b(for every|every \\d+|per \\d+|for \\d+ (pounds|cups|hours|days))\\b', "A price for several units at once ('$6 for every 3 pounds') is one group owner: have(apple deal, usd, 6), have(apple deal, pound, 3); never write '3 pound' as a unit."), (12, '\\b(some|at first|initially|originally|left)\\b', "'had some X; after giving 5 he has 12': have(o, x, ?, start), change(o, x, -5), have(o, x, 12, now)."), (13, '\\b(of (her|his|their|the) (money|remainder|savings)|of what (is|was) left)\\b', "'1/3 of her money ... 1/2 of the remainder': each is the owner's amount at that moment: change(o, usd, neg(share(now, ?, 1/3)))."), (14, '\\bif\\b', "'If A does X, A will have Y': if(<event>, <amount after it>), e.g. if(change(sue, apple, -3), times(sue, tom, apple, 2))."), (15, '\\b(fewer|more|less) than (twice|\\d+ times|three times|half)\\b', "'N fewer than twice as many as A': differ(x, times(?, a, item, 2), item, -N)."), (16, '\\b(years old|years ago|in \\d+ years|age|older|younger)\\b', 'An age is have(person, year, n, now); another time point is add(have(person, year, ?, now), t); write the comparison as one equation(...).'), (17, '\\b(to and from|back and forth|round trip|roundtrip)\\b', "'to and from X': write the one-way trip once (duration/distance) and roundtrip(owner, trip, times, period)."), (18, '\\band then\\b', "After 'and then', 'of what she had' is the amount right after the earlier change: change(o, x, neg(share(now, ?, 1/4)))."), (19, '\\bletters?\\b', 'Letters in a name: have(owner, letter, letters("Grey")); never count letters yourself.'), (20, '\\beach\\b', "'buys N X that cost $P each': have(o, x, N) and price(x, P, x); the program multiplies."), (28, '\\b(every year|each year|per year|a year)\\b', "'grows N every year': rate(o, item, N, year) plus the number of years; the program adds.")]

def hints_for(sent):
    out = []
    for _id, pat, h in HINTS:
        if re.search(pat, sent, re.I):
            out.append(h)
        if len(out) >= 3:
            break
    return out

def error_text(guard, gap_what):
    g = re.sub('^(句型未支援|出處守門|未讀)[：:]\\s*', '', str(guard or gap_what or ''))
    w = str(gap_what or '')
    if w.startswith('缺知識') or '預設值只收' in w:
        m = re.search('缺知識[：:]\\s*(\\S+?)(?: 的語境| 換算|：|（|$)', w)
        word = m.group(1) if m else 'a unit word'
        return f"The program cannot tell what '{word}' means here (it has several meanings, or no known value). Write the sentence so that no unit conversion is needed: an age is have(person, year, n, now); 'twice a week' is a number of times per week, rate(owner, letter, 2, week); keep each number with the unit written in the text, and put a hidden count in a default(...) line."
    if g.startswith(('格式', '純字面運算')):
        return R.repair_message(g)
    if g.startswith('數字無出處'):
        return R.repair_message(g) + " If the amount was given in an earlier sentence, refer to it with have(owner, item, ?) or ref(owner, item, start); if the sentence hides it in a word (twice, dozen, a week = 7 days), write that word's number."
    if g.startswith(('角色無出處', '引用的角色無出處')):
        name = g.split('：', 1)[-1]
        return f'The owner name(s) {name} are not found: every owner must be a name or thing written in this sentence, or a pronoun (he/she/they) that points to someone named earlier. Use the exact names from the text.'
    if g.startswith('數字與單位不符'):
        return f"A number is paired with the wrong unit ({g.split('：', 1)[-1]}). Keep each number with the unit it has in the sentence (5 apples -> item apple, $5 -> usd)."
    if g.startswith('速率分母'):
        return "A rate must be per ONE unit: rate(owner, item, amount, per-unit). 'each of which holds 2' means 2 per 1. If the text gives an amount for several units at once, write both numbers as amounts of one group owner."
    if g.startswith('skip 但句中有數') or g.startswith('LLM 漏寫'):
        return 'This sentence has numbers, but you wrote no fact for it. Write its facts with the listed concepts.'
    if w.startswith('條件矛盾') or g.startswith('條件矛盾'):
        return "The program found that this sentence's lines contradict the other lines. Often the same amount is written twice, or at the wrong time point (start / now), or for the wrong owner. Write each amount once, at its own time."
    if '沒有問題句' in w or '問句' in w or 'no ask target' in g:
        return 'The question sentence has no usable ask line. Write ask(<target>) naming only the asked amount, using an allowed target such as have(owner, item, ?, now), cost(owner, item, ?), quantity(?, unit, "...").'
    if not re.search('[一-鿿]', g[:6]) and g:
        return f'You wrote unread for this sentence ({g[:120]}), but the program needs its facts to answer the question. Rewrite it with the listed concepts; only if no concept fits, keep unread.'
    return 'The program could not use the line(s) for this sentence. Rewrite them with the listed concepts so every number comes from this sentence and every owner is named in the text.'
_cost_lock = threading.Lock()
_ledger_lock = threading.Lock()
SPENT = {'usd': 0.0, 'calls': 0, 'free_calls': 0}
_c = None

def _ds_mod():
    sys.path.insert(0, '__internal__/deepseek')
    import ds
    return ds

def ds_chat(messages, model='flash', max_tokens=600, who=WHO, reasoning=None, **k):
    ds = _ds_mod()
    with _cost_lock:
        if SPENT['usd'] >= COST_CAP:
            raise RuntimeError(f"上限：本工作已花 ${SPENT['usd']:.3f}")
    c = ds.conf()
    d, m = ds.spent()
    if d >= c['每日上限美元'] or m >= c['每月上限美元']:
        raise RuntimeError('上限：DeepSeek 日／月上限')
    mid = c['模型']['flash']
    pin, pout = c['單價上限每百萬']['flash']
    body = {'model': mid, 'messages': messages, 'max_tokens': min(int(max_tokens), c['單次輸出上限']), 'usage': {'include': True}, 'provider': {'data_collection': 'deny', 'sort': 'price', 'allow_fallbacks': True, 'max_price': {'prompt': pin, 'completion': pout}}}
    if reasoning:
        body['reasoning'] = reasoning
    key = ds._key()
    t0 = time.time()
    r = ds._req('chat/completions', key, body)
    u = r.get('usage') or {}
    cost = float(u.get('cost') or 0)
    if not cost and (u.get('prompt_tokens') or u.get('completion_tokens')):
        cost = ds.estimate(r.get('model') or mid, u.get('prompt_tokens') or 0, u.get('completion_tokens') or 0, key) or 0.0
    text = ((r.get('choices') or [{}])[0].get('message') or {}).get('content') or ''
    rec = {'t': time.strftime('%Y-%m-%d %H:%M:%S'), 'who': who, 'model': r.get('model'), 'requested': mid, 'fallback': not str(r.get('model') or '').startswith(mid), 'provider': r.get('provider'), 'in': u.get('prompt_tokens'), 'out': u.get('completion_tokens'), 'cost': cost, 'sec': round(time.time() - t0, 1), 'finish': (r.get('choices') or [{}])[0].get('finish_reason'), 'cached': (u.get('prompt_tokens_details') or {}).get('cached_tokens')}
    with _ledger_lock:
        with open(ds.LEDGER, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    with _cost_lock:
        SPENT['usd'] += cost
        SPENT['calls'] += 1
    ds_chat.last = rec
    if not text.strip():
        raise RuntimeError('DeepSeek 回了空白')
    return (text.strip(), cost, r.get('model'))
ds_chat.last = {}

class _Shim:
    chat = staticmethod(ds_chat)

def _cache():
    global _c
    if _c is None:
        _c = {}
        if CACHE.exists():
            for x in CACHE.read_text(encoding='utf-8').split('\n'):
                if x.strip():
                    r = json.loads(x)
                    _c[r['key']] = r
    return _c

def call_model(pool, system, user, key):
    c = _cache()
    if key in c:
        return (c[key]['reply'], 0.0)
    text, cost = ('', 0.0)
    for t in range(3):
        try:
            if pool == 'deepseek':
                text, cost, _ = ds_chat([{'role': 'system', 'content': system}, {'role': 'user', 'content': user}], max_tokens=600, reasoning={'enabled': False})
            else:
                sys.path.insert(0, '__internal__/ai-call')
                import 免費AI池 as pool_mod
                text = pool_mod.ask(pool, system + '\n\n' + user, max_tokens=1200, timeout=120)
                with _cost_lock:
                    SPENT['free_calls'] += 1
            break
        except Exception as e:
            if '上限' in str(e):
                raise
            time.sleep(3 * (t + 1))
            text = ''
    if text:
        with _ledger_lock:
            c[key] = {'key': key, 'reply': text, 'cost': cost, 'pool': pool}
            with open(CACHE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(c[key], ensure_ascii=False) + '\n')
    return (text, cost)

def rewrite(P, read, n, error, pool):
    sents = P['句']
    rows = read['rows']
    mine = [r['行'] for r in rows if r.get('n') == n and r.get('行')]
    others = [(r['n'], r['行']) for r in rows if r.get('n') != n and r.get('行') and (not r.get('守門'))]
    hs = hints_for(sents[n - 1])
    ctx = '\n'.join((f'#{k}: {x}' for k, x in others)) or '(none)'
    user = R.user_msg(sents)[:-len('Answer:')] + f"\nYour other lines (already accepted; do not change them, keep the same owner and item names):\n{ctx}\n\nThe program rejected sentence #{n}.\nSentence #{n}: {sents[n - 1]}\nYour line(s) for it: {(' | '.join(mine) if mine else '(none)')}\nError: {error}\n" + ('Hints for this sentence:\n' + '\n'.join((f'- {h}' for h in hs)) + '\n' if hs else '') + f'\nRewrite ONLY sentence #{n}. You may write several lines, all starting with #{n}:. Never compute; every number must be written in sentence #{n}. If no concept fits, write #{n}: unread("<the sentence>", <short reason>). Output only the #{n}: lines.'
    system = R.PROMPT_SETS['v7'][read['variant'] if read['variant'] in ('A', 'B') else 'A']
    key = f"{P['id']}|{read['variant']}|{pool}|" + hashlib.sha1((system[-200:] + user).encode()).hexdigest()[:16]
    text, cost = call_model(pool, system, user, key)
    new = [m.group(2).strip().strip('`') for m in (R.LINE_RE.match(x) for x in (text or '').splitlines()) if m and int(m.group(1)) == n]
    if not new:
        return (None, {'n': n, '原行': mine, '錯訊': error, '提示': hs, '新行': [], '回覆': (text or '')[:300]})
    lines = []
    done = False
    for r in rows:
        if r.get('n') == n:
            if not done:
                lines += [f'#{n}: {b}' for b in new]
                done = True
        elif r.get('行'):
            lines.append(f"#{r['n']}: {r['行']}")
    if not done:
        lines += [f'#{n}: {b}' for b in new]
    objs, rows2 = R.build(sents, '\n'.join(lines))
    e = evaluate(sents, objs, read['variant'])
    e['rows'] = rows2
    guards = [x.get('守門') for x in rows2 if x.get('n') == n]
    return (e, {'n': n, '原行': mine, '錯訊': error, '提示': hs, '新行': new, '新守門': guards, 'status': e['status'], 'value': e.get('value'), '拒答原因': e.get('拒答原因')})

def target(read, sents, sig_only=None):
    S = gap_info(read, sents, read.get('原ask'))
    if len(S) != 1:
        return None
    (k, (ly, g)), = S.items()
    n = g.get('句號')
    guard = next((r.get('守門') for r in read['rows'] if r.get('n') == n and r.get('守門')), None)
    if guard is None:
        u = next((o for o in read['objs'] if o.get('概念') == '未讀' and o.get('句號') == n), None)
        guard = (u.get('參數') or [None, None])[1] if u else None
    return (k, ly, n, guard, g.get('缺什麼'))
ROUNDS = 3

def fix_read(P, read, pool, log):
    cur = read
    for rnd in range(1, ROUNDS + 1):
        if cur['status'] == 'ok':
            return cur
        t = target(cur, P['句'])
        if not t:
            return cur
        k, ly, n, guard, what = t
        if ly not in ('讀題', '知識庫') or not isinstance(n, int) or (not 1 <= n <= len(P['句'])) or k.startswith('答案守門'):
            log.append({'讀': read['variant'], '輪': rnd, '略過': f'{ly}:{k}'})
            return cur
        e, info = rewrite(P, cur, n, error_text(guard, what), pool)
        info.update({'讀': read['variant'], '輪': rnd, '簽名': k, '原句': P['句'][n - 1]})
        log.append(info)
        if e is None:
            return cur
        e['原ask'] = read.get('原ask')
        cur = e
    return cur

def read_B(P, src):
    orig = _wrap_guards()
    try:
        r = R.read_once_ext(P['id'], 'B', P['句'], repair=True, ablate_exempt=False, q=P['q'])
    finally:
        R.read_once_ext = orig
    return slim(r)

def fix_problem(P, pool, phase):
    c = P['缺一塊']
    src = c['源']
    s = P['源'][src]
    A, Bb = (s['A'], s.get('B'))
    log = []
    if phase == 'rewrite':
        if c['層'] in ('讀題', '知識庫'):
            if A['status'] != 'ok' and real(A):
                A = fix_read(P, A, pool, log)
            if Bb is not None and Bb['status'] != 'ok' and real(Bb):
                Bb = fix_read(P, Bb, pool, log)
        return {'源': src, 'A': A, 'B': Bb, 'log': log}
    return None

def cmd_fix(a):
    import random
    setup()
    PR = pickle.loads(PKL.read_bytes())
    R.ds = _Shim()
    import contextlib
    R._ds_lock = contextlib.nullcontext()
    layers = set(a.層.split(','))
    todo = [pid for pid, P in PR.items() if P.get('缺一塊') and P['缺一塊']['層'] in layers]
    random.Random(a.種子).shuffle(todo)
    if a.上限題:
        todo = todo[:a.上限題]
    prev = pickle.loads(FIXP.read_bytes()) if FIXP.exists() else {}
    tag = a.標籤 or a.池
    done = prev.setdefault(tag, {})
    todo = [p for p in todo if p not in done]
    print(f'要補 {len(todo)} 題（{tag}）', flush=True)
    t0 = time.time()
    rw = [p for p in todo if PR[p]['缺一塊']['層'] in ('讀題', '知識庫')]
    with cf.ThreadPoolExecutor(a.並行) as ex:
        futs = {ex.submit(fix_problem, PR[p], a.池, 'rewrite'): p for p in rw}
        for k, f in enumerate(cf.as_completed(futs), 1):
            p = futs[f]
            try:
                done[p] = f.result()
            except Exception as e:
                done[p] = {'源': PR[p]['缺一塊']['源'], '錯誤': f'{type(e).__name__}: {e}'[:300]}
                if '上限' in str(e):
                    print('到上限，停', flush=True)
            if k % 50 == 0:
                print(f"重寫 {k}/{len(rw)} ${SPENT['usd']:.3f} {time.time() - t0:.0f}s", flush=True)
    for p in todo:
        if PR[p]['缺一塊']['層'] not in ('讀題', '知識庫'):
            done[p] = {'源': PR[p]['缺一塊']['源'], 'A': PR[p]['源'][PR[p]['缺一塊']['源']]['A'], 'B': PR[p]['源'][PR[p]['缺一塊']['源']].get('B'), 'log': []}
    if a.池 == 'deepseek' or True:
        for src in ('v7', 'v5'):
            need = [p for p in todo if done[p].get('源') == src and done[p].get('A') and (done[p]['A']['status'] == 'ok') and (not real(done[p].get('B')))]
            if not need:
                continue
            R.use_prompt(src)

            def job(p):
                b = read_B(PR[p], src)
                log = done[p].setdefault('log', [])
                log.append({'讀B': b['status'], '值': b.get('value'), '拒答原因': b.get('拒答原因')})
                if b['status'] != 'ok' and real(b):
                    b = fix_read(PR[p], b, 'deepseek', log)
                return (p, b)
            with cf.ThreadPoolExecutor(a.並行) as ex:
                for k, f in enumerate(cf.as_completed([ex.submit(job, p) for p in need]), 1):
                    try:
                        p, b = f.result()
                        done[p]['B'] = b
                    except Exception as e:
                        print('讀B 失敗', e, flush=True)
                    if k % 50 == 0:
                        print(f"讀B {src} {k}/{len(need)} ${SPENT['usd']:.3f}", flush=True)
    FIXP.write_bytes(pickle.dumps(prev))
    print(f"補完 {len(todo)} 題，本次花 ${SPENT['usd']:.4f}（{SPENT['calls']} 次 DeepSeek，免費 {SPENT['free_calls']} 次） {time.time() - t0:.0f}s", flush=True)
    with open(HERE / '缺一塊全掃_花費.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M:%S'), '標籤': tag, '題': len(todo), **SPENT}, ensure_ascii=False) + '\n')

def judge(v, g):
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'

def new_final(P, fx, lv):
    base = P['基準'][lv]
    if base['status'] == 'ok' or not fx or 'A' not in fx:
        return base
    st, v, tag = decide(fx['源'], fx['A'], fx.get('B'), lv)
    if st == 'ok':
        return {'status': 'ok', 'value': v, '源': fx['源'], '放行': tag}
    return base

def cmd_judge(a):
    setup()
    PR = pickle.loads(PKL.read_bytes())
    allfx = pickle.loads(FIXP.read_bytes())
    gold = X.load_gold()
    w109 = json.loads(Path('__internal__/FORMAL-3.json').read_text(encoding='utf-8'))
    w109a = {k: v.get('status') for k, v in w109['datasets']['GSM8K-train']['answered'].items()}
    S = {'作者': WHO, '程式腦': G.brain_id('HEAD'), 'W109已答': Counter(w109a.values())}
    for tag, FX in allfx.items():
        T = {}
        lib, ex = ([], [])
        for lv in 等級:
            c = Counter()
            for pid, P in PR.items():
                b = P['基準'][lv]
                jb = judge(b['value'], gold[pid]) if b['status'] == 'ok' else '拒'
                n = new_final(P, FX.get(pid), lv)
                jn = judge(n['value'], gold[pid]) if n['status'] == 'ok' else '拒'
                c[f'基準{jb}'] += 1
                c[f'新{jn}'] += 1
                if jb == '拒' and jn == '對':
                    c['救回對'] += 1
                if jb == '拒' and jn == '錯':
                    c['拒變錯'] += 1
                if jb == '對' and jn != '對':
                    c['原本對被改壞'] += 1
                if jb != jn and pid in FX:
                    lay = P['缺一塊']['層']
                    c[f'{lay}:{jb}→{jn}'] += 1
                if jn == '對' and w109a.get(pid) != 'correct':
                    c['新對_非W109'] += 1
                if jb == '對' and w109a.get(pid) != 'correct':
                    c['基準對_非W109'] += 1
                if jn == '錯' and pid not in w109a:
                    c['新錯總_非W109'] += 1
                if jb == '錯' and pid not in w109a:
                    c['基準錯總_非W109'] += 1
                if lv == '收斂' and jb == '拒' and (jn in ('對', '錯')):
                    fx = FX[pid]
                    row = {'題號': pid, '判': jn, '值': n['value'], '標答': gold[pid], '源': fx['源'], '放行': n.get('放行'), '原簽名': P['缺一塊']['簽名'], '層': P['缺一塊']['層'], '原文': P['q'][:500], 'log': fx.get('log'), 'A資訊句': (fx.get('A') or {}).get('lines'), 'B資訊句': (fx.get('B') or {}).get('lines') if fx.get('B') else None}
                    ex.append(row)
                    if jn == '錯':
                        lib.append({**row, '類': {'簽名': '缺一塊補錯', '層': P['缺一塊']['層'], '題數': 1, '題鍵': [pid]}, '分群標籤': f"缺一塊補錯｜{P['缺一塊']['簽名']}｜{n.get('放行')}"})
            T[lv] = dict(c)
        att = [pid for pid in FX if 'A' in FX[pid]]
        T['嘗試題數'] = len(att)
        T['依層嘗試'] = dict(Counter((PR[p]['缺一塊']['層'] for p in att)))
        S[tag] = T
        S[tag + '_例'] = ex
        if tag == 'deepseek':
            LIB.write_text(json.dumps({'作者': WHO, '日期': '2026-11-26', '簽名': '缺一塊補錯', '說明': '缺一塊全掃：只差一塊的拒答題定點補（讀題層重寫一句／補讀 B）後新答錯的題（放行＝收斂）。可重播：log 有原行、錯訊、提示、新行。', '錯題': lib}, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    OUT.write_text(json.dumps(S, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    for tag in allfx:
        print(tag, json.dumps({k: v for k, v in S[tag].items()}, ensure_ascii=False, default=str))

def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest='cmd', required=True)
    sp.add_parser('掃')
    a2 = sp.add_parser('補')
    a2.add_argument('--上限題', type=int, default=0)
    a2.add_argument('--池', default='deepseek')
    a2.add_argument('--並行', type=int, default=8)
    a2.add_argument('--層', default='讀題,讀B,知識庫')
    a2.add_argument('--種子', type=int, default=1126)
    a2.add_argument('--標籤', default='')
    a3 = sp.add_parser('判')
    a3.add_argument('--標籤', default='')
    a = ap.parse_args()
    if a.cmd == '掃':
        cmd_scan(a)
    elif a.cmd == '補':
        cmd_fix(a)
    else:
        cmd_judge(a)
if __name__ == '__main__':
    main()
