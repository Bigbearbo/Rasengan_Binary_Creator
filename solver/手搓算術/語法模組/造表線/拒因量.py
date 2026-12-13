# -*- coding: utf-8 -*-
import json, os, sys, re, collections
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get('語法模組') or os.path.dirname(HERE)
sys.path.insert(0, M)
sys.path.insert(0, HERE)
import 英文讀解_省略還原
import 造表2 as Z
哪 = sys.argv[1]
找 = sys.argv[2] if len(sys.argv) > 2 else None
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}
c = collections.Counter()
例 = collections.defaultdict(list)
for k, o in 舊.items():
    主 = o.get('主答')
    try:
        if 主 in (None, 'None') or F(str(主)) != F(o['金']):
            continue
    except Exception:
        continue
    q = re.sub('\\s+', ' ', Q[k]).strip()
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, '例外 ' + type(e).__name__)
    if v is not None:
        continue
    因 = re.sub('[：:].*', '', str(t).split('\n')[0])[:26]
    c[因] += 1
    例[因].append((k, o['金'], str(t).split('\n')[0][:90], q))
if 找:
    for 因, v in 例.items():
        if 找 in 因:
            for k, 金, t, q in v[:int(sys.argv[3]) if len(sys.argv) > 3 else 12]:
                print(k, '標', 金, '|', t, '\n   ', q[:330])
else:
    for 因, n in c.most_common(40):
        print(n, 因, '|', 例[因][0][3][:110])
    print('合計', sum(c.values()))
