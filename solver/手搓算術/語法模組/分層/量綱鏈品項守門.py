# -*- coding: utf-8 -*-
import collections
import itertools
import re
import sys as _sys
from fractions import Fraction as F
螺旋宣告 = [{'名': '量綱鏈品項守門·容器分件', '檔': '分層\\量綱鏈品項守門.py', '階': 1, '吃': ['單價', '速率', '擁有'], '禁': [], '寫': ['拒（查錯：量綱鏈品項）'], '來源洞': ['變形-a3二六品b'], '前綴': '守門·量綱鏈品項·容器分件', '開關': '--不要A1容器分件', '守': ['量綱鏈段裡 ÷ 每 X 裝多少 再 × X 的單價，X 件數不是整數、X 不是度量單位 → 拒（交 容器取整）'], '入口': '量_正版卡全部 跑()（所有欄）／量綱鏈品項守門.守結果', '註': 'A1 第十五任；外層守門，不動 量綱鏈 本體'}, {'名': '量綱鏈品項守門·問品項', '檔': '分層\\量綱鏈品項守門.py', '階': 1, '吃': ['單價', '問題'], '禁': [], '寫': ['拒（查錯：量綱鏈品項）'], '來源洞': ['變形-a3二六品反a'], '前綴': '守門·量綱鏈品項·問品項', '開關': '--不要A1問品項', '守': ['問句 spend／cost／pay … on／for 某品項，式裡有價品項有的對得上、有的對不上 → 拒'], '入口': '量_正版卡全部 跑()（所有欄）／量綱鏈品項守門.守結果', '註': 'A1 第十五任；外層守門，不動 量綱鏈 本體'}]
容器開 = '--不要A1容器分件' not in _sys.argv
品項開 = '--不要A1問品項' not in _sys.argv
收入品項開 = '--不要A1十八收入品項' not in _sys.argv
_問收入品項句 = re.compile("\\b(?:make|makes|made|making|earn|earns|earned|earning|get|gets|got|receive|receives|received|collect|collects|collected|bring|brings|brought)\\b[^?]*?\\bfrom\\s+([a-z][a-z' -]*?)\\s*\\?", re.I)
_除外 = re.compile("(?:the\\s+)?(?:everything|all|anything)(?:\\s+else)?\\s+(?:except|but|other than|besides)\\s+(?:for\\s+)?(?:the\\s+)?([a-z][a-z' -]*)$", re.I)
_度量 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'decade', 'millimeter', 'centimeter', 'meter', 'kilometer', 'inch', 'foot', 'feet', 'yard', 'mile', 'gram', 'kilogram', 'ounce', 'pound', 'lb', 'milliliter', 'liter', 'litre', 'gallon', 'quart', 'pint', 'cup', 'tablespoon', 'teaspoon', 'cent', 'usd', 'dollar', 'kg', 'g', 'ml', 'l', 'oz', 'ton', 'acre', 'square', 'cubic', 'percent'}
_虛 = {'the', 'a', 'an', 'of', 'her', 'his', 'their', 'its', 'my', 'your', 'our', 'all', 'each', 'some', 'new', 'this', 'that', 'these', 'those', 'and', 'in', 'total'}
_問品項句 = re.compile("\\b(?:spend|spends|spent|spending|cost|costs|pay|pays|paid|paying)\\b[^?]*?\\b(?:on|for)\\s+([a-z][a-z' -]*?)\\s*\\?", re.I)

def _單(w):
    w = w.lower()
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if w.endswith(('ches', 'shes', 'sses', 'xes', 'oes')):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 3):
        return w[:-1]
    return w

def _字(s):
    return {_單(w) for w in re.findall('[a-z]+', str(s).lower()) if w not in _虛 and len(w) >= 2}

def _段們(r):
    式 = r.get('式')
    if not isinstance(式, list) or not 式:
        return None
    out = []
    for 段 in 式:
        if not isinstance(段, (list, tuple)) or not 段:
            return None
        s = []
        for t in 段:
            if not (isinstance(t, (list, tuple)) and len(t) == 2 and isinstance(t[0], str) and (t[1] in (1, -1))):
                return None
            s.append((t[0], t[1]))
        out.append(s)
    return out

def _價名(名):
    m = re.match('單價\\[[\'\\"](.+?)[\'\\"],', 名)
    return m.group(1).strip().lower() if m else None

def _量(ps):
    from 分層 import 量綱鏈 as L, 拆所求 as S
    品名 = S.品名們(ps)
    qs = L.量們(ps, 品名) + L.常識量們(ps)
    asks = [p for p in ps if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        return (qs, None, '')
    目d, _ = L._綱(asks[0]['參數'][0], 品名)
    return (qs, frozenset(目d.items()) if 目d else None, str(asks[0].get('原文') or ''))

def _乘(組):
    d = collections.Counter()
    v = F(1)
    for q, e in 組:
        for u, k in q['量綱']:
            d[u] += k * e
        v = v * q['值'] if e > 0 else v / q['值']
    return (frozenset(((u, k) for u, k in d.items() if k)), v)

def _容器分件(ps, 段們):
    qs, 目標, _ = _量(ps)
    if 目標 is None:
        return None
    名表 = collections.defaultdict(list)
    for q in qs:
        名表[q['名']].append(q)
    for 段 in 段們:
        價 = [(i, _價名(n)) for i, (n, e) in enumerate(段) if e == 1 and _價名(n)]
        if not 價:
            continue
        選們 = [名表.get(n, []) for n, _ in 段]
        if any((not x for x in 選們)):
            return None
        判 = set()
        for 組 in itertools.product(*選們):
            if len({id(q) for q in 組}) != len(組):
                continue
            d, _v = _乘(list(zip(組, [e for _, e in 段])))
            if d != 目標:
                continue
            for i, X in 價:
                if X.split()[0] in _度量 or _單(X.split()[0]) in _度量:
                    continue
                除 = [q for j, (q, (_, e)) in enumerate(zip(組, 段)) if j != i and e == -1 and any((u.lower() == X and k < 0 for u, k in q['量綱']))]
                if not 除:
                    continue
                _d, 件 = _乘([(q, e) for j, (q, (_, e)) in enumerate(zip(組, 段)) if j != i])
                判.add((X, 件))
        if not 判:
            continue
        if len({件 for _, 件 in 判}) != 1:
            return None
        X, 件 = next(iter(判))
        if 件.denominator != 1:
            return f'量綱鏈品項守門：{X} 要買 {float(件):g} 個（÷ 每個裝多少後不是整數），容器要整個買［缺積木：交 容器取整］'
    return None

def _問品項(ps, 段們):
    _, _, 句 = _量(ps)
    q = 句.split('"', 1)[-1] if 句.count('"') >= 2 else 句
    m = _問品項句.search(q)
    除外 = None
    if not m and 收入品項開:
        m = _問收入品項句.search(q)
        if m and (e := _除外.match(m.group(1))):
            除外 = e.group(1)
    if not m:
        return None
    問 = _字(除外 if 除外 else m.group(1))
    if 收入品項開:
        問 |= {w[:-1] for w in re.findall('[a-z]+', (除外 or m.group(1)).lower()) if w.endswith('s') and len(w) > 3}
    if not 問:
        return None
    品 = {_價名(n) for 段 in 段們 for n, e in 段 if _價名(n)}
    if len(品) < 2:
        return None
    中 = [x for x in 品 if _字(x) & 問]
    不中 = [x for x in 品 if not _字(x) & 問]
    if 除外 and 中:
        return f"量綱鏈品項守門：問句問「{m.group(1)}」（除外），式裡卻把 {'、'.join(sorted(中))} 也算進去［缺積木：除外品項］"
    if not 除外 and 中 and 不中:
        return f"量綱鏈品項守門：問句只問「{m.group(1)}」，式裡卻把 {'、'.join(sorted(不中))} 也算進去［缺積木：只算點名品項］"
    return None

def 查(ps, r):
    try:
        段們 = _段們(r)
        if not 段們 or not ps:
            return None
        if 容器開 and (因 := _容器分件(ps, 段們)):
            return 因
        if 品項開 and (因 := _問品項(ps, 段們)):
            return 因
    except Exception:
        return None
    return None

def _記(值, 因):
    from 分層 import 守門只報告 as _只報
    return _只報.放('量綱鏈品項', 值, 因)

def 守結果(ps, r):
    if not (容器開 or 品項開) or not isinstance(r, dict) or r.get('status') != 'ok':
        return r
    因 = 查(ps, r)
    if 因 is None:
        return r
    if _記(r.get('value'), 因):
        from 分層 import 守門只報告 as _只報
        return _只報.附(r, [_只報.一筆('量綱鏈品項', r.get('value'), 因)])
    return {'status': '拒', 'reason': 因, '被擋值': r.get('value')}
