# -*- coding: utf-8 -*-
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 分層 import 分段層 as 段
from 說式 import 數 as _說數
螺旋宣告 = {'名': '分段稅', '檔': '分層\\分段稅.py', '階': 6, '吃': ['門檻', '百分比', '擁有', '式減'], '禁': ['增加', '移轉', '子集'], '寫': ['交卷'], '來源洞': ['train-2693'], '前綴': '分段·稅·分段稅', '開關': '--不要C分段稅', '算': ['分段層.門檻內值', '分段層.超過值', '份量算.積', '份量算.合計', {'式': 'min(I,a)×r1% ＋ max(I−a,0)×r2%'}], '守': ['所求 pay(主, tax…, ?) 或 have(主, tax…, ?)', '所得 have(主, T, 值) 剛好一筆', 'threshold(T, first, a) 剛好一筆', 'tax_rate first／rest 各一筆', '有數行全用到（所得式引用也算）', '稅 > 0'], '入口': '量_正版卡全部（鏈尾 花後剩反解 後）／分段稅.答', '註': 'C 第十七任；前瞻封存洞；小積木，四則交 份量算；暫解（兩段稅）'}
開 = '--不要C分段稅' not in _sys.argv
_稅字 = {'tax', 'taxes', 'taxe', 'income tax', 'income taxes', 'income taxe'}
_前字 = {'first'}
_後字 = {'rest', 'remaining', 'above', 'over', 'remainder', 'after'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '分段稅：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '分段稅：不適用'}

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
    行們 = [_說數.標行(t, raw) for _, t, raw in Z.讀行(lines)]
    asks = [t for t in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1 or (not isinstance(asks[0][0], EQ.呼)):
        return None
    Q = asks[0][0]
    if Q.名 not in ('pay', 'have') or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？') or (_正(EQ._格(Q[1])) not in _稅字):
        return None
    主 = _正(EQ._格(Q[0]))
    事 = [t for t in 行們 if t.名 not in ('ask', '參考算法') and (not _常識百(t))]
    門們 = [t for t in 事 if t.名 == 'threshold' and len(t) >= 3 and (_正(EQ._格(t[1])) in _前字) and (_數(t[2]) is not None)]
    if len(門們) != 1:
        return None
    T = _正(EQ._格(門們[0][0]))
    a = _數(門們[0][2])
    率們 = [t for t in 事 if t.名 == 'tax_rate' and len(t) >= 4 and (_正(EQ._格(t[0])) == T)]
    前率 = [t for t in 率們 if _正(EQ._格(t[1])) in _前字]
    後率 = [t for t in 率們 if _正(EQ._格(t[1])) in _後字]
    if len(前率) != 1 or len(後率) != 1 or len(率們) != 2:
        return None
    r1, r2 = (_數(前率[0][2]), _數(後率[0][2]))
    if any((_正(EQ._格(t[3])) not in ('percent', '%') for t in 率們)) or r1 is None or r2 is None:
        return None
    if not (0 < r1 < 100 and 0 < r2 < 100) or a is None or a <= 0:
        return None
    得們 = [t for t in 事 if t.名 == 'have' and len(t) >= 3 and (_正(EQ._格(t[0])) == 主) and (_正(EQ._格(t[1])) == T)]
    if len(得們) != 1:
        return None
    得 = 得們[0]
    已用 = {id(門們[0]), id(前率[0]), id(後率[0]), id(得)}
    數行 = {}
    for t in 事:
        位 = EQ._事實位(t)
        if 位 is not None and id(t) not in 已用:
            數行[EQ._鍵(t, 位)] = t
    引到 = set()

    def 查(ref):
        位 = EQ._引用位(ref)
        if 位 is None:
            return None
        k = EQ._鍵(ref, 位)
        t = 數行.get(k)
        if t is None:
            return None
        引到.add(id(t))
        return _數(t[位])
    I = _代(得[2], 查)
    if I is None or I <= 0:
        return None
    for t in 事:
        if id(t) in 已用 or id(t) in 引到:
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None:
            return None
    內 = 段.門檻內值(I, a)
    超 = 段.超過值(I, a)
    甲 = 份量.積([內, r1 / 100])
    乙 = 份量.積([超, r2 / 100])
    稅, _ = 份量.合計([甲[0], 乙[0]])
    if 稅 <= 0:
        return None
    式 = f'add(mul({EQ._分(內)}, {EQ._分(r1)}/100), mul({EQ._分(超)}, {EQ._分(r2)}/100))'
    return 份量.成((稅, 式), 分段稅=f'所得 {EQ._分(I)}：前 {EQ._分(a)} 課 {EQ._分(r1)}%、其餘課 {EQ._分(r2)}%')
