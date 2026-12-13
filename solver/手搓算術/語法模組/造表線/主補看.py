# -*- coding: utf-8 -*-
import json, sys
from fractions import Fraction as F
集 = sys.argv[1]

def 判(x):

    def n(s):
        try:
            return F(str(s).replace(',', '').replace('%', ''))
        except Exception:
            return None
    if x['答'] == 'None':
        return '該拒而拒' if n(x['標']) is None else '拒'
    return '對' if n(x['標']) is not None and n(x['答']) == n(x['標']) else '錯'
a = {json.loads(l)['id']: json.loads(l) for l in open(f'主補_原_{集}.jsonl')}
b = {json.loads(l)['id']: json.loads(l) for l in open(f'主補_新_{集}.jsonl')}
import collections
print('原', dict(collections.Counter((判(x) for k, x in a.items() if k in b))), '新', dict(collections.Counter((判(x) for k, x in b.items() if k in a))), '共', len(set(a) & set(b)))
for k in a:
    if k in b and a[k]['答'] != b[k]['答']:
        print(k, '標', a[k]['標'], '原', a[k]['答'], 判(a[k]), '→ 新', b[k]['答'], 判(b[k]), '|', b[k]['因'][:70] or a[k]['因'][:70])
