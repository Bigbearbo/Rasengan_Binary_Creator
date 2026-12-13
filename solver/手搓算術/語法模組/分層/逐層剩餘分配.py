# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '逐層剩餘分配', '檔': '分層\\逐層剩餘分配.py', '階': 3, '吃': ['子集', '擁有', '速率', '百分比'], '禁': ['移轉', '增加'], '寫': ['交卷'], '來源洞': ['train-1971'], '前綴': '比例·剩餘·逐層剩餘分配', '開關': '--不要C逐層剩餘分配', '算': ['份量算.積', '份量算.差', '份量算.除', {'式': 'V×Π(1−f_j)×f_i ÷ N'}], '守': ['總額 rate／have(主, R, V) 剛好一筆', 'subset(R, A1, f1)＋≥1 筆 subset(remaining, Ai, fi)', '0<f<1', '所求句字剛好對上一份（或 left／remain → 最後剩）', 'each X ↔ have(主, X, N)', '其他有數行 → 拒'], '入口': '量_正版卡全部（鏈尾 加薪後累計 後）／逐層剩餘分配.答', '註': 'C 第十八任；前瞻封存洞；小積木，四則交 份量算；暫解（單鏈）'}
開 = '--不要C逐層剩餘分配' not in _sys.argv
_剩字 = {'remaining', 'rest', 'remainder', 'remaining amount', 'the rest', 'the remaining'}
_錢字 = {'usd', 'dollar', 'money', 'revenue', 'income', 'earning', 'salary'}
_剩問 = re.compile('\\b(left|remain|remains|remaining|leftover)\\b', re.I)
_期字 = {'day', 'week', 'month', 'year', 'hour', 'minute', 'time'}
_虛字 = {'and', 'of', 'the', 'a', 'an', 'on', 'in', 'for', 'to', 'cost', 'costs', 'amount', 'money'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '逐層剩餘分配：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '逐層剩餘分配：不適用'}

def _正(s):
    return ' '.join(str(s).lower().split())

def _數(x):
    if isinstance(x, EQ.呼):
        return None
    try:
        return _說數.數值(x)
    except Exception:
        return None

def _字(s):
    out = set()
    for w in re.findall('[a-z]+', _正(s)):
        if w in _虛字:
            continue
        out.add(w[:-1] if len(w) > 3 and w.endswith('s') else w)
    return out

def _句字(句):
    m = re.search('\\"(.*)\\"', 句)
    s = m.group(1) if m else 句
    return ({w[:-1] if len(w) > 3 and w.endswith('s') else w for w in re.findall('[a-z]+', s.lower())}, s)

def _答(lines):
    讀 = [(i, _說數.標行(t, raw), raw) for i, t, raw in Z.讀行(lines)]
    asks = [(t, raw) for _, t, raw in 讀 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], EQ.呼)):
        return None
    Q, 句 = (asks[0][0][0], asks[0][1])
    if Q.名 not in ('rate', 'have') or len(Q) < 3 or str(Q[2]).strip() not in ('?', '？'):
        return None
    行們 = [t for _, t, _ in 讀 if t.名 not in ('ask', '參考算法')]
    子們 = [t for t in 行們 if t.名 == 'subset']
    if len(子們) < 2 or any((len(t) not in (3, 4) for t in 子們)):
        return None
    R = _正(EQ._格(子們[0][0]))
    if R in _剩字 or any((_正(EQ._格(t[0])) not in _剩字 for t in 子們[1:])):
        return None
    份們 = []
    for t in 子們:
        f = _數(t[2])
        if f is None:
            return None
        if len(t) == 4:
            if _正(EQ._格(t[3])) not in ('percent', '%'):
                return None
            f = f / 100
        if not 0 < f < 1:
            return None
        份們.append((_正(EQ._格(t[1])), f))
    總們 = [t for t in 行們 if t.名 in ('rate', 'have') and len(t) >= 3 and (_正(EQ._格(t[1])) == R) and (_數(t[2]) is not None)]
    if len(總們) != 1:
        return None
    總 = 總們[0]
    主, V = (_正(EQ._格(總[0])), _數(總[2]))
    if V <= 0:
        return None
    問主, 問物 = (_正(EQ._格(Q[0])), _正(EQ._格(Q[1])))
    if 問主 not in ('-', 主) or (問物 not in _錢字 and 問物 != R):
        return None
    if Q.名 == 'rate':
        if 總.名 != 'rate' or len(Q) < 4 or len(總) < 4 or (_正(EQ._格(Q[3])) != _正(EQ._格(總[3]))):
            return None
    句字, 句文 = _句字(句)
    中 = [i for i, (A, _) in enumerate(份們) if _字(A) & 句字]
    if len(中) > 1:
        return None
    已用 = {id(總)} | {id(t) for t in 子們}
    N, X名 = (None, None)
    m = re.search('\\beach\\s+([a-z]+)', 句文.lower())
    if m and m.group(1) in _期字:
        m = None
    if m:
        x = m.group(1)
        x = x[:-1] if len(x) > 3 and x.endswith('s') else x
        人們 = [t for t in 行們 if t.名 == 'have' and len(t) >= 3 and (_正(EQ._格(t[0])) == 主) and (_字(EQ._格(t[1])) == {x}) and (_數(t[2]) is not None)]
        if len(人們) != 1:
            return None
        N, X名 = (_數(人們[0][2]), x)
        if N <= 0 or N.denominator != 1:
            return None
        已用.add(id(人們[0]))
    for t in 行們:
        if id(t) in 已用:
            continue
        if EQ._事實位(t) is not None or EQ._式子行位(t) is not None or any((isinstance(a, EQ.呼) for a in t)):
            return None
    剩, 剩式 = (V, EQ._分(V))
    值 = None
    for i, (A, f) in enumerate(份們):
        if 中 and i == 中[0]:
            值 = 份量.積([剩, f])[0]
            值式 = f'mul({剩式}, {EQ._分(f)})'
            break
        剩 = 份量.積([剩, 份量.差(1, f)[0]])[0]
        剩式 = f'mul({剩式}, sub(1, {EQ._分(f)}))'
    if 值 is None:
        if 中 or not _剩問.search(句文):
            return None
        值, 值式, 標 = (剩, 剩式, '最後剩')
    else:
        標 = 份們[中[0]][0]
    if N is not None:
        值 = 份量.除(值, N)[0]
        值式 = f'div({值式}, {EQ._分(N)})'
    if 值 <= 0 or 100 % 值.denominator != 0:
        return None
    return 份量.成((值, 值式), 逐層剩餘分配=f'{EQ._分(V)} 逐層取 {標}' + (f' ÷ {EQ._分(N)} {X名}' if N else ''))
