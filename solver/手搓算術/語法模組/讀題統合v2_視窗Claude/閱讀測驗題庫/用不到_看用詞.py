# -*- coding: utf-8 -*-
import os, re, json, collections
import numpy as np
這 = os.path.dirname(os.path.abspath(__file__))
全題 = [json.loads(l) for l in open(os.path.join(這, '題庫_關係.jsonl'), encoding='utf-8') if l.strip()]
題 = [o for o in 全題 if o['型'] == '用得到嗎']
同卡 = collections.defaultdict(list)
for o in 題:
    同卡[o['題號']].append(o)
虛 = set('a an the of in on at to from for with by and or but if then is are was were be has have had do does did will would can could he she they it his her their its him them this that these those there how many much what'.split())

def 行(body):
    m = re.match('\\s*(\\w+)\\((.*)\\)\\s*$', body)
    a = [t.strip() for t in m.group(2).split(',')] if m else []
    名 = [t.lower() for t in a if not re.fullmatch('\\$?-?[\\d.,/%]+|\\?|-', t)]
    return (m.group(1).lower() if m else '', 名)

def 詞(s):
    return [w for w in re.findall('[a-z]+', (s or '').lower()) if w not in 虛 and len(w) > 2]

def 根(w):
    return re.sub('(ies|es|s|ed|ing)$', '', w)

def 線索(o):
    p, 名 = 行(o['卡行'])
    f = collections.defaultdict(set)
    f['卡上的動詞'].add('動:' + p)
    f['卡上的標籤'] |= {'標:' + w for t in 名[2:] for w in t.split()}
    f['原句的字'] |= {'句:' + w for w in 詞(o['句'])}
    問根 = {根(w) for w in 詞(o['題問'])}
    句根 = {根(w) for w in 詞(o['句'])}
    R = f['跟問句的關係']
    主, 物 = (名 + ['', ''])[:2]
    R.add('主人在問句裡' if 主 and any((根(w) in 問根 for w in 主.split())) else '主人不在問句裡')
    R.add('東西在問句裡' if 物 and any((根(w) in 問根 for w in 物.split())) else '東西不在問句裡')
    try:
        值 = abs(float(re.sub('[^\\d.\\-]', '', re.findall('-?\\$?[\\d.,]*\\d', o['卡行'])[-1])))
        f['卡上的動詞'].add('值是1' if 值 == 1 else '值是2到5' if 值 <= 5 and 值 == int(值) else '值較大')
    except Exception:
        pass
    疊 = len(問根 & 句根)
    R.add('跟問句重疊字:' + ('0' if 疊 == 0 else '1' if 疊 == 1 else '2-3' if 疊 <= 3 else '4+'))
    if o['句'] == o['題問']:
        R.add('數就在問句裡')
    K = f['跟別行的關係']
    別 = [行(x['卡行']) for x in 同卡[o['題號']] if x is not o]
    別主 = {n[0] for _, n in 別 if n}
    別物 = {n[1] for _, n in 別 if len(n) > 1}
    K.add('別行也有這個主人' if 主 in 別主 else '只有這行有這個主人')
    K.add('別行也有這個東西' if 物 in 別物 else '只有這行有這個東西')
    K.add('同卡行數:' + ('少' if len(別) <= 2 else '中' if len(別) <= 4 else '多'))
    序 = [x['句'] for x in 同卡[o['題號']]]
    i = 序.index(o['句'])
    K.add('第一句' if i == 0 else '中後段')
    return f
資 = [(o, 線索(o), 1 if o['答'] == '用不到' else 0, int(o['題號'].split('-')[1]) % 2) for o in 題]

def auc(p, y):
    r = np.argsort(np.argsort(p)) + 1
    n1 = y.sum()
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def 學考(組們, 回權=False):
    P = np.zeros(len(資))
    權重 = collections.Counter()
    for 考半 in (0, 1):
        學 = [d for d in 資 if d[3] != 考半]
        考位 = [i for i, d in enumerate(資) if d[3] == 考半]
        cnt = collections.Counter((x for _, f, _, _ in 學 for g in 組們 for x in f[g]))
        詞表 = {x: i for i, x in enumerate(sorted((k for k, v in cnt.items() if v >= 5)))}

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
        for _ in range(500):
            p = 1 / (1 + np.exp(-X @ w))
            g = X.T @ (p - y) / len(y) + 0.01 * np.r_[w[:-1], 0]
            w -= 1.0 * g
        P[考位] = 1 / (1 + np.exp(-矩([資[i] for i in 考位]) @ w))
        for x, i in 詞表.items():
            權重[x] += w[i]
    y = np.array([d[2] for d in 資])
    猜 = P > 0.5
    r = {'準確率': float((猜 == y).mean()), '排序分數': auc(P, y), '說用不到幾次': int(猜.sum()), '其中真的用不到': int((猜 & (y == 1)).sum())}
    k = int(y.sum())
    前 = np.argsort(-P)[:k]
    r['最可疑的前N個裡真的用不到'] = int(y[前].sum())
    return (r, 權重) if 回權 else r
n = len(資)
k = sum((d[2] for d in 資))
print(f'題數 {n}（用得到 {n - k}、用不到 {k}）｜全猜用得到 {(n - k) / n:.1%}')
組名 = ['卡上的動詞', '卡上的標籤', '原句的字', '跟問句的關係', '跟別行的關係']
成績 = {}

def 印(名, r):
    print(f"  {名}：準確 {r['準確率']:.1%}｜排序分數 {r['排序分數']:.2f}｜說用不到 {r['說用不到幾次']} 次、其中對 {r['其中真的用不到']}｜最可疑前 {k} 個裡中 {r['最可疑的前N個裡真的用不到']}")
for g in 組名:
    成績[g] = 學考([g])
    印('只看 ' + g, 成績[g])
for gs in (['跟問句的關係', '跟別行的關係'], ['卡上的動詞', '跟問句的關係', '跟別行的關係'], 組名):
    成績['＋'.join(gs)] = 學考(gs)
    印('＋'.join(gs), 成績['＋'.join(gs)])
r, 權 = 學考(['卡上的動詞', '卡上的標籤', '跟問句的關係', '跟別行的關係'], 回權=True)
排 = sorted(權.items(), key=lambda t: t[1])
print('偏「用得到」：', [k2 for k2, v in 排[:14]])
print('偏「用不到」：', [k2 for k2, v in 排[::-1][:14]])
json.dump({'題數': n, '用不到': k, '全猜用得到': (n - k) / n, '成績': 成績, '偏用不到的線索': [k2 for k2, v in 排[::-1][:20]], '偏用得到的線索': [k2 for k2, v in 排[:20]]}, open(os.path.join(這, 'result_用不到_看用詞.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
