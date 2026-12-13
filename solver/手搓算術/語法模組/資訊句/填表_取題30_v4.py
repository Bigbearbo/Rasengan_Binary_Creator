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
import 填表_取題30_v3 as V3
import 填表_取題30_v2 as V2
import 填表_取題30 as V1
import 取題
D = T.OUTD
REP = D / '取題30v4_回覆.jsonl'
OUT = D / 'result_取題30v4.json'
四變形 = {'四1': ('A pool can hold 2000 liters and is half full. Workers drain 25% of the water in it. Then they add 10% of the water that is left. How many liters of water are in the pool in the end?', '825'), '四2': ('Lily picked 6 roses, 3 tulips and 5 daisies. Her brother picked 4 more flowers than Lily did in all. How many flowers did her brother pick?', '18'), '四3': ('Ben sold his old bike for $30 less than three times what he paid for it. He sold it for $150. How much did Ben pay for the bike?', '60'), '四4': ("Anna's rope is four times as long as Tom's rope. Anna's rope is 36 feet long. How long is Tom's rope?", '9'), '四5': ('Tim and Sue already had 5 stamps together. Then Tim bought 3 stamps and Sue bought 4 stamps. How many stamps do they have now?', '12')}
_V3設定 = V3._設定
_原查表 = V2.查表

def _設定():
    _V3設定()
    T.問總量守門 = True
    T.第四輪選單 = True
    anchor = '    `average of S#, S#, ...`\n'
    if T.第四輪選單說明 not in T.說明 and anchor in T.說明:
        T.說明 = T.說明.replace(anchor, anchor.rstrip('\n') + ' |\n' + T.第四輪選單說明, 1)
    T._TAB.clear()
_第四輪編譯退回 = ('compares ', 'this row is compared with the asked amount')

def _查表(t, rows):
    qs = _原查表(t, rows) + T.查第四輪(t, rows)
    if not qs:
        try:
            qs = [e for e in T.編譯(t, rows)['錯'] if any((s in e['問'] for s in _第四輪編譯退回))]
        except Exception:
            qs = []
    return qs
_V3題們 = V3._題們

def _題們():
    return _V3題們() + [(f'{k}~四變形', v[0]) for k, v in 四變形.items()]

def _標答(items):
    g = V3._標答([x for x in items if not x[0].endswith('~四變形')])
    g |= {f'{k}~四變形': v[1] for k, v in 四變形.items()}
    return g

def _grp(k):
    for s in ('四變形', '三變形', '新變形', '變形'):
        if k.endswith('~' + s):
            return s
    return '原題'

def _判(rep_path, out_path, label, items_fn):
    import 填表第2輪 as P2
    import 讀法修補 as Mx
    S = Mx.setup()
    _設定()
    rep = V2._載(rep_path)
    items = items_fn()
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
            r['重填後仍有表錯'] = len(_查表(t, rows))
        res[k] = r | {'回覆': a or '', '退回': (x or {}).get('退回', []), '表': T.表文字(t)}
    gold = _標答(items)
    c, why, m = ({g: Counter() for g in ('原題', '變形', '新變形', '三變形', '四變形')}, Counter(), Counter())
    for k, r in res.items():
        if r['status'] == '沒回':
            j = '沒回'
        elif r['status'] != 'ok':
            j = '拒'
        else:
            j = '對' if S.judge(r['value'], gold[k]) == '對' else '錯'
        r['判'], r['標答'] = (j, gold[k])
        c[_grp(k)][j] += 1
        if j in ('拒', '錯') and r['status'] not in ('沒回', '格式錯'):
            層, 類 = P2.分類(r)
            r['錯因'] = f'{層}／{類}' if j == '拒' else '答錯（編得出、值不對）'
            why[r['錯因']] += 1
        m['裸數字格'] += r.get('裸數字格', 0)
        m['退回重填'] += bool(r.get('退回'))
        m['第四輪退回'] += any(('asks for the amount at the end' in q['問'] or 'is ONE number' in q['問'] for q in r.get('退回', [])))
    v3 = json.loads((D / 'result_取題30v3.json').read_text(encoding='utf-8'))
    變 = Counter()
    for k, r in res.items():
        o = v3['逐題'].get(k, {}).get('判')
        if o and o != r['判']:
            變[f"{o}→{r['判']}"] += 1
            r['比第三輪'] = f"{o}→{r['判']}"
    d = {'作者': 'Claude子代理-D線長第二任（#352 第四輪）', '時間': time.strftime('%Y-%m-%d %H:%M'), '模式': label, '統計': {k: dict(v) for k, v in c.items() if v}, '第三輪統計': v3['統計'], '比第三輪': dict(變), '比第三輪逐題': {k: r['比第三輪'] for k, r in res.items() if r.get('比第三輪')}, '錯因': dict(why.most_common()), '指標': dict(m), '逐題': res}
    out_path.write_text(json.dumps(d, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
    print(json.dumps({k: d[k] for k in ('模式', '統計', '第三輪統計', '比第三輪', '比第三輪逐題', '錯因', '指標')}, ensure_ascii=False, indent=1))

def cmd_讀():
    _設定()
    V2.REP = REP
    V2._設定 = _設定
    V2._題們 = _題們
    V2.查表 = _查表
    V2.cmd_讀()
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    {'離線': lambda: _判(V3.REP, D / 'result_取題30v4_離線.json', '離線：第三輪回覆＋第四輪編譯器', _V3題們), '讀': cmd_讀, '判': lambda: _判(REP, OUT, '第四輪：NIM 重讀＋第四輪編譯器／選單', _題們)}[sys.argv[1]]()
