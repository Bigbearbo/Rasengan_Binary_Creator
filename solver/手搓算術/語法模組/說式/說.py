# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 說式 import 式 as S
常數表 = {'百分比': F(100), '一': F(1)}
常識表 = {'秒每分': (F(60), ('minute', 'second'), '時間定義（SI）'), '分每時': (F(60), ('hour', 'minute'), '時間定義（SI）'), '時每日': (F(24), ('day', 'hour'), '時間定義'), '日每週': (F(7), ('week', 'day'), '曆法'), '月每年': (F(12), ('year', 'month'), '曆法'), '週每年': (F(52), ('year', 'week'), '曆法（常識取整，常識工具同值）'), '日每年': (F(365), ('year', 'day'), '曆法（平年）'), '吋每呎': (F(12), ('foot', 'inch'), '英制長度定義'), '呎每碼': (F(3), ('yard', 'foot'), '英制長度定義'), '吋每碼': (F(36), ('yard', 'inch'), '英制長度定義'), '呎每哩': (F(5280), ('mile', 'foot'), '英制長度定義'), '盎司每磅': (F(16), ('pound', 'ounce'), '常衡制定義'), '磅每噸': (F(2000), ('ton', 'pound'), '美制短噸定義'), '夸脫每加侖': (F(4), ('gallon', 'quart'), '美制容量定義'), '品脫每夸脫': (F(2), ('quart', 'pint'), '美制容量定義'), '杯每品脫': (F(2), ('pint', 'cup'), '美制容量定義'), '盎司每杯': (F(8), ('cup', 'ounce'), '美制液量定義'), '公分每公尺': (F(100), ('meter', 'centimeter'), 'SI 字首 centi'), '公尺每公里': (F(1000), ('kilometer', 'meter'), 'SI 字首 kilo'), '公克每公斤': (F(1000), ('kilogram', 'gram'), 'SI 字首 kilo'), '毫升每公升': (F(1000), ('liter', 'milliliter'), 'SI 字首 milli'), '分每元': (F(100), ('dollar', 'cent'), '美元幣制'), '個每打': (F(12), ('dozen', 'item'), '數詞 dozen'), '個每對': (F(2), ('pair', 'item'), '數詞 pair')}
常數表.update({k: v for k, (v, _, _) in 常識表.items()})
_換算索引 = {u: k for k, (_, u, _) in 常識表.items()}
_單位別名 = {'minutes': 'minute', 'min': 'minute', 'mins': 'minute', 'seconds': 'second', 'sec': 'second', 'secs': 'second', 'hours': 'hour', 'hr': 'hour', 'hrs': 'hour', 'days': 'day', 'weeks': 'week', 'months': 'month', 'years': 'year', 'feet': 'foot', 'ft': 'foot', 'inches': 'inch', 'yards': 'yard', 'yd': 'yard', 'miles': 'mile', 'pounds': 'pound', 'lb': 'pound', 'lbs': 'pound', 'ounces': 'ounce', 'oz': 'ounce', 'tons': 'ton', 'gallons': 'gallon', 'quarts': 'quart', 'pints': 'pint', 'cups': 'cup', 'meters': 'meter', 'centimeters': 'centimeter', 'cm': 'centimeter', 'kilometers': 'kilometer', 'km': 'kilometer', 'kilograms': 'kilogram', 'kg': 'kilogram', 'grams': 'gram', 'liters': 'liter', 'milliliters': 'milliliter', 'ml': 'milliliter', 'dollars': 'dollar', 'cents': 'cent', 'dozens': 'dozen', 'pairs': 'pair'}

def 換算因(大, 小, 值):
    n = lambda u: _單位別名.get(str(u).strip().lower(), str(u).strip().lower()) if u is not None else 'item'
    k = _換算索引.get((n(大), n(小)))
    return k if k is not None and 常識表[k][0] == F(值) else None

class 說拒(Exception):
    pass

def 格(述詞, *鍵):
    return ('格', str(述詞), tuple((str(k) for k in 鍵)))

def 常(值, 因):
    return ('常', F(值), str(因))

def 加(*xs):
    return ('加',) + tuple(xs) if len(xs) > 1 else xs[0]

def 減(*xs):
    return ('減',) + tuple(xs)

def 乘(*xs):
    return ('乘',) + tuple(xs) if len(xs) > 1 else xs[0]

def 除(a, b):
    return ('除', a, b)

def 四捨五入(x):
    return ('四捨五入', x)

def 說字(n):
    名 = {'加': 'add', '減': 'sub', '乘': 'mul', '除': 'div', '負': 'neg', '四捨五入': 'round', '捨去': 'floor', '進位': 'ceil'}
    if n[0] == '格':
        return f"格({', '.join((n[1],) + n[2])})"
    if n[0] == '常':
        return f"常({S.出處葉字(('數', n[1], None))}, {n[2]})"
    if n[0] == '數名':
        return f"數名({n[1]}{''.join((f'.{j}' for j in n[2]))})"
    if n[0] == '數':
        return S.出處葉字(n)
    if n[0] == '位':
        return f"位({n[1]}{''.join((f'.{j}' for j in n[2]))})"
    if n[0] == '源':
        return f'源({n[2]} @ {n[1][:40]})'
    return f'{名.get(n[0], n[0])}(' + ', '.join((說字(x) for x in n[1:])) + ')'

def _位(行們, 原序, 路徑):
    from 分層 import 兩層組式 as Z
    if not 0 <= 原序 < len(行們):
        raise 說拒(f'(缺 位 {原序})')
    t = 行們[原序][0]
    名 = t.名
    for j in 路徑:
        if not hasattr(t, '名') or not 0 <= j < len(t):
            raise 說拒(f'(缺 位 {原序}.{j})')
        t = t[j]
    if not hasattr(t, '名') and (m := _小數分數.fullmatch(str(t).strip())):
        return (F(m.group(1)) / F(m.group(2)), {'行': 原序 + 1, '格': f"{名}[{'.'.join(map(str, 路徑))}]"})
    if hasattr(t, '名') or not Z.是數(t):
        raise 說拒(f'(疑 出處 位 {原序} 不是數)')
    return (Z.數值(t), {'行': 原序 + 1, '格': f"{名}[{'.'.join(map(str, 路徑))}]"})

def _數名(行們, 原序, 路徑):
    from 分層 import 兩層組式 as Z
    if not 0 <= 原序 < len(行們):
        raise 說拒(f'(缺 位 {原序})')
    t = 行們[原序][0]
    名 = t.名
    for j in 路徑:
        if not hasattr(t, '名') or not 0 <= j < len(t):
            raise 說拒(f'(缺 位 {原序}.{j})')
        t = t[j]
    if not hasattr(t, '名') or t.名 != 'count' or len(t) < 1 or any((hasattr(x, '名') or Z.是數(x) for x in t)):
        raise 說拒(f'(疑 出處 位 {原序} 不是 count(名…))')
    return ('數名', tuple((str(x).strip().lower() for x in t)), {'行': 原序 + 1, '格': f"{名}[{'.'.join(map(str, 路徑))}]"})
import re as _re
_小數分數 = _re.compile('(\\d+\\.\\d+|\\d+)/(\\d+\\.\\d+|\\d+)')

def _源(行, 字, lines=None):
    import re
    from 分層 import 兩層組式 as Z
    讀 = 字[1:] if 字.startswith('+') and Z.是數(字[1:]) else 字
    from 說式 import 數 as N
    if not (Z.是數(讀) or N.點小數(讀)):
        raise 說拒(f'(疑 出處 源 不是數 {字[:20]})')
    if not re.search('(?<![\\w.])' + re.escape(字) + '(?![\\w])', 行):
        raise 說拒(f'(疑 出處 源 字面 {字} 不在那一行)')
    from 說式 import 數 as N
    if N.推出查(行, 字)[0]:
        raise 說拒(f'(疑 出處 源 {字} 是推出來的數)')
    號 = None
    if lines is not None:
        號 = next((i + 1 for i, l in enumerate(lines) if 行.strip() and 行.strip() in str(l)), None)
        if 號 is None and 行.strip() in N.推出原行:
            號 = '改寫前'
        if 號 is None:
            raise 說拒(f'(疑 出處 源 那一行不在卡上)')
    return (Z.數值(讀), {'行': 號 or '?', '格': f'「{行[:30]}」的 {字}'})

def _卡(lines):
    from 分層 import 問句共用 as QC
    out = []
    for i, l in enumerate(lines):
        r = QC.卡行解析([l])
        if r:
            out.append((i + 1, r[0][0]))
    return out

def _單(w):
    from 分層.百分比補集 import _單 as u
    return u(w)

def _是問號(a):
    return not hasattr(a, '名') and str(a).strip() == '?'

def _候選(行們, 述詞, 鍵):
    from 分層 import 兩層組式 as Z
    out = []
    for i, t in 行們:
        if t.名 == 'equation' and len(t) == 2 and hasattr(t[0], '名') and (t[0].名 == 述詞):
            q = [j for j, a in enumerate(t[0]) if _是問號(a)]
            if len(q) == 1 and all((not hasattr(a, '名') for a in t[0])) and (tuple((_單(a) for j, a in enumerate(t[0]) if j != q[0])) == 鍵):
                out.append((i, t[1]))
            continue
        if t.名 != 述詞:
            continue
        for j, a in enumerate(t):
            if not (Z.是數(a) or hasattr(a, '名')):
                continue
            其餘 = [b for jj, b in enumerate(t) if jj != j]
            if any((hasattr(b, '名') for b in 其餘)):
                continue
            if tuple((_單(b) for b in 其餘)) == 鍵:
                out.append((i, a))
                break
    return out

def _推出(行, 字):
    from 說式 import 數 as N
    return N.推出查(行, 字)[0]

def _取格(t, 路徑):
    for j in 路徑:
        t = t[j]
    return t

def 展開(樹, lines):
    from 分層 import 兩層組式 as Z
    行們 = _卡(lines) if lines is not None else []
    位行 = [None]
    算 = {'add': '加', 'sub': '減', 'mul': '乘', 'div': '除'}

    def 卡式(a, 行, 名, 深, 路):
        if Z.是數(a):
            return ('數', Z.數值(a), {'行': 行, '格': 名})
        if not hasattr(a, '名'):
            raise 說拒(f'(疑 出處 卡上的值不是數 {str(a)[:20]})')
        if a.名 in 算 and len(a) >= 2:
            return (算[a.名],) + tuple((卡式(x, 行, 名 + '·式子', 深, 路) for x in a))
        q = [j for j, x in enumerate(a) if _是問號(x)]
        if len(q) == 1 and all((not hasattr(x, '名') for x in a)):
            return 解(('格', a.名, tuple((_單(x) for j, x in enumerate(a) if j != q[0]))), 深 + 1, 路)
        raise 說拒(f'(缺 詞 卡上式子.{a.名})')

    def 解(n, 深=0, 路=()):
        if 深 > 8:
            raise 說拒('(疑 例外 格引用太深)')
        op = n[0]
        if op == '格':
            鍵 = tuple((_單(k) for k in n[2]))
            名 = '.'.join((n[1],) + 鍵).replace(' ', '_')
            if (n[1], 鍵) in 路:
                raise 說拒(f'(疑 例外 格引用繞圈 {名})')
            c = _候選(行們, n[1], 鍵)
            if not c:
                raise 說拒(f'(缺 格 {名})')
            if len(c) > 1:
                raise 說拒(f'(疑 重複 格 {名})')
            行, v = c[0]
            if Z.是數(v) and _推出(lines[行 - 1], v):
                raise 說拒(f'(疑 出處 格 {名} 是推出來的數)')
            return 卡式(v, 行, 名, 深, 路 + ((n[1], 鍵),))
        if op == '常':
            if 常數表.get(n[2]) != n[1]:
                raise 說拒(f'(疑 出處 常數不在白名單 {n[2]})')
            return ('數', n[1], {'常': n[2]})
        if op == '數':
            raise 說拒('(疑 出處 數字沒有出處)')
        if op == '位':
            if 位行[0] is None:
                from 分層 import 問句共用 as QC
                位行[0] = QC.卡行解析(lines)
            v, o = _位(位行[0], n[1], n[2])
            if 0 <= n[1] < len(位行[0]) and _推出(Z._印(位行[0][n[1]][0]), _取格(位行[0][n[1]][0], n[2])):
                raise 說拒(f'(疑 出處 位 {n[1]} 是推出來的數)')
            return ('數', v, o)
        if op == '源':
            v, o = _源(n[1], n[2], lines)
            return ('數', v, o)
        if op == '數名':
            if 位行[0] is None:
                from 分層 import 問句共用 as QC
                位行[0] = QC.卡行解析(lines)
            return _數名(位行[0], n[1], n[2])
        return (op,) + tuple((解(x, 深, 路) for x in n[1:]))
    return 解(樹)
_數詞 = _re.compile('(?<![\\w.#])-?\\$?(?:\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)(?:/\\d+(?:\\.\\d+)?)?%?')
_原卡數快取 = {}

def 原卡數(卡):
    卡 = tuple(map(str, 卡))
    if 卡 in _原卡數快取:
        return _原卡數快取[卡]
    out = set()
    for l in 卡:
        for m in _數詞.finditer(l):
            t = m.group(0).replace('$', '').replace(',', '')
            百 = t.endswith('%')
            t = t.rstrip('%')
            try:
                if '/' in t:
                    a, b = (F(x) for x in t.split('/', 1))
                    vs = [a, b] + ([a / b] if b else [])
                else:
                    vs = [F(t)]
            except (ValueError, ZeroDivisionError):
                continue
            for v in vs:
                out.add(abs(v))
                if 百:
                    out.add(abs(v) / 100)
    if len(_原卡數快取) > 5000:
        _原卡數快取.clear()
    _原卡數快取[卡] = frozenset(out)
    return _原卡數快取[卡]

def 洗白葉(式樹, 卡):
    有 = 原卡數(卡)
    out = []

    def 走(n):
        if n[0] == '數':
            if isinstance(n[2], dict) and '行' in n[2] and (abs(F(n[1])) not in 有):
                out.append((F(n[1]), S.出處字(n[2])))
        elif n[0] != '數名':
            for x in n[1:]:
                走(x)
    走(式樹)
    return out

def 執行(樹, lines):
    式樹 = 展開(樹, lines)
    import 說式 as _包
    if _包.原卡 is not None:
        壞 = 洗白葉(式樹, _包.原卡)
        if 壞:
            from 分層 import 問句共用 as QC
            raise 說拒(f'(疑 出處 洗白 {QC.分數字(壞[0][0])} 不在原卡)')
    r = S.跑(式樹)
    if r['判'] != 'ANS':
        raise 說拒(f"(疑 例外 執行 {r['值']})")
    return (F(r['值']), {'說': 說字(樹), '式樹': S.樹字(式樹), '出處': _出處們(式樹), 'VM': r['VM'], '步': r['步']})

def _出處們(n, out=None):
    out = [] if out is None else out
    if n[0] == '數':
        out.append(S.出處字(n[2]))
    elif n[0] == '數名':
        out.append(S.出處字(n[2]))
    else:
        for x in n[1:]:
            _出處們(x, out)
    return out
