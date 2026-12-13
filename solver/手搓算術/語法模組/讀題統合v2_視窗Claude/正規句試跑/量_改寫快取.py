# -*- coding: utf-8 -*-
import sys, os, json, re, collections
sys.dont_write_bytecode = True
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
GM = os.path.abspath(os.path.join(HERE, '..', '..')) if os.path.isdir(os.path.join(HERE, '..', '..', '分層')) else '.'
sys.path[:0] = [GM, os.path.join(GM, '資訊句')]
from 分層 import 正規句 as N, 轉換層 as C
src = os.path.join(os.path.expanduser('~'), 'mnt', 'Agent共用', '專案', '手搓算術', '語法模組', '讀題整合研究', 'result_標準說法改寫_A.json')
d = json.load(open(src if os.path.exists(src) else os.path.join(GM, '讀題整合研究', 'result_標準說法改寫_A.json'), encoding='utf-8'))

def 切(t):
    return [x.strip().replace('§', '.') for x in re.findall('[^.?!]+(?:\\.(?=\\d)[^.?!]+)*[.?!]', re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\.', '\\1§', t))]

def 判(t, g):
    卡 = N.讀(切(t))
    try:
        r = C.答(卡, 開=C.寬, 行守門=C.層守門(卡))
    except Exception as e:
        return ('拒', '炸：' + repr(e)[:60], None)
    if r['status'] != 'ok':
        未 = [s['參數'][0] for s in 卡 if s['概念'] == '未讀']
        return ('拒', '未讀：' + 未[0] if 未 else str(r.get('reason')), None)
    try:
        ok = F(r['value']) == F(str(g).replace(',', ''))
    except Exception:
        ok = False
    return ('對' if ok else '錯', '', r['value'])
統 = collections.Counter()
他 = collections.Counter()
明 = []
未句 = collections.Counter()
for k, v in d['逐題'].items():
    試 = [x for x in (v.get('改寫器') or {}).get('試', []) if x.get('改寫')]
    if not 試:
        continue
    他[v['接後']['判']] += 1
    rs = [(判(x['改寫'], v['標答']), x) for x in 試]
    好 = [r for r in rs if not r[1].get('拒因')] or rs
    最 = next((r for r in 好 if r[0][0] == '對'), None) or next((r for r in 好 if r[0][0] == '錯'), None) or 好[0]
    統[最[0][0]] += 1
    if 最[0][0] == '拒' and 最[0][1].startswith('未讀：'):
        未句[re.sub('\\d[\\d,./]*', 'N', 最[0][1][3:])[:70]] += 1
    明.append({'題': k, '標答': v['標答'], '他們接後': v['接後']['判'], '分層': 最[0][0], '值': 最[0][2], '因': 最[0][1], '改寫': 最[1]['改寫'], '他們驗收拒因': 最[1].get('拒因')})
print('有改寫的題', sum(統.values()), '｜分層讀', dict(統), '｜#355 主線接後', dict(他))
print('兩邊', collections.Counter(((m['他們接後'], m['分層']) for m in 明)).most_common())
json.dump({'統計': dict(統), '他們': dict(他), '逐題': 明}, open(os.path.join(HERE, 'result_改寫快取_A.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for m in 明:
    if m['分層'] != '對':
        print(m['分層'], m['題'], '|', m['因'][:90], '|', m['改寫'][:230] if m['分層'] == '錯' else '')
