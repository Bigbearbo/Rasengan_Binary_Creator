# -*- coding: utf-8 -*-
import sys as _sys
from fractions import Fraction as F
from 分層 import 轉換層 as C
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '花後剩反解', '檔': '分層\\花後剩反解.py', '階': 4, '吃': ['花費', '百分比', '擁有'], '禁': ['增加', '移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-2570'], '前綴': '反解·百分比·花後剩反解', '開關': '--不要C花後剩反解', '算': ['份量算.合計', '份量算.差', '份量算.除', {'式': 'L ÷ (1 − Σp/100)'}], '守': ['所求 ask(have(主, X, ?))', '花 主同、X同、percent、0<p<100', '剩 have(主, U, L, left…) 剛好一筆', '其他有數行只准常識 percent 100', 'Σp<100', '答案正整數且 > L'], '入口': '量_正版卡全部（鏈尾 用量換件合計 後）／花後剩反解.答', '註': 'C 第十七任；前瞻封存洞；小積木，四則交 份量算；暫解（只收百分比花法）'}
開 = '--不要C花後剩反解' not in _sys.argv
剩單位換算 = '--不要A1剩單位換算' not in _sys.argv
_花字 = {'spend', 'use', 'give', 'donate', 'lose', 'pay'}
_剩字 = {'left', 'remaining', 'remain', 'rest', 'left over', 'leftover'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '花後剩反解：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '花後剩反解：不適用'}

def _正(s):
    return ' '.join(str(s).lower().split())

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _常識百(t):
    return t.名 == 'have' and len(t) >= 3 and (_正(EQ._格(t[0])) == 'percent') and (_正(EQ._格(t[1])) in ('whole', 'percent')) and (_數(t[2]) == 100)

def _是單位(u):
    u = _正(u)
    return C._別名.get(u, u) in C._基 or C._別名.get(Z.單數(u), Z.單數(u)) in C._基

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 != 'have' or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？'):
        return None
    主, X = (_正(EQ._格(Q[0])), _正(EQ._格(Q[1])))
    事 = [t for t in 行們 if t.名 not in ('ask', '參考算法')]
    花們, 剩們 = ([], [])
    for t in 事:
        if _常識百(t):
            continue
        if t.名 in _花字 and len(t) >= 4 and (_正(EQ._格(t[0])) == 主) and (_正(EQ._格(t[1])) == X) and (_正(EQ._格(t[3])) in ('percent', '%')):
            p = _數(t[2])
            if p is None or not 0 < p < 100:
                return None
            花們.append(p)
            continue
        if t.名 == 'have' and len(t) == 4 and (_正(EQ._格(t[0])) == 主) and (_正(EQ._格(t[3])) in _剩字) and (_數(t[2]) is not None):
            剩們.append((_數(t[2]), _正(EQ._格(t[1]))))
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None or any((isinstance(a, EQ.呼) for a in t)):
            return None
    if not 花們 or len(剩們) != 1:
        return None
    L, U = 剩們[0]
    if L <= 0:
        return None
    L式 = EQ._分(L)
    if 剩單位換算 and U != X and _是單位(U) and _是單位(X):
        try:
            率 = F(str(C.換算率(U, X)))
        except Exception:
            return None
        L, L式 = (L * 率, f'mul({L式}, {EQ._分(率)})')
    s, s式 = 份量.合計(花們)
    if s >= 100:
        return None
    比, 比式 = 份量.差(1, s / 100)
    v, _ = 份量.除(L, 比)
    if v <= L or v.denominator != 1:
        return None
    式 = f'div({L式}, sub(1, div({(s式 if len(花們) > 1 else EQ._分(s))}, 100)))'
    return 份量.成((v, 式), 花後剩反解=f'{EQ._分(L)} ÷ (1 − {EQ._分(s)}%) {X}')
