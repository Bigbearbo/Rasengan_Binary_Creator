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
參 = sys.argv[2] if len(sys.argv) > 2 else None
舊 = {json.loads(l)['題號']: json.loads(l) for l in open(os.path.join(HERE, f'掛接對照_{哪}.jsonl'))}
if 哪 == 'gpt':
    Q = {d['題號']: d['題目'] for d in (json.loads(l) for l in open(os.path.join(HERE, 'GPT開發題.jsonl'), encoding='utf-8') if l.strip())}
else:
    全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
    Q = {k: 全[int(k.split('-')[1])]['question'] for k in 舊}

def 解(k):
    q = re.sub('\\s+', ' ', Q[k]).strip()
    try:
        v, t = Z.解(q)
    except Exception as e:
        v, t = (None, '例外 ' + type(e).__name__)
    return (q, v, t)
名單檔 = os.path.join(HERE, f'拒題_{哪}.json')
if 參 == '建':
    出 = []
    for k, o in 舊.items():
        主 = o.get('主答')
        try:
            if 主 in (None, 'None') or F(str(主)) != F(o['金']):
                continue
        except Exception:
            continue
        if 解(k)[1] is None:
            出.append(k)
    json.dump(出, open(名單檔, 'w'), ensure_ascii=False)
    print('建好', len(出))
    sys.exit()
c = collections.Counter()
因數 = collections.Counter()
例 = collections.defaultdict(list)
for k in json.load(open(名單檔)):
    q, v, t = 解(k)
    金 = F(舊[k]['金'])
    if v is None:
        c['拒'] += 1
        因 = re.sub('[：:].*', '', str(t).split('\n')[0])[:26]
        因數[因] += 1
        例[因].append((k, str(t).split('\n')[0][:80], q))
    elif F(str(v)) == 金:
        c['拒→對'] += 1
    else:
        c['拒→錯'] += 1
        print('錯', k, v, '標', 金, '|', q[:200])
print(dict(c))
if 參:
    for 因, v in 例.items():
        if 參 in 因:
            for k, t, q in v[:int(sys.argv[3]) if len(sys.argv) > 3 else 12]:
                print(t, '|', q[:300])
else:
    for 因, n in 因數.most_common(14):
        print(n, 因)
