# -*- coding: utf-8 -*-
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import 共用前處理 as P
_a = [x for x in sys.argv[1:] if not x.startswith('--')]
標 = _a[0] if _a else str(HERE.parent / '英文階梯' / 'result_階梯.json')
d = json.loads(Path(標).read_text(encoding='utf-8'))
tot = {'題': 0, '單句': 0, '單句拒': 0, '單句對': 0, '單句錯': 0}
for 階, 資 in d['逐題'].items():
    one = [x for x in 資 if len(P.sentences(x['題'])) == 1]
    c = {'題': len(資), '單句': len(one), '單句拒': sum((x['判'] == '拒' for x in one)), '單句對': sum((x['判'] == '對' for x in one)), '單句錯': sum((x['判'] == '錯' for x in one))}
    print(階, c)
    for k in tot:
        tot[k] += c[k]
    if 階 == 'MAWPS' or '--例' in sys.argv:
        for x in one[:3]:
            print('   例：', x['題'][:120], '→', x['判'])
print('合計', tot)
