# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 問句合計 as QS
from 分層.部分 import 其餘比
from 說式 import 數 as _說數
呼 = Z.呼
鏈名 = {'subset', 'percent'}
事件 = QS.事件名 | {'donate', 'throw', 'plant', 'sell', 'buy', 'order', 'make', 'bake', 'leave', 'join', 'arrive'}
_禁字 = re.compile("\\b(rest|remaining|remain|other|others|left|more|fewer|less|percent|percentage|fraction|not|n't|neither|nor|without|except|each|per|average|ratio|difference|total|altogether|combined|in all)\\b|%")
_停字 = {'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'and', 'or', 'who', 'that', 'are', 'is', 'were', 'was', 'do', 'does', 'did', 'have', 'has', 'how', 'many', 'much', 'there', 'both', 'with', 'for', 'by', 'be'}

class 拒(Exception):
    pass
import sys as _sys
問句補所求 = '--不要A3比例鏈問句所求' not in _sys.argv
率總數 = '--不要A3比例鏈率總數' not in _sys.argv
空其餘拒 = '--不要A3鏈空其餘' not in _sys.argv
_每字 = {'each', 'every', 'per', 'a', 'an', 'one'}

def _問句補(lines):
    from 分層 import 拆所求 as _S
    新, 補了 = ([], False)
    for l in lines:
        m = re.match('\\s*ask\\((.*)\\)\\s*\\.?\\s*(\\".*|#.*)?$', str(l))
        if m and m.group(2):
            n = _S.問名詞(QS._句(m.group(2)))
            if not n:
                return None
            新.append(f'ask(have(所求, {n}, ?, -)). {m.group(2)}')
            補了 = True
        else:
            新.append(l)
    return 新 if 補了 else None

def 答(lines):
    try:
        return _答(list(lines))
    except 拒 as e:
        第一 = str(e)
    if 問句補所求 and 第一.startswith('比例鏈：所求不是'):
        新 = _問句補([str(l) for l in lines])
        if 新:
            try:
                r = _答(新)
                r['依據'] = '所求由問句補（How many 名詞）；' + r.get('依據', '')
                return r
            except 拒 as e2:
                第一 += f"｜問句補所求後：{str(e2).replace('比例鏈：', '')}"
    return {'status': '拒', 'reason': 第一}

def _單(w):
    return Z.單數(str(w).strip().lower().replace('-', ' '))

def _字(w):
    return {x for x in _單(re.sub("[^a-z0-9' -]", ' ', str(w).lower())).split() if x not in _停字}

def _問段(句):
    s = re.sub('\\bif [^,?]*,', ' ', 句)
    m = list(re.finditer('\\b(how|what|which|find|calculate)\\b', s))
    return s[m[-1].start():] if m else s

def _族(a, b):
    A, B = (_字(a), _字(b))
    return bool(A) and bool(B) and (A <= B or B <= A)
_字面運 = {'add': lambda xs: sum(xs, F(0)), 'mul': lambda xs: __import__('math').prod(xs), 'sub': lambda xs: xs[0] - sum(xs[1:], F(0)), 'div': lambda xs: xs[0] / xs[1] if len(xs) == 2 and xs[1] else None}

def _字面算(a):
    if Z.是數(a):
        return _說數.數值(a)
    if not isinstance(a, 呼) or a.名 not in _字面運 or len(a) < 2:
        return None
    xs = [_字面算(x) for x in a]
    if any((x is None for x in xs)):
        return None
    return _字面運[a.名](xs)
_非字 = re.compile('\\bnon[- ]?(?=[a-z])')

def _比(v):
    s = str(v).strip().replace('%', '')
    if '/' in s:
        a, b = s.split('/', 1)
        return F(a) / F(b)
    return F(s)

def _率總數(T, R, 尾, 原, 總值):

    def 不合(why):
        return 拒(f'比例鏈：有數的行不是總數也不是比例（{Z._印(R)[:40]}；率總數：{why}）')
    if R.名 != 'rate' or len(R) < 4 or any((isinstance(a, 呼) for a in R)) or (not Z.是數(R[2])):
        raise 不合('不是 rate(C, X, r, D)')
    C, X, D = (_單(R[0]), _單(R[1]), _單(R[3]))
    if not (_族(C, T[1]) and _字(C) == _字(T[1])):
        raise 不合(f'rate 的主（{C}）不是總數那一行數的東西（{_單(T[1])}）')
    if D not in _每字:
        別處 = [t for t, _ in 原 if t is not R and t.名 not in ('ask', '參考算法') and (D in {_單(a) for a in t if not isinstance(a, 呼)})]
        if 別處 or not re.search(f'\\b(each|every)\\s+{re.escape(C)}', QS._句(尾).lower()):
            raise 不合(f'分母 {D} 不是「每個 {C} 一份」')
    v = _說數.數值(T[2]) * _說數.數值(R[2])
    新 = 呼('have', [T[0], R[1], str(v), '-'])
    總值[id(新)] = v
    return 新

def _答(lines):
    原 = _說數.源卡(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('比例鏈：所求不是一個 P(主, 物, ?)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    if Q.名 not in ('have', 'count', 'number') or len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in ('?', '？')):
        raise 拒('比例鏈：所求不是 have(主, 物, ?)')
    句 = ' '.join(QS._句(Q尾).lower().split())
    形 = QS.問句形狀(句)
    補 = 形 == ('否',) or (形 == ('量',) and bool(re.search("n't\\b", _問段(句))))
    if 形 == ('量',) and _非字.search(_問段(句)) and (not re.search("\\bnot\\b|n't\\b", _問段(句))):
        句 = _非字.sub('not ', 句)
        補 = True
    if 補:
        形 = ('否',)
    if 形 not in (('量',), ('合計',)) and (not 補):
        raise 拒(f"比例鏈：問句形狀不是單純的量（{'、'.join(形)}）")
    問 = _問段(句)
    if 補:
        if len(re.findall("\\bnot\\b|n't\\b", 問)) != 1:
            raise 拒('比例鏈：問句的否定不是剛好一個')
        問淨 = re.sub("\\b(?:did|do|does|are|is|were|was|have|has)?\\s*not\\b|\\b\\w+n't\\b", ' ', 問)
        if _禁字.search(問淨) or _禁字.search(re.sub("\\bnot\\b|n't\\b", ' ', 句)):
            raise 拒(f'比例鏈：問句有補集／比例的字（{(_禁字.search(問淨) or _禁字.search(句)).group(0)}）')
    elif _禁字.search(句):
        前提外 = re.sub('\\bif [^,?]*,', ' ', 句)
        前提只比例 = 率總數 and (not _禁字.search(前提外)) and all((m.group(0) in ('%', 'percent') for m in _禁字.finditer(句)))
        if not 前提只比例:
            raise 拒(f'比例鏈：問句有補集／比例的字（{_禁字.search(句).group(0)}）')
    總, 鏈, 其餘, 總值, 尾們 = ([], [], [], {}, {})
    for t, 尾 in 原:
        if t.名 in ('ask', '參考算法'):
            continue
        if t.名 in 事件:
            raise 拒(f'比例鏈：卡上有事件（{Z._印(t)[:40]}）')
        if any((isinstance(a, 呼) for a in t)):
            if t.名 == 'have' and len(t) >= 3 and isinstance(t[2], 呼) and (_字面算(t[2]) is not None) and (not any((isinstance(a, 呼) for i, a in enumerate(t) if i != 2))):
                總值[id(t)] = _字面算(t[2])
                總.append(t)
                continue
            raise 拒(f'比例鏈：卡上有中間量行（{Z._印(t)[:40]}）')
        有數 = any((Z.是數(a) for a in t))
        if QS._常識(尾):
            continue
        if t.名 in 鏈名 and len(t) >= 3:
            v = str(t[2]).strip().lower()
            if v in ('rest', 'remaining', 'the rest', 'others'):
                鏈.append((_單(t[0]), _單(t[1]), 'rest'))
            elif Z.是數(t[2]):
                r = _比(t[2])
                if t.名 == 'percent' or str(t[2]).strip().endswith('%'):
                    r = r / 100
                說r = _說數.數值(t[2])
                if t.名 == 'percent' and (not str(t[2]).strip().endswith('%')):
                    說r = 說r / 100
                if isinstance(說r, _說數.說數) and F(說r) == r:
                    r = 說r
                if not 0 < r < 1:
                    raise 拒(f'比例鏈：比例不在 0～1 之間（{Z._印(t)[:40]}）')
                鏈.append((_單(t[0]), _單(t[1]), r))
            else:
                raise 拒(f'比例鏈：比例讀不懂（{Z._印(t)[:40]}）')
        elif t.名 == 'rest' and len(t) == 2:
            鏈.append((_單(t[0]), _單(t[1]), 'rest'))
        elif t.名 == 'have' and len(t) >= 3 and Z.是數(t[2]):
            總.append(t)
        elif 有數:
            其餘.append(t)
            尾們[id(t)] = 尾
    if 率總數 and len(總) == 1 and (len(其餘) == 1):
        總, 其餘 = ([_率總數(總[0], 其餘[0], 尾們[id(其餘[0])], 原, 總值)], [])
    if 其餘:
        raise 拒(f'比例鏈：有數的行不是總數也不是比例（{Z._印(其餘[0])[:40]}）')
    if len(總) != 1:
        raise 拒(f'比例鏈：總數那一行不是剛好一行（{len(總)}）')
    if len(鏈) < 1:
        raise 拒('比例鏈：卡上沒有 subset 比例')
    T = 總[0]
    N, 物, 主 = (總值[id(T)] if id(T) in 總值 else _說數.數值(T[2]), _單(T[1]), _單(T[0]))
    群們 = {}
    for g, f, r in 鏈:
        群們.setdefault(g, []).append((f, r))
    比 = {}
    for g, fs in 群們.items():
        if len({f for f, _ in fs}) != len(fs):
            raise 拒(f'比例鏈：{g} 同一個特徵寫了兩次')
        已 = sum((r for _, r in fs if r != 'rest'), F(0))
        rest們 = [f for f, r in fs if r == 'rest']
        if len(rest們) > 1 or (已 >= 1 and rest們) or (空其餘拒 and rest們 and (已 == 0)):
            raise 拒(f'比例鏈：{g} 的其餘算不出來')
        for f, r in fs:
            比[g, f] = 其餘比(已) if r == 'rest' else r
    特徵們 = [(g, f) for g, f, _ in 鏈]
    父 = {}
    根 = []
    for g in 群們:
        上 = [(pg, pf) for pg, pf in 特徵們 if pg != g and _字(pf) and (_字(pf) <= _字(g))]
        if len(上) > 1:
            raise 拒(f'比例鏈：{g} 接得到兩個上層特徵')
        if 上:
            父[g] = 上[0]
        elif _族(g, 物) or _族(g, 主):
            根.append(g)
        else:
            raise 拒(f'比例鏈：{g} 接不到總數，也接不到上一層')
    if len(根) != 1:
        raise 拒(f'比例鏈：根群不是剛好一個（{len(根)}）')
    所物, 所主 = (_單(Q[1]), _單(Q[0]))
    直 = [(g, f) for g, f in 特徵們 if _單(f) == 所物 or _單(f) == 所主]
    if 率總數 and (not 直) and (not 補) and (not (_族(所物, 物) or _族(所物, 根[0]))):
        直 = [(g, f) for g, f in 特徵們 if ' ' not in _單(f) and len(_單(f)) >= 4 and (' ' not in 所物) and 所物.startswith(_單(f)) and (所物 != _單(f))]
    if 補:
        if len(群們) != 1:
            raise 拒('比例鏈：補集只收一層的 subset')
        根字 = _字(根[0]) | _字(物) | _字(主)
        句字 = _字(問淨)
        中 = [(g, f) for g, f in 特徵們 if _字(f) - 根字 & 句字]
        if len(中) != 1:
            raise 拒(f'比例鏈：問句否定的特徵不是剛好一個（{len(中)}）')
        g, f = 中[0]
        if 比[g, f] == 'rest' or not 0 < 比[g, f] < 1:
            raise 拒('比例鏈：補集的比例讀不懂')
        v = (N if isinstance(N, F) else F(N)) * 其餘比(比[g, f])
        if v <= 0 or v.denominator != 1:
            raise 拒('比例鏈：數出來的個數不是正整數')
        if len(特徵們) != 1 and any((r != 'rest' for (g2, f2), r in 比.items() if (g2, f2) != (g, f))):
            raise 拒('比例鏈：同一群還有別的特徵比例，補集不唯一')
        return _說數.交({'status': 'ok', 'value': str(v.numerator), '積木': '比例鏈', '式': f'{N} × (1 − {比[g, f]})', '依據': f'總數 {Z._印(T)[:40]}；問句問不是 {f} 的（{問[:60]}）'}, list(lines), v)
    if 直:
        if len(直) != 1:
            raise 拒('比例鏈：所求的物對到兩個特徵')
        目標 = 直[0]
    else:
        if not (_族(所物, 物) or _族(所物, 根[0])):
            raise 拒(f'比例鏈：所求的物（{所物}）不是總數的物，也不是某個特徵')
        當父 = set(父.values())
        末端 = [(g, f) for g, f in 特徵們 if (g, f) not in 當父]
        句字 = _字(_問段(句))
        根字 = _字(根[0]) | _字(物) | _字(主)
        中 = [(g, f) for g, f in 末端 if _字(f) - 根字 and _字(f) - 根字 <= 句字]
        if len(中) != 1:
            raise 拒(f'比例鏈：問句點名的末端特徵不是剛好一個（{len(中)}）')
        目標 = 中[0]
    v, 路, 走 = (N if isinstance(N, F) else F(N), [], 目標)
    for _ in range(10):
        g, f = 走
        v *= 比[g, f]
        路.append(f'{f}⊂{g} ×{比[g, f]}')
        if g in 父:
            走 = 父[g]
        else:
            break
    else:
        raise 拒('比例鏈：鏈太長或成圈')
    if g != 根[0]:
        raise 拒('比例鏈：走不回根群')
    if v <= 0:
        raise 拒('比例鏈：答案不是正數')
    if v.denominator != 1:
        raise 拒('比例鏈：數出來的個數不是整數')
    return _說數.交({'status': 'ok', 'value': str(v.numerator), '積木': '比例鏈', '式': f"{(Z._分(N) if hasattr(Z, '_分') else N)} × " + ' × '.join(reversed(路)), '依據': f'總數 {Z._印(T)[:40]}；沿 subset 走到 {目標[1]}（問句：{句[:60]}）'}, list(lines), v)
