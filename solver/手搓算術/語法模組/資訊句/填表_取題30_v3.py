# -*- coding: utf-8 -*-
from __future__ import annotations
import json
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
import 填表_取題30_v2 as V2
import 填表_取題30 as V1
import 取題
D = T.OUTD
REP = D / '取題30v3_回覆.jsonl'
OUT = D / 'result_取題30v3.json'
三變形 = {'三1': ('Kim spends 12 minutes washing the car, a third as long drying it, and twice that combined time waxing it. How many minutes does the whole job take?', '48'), '三2': ('In a game, Omar made 5 three-point baskets and 6 two-point baskets. How many points did he score?', '27'), '三3': ('A bakery sells 9 loaves per hour and each loaf costs $4. How much money does it make if it sells for 7 hours?', '252'), '三4': ('Rita scored 80, 90 and 70 on three quizzes. Her fourth quiz score was the average of those three. What was her total over all four quizzes?', '320'), '三5': ('Paul had 40 marbles. He lost three-eighths of them. How many marbles does he have now?', '25'), '三6': ('Zoe handed out 18 flyers. Max handed out 4 more than three times as many flyers as Zoe. How many flyers did Max hand out?', '58')}
_V2設定 = V2._設定

def _設定():
    _V2設定()
    T.部分花費走帳 = True
    T.跨句錨定 = True
    T.第三輪選單 = True
    T.名詞原形 = True
    T._LEM.clear()
    anchor = '`N# less than part N# of S#` ("4 more than one-third of S1", "2 less than half of S1")\n'
    if T.第三輪選單說明 not in T.說明 and anchor in T.說明:
        T.說明 = T.說明.replace(anchor, anchor.rstrip('\n') + ' |\n' + T.第三輪選單說明, 1)
    T._TAB.clear()
_V2題們 = V2._題們

def _題們():
    return _V2題們() + [(f'{k}~三變形', v[0]) for k, v in 三變形.items()]

def _標答(items):
    g = {k: 取題.取(k, 標答=True)['標答'] for k, _ in items if '~' not in k}
    g |= {f'{k}~變形': v[1] for k, v in V1.變形.items()}
    g |= {f'{k}~新變形': v[1] for k, v in V2.新變形.items()}
    g |= {f'{k}~三變形': v[1] for k, v in 三變形.items()}
    return g

def _判(rep_path, out_path, label):
    import 填表第2輪 as P2
    import 讀法修補 as Mx
    S = Mx.setup()
    _設定()
    rep = V2._載(rep_path)
    items = _題們() if rep_path == REP else _V2題們()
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
            r['裸數字格'] = sum((1 for y in rows if len(y['cells']) > 2 and re.search('\\d', y['cells'][2]) and (not re.fullmatch('N\\d+', y['cells'][2].strip()))))
            r['重填後仍有表錯'] = len(V2.查表(t, rows))
        res[k] = r | {'回覆': a or '', '退回': (x or {}).get('退回', []), '表': T.表文字(t)}
    gold = _標答(items)
    grp_of = lambda k: '三變形' if k.endswith('~三變形') else '新變形' if k.endswith('~新變形') else '變形' if '~' in k else '原題'
    c, why, m = ({g: Counter() for g in ('原題', '變形', '新變形', '三變形')}, Counter(), Counter())
    for k, r in res.items():
        if r['status'] == '沒回':
            j = '沒回'
        elif r['status'] != 'ok':
            j = '拒'
        else:
            j = '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        r['判'], r['標答'] = (j, gold[k])
        c[grp_of(k)][j] += 1
        if j in ('拒', '錯') and r['status'] not in ('沒回', '格式錯'):
            層, 類 = P2.分類(r)
            r['錯因'] = f'{層}／{類}' if j == '拒' else '答錯（編得出、值不對）'
            why[r['錯因']] += 1
        m['裸數字格'] += r.get('裸數字格', 0)
        m['退回重填'] += bool(r.get('退回'))
    v2 = json.loads((D / 'result_取題30v2.json').read_text(encoding='utf-8'))
    變 = Counter()
    for k, r in res.items():
        o = v2['逐題'].get(k, {}).get('判')
        if o and o != r['判']:
            變[f"{o}→{r['判']}"] += 1
            r['比第二輪'] = f"{o}→{r['判']}"
    d = {'作者': 'Claude子代理-D線長（#352 第三輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '模式': label, '統計': {k: dict(v) for k, v in c.items() if v}, '第二輪統計': v2['統計'], '比第二輪': dict(變), '比第二輪逐題': {k: r['比第二輪'] for k, r in res.items() if r.get('比第二輪')}, '錯因': dict(why.most_common()), '指標': dict(m), '逐題': res}
    out_path.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('模式', '統計', '第二輪統計', '比第二輪', '比第二輪逐題', '錯因', '指標')}, ensure_ascii=False, indent=1))

def cmd_讀():
    _設定()
    V2.REP = REP
    V2._設定 = _設定
    V2._題們 = _題們
    V2.cmd_讀()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'離線': lambda: _判(V2.REP, D / 'result_取題30v3_離線.json', '離線：第二輪回覆＋第三輪編譯器'), '讀': cmd_讀, '判': lambda: _判(REP, OUT, '第三輪：NIM 重讀＋第三輪編譯器／選單')}[sys.argv[1]]()
