# -*- coding: utf-8 -*-
import json, os, sys, re, time, collections
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z, 事實旁路 as FB, 英文讀解 as ER
出 = '表對照.jsonl'
R = [json.loads(l) for l in open('GPT開發題.jsonl', encoding='utf-8') if l.strip()]
做過 = {json.loads(l)['題號'] for l in open(出)} if os.path.exists(出) else set()
f = open(出, 'a')
t0 = time.time()

def 形(表):
    if not 表:
        return None
    種 = collections.Counter()
    數 = []
    for L in 表.splitlines():
        L = L.split('#')[0].strip()
        m = re.match('^(?:t\\d+ )?(量|比較|移轉|移動|加總|重複|問)\\b', L)
        if not m or (m.group(1) == '量' and re.search(', 0\\)$|= \\?', L)):
            continue
        種[m.group(1) + (' ' + re.search('(差|倍)', L).group(1) if m.group(1) == '比較' and re.search('(差|倍)', L) else '')] += 1
        數 += re.findall('(?:=|倍 |差 )(-?\\d+(?:[./]\\d+)?)', L)
    return {'種': dict(種), '數': sorted(數)}
for d in R:
    if d['題號'] in 做過:
        continue
    if time.time() - t0 > 150:
        break
    q = re.sub('\\s+', ' ', d['題目']).strip()
    del FB.旁路[:]
    try:
        r = ER.解(q)
        主答 = str(r.get('value')) if r.get('status') == 'ok' else None
    except Exception:
        主答 = None
    主表 = [x for x in FB.旁路 if x['題'] == q]
    try:
        t, _ = Z.造(q)
    except Exception:
        t = None
    f.write(json.dumps({'題號': d['題號'], '主答': 主答, '主源': 主表[-1]['來源'] if 主表 else None, '主形': 形(主表[-1]['表']) if 主表 else None, '樹形': 形(t), '標': d['標答']}, ensure_ascii=False) + '\n')
f.close()
L = [json.loads(l) for l in open(出)]
c = collections.Counter()
for x in L:
    a, b = (x['主形'], x['樹形'])
    c['兩邊都有表·列種和數字都一樣' if a and b and (a == b) else '兩邊都有表·數字一樣列種不同' if a and b and (a['數'] == b['數']) else '兩邊都有表·不一樣' if a and b else '只有主線有表' if a else '只有樹有表' if b else '都沒有'] += 1
print(len(L), '/', len(R), dict(c))
