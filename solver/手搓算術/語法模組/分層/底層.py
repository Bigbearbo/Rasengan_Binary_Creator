# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
from fractions import Fraction as F

def 字面式(v):
    v = F(v)
    a = abs(v)
    s = str(a.numerator) if a.denominator == 1 else f'除 {a.numerator} {a.denominator}'
    return s if v >= 0 else f'負號 {s}'

class 字面(F):
    __slots__ = ('s', '說')

    def __new__(cls, v, s=None, 說=None):
        o = super().__new__(cls, v)
        o.s = s
        o.說 = 說
        return o

    def __reduce__(self):
        return (字面, (F(self.numerator, self.denominator), self.s, self.說))

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

    @staticmethod
    def _s(x):
        if isinstance(x, 字面) and x.s is not None:
            return x.s
        return 字面式(F(x))

    def _二(a, b, op, v, 反=False):
        r = a._二原(b, op, v, 反)
        if isinstance(r, 字面):
            x, y = (b, a) if 反 else (a, b)
            r.說 = _說二(op, x, y)
        return r

    def _二原(a, b, op, v, 反=False):
        if not isinstance(b, (F, int)):
            return NotImplemented
        帶 = isinstance(a, 字面) and a.s is not None or (isinstance(b, 字面) and b.s is not None)
        if not 帶:
            return 字面(v)
        x, y = (b, a) if 反 else (a, b)
        fx, fy = (F(x), F(y))
        if op == '加':
            if fx == 0:
                return 字面(v, 字面._s(y))
            if fy == 0:
                return 字面(v, 字面._s(x))
            if 字面._s(y).startswith('負號 '):
                return 字面(v, f'減 {字面._s(x)} {字面._s(y)[3:]}')
            if 字面._s(x).startswith('負號 '):
                return 字面(v, f'減 {字面._s(y)} {字面._s(x)[3:]}')
        if op == '減':
            if fy == 0:
                return 字面(v, 字面._s(x))
            if fx == 0:
                return 字面(v, 字面._負(字面._s(y)))
            if 字面._s(y).startswith('負號 '):
                return 字面(v, f'加 {字面._s(x)} {字面._s(y)[3:]}')
        if op == '乘':
            if fx == 0 or fy == 0:
                return 字面(0)
            for p, q in ((x, y), (y, x)):
                if not (isinstance(p, 字面) and p.s is not None):
                    if F(p) == 1:
                        return 字面(v, 字面._s(q))
                    if F(p) == -1:
                        return 字面(v, 字面._負(字面._s(q)))
            nx, ny = (字面._s(x).startswith('負號 '), 字面._s(y).startswith('負號 '))
            if nx or ny:
                body = f'乘 {(字面._s(x)[3:] if nx else 字面._s(x))} {(字面._s(y)[3:] if ny else 字面._s(y))}'
                return 字面(v, body if nx and ny else 字面._負(body))
        if op == '除':
            if fx == 0:
                return 字面(0)
            if not (isinstance(y, 字面) and y.s is not None):
                if fy == 1:
                    return 字面(v, 字面._s(x))
                if fy == -1:
                    return 字面(v, 字面._負(字面._s(x)))
            nx, ny = (字面._s(x).startswith('負號 '), 字面._s(y).startswith('負號 '))
            if nx or ny:
                body = f'除 {(字面._s(x)[3:] if nx else 字面._s(x))} {(字面._s(y)[3:] if ny else 字面._s(y))}'
                return 字面(v, body if nx and ny else 字面._負(body))
        return 字面(v, f'{op} {字面._s(x)} {字面._s(y)}')

    @staticmethod
    def _負(t):
        return t[3:] if t.startswith('負號 ') else f'負號 {t}'

    def __add__(a, b):
        return a._二(b, '加', F(a) + F(b)) if isinstance(b, (F, int)) else NotImplemented

    def __radd__(a, b):
        return a._二(b, '加', F(b) + F(a), 反=True) if isinstance(b, (F, int)) else NotImplemented

    def __sub__(a, b):
        return a._二(b, '減', F(a) - F(b)) if isinstance(b, (F, int)) else NotImplemented

    def __rsub__(a, b):
        return a._二(b, '減', F(b) - F(a), 反=True) if isinstance(b, (F, int)) else NotImplemented

    def __mul__(a, b):
        return a._二(b, '乘', F(a) * F(b)) if isinstance(b, (F, int)) else NotImplemented

    def __rmul__(a, b):
        return a._二(b, '乘', F(b) * F(a), 反=True) if isinstance(b, (F, int)) else NotImplemented

    def __truediv__(a, b):
        return a._二(b, '除', F(a) / F(b)) if isinstance(b, (F, int)) else NotImplemented

    def __rtruediv__(a, b):
        return a._二(b, '除', F(b) / F(a), 反=True) if isinstance(b, (F, int)) else NotImplemented

    def __neg__(a):
        return 字面(-F(a), None if a.s is None else 字面._負(a.s), None if a.說 is None else _負樹(a.說))
_一 = ('常', F(1), '一')

def _說一():
    try:
        import 說式
        return _一 if 說式.開 else None
    except ImportError:
        return None

def _負樹(t):
    return t[1] if t[0] == '負' else ('負', t)

def _說樹(x):
    t = getattr(x, '說', None)
    if t is not None:
        return t
    x = F(x)
    if x == 1:
        return ('常', F(1), '一')
    if x == 100:
        return ('常', F(100), '百分比')
    return ('數', x, None)

def _說二(op, x, y):
    tx, ty = (getattr(x, '說', None), getattr(y, '說', None))
    if tx is None and ty is None:
        return None
    fx, fy = (F(x), F(y))
    if op == '加':
        if tx is None and fx == 0:
            return ty
        if ty is None and fy == 0:
            return tx
    elif op == '減':
        if ty is None and fy == 0:
            return tx
        if tx is None and fx == 0:
            return _負樹(ty)
    elif op in ('乘', '除'):
        if tx is None and fx == 0 or (op == '乘' and ty is None and (fy == 0)):
            return None
        是一 = lambda t, f: t is None and f == 1 or t == _一
        是負一 = lambda t, f: t is None and f == -1 or t == ('負', _一)
        if 是一(ty, fy):
            return tx
        if 是負一(ty, fy):
            return None if tx is None else _負樹(tx)
        if op == '乘' and 是一(tx, fx):
            return ty
        if op == '乘' and 是負一(tx, fx):
            return None if ty is None else _負樹(ty)
    if op == '加' and ty is not None and (ty[0] == '負'):
        return ('減', _說樹(x), ty[1])
    return (op, _說樹(x), _說樹(y))

def _數(x):
    return x if isinstance(x, 字面) else 字面(F(x))

class 式(dict):

    @staticmethod
    def 常(v):
        return 式({'': _數(v)}) if not isinstance(v, 式) else v

    def __add__(a, b):
        b = 式.常(b)
        r = 式(a)
        for k, v in b.items():
            r[k] = _數(r.get(k, 0)) + v
        return 式({k: v for k, v in r.items() if v != 0 or k == ''})
    __radd__ = __add__

    def __neg__(a):
        return 式({k: -v for k, v in a.items()})

    def __sub__(a, b):
        return a + -式.常(b)

    def __rsub__(a, b):
        return 式.常(b) - a

    def 倍(a, c):
        return 式({k: v * _數(c) for k, v in a.items()})

    def 是常數(a):
        return all((k == '' or v == 0 for k, v in a.items()))

    def 值(a):
        return _數(a.get('', 0))

class 世界:

    def __init__(self):
        self.方程, self.乘積, self.階段, self.紀錄 = ([], [], {}, [])
        self.分母, self.階段標 = ([], {})
        self._n = itertools.count(1)
        self._誰 = ['（直接）']

    def _記(self, 動作):
        self.紀錄.append((self._誰[-1], 動作))

    def _新(self, 名):
        return 式({f'{名}#{next(self._n)}': 字面(1, None, _說一())})

    def 記(self, 種, 鍵, 值, 句號=None, 要用到=True, **附):
        if not hasattr(self, '備忘'):
            self.備忘 = {}
        self.備忘[種, 鍵] = dict(附, 值=值, 句號=句號, 要用到=要用到, 用到=False)

    def 有記(self, 種, 鍵=None):
        m = getattr(self, '備忘', {})
        return [k for t, k in m if t == 種] if 鍵 is None else (種, 鍵) in m

    def 取(self, 種, 鍵, 整筆=False):
        m = getattr(self, '備忘', {})
        if (種, 鍵) not in m:
            raise ValueError(f'沒有記這一筆：{種}／{鍵}')
        m[種, 鍵]['用到'] = True
        return m[種, 鍵] if 整筆 else m[種, 鍵]['值']

    def 沒用到的備忘(self):
        return [(種, 鍵, r['句號']) for (種, 鍵), r in getattr(self, '備忘', {}).items() if r['要用到'] and (not r['用到'])]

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

    def 末(self, 主體, 物):
        if (主體, 物) not in self.階段:
            self.量(主體, 物)
        return self.階段[主體, 物][-1]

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
                        r[k] = _數(r.get(k, 0)) - c * v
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
                        qr[k] = _數(qr.get(k, 0)) - d * v
                    piv[q] = {k: v for k, v in qr.items() if v != 0}
            piv[p] = r
        return {p: -_數(r.get('', 0)) for p, r in piv.items() if all((k in (p, '') for k in r))}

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
        return {'狀態': '唯一', '值': 已知[tk], '原因': '', '待決乘積': 待, '式': getattr(已知[tk], 's', None)}

    def 取極值(self, 式們, 取='大'):
        self._記('取極值')
        vs = []
        for e in 式們:
            r = self.解詳(e)
            if r['狀態'] != '唯一':
                return None
            vs.append(r['值'])
        return (max if 取 == '大' else min)(vs) if vs else None

    @staticmethod
    def 取整(值, 方式='四捨五入'):
        v = F(值)
        n, d = (v.numerator, v.denominator)
        return F({'四捨五入': (2 * n + d) // (2 * d), '進位': -(-n // d), '捨去': n // d}[方式])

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
        wrap.原 = fn
        wrap.__doc__ = fn.__doc__
        return wrap
    return deco
