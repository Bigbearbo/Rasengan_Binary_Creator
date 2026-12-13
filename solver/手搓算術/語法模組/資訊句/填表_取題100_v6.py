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
for p in (str(HERE), str(MOD), '__internal__/ai-call'):
    if p not in sys.path:
        sys.path.insert(0, p)
import 填表讀題 as T
import 填表_取題100 as C100
import 填表_取題100_v5 as V5
import 填表_取題30_v2 as V2
import 填表_取題30 as V1
import 方向句型 as DIR
D = T.OUTD
REP = D / '取題100v6_回覆.jsonl'
OUT = D / 'result_取題100v6.json'
基準 = D / 'result_取題100v5.json'
方向題數 = 20
_TRANS = re.compile('\\b(gave|gives|given|received|receives|sent|sends|handed|hands|lent|lends|donated|donates|borrowed|borrows|returned|returns|shared|shares)\\b', re.I)

def _設定():
    V5._設定()
    DIR.方向查 = True
    DIR.方向未登記拒 = True
    T.方向鎖 = True
    T._TAB.clear()

def _查表(t, rows):
    退, _ = DIR.查方向(t, rows)
    return 退 + V5._查表(t, rows) + T.查第六輪(t, rows)

def 方向題():
    import 取題
    in100 = set(C100.抽題())
    ids = []
    for d in 取題.開發題():
        if d['題號'] in in100:
            continue
        if _TRANS.search(d['題目']):
            ids.append(d['題號'])
    ids.sort()
    random.Random(V1.種子).shuffle(ids)
    return [(k, 取題.取(k)['題目']) for k in ids[:方向題數]]

def _題們():
    return V5._題們() + [(f'{k}~方向', q) for k, q in 方向題()]

def _載():
    rep = V5._載()
    if REP.exists():
        rep |= V2._載(REP)
    return rep

def _grp(k):
    return '方向題' if k.endswith('~方向') else V5._grp(k)

def _答(x):
    return (x or {}).get('重填2') or (x or {}).get('重填') or (x or {}).get('reply')

def _跑(t, rows):
    退, 未 = DIR.查方向(t, rows)
    if 退:
        return {'status': '方向讀反', 'value': None, '拒答原因': '方向讀反：' + '；'.join((e['列'] for e in 退)), '方向': 退}
    if 未 and DIR.方向未登記拒:
        return {'status': '方向未登記', 'value': None, '拒答原因': '方向說法未登記：' + ' / '.join((e['句'] for e in 未)), '方向': 未}
    q6 = T.查第六輪(t, rows)
    if q6:
        return {'status': '第六輪擋', 'value': None, '拒答原因': '第六輪：' + '；'.join((e['問'][:60] for e in q6)), '方向': q6}
    return T.跑(t, rows, 覆蓋線=False)

def _判一輪(rep, items, gold, judge):
    res = {}
    for k, q in items:
        x = rep.get(k)
        t = T.出表(q)
        a = _答(x)
        rows = T.解析表(a) if a else []
        if x is None or not a:
            r = {'status': '沒回'}
        elif not rows:
            r = {'status': '格式錯'}
        else:
            r = _跑(t, rows)
        j = '沒回' if r['status'] == '沒回' else '拒' if r['status'] != 'ok' else '對' if judge(r['value'], gold[k]) == '對' else '錯'
        res[k] = r | {'判': j, '標答': gold[k], '回覆': a or '', '重填次': bool((x or {}).get('重填')) + bool((x or {}).get('重填2'))}
    return res

def cmd_判():
    import 讀法修補 as Mx
    import 取題
    S = Mx.setup()
    _設定()
    items = _題們()
    rep = _載()
    gold = V5._標答([x for x in items if not x[0].endswith('~方向')])
    gold |= {k: 取題.取(k.split('~')[0], 標答=True)['標答'] for k, _ in items if k.endswith('~方向')}
    r1 = _判一輪(rep, items, gold, S.judge)
    學紀錄 = {}
    for k, q in items:
        r = r1[k]
        if r['判'] in ('錯', '拒') and r.get('回覆') and ('given to' in r['回覆'].lower()):
            t = T.出表(q)
            out = DIR.學(t, T.解析表(r['回覆']), gold[k], k.split('~')[0], S.judge)
            if out:
                學紀錄[k] = out
    r2 = _判一輪(rep, items, gold, S.judge)
    c1, c2 = ({}, {})
    for k in r1:
        c1.setdefault(_grp(k), Counter())[r1[k]['判']] += 1
        c2.setdefault(_grp(k), Counter())[r2[k]['判']] += 1
    old = json.loads(基準.read_text(encoding='utf-8'))['逐題']
    變 = {k: f"{old[k]['判']}→{r['判']}" for k, r in r2.items() if k in old and old[k]['判'] != r['判']}
    學變 = {k: f"{r1[k]['判']}→{r2[k]['判']}" for k in r1 if r1[k]['判'] != r2[k]['判']}
    拒因 = Counter((r['status'] if r['status'] in ('方向讀反', '方向未登記') else '其他' for r in r2.values() if r['判'] == '拒'))
    d = {'作者': 'Claude子代理-D線線長第四任（#352 第六輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '統計_學前': {k: dict(v) for k, v in c1.items()}, '統計': {k: dict(v) for k, v in c2.items()}, '比第五輪': dict(Counter(變.values())), '比第五輪逐題': 變, '學前後': 學變, '學': 學紀錄, '拒因': dict(拒因), '重填兩次的題': [k for k, r in r2.items() if r['重填次'] == 2], '逐題': {k: {x: v for x, v in r.items() if x not in ('lines', '行列', '依賴圖')} for k, r in r2.items()}}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('統計_學前', '統計', '比第五輪', '比第五輪逐題', '學前後', '拒因')}, ensure_ascii=False, indent=1))
    for k, v in 學紀錄.items():
        print('學', k, json.dumps(v, ensure_ascii=False)[:600])

def cmd_讀():
    import importlib.util
    import 免費AI池 as pool
    import 填表_Qwen as QW
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    _設定()
    base = V5._載()
    done = V2._載(REP) if REP.exists() else {}
    calls = []
    用 = {'nvidia': 0, 'openrouter': 0}

    def ask(p):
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
                if '429' in msg or 'rate' in msg.lower():
                    try:
                        o = pool.ask('openrouter', p, max_tokens=1500, timeout=240)
                        用['openrouter'] += 1
                        return re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip()
                    except Exception as e2:
                        print('  openrouter 也失敗：', str(e2)[:80], flush=True)
                time.sleep(random.uniform(30, 60) * (i + 1))
        return None
    todo = []
    for k, q in _題們():
        if k in done:
            continue
        x = base.get(k)
        a = _答(x)
        if k.endswith('~方向') or not a:
            todo.append((k, q, x))
            continue
        if _查表(T.出表(q), T.解析表(a)):
            todo.append((k, q, x))
    print('待讀', len(todo), [k for k, _, _ in todo], flush=True)
    for i, (k, q, x) in enumerate(todo, 1):
        ok, *_ = pm.check(q)
        if not ok:
            print('隱私篩擋：', k)
            continue
        t = T.出表(q)
        rec = {'key': k, 'reply': (x or {}).get('reply'), '重填': (x or {}).get('重填'), '重填2': None, '退回': (x or {}).get('退回', []), '退回2': [], '第六輪': True}
        if not rec['reply']:
            rec['reply'] = ask(QW.prompt1(t))
        cur = rec['重填'] or rec['reply']
        if cur and (not rec['重填']):
            qs = _查表(t, T.解析表(cur))
            if qs:
                rec['退回'] = qs
                rec['重填'] = ask(QW.prompt2(t, cur, qs[:4]))
                cur = rec['重填'] or cur
        if cur and rec['重填']:
            qs = _查表(t, T.解析表(cur))
            if qs:
                rec['退回2'] = qs
                rec['重填2'] = ask(QW.prompt2(t, cur, qs[:4]))
        with open(REP, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if rec['reply'] else '沒回')} 重填{bool(rec['重填']) + bool(rec['重填2'])}", flush=True)
    print('呼叫數', 用)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判}[sys.argv[1]]()
