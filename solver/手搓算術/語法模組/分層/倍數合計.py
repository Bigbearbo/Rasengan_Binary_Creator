# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '倍數合計', '檔': '分層\\倍數合計.py', '階': 4, '吃': ['增加', '倍數', '速率'], '禁': ['減少', '移轉'], '寫': ['交卷'], '來源洞': ['train-3020'], '前綴': '合計·倍數·倍數合計', '開關': '--不要C倍數合計', '算': ['份量算.合計', {'式': '(n + k×n) [× 單價]'}], '守': ['倍數行 V(主, U, mul(k, V(主, U, ?, T1)), T2) 引用基數行的時段', '所求時段同時寫到 T1、T2', '有數行只有 基數／倍數／（錢）一筆 rate'], '入口': '量_正版卡全部（鏈尾 比例賣出收入 後）／倍數合計.答', '註': 'C 第十三任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C倍數合計' not in _sys.argv
_錢 = {'dollar', '$', 'usd'}
_錢動 = {'earn', 'make', 'collect', 'raise'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '倍數合計：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '倍數合計：不適用'}

def _同物(a, b):
    a, b = (a.strip().lower(), b.strip().lower())
    return a == b or a.endswith(' ' + b) or b.endswith(' ' + a) or (a.rstrip('s') == b.rstrip('s'))

def _正規(s):
    return ' '.join(str(s).lower().split())

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if len(Q) != 4 or str(Q[2]).strip() != '?':
        return None
    倍們 = []
    for t in 行們:
        if t.名 in ('ask', '參考算法') or len(t) != 4 or (not isinstance(t[2], EQ.呼)) or (t[2].名 != 'mul') or (len(t[2]) != 2):
            continue
        k, 引 = (t[2][0], t[2][1])
        if isinstance(k, EQ.呼) or not isinstance(引, EQ.呼) or len(引) != 4 or (str(引[2]).strip() != '?'):
            continue
        倍們.append((t, k, 引))
    if len(倍們) != 1:
        return None
    倍, k, 引 = 倍們[0]
    V, 主, T1, T2 = (倍.名, EQ._格(倍[0]), _正規(引[3]), _正規(倍[3]))
    if 引.名 != V or EQ._格(引[0]) != 主 or T1 == T2 or (not _同物(EQ._格(引[1]), EQ._格(倍[1]))):
        return None
    try:
        k = _說數.數值(k)
    except Exception:
        return None
    if k <= 0:
        return None
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    基們 = [t for t in 有 if t.名 == V and len(t) == 4 and (EQ._事實位(t) == 2) and (EQ._格(t[0]) == 主) and (_正規(t[3]) == T1) and _同物(EQ._格(t[1]), EQ._格(倍[1]))]
    if len(基們) != 1:
        return None
    基 = 基們[0]
    U, n = (EQ._格(基[1]), _說數.數值(基[2]))
    if n <= 0:
        return None
    T = _正規(Q[3])
    if T1 not in T or T2 not in T or EQ._格(Q[0]) != 主:
        return None
    k乘n = 份量.積([k, n])
    合 = 份量.合計([n, k乘n[0]])
    if Q.名 == V and _同物(EQ._格(Q[1]), U):
        if len(有) != 1:
            return None
        return 份量.成(合, 倍數合計=f'{EQ._分(n)} + {EQ._分(k)}×{EQ._分(n)} {U}')
    if Q.名 in _錢動 and EQ._格(Q[1]) in _錢:
        率們 = [t for t in 有 if t.名 == 'rate' and len(t) == 4 and (EQ._事實位(t) == 2) and (EQ._格(t[1]) in _錢) and _同物(EQ._格(t[3]), U)]
        if len(率們) != 1 or len(有) != 2:
            return None
        r = _說數.數值(率們[0][2])
        if r <= 0:
            return None
        return 份量.成(份量.積([合[0], r]), 倍數合計=f'({EQ._分(n)} + {EQ._分(k)}×{EQ._分(n)}) {U} × {EQ._分(r)}')
    return None
