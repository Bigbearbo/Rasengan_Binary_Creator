# -*- coding: utf-8 -*-
import sys, os, json, glob, re, collections
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
名 = {'加': '＋', '減': '－', '乘': '×', '除': '÷'}

def 讀(行):
    body = 行.split(' "')[0].strip().rstrip('.').strip()
    body = re.sub('\\)\\s*#\\d+\\s*$', ')', body)
    try:
        s, rest = J._expr(J._en_to_zh_punct(body), True)
        return s if isinstance(s, dict) else None
    except Exception:
        return None

def 塊(x):
    if not isinstance(x, dict) or x['概念'] not in 名:
        return '量'
    return '積' if x['概念'] in ('乘', '除') else '和'

def 骨架(x):
    if not isinstance(x, dict):
        return '量'
    c = x['概念']
    if c not in 名:
        return f'其他（{J.EN.get(c, c)}）' if any((isinstance(y, dict) for y in x.get('參數', []))) else '量'
    return 名[c].join((塊(y) for y in x['參數']))
謂表 = collections.defaultdict(collections.Counter)
標表 = collections.defaultdict(collections.Counter)
總 = collections.Counter()
n = 0
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        卡 = [str(y) for y in json.loads(l)['卡']]
        參 = [y for y in 卡 if y.lstrip().startswith('參考算法')]
        問 = [y for y in 卡 if y.lstrip().startswith('ask(')]
        if not 參 or not 問:
            continue
        a, b = (讀(問[0]), 讀(參[0]))
        if not a or not b or (not a['參數']) or (not isinstance(a['參數'][0], dict)) or (not b['參數']):
            continue
        z = a['參數'][0]
        謂 = J.EN.get(z['概念'], z['概念']).lower()
        字 = [y.strip().lower() for y in z.get('參數', []) if isinstance(y, str) and y not in ('?', '？', '—', '-')]
        k = 骨架(b['參數'][0])
        n += 1
        總[k] += 1
        謂表[謂][k] += 1
        for w in set(字[2:]) | ({字[-1]} if 字 else set()):
            標表[w][k] += 1

def 整(表, 至少):
    return {k: {'張數': sum(v.values()), '骨架': [[a, c] for a, c in v.most_common(6)], '最常見': v.most_common(1)[0][0], '佔比': round(v.most_common(1)[0][1] / sum(v.values()), 2)} for k, v in sorted(表.items(), key=lambda t: -sum(t[1].values())) if sum(v.values()) >= 至少}
out = {'說明': '所求的謂詞／標籤 → 參考算法骨架的張數。只統計有參考算法的卡。量＝一個事實或數，積＝乘除出來的一塊，和＝加減出來的一塊。', '張數': n, '全部': 總.most_common(20), '照謂詞': 整(謂表, 8), '照標籤': 整(標表, 8)}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '所求用詞對骨架.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('有參考算法的卡', n)
print('全部', 總.most_common(10))
for 題, 表 in (('照謂詞', out['照謂詞']), ('照標籤', out['照標籤'])):
    print(題)
    for k, v in list(表.items())[:22]:
        print(f"  {k:<14}{v['張數']:>4}  {v['最常見']}（{int(v['佔比'] * 100)}%）  {v['骨架'][1:4]}")
