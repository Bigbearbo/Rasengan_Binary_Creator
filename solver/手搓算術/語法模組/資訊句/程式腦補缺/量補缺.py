# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import 卡重判 as K
name = sys.argv[1]
ps = [p for p in sys.argv[2].split(',') if p]
B2 = K.setup()
for p in ps:
    B2.補缺強制[p] = True
P, gold = K.載入()
res = K.題判(P, gold)
base = json.load(open(HERE / '基準.json', encoding='utf-8'))
from collections import Counter
print(name, dict(Counter((v['判'] for v in res.values()))))
ch = [(k, base[k]['判'], v['判'], v['值'], v['標']) for k, v in res.items() if base[k]['判'] != v['判']]
print('變化', Counter(((a, b) for _, a, b, _, _ in ch)))
for c in ch:
    print('  ', c)
(HERE / f'量_{name}.json').write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding='utf-8')
