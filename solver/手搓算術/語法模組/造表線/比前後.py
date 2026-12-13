# -*- coding: utf-8 -*-
import json, sys
from fractions import Fraction as F

def n(x):
    try:
        return F(str(x).replace(',', '').replace('$', '').strip())
    except Exception:
        return None
a = {json.loads(l)['題號']: json.loads(l)['樹答'] for l in open(sys.argv[1])}
b = {json.loads(l)['題號']: json.loads(l)['樹答'] for l in open(sys.argv[2])}
標 = {json.loads(l)['題號']: json.loads(l)['標'] for l in open('表對照.jsonl')} if len(sys.argv) > 3 else {}
新 = [i for i in b if a.get(i) == 'None' and b[i] != 'None']
print(len(b), '有答', sum((v != 'None' for v in b.values())), '| 答→拒', [i for i in b if a.get(i) != 'None' and b[i] == 'None'][:8], '| 答變了', [i for i in b if a.get(i) != 'None' and b[i] != 'None' and (n(a[i]) != n(b[i]))][:8])
print('拒→答', len(新), '其中對 %d 錯 %s' % (sum((n(b[i]) == n(標[i]) for i in 新)), [(i, b[i], 標[i]) for i in 新 if n(b[i]) != n(標[i])]) if 標 else 新[:8])
if 標:
    print('全部錯', [(i, b[i], 標[i]) for i in b if b[i] != 'None' and n(b[i]) != n(標[i])][:8])
