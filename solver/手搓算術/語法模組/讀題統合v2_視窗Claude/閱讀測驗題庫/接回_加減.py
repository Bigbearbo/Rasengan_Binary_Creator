# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections
from fractions import Fraction as F
import numpy as np
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句', 這]
import 解析 as J
import 加減_看用詞 as 學

def 讀(行):
    行 = str(行)
    m = re.search('"(.+)"\\s*#\\d+\\s*$', 行)
    句 = m.group(1) if m else None
    body = (行[:m.start()] if m else 行.split(' "')[0]).strip()
    body = re.sub('\\s*#\\s*\\S+\\s*$', '', body).strip().rstrip('.').strip()
    try:
        s, rest = J._expr(J._en_to_zh_punct(body), True)
        return (s if isinstance(s, dict) and (not rest.strip()) else None, 句, body)
    except Exception:
        return (None, 句, body)

def 是數(y):
    return isinstance(y, str) and re.fullmatch('\\$?-?\\d[\\d,]*(?:\\.\\d+)?%?|\\d+/\\d+', y.strip()) is not None

def 名(q):
    return tuple((y.strip().lower() for y in q if isinstance(y, str) and (not 是數(y)) and (y not in ('?', '？')) and (y.strip() not in ('-', '—', ''))))

def 值(n):
    n = n.strip().lstrip('$').replace(',', '')
    return F(n[:-1]) / 100 if n.endswith('%') else F(n)
併 = json.load(open(os.path.join(這, '..', '併成一支', 'result_兩路併看_只問.json'), encoding='utf-8'))['逐題']
官 = {k: v['標'] for k, v in 併.items()}

def 訓(半):
    組 = ['卡上的動詞', '問句的字', '兩句的關係']
    資 = [d for d in 學.資 if d[3] != 半]
    cnt = collections.Counter((x for _, f, _, _ in 資 for g in 組 for x in f[g]))
    表 = {x: i for i, x in enumerate(sorted((k for k, v in cnt.items() if v >= 3)))}
    X = np.zeros((len(資), len(表) + 1))
    X[:, -1] = 1
    for r, (_, f, _, _) in enumerate(資):
        for g in 組:
            for x in f[g]:
                if x in 表:
                    X[r, 表[x]] = 1
    y = np.array([d[2] for d in 資], float)
    w = np.zeros(X.shape[1])
    for _ in range(600):
        p = 1 / (1 + np.exp(-X @ w))
        w -= X.T @ (p - y) / len(y) + 0.02 * np.r_[w[:-1], 0]
    return (組, 表, w)
模 = {0: 訓(0), 1: 訓(1)}

def 偏減(o, 半):
    組, 表, w = 模[半]
    f = 學.線索(o)
    z = w[-1] + sum((w[表[x]] for g in 組 for x in f[g] if x in 表))
    return 1 / (1 + np.exp(-z))
計 = collections.Counter()
逐 = {}
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        if k not in 併 or 併[k]['合'] != '拒' or 官.get(k) is None:
            continue
        計['兩條路都答不出來'] += 1
        事 = []
        題問 = None
        for raw in x['卡']:
            raw = str(raw)
            s, 句, body = 讀(raw)
            if s is None or raw.lstrip().startswith('參考算法') or '常識' in raw[-8:]:
                continue
            if s['概念'] == '問題':
                題問 = 句
                continue
            q = s['參數']
            數們 = [y for y in q if 是數(y)]
            if len(數們) == 1 and (not any((isinstance(y, (dict, list)) for y in q))) and 句:
                事.append((名(q), 數們[0], 句, body))
        if len(事) != 2 or not 題問:
            continue
        計['只有兩個數'] += 1
        (na, a, sa, ba), (nb, b, sb, bb) = 事
        if not (len(na) > 1 and len(nb) > 1 and (na[1] == nb[1])):
            continue
        計['兩個數是同一種東西'] += 1
        try:
            va, vb = (值(a), 值(b))
            標 = F(官[k])
        except Exception:
            continue
        加答 = abs(va) + abs(vb) if (va < 0) == (vb < 0) else abs(abs(va) - abs(vb))
        減答 = abs(abs(va) - abs(vb)) if (va < 0) == (vb < 0) else abs(va) + abs(vb)
        if va < 0 or vb < 0:
            加答 = va + vb if va + vb >= 0 else -(va + vb)
            減答 = abs(va) + abs(vb)
        p = 偏減({'題號': k, '卡行': ba + ' ｜ ' + bb, '題問': 題問, '句': sa, '句2': sb}, int(k.split('-')[1]) % 2)
        猜 = 減答 if p > 0.5 else 加答
        計['量的張數'] += 1
        計['小預測器對'] += 猜 == 標
        計['全猜加對'] += 加答 == 標
        計['全猜減對'] += 減答 == 標
        計['上限（加或減有一個對）'] += 標 in (加答, 減答)
        逐[k] = {'猜': '減' if p > 0.5 else '加', '偏減': round(float(p), 2), '答': str(猜), '標': 官[k], '對': 猜 == 標, '加減都不對': 標 not in (加答, 減答), '兩行': ba + ' ｜ ' + bb}
for kk, v in 計.items():
    print(f'  {kk}：{v}')
json.dump({'統計': dict(計), '逐題': 逐}, open(os.path.join(這, 'result_接回_加減.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
