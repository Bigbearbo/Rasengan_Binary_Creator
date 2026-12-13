# -*- coding: utf-8 -*-
import re
import sys
from fractions import Fraction as F
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / '資訊句')]
import 解析 as J
from 分層 import 正版卡翻譯 as T
呼, _切, _印, _是值 = (T.呼, T._切, T._印, T._是值)
_問 = ('?', '？')

def _關係詞():
    s = {'percent', 'ratio', 'average', 'more', 'fewer', 'less', 'sum', 'difference', 'diff', 'same', 'equal', 'subset', 'rest', 'scale', 'double', 'discount', 'times', 'fraction', 'half', 'twice', 'older', 'younger', 'faster', 'longer', 'shorter', 'behind', 'ahead', 'solve', 'eq', 'exception'}
    try:
        from 分層 import 概念庫 as K
        for c, r in K.庫.items():
            if r.get('上位') in ('運算', '分段', '時點'):
                s |= {w for w in r['說法']['en'] if re.fullmatch('[a-z_]+', w)}
    except Exception:
        pass
    return s
關係 = _關係詞()

def _單(w):
    try:
        from 分層.詞形 import 單數
        return ' '.join((單數(x) for x in str(w).split()))
    except Exception:
        return str(w)

def _讀不進(line):
    p = J.parse([line])
    return not p or p[0].get('概念') == '未讀'

def _形(t):
    if not isinstance(t, 呼) or len(t) not in (3, 4):
        return None
    if _是值(t[0]) or _是值(t[1]) or (not _是值(t[2])):
        return None
    if len(t) == 4 and _是值(t[3]):
        return None
    return (t[0], t[1], t[2], t[3] if len(t) == 4 else None)

def _標(f3, 名, 保留=False):
    if f3 is None or (保留 and str(f3).strip() in ('-', '', '—')):
        return 名
    return f3

def _換(t, 動詞們, 保留=False):
    if not isinstance(t, 呼):
        return t
    if t.名 in 動詞們 and (f := _形(t)) and (str(f[2]).strip() in _問):
        return 呼('have', [f[0], f[1], '?', _標(f[3], t.名, 保留)])
    return 呼(t.名, [_換(a, 動詞們, 保留) for a in t])

def _率(t):
    if not (isinstance(t, 呼) and t.名 == 'rate' and (len(t) == 4)):
        return t
    v, u = (t[2], t[3])
    n = None
    if isinstance(u, 呼) and u.名 == 'per' and (len(u) == 2) and (not isinstance(u[1], 呼)):
        n, u = (str(u[1]).strip(), u[0])
    elif isinstance(u, str) and (m := re.fullmatch('\\s*(\\d+(?:\\.\\d+)?)\\s+([a-z][a-z ]*)', u)):
        n, u = (m.group(1), m.group(2))
    if n is None:
        return t
    try:
        if isinstance(v, str) and (not isinstance(v, 呼)) and re.fullmatch('-?\\d+(\\.\\d+)?(/\\d+)?', v.strip()):
            q = F(v.strip()) / F(n)
            v = str(q.numerator) if q.denominator == 1 else f'{q.numerator}/{q.denominator}'
        else:
            v = 呼('div', [v, n])
    except (ValueError, ZeroDivisionError):
        return t
    return 呼('rate', [t[0], t[1], v, u])
from 分層 import 量綱鏈 as _L
錢單位 = _L.錢名 - {'cash'}

def _補單位(t):
    if not isinstance(t, 呼):
        return None
    值 = lambda x: _是值(x) or isinstance(x, 呼) or str(x).strip() in _問
    if t.名 == 'price' and len(t) in (3, 4) and isinstance(t[1], str) and (not isinstance(t[1], 呼)) and (str(t[1]).strip().lower() in 錢單位) and 值(t[2]):
        return 呼('price', [t[0], t[2]])
    if t.名 == 'rate' and len(t) == 5 and 值(t[2]) and (not _是值(t[3])) and (not isinstance(t[3], 呼)):
        return 呼('rate', [t[0], t[1], t[2], t[3]])
    return None

def _比(t):
    if isinstance(t, 呼) and t.名 in ('more', 'fewer', 'less', 'difference', 'diff') and (len(t) in (4, 5)) and (not _是值(t[2])) and (not isinstance(t[2], 呼)) and (str(t[3]).strip() in _問):
        return 呼('have', ['-', t[2], '?', t[4] if len(t) == 5 else '-'])
    return t

def _補遍(t):
    if not isinstance(t, 呼):
        return t
    n = 呼(t.名, [_補遍(a) for a in t])
    return _補單位(n) or n

def _名們(樹們):
    s = set()

    def 走(t):
        if isinstance(t, 呼):
            if t.名 in ('have', 'rate') and len(t) >= 2:
                for i in (0, 1, 3) if t.名 == 'rate' else (0, 1):
                    if i < len(t) and (not _是值(t[i])) and isinstance(t[i], str):
                        s.add(str(t[i]).strip())
            for a in t:
                走(a)
    for t in 樹們:
        走(t)
    return s

def _對齊表(名們):
    表 = {}
    for x in 名們:
        候 = set()
        m = re.match('^(.+?) of .+$', x)
        if m and m.group(1) in 名們:
            候.add(m.group(1))
        for y in 名們:
            if y != x and _單(y) == _單(x) and (len(y) < len(x)):
                候.add(y)
        if len(候) == 1:
            表[x] = 候.pop()
    return 表

def _改名(t, 表):
    if isinstance(t, 呼):
        if t.名 in ('have', 'rate', 'ask'):
            return 呼(t.名, [表.get(str(a).strip(), a) if isinstance(a, str) and (not isinstance(a, 呼)) else _改名(a, 表) for a in t])
        return 呼(t.名, [_改名(a, 表) for a in t])
    return t

def 不可信(parsed, 值):
    try:
        v = F(str(值))
    except (ValueError, ZeroDivisionError):
        return '答案不是數'
    if v <= 0:
        return '答案不是正數'
    給 = set()
    for p in parsed:
        if p.get('概念') == '問題':
            continue
        for a in p.get('參數', []):
            if isinstance(a, str) and re.fullmatch('-?\\d+(\\.\\d+)?(/\\d+)?', a.strip()):
                給.add(F(a.strip()))
    if v in 給:
        return '答案就是題目給的一個數（所求多半讀成了已知那一格）'
    return None

def 正規(lines, 保留動詞名=False):
    保 = 保留動詞名
    記 = []
    拆 = []
    for l in lines:
        raw = l.strip()
        k = J._body_end(raw)
        t = _切(raw[:k])
        if isinstance(t, 呼) and t.名 != '參考算法' and ((n := _補遍(t)) is not t) and (_印(n) != _印(t)):
            記.append(f'補單位 {t.名}')
            l = _印(n) + raw[k:]
            t = n
        拆.append((t, raw[k:], l))
    動詞們 = set()
    for t, tail, l in 拆:
        if isinstance(t, 呼) and t.名 not in ('ask', '參考算法') and _形(t) and _讀不進(l):
            動詞們.add(t.名)
        if isinstance(t, 呼) and t.名 == 'ask' and (len(t) == 1) and isinstance(t[0], 呼) and _形(t[0]) and (str(t[0][2]).strip() in _問) and (t[0].名 not in J.ZH or _讀不進(l)):
            動詞們.add(t[0].名)
    動詞們 -= {'have', 'rate'} | 關係
    動詞們 = {v for v in 動詞們 if not v.startswith(tuple((f'{w}_' for w in 關係)))}
    out = []
    for t, tail, l in 拆:
        if not isinstance(t, 呼):
            out.append(l)
            continue
        if t.名 == 'ask':
            n = 呼('ask', [_比(a) for a in t])
            n = 呼('ask', [_換(a, 動詞們, 保) for a in n])
            n = 呼('ask', [_率(a) for a in n])
            out.append(_印(n) + tail)
            if _印(n) != _印(t):
                記.append('所求動詞→have')
            continue
        if t.名 in 動詞們 and (f := _形(t)):
            if str(f[2]).strip() in _問:
                記.append(f'宣告拿掉 {t.名}')
                continue
            n = 呼('have', [f[0], f[1], _換(f[2], 動詞們, 保), _標(f[3], t.名, 保)])
            記.append(f'事實動詞→have {t.名}')
            out.append(_印(n) + tail)
            continue
        n = _率(呼(t.名, [_換(a, 動詞們, 保) for a in t]))
        if _印(n) != _印(t):
            記.append('引用或率改寫')
            out.append(_印(n) + tail)
        else:
            out.append(l)
    樹們 = [_切(o.strip()[:J._body_end(o.strip())]) for o in out]
    表 = _對齊表(_名們(樹們))
    if 表:
        記.append(f'名稱對齊 {表}')
        新 = []
        for o, t in zip(out, 樹們):
            raw = o.strip()
            k = J._body_end(raw)
            新.append(_印(_改名(t, 表)) + raw[k:] if isinstance(t, 呼) else o)
        out = 新
    return (out, 記)
