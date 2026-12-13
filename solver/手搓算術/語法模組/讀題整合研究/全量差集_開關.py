# -*- coding: utf-8 -*-
import json, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / '資訊句' / '自動放積木'))
import 自動放積木 as A
rid = sys.argv[1]
A.G.load_brain('工作區')
res = {}
for on in (False, True):
    A.G.B._RULE_FORCE[rid] = on
    res[on] = {f'{s}|{p}': A.G.run_problem(s, p, se, rd)[0] for s, p, se, rd in A.all_sources()}
gold = A.G.R.load_gold('未解')
T, rows = (Counter(), [])
for k, r0 in res[False].items():
    r1 = res[True][k]
    pid = k.split('|')[1]
    j0 = '拒' if r0['status'] != 'ok' else A.RT.judge(r0['value'], gold.get(pid))
    j1 = '拒' if r1['status'] != 'ok' else A.RT.judge(r1['value'], gold.get(pid))
    T[f'{j0}→{j1}'] += 1
    if (j0, r0.get('value')) != (j1, r1.get('value')):
        rows.append({'鍵': k, '前': j0, '後': j1, '前值': r0.get('value'), '後值': r1.get('value'), '標答': gold.get(pid), '後拒因': r1.get('拒答原因'), '新未讀': [f"{x.get('理由')}｜{str(x.get('原文'))[:90]}" for x in r1.get('未讀') or [] if x not in (r0.get('未讀') or [])][:3]})
out = {'開關': rid, '題數': len(res[False]), '轉移': dict(T), '改變': rows}
Path(sys.argv[2] if len(sys.argv) > 2 else HERE / f'全量差集_{rid}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding='utf-8')
print(len(res[False]), '鍵；轉移', dict(T))
for r in rows:
    print(' ', r['鍵'], r['前'], '→', r['後'], r['前值'], '→', r['後值'], '標答', r['標答'], r['後拒因'], r['新未讀'])
