# -*- coding: utf-8 -*-
from __future__ import annotations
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
OR_DIR = MOD / '讀題整合研究' / 'A方向' / '閱讀測驗v2'
for p in (str(HERE), str(MOD), '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_取題100_v6 as V6
import 填表_取題100_v5 as V5
import 填表_取題30_v2 as V2
import 填表_取題30 as V1
D = T.OUTD
REP = D / '取題100v7_回覆.jsonl'
OUT = D / 'result_取題100v7.json'
基準 = D / 'result_取題100v6.json'
OR_模型 = ['nvidia/nemotron-3-ultra-550b-a55b:free', 'google/gemma-4-31b-it:free', 'nvidia/nemotron-3.5-super-vl:free']
_跑6 = V6._跑

def _跑(t, rows):
    q7 = T.查第七輪(t, rows)
    if q7:
        return {'status': '第七輪擋', 'value': None, '拒答原因': '第七輪：' + '；'.join((e['問'][:60] for e in q7)), '方向': q7}
    return _跑6(t, rows)

def _設定():
    V6._設定()
    T.第七輪選單 = True
    T._TAB.clear()
    V6._跑 = _跑

def _載():
    rep = V6._載()
    if REP.exists():
        rep |= V2._載(REP)
    return rep

def cmd_判():
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    _設定()
    items = V6._題們()
    rep = _載()
    gold = V5._標答([x for x in items if not x[0].endswith('~方向')])
    gold |= {k: 取題.取(k.split('~')[0], 標答=True)['標答'] for k, _ in items if k.endswith('~方向')}
    r = V6._判一輪(rep, items, gold, S.judge)
    c = {}
    for k in r:
        c.setdefault(V6._grp(k), Counter())[r[k]['判']] += 1
    old = json.loads(基準.read_text(encoding='utf-8'))['逐題']
    變 = {k: f"{old[k]['判']}→{x['判']}" for k, x in r.items() if k in old and old[k]['判'] != x['判']}
    拒因 = Counter((x['status'] for x in r.values() if x['判'] == '拒'))
    d = {'作者': 'Claude子代理-D線線長第五任（#352 第七輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '統計': {k: dict(v) for k, v in c.items()}, '比第六輪': dict(Counter(變.values())), '比第六輪逐題': 變, '拒因': dict(拒因), '逐題': {k: {x: v for x, v in y.items() if x not in ('lines', '行列', '依賴圖')} for k, y in r.items()}}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('統計', '比第六輪', '比第六輪逐題', '拒因')}, ensure_ascii=False, indent=1))

def _或():
    import importlib.util
    spec = importlib.util.spec_from_file_location('或呼叫_閱讀v2', str(OR_DIR / '或呼叫.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
OR_隱私長度 = 12000

def 問_openrouter(p, O=None):
    O = O or _或()
    ok, p2, why = O.PRIV.check(p, max_len=OR_隱私長度)
    if not ok:
        print('  隱私篩擋（openrouter）：', why, flush=True)
        return None
    for mdl in OR_模型:
        k = O.指紋(mdl, p2, 1500)
        if k in O.快:
            return O.快[k]['回']
        out = O._一次(mdl, p2, 1500)
        if not out.get('success'):
            print('  openrouter 失敗：', mdl, (out.get('error') or '')[:80], flush=True)
            continue
        t = re.sub('<think>.*?</think>', '', out.get('_全文') or '', flags=re.S).strip()
        if t:
            return t
    return None

def 問_備援(p, 用, calls, pool, O=None):
    for i in range(3):
        now = time.time()
        calls[:] = [x for x in calls if now - x < 60]
        if len(calls) >= 17:
            time.sleep(60 - (now - calls[0]) + random.uniform(1, 3))
        time.sleep(random.uniform(3.5, 7.0))
        calls.append(time.time())
        try:
            o = pool.ask('nvidia', p, model=V1.MINI, max_tokens=1500, timeout=240, no_think=True)
            用['nvidia'] += 1
            return re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip()
        except Exception as e:
            msg = str(e)
            print('  nim 失敗：', type(e).__name__, msg[:80], flush=True)
            if '429' in msg or 'rate' in msg.lower() or 'limit' in msg.lower():
                o = 問_openrouter(p, O)
                if o:
                    用['openrouter'] += 1
                    return o
            time.sleep(random.uniform(30, 60) * (i + 1))
    return None

def cmd_讀():
    import importlib.util
    import 免費AI池 as pool
    import 填表_Qwen as QW
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    _設定()
    base = V6._載()
    done = V2._載(REP) if REP.exists() else {}
    calls, 用 = ([], {'nvidia': 0, 'openrouter': 0})
    todo = []
    for k, q in V6._題們():
        if k in done:
            continue
        x = base.get(k)
        a = V6._答(x)
        if not a:
            continue
        t = T.出表(q)
        c = T.編譯(t, T.解析表(a))
        if c.get('錯'):
            todo.append((k, q, x, c['錯']))
    print('待讀', len(todo), [k for k, *_ in todo], flush=True)
    for i, (k, q, x, errs) in enumerate(todo, 1):
        ok, *_ = pm.check(q)
        if not ok:
            print('隱私篩擋：', k)
            continue
        t = T.出表(q)
        cur = V6._答(x)
        qs = [{'列': e['列'], '格': e['格'], '問': e['問']} for e in errs][:4]
        new = 問_備援(QW.prompt2(t, cur, qs), 用, calls, pool)
        rec = {'key': k, 'reply': (x or {}).get('reply'), '重填': (x or {}).get('重填'), '重填2': (x or {}).get('重填2'), '退回': (x or {}).get('退回', []), '退回2': (x or {}).get('退回2', []), '第七輪': True}
        if new:
            rec['退回3'] = qs
            rec['重填2'] = new
        with open(REP, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if new else '沒回')}", flush=True)
    print('呼叫數', 用)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判}[sys.argv[1]]()
