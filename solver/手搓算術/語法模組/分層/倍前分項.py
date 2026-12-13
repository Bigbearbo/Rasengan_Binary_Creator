# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '倍前分項', '檔': '分層\\倍前分項.py', '階': 4, '吃': ['擁有', '增加', '倍數', '式除', '式減', '式加'], '禁': ['移轉', '購買', '賣出'], '寫': ['交卷'], '來源洞': ['train-2726'], '前綴': '合計·倍數·倍前分項', '開關': '--不要C倍前分項', '算': ['份量算.除', '份量算.合計', '份量算.差', {'式': 'T ÷ k − Σ已知項'}], '守': ['所求 have(項, U, ?, Tb)，Tb 含 before', '剛好一筆 have(_, time(s), k>1, -) 與一筆非 Tb 的總分', '各項尾詞相同；份數行（有的話）＝已知項數＋1', '有數行沒有別的'], '入口': '量_正版卡全部（鏈尾 給出份額購買 後）／倍前分項.答', '註': 'C 第十四任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C倍前分項' not in _sys.argv
_倍單位 = {'time', 'times'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '倍前分項：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '倍前分項：不適用'}

def _正規(s):
    return ' '.join(str(s).lower().split())

def _尾(s):
    w = _正規(s).split()
    return w[-1].rstrip('s') if w else ''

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
    if Q.名 != 'have' or len(Q) != 4 or str(Q[2]).strip() != '?':
        return None
    項q, U, Tb = (_正規(EQ._格(Q[0])), _正規(EQ._格(Q[1])), _正規(Q[3]))
    if 'before' not in Tb.split():
        return None
    尾 = _尾(項q)
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    for t in 有:
        if EQ._事實位(t) is None or _數(t[EQ._事實位(t)]) is None:
            return None
    已知 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (_正規(EQ._格(t[1])) == U) and (_正規(t[3]) == Tb)]
    if not 已知 or any((_尾(EQ._格(t[0])) != 尾 or _正規(EQ._格(t[0])) == 項q for t in 已知)):
        return None
    if len({_正規(EQ._格(t[0])) for t in 已知}) != len(已知):
        return None
    倍們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (_正規(EQ._格(t[1])) in _倍單位)]
    總們 = [t for t in 有 if t not in 已知 and t not in 倍們 and (len(t) >= 3) and (EQ._事實位(t) == 2) and (_正規(EQ._格(t[1])) == U) and (len(t) < 4 or _正規(t[3]) != Tb)]
    份們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (_尾(EQ._格(t[1])) == 尾)]
    if len(倍們) != 1 or len(總們) != 1 or len(份們) > 1:
        return None
    if len(已知) + len(倍們) + len(總們) + len(份們) != len(有):
        return None
    k, T = (_數(倍們[0][2]), _數(總們[0][2]))
    if k <= 1 or T <= 0:
        return None
    if 份們 and _數(份們[0][2]) != len(已知) + 1:
        return None
    前 = 份量.除(T, k)
    已 = 份量.合計([_數(t[2]) for t in 已知])
    r = 份量.差(前[0], 已[0])
    if r[0] <= 0:
        return None
    return 份量.成((r[0], f'sub({前[1]}, {已[1]})'), 倍前分項=f"{EQ._分(T)} ÷ {EQ._分(k)} − ({' + '.join((EQ._分(_數(t[2])) for t in 已知))}) {U}")
