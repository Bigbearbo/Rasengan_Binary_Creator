# -*- coding: utf-8 -*-
from __future__ import annotations
import importlib.util
import json
import random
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
import 填表_取題100_v11 as V11
import 填表_取題100_v7 as V7
import 填表_取題100_v6 as V6
import 填表_Qwen as QW
D = T.OUTD
REP = D / '新批100_回覆.jsonl'
OUT = D / 'result_新批100v11.json'
題數 = 100
種子 = 35220
_沒進表 = 'is in the text but no row uses it'

def 題們():
    import 取題
    import 填表_集合屬於實跑 as JS
    skip = {k.split('~')[0] for k, _ in V6._題們()} | {k for k, _ in JS.題們()}
    ids = sorted((d['題號'] for d in 取題.開發題() if d['題號'] not in skip and d['題目']))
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
    return [{'列': getattr(e, '列', None) or (e.get('列') if isinstance(e, dict) else ''), '格': getattr(e, '格', None) or (e.get('格') if isinstance(e, dict) else ''), '問': getattr(e, '問', None) or (e.get('問') if isinstance(e, dict) else str(e))} for e in qs]

def cmd_讀():
    import 免費AI池 as pool
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    V11._設定()
    done = {k for k, x in _載().items() if x.get('reply')}
    calls, 用 = ([], {'nvidia': 0, 'openrouter': 0})
    todo = [(k, q) for k, q in 題們() if k not in done]
    print('待讀', len(todo), flush=True)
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
            f.write(json.dumps(rec, ensure_ascii=False, default=str) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if rec['reply'] else '沒回')} 重填{bool(rec['重填'])}", flush=True)
    print('呼叫數', 用, flush=True)

def _判一(t, a, g, judge):
    rows = T.解析表(a) if a else []
    if not a:
        return {'判': '沒回', 'status': '沒回'}
    y = V6._跑(t, rows) if rows else {'status': '格式錯'}
    j = '拒' if y['status'] != 'ok' else '對' if judge(y['value'], g) == '對' else '錯'
    return {'判': j, 'value': y.get('value'), 'status': y['status'], '拒答原因': y.get('拒答原因'), 'lines': y.get('lines')}

def cmd_判(*args):
    import 讀法修補 as Mx
    import 取題
    關 = args[args.index('關') + 1:] if '關' in args else ()
    S = Mx.setup()
    V11._設定(關)
    T.第十二輪表意 = '第十二輪表意' not in 關
    T._TAB.clear()
    rep = _載()
    res = {}
    for k, q in 題們():
        x = rep.get(k)
        if not x:
            continue
        t = T.出表(q)
        g = 取題.取(k, 標答=True)['標答']
        首 = _判一(t, x.get('reply'), g, S.judge)
        終 = _判一(t, x.get('重填') or x.get('reply'), g, S.judge)
        res[k] = {'判': 終['判'], '首填判': 首['判'], '標答': g, 'value': 終.get('value'), 'status': 終['status'], '拒答原因': 終.get('拒答原因'), '首填拒因': 首.get('拒答原因'), '重填': bool(x.get('重填')), '沒進表退回': any((_沒進表 in (e.get('問') or '') for e in x.get('退回') or [])), '退回': x.get('退回'), '回覆': x.get('重填') or x.get('reply'), 'lines': 終.get('lines')}
    沒進 = {k: v for k, v in res.items() if v['沒進表退回']}
    d = {'作者': 'Claude子代理-D線線長第十任（#352 新批 100 實跑）', '時間': time.strftime('%Y-%m-%d %H:%M'), '關': list(關), '題數': len(res), '終稿': dict(Counter((v['判'] for v in res.values()))), '首填': dict(Counter((v['首填判'] for v in res.values()))), '首填→終稿': dict(Counter((f"{v['首填判']}→{v['判']}" for v in res.values() if v['首填判'] != v['判']))), '沒進表退回': {'題數': len(沒進), '首填→終稿': dict(Counter((f"{v['首填判']}→{v['判']}" for v in 沒進.values()))), '救回': sorted((k for k, v in 沒進.items() if v['判'] == '對')), '變錯': sorted((k for k, v in 沒進.items() if v['判'] == '錯'))}, '錯': {k: {'標答': v['標答'], 'value': v['value']} for k, v in res.items() if v['判'] == '錯'}, '拒因': dict(Counter((v['status'] for v in res.values() if v['判'] == '拒'))), '逐題': res}
    if not 關:
        OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('題數', '終稿', '首填', '首填→終稿', '沒進表退回', '錯', '拒因')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判}[sys.argv[1]](*sys.argv[2:])
