# -*- coding: utf-8 -*-
數列運算 = ('等差和', '等比和', '次方')
上限 = 60

def _整(n):
    try:
        k = int(str(n).strip())
    except (TypeError, ValueError):
        raise ValueError('項數／次數要是寫得出來的整數')
    if not 1 <= k <= 上限:
        raise ValueError(f'項數／次數要在 1～{上限}')
    return k

def 數列展開(運算, 參數, 整數=None):
    N = lambda c, *p: {'概念': c, '參數': list(p)}
    if 運算 == '等差和' and len(參數) == 3:
        a, d, n = 參數
        return N('除', N('乘', n, N('加', N('乘', '2', a), N('乘', N('減', n, '1'), d))), '2')
    if 運算 == '次方' and len(參數) == 2:
        k = _整(整數)
        return 參數[0] if k == 1 else N('乘', *[參數[0]] * k)
    if 運算 == '等比和' and len(參數) == 3:
        a, r, _ = 參數
        k = _整(整數)
        項 = [a] + [N('乘', a, *[r] * i) for i in range(1, k)]
        return 項[0] if k == 1 else N('加', *項)
    raise ValueError(f'數列層：{運算} 的參數個數不對')

def 對數(數, 底):
    from fractions import Fraction as F
    數, 底 = (F(數), F(底))
    if 底 <= 1 or 數 < 1:
        raise ValueError('對數：底要大於 1、數要至少 1')
    n, v = (0, F(1))
    while v < 數 and n <= 上限:
        v *= 底
        n += 1
    if v != 數:
        raise ValueError('對數：不是剛好整數次')
    return n
