# -*- coding: utf-8 -*-
import collections
import json
import os
import random
import re
import sys
from fractions import Fraction as F
這 = os.path.dirname(os.path.abspath(__file__))
模 = os.path.dirname(這)
sys.path.insert(0, 模)
_數 = re.compile('(?<![\\w@.·/])-?\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?(?![\\w@·])')

def 句裡的數(句: str) -> set:
    import 數詞
    字 = 數詞.整數詞()
    出 = set()
    for m in re.finditer('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?%?', 句):
        t = m[0].rstrip('%').replace(',', '')
        try:
            v = F(t)
        except (ValueError, ZeroDivisionError):
            continue
        出 |= {v, v / 100} if m[0].endswith('%') or re.match(' ?percent', 句[m.end():]) else {v}
    詞 = re.findall('[a-z]+|\\d[\\d,.]*', 句.lower())
    倍 = {'half': F(1, 2), 'halves': F(1, 2), 'twice': F(2), 'double': F(2), 'doubled': F(2), 'pair': F(2), 'pairs': F(2), 'couple': F(2), 'both': F(2), 'once': F(1), 'triple': F(3), 'tripled': F(3), 'a': F(1), 'an': F(1), 'another': F(1), 'one': F(1), 'single': F(1), 'quarter': F(1, 4), 'quarters': F(1, 4), 'third': F(1, 3), 'thirds': F(1, 3), 'fifth': F(1, 5), 'fifths': F(1, 5), 'all': F(1), 'rest': F(1), 'each': F(1), 'no': F(0), 'none': F(0), 'empty': F(0), 'zero': F(0)}
    for i, w in enumerate(('fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth'), 4):
        倍 |= {w: F(1, i), w + 's': F(1, i)}
    倍['percent'] = F(1, 100)
    值 = lambda w: F(字[w]) if w in 字 else F(re.sub('[,.]+$', '', w).replace(',', '')) if re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?[.,]*', w) else 倍.get(w)
    vs = [值(w) for w in 詞]
    for i, v in enumerate(vs):
        if v is None:
            continue
        出.add(v)
        積 = v
        for 後 in vs[i + 1:i + 4]:
            if 後 is None:
                break
            出 |= {積 * 後, 積 + 後}
            積 = 積 * 後 if 後 in (12, 100, 1000, 1000000) or 0 < 後 < 1 else 積 + 後
    return 出

def 行裡的數(行: str) -> set:
    裸 = re.sub('"[^"]*"', '', 行)
    return {F(t.replace(',', '')) for t in _數.findall(re.sub('\\b[St]\\d+(?:\\.\\d+)?\\b', '', 裸)) if not re.search('/0+$', t)}

def _是鐘點(q: str, n) -> bool:
    return any((n in (h + F(int(m[2]), 60), h + 12 + F(int(m[2]), 60)) for m in re.finditer('(\\d{1,2}):(\\d\\d)', q) for h in (int(m[1]),)))

def 查題(q: str) -> list:
    import 描述入口
    果 = 描述入口.解(q)
    描 = 描述入口.切題(q)[0]
    誰 = {m[1]: m[2] for 行 in 果.get('行們', []) if (m := re.match('\\(源 (S\\d+\\.\\d+) (\\S+)', 行))}
    題數, 寫, 出 = (句裡的數(q), set(), [])
    行們 = [行 for 行 in 果.get('行們', []) if re.match('\\((?!源)\\S+ S\\d+\\.\\d+ ', 行)]
    for 行 in 行們:
        數 = 行裡的數(行)
        寫 |= 數
        號 = re.match('\\(\\S+ (S\\d+\\.\\d+) ', 行)[1]
        出 += [('自己算的', 誰.get(號, '?'), q, n, 行) for n in sorted(數) if n not in 題數 and -n not in 題數 and (not _是鐘點(q, n))]
    if 果.get('判') == '答':
        for t in re.findall('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w%/])', re.sub('\\d+:\\d\\d', ' ', ' '.join(描))):
            v = F(t.replace(',', '').rstrip('.'))
            if not any((v in (x, x * 100, x.numerator, x.denominator) for x in 寫)) and (not any((re.search(f'(?<!\\d){re.escape(t)}(?!\\d)', x) for x in 果['行們'] if not x.startswith('(源')))):
                出.append(('答了卻漏記', '?', q, v, ''))
    return 出

def 跑(檔們: list, 幾題: int) -> None:
    題 = [json.loads(l)['題目'] for p in 檔們 for l in open(p, encoding='utf-8') if l.strip()]
    題 = [q for q in 題 if q.isascii()]
    random.Random(1224).shuffle(題)
    計, 例 = (collections.Counter(), collections.defaultdict(list))
    for q in 題[:幾題]:
        try:
            for 種, 誰, 句, n, 行 in 查題(q):
                計[種, 誰] += 1
                例[種, 誰].append((str(n), 句, 行))
        except Exception as e:
            計['當掉', type(e).__name__] += 1
            例['當掉', type(e).__name__].append((str(e)[:80], q[:120], ''))
    print('題', min(幾題, len(題)), '合計', dict(collections.Counter((k[0] for k in 計.elements()))))
    for k, n in 計.most_common():
        print(f'{k[0]}｜{k[1]}｜{n}')
        for a in 例[k][:3]:
            print('     ', ' ｜ '.join(a)[:260])

def _自測() -> int:
    壞 = 0
    for 名, 句, 行, 要 in (('算過的', 'Tom has 3 boxes of 5 pens.', '(量 S0.1 t0 人集合A 物品A 15)', {15}), ('照寫的', 'Tom has 3 boxes of 5 pens.', '(帶 S0.1 t0 容器A 物品A 5)', set()), ('two dozen', 'He gave two dozen pens to Ben.', '(移轉 S0.1 t1 人集合A 人集合B 物品A 24)', set()), ('百分', 'It sold 20% of them.', '(份 S0.1 t0 空1 物品A 1/5)', set()), ('編號不是數', 'Tom has 3 pens.', '(量 S7.9 t8 空6 物品A 3)', set()), ('三分之二', 'Two thirds of them left.', '(份 S0.1 t0 空1 物品A 2/3)', set())):
        得 = 行裡的數(行) - 句裡的數(句)
        壞 += 得 != 要
        print('過' if 得 == 要 else '★敗', 名, sorted(map(str, 得)))
    print('敗', 壞)
    return 壞
if __name__ == '__main__':
    if '--自測' in sys.argv:
        sys.exit(_自測())
    n = int(sys.argv[sys.argv.index('--題') + 1]) if '--題' in sys.argv else 300
    跑([a for a in sys.argv[1:] if a.endswith('.jsonl')] or [os.path.join(模, '分層', '對抗尺_1218.jsonl')], n)
