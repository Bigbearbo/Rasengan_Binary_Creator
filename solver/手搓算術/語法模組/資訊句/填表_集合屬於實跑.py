# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib.util
import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for p in (str(HERE), str(MOD), '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_取題100_v10 as V10
import 填表_取題100_v7 as V7
import 填表_取題100_v6 as V6
import 填表_Qwen as QW
D = T.OUTD
REP = D / '集合屬於_回覆.jsonl'
OUT = D / 'result_集合屬於.json'
題數 = 24
種子 = 35210
_集合 = re.compile('\\bof them\\b|\\bkinds? of\\b|\\bof which\\b|\\bof the \\d+\\b|\\bthe rest (?:are|were)\\b', re.I)

def 題們():
    import 取題
    skip = {k.split('~')[0] for k, _ in V6._題們()}
    ids = []
    for d in 取題.開發題():
        q = d['題目']
        if d['題號'] in skip or not q:
            continue
        if re.search('\\bhow many\\b', q, re.I) and _集合.search(q):
            ids.append(d['題號'])
    ids.sort()
    random.Random(種子).shuffle(ids)
    return [(k, 取題.取(k)['題目']) for k in ids[:題數]]

def _載():
    out = {}
    if REP.exists():
        for line in REP.read_text(encoding='utf-8').splitlines():
            if line.strip():
                x = json.loads(line)
                out[x['key']] = x
    return out

def _退回(t, a):
    rows = T.解析表(a) if a else []
    if not rows:
        return [{'列': 'Q', '格': 'row', '問': 'no table rows found; reply with the table rows only'}]
    qs = V6._查表(t, rows)
    if not qs:
        qs = T.編譯(t, rows)['錯']
    return qs

def cmd_讀():
    import 免費AI池 as pool
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    V10._設定()
    done = _載()
    calls, 用 = ([], {'nvidia': 0, 'openrouter': 0})
    todo = [(k, q) for k, q in 題們() if k not in done]
    print('待讀', len(todo), [k for k, _ in todo], flush=True)
    for i, (k, q) in enumerate(todo, 1):
        ok, *_ = pm.check(q)
        if not ok:
            print('隱私篩擋：', k, flush=True)
            continue
        t = T.出表(q)
        rec = {'key': k, 'reply': V7.問_備援(QW.prompt1(t), 用, calls, pool), '重填': None, '退回': []}
        if rec['reply']:
            qs = _退回(t, rec['reply'])
            if qs:
                rec['退回'] = qs[:4]
                rec['重填'] = V7.問_備援(QW.prompt2(t, rec['reply'], qs[:4]), 用, calls, pool)
        with open(REP, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if rec['reply'] else '沒回')} 重填{bool(rec['重填'])}", flush=True)
    print('呼叫數', 用, flush=True)

def cmd_判():
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    V10._設定()
    rep = _載()
    res, 例 = ({}, [])
    for k, q in 題們():
        x = rep.get(k)
        if not x:
            continue
        a = x.get('重填') or x.get('reply')
        t = T.出表(q)
        rows = T.解析表(a) if a else []
        g = 取題.取(k, 標答=True)['標答']
        r = V6._跑(t, rows) if rows else {'status': '格式錯'}
        j = '拒' if r['status'] != 'ok' else '對' if S.judge(r['value'], g) == '對' else '錯'
        belong = [ln for ln in (a or '').splitlines() if re.search('\\bbelongs? to\\b', ln, re.I)]
        首belong = [ln for ln in (x.get('reply') or '').splitlines() if re.search('\\bbelongs? to\\b', ln, re.I)]
        res[k] = {'判': j, '標答': g, 'value': r.get('value'), 'status': r['status'], '拒答原因': r.get('拒答原因'), 'belong列': belong, '首填belong列': 首belong, '重填': bool(x.get('重填')), '回覆': a, 'lines': r.get('lines')}
        if belong and len(例) < 3:
            例.append({'題號': k, '題目': q, '回覆': a, 'lines': r.get('lines'), '結果': r.get('value'), '判': j, '標答': g})
    用 = {k: v for k, v in res.items() if v['belong列']}
    d = {'作者': 'Claude子代理-D線線長第八任（#352 集合屬於實跑）', '時間': time.strftime('%Y-%m-%d %H:%M'), '題數': len(res), '統計': dict(Counter((v['判'] for v in res.values()))), '用到belong題數': len(用), '首填用到belong題數': sum((1 for v in res.values() if v['首填belong列'])), 'belong列數': sum((len(v['belong列']) for v in 用.values())), '用到belong的判': dict(Counter((v['判'] for v in 用.values()))), '用到belong的拒因': dict(Counter(((v['拒答原因'] or v['status'])[:60] for v in 用.values() if v['判'] == '拒'))), '拒因': dict(Counter((v['status'] for v in res.values() if v['判'] == '拒'))), '例': 例, '逐題': res}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('題數', '統計', '用到belong題數', '首填用到belong題數', 'belong列數', '用到belong的判', '用到belong的拒因', '拒因')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判}[sys.argv[1]]()
