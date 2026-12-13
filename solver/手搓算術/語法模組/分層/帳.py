# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
問號 = ('?', '？')
from 分層 import 詞表 as _W
開始字 = set(_W.開始字_帳)
結束字 = set(_W.結束字_帳)

def _流向表():
    out = {}
    try:
        from 分層 import 概念庫 as K
        for c, r in K.庫.items():
            if r.get('上位') in ('流出', '流入'):
                for w in r['說法']['en']:
                    if re.fullmatch('[a-z]+', w):
                        out.setdefault(w, -1 if r['上位'] == '流出' else 1)
        for c, r in K.庫.items():
            if r.get('上位') == '時點' and c == '現在':
                結束字.update((w for w in r['說法']['en']))
    except Exception:
        pass
    return out
流向 = _流向表()

def 一次式(c=F(0), 變=None):
    d = {None: _留(c)}
    d.update({k: _留(x) for k, x in (變 or {}).items()})
    return d

def _留(x):
    return x if isinstance(x, F) else F(x)

def 加(a, b, s=1):
    d = dict(a)
    for k, x in b.items():
        d[k] = d.get(k, F(0)) + s * x
    return {k: x for k, x in d.items() if x != 0 or k is None}

def 倍(a, c):
    return {k: x * c for k, x in a.items()}

def 是常數(a):
    return all((k is None for k, x in a.items() if x != 0))

def 消去(列, 欄數):
    主元 = {}
    r = 0
    for c in range(欄數):
        p = next((i for i in range(r, len(列)) if 列[i][c] != 0), None)
        if p is None:
            continue
        列[r], 列[p] = (列[p], 列[r])
        piv = 列[r][c]
        列[r] = [x / piv for x in 列[r]]
        for i in range(len(列)):
            if i != r and 列[i][c] != 0:
                f = 列[i][c]
                列[i] = [a - f * b for a, b in zip(列[i], 列[r])]
        主元[c] = r
        r += 1
    return 主元

def 化簡所求(方程, 所求, *, 鍵序=None):
    方程 = tuple(方程)
    鍵 = list(dict.fromkeys((k for 式 in (*方程, 所求) for k, x in 式.items() if k is not None and x != 0)))
    if 鍵序 is not None:
        鍵.sort(key=鍵序)
    列 = [[F(式.get(k, 0)) for k in 鍵] + [-F(式.get(None, 0))] for 式 in 方程]
    主元 = 消去(列, len(鍵))
    if any((not any(行[:-1]) and 行[-1] for 行 in 列)):
        return {'狀態': '矛盾', '式': None}
    常數 = F(所求.get(None, 0))
    係數 = [F(所求.get(k, 0)) for k in 鍵]
    for 欄, 行號 in 主元.items():
        倍數 = 係數[欄]
        行 = 列[行號]
        常數 += 倍數 * 行[-1]
        for i, x in enumerate(行[:-1]):
            係數[i] -= 倍數 * x
    剩餘 = {k: x for k, x in zip(鍵, 係數) if x}
    return {'狀態': '未定' if 剩餘 else '唯一', '式': 一次式(常數, 剩餘)}
