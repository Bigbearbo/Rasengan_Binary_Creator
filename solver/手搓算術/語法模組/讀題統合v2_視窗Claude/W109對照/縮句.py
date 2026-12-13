# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
數詞 = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand million dozen half twice thrice double triple quarter third'.split()
閉 = set('a an the this that these those of in on at to from for with by into onto over under between among per each every all both some any no another other others rest remaining left total altogether together\nand or but if then when while after before since until because so as than more less fewer most least many much few several enough only also too not how what which who whose where why\nis are was were be been being am has have had having do does did will would can could should may might must shall\nit its he she they him her them his their i you we my your our me us there here up down out off back away again times time once now already still yet just ago later first second last next same different equal twice\nx n p m t'.split())
概 = json.load(open(G + '/知識庫/概念說法.json', encoding='utf-8'))['概念']
動 = {}
for r in 概:
    for w in r['說法'].get('en', []):
        if ' ' not in w and '_' not in w:
            動.setdefault(w.lower(), r['上位'] or r['概念'])

def 原形(w):
    for suf, rep in (('ies', 'y'), ('ed', ''), ('es', ''), ('s', ''), ('ing', '')):
        if w.endswith(suf) and len(w) > len(suf) + 2:
            b = w[:-len(suf)] + rep
            if b in 動:
                return b
            if b + 'e' in 動:
                return b + 'e'
    return w

def 切(文):
    文 = re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\.', '\\1', 文)
    return [s.strip() for s in re.findall('[^.?!]+(?:\\.(?=\\d)[^.?!]+)*[.?!]', 文) if s.strip()]

def 分句(句):
    return [c.strip() for c in re.split(',|;|\\band then\\b|\\bbut\\b|\\bwhile\\b', 句) if len(c.split()) >= 2]

def 縮(句, 層):
    尾 = '?' if 句.rstrip().endswith('?') else '.'
    s = re.sub('\\$\\s?\\d[\\d,]*(?:\\.\\d+)?', ' M ', 句)
    s = re.sub('\\d[\\d,]*(?:\\.\\d+)?\\s?%|\\d+/\\d+|\\d[\\d,]*(?:\\.\\d+)?', ' N ', s)
    toks = re.findall("[A-Za-z']+|[MN]", s)
    out = []
    for i, w in enumerate(toks):
        lw = w.lower()
        if w in ('M', 'N'):
            out.append(w)
            continue
        if lw in 數詞:
            out.append('N')
            continue
        if lw in ('percent', 'dollar', 'dollars', 'cents', 'cent') and out and (out[-1] == 'N'):
            out[-1] = 'M' if lw != 'percent' else 'N'
            continue
        if 層 >= 1 and w[0].isupper() and (i > 0 or lw not in 閉) and (lw not in 閉):
            out.append('P')
            continue
        if 層 >= 1 and lw in ('he', 'she', 'they', 'him', 'her', 'them', 'his', 'their', 'it', 'its'):
            out.append('P')
            continue
        if 層 >= 3:
            b = 原形(lw)
            if b in 動 and lw not in 閉:
                out.append('V:' + 動[b])
                continue
        if 層 >= 2 and lw not in 閉:
            out.append('X')
            continue
        out.append(lw)
    r = []
    for w in out:
        if r and w == r[-1] and (w in ('X', 'P', 'N')):
            continue
        r.append(w)
    if 層 >= 4:
        r = [w for w in r if w not in ('a', 'an', 'the')]
        t = ' '.join(r)
        t = re.sub('\\bN X(?: of X)?\\b', 'T', t)
        t = re.sub('\\bX of X\\b', 'X', t)
        t = re.sub('\\bP X\\b', 'PX', t)
        r = t.split()
    return ' '.join(r) + ' ' + 尾
句們 = []
for f in sorted(glob.glob(G + '/正版卡/批次*_題目.jsonl')):
    for l in open(f, encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            句們 += 切(d.get('題目') or d.get('question') or '')
import random
random.Random(7).shuffle(句們)
分 = [c + ('?' if s.rstrip().endswith('?') and c == 分句(s)[-1] else '.') for s in 句們 for c in 分句(s)]
名 = {0: '只換數字', 1: '＋人名和代名詞', 2: '＋其他實詞都換成 X', 3: '＋認得的動詞換成概念（流出、流入…）', 4: '＋「N 個東西」縮成一個、去冠詞'}
結 = {'句數': len(句們), '分句數': len(分), '層': []}
print('題目句子', len(句們), '｜分句', len(分))
for 單位名, 料 in (('整句', 句們), ('分句', 分)):
    for 層 in (0, 1, 2, 3, 4):
        形 = [縮(s, 層) for s in 料]
        c = collections.Counter(形)
        n = len(形)
        序 = [v for _, v in c.most_common()]
        蓋 = {k: round(sum(序[:k]) / n, 3) for k in (20, 50, 100, 200, 500, 1000)}
        見 = set()
        新 = 0
        界 = int(n * 0.8)
        for i, x in enumerate(形):
            if i >= 界 and x not in 見:
                新 += 1
            見.add(x)
        行 = {'單位': 單位名, '層': 層, '做法': 名[層], '幾種': len(c), '只出現一次的佔句子': round(sum((1 for v in 序 if v == 1)) / n, 3), '前幾種蓋多少': 蓋, '最後兩成裡沒看過的樣子佔': round(新 / (n - 界), 3), '最常見': c.most_common(8)}
        結['層'].append(行)
        print(f"{單位名} 層{層} {名[層]}｜{len(c)} 種｜只出現一次 {行['只出現一次的佔句子']:.0%}｜前100種蓋 {蓋[100]:.0%}、前500種蓋 {蓋[500]:.0%}、前1000種蓋 {蓋[1000]:.0%}｜最後兩成的新樣子 {行['最後兩成裡沒看過的樣子佔']:.0%}")
json.dump(結, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '縮句結果.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for 行 in 結['層']:
    if 行['單位'] == '分句' and 行['層'] == 4:
        for k, v in 行['最常見']:
            print('   ', v, k)
界詞 = set('in on at to from for with by into onto over under between among per than as after before since until if when because so and or that which who whose where of'.split())

def 小塊(形):
    ws = 形.split()[:-1]
    出 = []
    cur = []
    for w in ws:
        if w in 界詞 and cur:
            出.append(' '.join(cur))
            cur = [w]
        else:
            cur.append(w)
    if cur:
        出.append(' '.join(cur))
    return 出
print()
for 層 in (2, 4):
    形們 = [縮(s, 層) for s in 分]
    塊們 = [小塊(x) for x in 形們]
    c = collections.Counter((b for bs in 塊們 for b in bs))
    總 = sum(c.values())
    序 = c.most_common()
    見 = set()
    新 = 0
    界 = int(len(塊們) * 0.8)
    後 = 0
    for i, bs in enumerate(塊們):
        for b in bs:
            if i >= 界:
                後 += 1
                新 += b not in 見
            見.add(b)
    行 = {'單位': '小塊', '層': 層, '小塊總數': 總, '幾種': len(c), '最後兩成裡沒看過的小塊佔': round(新 / max(後, 1), 3), '拼得出的分句': {}}
    for k in (50, 100, 200, 500, 1000, 2000):
        有 = {b for b, _ in 序[:k]}
        行['拼得出的分句'][k] = round(sum((1 for bs in 塊們 if all((b in 有 for b in bs)))) / len(塊們), 3)
    整 = [縮(s, 層) for s in 句們]
    for k in (500, 1000, 2000):
        有 = {b for b, _ in 序[:k]}
        行.setdefault('拼得出的整句', {})[k] = round(sum((1 for x in 整 if all((b in 有 for b in 小塊(x))))) / len(整), 3)
    結['層'].append(行)
    print(f"小塊 層{層}｜一共 {總} 塊、{len(c)} 種｜前 {[(k, format(sum((v for _, v in 序[:k])) / 總, '.0%')) for k in (50, 100, 200, 500, 1000)]}｜最後兩成的新小塊 {行['最後兩成裡沒看過的小塊佔']:.0%}")
    print('   用前 K 種小塊拼得出的分句：', {k: format(v, '.0%') for k, v in 行['拼得出的分句'].items()}, '｜整句：', {k: format(v, '.0%') for k, v in 行['拼得出的整句'].items()})
    if 層 == 4:
        print('   最常見的小塊：', [b for b, _ in 序[:40]])
json.dump(結, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '縮句結果.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
