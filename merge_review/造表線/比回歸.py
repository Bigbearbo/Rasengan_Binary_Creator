# -*- coding: utf-8 -*-
import json, sys
from fractions import Fraction as F
for 集 in ('gsm', 'gpt'):
    舊 = {json.loads(l)['題號']: json.loads(l) for l in open(f'掛接對照_{集}.jsonl')}
    c = {'對': 0, '錯': 0, '拒': 0}
    錯 = []
    失 = []
    for l in open(f'樹回歸_{集}.jsonl'):
        x = json.loads(l)
        o = 舊[x['題號']]
        if x['樹答'] == 'None':
            c['拒'] += 1
            if o['樹答'] != 'None':
                失.append(x['題號'])
        elif F(x['樹答']) == F(o['金']):
            c['對'] += 1
        else:
            c['錯'] += 1
            錯.append(x['題號'])
    print(集, c, '錯', 錯[:10], '原對今拒', len(失), 失[:6])
