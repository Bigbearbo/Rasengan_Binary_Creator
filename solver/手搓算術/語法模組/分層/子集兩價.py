# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '子集兩價', '檔': '分層\\子集兩價.py', '階': 4, '吃': ['子集', '單價', '擁有', '式常'], '禁': ['增加', '減少', '移轉'], '寫': ['交卷'], '來源洞': ['train-3036'], '前綴': '價·子集·子集兩價', '開關': '--不要C子集兩價', '算': ['份量算.差', '份量算.積', '份量算.合計', {'式': 'N × f × p1 + N × (1 − f) × p2'}], '守': ['所求 ask(earn(主, U, ?))', '有數行只有 一筆 subset 比例／一筆總數 have／兩筆 price（f 那份＋rest）／常識 whole-part', '兩筆價單位＝所求單位', 'N × f 是正整數'], '入口': '量_正版卡全部（鏈尾 目標差額 後）／子集兩價.答', '註': 'C 第十五任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C子集兩價' not in _sys.argv
_問動 = {'earn', 'make', 'get', 'collect', 'receive', 'raise'}
_子動 = {'subset', 'fraction'}
_其餘 = {'rest', 'remaining', 'other', 'others', 'the rest', 'remainder'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '子集兩價：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '子集兩價：不適用'}

def _同物(a, b):
    a, b = (' '.join(str(a).lower().split()), ' '.join(str(b).lower().split()))
    return a == b or a.rstrip('s') == b.rstrip('s') or (a.endswith('ies') and a[:-3] + 'y' == b) or (b.endswith('ies') and b[:-3] + 'y' == a)

def _去主(x):
    s = ' '.join(str(x).lower().split())
    return s.split("'s ", 1)[1] if "'s " in s else s

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _答(lines):
    讀 = [(i, _說數.標行(t, raw), raw) for i, t, raw in Z.讀行(lines)]
    行們 = [t for _, t, _ in 讀]
    常識 = {id(t) for _, t, raw in 讀 if t.名 == 'have' and len(t) == 4 and (EQ._格(t[0]) == 'whole') and (EQ._格(t[1]) == 'part') and ('#常識' in raw or '出處（無）' in raw)}
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 not in _問動 or len(Q) < 3 or str(Q[2]).strip() != '?':
        return None
    U = EQ._格(Q[1])
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    子們 = [t for t in 有 if t.名 in _子動 and len(t) == 3 and (EQ._事實位(t) == 2)]
    if len(子們) != 1:
        return None
    X, 標, f = (_去主(子們[0][0]), EQ._格(子們[0][1]), _數(子們[0][2]))
    if f is None or not 0 < f < 1:
        return None
    價們 = [t for t in 有 if t.名 == 'price' and len(t) == 3 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), U)]
    甲們 = [t for t in 價們 if _同物(EQ._格(t[0]), 標)]
    乙們 = [t for t in 價們 if EQ._格(t[0]) in _其餘]
    if len(價們) != 2 or len(甲們) != 1 or len(乙們) != 1:
        return None
    p1, p2 = (_數(甲們[0][2]), _數(乙們[0][2]))
    if p1 is None or p2 is None or p1 <= 0 or (p2 <= 0):
        return None
    總們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (id(t) not in 常識) and (str(t[3]).strip() == '-') and _同物(EQ._格(t[1]), X)]
    if len(總們) != 1:
        return None
    N = _數(總們[0][2])
    if N is None or N <= 0:
        return None
    常們 = [t for t in 有 if id(t) in 常識 and t.名 == 'have' and (len(t) == 4) and (EQ._格(t[0]) == 'whole') and (EQ._格(t[1]) == 'part') and (_數(t[2]) == 1)]
    if len(有) != 4 + len(常們):
        return None
    甲數 = 份量.積([N, f])
    if 甲數[0] <= 0 or 甲數[0].denominator != 1 or 甲數[0] >= N:
        return None
    餘比 = 份量.差(1, f)
    甲 = 份量.積([N, f, p1])
    乙 = 份量.積([N, 餘比[0], p2])
    合 = 份量.合計([甲[0], 乙[0]])
    式 = f'add({甲[1]}, mul({EQ._分(N)}, {餘比[1]}, {EQ._分(p2)}))'
    return 份量.成((合[0], 式), 子集兩價=f'{EQ._分(N)} × {EQ._分(f)} × {EQ._分(p1)} + {EQ._分(N)} × (1 − {EQ._分(f)}) × {EQ._分(p2)} {U}')
