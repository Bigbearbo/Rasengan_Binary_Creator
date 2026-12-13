# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
INFO = Path('__internal__/資訊句')
sys.path.insert(0, str(INFO))
import 填表_G1影子_改寫 as RW
import 範圍守門 as G
todo = RW.題單()
d = json.loads((INFO / '填表讀題/result_G1影子_改寫.json').read_text(encoding='utf-8'))
FIX = {('train-2030', 1): '21/2', ('train-2030', 2): '7', ('train-4925', 2): '70', ('train-439', 1): '56'}
DROP = {('train-1153', 1), ('train-1153', 2)}
items = []
for k, t in d['逐題'].items():
    if not t.get('改寫'):
        continue
    import re
    if not G.可用(re.sub('-v\\d+$', '', k), todo[k]['q']):
        print('範圍守門擋', k)
        continue
    items.append({'id': k, '型': '原', 'q': todo[k]['q'], '標答': todo[k]['值'], '來源': t['來源']})
    for i, rw in enumerate(t['改寫'], 1):
        if '新標答' not in rw:
            continue
        if (k, i) in DROP:
            continue
        g = FIX.get((k, i), rw['新標答'])
        items.append({'id': f'{k}#r{i}', '原': k, '型': '改', 'q': rw['題'], '標答': g, '存檔標答': rw['新標答'], '修正': (k, i) in FIX, '算式': rw['算式']})
out = Path(sys.argv[1])
out.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(items), sum((x['型'] == '原' for x in items)), sum((x['型'] == '改' for x in items)))
