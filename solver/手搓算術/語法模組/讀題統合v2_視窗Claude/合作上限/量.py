# -*- coding: utf-8 -*-
import sys, os, json, collections, copy
sys.dont_write_bytecode = True
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [GM, os.path.join(GM, '資訊句'), HERE]
import 解析 as J
from 分層 import 閱讀測驗 as T, 轉換層 as C
from 夥伴 import 假夥伴
P = {d['id']: d for d in json.load(open(sys.argv[1], encoding='utf-8'))}
g = json.load(open(sys.argv[2], encoding='utf-8'))
金 = {}
for f in ('正版卡_共用.jsonl', '批次1_寫手A.jsonl'):
    for l in open(os.path.join(GM, '正版卡', f), encoding='utf-8'):
        if l.strip():
            x = json.loads(l)
            金.setdefault(x['題號'], x['卡'])

def 判(r, k):
    return '拒' if r['status'] != 'ok' else '對' if F(r['value']) == F(str(g[k]).replace(',', '')) else '錯'
T.雙問預設 = True
統 = {m: collections.Counter() for m in ('測驗', '合作')}
題數 = collections.Counter()
剩 = collections.Counter()
逐 = []
for k, 卡行 in sorted(金.items()):
    d = P.get(k)
    if not d or not (d['reads'].get('A') or {}).get('lines'):
        continue
    try:
        舊 = J.parse(d['reads']['A']['lines'])
        正版 = C.常識行(J.parse(卡行))
    except Exception:
        continue
    前 = 判(T.算(舊), k)
    行 = {'題號': k, '前': 前}
    夥 = 假夥伴(正版, d['question'])
    現 = {'卡': 舊}

    def 答1(q, 夥=夥):
        夥.現卡 = 舊
        return 夥(q)
    r = T.測驗(copy.deepcopy(舊), 答1, 題目=d['question'])
    統['測驗'][前, 判(r['結果'], k)] += 1
    題數['測驗'] += len(r['紀錄'])
    行['測驗'] = 判(r['結果'], k)
    卡 = copy.deepcopy(舊)
    夥2 = 假夥伴(正版, d['question'])
    問過, 待, n = (set(), None, 0)
    for _ in range(12):
        if 待 is not None:
            q, 待 = (待, None)
        else:
            q, _r = T.下一題(卡, 'en', 問過)
            if q is None:
                break
            問過.add((q['來源'], q['句號']))
        夥2.現卡 = 卡
        a = 夥2(q)
        n += 1
        卡, 待, 停, 變 = T.套用(卡, q, a)
        if 停:
            break
        if 變:
            問過.discard(('確認', None))
    後 = 判(T.算(卡), k)
    統['合作'][前, 後] += 1
    題數['合作'] += n
    行['合作'] = 後
    if 後 != '對':
        剩[str(T.算(卡).get('reason') or '算出來不對').split('（')[0].split('：')[0][:14]] += 1
    逐.append(行)
print('題數', len(逐), '｜前', dict(collections.Counter((x['前'] for x in 逐))))
for m in ('測驗', '合作'):
    print(m, '後', dict(collections.Counter((x[m] for x in 逐))), '｜轉移', {f'{a}→{b}': v for (a, b), v in sorted(統[m].items())}, '｜一共問了', 題數[m], '題')
print('合作之後還不對的卡在哪：', 剩.most_common(10))
json.dump({'說明': '假夥伴照正版卡回答；舊卡＝輸入包讀法 A；分層寬＋層守門單獨跑', '逐題': 逐}, open(os.path.join(HERE, 'result_合作上限.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
