# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
from fractions import Fraction as F
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
from 分層 import 轉換層 as C, 方言 as 方, 拆所求 as S, 正版卡翻譯 as T
模式 = '只問' if '只問' in sys.argv else '照參'
R = {}
for f in [G + '/正版卡/正版卡_共用.jsonl'] + sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if l.strip():
            x = json.loads(l)
            R.setdefault(x['題號'], x)
官 = {}
for i, l in enumerate(open(G + '/資訊句/自動放積木/資料/gsm8k_train_官方.jsonl', encoding='utf-8')):
    m = re.search('####\\s*(-?[\\d,\\.]+)', json.loads(l).get('answer', ''))
    官[f'train-{i}'] = m.group(1).replace(',', '') if m else None

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    return s2.rstrip('. ') + '. 出處（無）' if s2 != s and (not re.search('[\\"」]\\s*$', s2)) else line

def 判(r, k):
    if r.get('status') != 'ok':
        return '拒'
    try:
        return '對' if 官.get(k) is not None and F(str(r['value'])) == F(官[k]) else '錯'
    except Exception:
        return '錯'

def 乙路(x):
    卡 = [str(y) for y in x['卡']]
    參 = [y for y in 卡 if y.lstrip().startswith('參考算法(')]
    卡 = [y for y in 卡 if not y.lstrip().startswith('參考算法(')]
    if 模式 == '照參' and 參:
        m = re.match('\\s*參考算法\\((.*)\\)\\s*(#\\s*\\d+)?\\s*$', 參[-1].split(' "')[0].strip())
        if m:
            卡 = [y for y in 卡 if not y.lstrip().startswith('ask(')] + [f'ask({m.group(1)}). #99']
    if 模式 == '只問':
        問 = [y for y in 卡 if y.lstrip().startswith('ask(')]
        有式 = any((re.match('\\s*ask\\(\\s*(add|sub|mul|div|ceil|floor|round|max|min|neg|percent|average)\\(', y) for y in 問))
        if 有式:
            try:
                新, _, 狀 = S.拆卡(T.翻([正規尾(l) for l in 卡]))
            except Exception:
                新, 狀 = (None, '拆不了')
            if 狀 != '拆好':
                return {'status': '拒', 'reason': '所求裡的算式拆不掉'}
            卡 = 新
    try:
        ps = 方.讀卡(卡)
        return C.答(ps, 開=C.全功能, 行守門=C.層守門(ps))
    except Exception as e:
        return {'status': '拒', 'reason': '例外：' + repr(e)[:60]}
甲檔 = json.load(open(G + '/分層/result_正版卡全部' + ('_只問未知' if 模式 == '只問' else '_照參考算法') + '.json', encoding='utf-8'))['結果']
甲名 = [k for k in 甲檔 if '另報' not in k][-1] if 模式 == '只問' else '全功能'
甲 = 甲檔[甲名]['逐題（不含批次2）']
表 = collections.Counter()
逐 = {}
例 = collections.defaultdict(list)
for k, x in R.items():
    if k not in 甲:
        continue
    a = 甲[k]['判']
    r = 乙路(x)
    b = 判(r, k)
    合 = b if b != '拒' else a
    表['甲', a] += 1
    表['乙', b] += 1
    表['合', 合] += 1
    表[a, b] += 1
    逐[k] = {'甲': a, '乙': b, '合': 合, '乙答': r.get('value'), '標': 官.get(k), '乙拒因': str(r.get('reason') or '')[:60]}
    if (a, b) in (('對', '錯'), ('對', '拒'), ('錯', '對'), ('拒', '錯')) and len(例[a, b]) < 40:
        例[a, b].append(k)
n = len(逐)
print(f'模式：{模式}｜比 {n} 張（不含批次 2）｜甲路欄＝{甲名}')
for 路 in ('甲', '乙', '合'):
    print(f"  {路}路 對 {表[路, '對']}、錯 {表[路, '錯']}、拒 {表[路, '拒']}")
print('  甲→乙：', {f'{a}→{b}': 表[a, b] for a in ('對', '錯', '拒') for b in ('對', '錯', '拒') if 表[a, b]})
for kk, v in 例.items():
    print(f'  {kk[0]}→{kk[1]} 例：', v[:14])
json.dump({'模式': 模式, '張數': n, '甲路欄': 甲名, '統計': {f'{a}|{b}': v for (a, b), v in 表.items()}, '逐題': 逐}, open(os.path.join(這, f'result_兩路併看_{模式}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
