# -*- coding: utf-8 -*-
import re
import sys as _sys
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 分層 import 量綱鏈 as L
from 說式 import 數 as _說數
_運算 = {'add': lambda a, b: a + b, 'sub': lambda a, b: a - b, 'mul': lambda a, b: a * b, 'div': lambda a, b: a / b}
_問禁 = re.compile('\\b(more|less|fewer|left|remain|remaining|total|altogether|in all|each|per|average|mean|percent|percentage|than|both|cost|spend|spent|pay|save|saved|times|twice|half)\\b', re.I)
開 = '--不要C目標需時' not in _sys.argv

def _值(a):
    if Z.是數(a):
        return _說數.數值(a)
    if isinstance(a, EQ.呼) and a.名 in _運算 and (len(a) == 2):
        x, y = (_值(a[0]), _值(a[1]))
        if x is None or y is None or (a.名 == 'div' and y == 0):
            return None
        return _運算[a.名](x, y)
    return None

def _去目標(u):
    return ' '.join((w for w in EQ._格(u).replace('$', ' $ ').split() if w != 'goal')) or '-'

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '目標需時：開關關'}
    return _答(lines) or {'status': '拒', 'reason': '目標需時：不適用'}

def _答(lines):
    行們, 原行 = ([], {})
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _說數.標行(EQ._切(raw[:k]), raw[:k])
        except Exception:
            continue
        if isinstance(t, EQ.呼):
            m = re.search('"([^"]*)"', raw[k:])
            行們.append((t, m.group(1).strip() if m else ''))
            原行[id(t)] = raw[:k]
    asks = [(t, s) for t, s in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, 句 = (asks[0][0][0], asks[0][1])
    if not isinstance(Q, EQ.呼) or Q.名 != 'have' or len(Q) < 3 or (str(Q[2]).strip() != '?') or (not 句):
        return None
    T = EQ._格(Q[1])
    if T not in L.基本時間單位:
        return None
    ms = list(re.finditer('\\b(what|how|which)\\b', 句, re.I))
    段 = 句[ms[-1].start():] if ms else 句
    if not re.search('\\bhow (many ' + re.escape(T) + 's?|long)\\b', 段, re.I) or _問禁.search(段):
        return None
    有 = [(t, s) for t, s in 行們 if t.名 not in ('ask', '參考算法') and any((Z.是數(a) or isinstance(a, EQ.呼) for a in t))]
    目標 = [(t, s) for t, s in 有 if s == 句]
    if len(目標) != 1:
        return None
    g行 = 目標[0][0]
    if g行.名 not in ('have', 'goal') or EQ._事實位(g行) != 2:
        return None
    U, g = (_去目標(g行[1]), _說數.數值(g行[2]))
    其他 = [t for t, s in 有 if t is not g行]
    率 = [t for t in 其他 if t.名 == 'rate' and len(t) == 4 and (EQ._格(t[3]) == T) and (_值(t[2]) is not None)]
    if len(率) == 1 and len(其他) == 1:
        a, b = (_值(率[0][2]), 1)
        率行 = 率[0]
    else:
        段T = re.compile('^(\\d+(?:\\.\\d+)?)\\s+' + re.escape(T) + 's?$')
        帶 = [t for t in 其他 if len(t) == 4 and Z.是數(t[2]) and 段T.match(str(t[3]).strip().lower())]
        if len(帶) != 1:
            return None
        率行 = 帶[0]
        a = _說數.數值(率行[2])
        b = 段T.match(str(率行[3]).strip().lower()).group(1)
        b = _說數.數值(_說數.句字(b, 原行[id(率行)])) if _說數.說式.開 else Z.數值(b)
        for t in 其他:
            if t is 率行:
                continue
            if not (t.名 == 'have' and EQ._事實位(t) == 2 and (EQ._格(t[1]).split()[-1:] == [T]) and (_說數.數值(t[2]) == b)):
                return None
    if _去目標(率行[1]) != U or a is None or a <= 0 or (b <= 0) or (g <= 0):
        return None
    r = 份量.除(a, b)
    vs = 份量.除(g, r[0])
    return 份量.成(vs, 目標需時=f'{EQ._分(g)} {U} ÷ {EQ._分(r[0])} {U}/{T}')
