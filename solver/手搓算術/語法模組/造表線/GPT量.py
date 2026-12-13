# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
出 = sys.argv[1] if len(sys.argv) > 1 else 'GPT量.jsonl'
R = [json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip()]
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()

def 數(x):
    x = str(x).replace(',', '').replace('$', '').strip()
    m = re.fullmatch('(-?\\d+)\\s+(\\d+)/(\\d+)', x)
    if m:
        return Fraction(int(m.group(1))) + Fraction(int(m.group(2)), int(m.group(3)))
    return Fraction(x)
for d in R:
    if d['題號'] in 做過:
        continue
    if time.time() - t0 > 160:
        break
    q = re.sub('\\s+', ' ', d['題目']).strip()
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, '例外 ' + repr(e)[:50])
    if v is None:
        st = '棄'
    else:
        try:
            st = '對' if Fraction(str(v)) == 數(d['標答']) else '錯'
        except Exception:
            st = '錯?'
    f.write(json.dumps({'題號': d['題號'], '型': d.get('題型', ''), '造': st, '答': str(v), '標': d['標答'], '因': t.split('\n')[0][:50] if v is None else '', '枝': [list(x) for x in Z.走過][:30]}, ensure_ascii=False) + '\n')
    f.flush()
f.close()
L = [json.loads(l) for l in open(出)]
print(len(L), '/', len(R), dict(collections.Counter((x['造'] for x in L))))
