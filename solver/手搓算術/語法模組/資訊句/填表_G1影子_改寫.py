# -*- coding: utf-8 -*-
from __future__ import annotations
import ast
import json
import operator
import re
import sys
import time
from collections import Counter
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 填表讀題 as T
import 填表_G1影子 as G1
LOG = T.OUTD / 'G1影子_改寫_回覆.jsonl'
OUT = T.OUTD / 'result_G1影子_改寫.json'
GAP = 3.5
ROT = ['nvidia/nemotron-3.5-lightning-30b-a3b', 'z-ai/glm-5.3-flash', 'moonshotai/kimi-k3.1-pro']
ROT = ['nvidia/nemotron-3.5-lightning-30b-a3b']
PROMPT = 'Here is a math word problem.\n\nPROBLEM:\n{q}\n\nTask: write 2 rewrites of this problem. Each rewrite must\n- say the same situation in different words (you may change people\'s names and object names, and the sentence order or phrasing),\n- change the numbers to different values,\n- keep exactly the same calculation structure (same operations in the same roles), and keep the answer a whole number,\n- still be one self-contained word problem ending with the question.\n\nAlso give the calculation for the ORIGINAL problem and for each rewrite, as a plain arithmetic expression using only numbers, + - * / and parentheses (no words, no units, no \'=\').\n\nReply with JSON only, no other text:\n{{"original_expression": "...", "rewrites": [{{"question": "...", "expression": "..."}}, {{"question": "...", "expression": "..."}}]}}'
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

def 算(expr):
    if not isinstance(expr, str):
        return None
    s = expr.replace('×', '*').replace('÷', '/').replace('−', '-').replace(',', '').replace('$', '').strip()
    if not s or len(s) > 300 or (not re.fullmatch('[0-9.+\\-*/() ]+', s)):
        return None
    try:
        tree = ast.parse(s, mode='eval')
    except SyntaxError:
        return None

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return Fraction(str(n.value))
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            a, b = (ev(n.left), ev(n.right))
            if isinstance(n.op, ast.Div) and b == 0:
                raise ZeroDivisionError
            return _OPS[type(n.op)](a, b)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -ev(n.operand)
        raise ValueError('不准的語法')
    try:
        return ev(tree)
    except (ValueError, ZeroDivisionError, TypeError):
        return None

def _json(text):
    if not text:
        return None
    m = re.search('\\{.*\\}', text, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except ValueError:
        return None

def 題單():
    import 填表_選擇題 as C
    side = C._side()
    out = {}
    d = json.loads(G1.OUT.read_text(encoding='utf-8'))
    for k, v in d['兩段']['補讀前']['逐題'].items():
        if v['接後'][2] == '對':
            out[k] = {'q': side['題'][k]['q'], '值': str(v['接後'][1]), '來源': '155'}
    rows = {r['id']: r for r in G1._語料3120()}
    g = json.loads(G1.OUT3120.read_text(encoding='utf-8'))
    for k, v in g['逐題'].items():
        if v['判'] == '對' and k not in out:
            out[k] = {'q': rows[k]['question'], '值': str(v['值']), '來源': '3120'}
    return out

def cmd_問():
    sys.path.insert(0, '__internal__/ai-call')
    import importlib
    pool = importlib.import_module('免費AI池')
    todo = 題單()
    done = set()
    if LOG.exists():
        done = {json.loads(x)['題'] for x in LOG.read_text(encoding='utf-8').splitlines() if x.strip()}
    print('題數', len(todo), '已有', len(done), flush=True)
    last = 0.0
    for i, (k, x) in enumerate(todo.items()):
        if k in done:
            continue
        p = PROMPT.format(q=x['q'])
        reply, model, err = (None, ROT[i % len(ROT)], None)
        for m in (model, '輪流'):
            wait = GAP - (time.time() - last)
            if wait > 0:
                time.sleep(wait)
            last = time.time()
            try:
                reply = pool.ask('nvidia', p, model=m, max_tokens=1600, timeout=120)
                model = m
                if _json(reply):
                    break
                err = '回覆不是 JSON'
            except Exception as e:
                err = repr(e)[:200]
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(json.dumps({'題': k, '模型': model, '回覆': reply, '錯': err}, ensure_ascii=False) + '\n')
        print(i + 1, k, model, 'ok' if _json(reply) else err, flush=True)

def cmd_評():
    todo = 題單()
    logs = {}
    for x in LOG.read_text(encoding='utf-8').splitlines():
        if x.strip():
            m = json.loads(x)
            logs[m['題']] = m
    stat, per, items = (Counter(), {}, {})
    for k, x in todo.items():
        m = logs.get(k)
        j = _json(m['回覆']) if m else None
        if not j or not isinstance(j.get('rewrites'), list):
            stat['模型沒回／格式錯'] += 1
            per[k] = {'狀態': '模型沒回／格式錯'}
            continue
        ov = 算(j.get('original_expression'))
        if ov is None or Fraction(x['值']) != ov:
            stat['模型原題算式≠已判對的值（整題不計）'] += 1
            per[k] = {'狀態': '原題算式不符', '原題算式': j.get('original_expression'), '算出': str(ov), 'G1值': x['值']}
            continue
        per[k] = {'狀態': '可用', '來源': x['來源'], '模型': m['模型'], '改寫': []}
        for i, rw in enumerate(j['rewrites'][:2]):
            q, e = ((rw or {}).get('question'), (rw or {}).get('expression'))
            v = 算(e)
            if not isinstance(q, str) or v is None:
                per[k]['改寫'].append({'題': q, '算式': e, '狀態': '算式不能算'})
                stat['改寫算式不能算'] += 1
                continue
            if q.strip() == x['q'].strip():
                per[k]['改寫'].append({'題': q, '算式': e, '狀態': '沒改'})
                stat['改寫跟原題一樣'] += 1
                continue
            items[f'{k}#r{i + 1}'] = (k, q, e, v)
    cands = G1.算候選({kk: q for kk, (_, q, _, _) in items.items()}, cache_path=T.OUTD / 'G1影子_候選_改寫.json')
    tr = Counter()
    for kk, (k, q, e, v) in items.items():
        r = G1.套用(T.出表(q), {'status': 'refused', 'value': None, '拒答原因': '無表（改寫：只看 G1）'}, cands[kk])
        if r['status'] != 'ok':
            j = '拒'
        else:
            j = '對' if Fraction(str(r['value'])) == v else '錯'
        tr['對→' + ('仍對' if j == '對' else '變' + j)] += 1
        per[k]['改寫'].append({'題': q, '算式': e, '新標答': str(v), 'G1': r['G1影子'], '值': r.get('value'), '判': j})
    stat['改寫題數（可算）'] = len(items)
    wrong = [{'題號': k, '改寫': rw['題'], '算式': rw['算式'], '新標答': rw['新標答'], 'G1值': rw['值'], 'G1候選': rw['G1'].get('候選')} for k, v in per.items() if v.get('改寫') for rw in v['改寫'] if rw.get('判') == '錯']
    by_ver = Counter()
    for k, v in per.items():
        for rw in v.get('改寫') or []:
            if '判' in rw:
                by_ver[(','.join(sorted({c['版'] for c in rw['G1'].get('候選', []) if c.get('status') == 'ok'})) or '無候選') + '：' + rw['判']] += 1
    out = {'說明': __doc__.split('\n\n')[1].strip(), '題數': len(todo), '統計': dict(stat), '轉移': dict(tr), '依候選版本': dict(by_ver), '變錯': wrong, '逐題': per}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: v for k, v in out.items() if k not in ('逐題', '說明')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'問': cmd_問, '評': cmd_評}[sys.argv[1]]()
