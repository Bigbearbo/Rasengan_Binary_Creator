# -*- coding: utf-8 -*-
import re
import sys as _sys
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
from 說式 import 數 as _說數
螺旋宣告 = {'名': '分級獎金', '檔': '分層\\分級獎金.py', '階': 4, '吃': ['擁有', '單價', '子集', '式加', '式減', '式乘'], '禁': ['移轉', '增加', '減少', '賣出', '方程'], '寫': ['交卷'], '來源洞': ['train-638'], '前綴': '買賣·利潤·分級獎金', '開關': '--不要A3分級獎金', '算': ['份量算.積', '份量算.合計', '份量算.差', {'式': 'Σ n_G × v_G − N × c'}], '守': ['一筆購買 have(買方, I, N)＋price(I, c, each)', '≥1 筆 subset 鏈從 I 出發', '各級張數和＝第一層子集張數', '張數是整數', '有數的事實行全部用到', '問句 profit／net'], '入口': '利潤.答 尾（分批利潤 之後）', '註': 'A3 第二十一任；前瞻封存洞（a4b4d40f）；暫解＝利潤 的子集；小積木，四則交 份量算'}
開 = '--不要A3分級獎金' not in _sys.argv
_利字 = re.compile('\\b(profit|profits|net)\\b', re.I)
_錢 = {'usd', 'dollar', '$', 'money'}

def 答(lines):
    if not 開:
        return {'status': '拒', 'reason': '分級獎金：開關關'}
    try:
        return _答(lines) or {'status': '拒', 'reason': '分級獎金：不適用'}
    except (ZeroDivisionError, ValueError, KeyError, TypeError):
        return {'status': '拒', 'reason': '分級獎金：不適用'}

def _中心(s):
    w = EQ._格(s).split()
    return w[-1] if w else ''

def _讀(lines):
    行 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            return None
        if isinstance(t, EQ.呼):
            t = _說數.標行(t, raw)
            行.append((t, raw[k:]))
    return 行

def _算(x, 已知):
    if not isinstance(x, EQ.呼):
        return _說數.數值(x) if Z.是數(x) else None
    位 = EQ._引用位(x)
    if 位 is not None:
        return 已知.get(EQ._鍵(x, 位))
    if x.名 not in ('add', 'sub', 'mul', 'div') or not len(x):
        return None
    vs = [_算(a, 已知) for a in x]
    if any((v is None for v in vs)):
        return None
    r = vs[0]
    for v in vs[1:]:
        r = r + v if x.名 == 'add' else r - v if x.名 == 'sub' else r * v if x.名 == 'mul' else r / v if v else None
        if r is None:
            return None
    return r

def _答(lines):
    行 = _讀(lines)
    if not 行:
        return None
    asks = [(t, 尾) for t, 尾 in 行 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    m = re.search('"([^"]*)"', Q尾)
    if not m or not _利字.search(m.group(1)):
        return None
    if not isinstance(Q, EQ.呼) or Q.名 != 'have' or len(Q) < 3 or (EQ._引用位(Q) != 2) or (EQ._格(Q[1]) not in _錢):
        return None
    事實, 式行 = ([], [])
    已知 = {}
    for t, 尾 in 行:
        if t.名 in ('ask', '參考算法') or '常識' in 尾:
            continue
        if t.名 == 'equation':
            return None
        fp = EQ._事實位(t)
        if fp is not None:
            事實.append((t, fp))
            已知[EQ._鍵(t, fp)] = _說數.數值(t[fp])
            continue
        sp = EQ._式子行位(t)
        if sp is not None:
            式行.append((t, sp))
        elif any((isinstance(a, EQ.呼) for a in t)):
            return None
    for t, sp in 式行:
        v = _算(t[sp], 已知)
        if v is None:
            return None
        事實.append((t, sp))
        已知[EQ._鍵(t, sp)] = v
    值 = {id(t): 已知[EQ._鍵(t, fp)] for t, fp in 事實}
    價 = [(t, fp) for t, fp in 事實 if t.名 == 'price' and len(t) == 3 and (fp == 1)]
    子 = [(t, fp) for t, fp in 事實 if t.名 == 'subset' and len(t) == 3 and (fp == 2)]
    有 = [(t, fp) for t, fp in 事實 if t.名 == 'have' and len(t) >= 3 and (fp == 2)]
    if not 子 or len(價) + len(子) + len(有) != len(事實):
        return None
    購 = [(h, p) for h, _ in 有 for p, _ in 價 if EQ._格(p[0]) == EQ._格(h[1]) and EQ._格(p[2]) == 'each']
    if len(購) != 1:
        return None
    h購, p購 = 購[0]
    I, N, c = (EQ._格(h購[1]), 值[id(h購)], 值[id(p購)])
    用 = {id(h購), id(p購)}
    數 = {I: N}
    待 = list(子)
    while 待:
        進 = False
        for t, fp in list(待):
            X, Y = (EQ._格(t[0]), EQ._格(t[1]))
            根 = next((k for k in 數 if k == X or _中心(k) == _中心(X)), None)
            if 根 is not None and Y not in 數:
                數[Y] = 數[根] * 值[id(t)]
                用.add(id(t))
                待.remove((t, fp))
                進 = True
        if not 進:
            break
    if 待:
        return None
    第一層 = [EQ._格(t[1]) for t, _ in 子 if _中心(EQ._格(t[0])) == _中心(I)]
    if len(第一層) != 1:
        return None
    中 = 第一層[0]
    級 = []
    for p, _ in 價:
        if id(p) in 用:
            continue
        G = EQ._格(p[0])
        if EQ._格(p[2]) not in ('each', 'average', 'ticket', 'per ticket'):
            return None
        n = None
        hs = [h for h, _ in 有 if EQ._格(h[0]) == G and id(h) not in 用]
        if len(hs) == 1:
            n = 值[id(hs[0])]
            用.add(id(hs[0]))
        else:
            for t, _ in 子:
                P, C = (EQ._格(t[0]), EQ._格(t[1]))
                if G in (C, f'{P} {C}', f'{C} {P}') and C in 數:
                    n = 數[C]
                    break
        if n is None:
            return None
        用.add(id(p))
        級.append((G, n, 值[id(p)]))
    if len(級) < 2 or any((id(t) not in 用 for t, _ in 事實)):
        return None
    if any((F(n).denominator != 1 or n < 0 for _, n, _ in 級)) or F(數[中]).denominator != 1:
        return None
    if sum((n for _, n, _ in 級), F(0)) != 數[中]:
        return {'status': '拒', 'reason': f'分級獎金：各級張數和 ≠ {中} 張數 {EQ._分(數[中])}'}
    收們 = [份量.積([n, v]) for _, n, v in 級]
    收, _ = 份量.合計([v for v, _ in 收們])
    支, 支式 = 份量.積([N, c])
    淨, _ = 份量.差(收, 支)
    式 = f"sub(add({', '.join((s for _, s in 收們))}), {支式})"
    return 份量.成((淨, 式), 分級獎金=f'{len(級)} 級 × 獎金 − {EQ._分(N)} {I} × {EQ._分(c)}')
