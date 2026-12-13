# -*- coding: utf-8 -*-
import sys, json
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / '資訊句' / '校正卡'))
import 校正卡 as K
rows = json.loads((HERE / '正版卡_校正卡清單.json').read_text(encoding='utf-8'))
做, 擋, 略 = (0, [], 0)
for r in rows:
    if r['證據']['分層核心寬'] != '判對':
        略 += 1
        continue
    if not K._可用(r['題號']):
        擋.append(r['題號'])
        continue
    if '--真的寫' in sys.argv:
        K.登記卡(r['題號'], [tuple(x) for x in r['原卡']], [tuple(x) for x in r['新卡']], r['原版本'], r['證據'], r['誰抓到'], r['狀態'], 來源=r['來源'])
    做 += 1
print('已登記' if '--真的寫' in sys.argv else '試跑：會登記', 做, '筆；分層核心沒判對而略過', 略, '；範圍守門擋', len(擋), 擋[:5])
