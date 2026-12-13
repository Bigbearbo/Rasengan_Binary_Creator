# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 部分 as P
from 分層 import 問句合計 as QS
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
_失 = {'lose', 'lost', 'loss', 'spill', 'spilled', 'damage', 'damaged', 'break', 'broken', 'spoil', 'spoiled'}
_禁形 = {'差多', '差少', '每', '平均', '比例', '花', '缺', '找錢'}

def 答(lines):
    行們 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            continue
        if isinstance(t, EQ.呼):
            行們.append((_說數.標行(t, raw), raw[k:]))
    asks = [(t, 尾) for t, 尾 in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q = asks[0][0][0]
    m = re.search('"([^"]*)"', asks[0][1])
    if not isinstance(Q, EQ.呼) or Q.名 != 'have' or len(Q) < 3 or (str(Q[2]).strip() != '?') or (not m):
        return None
    形 = set(QS.問句形狀(m.group(1)))
    if '剩' not in 形 or 形 & _禁形:
        return None
    主, U = (EQ._格(Q[0]), EQ._格(Q[1]))
    物, 損 = ({}, {})
    for t, _ in 行們:
        if t.名 in ('ask', '參考算法', 'equation'):
            continue
        有數 = any((Z.是數(a) or isinstance(a, EQ.呼) for a in t))
        if not 有數:
            continue
        if t.名 != 'have' or EQ._事實位(t) != 2 or len(t) < 3:
            return {'status': '拒', 'reason': f'損失後剩：{EQ._印(t)[:40]} 不是單純擁有'}
        o, u, tg, v = (EQ._格(t[0]), EQ._格(t[1]), EQ._格(t[3]) if len(t) > 3 else '-', _說數.數值(t[2]))
        if u == 'part' and o == 'whole' and (v == 1):
            continue
        if u == 'part' and tg in _失:
            if o in 損 or not 0 < v < 1:
                return {'status': '拒', 'reason': f'損失後剩：{o} 的損失比不對'}
            損[o] = v
        elif u == U:
            if o in 物:
                return {'status': '拒', 'reason': f'損失後剩：{o} 有兩筆'}
            物[o] = v
        else:
            return {'status': '拒', 'reason': f'損失後剩：{EQ._印(t)[:40]} 沒用到'}
    if not 損 or len(物) < 2:
        return None
    if 主 in 物 or any((o not in 物 for o in 損)):
        return {'status': '拒', 'reason': '損失後剩：損失的東西不在卡上或所求是單一樣'}
    份 = [(o, v, P.其餘比(損[o]) if o in 損 else F(1)) for o, v in 物.items()]
    s = sum((v * r for _, v, r in 份), F(0))
    if s <= 0:
        return {'status': '拒', 'reason': '損失後剩：剩下不是正數'}
    式 = 'add(' + ', '.join((f'mul({EQ._分(v)}, {EQ._分(r)})' if r != 1 else EQ._分(v) for _, v, r in 份)) + ')'
    return 份量.成((s, 式), 損失後剩=sorted(損))
