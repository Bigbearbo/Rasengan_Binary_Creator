# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '兩人收入差', '檔': '分層\\兩人收入差.py', '階': 4, '吃': ['單價', '賣出', '比較差'], '禁': ['增加', '減少', '移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-2429'], '前綴': '差·收入·兩人收入差', '開關': '--不要C兩人收入差', '算': ['份量算.積', '份量算.差', {'式': 'p甲 × n甲 − p乙 × n乙'}], '守': ['所求 ask(more(甲, 乙, U, ?, earn))', '每人一筆 price(人, 物, p, U)＋一筆 sell(人, 件, n)，兩人件相同', '有數行全用到（背景 have([甲, 乙], X, 1, each) 除外）', '差 > 0'], '入口': '量_正版卡全部（鏈尾 轉售利潤 後）／兩人收入差.答', '註': 'C 第十六任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C兩人收入差' not in _sys.argv
_收字 = {'earn', 'make', 'money', 'income', 'revenue', 'earning', 'earnings'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '兩人收入差：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '兩人收入差：不適用'}

def _正(s):
    return ' '.join(str(s).lower().split())

def _同物(a, b):
    a, b = (_正(a), _正(b))
    return a == b or a.rstrip('s') == b.rstrip('s') or (a.endswith('ies') and a[:-3] + 'y' == b) or (b.endswith('ies') and b[:-3] + 'y' == a)

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _背景(t, 人們):
    if t.名 != 'have' or len(t) != 4 or _數(t[2]) != 1 or (_正(t[3]) != 'each'):
        return False
    s = _正(t[0]).strip('[]')
    return {x.strip() for x in s.split(',')} == set(人們)

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 != 'more' or len(Q) != 5 or str(Q[3]).strip() != '?' or (_正(Q[4]) not in _收字):
        return None
    甲, 乙, U = (_正(EQ._格(Q[0])), _正(EQ._格(Q[1])), EQ._格(Q[2]))
    if 甲 == 乙:
        return None
    事 = [t for t in 行們 if t.名 not in ('ask', '參考算法')]
    用, 收 = ([], {})
    件們 = set()
    for 人 in (甲, 乙):
        價 = [t for t in 事 if t.名 == 'price' and len(t) == 4 and (EQ._事實位(t) == 2) and (_正(EQ._格(t[0])) == 人) and _同物(EQ._格(t[3]), U)]
        賣 = [t for t in 事 if t.名 == 'sell' and len(t) == 3 and (EQ._事實位(t) == 2) and (_正(EQ._格(t[0])) == 人)]
        if len(價) != 1 or len(賣) != 1:
            return None
        p, n = (_數(價[0][2]), _數(賣[0][2]))
        if p is None or n is None or p <= 0 or (n <= 0):
            return None
        件們.add(Z.單數(EQ._格(賣[0][1])))
        用 += [價[0], 賣[0]]
        收[人] = 份量.積([p, n])
    if len(件們) != 1:
        return None
    for t in 事:
        if any((t is u for u in 用)) or _背景(t, (甲, 乙)):
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None:
            return None
    差 = 份量.差(收[甲][0], 收[乙][0])
    if 差[0] <= 0:
        return None
    return 份量.成((差[0], f'sub({收[甲][1]}, {收[乙][1]})'), 兩人收入差=f'{收[甲][1]} − {收[乙][1]} {U}')
