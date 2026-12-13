# -*- coding: utf-8 -*-
from fractions import Fraction as F
import 說式

class 源字(str):
    __slots__ = ('原序', '路徑')

    def __new__(cls, s, 原序, 路徑):
        o = super().__new__(cls, s)
        o.原序, o.路徑 = (原序, 路徑)
        return o

    def __str__(self):
        return self

    def strip(self, *a):
        return 源字(str.strip(self, *a), self.原序, self.路徑)

def _數樣(s):
    from 分層 import 兩層組式 as Z
    return Z.是數(s)

def _標(x, 原序, 路徑, 頭=None):
    from 分層 import 兩層組式 as Z
    if isinstance(x, Z.呼):
        y = Z.呼(x.名, [_標(a, 原序, 路徑 + (j,), 頭) for j, a in enumerate(x)])
        return y
    if isinstance(x, str) and _數樣(x):
        if 頭 is not None:
            推, 樹 = 推出查(頭, x)
            if 推:
                return 推字(x, 樹) if 樹 is not None else x
        return 源字(x, 原序, 路徑)
    return x

def 源卡(lines):
    from 分層 import 問句共用 as QC
    原 = QC.卡行解析(lines)
    if not 說式.開:
        return 原
    from 分層 import 兩層組式 as Z
    return [(_標(t, i, (), Z._印(t) if 推出 else None), 尾) for i, (t, 尾) in enumerate(原)]

def 數值(a):
    from 分層 import 兩層組式 as Z
    v = Z.數值(a)
    if 說式.開 and isinstance(a, 源字):
        return 說數(v, ('位', a.原序, a.路徑))
    if 說式.開 and isinstance(a, 句字):
        return 句數(a, v)
    if 說式.開 and isinstance(a, 推字) and (a.說 is not None):
        return 說數(v, a.說)
    return v
推出 = {}
推出原行 = set()
_推出堆 = []

def 推出行開始(lines):
    _推出堆.append((dict(推出), set(推出原行)))
    推出原行.update((str(l).strip() for l in lines))

def 推出新卡(lines):
    if not _推出堆:
        推出.clear()
        推出原行.clear()
    推出原行.update((str(l).strip() for l in lines))

def 推出行結束():
    d, s = _推出堆.pop() if _推出堆 else ({}, set())
    推出.clear()
    推出.update(d)
    推出原行.clear()
    推出原行.update(s)

def 登記推出(行頭, 字面, 值):
    頭們 = {str(行頭).strip()}
    try:
        from 分層 import 正版卡翻譯 as T, 兩層組式 as Z
        for l in T.翻([str(行頭).strip() + '.']):
            l = str(l).strip()
            頭們.add(l[:Z.T.J._body_end(l)].strip())
    except Exception:
        pass
    try:
        from 分層 import 正版卡翻譯 as T, 兩層組式 as Z
        t = Z._切(str(行頭).strip())
        i = T._事件值欄.get(getattr(t, '名', None))
        if i is not None and len(t) > i:
            kk = '·'.join([t.名] + [T._印(a) for j, a in enumerate(t) if j != i])
            頭們.add(T._印(Z.呼('have', ['名值', kk, t[i], '-'])))
    except Exception:
        pass
    樹 = 值.說 if isinstance(值, 說數) else None
    for h in 頭們:
        if h:
            推出.setdefault(h, {})[str(字面).strip()] = 樹

def 補常(行頭, 字面, 因):
    from 說式 import 說 as Y
    if not 說式.開 or 因 not in Y.常數表:
        return
    推出.setdefault(str(行頭).strip(), {})[str(字面).strip()] = ('常', Y.常數表[因], 因)

def 推出查(行, 字):
    if not 推出:
        return (False, None)
    s, 字 = (str(行).strip(), str(字).strip())
    for k, d in 推出.items():
        if s.startswith(k) and 字 in d:
            return (True, d[字])
    return (False, None)

class 句字(str):
    __slots__ = ('行',)

    def __new__(cls, s, 行):
        o = super().__new__(cls, s)
        o.行 = 行
        return o

    def __str__(self):
        return self

    def strip(self, *a):
        return 句字(str.strip(self, *a), self.行)

    def __reduce__(self):
        return (句字, (self[:], self.行))

def 標parse(s, 行):
    if not 說式.開 or not isinstance(s, dict):
        return s
    from 分層 import 兩層組式 as Z

    def 走(x):
        if isinstance(x, dict):
            a = x.get('參數')
            if isinstance(a, list):
                x['參數'] = [走(y) for y in a]
            return x
        if isinstance(x, list):
            return [走(y) for y in x]
        if type(x) is str and (Z.是數(x) or 點小數(x)):
            推, 樹 = 推出查(行, x)
            if 推:
                return 推字(x, 樹) if 樹 is not None else x
            return 句字(x, 行)
        return x
    return 走(s)

def 點小數(x):
    import re
    return isinstance(x, str) and re.fullmatch('-?\\.\\d+', x.strip()) is not None

def 標行(x, 行):
    if not 說式.開:
        return x
    from 分層 import 兩層組式 as Z
    if isinstance(x, Z.呼):
        return Z.呼(x.名, [標行(a, 行) for a in x])
    if type(x) is str and Z.是數(x):
        推, 樹 = 推出查(行, x)
        if 推:
            return 推字(x, 樹) if 樹 is not None else x
        return 句字(x, 行)
    return x

def 句數(a, v):
    if v is None or not 說式.開:
        return v
    if isinstance(a, 推字) and a.說 is not None:
        return 說數(v, a.說)
    if not isinstance(a, 句字):
        return v
    推, 樹 = 推出查(a.行, a)
    if 推:
        return 說數(v, 樹) if 樹 is not None else v
    return 說數(v, ('源', a.行, str.strip(a)))

class 推字(str):
    __slots__ = ('說',)

    def __new__(cls, s, 說):
        o = super().__new__(cls, s)
        o.說 = 說
        return o

    def __str__(self):
        return self

    def strip(self, *a):
        return 推字(str.strip(self, *a), self.說)

    def __reduce__(self):
        return (推字, (self[:], self.說))

def 交字(r, v, 跑VM=True):
    if not 說式.開 or not isinstance(r, dict) or r.get('status') != 'ok':
        return r
    t = getattr(v, '說', None)
    if t is None:
        return dict(r, 說式='未說：答案沒有說式（中途有沒出處的數）') if 跑VM else r
    if not 跑VM:
        return dict(r, value=推字(str(r['value']), t))
    return 交(r, None, 說數(F(v), t), 格式=lambda z: 推字(str(F(z)), t))

def _樹(x):
    if isinstance(x, 說數):
        return x.說
    x = F(x)
    if x == 1:
        return ('常', F(1), '一')
    if x == -1:
        return ('負', ('常', F(1), '一'))
    if x == 100:
        return ('常', F(100), '百分比')
    return ('數', x, None)

def _是(x):
    return isinstance(x, (int, F)) and (not isinstance(x, bool))

class 說數(F):
    __slots__ = ('說',)

    def __new__(cls, v, 說):
        v = F(v)
        o = super().__new__(cls, v.numerator, v.denominator)
        o.說 = 說
        return o

    def _原(self):
        return F(self.numerator, self.denominator)

    def __add__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 0:
            return self
        return 說數(self._原() + F(o), ('加', self.說, _樹(o)))

    def __radd__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 0:
            return self
        return 說數(F(o) + self._原(), ('加', _樹(o), self.說))

    def __sub__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 0:
            return self
        return 說數(self._原() - F(o), ('減', self.說, _樹(o)))

    def __rsub__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 0:
            return -self
        return 說數(F(o) - self._原(), ('減', _樹(o), self.說))

    def __mul__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 1:
            return self
        if not isinstance(o, 說數) and o in (0, -1):
            return F(0) if o == 0 else -self
        return 說數(self._原() * F(o), ('乘', self.說, _樹(o)))

    def __rmul__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 1:
            return self
        if not isinstance(o, 說數) and o in (0, -1):
            return F(0) if o == 0 else -self
        return 說數(F(o) * self._原(), ('乘', _樹(o), self.說))

    def __truediv__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 1:
            return self
        if not isinstance(o, 說數) and o == -1:
            return -self
        return 說數(self._原() / F(o), ('除', self.說, _樹(o)))

    def __rtruediv__(self, o):
        if not _是(o):
            return NotImplemented
        if not isinstance(o, 說數) and o == 0:
            return F(0)
        return 說數(F(o) / self._原(), ('除', _樹(o), self.說))

    def __neg__(self):
        return 說數(-self._原(), ('負', self.說))

    def __pos__(self):
        return self

    def __abs__(self):
        return self if self >= 0 else -self

    def __reduce__(self):
        return (F, (self.numerator, self.denominator))

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        return self

def _沒出處(n):
    if n[0] == '數':
        return n[1]
    if n[0] in ('位', '常', '格', '源', '數名'):
        return None
    for x in n[1:]:
        r = _沒出處(x)
        if r is not None:
            return r
    return None
_VM快取 = {}
樹表 = {}
樹上限 = 4000

def _樹大小(n, 記=None, 上=None):
    記 = {} if 記 is None else 記
    k = id(n)
    if k in 記:
        return 記[k]
    s = 1 if n[0] in ('位', '常', '格', '源', '數', '數名') else 1 + sum((_樹大小(x, 記) for x in n[1:]))
    記[k] = s
    return s

def 常數(v, 因):
    from 說式 import 說 as Y
    v = F(v)
    if not 說式.開 or Y.常數表.get(因) != v:
        return v
    return 說數(v, ('常', v, 因))

def 取整(值, 方式='四捨五入'):
    from 分層.底層 import 世界
    r = 世界.取整(F(值), 方式)
    if 說式.開 and isinstance(值, 說數):
        return 說數(r, (方式, 值.說))
    return r

def 換算常數(a, b, v):
    from 說式 import 說 as Y
    因 = Y.換算因(a, b, v)
    return 常數(v, 因) if 因 else F(v)

def 交(r, lines, 值=None, 格式=None):
    if not 說式.開 or not isinstance(r, dict) or r.get('status') != 'ok':
        return r
    from 分層 import 問句共用 as QC
    from 說式 import 說 as Y
    格式 = 格式 or QC.分數字
    if not isinstance(值, 說數):
        return dict(r, 說式='未說：答案不是說數（中途轉成普通數或走了詞表沒有的運算）')
    try:
        大 = _樹大小(值.說)
    except RecursionError:
        大 = 樹上限 + 1
    if 大 > 樹上限:
        return dict(r, 說式=f'未說：說式樹太大（>{樹上限} 節點，帳本消去長出來的）')
    缺 = _沒出處(值.說)
    if 缺 is not None:
        return dict(r, 說式=f'未說：數字沒有出處（{QC.分數字(缺)}）')
    try:
        鍵 = (值.說, tuple(map(str, lines)) if lines is not None else None, 說式.原卡)
        if 鍵 not in _VM快取:
            if len(_VM快取) > 20000:
                _VM快取.clear()
            try:
                _VM快取[鍵] = Y.執行(值.說, lines)
            except Y.說拒 as e:
                _VM快取[鍵] = e
        got = _VM快取[鍵]
        if isinstance(got, Exception):
            raise got
        v, 紀 = got
    except Y.說拒 as e:
        return dict(r, 說式=f'未說：{e}')
    except (RecursionError, ValueError, ZeroDivisionError, OSError) as e:
        return dict(r, 說式=f'未說：{type(e).__name__} {str(e)[:30]}')
    if v != F(值):
        return dict(r, 說式=f'未說：VM {QC.分數字(v)} 跟影子值 {QC.分數字(F(值))} 不同')
    if len(樹表) > 5000:
        樹表.clear()
    樹表[紀['說']] = (值, lines)
    return dict(r, value=格式(v), 說=紀['說'], 說式='VM')
