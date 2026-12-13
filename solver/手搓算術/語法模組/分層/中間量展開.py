# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 分層 import 兩層組式 as Z
呼, _切, _印 = (Z.呼, Z._切, Z._印)
上限 = 8
_運算 = {'add', 'sub', 'mul', 'div'}
import sys as _sys
合計句開 = '--不要A3三十合計句' not in _sys.argv
_略 = {'ask', '參考算法'}
所求交開 = '--不要S十二所求交' not in _sys.argv
最近說數 = {}

def 紀名(kk):
    return '/'.join((x for x in kk if x))

class 拒(Exception):
    pass

def _標(t):
    return str(t[3]).strip().lower() if len(t) > 3 and (not isinstance(t[3], 呼)) else ''

def _鍵(t):
    return (t.名, Z.單數(t[0]), Z.單數(t[1]), _標(t))

def _是引用(x):
    return isinstance(x, 呼) and x.名 not in _運算 and (len(x) >= 3) and (str(x[2]).strip() in ('?', '？')) and (not isinstance(x[0], 呼)) and (not isinstance(x[1], 呼))
_分 = Z._分

def _字頭同族(a, b):
    a, b = (Z.單數(a), Z.單數(b))
    return a == b or a.endswith(' ' + b) or b.endswith(' ' + a) or (a.split()[-1:] == b.split()[-1:] and bool(a.split()))

def 展開(lines):
    try:
        import 說式
        說開 = 說式.開
        from 說式 import 數 as _N
    except ImportError:
        說開 = False

    def 數值(a, 行):
        return _N.數值(_N.句字(str(a).strip(), 行)) if 說開 and 行 else Z.數值(a)
    if 說開:
        _N.推出新卡(lines)
    行們 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
        except Exception:
            行們.append((raw, None, ''))
            continue
        t = _切(raw[:k])
        行們.append((raw, t if isinstance(t, 呼) else None, raw[k:]))
    最近說數.clear()
    定義 = {}
    for i, (_, t, _) in enumerate(行們):
        if t is None or t.名 in _略 or len(t) < 3 or isinstance(t[0], 呼) or isinstance(t[1], 呼):
            continue
        a = t[2]
        if isinstance(a, 呼) or Z.是數(a):
            定義.setdefault(_鍵(t), []).append((i, a))
    寬 = {}
    for kk, v in 定義.items():
        寬.setdefault(kk[1:], []).append(kk)
    合計句 = {}
    if 合計句開:
        for i, (_, t, 尾) in enumerate(行們):
            if t is not None and t.名 == 'add' and 尾.strip():
                合計句.setdefault(尾.strip(), set()).update((_鍵(x) for x in t if _是引用(x)))
    值快取, 用到, 深快取 = ({}, {}, {})

    def 找(r):
        kk = _鍵(r)
        if kk in 定義:
            return kk
        c = 寬.get(kk[1:], [])
        return c[0] if len(c) == 1 else None

    def 求鍵(kk, 棧):
        if kk in 值快取:
            return 值快取[kk]
        if kk in 棧:
            raise 拒(f"中間量展開：循環引用（{'/'.join(kk)}）")
        if len(棧) >= 上限:
            raise 拒(f'中間量展開：超過 {上限} 層')
        值們 = set()
        for i, a in 定義[kk]:
            if 合計句開 and (not isinstance(a, 呼)) and (kk in 合計句.get(行們[i][2].strip(), ())):
                raise 拒(f"中間量展開：{'/'.join(kk)} 的數跟 add 合計行出自同一句（數是合計，不是這一項）")
            v = 求式(a, 棧 + [kk], 行們[i][0])
            if v is None:
                return None
            值們.add(v)
        if len(值們) > 1:
            raise 拒(f"中間量展開：{'/'.join(kk)} 有兩個定義，值不同（{', '.join((_分(v) for v in 值們))}）")
        v = 值們.pop()
        是式 = any((isinstance(a, 呼) for _, a in 定義[kk]))
        深快取[kk] = 1 + max([深快取.get(u, 0) for u in 用到.get(kk, ())] or [0]) if 是式 else 0
        if 深快取[kk] > 上限:
            raise 拒(f'中間量展開：超過 {上限} 層')
        值快取[kk] = v
        return v

    def 單位(x):
        if _是引用(x):
            return Z.單數(x[1])
        return None

    def 求式(a, 棧, 行=''):
        if not isinstance(a, 呼):
            if Z.是數(a):
                return 數值(a, 行)
            return None
        if _是引用(a):
            kk = 找(a)
            if kk is None:
                return None
            v = 求鍵(kk, 棧)
            if v is not None and 棧:
                用到.setdefault(棧[-1], set()).add(kk)
            return v
        if a.名 not in _運算 or not len(a):
            return None
        if a.名 in ('add', 'sub'):
            us = {u for u in (單位(x) for x in a) if u}
            if len(us) > 1 and (not all((_字頭同族(p, q) for p in us for q in us))):
                raise 拒(f"中間量展開：加減兩邊單位不通（{'、'.join(sorted(us))}）")
        vs = [求式(x, 棧, 行) for x in a]
        if any((v is None for v in vs)):
            return None
        if a.名 == 'add':
            return sum(vs, F(0))
        if a.名 == 'mul':
            r = F(1)
            for v in vs:
                r *= v
            return r
        if a.名 == 'sub':
            r = vs[0]
            for v in vs[1:]:
                r -= v
            return r
        r = vs[0]
        for v in vs[1:]:
            if v == 0:
                raise 拒('中間量展開：除以 0')
            r /= v
        return r
    新, 紀錄 = ([], [])
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None or t.名 in _略 or len(t) < 3 or (not isinstance(t[2], 呼)) or isinstance(t[0], 呼) or isinstance(t[1], 呼):
            新.append(raw)
            continue
        kk = _鍵(t)
        v = 求鍵(kk, [])
        if v is None:
            新.append(raw)
            continue
        if t[2].名 in ('add', 'sub'):
            us = {u for u in (單位(x) for x in t[2]) if u}
            if us and (not all((_字頭同族(u, t[1]) for u in us))):
                raise 拒(f"中間量展開：{Z.單數(t[1])} 和引用的 {'、'.join(sorted(us))} 單位不通")
        t2 = 呼(t.名, list(t))
        t2[2] = _分(v)
        if 說開 and 所求交開:
            最近說數[紀名(kk)] = v
        if 說開:
            _N.登記推出(_印(t2), _分(v), v)
        新.append(_印(t2) + 尾)
        紀錄.append({'名': '/'.join((x for x in kk if x)), '鍵': list(kk), '值': _分(v), '式': _印(t[2]), '用到': ['/'.join((x for x in u if x)) for u in sorted(用到.get(kk, set()))]})
    return (新, 紀錄)

def 所求是具名量(lines, 紀錄):
    鍵們 = {tuple(r['鍵']): r for r in 紀錄}
    名們 = {r['名']: r for r in 紀錄}
    事實, 本 = ([], None)
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
        except Exception:
            continue
        t = _切(raw[:k])
        if not isinstance(t, 呼):
            continue
        if t.名 == 'ask' and len(t) == 1 and _是引用(t[0]):
            本 = 鍵們.get(_鍵(t[0]))
        elif t.名 not in _略 and '常識' not in raw[k:] and (len(t) >= 3) and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼)) and (isinstance(t[2], 呼) or Z.是數(t[2])):
            事實.append('/'.join((x for x in _鍵(t) if x)))
    if 本 is None:
        return None
    用, 待 = (set(), [本['名']])
    while 待:
        n = 待.pop()
        if n in 用:
            continue
        用.add(n)
        待 += 名們.get(n, {}).get('用到', [])
    if any((n not in 用 for n in 事實)):
        return dict(本, 未用=[n for n in 事實 if n not in 用])
    return 本

def 所求答(本, 記, lines=None):
    r = {'status': 'ok', 'value': 本['值'], '式': 本['式'], '展開': 記, '展開後積木': '所求就是具名量'}
    v = 最近說數.get(本['名'])
    if v is None:
        return r
    from 說式 import 數 as _N
    return _N.交(r, lines, v, 格式=_分)

def 有中間量(lines):
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
        except Exception:
            continue
        t = _切(raw[:k])
        if isinstance(t, 呼) and t.名 not in _略 and (len(t) >= 3) and isinstance(t[2], 呼):
            return True
    return False
