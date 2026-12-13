# -*- coding: utf-8 -*-
import sys, os, json
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], '重評legacy']
sys.path.insert(0, HERE)
import 量_兩種寫法 as M
期望 = {'train-80': ('拒', '出處'), 'train-131': ('拒', '出處'), 'train-82': ('拒', '漏數'), 'train-8': ('對', ''), 'train-86': ('對', '')}
舊 = {}
for l in open(M.LEGACY, encoding='utf-8'):
    if l.strip():
        x = json.loads(l)
        舊[x['題號'], x['寫法']] = x['改寫']
題 = {k: (q, a) for k, q, a in M.題目們()}
壞 = []
for k, (判, 因) in 期望.items():
    v, why, _ = M.判(舊[k, '列式'], 題[k][0], 題[k][1], 漏數=True)
    ok = v == 判 and why.startswith(因)
    print('✓' if ok else '✗', k, v, why[:70])
    if not ok:
        壞.append(k)
assert not 壞, 壞
print('OK')
