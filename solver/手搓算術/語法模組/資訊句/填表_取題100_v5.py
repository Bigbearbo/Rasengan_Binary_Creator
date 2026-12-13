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
import 填表_取題30_v4 as V4
import 填表_取題30_v2 as V2
import 填表_取題30 as V1
D = T.OUTD
REP = D / '取題100v5_回覆.jsonl'
OUT = D / 'result_取題100v5.json'
基準 = D / 'result_取題100.json'
五變形 = {'五1': ('Mia baked 40 cookies. She gave away 10 cookies, and then ate 1/5 of the remaining cookies. How many cookies does Mia have now?', '24'), '五2': ('Sam bought 3 pens and 2 notebooks. Each pen costs $2 and each notebook costs $5. How much did Sam spend in total?', '16'), '五3': ('A farm has 8 more than twice as many cows as horses. The farm has 10 horses. How many cows does the farm have?', '28'), '五4': ('Leo earned $500 from his summer job. He spent $120 on a bike and his sister gave him $30. How much money does Leo have now?', '410'), '五5': ('Nina has to read 50 pages for class. So far she has read 14 pages on Monday, 9 pages on Tuesday and 11 pages on Wednesday. How many more pages does Nina need to read?', '16'), '五6': ('A school ordered 120 chairs. 45 chairs arrived in the morning and 38 arrived in the afternoon. How many chairs have not arrived yet?', '37'), '五7': ('Omar needs to sell 60 tickets. So far he has sold 18 tickets to his classmates, 7 tickets to his cousins and 15 tickets to his neighbors. How many more tickets does Omar need to sell?', '20')}

def _設定():
    V4._設定()
    T.第五輪退回 = True
    T.第五輪選單 = True
    anchor = T.第四輪選單說明
    if T.第五輪選單說明 not in T.說明 and anchor in T.說明:
        T.說明 = T.說明.replace(anchor, anchor.rstrip('\n') + ' |\n' + T.第五輪選單說明, 1)
    T._TAB.clear()

def _查表(t, rows):
    q5 = T.查第五輪(t, rows)
    return q5 if q5 else V4._查表(t, rows)

def _題們():
    return C100._題們() + [(f'{k}~五變形', v[0]) for k, v in 五變形.items()]

def _載():
    rep = V2._載(C100.REP)
    if REP.exists():
        rep |= V2._載(REP)
    return rep

def _grp(k):
    for s in ('五變形', '四變形', '三變形', '新變形', '變形'):
        if k.endswith('~' + s):
            return s
    return '原題'

def _標答(items):
    g = V4._標答([x for x in items if not x[0].endswith('~五變形') and '~' in x[0]])
    import 取題
    g |= {k: 取題.取(k, 標答=True)['標答'] for k, _ in items if '~' not in k}
    g |= {f'{k}~五變形': v[1] for k, v in 五變形.items()}
    return g

def _判(rep, out_path, label, items):
    import 填表第2輪 as P2
    import 讀法修補 as Mx
    S = Mx.setup()
    _設定()
    res = {}
    for k, q in items:
        x = rep.get(k)
        t = T.出表(q)
        a = (x or {}).get('重填') or (x or {}).get('reply')
        rows = T.解析表(a) if a else []
        if x is None or not a:
            r = {'status': '沒回'}
        elif not rows:
            r = {'status': '格式錯'}
        else:
            r = T.跑(t, rows, 覆蓋線=False)
            r['第五輪擋'] = [e['問'][:90] for e in T.查第五輪(t, rows)]
        res[k] = r | {'回覆': a or '', '退回': (x or {}).get('退回', []), '表': T.表文字(t)}
    gold = _標答(items)
    c, why = ({}, Counter())
    for k, r in res.items():
        if r['status'] == '沒回':
            j = '沒回'
        elif r['status'] != 'ok':
            j = '拒'
        else:
            j = '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        r['判'], r['標答'] = (j, gold[k])
        c.setdefault(_grp(k), Counter())[j] += 1
        if j in ('拒', '錯') and r['status'] not in ('沒回', '格式錯'):
            層, 類 = P2.分類(r)
            r['錯因'] = f'{層}／{類}' if j == '拒' else '答錯（編得出、值不對）'
            why[r['錯因']] += 1
    old = json.loads(基準.read_text(encoding='utf-8'))['逐題']
    變 = {k: f"{old[k]['判']}→{r['判']}" for k, r in res.items() if k in old and old[k]['判'] != r['判']}
    d = {'作者': 'Claude子代理-D線長第三任（#352 第五輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '模式': label, '統計': {k: dict(v) for k, v in c.items()}, '比第四輪': dict(Counter(變.values())), '比第四輪逐題': 變, '第五輪擋': {k: r['第五輪擋'] for k, r in res.items() if r.get('第五輪擋')}, '錯因': dict(why.most_common()), '逐題': res}
    out_path.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('模式', '統計', '比第四輪', '比第四輪逐題')}, ensure_ascii=False, indent=1))
    return d

def cmd_讀():
    import importlib.util
    import 免費AI池 as pool
    import 填表_Qwen as QW
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    _設定()
    base = V2._載(C100.REP)
    done = V2._載(REP) if REP.exists() else {}
    for k in sys.argv[2:]:
        done.pop(k, None)
        base.pop(k, None)
    calls = []

    def ask(p):
        for i in range(3):
            now = time.time()
            calls[:] = [x for x in calls if now - x < 60]
            if len(calls) >= 18:
                time.sleep(60 - (now - calls[0]) + random.uniform(1, 3))
            time.sleep(random.uniform(3.5, 6.0))
            calls.append(time.time())
            try:
                o = pool.ask('nvidia', p, model=V1.MINI, max_tokens=1500, timeout=240, no_think=True)
                return re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip()
            except Exception as e:
                print('  nim 失敗，等一下：', type(e).__name__, str(e)[:80], flush=True)
                time.sleep(random.uniform(30, 60) * (i + 1))
        return None
    todo = []
    for k, q in _題們():
        if k in done:
            continue
        x = base.get(k)
        a = (x or {}).get('重填') or (x or {}).get('reply')
        if k.endswith('~五變形') or not a:
            todo.append((k, q, None))
            continue
        t = T.出表(q)
        if T.查第五輪(t, T.解析表(a)):
            todo.append((k, q, a))
    print('待讀', len(todo), [k for k, _, _ in todo], flush=True)
    for i, (k, q, a) in enumerate(todo, 1):
        ok, *_ = pm.check(q)
        if not ok:
            print('隱私篩擋：', k)
            continue
        t = T.出表(q)
        rec = {'key': k, 'reply': a, '重填': None, '退回': [], '第五輪': True}
        if a is None:
            a = ask(QW.prompt1(t))
            rec['reply'] = a
        if a:
            qs = _查表(t, T.解析表(a))
            if qs:
                rec['退回'] = qs
                rec['重填'] = ask(QW.prompt2(t, a, qs[:4]))
        with open(REP, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if rec['reply'] else '沒回')}{(' 退回重填' if rec['退回'] else '')}", flush=True)
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'離線': lambda: _判(V2._載(C100.REP), D / 'result_取題100v5_離線.json', '離線：第四輪回覆＋第五輪編譯器', C100._題們()), '讀': cmd_讀, '判': lambda: _判(_載(), OUT, '第五輪：被擋的題 NIM 重填＋第五輪編譯器', _題們())}[sys.argv[1]]()
