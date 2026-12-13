# -*- coding: utf-8 -*-
import sys, os, json, re
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 字表, 造表2 as Z
from fractions import Fraction

def n(x):
    try:
        return Fraction(str(x).replace(',', '').replace('$', ''))
    except Exception:
        return None
Q = [json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf8') if l.strip()]

def 跑(題們):
    r = {}
    for d in 題們:
        try:
            v, _ = Z.解(d['題目'])
        except Exception:
            v = None
        r[d['題號']] = None if v is None else '對' if n(v) == n(d['標答']) else '錯'
    return r
出 = open('候選字驗_結果.jsonl', 'w', encoding='utf8')
for l in open(sys.argv[1], encoding='utf8'):
    if not l.strip():
        continue
    c = json.loads(l)
    w = c['字']
    根 = w[:-1] if w.endswith(('e', 'y')) else w
    題 = [d for d in Q if re.search('\\b' + 根 + '[a-z]{0,4}\\b', d['題目'].lower())][:80]
    前 = 跑(題)
    表_ = 字表.進 if c['向'] == '+' else 字表.出
    表_.append(w)
    字表._進原 = None
    後 = 跑(題)
    表_.remove(w)
    字表._進原 = None
    k = {'拒→對': 0, '拒→錯': 0, '對→拒': 0, '對→錯': 0}
    for i in 前:
        a, b = (前[i], 後[i])
        if a is None and b:
            k['拒→' + b] += 1
        if a == '對' and b != '對':
            k['對→' + ('拒' if b is None else '錯')] += 1
    收 = k['拒→對'] >= 1 and k['拒→錯'] == k['對→拒'] == k['對→錯'] == 0
    r = {'字': w, '向': c['向'], '含這字的題': len(題), **k, '判': '可收' if 收 else '沒用' if not any(k.values()) else '不收'}
    出.write(json.dumps(r, ensure_ascii=False) + '\n')
    print(r, flush=True)
