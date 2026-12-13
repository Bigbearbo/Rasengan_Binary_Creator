# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '單份量鏈', '檔': '分層\\單份量鏈.py', '階': 4, '吃': ['速率', '擁有', '式常'], '禁': ['增加', '減少', '移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-2583'], '前綴': '率·一份·單份量鏈', '開關': '--不要C單份量鏈', '算': ['份量算.除', '份量算.積', {'式': 'R ÷ N × k × p'}], '守': ['所求第 4 格寫 1 份 X 和期', '份數行 X 對上所求', 'rate 時/週、have 期/週、rate U/時 各一筆', '有數行全用到、不多不少'], '入口': '量_正版卡全部（鏈尾 每人時薪合計 後）／單份量鏈.答', '註': 'C 第十五任；前瞻封存洞（d93c930a）；小積木，四則交 份量算；暫解（只收一條鏈）'}
開 = '--不要C單份量鏈' not in _sys.argv
_問動 = {'earn', 'make', 'get', 'receive'}
_份動 = {'hire', 'have', 'teach', 'take', 'run', 'coach'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '單份量鏈：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '單份量鏈：不適用'}

def _同物(a, b):
    a, b = (' '.join(str(a).lower().split()), ' '.join(str(b).lower().split()))
    return a == b or a.rstrip('s') == b.rstrip('s') or (a.endswith('ies') and a[:-3] + 'y' == b) or (b.endswith('ies') and b[:-3] + 'y' == a)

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
    if Q.名 not in _問動 or len(Q) != 4 or str(Q[2]).strip() != '?':
        return None
    U, 述 = (EQ._格(Q[1]), ' '.join(str(Q[3]).lower().split()))
    m = re.match('(?:1|one|each|a) (.+?) (?:in|for|per|each) (?:a |one |1 |the )?(\\w+)$', 述)
    if not m:
        return None
    X, 期 = (m.group(1), m.group(2))
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    份們 = [t for t in 有 if t.名 in _份動 and len(t) in (3, 4) and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), X) and (len(t) == 3 or str(t[3]).strip() == '-')]
    if len(份們) != 1:
        return None
    N = _數(份們[0][2])
    if N is None or N <= 1 or N.denominator != 1:
        return None
    薪們 = [t for t in 有 if t.名 == 'rate' and len(t) == 4 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), U)]
    if len(薪們) != 1:
        return None
    時 = ' '.join(str(薪們[0][3]).lower().split()).split(' ')[0]
    p = _數(薪們[0][2])
    時率們 = [t for t in 有 if t.名 == 'rate' and len(t) == 4 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[1]), 時)]
    if len(時率們) != 1:
        return None
    R, 週 = (_數(時率們[0][2]), EQ._格(時率們[0][3]))
    期們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[0]), 期) and _同物(EQ._格(t[1]), 週)]
    if len(期們) != 1:
        return None
    k = _數(期們[0][2])
    if None in (p, R, k) or min(p, R, k) <= 0:
        return None
    if len(有) != 4:
        return None
    一份 = 份量.除(R, N)
    合 = 份量.積([一份[0], k, p])
    return 份量.成((合[0], f'mul({一份[1]}, {EQ._分(k)}, {EQ._分(p)})'), 單份量鏈=f'{EQ._分(R)} ÷ {EQ._分(N)} × {EQ._分(k)} × {EQ._分(p)} {U}')
