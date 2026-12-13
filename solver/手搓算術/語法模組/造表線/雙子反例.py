# -*- coding: utf-8 -*-
import sys, os, re, json
from fractions import Fraction
sys.path.insert(0, os.environ['語法模組'])
sys.path.insert(0, '.')
import 補丁, 造表2 as Z2
tot = [0, 0, 0]
for f in sys.argv[1:]:
    c = [0, 0, 0]
    for l in open(f, encoding='utf-8'):
        l = l.strip()
        if not l.startswith('{"id"'):
            continue
        try:
            d = json.loads(l)
        except Exception:
            m = re.search('"id":"(\\w+)".*?"(?:sentence_or_problem|problem)":"(.*?)","(?:wrong|likely|correct_reading)', l)
            a = re.search('"correct_answer":\\s*"?([\\-\\d./]+)', l)
            if not (m and a):
                print('讀不了', l[:40])
                continue
            d = {'id': m.group(1), 'problem': m.group(2), 'correct_answer': a.group(1)}
        q = d.get('problem') or d.get('sentence_or_problem')
        a = d.get('correct_answer')
        if '?' not in q:
            continue
        v, t = Z2.解(q)
        try:
            ok = v is not None and Fraction(str(v)) == Fraction(str(a))
        except Exception:
            ok = False
        k = 0 if ok else 1 if v is None else 2
        c[k] += 1
        tot[k] += 1
        if k == 2:
            print('錯', d['id'], '答', v, '標', a, '|', q[:150])
    print(os.path.basename(os.path.dirname(f))[-14:], '對', c[0], '棄', c[1], '錯', c[2])
print('合計 對', tot[0], '棄', tot[1], '錯', tot[2])
