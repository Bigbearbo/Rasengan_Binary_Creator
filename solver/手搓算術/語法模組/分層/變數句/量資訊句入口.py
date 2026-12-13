# -*- coding: utf-8 -*-
import collections
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from 量圓回 import 開發
import 資訊句入口 as E
計, 例 = (collections.Counter(), {})
for k, x in 開發.items():
    全 = True
    for l in x['卡']:
        if not l.strip():
            continue
        try:
            句 = E.行轉資訊句(l)
            回 = E.句轉卡行(句)
        except Exception as e:
            計['例外'] += 1
            例.setdefault('例外', (k, l[:120], str(e)[:120]))
            全 = False
            continue
        a, b = (E._本體(E.正規尾(l)), E._本體(回))
        if not E._同(a, b):
            計['本體不同'] += 1
            例.setdefault('本體不同', (k, l[:120], 回[:120]))
            全 = False
        elif E.J.parse_one(E.正規尾(l)).get('原文') != E.J.parse_one(回).get('原文'):
            計['原句不同'] += 1
            例.setdefault('原句不同', (k, l[:120], 回[:120]))
            全 = False
        else:
            計['行同'] += 1
            ra, rb = (l.strip(), 回.strip())
            ta, tb = (ra[E.J._body_end(ra):].strip().lstrip('.').strip(), rb[E.J._body_end(rb):].strip().lstrip('.').strip())
            if ta != tb:
                計['句尾不同'] += 1
                例.setdefault('句尾不同', (k, l[:120], 回[:120]))
                全 = False
    計['卡全同' if 全 else '卡有差'] += 1
out = {'計': dict(計), '行種類': dict(E.計), '例': 例}
(HERE / '結果' / '資訊句入口_往返.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print(json.dumps(out, ensure_ascii=False, indent=1)[:3000])
