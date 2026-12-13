# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '補集計數', '檔': '分層\\補集計數.py', '階': 3, '吃': ['擁有', '速率'], '禁': ['增加', '減少', '移轉', '購買', '賣出'], '寫': ['交卷'], '來源洞': ['train-2880'], '前綴': '率·個數·補集計數', '開關': '--不要C補集計數', '算': ['份量算.除', '份量算.差', {'式': 'v_Y ÷ r_Y − v_X ÷ r_X'}], '守': ['所求 ask(count(Y, ?, not X))', '剛好兩筆 rate＋兩筆同單位事實、沒別的有數行', '個數是正整數、X ≤ 總數'], '入口': '量_正版卡全部（鏈尾 目標需時 後）／補集計數.答', '註': 'C 第十二任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C補集計數' not in _sys.argv
_人 = {'person', 'people', 'persons'}

def _同群(p, y):
    p, y = (EQ._格(p), EQ._格(y))
    return p == y or (p in _人 and y in _人)

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '補集計數：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '補集計數：不適用'}

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1:
        return None
    Q = asks[0][0]
    if not isinstance(Q, EQ.呼) or Q.名 != 'count' or len(Q) != 3 or (str(Q[1]).strip() != '?'):
        return None
    標 = str(Q[2]).strip().lower().split()
    if len(標) < 2 or 標[0] != 'not':
        return None
    Y, X = (str(Q[0]), ' '.join(標[1:]))
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    率 = [t for t in 有 if t.名 == 'rate' and len(t) == 4 and (EQ._事實位(t) == 2)]
    量 = [t for t in 有 if t not in 率]
    if len(率) != 2 or len(量) != 2:
        return None
    個數 = {}
    for r in 率:
        U = EQ._格(r[1])
        配 = [t for t in 量 if EQ._事實位(t) == 2 and len(t) >= 3 and (EQ._格(t[1]) == U)]
        if len(配) != 1:
            return None
        rv, v = (_說數.數值(r[2]), _說數.數值(配[0][2]))
        if rv <= 0 or v <= 0:
            return None
        n = 份量.除(v, rv)
        if n[0].denominator != 1:
            return None
        個數[EQ._格(r[3])] = n
    if len({id(t) for t in 量 for r in 率 if EQ._格(t[1]) == EQ._格(r[1])}) != 2:
        return None
    nX = 個數.get(EQ._格(X))
    nY = [n for p, n in 個數.items() if _同群(p, Y) and p != EQ._格(X)]
    if nX is None or len(nY) != 1 or nX[0] > nY[0][0]:
        return None
    d = 份量.差(nY[0][0], nX[0])
    return 份量.成((d[0], f'sub({nY[0][1]}, {nX[1]})'), 補集計數=f'{EQ._分(nY[0][0])} {Y} − {EQ._分(nX[0])} {X}')
