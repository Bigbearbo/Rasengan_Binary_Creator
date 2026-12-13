# -*- coding: utf-8 -*-
import json, os, sys, re, collections
from fractions import Fraction
M = os.environ['語法模組']
sys.path.insert(0, M)
sys.path.insert(0, '.')
import 補丁, 造表2 as Z
Z.模式 = sys.argv[1] if len(sys.argv) > 1 else '正常'
全 = [json.loads(l) for l in open(M + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8') if l.strip()]
R = [json.loads(l) for l in open('句級結果.jsonl')]
帳 = collections.defaultdict(collections.Counter)

def 記(q, g, 源):
    v, t = Z.解(q)
    if v is None:
        st = '沒答'
    else:
        try:
            st = '對' if g is not None and Fraction(str(v)) == Fraction(str(g)) else '錯'
        except Exception:
            st = '錯'
    for k in list(Z.走過):
        帳[k][源 + st] += 1
for r in R:
    d = 全[int(r['題號'].split('-')[1])]
    記(re.sub('\\s+', ' ', d['question']).strip(), d['answer'].split('####')[-1].strip().replace(',', ''), 'G')
try:
    import 交易試
    import 換算試, 屬性試, 率試
    for q, a in 交易試.題 + 換算試.題 + 屬性試.題 + 率試.題:
        記(q, a, '自')
except Exception as e:
    print('自寫題沒跑', e)
出 = []
幹序 = ['指代', '量', '屬性', '事件', '率', '換算', '比較', '分數事件', '交易', '子句', '問句']
for k, c in sorted(帳.items(), key=lambda kv: (幹序.index(kv[0][0]) if kv[0][0] in 幹序 else 9, -sum(kv[1].values()))):
    出.append({'幹': k[0], '枝': k[1], 'GSM碰到': c['G對'] + c['G錯'] + c['G沒答'], 'GSM對': c['G對'], 'GSM錯': c['G錯'], '自寫碰到': c['自對'] + c['自錯'] + c['自沒答'], '自寫對': c['自對']})
json.dump(出, open('幹枝帳_' + Z.模式 + '.json', 'w'), ensure_ascii=False, indent=1)
print('| 樹幹 | 樹枝 | GSM 碰到 | 對 | 錯 | 自寫碰到 | 對 |')
print('|---|---|---|---|---|---|---|')
for x in 出:
    print(f"| {x['幹']} | {x['枝']} | {x['GSM碰到']} | {x['GSM對']} | {x['GSM錯']} | {x['自寫碰到']} | {x['自寫對']} |")
