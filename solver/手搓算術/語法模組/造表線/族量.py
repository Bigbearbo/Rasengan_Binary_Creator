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
import 造表2 as Z, 事實表
哪 = sys.argv[1]
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
c = collections.Counter()
例 = collections.defaultdict(list)
for k, o in 舊.items():
    q = re.sub('\\s+', ' ', Q[k]).strip()
    try:
        v, t = Z.解(q)
    except Exception:
        v = None
    if v is None:
        continue
    c['樹有答'] += 1
    族, 因 = 事實表.族_存量移轉現在(t, Z.列源, Z.列源號, Z.原句們, Z.未實現列)
    if not 族:
        c['不是這一族·' + 因.split('：')[0]] += 1
        continue
    c['這一族'] += 1
    金 = F(o['金'])
    樹對 = F(str(v)) == 金
    主 = o.get('主答')
    主 = None if 主 in (None, 'None') else 主
    try:
        主對 = None if 主 is None else F(str(主)) == 金
    except Exception:
        主對 = False
    鍵 = ('樹對' if 樹對 else '樹錯') + '·' + ('主拒' if 主 is None else '主對' if 主對 else '主錯')
    c[鍵] += 1
    例[鍵].append(k)
print(哪, dict(c))
[print(' ', a, b[:6]) for a, b in 例.items() if '錯' in a or '主拒' in a]
