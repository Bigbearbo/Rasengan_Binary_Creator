# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '百分比增幅', '檔': '分層\\百分比增幅.py', '階': 3, '吃': ['擁有', '百分比', '式加', '式乘'], '禁': ['移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-1974'], '前綴': '比例·百分比·百分比增幅', '開關': '--不要C百分比增幅', '算': ['份量算.差', '份量算.除', '份量算.積', {'式': '(新 − 舊) ÷ 舊 × 100'}], '守': ['所求 ask(have(X, percent, ?))＋句 percent increase／decrease', '同 X 同 U 兩筆值（卡序＝時序）', '值式子只引用另一筆', '其他有數行只准常識 percent 100', '增→新>舊、減→新<舊'], '入口': '量_正版卡全部（鏈尾 分段稅 後）／百分比增幅.答', '註': 'C 第十七任；前瞻封存洞；小積木，四則交 份量算；暫解（卡序當時序）'}
開 = '--不要C百分比增幅' not in _sys.argv
_增 = re.compile('percent(age)?\\s+(of\\s+)?increase|increase[ds]?\\s+by\\s+what\\s+percent|percent(age)?\\s+did\\s+.*\\bincrease', re.I)
_減 = re.compile('percent(age)?\\s+(of\\s+)?decrease|decrease[ds]?\\s+by\\s+what\\s+percent|percent(age)?\\s+did\\s+.*\\bdecrease', re.I)

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '百分比增幅：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '百分比增幅：不適用'}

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

def _代(x, 查):
    if not isinstance(x, EQ.呼):
        return _數(x)
    if x.名 not in ('add', 'sub', 'mul', 'div'):
        return 查(x)
    子 = [_代(a, 查) for a in x]
    if not 子 or None in 子:
        return None
    if x.名 == 'add':
        return 份量.合計(子)[0]
    if x.名 == 'mul':
        return 份量.積(子)[0]
    if len(子) != 2:
        return None
    if x.名 == 'sub':
        return 份量.差(子[0], 子[1])[0]
    return None if 子[1] == 0 else 份量.除(子[0], 子[1])[0]

def _答(lines):
    讀 = [(i, _說數.標行(t, raw), raw) for i, t, raw in Z.讀行(lines)]
    行們 = [t for _, t, _ in 讀]
    asks = [(t, raw) for _, t, raw in 讀 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], EQ.呼)):
        return None
    Q, 句 = (asks[0][0][0], asks[0][1])
    if Q.名 != 'have' or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？') or (_正(EQ._格(Q[1])) not in ('percent', '%')):
        return None
    增, 減 = (bool(_增.search(句)), bool(_減.search(句)))
    if 增 == 減:
        return None
    X = _正(EQ._格(Q[0]))
    事 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and (not _常識百(t))]
    值們 = [t for t in 事 if t.名 == 'have' and len(t) == 4 and (_正(EQ._格(t[0])) == X) and (not isinstance(t[1], EQ.呼)) and (_正(EQ._格(t[1])) not in ('percent', '%')) and (not isinstance(t[3], EQ.呼))]
    if len(值們) != 2 or len(事) != 2:
        return None
    舊行, 新行 = 值們
    if _正(EQ._格(舊行[1])) != _正(EQ._格(新行[1])) or _正(EQ._格(舊行[3])) == _正(EQ._格(新行[3])):
        return None
    舊 = _代(舊行[2], lambda r: None)

    def 查(ref):
        位 = EQ._引用位(ref)
        if 位 != 2 or EQ._鍵(ref, 位) != EQ._鍵(舊行, 2):
            return None
        return 舊
    if 舊 is None or 舊 <= 0:
        return None
    新 = _代(新行[2], 查)
    if 新 is None or (增 and 新 <= 舊) or (減 and 新 >= 舊):
        return None
    差, _ = 份量.差(新, 舊) if 增 else 份量.差(舊, 新)
    比, _ = 份量.除(差, 舊)
    v, _ = 份量.積([比, 100])
    式 = f'mul(div(sub({EQ._分(新)}, {EQ._分(舊)}), {EQ._分(舊)}), 100)' if 增 else f'mul(div(sub({EQ._分(舊)}, {EQ._分(新)}), {EQ._分(舊)}), 100)'
    return 份量.成((v, 式), 百分比增幅=f"{('增' if 增 else '減')} {EQ._分(舊)} → {EQ._分(新)}")
