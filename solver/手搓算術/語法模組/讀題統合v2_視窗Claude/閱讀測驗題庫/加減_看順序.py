# -*- coding: utf-8 -*-
import os, re, json, collections
import numpy as np
import 加減_看用詞 as 學
這 = os.path.dirname(os.path.abspath(__file__))

def 根(w):
    return re.sub('(ies|es|s)$', '', w)

def 位(句, 名):
    ws = [根(w) for w in re.findall('[a-z]+', (句 or '').lower())]
    找 = [ws.index(根(t)) for t in 名.split() if 根(t) in ws]
    return (min(找), len(ws)) if 找 else None

def 數位(句, body):
    m = re.findall('-?\\$?\\d[\\d,]*(?:\\.\\d+)?', body)
    ws = re.findall('[a-z]+|\\d[\\d,.]*', (句 or '').lower())
    if not m:
        return None
    n = m[-1].lstrip('-$').replace(',', '')
    for i, w in enumerate(ws):
        if w.replace(',', '').rstrip('.') == n:
            return i
    return None

def 順序(o):
    a, b = o['卡行'].split(' ｜ ')
    (pa, na, _), (pb, nb, _) = (學.行(a), 學.行(b))
    f = set()
    問 = o.get('題問') or ''
    s1, s2 = (o.get('句') or '', o.get('句2') or '')
    for 代, p, 名們, 句, body in (('甲', pa, na, s1, a), ('乙', pb, nb, s2, b)):
        for 格, 名 in enumerate(名們[:3]):
            if 位(問, 名):
                f.add(f'被問的在卡行第{格 + 1}格')
                f.add(f'{p}:被問的在第{格 + 1}格')
                break
        else:
            f.add('卡行裡沒有被問的')
            f.add(f'{p}:沒有被問的')
        if 名們:
            w = 位(句, 名們[0])
            d = 數位(句, body)
            if w:
                f.add('主人在句首' if w[0] <= 2 else '主人在句中後')
                f.add(f'{p}:' + ('主人在句首' if w[0] <= 2 else '主人在句中後'))
            if w and d is not None:
                f.add('數在主人後' if d > w[0] else '數在主人前')
        問名 = [t for t in re.findall('[A-Z][a-z]+', 問)[1:]]
        d = 數位(句, body)
        for t in 問名:
            w = 位(句, t.lower())
            if w and d is not None:
                f.add(f'{p}:被問的在數字' + ('前' if w[0] < d else '後'))
                break
    try:
        va, vb = [abs(float(re.findall('-?\\d[\\d,]*(?:\\.\\d+)?', x.split('(', 1)[1])[-1].replace(',', ''))) for x in (a, b)]
        同句 = s1 == s2
        d1, d2 = (數位(s1, a), 數位(s2, b))
        if 同句 and d1 is not None and (d2 is not None) and (d1 != d2):
            f.add('大的數先出現' if (va > vb) == (d1 < d2) else '小的數先出現')
        elif not 同句:
            f.add('甲大' if va > vb else '乙大' if vb > va else '一樣大')
    except Exception:
        pass
    return f
資 = [(o, {**f, '順序': 順序(o)}, y, 半) for o, f, y, 半 in 學.資]
學.資 = 資
成績 = {}
for gs in (['順序'], ['卡上的動詞', '問句的字', '兩句的關係'], ['卡上的動詞', '問句的字', '兩句的關係', '順序'], ['卡上的動詞', '順序']):
    a, b = 學.學考(gs)
    成績['＋'.join(gs)] = a / b
    print(f"  {'＋'.join(gs)}：{a}／{b}＝{a / b:.1%}")
a, b, 權, 次 = 學.學考(['卡上的動詞', '問句的字', '兩句的關係', '順序'], 回權=True)
順 = sorted(((k, v) for k, v in 權.items() if any((t in k for t in ('被問', '主人在', '數在', '先出現', '甲大', '乙大')))), key=lambda t: t[1])
print('順序線索裡偏「加」：', [k for k, v in 順[:10]])
print('順序線索裡偏「減」：', [k for k, v in 順[::-1][:10]])
json.dump({'成績': 成績, '偏加': [k for k, v in 順[:15]], '偏減': [k for k, v in 順[::-1][:15]]}, open(os.path.join(這, 'result_加減_看順序.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
