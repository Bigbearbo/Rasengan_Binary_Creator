# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
from fractions import Fraction
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
哪, 設 = (sys.argv[1], sys.argv[2])
Z.點名通報 = 設

def 數(x):
    x = str(x).replace(',', '').replace('$', '').strip()
    m = re.fullmatch('(-?\\d+)\\s+(\\d+)/(\\d+)', x)
    return Fraction(int(m.group(1))) + Fraction(int(m.group(2)), int(m.group(3))) if m else Fraction(x)
if 哪 == 'gpt':
    R = [(d['題號'], d['題目'], d['標答']) for d in (json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip())]
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    R = [(r['題號'], 全[int(r['題號'].split('-')[1])]['question'], 全[int(r['題號'].split('-')[1])]['answer'].split('####')[-1].strip().replace(',', '')) for r in (json.loads(l) for l in open('句級結果.jsonl'))]
c = collections.Counter()
報 = collections.Counter()
錯題 = []
for k, q, a in R:
    q = re.sub('\\s+', ' ', q).strip()
    try:
        v, t = Z.解(q)
    except Exception:
        v = None
    if v is None:
        st = '棄'
    else:
        try:
            st = '對' if Fraction(str(v)) == 數(a) else '錯'
        except Exception:
            st = '錯'
    c[st] += 1
    if Z.通報記 and v is not None:
        報[st] += 1
        if st == '錯':
            錯題.append((k, str(v), a, q[:260]))
print(哪, 設, dict(c), '｜有通報而答出來的', dict(報))
json.dump(錯題, open(f'通報錯_{哪}_{設}.json', 'w'), ensure_ascii=False, indent=0)
