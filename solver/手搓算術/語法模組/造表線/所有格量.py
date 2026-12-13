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
import 造表2 as Z
人 = '(?:friends?|brothers?|sisters?|mom|mother|dad|father|parents?|cousins?|uncle|aunt|grandmother|grandma|grandfather|grandpa|grandparents?|son|daughter|children|kids?|wife|husband|neighbors?|teacher|classmates?|family|siblings?|roommates?|boss|coworkers?|nephew|niece|students?|team(?:mates?)?|partner|coach|mother-in-law|baby|twin)'
式 = re.compile("\\b(?:his|her|their|[A-Z][a-z]+'s) (?:(?:best|little|big|older|younger|two|three|four|\\d+|new|old|own|other|twin|elder) )*" + 人 + '\\b')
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
R = [x for x in R if 式.search(x[1])]
c = collections.Counter()
因 = collections.Counter()
例 = collections.defaultdict(list)
for k, q, a in R:
    Z.追蹤 = []
    try:
        Z.造(q)
    except Exception:
        pass
    tr = Z.追蹤 or []
    Z.追蹤 = None
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, repr(e))
    狀 = '拒' if v is None else '對' if F(str(v)) == F(a) else '錯'
    c[狀] += 1
    if 狀 != '對':
        壞 = [(s, x) for s, 行, b0, b1, x, 名 in tr if x and 式.search(s)]
        鍵 = re.sub('[：（].*', '', 壞[0][1]) if 壞 else '（卡在別句或問句）'
        因[鍵] += 1
        例[鍵].append((k, 壞[0][0][:110] if 壞 else str(t).split('\n')[0][:80]))
print(哪, '有所有格＋人的題', len(R), dict(c))
for k, n in 因.most_common(14):
    print(f'  {n:3d} {k}')
    if len(sys.argv) > 2:
        for x in 例[k][:4]:
            print('        ', x)
