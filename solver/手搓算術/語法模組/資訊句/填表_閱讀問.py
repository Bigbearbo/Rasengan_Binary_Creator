# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, '__internal__/ZeroGPU')
import 填表讀題 as T
import 填表第2輪 as P2
import 填表_選擇題 as C
import 填表_改錯 as G
D = T.OUTD
OUT = D / 'result_閱讀問.json'
LOG = D / '閱讀問_回覆.jsonl'
MAXTOK = 70
HEAD = 'Read the passage and answer the reading question, not the math problem. Use a short phrase. Then on a new line write Quote: "..." with the exact words from the passage. If the passage does not say, answer UNKNOWN. If unclear, answer AMBIGUOUS.\n\n'

def _clause(t, rid):
    base = re.match('(S\\d+[a-z]?)', rid)
    for c in t['子句']:
        if c['id'] == rid or (base and c['id'] == base.group(1)):
            return c['text']
    sn = re.match('S(\\d+)', rid)
    if sn:
        n = int(sn.group(1))
        if 1 <= n <= len(t['sents']):
            return t['sents'][n - 1]
    return t['Q']

def 問句(t, rows_text, rid, key):
    rows = T.解析表(rows_text)
    who = (C._cell(rows, rid, 'who') or '-').strip('{}')
    what = (C._cell(rows, rid, 'what') or '-').strip('{}')
    cl = _clause(t, rid)
    W = who if who not in ('-', '_', '?') else 'it'
    I = what if what not in ('-', '_', '?') else 'the amount'
    if rid == 'Q' and key in ('relation', 'meaning', 'number'):
        return f'''Question in the passage: "{t['Q']}" Which amounts in the passage are combined to answer it, and how (for example: the total of A and B, the difference between A and B, what is left of A after B)?'''
    if key == 'number':
        return f'In the sentence "{cl}", how many {I} are there (or how much)? Give the number as written.'
    if key == 'relation':
        return f'In the sentence "{cl}", how is the number of {I} compared with an earlier amount (for example: twice as many as X, 5 more than X, half of X, the total of X and Y)?'
    if key == 'action':
        return f'In the sentence "{cl}", what does {W} do with the {I}: have it, get it, lose or use it, give it away, sell it, pay for it, earn it, spend time on it, or need it?'
    if key == 'when':
        return f'In the sentence "{cl}", is the amount of {I} at the start, or what is there at the end?'
    if key == 'what':
        return f'In the sentence "{cl}", what thing or unit is being counted?'
    if key == 'who':
        return f'In the sentence "{cl}", who or what does it refer to?'
    return f'In the sentence "{cl}", what amount is described?'
WORDMUL = {'twice': '2', 'double': '2', 'half': '1/2', 'triple': '3', 'three times': '3', 'four times': '4', 'quarter': '1/4'}

def _nid(t, val, sn=None):

    def same(x):
        try:
            from fractions import Fraction
            return Fraction(x['值']) == Fraction(val)
        except Exception:
            return x['值'] == val
    c = [x for x in t['數字'] if same(x) and (sn is None or x['句'] == sn)]
    if len(c) != 1 and sn is not None:
        c = [x for x in t['數字'] if same(x)]
    return c[0]['id'] if len(c) == 1 else None

def _nums(s):
    out = re.findall('\\$?(\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?)\\s*(%|percent)?', s)
    vals = [a.replace(',', '') for a, _ in out]
    low = s.lower()
    for w, v in WORDMUL.items():
        if re.search(f'\\b{w}\\b', low):
            vals.append(v)
    for w, v in T.WNUM.items():
        if re.search(f'\\b{w}\\b', low) and w not in ('one',):
            vals.append(str(v))
    return vals

def _rows_named(rows, text, exclude):
    low = text.lower()
    out = []
    for r in rows:
        if r['id'] in (exclude, 'Q'):
            continue
        c = (list(r['cells']) + ['-'] * 6)[:6]
        w, it = (c[0].strip('{}').lower(), c[3].strip('{}').lower())
        if w not in ('-', '', '_') and re.search(f'\\b{re.escape(w)}\\b', low) or (it not in ('-', '', '_') and re.search(f'\\b{re.escape(it.split()[-1])}s?\\b', low)):
            if any((x.strip() not in ('-', '_', '') for x in (c[2], c[5]))):
                out.append(r['id'])
    return out

def _ws(s):
    return re.sub('\\s+', ' ', s or '').strip()

def 引句(t, ans):
    m = re.search('Quote:\\s*(.*)$', ans or '', re.S | re.I)
    if not m:
        return ''
    q = _ws(m.group(1)).strip('"“”\'').strip()
    if len(q.split()) < 3 or q.lower() in ('unknown', 'ambiguous'):
        return ''
    return q if q in _ws(t['q']) else ''
SPLIT_W = '\\b(each|per|split|divided|divide|shared equally|share equally|equally)\\b'
DIFF_W = '\\b(difference|minus|subtract\\w*|less than|fewer than|more than|reduced|decrease\\w*)\\b'
LEFT_W = '\\b(left|remain\\w*|after)\\b'
SUM_W = '\\b(total|sum|together|combined|altogether|add|plus)\\b'
T_TIME = 'second|minute|hour|day|week|month|year'

def 映射(t, rows_text, rid, key, ans):
    a = (ans or '').strip()
    if not a or re.search('\\b(UNKNOWN|AMBIGUOUS)\\b', a.upper()):
        return None
    first = a.splitlines()[0]
    quote = 引句(t, a)
    rows = T.解析表(rows_text)
    sn = t['qn'] if rid.startswith('Q') else int(re.match('S(\\d+)', rid).group(1)) if re.match('S\\d+', rid) else None
    low = first.lower()
    if key == 'number':
        for v in _nums(first) + _nums(quote):
            n = _nid(t, v, sn)
            if n:
                return n
        return None
    if key == 'action':
        for w in re.findall('[a-z]+', low):
            if w in T.ACTIONS:
                return w
            if w in T.ACT_NORM:
                return T.ACT_NORM[w]
            for suf in ('s', 'es', 'ed', 'd', 'ing'):
                if w.endswith(suf) and w[:-len(suf)] in T.ACT_NORM:
                    return T.ACT_NORM[w[:-len(suf)]]
        return None
    if key == 'when':
        if re.search('\\b(start|beginning|first|originally|initially|at first)\\b', low):
            return 'start'
        if re.search('\\b(end|now|left|remain|after)\\b', low):
            return 'now'
        return None
    if key == 'who':
        for w in t['候選']['who']:
            if re.search(f'\\b{re.escape(w)}\\b', low):
                return w
        return None
    if key == 'what':
        for w in sorted(t['候選']['things'] + t['候選']['units'], key=len, reverse=True):
            if re.search(f'\\b{re.escape(w)}s?\\b', low):
                return w
        return None
    named = _rows_named(rows, first + ' ' + quote, rid)
    if rid == 'Q' or key == 'meaning':
        if re.search('\\bA,? and B\\b|\\bA, B\\b', first):
            return None
        if re.search(f'\\b(each|every|per|a) ({T_TIME})s?\\b', low) or re.search('\\b(twice|\\w+ times) (over|in a row)\\b|\\b(two|three|four|five|\\d+) times\\.?$', low):
            return None
        if re.search(SPLIT_W, low):
            ns = [n for v in _nums(first) for n in [_nid(t, v)] if n]
            if named and ns:
                return f'split {named[0]} among {ns[0]}'
            if len(named) >= 2:
                return f'split {named[0]} among {named[1]}'
            return None
        if re.search(DIFF_W, low) and len(named) >= 2:
            return f'diff of {named[0]}, {named[1]}'
        if re.search(LEFT_W, low) and len(named) >= 2:
            return f'left of {named[0]} after ' + ', '.join(named[1:])
        if re.search(SUM_W, low) and len(named) >= 2:
            return 'sum of ' + ', '.join(named)
        return None
    nums = [n for v in _nums(first) for n in [_nid(t, v, sn)] if n]
    base = named[-1] if named else None
    if not base:
        return None
    k = nums[0] if nums else None
    if re.search('\\b(total|sum|together|combined)\\b', low) and len(named) >= 2:
        return 'sum of ' + ', '.join(named)
    if re.search('\\b(more|less|fewer)\\b', low) and re.search('\\b(times|twice|double|triple|half)\\b', low):
        return None
    if k and re.search('\\b(more|older|taller|longer|extra)\\b.*\\bthan\\b', low):
        return f'{k} more than {base}'
    if k and re.search('\\b(less|fewer|younger|shorter)\\b.*\\bthan\\b', low):
        return f'{k} less than {base}'
    if k and re.search('\\b(times|twice|double|triple|as many|as much)\\b', low):
        return f'{k} times {base}'
    if k and re.search('\\b(half|of|percent|%|third|quarter)\\b', low):
        return f'part {k} of {base}'
    if re.search('\\b(same|equal)\\b', low):
        return f'same as {base}'
    return None

def cmd_問():
    side = C._side()
    d = json.loads(G.OUT.read_text(encoding='utf-8'))
    base = d['Qwen首輪_修正後']
    todo, meta = ([], [])
    for k, r in base.items():
        if r.get('判') != '拒' or r['status'] in ('沒回', '格式錯'):
            continue
        tg = C._target(r)
        if not tg:
            continue
        rid, key, why = tg
        t = T.出表(side['題'][k]['q'])
        q = 問句(t, r['回覆'], rid, key)
        todo.append(HEAD + 'Passage: ' + t['q'] + '\n\nQuestion: ' + q)
        meta.append({'題': k, '格': f'{rid}.{key}', '問': q})
    a0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    a1 = int(sys.argv[3]) if len(sys.argv) > 3 else len(todo)
    print('題數', len(todo), '本次', a0, '～', a1)
    outs, used = C._ask(todo[a0:a1], MAXTOK)
    outs = outs or [None] * (a1 - a0)
    old = {}
    if LOG.exists() and a0 > 0:
        old = {x['題']: x['答'] for x in (json.loads(s) for s in LOG.read_text(encoding='utf-8').splitlines() if s.strip())}
    got = {m['題']: o for m, o in zip(meta[a0:a1], outs)}
    with open(LOG, 'w', encoding='utf-8') as f:
        for m in meta:
            o = got[m['題']] if m['題'] in got else old.get(m['題'])
            f.write(json.dumps(m | {'答': o, 'maxtok': MAXTOK}, ensure_ascii=False) + '\n')
    res = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {}
    res.setdefault('發問紀錄', []).append({'maxtok': MAXTOK, '起': a0, '迄': a1, 'GPU秒': round(used or 0, 1), '有回覆': sum((o is not None for o in outs))})
    res.update({'題數': len(todo)})
    OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(res)

def cmd_判():
    side = C._side()
    d = json.loads(G.OUT.read_text(encoding='utf-8'))
    base = d['Qwen首輪_修正後']
    logs = [json.loads(x) for x in LOG.read_text(encoding='utf-8').splitlines() if x.strip()]
    res, resg, mp, stat = ({}, {}, Counter(), Counter())
    for m in logs:
        k = m['題']
        rid, key = m['格'].split('.')
        t = T.出表(side['題'][k]['q'])
        if m['答'] is None:
            stat['沒回（預算）'] += 1
            continue
        a = m['答'].strip()
        stat['回 UNKNOWN／AMBIGUOUS'] += bool(re.search('\\b(UNKNOWN|AMBIGUOUS)\\b', a.upper()))
        stat['寫了 Quote:'] += bool(re.search('Quote:', a, re.I))
        stat['有原文引句（非空且原文逐字找得到）'] += bool(引句(t, a))
        v = 映射(t, base[k]['回覆'], rid, key, a)
        m['映射'] = v
        if v is None:
            stat['映射不了（留拒）'] += 1
            continue
        stat['可映射'] += 1
        mp[key if rid != 'Q' else 'Q.' + key] += 1
        new = C._set(base[k]['回覆'], rid, key, v)
        r = T.跑(t, T.解析表(new), 覆蓋線=False, G1影子=False) | {'回覆': new}
        res[k] = r
        resg[k] = T.跑(t, T.解析表(new), 覆蓋線=False) | {'回覆': new}
    S, gold, s351 = C._gold()
    sub = {'題': {k: side['題'][k] for k in res}}
    C._評(sub, res, S, gold, s351)
    C._評(sub, resg, S, gold, s351)
    救 = sorted((k for k, r in res.items() if r['判'] == '對'))
    新錯 = sorted((k for k, r in res.items() if r['判'] == '錯'))
    out = json.loads(OUT.read_text(encoding='utf-8'))
    if '更正前' not in out and '統計' in out:
        out['更正前'] = {k: out[k] for k in ('統計', '可映射的格種', '重編後', '救', '新錯') if k in out} | {'映射': {m['題']: m.get('映射') for m in out.get('逐題', [])}, '判': {k: r['判'] for k, r in out.get('重編逐題', {}).items()}}
    out.update({'說明': 'Qwen 首輪（現行入口）被拒的題：A12 挑 1 格 → 規則產自然英文短問（附原文、可 UNKNOWN／AMBIGUOUS、要引句） → Qwen 短答 → 程式映射回格（映射不了留拒）→ 重編判分。', '統計': dict(stat), '可映射的格種': dict(mp), '重編後': C._tab(sub, res) if res else {}, '救': 救, '新錯': 新錯, '對照': {'A12 選擇題 3 輪': '153 題 救 1／新錯 34', '改錯輪': '71 題 救 1／新錯 3'}, '含G1影子（現行團隊參數）': {'重編後': C._tab(sub, resg) if resg else {}, '判': {k: r['判'] for k, r in resg.items() if r['判'] != res[k]['判']}}, '逐題': logs, '重編逐題': res})
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if '逐題' not in k}, ensure_ascii=False))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'問': cmd_問, '判': cmd_判}[sys.argv[1]]()
