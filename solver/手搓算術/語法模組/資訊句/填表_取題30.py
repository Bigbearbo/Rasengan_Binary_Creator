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
import 填表_Qwen as QW
import 取題
D = T.OUTD
REP = D / '取題30_回覆.jsonl'
OUT = D / 'result_取題30.json'
MINI = 'minimaxai/minimax-m3.1-flash'
種子, 題數 = (352, 30)
變形 = {'train-1954': ("Mia's cat has 9 fleas and four times as many mites as fleas. How many pests in total are on the cat?", '45'), 'train-2707': ("Sofia biked 21 miles. Tom biked 4 miles more than one-third of Sofia's distance. Together, how many miles did the two of them bike?", '32'), 'train-1198': ('Lena keeps $150 in her purse. She uses three-fifths of it. How much money remains?', '60'), 'train-3013': ('Kara curls 12 pounds for 8 repetitions, and she does 4 sets. What total weight does she lift?', '384'), 'train-1492': ('Omar owns 11 pairs of socks. Lily owns 4 fewer pairs. How many pairs do the two own together?', '18'), 'train-614': ('Ben handed out 21 leaflets on the north road. Carla delivered seven more than three times as many leaflets as Ben. How many leaflets did Carla deliver?', '70')}

def 抽題():
    ids = [d['題號'] for d in 取題.開發題()]
    random.Random(種子).shuffle(ids)
    return ids[:題數]

def _載回覆():
    out = {}
    if REP.exists():
        for line in REP.read_text(encoding='utf-8').splitlines():
            if line.strip():
                x = json.loads(line)
                out[x['key']] = x['reply']
    return out

def _題們():
    items = [(k, 取題.取(k)['題目']) for k in 抽題()]
    items += [(f'{k}~變形', v[0]) for k, v in 變形.items()]
    return items

def cmd_讀():
    import importlib.util
    import 免費AI池 as pool
    spec = importlib.util.spec_from_file_location('privacy', '__internal__/隱私篩.py')
    pm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pm)
    T.數字表v2 = True
    T._TAB.clear()
    done = _載回覆()
    todo = [(k, q) for k, q in _題們() if k not in done]
    print('待讀', len(todo), flush=True)
    for i, (k, q) in enumerate(todo, 1):
        ok, *_ = pm.check(q)
        if not ok:
            print('隱私篩擋：', k)
            continue
        p = QW.prompt1(T.出表(q))
        o = None
        for _ in range(3):
            try:
                time.sleep(random.uniform(2.5, 4.5))
                o = pool.ask('nvidia', p, model=MINI, max_tokens=1500, timeout=240, no_think=True)
                o = re.sub('<think>.*?</think>', '', o or '', flags=re.S).strip()
                break
            except Exception as e:
                print('  nim 重試：', type(e).__name__, str(e)[:80], flush=True)
                time.sleep(random.uniform(10, 30))
        if o:
            with open(REP, 'a', encoding='utf-8') as f:
                f.write(json.dumps({'key': k, 'reply': o}, ensure_ascii=False) + '\n')
        print(f"{i}/{len(todo)} {k} {('ok' if o else '沒回')}", flush=True)

def cmd_判():
    import 填表第2輪 as P2
    import 讀法修補 as Mx
    S = Mx.setup()
    T.數字表v2 = True
    T._TAB.clear()
    rep = _載回覆()
    items = _題們()
    res, c, why, m = ({}, {'原題': Counter(), '變形': Counter()}, Counter(), Counter())
    for k, q in items:
        a = rep.get(k)
        rows = T.解析表(a) if a else []
        t = T.出表(q)
        if a is None:
            r = {'status': '沒回'}
        elif not rows:
            r = {'status': '格式錯'}
        else:
            r = T.跑(t, rows, 覆蓋線=False)
            r['裸數字格'] = sum((1 for x in rows if len(x['cells']) > 2 and re.search('\\d', x['cells'][2]) and (not re.fullmatch('N\\d+', x['cells'][2].strip()))))
        res[k] = r | {'回覆': a or '', '表': T.表文字(t)}
    gold = {k: 取題.取(k, 標答=True)['標答'] for k, _ in items if '~' not in k}
    gold |= {f'{k}~變形': v[1] for k, v in 變形.items()}
    for k, r in res.items():
        grp = '變形' if '~' in k else '原題'
        if r['status'] == '沒回':
            j = '沒回'
        elif r['status'] != 'ok':
            j = '拒'
        else:
            j = '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        r['判'], r['標答'] = (j, gold[k])
        c[grp][j] += 1
        if j in ('拒', '錯') and r['status'] not in ('沒回', '格式錯'):
            層, 類 = P2.分類(r)
            r['錯因'] = f'{層}／{類}' if j == '拒' else '答錯（編得出、值不對）'
            why[r['錯因']] += 1
        elif r['status'] == '格式錯':
            r['錯因'] = '格式錯（沒有表格列）'
            why[r['錯因']] += 1
        m['裸數字格'] += r.get('裸數字格', 0)
        m['編不出'] += r['status'] == '編不出'
        m['有編譯錯'] += bool(r.get('錯'))
    d = {'作者': 'Claude子代理-#352填表介面', '時間': time.strftime('%Y-%m-%d %H:%M'), '讀者': f'NIM {MINI}（關思考）', '抽題': f'取題.開發題() 種子 {種子} 前 {題數}', '統計': {k: dict(v) for k, v in c.items()}, '錯因': dict(why.most_common()), '指標': dict(m), '逐題': res}
    OUT.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('統計', '錯因', '指標')}, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'讀': cmd_讀, '判': cmd_判, '題': lambda: print('\n'.join((f'{k}\t{q}' for k, q in _題們())))}[sys.argv[1]]()
