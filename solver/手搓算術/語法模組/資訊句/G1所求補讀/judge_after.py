# -*- coding: utf-8 -*-
import sys, os, json, collections
from fractions import Fraction
OUT, RES = (sys.argv[1], sys.argv[2])
MOD = '__internal__/資訊句'
sys.path.insert(0, MOD)
import 解析, 程式腦
D = json.load(open(os.path.join(OUT, 'repair_raw.json'), encoding='utf-8'))

def run(lines):
    try:
        r = 程式腦.solve(解析.parse(lines))
        return (r['status'], r.get('value'))
    except Exception:
        return ('refused', None)
pred = []
for r in D['res']:
    if not r['ok']:
        continue
    s0, v0 = run(r['facts'] + [r['orig_ask']])
    s1, v1 = run(r['facts'] + [r['new_ask']])
    if (s0 != 'ok') == (s1 != 'ok'):
        continue
    pred.append(dict(grp=r['grp'], id=r['id'], read=r['read'], kind='拒→答' if s1 == 'ok' else '答→拒', 原ask=r['orig_ask'].split(' "')[0], 新ask=r['new_ask'].split(' "')[0], 答=str(v1 if s1 == 'ok' else v0)))
json.dump(pred, open(os.path.join(OUT, 'frozen_flips.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
import 探索模式 as X
gold = X.load_gold()

def judge(v, g):
    try:
        return '對' if Fraction(str(v)) == Fraction(str(g).replace(',', '')) else '錯'
    except Exception:
        return '錯'
for p in pred:
    g = gold.get(p['id'])
    p['標答'] = g
    p['判'] = judge(p['答'], g) if g is not None else '無標答'
sec = {'說明': '預測（程式腦重算值）先寫進 frozen_flips.json 再讀標答；標答＝探索模式.load_gold（TRAIN未解_答案_離線驗收用_W70），判分＝缺一塊全掃.judge（Fraction 相等），即 回饋修正.py 的 S.X.load_gold／S.judge 口徑'}
for kind, name in (('拒→答', '拒→有答案（新 ask 的答）'), ('答→拒', '有答案→拒（原 ask 的答）')):
    xs = [p for p in pred if p['kind'] == kind]
    c = collections.Counter((p['判'] for p in xs))
    sec[name] = {'筆數': len(xs), '依組': dict(collections.Counter((p['grp'] for p in xs))), '對錯': dict(c), '對的例子': [{k: p[k] for k in ('id', 'read', '原ask', '新ask', '答', '標答')} for p in xs if p['判'] == '對'][:3], '錯的例子': [{k: p[k] for k in ('id', 'read', '原ask', '新ask', '答', '標答')} for p in xs if p['判'] == '錯'][:3], '對題號': [f"{p['id']}/{p['read']}" for p in xs if p['判'] == '對'], '錯題號': [f"{p['id']}/{p['read']}" for p in xs if p['判'] == '錯']}
R = json.load(open(RES, encoding='utf-8'))
R['不讀 gold／test'] = '補讀與程式腦重算階段沒讀；凍結後依協調者追加才讀標答判分（只寫在本 result.json，給 GPT 的 .md 不含標答）'
R['判分'] = sec
json.dump(R, open(RES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(sec, ensure_ascii=False, indent=1)[:4000])
