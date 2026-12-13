# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '轉售利潤', '檔': '分層\\轉售利潤.py', '階': 4, '吃': ['單價', '賣出', '式加', '式乘', '式減'], '禁': ['增加', '減少', '移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-3441'], '前綴': '利潤·轉售·轉售利潤', '開關': '--不要C轉售利潤', '算': ['份量算.差', {'式': '乙價 − 甲價'}], '守': ['所求 ask(profit(乙, U, ?))', '兩筆同物同單位 price：乙一筆、甲一筆', 'sell(甲, _, 物, 非數)', '乙價式子只引用甲價', '有數行全用到', '利潤 > 0'], '入口': '量_正版卡全部（鏈尾 單份量鏈 後）／轉售利潤.答', '註': 'C 第十六任；前瞻封存洞（d93c930a）；小積木，四則交 份量算；暫解（一買一賣單件價）'}
開 = '--不要C轉售利潤' not in _sys.argv

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '轉售利潤：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '轉售利潤：不適用'}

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

def _代(x, 查):
    if not isinstance(x, EQ.呼):
        v = _數(x)
        return None if v is None else (v, EQ._分(v))
    if x.名 not in ('add', 'sub', 'mul', 'div'):
        return 查(x)
    子 = [_代(a, 查) for a in x]
    if not 子 or None in 子:
        return None
    值們 = [v for v, _ in 子]
    if x.名 == 'add':
        v = 份量.合計(值們)[0]
    elif x.名 == 'mul':
        v = 份量.積(值們)[0]
    elif len(子) != 2:
        return None
    elif x.名 == 'sub':
        v = 份量.差(值們[0], 值們[1])[0]
    else:
        if 值們[1] == 0:
            return None
        v = 份量.除(值們[0], 值們[1])[0]
    return (v, f"{x.名}({', '.join((s for _, s in 子))})")

def _答(lines):
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 != 'profit' or len(Q) < 3 or str(Q[2]).strip() != '?':
        return None
    乙, U = (_正(EQ._格(Q[0])), EQ._格(Q[1]))
    事 = [t for t in 行們 if t.名 not in ('ask', '參考算法')]
    價們 = [t for t in 事 if t.名 == 'price' and len(t) == 4 and _同物(EQ._格(t[3]), U)]
    if len(價們) != 2 or not _同物(EQ._格(價們[0][1]), EQ._格(價們[1][1])):
        return None
    物 = EQ._格(價們[0][1])
    乙價們 = [t for t in 價們 if _正(EQ._格(t[0])) == 乙]
    甲價們 = [t for t in 價們 if _正(EQ._格(t[0])) != 乙]
    if len(乙價們) != 1 or len(甲價們) != 1 or EQ._事實位(甲價們[0]) != 2:
        return None
    甲價列 = 甲價們[0]
    甲 = _正(EQ._格(甲價列[0]))
    p1 = _數(甲價列[2])
    if p1 is None or p1 <= 0:
        return None
    賣們 = [t for t in 事 if t.名 == 'sell' and len(t) == 4 and (_正(EQ._格(t[0])) == 甲) and _同物(EQ._格(t[2]), 物) and (_數(t[3]) is None) and (not isinstance(t[3], EQ.呼))]
    if len(賣們) != 1:
        return None
    for t in 事:
        if t is 甲價列 or t is 乙價們[0] or t is 賣們[0]:
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None:
            return None

    def 查(ref):
        位 = EQ._引用位(ref)
        if 位 is None or 位 != 2 or EQ._鍵(ref, 位) != EQ._鍵(甲價列, 2):
            return None
        return (p1, EQ._分(p1))
    x = 乙價們[0][2]
    p2 = _代(x, 查)
    if p2 is None or p2[0] <= 0:
        return None
    差 = 份量.差(p2[0], p1)
    if 差[0] <= 0:
        return None
    return 份量.成((差[0], f'sub({p2[1]}, {EQ._分(p1)})'), 轉售利潤=f'{p2[1]} − {EQ._分(p1)} {U}')
