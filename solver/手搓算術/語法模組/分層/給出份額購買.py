# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '給出份額購買', '檔': '分層\\給出份額購買.py', '階': 4, '吃': ['移轉', '擁有', '單價', '子集', '式常'], '禁': ['增加', '減少', '賣出'], '寫': ['交卷'], '來源洞': ['train-2292'], '前綴': '價·移轉·給出份額購買', '開關': '--不要C給出份額購買', '算': ['份量算.積', '份量算.除', {'式': 'n × f [× c] ÷ p'}], '守': ['所求 ask(buy(乙, 物, ?))，乙＝give 的收方', '有數行只有 give 比例／甲的 have 帶單位／一筆 price／（換單位時）一筆常識換算', '個數是正整數'], '入口': '量_正版卡全部（鏈尾 倍數合計 後）／給出份額購買.答', '註': 'C 第十四任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C給出份額購買' not in _sys.argv
_問動 = {'buy', 'purchase', 'afford', 'get'}
_給動 = {'give', 'send', 'hand', 'donate'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '給出份額購買：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '給出份額購買：不適用'}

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
    if Q.名 not in _問動 or len(Q) not in (3, 4) or str(Q[2]).strip() != '?':
        return None
    乙, 物 = (EQ._格(Q[0]), EQ._格(Q[1]))
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    給們 = [t for t in 有 if t.名 in _給動 and len(t) == 4 and (EQ._事實位(t) == 3) and (EQ._格(t[1]) == 乙)]
    if len(給們) != 1:
        return None
    給 = 給們[0]
    甲, X, f = (EQ._格(給[0]), EQ._格(給[2]), _數(給[3]))
    if f is None or not 0 < f <= 1:
        return None
    持們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and (EQ._格(t[0]) == 甲) and _同物(EQ._格(t[1]), X)]
    if len(持們) != 1:
        return None
    n, Uh = (_數(持們[0][2]), EQ._格(持們[0][3]))
    if n is None or n <= 0 or Uh in ('-', ''):
        return None
    價們 = [t for t in 有 if t.名 == 'price' and len(t) == 3 and _同物(EQ._格(t[0]), 物)]
    if len(價們) != 1:
        return None
    a, b = (價們[0][1], 價們[0][2])
    if _數(a) is not None and _數(b) is None:
        p, Up = (_數(a), EQ._格(b))
    elif _數(b) is not None and _數(a) is None:
        p, Up = (_數(b), EQ._格(a))
    else:
        return None
    if p <= 0:
        return None
    用 = [給, 持們[0], 價們[0]]
    值們 = [n, f]
    if not _同物(Uh, Up):
        換們 = [t for t in 有 if t.名 == 'have' and len(t) == 4 and (EQ._事實位(t) == 2) and _同物(EQ._格(t[0]), Uh) and _同物(EQ._格(t[1]), Up) and (str(t[3]).strip() == '-')]
        if len(換們) != 1:
            return None
        c = _數(換們[0][2])
        if c is None or c <= 0:
            return None
        用.append(換們[0])
        值們.append(c)
    if len(有) != len(用):
        return None
    給出 = 份量.積(值們)
    個 = 份量.除(給出[0], p)
    if 個[0] <= 0 or 個[0].denominator != 1:
        return None
    return 份量.成((個[0], f'div({給出[1]}, {EQ._分(p)})'), 給出份額購買=f"{' × '.join((EQ._分(v) for v in 值們))} {Up} ÷ {EQ._分(p)}")
