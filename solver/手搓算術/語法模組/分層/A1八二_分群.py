# -*- coding: utf-8 -*-
import json
import re
import sys
from collections import Counter, defaultdict
f = sys.argv[1]
rows = [json.loads(l) for l in open(f, encoding='utf-8') if l.strip()]
print('總', len(rows), Counter(((r['尺'], r['判']) for r in rows)))

def 群(r):
    if r['判'] == '錯':
        return '錯答｜' + str(r['路'])
    c = r.get('拒因') or ''
    頭 = re.split('[：｜:]', c)[0][:20] or '(無拒因)'
    卡 = ''
    m = re.search('卡在：([^｜]*)', c)
    if m:
        卡 = m.group(1)[:18]
    return 頭 + ('｜' + 卡 if 卡 else '')
g = defaultdict(list)
for r in rows:
    if r['判'] in ('拒', '錯'):
        g[群(r)].append(r)
for k, v in sorted(g.items(), key=lambda kv: -len(kv[1]))[:int(sys.argv[2]) if len(sys.argv) > 2 else 25]:
    print(len(v), k, '|', v[0]['題號'])
