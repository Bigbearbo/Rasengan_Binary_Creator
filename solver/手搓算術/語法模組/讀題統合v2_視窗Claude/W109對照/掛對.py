# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
G = os.path.expanduser('~/mnt/Agent共用/專案/手搓算術/語法模組')
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
from 分層.詞形 import 詞組單數
數字詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
數字詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000, 'dozen': 12})
閉 = set('a an the this that these those of in on at to from for with by into onto over under between among per each every all both some any no another other rest and or but if then when while after before since until because so as than more less fewer most least many much how what which who whose where why is are was were be been being has have had having do does did will would can could should may might must there here up down out off back away again times time once now already still yet just ago later only also too not'.split())
代 = {'he', 'she', 'they', 'him', 'her', 'them', 'his', 'their', 'it', 'its', 'i', 'we', 'you', 'your', 'our', 'my'}
助 = {'is', 'are', 'was', 'were', 'has', 'have', 'had', 'do', 'does', 'did', 'will', 'would', 'can', 'could', 'be', 'been'}

def 字(s):
    return {詞組單數(w) for w in re.sub("'s\\b", '', re.sub("[^a-z0-9' ]", ' ', str(s).lower())).split()} - {'of', 'the', 'a', 'an', 's'}

def tok(s):
    return re.findall("\\$?\\d[\\d,]*(?:\\.\\d+)?%?|[A-Za-z][A-Za-z'\\-]*|[,;:.?!]", s)

def 數值(t):
    t2 = t.lower().lstrip('$').rstrip('%').replace(',', '')
    if re.fullmatch('\\d+(?:\\.\\d+)?', t2):
        return t2.rstrip('0').rstrip('.') if '.' in t2 else t2
    return str(數字詞[t2]) if t2 in 數字詞 else None

def 讀(句, 位, ts, 上個名):
    物 = []
    for w in ts[位 + 1:]:
        lw = w.lower()
        if not re.match('[A-Za-z]', w) or (lw in 閉 and lw != 'of') or 數值(w) is not None:
            break
        物.append(lw)
        if len(物) >= 4:
            break
    while 物 and 物[-1] == 'of':
        物.pop()
    if ts[位].startswith('$') or (物 and 物[0] in ('dollar', 'dollars', 'cent', 'cents')):
        物 = ['dollar'] + 物
    a = 位
    while a > 0 and ts[a - 1] not in (',', ';', ':') and (ts[a - 1].lower() not in ('and', 'but', 'if', 'while', 'when', 'then', 'because', 'so')):
        a -= 1
    前 = ts[a:位]
    low = [w.lower() for w in 前]
    if 'there' in low[:2]:
        後 = ts[位 + 1:]
        for i, w in enumerate(後):
            if w.lower() in ('in', 'on', 'at', 'inside'):
                seg = []
                for v in 後[i + 1:]:
                    if not re.match('[A-Za-z]', v) or (v.lower() in 閉 and v.lower() not in ('the', 'a', 'an')):
                        break
                    seg.append(v.lower())
                return (物, [x for x in seg if x not in ('the', 'a', 'an')], 'there…in')
        return (物, [], 'there（沒有地點）')
    if a > 0 and 前 and (前[0].lower() not in 閉) and (前[0].lower() not in 代) and (not 前[0][0].isupper()) and (ts[a - 1].lower() in ('and', 'but', 'then', ',')):
        k0 = 0
        while k0 < len(ts) and ts[k0] in (',',):
            k0 += 1
        物2, 主2, 怎2 = 讀(句, None, ts, 上個名) if False else (None, None, None)
        首 = []
        for w in ts[:a]:
            lw = w.lower()
            if lw in 代:
                return (物, 上個名, '省略主詞→句首代名詞→上一個名字')
            if lw in 助 or (首 and (not w[0].isupper())):
                break
            if w[0].isupper() and lw not in 閉:
                首.append(lw)
        if 首:
            return (物, 首[:3], '省略主詞→句首主詞')
        return (物, 上個名, '省略主詞→上一個名字')
    主 = []
    for w in 前:
        lw = w.lower()
        if lw in 助 or (主 and lw not in 閉 and lw.endswith(('ed', 's')) and (len(主) >= 1) and (not w[0].isupper()) and (lw not in 代) and (len(主) >= 2)):
            break
        if lw in 代:
            return (物, 上個名, '代名詞→上一個名字')
        if w[0].isupper() and lw not in 閉:
            主.append(lw)
        elif 主 and lw not in 閉 and (not 主[-1][0].isupper()):
            主.append(lw)
        elif not 主 and lw not in 閉 and re.match('[a-z]', w):
            主.append(lw)
        elif 主:
            break
    if not 主:
        return (物, 上個名, '找不到主詞→上一個名字')
    return (物, 主[:3], '主詞')
題文 = {}
for f in glob.glob(G + '/正版卡/批次*_題目.jsonl'):
    for l in open(f, encoding='utf-8'):
        if l.strip():
            d = json.loads(l)
            題文[d['題號']] = d.get('題目') or d.get('question') or ''

def 人名們(文):
    出 = collections.Counter()
    for sent in re.split('(?<=[.?!])\\s+', 文):
        ws = [w[:-2] if w.endswith("'s") else w for w in re.findall("[A-Za-z][A-Za-z'\\-]*", sent)]
        for i, w in enumerate(ws):
            if w[0].isupper() and w.lower() not in 閉 and (w.lower() not in 代) and (i > 0 or (len(ws) > 1 and (not ws[1][0].isupper()))):
                出[w.lower()] += 1
    return 出

def 上一個名(文, 句, 名表):
    k = 文.find(句[:40])
    前文 = 文[:k if k >= 0 else len(文)] + ' ' + 句
    最 = None
    for m2 in re.finditer('[A-Za-z][A-Za-z\\-]*', 前文):
        if m2.group(0).lower() in 名表 and m2.group(0)[0].isupper() and (名表[m2.group(0).lower()] >= 2 or 最 is None):
            最 = m2.group(0).lower()
        if k >= 0 and m2.start() > k and (m2.group(0).lower() in 代) and 最:
            break
    return [最] if 最 else []
來 = collections.defaultdict(collections.Counter)
統 = collections.Counter()
分謂 = collections.defaultdict(collections.Counter)
法 = collections.defaultdict(collections.Counter)
例 = collections.defaultdict(list)
行數 = 0
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        上個名 = []
        文 = 題文.get(x['題號'], '')
        名表 = 人名們(文)
        for 行 in x['卡']:
            行 = str(行)
            m = re.search('"(.+)"\\s*#\\d+\\s*$', 行)
            if not m or 行.lstrip().startswith(('ask(', '參考算法', 'equation(')):
                continue
            句 = m.group(1)
            body = 行[:m.start()].strip().rstrip('.').strip()
            try:
                s, rest = J._expr(J._en_to_zh_punct(body), True)
            except Exception:
                continue
            if not isinstance(s, dict) or rest.strip():
                continue
            q = s['參數']
            數們 = [y for y in q if isinstance(y, str) and re.fullmatch('\\$?\\d[\\d,]*(?:\\.\\d+)?', y.strip())]
            名們 = [y for y in q if isinstance(y, str) and y not in 數們 and (y not in ('?', '？', '-', '—')) and (not re.fullmatch('[\\d./%]+', y))]
            ts = tok(句)
            上個名 = 上一個名(文, 句, 名表)
            if len(數們) != 1 or len(名們) < 2 or any((isinstance(y, (dict, list)) for y in q)):
                continue
            v = 數們[0].lstrip('$').replace(',', '')
            v = v.rstrip('0').rstrip('.') if '.' in v else v
            位們 = [i for i, w in enumerate(ts) if 數值(w) == v]
            行數 += 1
            if len(位們) != 1:
                統['數在原句找不到或不只一處'] += 1
                continue
            謂 = J.EN.get(s['概念'], s['概念'])
            if 謂 in ('give', 'transfer') and len(名們) >= 3:
                卡主, 卡物 = (名們[0], 名們[2])
            elif s['概念'] == '單價':
                卡主, 卡物 = (None, 名們[0])
            else:
                卡主, 卡物 = (名們[0], 名們[1])
            物, 主, 怎 = 讀(句, 位們[0], ts, 上個名)
            if s['概念'] == '單價':
                i0 = 位們[0]
                前物 = []
                for w in reversed(ts[max(0, i0 - 7):i0]):
                    lw = w.lower()
                    if not re.match('[A-Za-z]', w):
                        if 前物:
                            break
                        continue
                    if lw in 閉 or lw in 助 or lw in ('cost', 'costs', 'for', 'sells', 'charges', 'pays', 'paid', 'priced'):
                        if 前物:
                            break
                        continue
                    前物.insert(0, lw)
                後物 = [w.lower() for w in ts[i0 + 1:i0 + 5] if re.match('[A-Za-z]', w)]
                物 = 前物 + [w for w in 後物 if w not in 閉]
            物對 = bool(字(卡物) & 字(' '.join(物))) or (字(卡物) & {'dollar', 'usd', 'cent'} and (ts[位們[0]].startswith('$') or 'dollar' in 物))
            主對 = None if 卡主 is None else bool(字(卡主) & 字(' '.join(主)))
            if 卡主 is not None:
                在句 = bool(字(卡主) & 字(句))
                在題 = bool(字(卡主) & 字(文))
                類 = '甲：主人就寫在這一句裡' if 在句 else '乙：這一句沒寫、題目別處有（要往回找）' if 在題 else '丙：題目裡沒有這個字（寫卡的人自己取的名字）'
                來[類]['行'] += 1
                來[類]['對'] += bool(主對)
            統['量到的行'] += 1
            統['東西對'] += bool(物對)
            if 主對 is not None:
                統['有主人的行'] += 1
                統['主人對'] += 主對
                法[怎]['對' if 主對 else '錯'] += 1
                統['兩個都對'] += bool(物對 and 主對)
            分謂[謂 if 謂 in ('have', 'change', 'rate', 'price', 'buy', 'sell', 'transfer', 'give') else '（寫手自己的動詞）']['行'] += 1
            分謂[謂 if 謂 in ('have', 'change', 'rate', 'price', 'buy', 'sell', 'transfer', 'give') else '（寫手自己的動詞）']['東西對'] += bool(物對)
            if 主對 is not None:
                分謂[謂 if 謂 in ('have', 'change', 'rate', 'price', 'buy', 'sell', 'transfer', 'give') else '（寫手自己的動詞）']['主人對'] += 主對
                分謂[謂 if 謂 in ('have', 'change', 'rate', 'price', 'buy', 'sell', 'transfer', 'give') else '（寫手自己的動詞）']['有主人'] += 1
            for 種, 好 in (('東西錯', 物對), ('主人錯', 主對)):
                if 好 is False or (好 == set() and len(例[種]) < 400):
                    例[種].append({'題': x['題號'], '卡': body[:90], '句': 句[:140], '讀到東西': ' '.join(物), '讀到主人': ' '.join(主), '怎麼找': 怎})
p = lambda a, b: f'{統[a]}／{統[b]}＝{統[a] / max(統[b], 1):.0%}'
print('有一個數、兩個名字的事實行', 行數, '｜數在原句剛好一處、量得到的', 統['量到的行'], '｜找不到或不只一處', 統['數在原句找不到或不只一處'])
print('東西掛對', p('東西對', '量到的行'), '｜主人掛對', p('主人對', '有主人的行'), '｜兩個都對', p('兩個都對', '有主人的行'))
print('主人是怎麼找的：', {k: f"{v['對']}／{v['對'] + v['錯']}＝{v['對'] / (v['對'] + v['錯']):.0%}" for k, v in 法.items()})
for k, v in sorted(分謂.items(), key=lambda t: -t[1]['行']):
    print(f"  {k:<14} {v['行']:>5} 行｜東西對 {v['東西對'] / v['行']:.0%}｜主人對 {(v['主人對'] / v['有主人'] if v['有主人'] else 0):.0%}")
print('主人要從哪裡來：')
for k, v in sorted(來.items()):
    print(f"  {k}：{v['行']} 行（{v['行'] / max(統['有主人的行'], 1):.0%}），讀對 {v['對']}＝{v['對'] / v['行']:.0%}")
import random
random.Random(3).shuffle(例['主人錯'])
random.Random(3).shuffle(例['東西錯'])
for 種 in ('主人錯', '東西錯'):
    print('——', 種, '的例子')
    for e in 例[種][:9]:
        print('  ', e['卡'][:70], '｜讀到：', (e['讀到主人'] if 種 == '主人錯' else e['讀到東西']) or '（空）', f"[{e['怎麼找']}]", '｜', e['句'][:95])
json.dump({'統計': dict(統), '主人要從哪裡來': {k: dict(v) for k, v in 來.items()}, '主人怎麼找': {k: dict(v) for k, v in 法.items()}, '照謂詞': {k: dict(v) for k, v in 分謂.items()}, '例': {k: v[:120] for k, v in 例.items()}}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '掛對結果.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
