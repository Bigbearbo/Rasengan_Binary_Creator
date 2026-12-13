# -*- coding: utf-8 -*-
from .底層 import 概念, 式

def _定值(w, 量式):
    import copy
    try:
        return copy.deepcopy(w).解(量式)
    except ValueError:
        return None

def 門檻內值(q, 門檻):
    return q if q <= 門檻 else 門檻

def 超過值(q, 門檻):
    return q - 門檻 if q > 門檻 else 0 * q

@概念('門檻內')
def 門檻內(w, 量式, 門檻):
    q = _定值(w, 量式)
    return None if q is None else 量式 if q <= 門檻 else 式.常(門檻)

@概念('超過')
def 超過(w, 量式, 門檻):
    q = _定值(w, 量式)
    return None if q is None else 量式 - 式.常(門檻) if q > 門檻 else 式.常(0)
關係表 = {'至少': lambda a, b: a >= b, '超過': lambda a, b: a > b, '至多': lambda a, b: a <= b, '不到': lambda a, b: a < b, '等於': lambda a, b: a == b}

@概念('比大小')
def 比大小(w, 甲式, 乙式, 關係=None):
    a, b = (_定值(w, 甲式), _定值(w, 乙式))
    if a is None or b is None:
        return None
    if 關係 is None:
        return '大於' if a > b else '等於' if a == b else '小於'
    return bool(關係表[關係](a, b))

def 記結果(w, 名, 結果, 句號=None):
    w.記('比較結果', str(名).strip().lower(), 結果, 句號, 要用到=False)

@概念('選數')
def 選數(w, 結果, *式們):
    if isinstance(結果, bool) and len(式們) == 2:
        return 式們[0] if 結果 else 式們[1]
    if 結果 in ('大於', '等於', '小於') and len(式們) == 3:
        return 式們[('大於', '等於', '小於').index(結果)]
    return None
