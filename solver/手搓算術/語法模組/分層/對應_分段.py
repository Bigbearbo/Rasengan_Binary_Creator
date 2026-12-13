# -*- coding: utf-8 -*-
from . import 對應
from . import 分段層 as D

@對應.接('所求', '分段層', 開關名='分段')
def 分段式(t, c, p, 率可):
    if c in ('門檻內', '超過') and len(p) == 2 and t.開.get('分段'):
        from .轉換層 import 拒, num
        r = {'門檻內': D.門檻內, '超過': D.超過}[c](t.w, t.E(p[0]), num(p[1]))
        if r is None:
            raise 拒(f'{c}：量還不知道多少，切不開')
        return r
    if c == '選數' and len(p) >= 3 and t.開.get('分段'):
        from .轉換層 import 拒
        if isinstance(p[-1], dict) and p[-1].get('概念') == '比大小':
            q = p[-1].get('參數', [])
            關 = str(q[2]).strip() if len(q) > 2 and q[2] not in ('—', '-', None) else None
            if len(q) < 2 or (關 is not None and 關 not in D.關係表):
                raise 拒(f"比大小：寫法不對（{q[2:] or ''}）")
            結 = D.比大小(t.w, t.E(q[0]), t.E(q[1]), 關)
            if 結 is None:
                raise 拒('比大小：兩邊還算不出數，比不了')
        elif isinstance(p[-1], str):
            名 = p[-1].strip().lower()
            if not t.w.有記('比較結果', 名):
                raise 拒(f'選數：沒有這個比大小的結果：{p[-1]}')
            結 = t.w.取('比較結果', 名)
        else:
            raise 拒('選數：最後一格要是比大小或它的結果名')
        r = D.選數(t.w, 結, *[t.E(y) for y in p[:-1]])
        if r is None:
            raise 拒(f'選數：數的個數和結果對不上（{len(p) - 1} 個數；結果是成立／不成立要 2 個，大於／等於／小於要 3 個）')
        return r
    if c == '比大小':
        from .轉換層 import 拒
        raise 拒('比大小的結果不是數：要給 選數 用')
    return None

@對應.接('事實', '分段層')
def 比大小事實(t, s):
    from .轉換層 import 概, 拒
    c, p = (概(s), s['參數'])
    if c != '比大小' or len(p) != 4 or (not t.開.get('分段')):
        return None
    關 = str(p[2]).strip() if p[2] not in ('—', '-', None) else None
    if 關 is not None and 關 not in D.關係表:
        raise 拒(f'比大小：關係看不懂（{p[2]}）')
    結 = D.比大小(t.w, t.E(p[0]), t.E(p[1]), 關)
    if 結 is None:
        raise 拒('比大小：兩邊還算不出數，比不了')
    D.記結果(t.w, p[3], 結, s.get('句號'))
    return True
