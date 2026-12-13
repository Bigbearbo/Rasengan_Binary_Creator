# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
from fractions import Fraction as F

class 式(dict):

    @staticmethod
    def 常(v):
        return 式({'': F(v)}) if not isinstance(v, 式) else v

    def __add__(a, b):
        b = 式.常(b)
        r = 式(a)
        for k, v in b.items():
            r[k] = r.get(k, 0) + v
        return 式({k: v for k, v in r.items() if v != 0 or k == ''})
    __radd__ = __add__

    def __neg__(a):
        return 式({k: -v for k, v in a.items()})

    def __sub__(a, b):
        return a + -式.常(b)

    def __rsub__(a, b):
        return 式.常(b) - a

    def 倍(a, c):
        return 式({k: v * F(c) for k, v in a.items()})

    def 是常數(a):
        return all((k == '' or v == 0 for k, v in a.items()))

    def 值(a):
        return F(a.get('', 0))

class 世界:

    def __init__(self):
        self.方程, self.乘積, self.階段, self.紀錄 = ([], [], {}, [])
        self.分母, self.階段標 = ([], {})
        self._n = itertools.count(1)
        self._誰 = ['（直接）']

    def _記(self, 動作):
        self.紀錄.append((self._誰[-1], 動作))

    def _新(self, 名):
        return 式({f'{名}#{next(self._n)}': F(1)})

    def 未知數(self, 名):
        self._記('未知數')
        return self._新(名)

    def 量(self, 主體, 物, 時點=None):
        k = (主體, 物)
        if k not in self.階段:
            self.階段[k] = [self._新(f'{主體}.{物}@0')]
            self.階段標[k] = [None]
        標 = self.階段標[k]
        if 時點 is None:
            if any((x is not None for x in 標)):
                raise ValueError(f'時點未綁定：{主體}／{物} 有帶時點的變動（{[x for x in 標 if x][0]}）')
            return self.階段[k][-1]
        if 時點 not in 標:
            raise ValueError(f'沒有這個時點：{主體}／{物}／{時點}')
        return self.階段[k][len(標) - 1 - 標[::-1].index(時點)]

    def 起(self, 主體, 物):
        if (主體, 物) not in self.階段:
            self.量(主體, 物)
        return self.階段[主體, 物][0]

    def 帳本(self, 主體, 物, 變化, 時點=None):
        self._記('帳本')
        self.量(主體, 物) if (主體, 物) not in self.階段 else None
        舊 = self.階段[主體, 物][-1]
        新 = self._新(f'{主體}.{物}@{len(self.階段[主體, 物])}')
        self.方程.append(新 - 舊 - 式.常(變化))
        self.階段[主體, 物].append(新)
        self.階段標[主體, 物].append(時點)
        return 新

    def 設(self, a, 值):
        self._記('設')
        self.方程.append(式.常(a) - 式.常(值))

    def 乘(self, a, b):
        self._記('乘')
        a, b = (式.常(a), 式.常(b))
        if a.是常數():
            return b.倍(a.值())
        if b.是常數():
            return a.倍(b.值())
        z = self._新('積')
        self.乘積.append((z, a, b))
        return z

    def 除(self, a, b):
        self._記('除')
        a, b = (式.常(a), 式.常(b))
        if b.是常數():
            if b.值() == 0:
                raise ValueError('分母為 0')
            return a.倍(1 / b.值())
        z = self._新('商')
        self.分母.append((z, b))
        self.乘積.append((a, z, b)) if len(a) == 1 and '' not in a else self._商(z, a, b)
        return z

    def _商(self, z, a, b):
        t = self._新('被除')
        self.方程.append(t - a)
        self.乘積.append((t, z, b))

    def 和(self, xs):
        self._記('和')
        r = 式.常(0)
        for x in xs:
            r = r + 式.常(x)
        return r

    def 差(self, a, b):
        self._記('差')
        return 式.常(a) - 式.常(b)

    def _消去(self):
        rows = [dict(e) for e in self.方程]
        piv = {}
        for r in rows:
            for p, pr in piv.items():
                if r.get(p):
                    c = r[p]
                    for k, v in pr.items():
                        r[k] = r.get(k, 0) - c * v
            r = {k: v for k, v in r.items() if v != 0}
            vs = [k for k in r if k != '']
            if not vs:
                if r.get('', 0) != 0:
                    raise ValueError('條件矛盾')
                continue
            p = vs[0]
            c = r[p]
            r = {k: v / c for k, v in r.items()}
            for q, qr in piv.items():
                if qr.get(p):
                    d = qr[p]
                    for k, v in r.items():
                        qr[k] = qr.get(k, 0) - d * v
                    piv[q] = {k: v for k, v in qr.items() if v != 0}
            piv[p] = r
        return {p: -r.get('', F(0)) for p, r in piv.items() if all((k in (p, '') for k in r))}

    def _代(self, e, 已知):
        r = 式.常(0)
        for k, v in e.items():
            r = r + (式({'': v}) if k == '' else 式({'': 已知[k] * v}) if k in 已知 else 式({k: v}))
        return r

    def 解詳(self, 目標):
        t = self._新('所求')
        self.方程.append(t - 式.常(目標))
        tk = next(iter(t))
        try:
            for _ in range(50):
                已知 = self._消去()
                動 = False
                for z, a, b in list(self.乘積):
                    a2, b2 = (self._代(a, 已知), self._代(b, 已知))
                    if a2.是常數() or b2.是常數():
                        self.方程.append(z - (b2.倍(a2.值()) if a2.是常數() else a2.倍(b2.值())))
                        self.乘積.remove((z, a, b))
                        動 = True
                if not 動:
                    break
            已知 = self._消去()
        except ValueError as e:
            return {'狀態': '矛盾', '值': None, '原因': str(e)}
        for _, d in self.分母:
            d2 = self._代(d, 已知)
            if d2.是常數() and d2.值() == 0:
                return {'狀態': '分母無效', '值': None, '原因': '分母為 0'}
        if tk not in 已知:
            return {'狀態': '欠定', '值': None, '原因': '所求沒有唯一值'}
        連 = {tk}
        組 = [{k for k in e if k} for e in self.方程]
        動 = True
        while 動:
            動 = False
            for g in 組:
                if g & 連 and (not g <= 連):
                    連 |= g
                    動 = True
        待 = sum((1 for tr in self.乘積 if {k for e in tr for k in e if k} & 連))
        for z, d in self.分母:
            d2 = self._代(d, 已知)
            if not d2.是常數() and ({k for k in z if k} | {k for k in d2 if k}) & 連:
                return {'狀態': '欠定', '值': None, '原因': '和所求相連的分母還沒定'}
        return {'狀態': '唯一', '值': 已知[tk], '原因': '', '待決乘積': 待}

    def 解(self, 目標):
        r = self.解詳(目標)
        if r['狀態'] in ('矛盾', '分母無效'):
            raise ValueError(r['原因'])
        return r['值']

def 概念(名):

    def deco(fn):

        def wrap(w, *a, **k):
            w._誰.append(名)
            try:
                return fn(w, *a, **k)
            finally:
                w._誰.pop()
        wrap.概念名 = 名
        return wrap
    return deco
