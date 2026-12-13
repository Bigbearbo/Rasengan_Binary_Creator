# -*- coding: utf-8 -*-
import json, os, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
模 = sys.argv[1]
結 = os.path.join(HERE, sys.argv[2])
卡檔 = sys.argv[3] if len(sys.argv) > 3 else '候選卡_5.jsonl'
卡 = {}
for l in open(os.path.join(HERE, 卡檔), encoding='utf-8'):
    if l.strip():
        x = json.loads(l)
        卡[x['題號']] = x
d = json.load(open(結, encoding='utf-8'))
if 模 == '倉鼠':
    逐 = {k: (v['判'], v.get('值'), v.get('路'), v.get('回話'), v.get('規劃拒')) for k, v in d['結果'].items()}
else:
    ks = [c for c in d['結果'] if '拆不了' not in c]
    r = d['結果'][ks[-1]]['逐題（不含批次2）']
    逐 = {k: (v.get('判'), v.get('值'), None, v.get('拒因'), None) for k, v in r.items()}

def 同(a, b):
    try:
        return F(str(a)) == F(str(b))
    except Exception:
        return False
錯, 計 = ([], {'對': 0, '拒': 0, '錯': 0})
for k, x in 卡.items():
    v = 逐.get(k)
    if not v:
        continue
    判, 值, 路, 話, 拒 = v
    if x['期望'] == '拒' and 判 == '對' and (值 is None):
        判 = '拒'
    elif 判 in ('對', '錯') or 判 == 'ANS':
        ok = x['期望'] != '拒' and 同(值, x['期望'])
        判 = '對' if ok else '錯'
    計[判] = 計.get(判, 0) + 1
    if 判 == '錯':
        錯.append((k, x['種'], x['期望'], 值, 路))
print(模, 計)
for e in 錯:
    print('錯', e)
過拒 = [k for k, x in 卡.items() if 逐.get(k) and 逐[k][0] == '拒' and (x['期望'] != '拒')]
print('期望有解卻拒', len(過拒))
