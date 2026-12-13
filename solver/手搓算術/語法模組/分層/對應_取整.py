# -*- coding: utf-8 -*-
from fractions import Fraction as F
from . import 對應
_取整 = {'上取整': '進位', '下取整': '捨去', '四捨五入': '四捨五入'}

def _值(t, x):
    from .轉換層 import 拒
    from .底層 import 式
    e = 式.常(t.E(x, 率可=True))
    鍵 = {k for k in e if k}
    if e.是常數():
        v = e.值()
        return (v, 鍵, getattr(v, 's', None))
    r = t.w.解詳(e)
    if r['狀態'] != '唯一':
        raise 拒(f"取整前解不出：{r['狀態']}")
    return (r['值'], 鍵, r.get('式'))

def _帶(v, 鍵, s):
    from .底層 import 式, 字面
    e = 式({'': 字面(v, s)})
    for k in 鍵:
        e[k] = F(0)
    return e

@對應.接('所求', '底層')
def 取整函數(t, c, p, 率可):
    if not t.開.get('率當量') or c not in ('上取整', '下取整', '四捨五入', '最大', '最小'):
        return None
    from .底層 import 世界, 字面式
    from .轉換層 import 拒
    if c in _取整:
        v, 鍵, s = _值(t, p[0])
        return _帶(世界.取整(v, _取整[c]), 鍵, f'{_取整[c]} {s or 字面式(F(v))}')
    xs = [_值(t, q) for q in p]
    鍵 = set().union(*[k for _, k, _ in xs])
    s = ' '.join((x[2] or 字面式(F(x[0])) for x in xs))
    vs = [x[0] for x in xs]
    return _帶((max if c == '最大' else min)(vs), 鍵, f"{('取大' if c == '最大' else '取小')} {s}")
