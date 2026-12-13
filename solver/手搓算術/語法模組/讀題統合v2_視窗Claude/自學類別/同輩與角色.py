# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句']
import 解析 as J
from 分層 import 圈
from 分層.詞形 import 詞組單數 as 單
未 = ('?', '？')

def 讀(行):
    body = re.sub('\\s*"(.+)"\\s*#\\d+\\s*$', '', str(行)).split(' "')[0].strip()
    body = re.sub('\\s*#\\s*\\S+\\s*$', '', body).strip().rstrip('.').strip()
    try:
        s, rest = J._expr(J._en_to_zh_punct(body), True)
        return s if isinstance(s, dict) and (not rest.strip()) else None
    except Exception:
        return None

def 是數(y):
    return isinstance(y, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', y.strip()) is not None

def 名(q):
    return [y.strip().lower() for y in q if isinstance(y, str) and (not 是數(y)) and (y not in 未) and (y.strip() not in ('-', '—', ''))]
頂 = lambda w: next((k for k in reversed(圈.類別們(w))), None)
角 = collections.defaultdict(collections.Counter)
群們 = []
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    b = int(re.search('批次(\\d+)', f).group(1))
    if b > 24:
        continue
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        事 = [s for s in map(讀, x['卡']) if s and s['概念'] != '問題']
        組 = collections.defaultdict(set)
        for s in 事:
            n = 名(s['參數'])
            if len(n) >= 2 and s['概念'] in ('擁有', '變化'):
                角[單(n[0])]['主人'] += 1
                角[單(n[1])]['東西'] += 1
            if len(n) >= 2 and any((是數(y) for y in s['參數'] if isinstance(y, str))):
                組[s['概念'], n[0], tuple(n[2:])].add(單(n[1]))
        群們 += [(x['題號'], sorted(g)) for g in 組.values() if 2 <= len(g) <= 6]
同, 異, 可教 = (0, 0, [])
for k, g in 群們:
    類 = {w: 頂(w) for w in g}
    知 = [c for c in 類.values() if c]
    if len(知) >= 2:
        if len(set(知)) == 1:
            同 += 1
        else:
            異 += 1
    if 知 and len(set(知)) == 1 and (len(知) >= max(1, len(g) - 2)) and (len(知) < len(g)) and (len(知) >= 1):
        可教 += [(w, 知[0], k, g) for w in g if not 類[w]]
print(f'同輩群 {len(群們)} 個｜裡面有兩個以上學過類別的：類別全一樣 {同}、不一樣 {異}（一樣的比例 {同 / max(同 + 異, 1):.0%}）')
教 = collections.defaultdict(collections.Counter)
for w, c, k, g in 可教:
    教[w][c] += 1
print(f'同輩可以教的新詞（群裡其他詞類別一致）：{len(教)} 個。例：', [(w, c.most_common(1)[0][0]) for w, c in list(教.items())[:40]])
表 = collections.Counter()
for w, c in 角.items():
    if sum(c.values()) < 3:
        continue
    偏 = '多半當主人' if c['主人'] >= 3 * max(c['東西'], 1) else '多半當東西' if c['東西'] >= 3 * max(c['主人'], 1) else '都有'
    t = 頂(w)
    表[偏, '人' if t == '人' else '沒學過' if t is None else '其他類別'] += 1
for kk, v in sorted(表.items()):
    print('  ', kk, v)
json.dump({'同輩群數': len(群們), '同輩類別一致': 同, '不一致': 異, '同輩可教': {w: c.most_common(1)[0][0] for w, c in 教.items()}, '角色對類別': {f'{a}｜{b}': v for (a, b), v in 表.items()}}, open(os.path.join(這, 'result_同輩與角色.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
