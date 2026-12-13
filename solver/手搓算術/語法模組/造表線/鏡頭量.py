# -*- coding: utf-8 -*-
import json, os, sys, re, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
try:
    import 補丁
except Exception:
    pass
import 英文讀解_省略還原
import 造表2 as Z
哪 = sys.argv[1]
if 哪 == 'gpt':
    R = [(d['題號'], d['題目'], str(d['標答'])) for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())]
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    R = []
    for l in open(os.path.join(HERE, '句級結果.jsonl')):
        k = json.loads(l)['題號']
        d = 全[int(k.split('-')[1])]
        R.append((k, re.sub('\\s+', ' ', d['question']).strip(), d['answer'].split('####')[-1].strip().replace(',', '')))

def 判(v, a):
    if v is None:
        return '拒'
    try:
        return '對' if abs(F(str(v)) - F(a)) < F(1, 1000) else '錯'
    except Exception:
        return '錯'
c = {m: collections.Counter() for m in ('舊守', '預設')}
錯 = []
for k, q, a in R:
    for m, 設 in (('舊守', '過去事件'), ('預設', '全部')):
        Z.點名通報 = 設
        try:
            v, _ = Z.解(q)
        except Exception:
            v = None
        x = 判(v, a)
        c[m][x] += 1
        if x == '錯':
            錯.append((m, k, str(v), a, q[:140]))
for m in c:
    print(哪, m, dict(c[m]))
for x in 錯:
    print('錯', x)
