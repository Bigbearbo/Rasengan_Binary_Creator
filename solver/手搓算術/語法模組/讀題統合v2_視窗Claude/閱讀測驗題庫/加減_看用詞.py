# -*- coding: utf-8 -*-
import os, re, json, collections
import numpy as np
這 = os.path.dirname(os.path.abspath(__file__))
題 = [json.loads(l) for l in open(os.path.join(這, '題庫_關係.jsonl'), encoding='utf-8') if l.strip()]
題 = [o for o in 題 if o['型'] == '兩數的關係' and o['答'] in ('加', '減')]
虛 = set('a an the of in on at to from for with by and or but if then is are was were be has have had do does did will would can could he she they it his her their its him them this that these those there'.split())

def 行(body):
    m = re.match('\\s*(\\w+)\\((.*)\\)\\s*$', body)
    a = [t.strip() for t in m.group(2).split(',')] if m else []
    名 = [t.lower() for t in a if not re.fullmatch('\\$?-?[\\d.,/%]+|\\?|-', t)]
    return (m.group(1).lower() if m else '', 名, any((re.fullmatch('-[\\d.,/]+', t) for t in a)))

def 詞(s):
    return [w for w in re.findall('[a-z]+', (s or '').lower()) if w not in 虛 and len(w) > 1]

def 線索(o):
    a, b = o['卡行'].split(' ｜ ')
    (pa, na, sa), (pb, nb, sb) = (行(a), 行(b))
    f = collections.defaultdict(set)
    f['卡上的動詞'] |= {'動:' + pa, '動:' + pb, '動對:' + '+'.join(sorted((pa, pb)))}
    if sa or sb:
        f['卡上的動詞'].add('卡上寫負數')
    f['卡上的標籤'] |= {'標:' + w for n in (na[2:], nb[2:]) for t in n for w in t.split()}
    f['問句的字'] |= {'問:' + w for w in 詞(o.get('題問'))}
    qs = (o.get('題問') or '').lower()
    for 片 in ('in total', 'altogether', 'how many more', 'how much more', 'left', 'remain', 'in all', 'combined', 'difference', 'than', 'each', 'still', 'need', 'rest', 'change', 'profit', 'save', 'after'):
        if 片 in qs:
            f['問句的字'].add('問片:' + 片)
    s1, s2 = (o.get('句') or '', o.get('句2') or '')
    f['原句的字'] |= {'句:' + w for w in 詞(s1) + 詞(s2)}
    同句 = s1 == s2
    f['兩句的關係'].add('同一句' if 同句 else '不同句')
    f['兩句的關係'].add('主人一樣' if na[:1] == nb[:1] and na else '主人不同')
    f['兩句的關係'].add('東西一樣' if na[1:2] == nb[1:2] and len(na) > 1 else '東西不同')
    f['兩句的關係'].add('動詞一樣' if pa == pb else '動詞不同')
    for 名2, s in (('句', s1), ('句', s2)):
        low = ' ' + s.lower() + ' '
        for 片 in (' then ', ' but ', ' after ', ' however ', ' rest ', ' remaining ', ' left ', ' of them ', ' of the ', ' also ', ' another ', ' more ', ' each ', ' only ', ' already ', ' still ', ' lost ', ' gave ', ' spent ', ' ate ', ' sold ', ' used ', ' bought ', ' received ', ' found ', ' earned ', ' total '):
            if 片 in low:
                f['兩句的關係'].add('句片:' + 片.strip())
    return f
資 = [(o, 線索(o), 1 if o['答'] == '減' else 0, int(o['題號'].split('-')[1]) % 2) for o in 題]

def 學考(組們, 回權=False):
    對 = 0
    全 = 0
    權重 = collections.Counter()
    次 = collections.Counter()
    for 考半 in (0, 1):
        學 = [d for d in 資 if d[3] != 考半]
        考 = [d for d in 資 if d[3] == 考半]
        cnt = collections.Counter((x for _, f, _, _ in 學 for g in 組們 for x in f[g]))
        詞表 = {x: i for i, x in enumerate(sorted((k for k, v in cnt.items() if v >= 3)))}

        def 矩(ds):
            X = np.zeros((len(ds), len(詞表) + 1))
            X[:, -1] = 1
            for r, (_, f, _, _) in enumerate(ds):
                for g in 組們:
                    for x in f[g]:
                        if x in 詞表:
                            X[r, 詞表[x]] = 1
            return X
        X, y = (矩(學), np.array([d[2] for d in 學], float))
        w = np.zeros(X.shape[1])
        for _ in range(600):
            p = 1 / (1 + np.exp(-X @ w))
            g = X.T @ (p - y) / len(y) + 0.02 * np.r_[w[:-1], 0]
            w -= 1.0 * g
        p = 1 / (1 + np.exp(-矩(考) @ w))
        猜 = (p > 0.5).astype(int)
        yt = np.array([d[2] for d in 考])
        對 += int((猜 == yt).sum())
        全 += len(考)
        for x, i in 詞表.items():
            權重[x] += w[i]
            次[x] += cnt[x]
    return (對, 全, 權重, 次) if 回權 else (對, 全)

def 主():
    n = len(資)
    減數 = sum((d[2] for d in 資))
    print(f'加或減的題 {n}（加 {n - 減數}、減 {減數}）｜全猜加 {(n - 減數) / n:.0%}')
    組名 = ['卡上的動詞', '卡上的標籤', '問句的字', '原句的字', '兩句的關係']
    成績 = {}
    for g in 組名:
        a, b = 學考([g])
        成績[g] = a / b
        print(f'  只看 {g}：{a}／{b}＝{a / b:.0%}')
    for gs in (['卡上的動詞', '問句的字'], ['卡上的動詞', '問句的字', '兩句的關係'], 組名):
        a, b = 學考(gs)
        成績['＋'.join(gs)] = a / b
        print(f"  {'＋'.join(gs)}：{a}／{b}＝{a / b:.0%}")
    a, b, 權, 次 = 學考(組名, 回權=True)
    排 = sorted(權.items(), key=lambda t: t[1])
    print('偏「加」的線索：', [k for k, v in 排[:22]])
    print('偏「減」的線索：', [k for k, v in 排[::-1][:22]])
    動 = {k[2:]: {'偏減的程度': round(v / 2, 2), '出現幾次': 次[k]} for k, v in 權.items() if k.startswith('動:') and 次[k] >= 6}
    json.dump({'說明': '從參考算法學到的：卡上的動詞出現在加減關係裡時，偏向被減（正）還是被加（負）。只是統計，給動詞歸帳當候選。', '動詞': dict(sorted(動.items(), key=lambda t: -t[1]['偏減的程度']))}, open(os.path.join(這, '經驗_動詞方向.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump({'題數': n, '全猜加': (n - 減數) / n, '成績': 成績}, open(os.path.join(這, 'result_加減_看用詞.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if __name__ == '__main__':
    主()
