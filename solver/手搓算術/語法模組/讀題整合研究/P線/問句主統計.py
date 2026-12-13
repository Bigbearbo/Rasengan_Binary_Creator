# -*- coding: utf-8 -*-
import collections, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 問句量老實 as M
G = M.G
sys.path.insert(0, str(G))
import 問句規則 as QR
D = M.載標準()
nlp = QR._模型()
c = collections.Counter()
例 = collections.defaultdict(list)
for x in D:
    主 = x['主'].lower()
    d = nlp(x['問句'].replace('’', "'"))
    q = x['問句'].lower()
    人 = [t for t in d if QR._是名(t)]
    處 = [t for t in d if t.dep_ == 'pobj' and t.head.lower_ in ('in', 'on', 'at', 'inside', 'into', 'from') and (t.pos_ == 'NOUN')]
    if 主 in ('-', '所求'):
        k = '無主'
    elif 主 in ('he', 'she', 'they', 'it', 'i', 'we'):
        k = '代名詞'
    elif re.search('\\b' + re.escape(主) + '\\b', q):
        k = '主在問句'
    else:
        k = '主不在問句'
    kk = (k, '有人名' if 人 else '無人名', '有處所' if 處 else '無處所')
    c[kk] += 1
    if len(例[kk]) < 4:
        例[kk].append((x['問句'][:80], x['主']))
for k, v in sorted(c.items(), key=lambda kv: -kv[1]):
    print(v, k, 例[k][:2])
