# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from decimal import Decimal
from fractions import Fraction
import 引擎請求開關 as 請求開關
import 規則語言
import 題文正規

def 開():
    return 請求開關.取('單位換算小助手', '1') not in ('0', False, 'false')

def _表():
    from 單位 import 表 as 單位表
    return 單位表.fixed_table()

def 單位(字):
    try:
        return _表().lookup(字) or _表().by_canon.get(字) if 字 else None
    except Exception:
        return None

def 數後單位(字):
    from 單位 import 表 as 單位表
    return 單位表.fixed_table().after_number.get(字, 字)

def 去掉兩段(文):
    return _複合.sub('', 文)

def 速率全名(文):
    from 單位 import 表 as 單位表
    縮 = 單位表.fixed_table().rate_abbrev
    if not 縮:
        return 文
    式 = '(?<![A-Za-z/])(' + '|'.join((re.escape(k) for k in sorted(縮, key=len, reverse=True))) + ')(?![A-Za-z/])'
    新 = re.sub(式, lambda m: 縮[m[1]], 文)
    if 新 == 文:
        return 文

    def 全(m):
        u = 單位(數後單位(m['u'])) if m['u'] in 單位表.fixed_table().after_number else None
        return f"{m['n']} {u.english[0 if m['n'] == '1' else 1]}" if u else m[0]
    return re.sub("(?<![\\w.$,/])(?P<n>\\d+(?:\\.\\d+)?) (?P<u>[A-Za-z])(?![\\w/'])", 全, 新)

def 英文單位們():
    return [u.english[0] for u in _表().by_canon.values() if u.english[0].isascii()]

def 時間單位() -> list:
    return [u.english[0] for u in _表().by_canon.values() if u.dim in ('時間', '曆時間') and u.english[0].isascii()]

def _題內定義(全文, 從, 到, 根):
    一, 等 = (規則語言.編譯('單位·一'), 規則語言.編譯('單位·等於'))
    for m in re.finditer('\\b' + 一 + ' (?P<a>[a-z]+) ' + 等 + ' (?P<n>\\d+(?:\\.\\d+)?) (?P<b>[a-z]+)', 全文, re.I):
        a, b = (根(m['a']), 根(m['b']))
        if (a, b) == (從, 到):
            return Fraction(m['n'])
        if (a, b) == (到, 從):
            return 1 / Fraction(m['n'])
    return None

def 倍(從, 到, 題內=None, 根=None):
    if 題內 is not None:
        根 = 根 or (lambda x: x.lower())
        從, 到 = (根(從), 根(到))
        if 從 == 到:
            return Fraction(1)
        定 = _題內定義(題內, 從, 到, 根)
        if 定 is not None:
            return 定
    a, b = (單位(從), 單位(到))
    if not a or not b or a.dim != b.dim:
        return None
    return Fraction(a.factor) / Fraction(b.factor)

def 猜(缺的數, 題內單位們, 所求單位):
    候 = []
    for u in dict.fromkeys(題內單位們):
        f = 倍(u, 所求單位)
        if f is None or f == 1:
            continue
        if 缺的數 is None or Fraction(缺的數) in (f, 1 / f):
            候.append((u, f))
    if len(候) != 1:
        return None
    u, f = 候[0]
    return {'從': u, '到': 所求單位, '倍': f, '說': f'換算猜測：1 {_單數(u)} = {_數字(f)} {_複數(所求單位)}'}

def _數字(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f'{float(v):g}'

def _題面數(v):
    v = Fraction(v)
    分 = v.denominator
    for p in (2, 5):
        while 分 % p == 0:
            分 //= p
    if 分 != 1:
        return f'{v.numerator}/{v.denominator}'
    return _數字(v) if Fraction(_數字(v)) == v else format(Decimal(v.numerator) / Decimal(v.denominator), 'f')

def _單數(字):
    u = 單位(字)
    return u.english[0] if u and u.english[0].isascii() else 字

def _複數(字):
    u = 單位(字)
    return u.english[1] if u and u.english[1].isascii() else 字
_數 = '(?:[0-9]{1,3}(?:,[0-9]{3})+|\\d+)(?:\\.\\d+)?'
_數頭 = '(?<![\\w.$,])'
_數單 = re.compile(f'{_數頭}(?P<n>{_數}) (?P<u>[a-z]+)\\b', re.I)
_字 = re.compile('[a-z]+', re.I)
_複合 = re.compile(f'{_數頭}(?P<n1>{_數}) (?P<u1>[a-z]+)(?: and)? (?P<n2>{_數}) (?P<u2>[a-z]+)\\b', re.I)
_中 = []

def _觸發(r):
    因 = ' '.join((str(x) for x in (r.get('拒因'), *[x for x in r.get('過程', ()) if str(x).startswith('沒答')]) if x))
    return bool(因) and re.search(規則語言.編譯('單位·換算觸發'), 因) is not None
_沒角色行 = (re.compile('【未用：干擾】數字 (?P<n>[\\d.,/]+) 沒被答案用到'), re.compile('【通報：數字出處】數 (?P<n>[^ ]+?) 沒讀成任何角色'))

def _沒角色數(r):
    數們 = set()
    for x in [*r.get('過程', ()), *(r.get('通報') or ())]:
        for p in _沒角色行:
            for m in p.finditer(str(x)):
                for s in m['n'].split('、'):
                    try:
                        數們.add(Fraction(s.replace(',', '')))
                    except (ValueError, ZeroDivisionError):
                        pass
    return 數們

def 改寫(q, 只數=None):
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    求 = {單位(w).canon: w for w in _字.findall(問) if 單位(w)}
    if len(求) != 1:
        return None
    (求canon, 求字), = 求.items()
    求單 = 單位(求字)
    身 = q[:q.rfind(問)] if q.rfind(問) > 0 else None
    if not 身:
        return None
    說們, 換們 = ([], [])
    for m in _複合.finditer(身):
        a, b = (單位(數後單位(m['u1'])), 單位(數後單位(m['u2'])))
        if a and b and (a.dim == b.dim == 求單.dim) and (a.canon != b.canon):
            v = (Fraction(m['n1'].replace(',', '')) * a.factor + Fraction(m['n2'].replace(',', '')) * b.factor) / 求單.factor
            換們.append((m.start(), m.end(), f'{_題面數(v)} {_複數(求字)}'))
            說們.append(f'換算猜測：{m[0]} = {_數字(v)} {_複數(求字)}')
    for m in _數單.finditer(身):
        u = 單位(數後單位(m['u']))
        if not u or u.dim != 求單.dim or u.canon == 求canon or any((a <= m.start() < b for a, b, _ in 換們)):
            continue
        g = 猜(None, [m['u']], 求字)
        if not g:
            return None
        v = Fraction(m['n'].replace(',', '')) * g['倍']
        換們.append((m.start(), m.end(), f'{_題面數(v)} {_複數(求字)}'))
        if g['說'] not in 說們:
            說們.append(g['說'])
    if not 換們 or (只數 is not None and (not any((Fraction(m['n'].replace(',', '')) in 只數 for m in _數單.finditer(身) if 單位(m['u']) and 單位(m['u']).dim == 求單.dim and (單位(m['u']).canon != 求canon))))):
        return None
    新身, 前 = ([], 0)
    for a, b, s in sorted(換們):
        新身.append(身[前:a] + s)
        前 = b
    新身 = ''.join(新身) + 身[前:]
    for w in _字.findall(新身):
        u = 單位(w)
        if u and u.dim == 求單.dim and (u.canon != 求canon):
            return None
    return (新身 + q[len(身):], 說們)

def _乾淨(r):
    return r.get('status') == 'ok' and (not r.get('推測')) and (r.get('value') is not None) and (r['value'] > 0) and (not any(('主答欄晉升' in str(x) or '【未用' in str(x) or '【推測】' in str(x) for x in r.get('過程', ()))))

def 解(q, 解器, r):
    if _中 or not 開() or (not isinstance(r, dict)):
        return None
    if r.get('status') == 'ok':
        數們 = _沒角色數(r)
        改 = 改寫(q, 數們) if 數們 else None
    else:
        改 = 改寫(q) if _觸發(r) or _複合.search(q) else None
    if not 改:
        return None
    q2, 說們 = 改
    _中.append(1)
    try:
        r2 = 解器(q2)
    except Exception:
        return None
    finally:
        _中.pop()
    if not _乾淨(r2) or (r.get('status') == 'ok' and r2['value'] == r.get('value')):
        return None
    因 = f"拒「{r.get('拒因')}」" if r.get('status') != 'ok' else f"答 {r.get('value')} 但帶單位的數沒角色"
    報 = [f'【{s}】' for s in 說們]
    return dict(r2, 過程=[*r2.get('過程', []), f'（#351 單位換算小助手：主讀法{因} → 改寫成所求單位重讀｜{q2[-160:]}）', *報], 通報=[*(r2.get('通報') or ()), *報])
