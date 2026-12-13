# -*- coding: utf-8 -*-
import sys, os, re, json, glob, collections, itertools, math
from fractions import Fraction as F
import numpy as np
這 = os.path.dirname(os.path.abspath(__file__))
G = os.path.abspath(os.path.join(這, '..', '..'))
sys.path[:0] = [G, G + '/資訊句', 這]
import 解析 as J
import 加減_看用詞 as 學
組 = ['卡上的動詞', '卡上的標籤', '問句的字', '原句的字', '兩句的關係']
運 = ['加', '減', '乘', '除']
題 = [json.loads(l) for l in open(os.path.join(這, '題庫_關係.jsonl'), encoding='utf-8') if l.strip()]
題 = [o for o in 題 if o['型'] == '兩數的關係']

def 特(o):
    f = 學.線索(o)
    return {x for g in 組 for x in f[g]}

def 訓(半):
    資 = [(特(o), o['答']) for o in 題 if int(o['題號'].split('-')[1]) % 2 != 半]
    cnt = collections.Counter((x for f, _ in 資 for x in f))
    表 = {x: i for i, x in enumerate(sorted((k for k, v in cnt.items() if v >= 3)))}
    X = np.zeros((len(資), len(表) + 1))
    X[:, -1] = 1
    for r, (f, _) in enumerate(資):
        for x in f:
            if x in 表:
                X[r, 表[x]] = 1
    Y = np.array([[1.0 if a == op else 0.0 for op in 運] for _, a in 資])
    W = np.zeros((X.shape[1], 4))
    for _ in range(600):
        Z = X @ W
        Z -= Z.max(1, keepdims=True)
        P = np.exp(Z)
        P /= P.sum(1, keepdims=True)
        g = X.T @ (P - Y) / len(Y)
        g[:-1] += 0.01 * W[:-1]
        W -= 1.0 * g
    return (表, W)
模 = {0: 訓(0), 1: 訓(1)}

def 機率(o, 半):
    表, W = 模[半]
    z = W[-1].copy()
    for x in 特(o):
        if x in 表:
            z += W[表[x]]
    z -= z.max()
    p = np.exp(z)
    p /= p.sum()
    return dict(zip(運, np.log(p + 1e-09)))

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

def 值(n):
    n = n.strip().lstrip('$').replace(',', '')
    return abs(F(n[:-1]) / 100 if n.endswith('%') else F(n))
併 = json.load(open(os.path.join(這, '..', '併成一支', 'result_兩路併看_只問.json'), encoding='utf-8'))['逐題']

def 候選(群們, 對分):
    if len(群們) == 1:
        v, _, s, w = 群們[0]
        return {v: (s, w)}
    出 = {}
    for i, j in itertools.combinations(range(len(群們)), 2):
        (va, ia, sa, wa), (vb, ib, sb, wb) = (群們[i], 群們[j])
        餘 = [g for k, g in enumerate(群們) if k not in (i, j)]
        平 = lambda op: sum((對分[min(x, y), max(x, y)][op] for x in ia for y in ib)) / (len(ia) * len(ib))
        算 = [('加', va + vb, f'({wa}+{wb})'), ('減', abs(va - vb), f'({wa}-{wb})' if va >= vb else f'({wb}-{wa})'), ('乘', va * vb, f'({wa}*{wb})')]
        if vb:
            算.append(('除', va / vb, f'({wa}/{wb})'))
        if va:
            算.append(('除', vb / va, f'({wb}/{wa})'))
        for op, v, w in 算:
            for v2, (s2, w2) in 候選(餘 + [(v, ia | ib, sa + sb + 平(op), w)], 對分).items():
                if v2 not in 出 or s2 > 出[v2][0]:
                    出[v2] = (s2, w2)
    return 出
計 = collections.Counter()
逐 = {}
for f in sorted(glob.glob(G + '/正版卡/批次*_寫手A.jsonl')):
    for l in open(f, encoding='utf-8'):
        if not l.strip():
            continue
        x = json.loads(l)
        k = x['題號']
        if k not in 併 or 併[k]['合'] != '拒' or (not 併[k]['標']):
            continue
        事 = []
        衍 = 0
        題問 = ''
        for raw in x['卡']:
            raw = str(raw)
            s, 句, body = 讀(raw)
            if s is None or raw.lstrip().startswith('參考算法'):
                continue
            if s['概念'] == '問題':
                題問 = 句 or ''
                continue
            q = s['參數']
            if any((isinstance(y, (dict, list)) for y in q)):
                衍 += 1
                continue
            事 += [(值(y), 句 or '', body) for y in q if 是數(y)]
        n = len(事)
        if 衍 or n not in (3, 4):
            continue
        半 = int(k.split('-')[1]) % 2
        標 = F(併[k]['標'])
        名 = f'{n}個數'
        對分 = {(i, j): 機率({'題號': k, '卡行': 事[i][2] + ' ｜ ' + 事[j][2], '題問': 題問, '句': 事[i][1], '句2': 事[j][1]}, 半) for i, j in itertools.combinations(range(n), 2)}
        C = 候選([(v, frozenset([i]), 0.0, str(v)) for i, (v, _, _) in enumerate(事)], 對分)
        排 = sorted(C.items(), key=lambda t: (-round(t[1][0], 6), t[0].denominator != 1, t[0] <= 0))
        位 = next((r for r, (v, _) in enumerate(排) if v == 標), None)
        計[名 + '｜張數'] += 1
        計[名 + '｜候選數合計'] += len(排)
        計[名 + '｜上限（候選裡有標準答案）'] += 位 is not None
        計[名 + '｜亂猜期望（×1000）'] += int(1000 / len(排)) if 位 is not None else 0
        計[名 + '｜第1名對'] += 位 == 0
        計[名 + '｜前3名有對'] += 位 is not None and 位 < 3
        逐[k] = {'幾個數': n, '候選數': len(排), '標': 併[k]['標'], '標準答案排第幾': None if 位 is None else 位 + 1, '領先第2名多少': round(排[0][1][0] - 排[1][1][0], 3) if len(排) > 1 else 9.0, '第1名': str(排[0][0]), '第1名算法': 排[0][1][1], '標準答案的算法': C[標][1] if 位 is not None else None}
for kk, v in sorted(計.items()):
    print(f'  {kk}：{v}')
門檻表 = {}
for t in (0.0, 0.3, 0.6, 1.0, 1.5, 2.0):
    答 = [v for v in 逐.values() if v['領先第2名多少'] >= t]
    對 = sum((v['標準答案排第幾'] == 1 for v in 答))
    門檻表[str(t)] = {'答': len(答), '對': 對, '錯': len(答) - 對}
    print(f'  領先 ≥ {t}：答 {len(答)} 張，對 {對}、錯 {len(答) - 對}')
json.dump({'統計': dict(計), '領先門檻': 門檻表, '逐題': 逐}, open(os.path.join(這, 'result_接回_候選排序.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
