# -*- coding: utf-8 -*-
import sys, json, re, collections, random
from pathlib import Path
R = str(Path(__file__).resolve().parents[1])
sys.path[:0] = [R]
import 接基本行
F = json.load(open(R + '/螺旋語版本表.json', encoding='utf-8'))['格式']['2']
代 = set('號 跟 誰 對誰 動 什麼 每什麼 主 指 從 物 甲 乙'.split())
句 = set()
for f in ('漏搬題_真標答_1225', 'Neon全_1219'):
    for l in open(f'{R}/分層/{f}.jsonl', encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            q = d.get('題目') or d.get('題')
            for s in re.split('(?<=[.?!]) +', q.strip()):
                句.add(s)
句 = sorted(句)
random.seed(11)
句 = random.sample(句, min(int(sys.argv[1]) if len(sys.argv) > 1 else 3000, len(句)))
c = collections.Counter()
例 = collections.defaultdict(list)
壞句 = n = 0
for s in 句:
    try:
        行 = 接基本行.基本行(s)
    except Exception:
        c['讀的時候當掉'] += 1
        continue
    n += 1
    有 = set()
    拆 = []
    for x in 行:
        k, *v = x.split('｜')
        if k in F['欄'] and len(v) == len(F['欄'][k]):
            d = dict(zip(F['欄'][k], v))
            拆.append((k, d))
            if k in ('詞', '字', '動', '代', '問'):
                有.add(d.get('號'))
    中 = set()
    for k, d in 拆:
        for f, v in d.items():
            if f in 代 and re.fullmatch('\\D+\\d+', v or '') and (v not in 有):
                中.add((k, f, '每/又一份類' if k == '用處' else ''))
                例[k, f].append((s[:90], v))
    for z in 中:
        c[z] += 1
    壞句 += any((z[0] != '用處' for z in 中))
print('句', n, '除了用處以外有懸空的句', 壞句)
print(c.most_common(20))
for k, v in 例.items():
    if k[0] != '用處':
        print(k, len(v), v[:4])
