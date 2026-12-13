# -*- coding: utf-8 -*-
import json, os, re, sys, random, glob
from collections import Counter, defaultdict
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
語法 = '__internal__/語法模組'
sys.path.insert(0, 語法)
sys.path.insert(0, HERE)
import 取題
import 變形庫 as K
N = 60
for a in sys.argv[1:]:
    if a.startswith('--數='):
        N = int(a[4:])
主檔 = os.path.join(語法, '分層', 'result_正版卡全部_方言_只問未知_K四c甲方言.json')
d = json.load(open(主檔, encoding='utf-8'))
ks = [k for k in d['結果'] if '拆不了' not in k]
主 = d['結果'][ks[-1]]['逐題（不含批次2）']
g = json.load(open('__internal__/result_只問未知_最近.json', encoding='utf-8'))
鼠 = g['結果']
dev = {}
for x in 取題.開發題(標答=True):
    dev[x['題號']] = x
主對 = {k for k, v in 主.items() if k in dev and v.get('判') == '對'}
鼠對 = {k for k, v in 鼠.items() if k in dev and v.get('判') == '對'}
print('開發', len(dev), '主鏈對', len(主對), '倉鼠對', len(鼠對), '聯集', len(主對 | 鼠對))

def 題型(x):
    t = x['題目']
    ask = [l for l in x['卡'] if l.startswith('ask(')]
    a = ask[0] if ask else ''
    low = t.lower()
    if '%' in t or 'percent' in low or '/100' in ' '.join(x['卡']):
        return '百分比'
    if re.search('\\b(twice|times|half|double|triple|third|fourth|ratio|quarter)\\b', low):
        return '倍數比例'
    if a.startswith('ask(div(') and re.search('\\b(each|per|equally|share|split|divided|every)\\b', low):
        return '均分'
    if re.search('rate\\([^)]*(day|week|hour|month|year|minute)', ' '.join(x['卡'])) or re.search('\\b(after|every|per) (day|week|hour|month|year|minute)|\\ba (day|week|hour|month)\\b', low):
        return '時間鏈'
    if re.search('\\b(give|take|sell|spend|buy|donate|lose)\\(', ' '.join(x['卡'])):
        return '移轉買賣'
    if 'price(' in ' '.join(x['卡']) and a.startswith('ask(mul('):
        return '總額'
    if re.search('\\b(more|less|fewer|than|difference|left|remain)\\b', low):
        return '比較'
    return '合計差'
池 = {}
壞 = Counter()
for k in sorted(主對 | 鼠對):
    x = dev[k]
    try:
        v = K.算(x['卡'])
    except K.失敗 as e:
        壞['求值:' + str(e)[:12]] += 1
        continue
    if v != F(x['標答']):
        壞['標答不符'] += 1
        continue
    nums = K.數字位(x['題目'], x['卡'])
    池[k] = {'型': 題型(x), '數': nums, '主': k in 主對, '鼠': k in 鼠對}
print('求值器可用', len(池), '壞', dict(壞))
print('池型別', Counter((v['型'] for v in 池.values())))
print('池可換數字', sum((1 for v in 池.values() if v['數'])))
rng = random.Random(1203)
層 = defaultdict(list)
for k, v in 池.items():
    if v['數']:
        層[v['型']].append(k)
型們 = sorted(層)
抽 = []
q = N // len(型們) if 型們 else 0
for t in 型們:
    L = 層[t][:]
    rng.shuffle(L)
    抽 += L[:q]
rest = [k for t in 型們 for k in 層[t] if k not in 抽]
rng.shuffle(rest)
抽 += rest[:max(0, N - len(抽))]
print('抽', len(抽), Counter((池[k]['型'] for k in 抽)))

def 新數(舊, rng):
    for _ in range(30):
        n = max(2, round(舊 * rng.uniform(0.5, 2.2)))
        if n != 舊:
            return n
    return 舊 + 3

def 生(k, 種, rng):
    x = dev[k]
    老 = 取題.取(k, 版='老實')
    題 = x['題目']
    卡甲, 卡乙 = (list(x['卡']), list(老['卡']))
    nums = 池[k]['數']
    別數 = set((int(m) for m in re.findall('\\d+', 題)))
    if 種 in ('數', '名物+數'):
        for _ in range(300):
            選 = nums if rng.random() < 0.6 else [n for n in nums if rng.random() < 0.6] or nums[:1]
            map_ = {}
            用 = set(別數)
            for n in 選:
                m = 新數(n, rng)
                if m in 用:
                    continue
                map_[n] = m
                用.add(m)
            if not map_:
                continue
            甲 = list(卡甲)
            for o, nw in map_.items():
                甲 = [K.換行數(l, o, nw) for l in 甲]
            try:
                v = K.算(甲)
            except K.失敗:
                continue
            if v.denominator != 1 or v <= 0 or v == F(x['標答']):
                continue
            乙 = list(卡乙)
            題2 = 題
            for o, nw in map_.items():
                乙 = [K.換行數(l, o, nw) for l in 乙]
                題2 = K.換文數(題2, o, nw)
            卡甲, 卡乙, 題 = (甲, 乙, 題2)
            期 = int(v)
            說 = {'數': map_}
            break
        else:
            return None
    else:
        期 = int(F(x['標答']))
        說 = {}
    if 種 in ('名物', '名物+數'):
        (a, b), 題3, m = K.換人物([卡甲, 卡乙], 題, rng)
        if not m['人'] and (not m['物']):
            return None
        try:
            if K.算(a) != F(期):
                return None
        except K.失敗:
            return None
        卡甲, 卡乙, 題 = (a, b, 題3)
        說.update(m)
    return {'原題': k, '種': 種, '型': 池[k]['型'], '題': 題, '卡甲': 卡甲, '卡乙': 卡乙, '期望': str(期), '說明': 說}
卡s = []
for k in 抽:
    for 種 in ('數', '名物', '名物+數'):
        r = 生(k, 種, rng)
        if r:
            卡s.append(r)
for i, c in enumerate(卡s, 1):
    c['題號'] = f'變形-獵1203f-{i:03d}'
print('變形卡', len(卡s), Counter((c['種'] for c in 卡s)))
json.dump({'抽': 抽, '池': {k: 池[k] for k in 抽}}, open(os.path.join(HERE, '抽樣.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
with open(os.path.join(HERE, '變形卡_6.jsonl'), 'w', encoding='utf-8') as f, open(os.path.join(HERE, '變形卡_6鼠.jsonl'), 'w', encoding='utf-8') as g2:
    for c in 卡s:
        f.write(json.dumps({'題號': c['題號'], '期望': c['期望'], '原題': c['原題'], '種': c['種'], '型': c['型'], '題': c['題'], '卡': c['卡乙']}, ensure_ascii=False) + '\n')
        g2.write(json.dumps({'題號': c['題號'], '期望': c['期望'], '原題': c['原題'], '種': c['種'], '型': c['型'], '題': c['題'], '卡': c['卡甲']}, ensure_ascii=False) + '\n')
