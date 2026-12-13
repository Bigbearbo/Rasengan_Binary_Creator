# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '比例賣出收入', '檔': '分層\\比例賣出收入.py', '階': 3, '吃': ['擁有', '單價', '子集'], '禁': ['增加', '減少', '移轉', '購買'], '寫': ['交卷'], '來源洞': ['train-3047'], '前綴': '價·比例·比例賣出收入', '開關': '--不要C比例賣出收入', '算': ['份量算.積', {'式': 'Π 量鏈 × 賣出比 × 單價'}], '守': ['所求 ask(earn|make|collect(主, dollar, ?))', '一筆 sell(_, U, 0<f<1)、一筆 price(_, dollar, p)', '其餘有數行全是 have、串成一條以 U 結尾的鏈', '賣出個數是整數'], '入口': '量_正版卡全部（鏈尾 補集計數 後）／比例賣出收入.答', '註': 'C 第十二任；前瞻封存洞（d93c930a）；小積木，四則交 份量算'}
開 = '--不要C比例賣出收入' not in _sys.argv
_錢 = {'dollar', '$', 'usd'}
_問動 = {'earn', 'make', 'collect', 'raise'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '比例賣出收入：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '比例賣出收入：不適用'}

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1:
        return None
    Q = asks[0][0]
    if not isinstance(Q, EQ.呼) or Q.名 not in _問動 or len(Q) != 3 or (EQ._格(Q[1]) not in _錢) or (str(Q[2]).strip() != '?'):
        return None
    有 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and EQ._事實位(t) is not None]
    賣 = [t for t in 有 if t.名 == 'sell' and len(t) == 3 and (EQ._事實位(t) == 2)]
    價 = [t for t in 有 if t.名 == 'price' and len(t) == 3 and (EQ._事實位(t) == 2) and (EQ._格(t[1]) in _錢)]
    鏈 = [t for t in 有 if t.名 == 'have' and len(t) >= 3 and (EQ._事實位(t) == 2)]
    if len(賣) != 1 or len(價) != 1 or (not 鏈) or (len(賣) + len(價) + len(鏈) != len(有)):
        return None
    U, f, p = (EQ._格(賣[0][1]), _說數.數值(賣[0][2]), _說數.數值(價[0][2]))
    if not 0 < f < 1 or p <= 0:
        return None
    尾 = [t for t in 鏈 if EQ._格(t[1]) == U]
    if len(尾) != 1:
        return None
    值們, 用, cur = ([], set(), 尾[0])
    while cur is not None:
        if id(cur) in 用:
            return None
        用.add(id(cur))
        v = _說數.數值(cur[2])
        if v <= 0:
            return None
        值們.append(v)
        上 = [t for t in 鏈 if EQ._格(t[1]) == EQ._格(cur[0]) and id(t) not in 用]
        if len(上) > 1:
            return None
        cur = 上[0] if 上 else None
    if len(用) != len(鏈):
        return None
    值們.reverse()
    總 = 份量.積(值們)
    if (總[0] * f).denominator != 1:
        return None
    r = 份量.積(值們 + [f, p])
    return 份量.成(r, 比例賣出收入=f'{EQ._分(總[0])} {U} × {EQ._分(f)} × {EQ._分(p)}')
