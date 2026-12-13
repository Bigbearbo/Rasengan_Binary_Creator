# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句合計 as QS, 問句共用 as QC
from 說式 import 數 as _N
呼 = Z.呼
_行, _常識, _句 = (QC.卡行解析, QC.常識行, QC.取問句)

class 拒(Exception):
    pass

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        return {'status': '拒', 'reason': '平均：' + str(e)}

def _單(w):
    return Z.單數(str(w).strip().lower())

def _答(lines):
    原 = _N.源卡([str(l) for l in lines])
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('所求不是一個 P(…)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    句 = ' '.join(_句(Q尾).lower().split())
    if '平均' not in QS.問句形狀(句):
        raise 拒('問句沒有 average／mean')
    if Q.名 == 'rate' and len(Q) == 4 and (str(Q[2]).strip() in ('?', '？')):
        主, X, Y = (_單(Q[0]), _單(Q[1]), _單(Q[3]))
    else:
        raise 拒('所求不是 rate(主, X, ?, Y)')
    if any((isinstance(a, 呼) for a in Q)):
        raise 拒('所求裡有中間量')
    事 = [(t, 尾) for t, 尾 in 原 if t.名 not in ('ask', '參考算法')]
    if any((t.名 in QC.事件名 for t, _ in 事)):
        raise 拒('卡上有事件（帳本的事）')
    數行 = [(t, 尾) for t, 尾 in 事 if any((Z.是數(a) for a in t)) and (not _常識(尾))]
    if any((any((isinstance(a, 呼) for a in t)) for t, _ in 數行)):
        raise 拒('卡上有中間量行')
    用 = set()
    Ns = [(i, t) for i, (t, _) in enumerate(數行) if t.名 == 'have' and _單(t[0]) == 主 and (_單(t[1]) == Y) and Z.是數(t[2])]
    if len(Ns) != 1:
        raise 拒(f'主人的個數（have({主}, {Y}, N)）不是剛好一行')
    N = _N.數值(Ns[0][1][2])
    用.add(Ns[0][0])
    if N <= 0:
        raise 拒('個數不是正數')
    自 = [(i, t) for i, (t, _) in enumerate(數行) if t.名 == 'have' and _單(t[0]) == 主 and (_單(t[1]) == X) and Z.是數(t[2])]
    if len(自) > 1:
        raise 拒('主人的總量寫了兩行')
    式們 = []
    if 自:
        總 = _N.數值(自[0][1][2])
        用.add(自[0][0])
        式們.append(str(總))
    else:
        總, 佔 = (F(0), F(0))
        成員們 = {_單(t[0]) for i, (t, _) in enumerate(數行) if i not in 用 and _單(t[0]) != 主}
        for m in sorted(成員們):
            mx = [(i, t) for i, (t, _) in enumerate(數行) if _單(t[0]) == m and t.名 == 'have' and (_單(t[1]) == X) and Z.是數(t[2])]
            mr = [(i, t) for i, (t, _) in enumerate(數行) if _單(t[0]) == m and t.名 == 'rate' and (len(t) == 4) and (_單(t[1]) == X) and (_單(t[3]) == Y) and Z.是數(t[2])]
            my = [(i, t) for i, (t, _) in enumerate(數行) if _單(t[0]) == m and t.名 == 'have' and (_單(t[1]) == Y) and Z.是數(t[2])]
            if mx and (not mr) and (not my) and (len(mx) == 1):
                總 += _N.數值(mx[0][1][2])
                佔 += 1
                用.add(mx[0][0])
                式們.append(str(mx[0][1][2]))
            elif mr and my and (not mx) and (len(mr) == 1) and (len(my) == 1):
                n, r = (_N.數值(my[0][1][2]), _N.數值(mr[0][1][2]))
                總 += n * r
                佔 += n
                用.update({mr[0][0], my[0][0]})
                式們.append(f'{my[0][1][2]}×{mr[0][1][2]}')
            else:
                raise 拒(f'成員 {m} 的量讀不懂')
        if 佔 != N:
            raise 拒(f'成員個數加起來（{佔}）不等於 {N}')
    沒用 = [t for i, (t, _) in enumerate(數行) if i not in 用]
    if 沒用:
        raise 拒(f'有數的行沒用到（{Z._印(沒用[0])[:40]}）')
    v = 總 / N
    if v <= 0:
        raise 拒('平均不是正數')
    r = {'status': 'ok', 'value': _寫(v), '積木': '平均', '式': f"({' + '.join(式們)}) ÷ {Ns[0][1][2]}", '依據': f'問句問平均；個數 have({主}, {Y}, {Ns[0][1][2]})'}
    return _N.交(r, [str(l) for l in lines], v, 格式=_寫)

def _寫(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 10 ** 6).denominator == 1 else f'{v.numerator}/{v.denominator}'
