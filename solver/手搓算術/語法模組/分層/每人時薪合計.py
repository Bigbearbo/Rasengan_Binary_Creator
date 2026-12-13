# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '每人時薪合計', '檔': '分層\\每人時薪合計.py', '階': 4, '吃': ['速率', '擁有', '耗時'], '禁': ['增加', '減少', '移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-2729'], '前綴': '率·每人·每人時薪合計', '開關': '--不要C每人時薪合計', '算': ['份量算.積', {'式': 'r × n × (J × t | h)'}], '守': ['所求 ask(earn(…, U, ?))', 'rate 第 5 格 each／per X，人數 have(_, X, n, -)', '工時＝take 每件 × 件數，或一筆 have(_, 時, h)', '有數行全用到、不多不少'], '入口': '量_正版卡全部（鏈尾 子集兩價 後）／每人時薪合計.答', '註': 'C 第十五任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C每人時薪合計' not in _sys.argv
_問動 = {'earn', 'make', 'get', 'receive', 'pay', 'cost'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '每人時薪合計：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '每人時薪合計：不適用'}

def _同物(a, b):
    a, b = (' '.join(str(a).lower().split()), ' '.join(str(b).lower().split()))
    if a == b or a.rstrip('s') == b.rstrip('s'):
        return True
    if a.endswith('ies') and a[:-3] + 'y' == b or (b.endswith('ies') and b[:-3] + 'y' == a):
        return True
    return {a, b} in ({'man', 'men'}, {'woman', 'women'}, {'person', 'people'}, {'child', 'children'})

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 not in _問動 or len(Q) < 3 or str(Q[2]).strip() != '?':
        return None
    U = EQ._格(Q[1])
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    率們 = [t for t in 有 if t.名 == 'rate' and len(t) == 5 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), U)]
    if len(率們) != 1:
        return None
    率 = 率們[0]
    r, 時, 每 = (_數(率[2]), EQ._格(率[3]), ' '.join(str(率[4]).lower().split()))
    if r is None or r <= 0:
        return None
    字 = 每.split(' ', 1)
    if len(字) != 2 or 字[0] not in ('each', 'per', 'every'):
        return None
    X = 字[1]
    人們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (str(t[3]).strip() == '-') and _同物(EQ._格(t[1]), X)]
    if len(人們) != 1:
        return None
    n = _數(人們[0][2])
    if n is None or n <= 0 or n.denominator != 1:
        return None
    用 = [率, 人們[0]]
    耗們 = [t for t in 有 if t.名 == 'take' and len(t) >= 3 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), 時)]
    值們 = [r, n]
    if len(耗們) == 1:
        件 = EQ._格(耗們[0][0])
        件們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (str(t[3]).strip() == '-') and _同物(EQ._格(t[1]), 件) and (t is not 人們[0])]
        if len(件們) != 1:
            return None
        J, t_ = (_數(件們[0][2]), _數(耗們[0][2]))
        if J is None or t_ is None or J <= 0 or (t_ <= 0):
            return None
        用 += [耗們[0], 件們[0]]
        值們 += [J, t_]
    elif not 耗們:
        時們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), 時) and (t is not 人們[0])]
        if len(時們) != 1:
            return None
        h = _數(時們[0][2])
        if h is None or h <= 0:
            return None
        用.append(時們[0])
        值們.append(h)
    else:
        return None
    if len(有) != len(用):
        return None
    合 = 份量.積(值們)
    return 份量.成(合, 每人時薪合計=f"{' × '.join((EQ._分(v) for v in 值們))} {U}")
