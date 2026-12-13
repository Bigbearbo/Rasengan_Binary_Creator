# -*- coding: utf-8 -*-
import copy
import re
import itertools
from fractions import Fraction as F
from 分層 import 量綱鏈 as L, 拆所求 as S
時長單位 = L.基本時間單位 | {'decade', 'century', 'inch', 'foot', 'feet', 'yard', 'mile', 'centimeter', 'meter', 'kilometer', 'millimeter', 'ounce', 'pound', 'gram', 'kilogram', 'ton', 'cup', 'pint', 'quart', 'gallon', 'liter', 'milliliter', 'dozen'}
_單 = {'feet': 'foot', 'inches': 'inch', 'seconds': 'second', 'minutes': 'minute', 'hours': 'hour', 'days': 'day', 'weeks': 'week', 'months': 'month', 'years': 'year', 'miles': 'mile', 'pounds': 'pound', 'ounces': 'ounce', 'yards': 'yard', 'meters': 'meter', 'liters': 'liter', 'gallons': 'gallon', 'cups': 'cup', 'dozens': 'dozen'}

def _值位(p):
    return 1 if p.get('概念') == '單價' else 2

def _簽(p):
    a = p.get('參數', [])
    k = _值位(p)
    return (p.get('概念'), tuple((str(x).strip().lower() for i, x in enumerate(a) if i != k and (not isinstance(x, dict)))))

def _引用們(e, 出):
    if isinstance(e, dict):
        c = e.get('概念')
        if c in ('擁有', '速率', '單價'):
            出.add(_簽(e))
        for x in e.get('參數', []):
            _引用們(x, 出)
    elif isinstance(e, list):
        for x in e:
            _引用們(x, 出)
    return 出

def _數們(e, 出):
    if isinstance(e, dict):
        if e.get('概念') in ('擁有', '速率', '單價'):
            return 出
        for x in e.get('參數', []):
            _數們(x, 出)
    elif isinstance(e, list):
        for x in e:
            _數們(x, 出)
    elif isinstance(e, str):
        v = L._值(e)
        if v is not None:
            出.add(v)
    return 出
_量們 = L.量們

def _單位(u):
    u = str(u).strip().lower()
    return _單.get(u, u)

def _查換(a, b):
    from 分層 import 常識工具 as K
    try:
        return K.查(_單位(a), _單位(b))
    except Exception:
        return None

def _換算們(qs, 目標):
    us = set()
    for d in [目標] + [q['量綱'] for q in qs]:
        for u, _ in d:
            if _單位(u) in 時長單位:
                us.add(u)
    out = []
    for a, b in itertools.permutations(sorted(us), 2):
        if _單位(a) == _單位(b):
            continue
        r = _查換(a, b)
        if not r:
            continue
        v = F(r[0]) if not isinstance(r, F) else r
        if v <= 1:
            continue
        from 說式 import 數 as _說
        v = _說.換算常數(a, b, v)
        out.append({'量綱': frozenset({(b, 1), (a, -1)}), '值': v, '主': ('常識',), '句': None, '名': f'常識換算({a}→{b} {v})', '換': True})
    return out[:4]

def _鏈(core, 加, 目標, 可合, 選=()):
    qs = list(core) + list(加) + list(選)
    結 = L.候選(qs, 目標, 最多=min(6, len(qs)), 可合=可合)
    全 = frozenset((id(q) for q in core))
    換id = {id(q) for q in 加}
    選id = {id(q) for q in 選}
    滿 = [r for r in 結 if 全 <= r[3] and (not r[3] - 全 - 換id - 選id) and (len(r[3] & 換id) <= 2)]
    if not 滿 and len(core) >= 4:
        分 = L.分段相加(結, 全, 段內排序=True)
        if 分:
            if len({v for v, _ in 分}) != 1:
                return f'歧義（分段相加 {len({v for v, _ in 分})} 個值）'
            v, 式 = min(分, key=lambda x: len(x[1]))
            return (v, [t for seg in 式 for t in seg])
    if not 滿:
        return '單位鏈不出所求（含說明後）'
    最少 = min((len(r[3] & 換id) for r in 滿))
    滿 = [r for r in 滿 if len(r[3] & 換id) == 最少]
    值們 = {r[1] for r in 滿}
    if len(值們) != 1:
        return f'歧義（{len(值們)} 個值）'
    r = min(滿, key=lambda r: len(r[2]))
    return (r[1], r[2])

class 拒(Exception):
    pass

def _算(e, 表):
    if isinstance(e, str):
        return L._值(e)
    if not isinstance(e, dict):
        return None
    c, a = (e.get('概念'), e.get('參數', []))
    if c in ('擁有', '速率', '單價'):
        return 表.get(_簽(e))
    if c == '換算' and len(a) == 3:
        n = _算(a[0], 表)
        r = _查換(a[1], a[2])
        return None if n is None or not r else n * F(r[0])
    xs = [_算(x, 表) for x in a]
    if not xs or any((x is None for x in xs)):
        return None
    if c == '加':
        return sum(xs, F(0))
    if c == '減':
        return xs[0] - sum(xs[1:], F(0))
    if c == '乘':
        v = F(1)
        for x in xs:
            v *= x
        return v
    if c == '除' and len(xs) == 2 and (xs[1] != 0):
        return xs[0] / xs[1]
    return None

def 解推算分數(parsed):
    表 = {}
    for p in parsed:
        k = _值位(p)
        a = p.get('參數', [])
        if p.get('概念') in ('擁有', '速率', '單價') and len(a) > k and isinstance(a[k], str) and (L._值(a[k]) is not None):
            表.setdefault(_簽(p), L._值(a[k]))
    新 = [copy.deepcopy(p) for p in parsed]
    for _ in range(6):
        變 = False
        for p in 新:
            k = _值位(p)
            a = p.get('參數', [])
            if p.get('概念') in ('擁有', '速率', '單價') and len(a) > k and isinstance(a[k], dict):
                v = _算(a[k], 表)
                if v is not None:
                    a[k] = f'{v.numerator}/{v.denominator}' if v.denominator != 1 else str(v.numerator)
                    表.setdefault(_簽(p), v)
                    變 = True
        if not 變:
            break
    for p in 新:
        k = _值位(p)
        a = p.get('參數', [])
        if p.get('概念') in ('擁有', '速率', '單價') and len(a) > k and isinstance(a[k], dict):
            return (None, f"推算行算不出（第 {p.get('句號')} 句）")
    return (新, None)
可選 = True
同類守門 = True
兩份都問 = True

def 答(parsed, 開G1=True, 開G2=True):
    try:
        return _答(parsed, 開G1, 開G2)
    except 拒 as e:
        return {'status': '拒', 'reason': '多步換算：' + str(e)}

def _答(parsed, 開G1, 開G2):
    parsed = list(parsed)
    if any((p.get('概念') == '未讀' for p in parsed)):
        raise 拒('有未讀行')
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        raise 拒('問題不是剛好一個')
    if (e := [p.get('概念') for p in parsed if p.get('概念') in L.事件]):
        raise 拒(f'有事件（{e[0]}）')
    句 = str(asks[0].get('原文') or '')
    if (w := L.所求句減字(句)):
        raise 拒(f'所求句有「{w}」，不是純乘除鏈')
    原 = copy.deepcopy(parsed)
    新, why = L.解推算(copy.deepcopy(parsed))
    分數推算 = bool(why and '非整數' in why)
    if not why and 新 and any(('_式內' in p and (v := L._值(p.get('參數', [None] * 3)[1 if p.get('概念') == '單價' else 2])) is not None and (v.denominator != 1) for p in 新)):
        分數推算 = True
    if 分數推算 and why:
        新, why = 解推算分數(copy.deepcopy(parsed))
    if why:
        raise 拒(why)
    品名 = S.品名們(新)
    目d, _ = L._綱([p for p in 新 if p.get('概念') == '問題'][0]['參數'][0], 品名)
    if not 目d:
        raise 拒('所求沒有單位')
    目標 = frozenset(目d.items())
    qs = _量們(新, 品名)
    if len(qs) < 2 or len(qs) > 10:
        raise 拒('量太少或太多')
    if (why := L.沒用到有數事實(新)):
        raise 拒(why)
    可合 = bool(L.合字.search(句))
    說明 = {}
    if 開G1:
        簽到q = {}
        for k, q in enumerate(qs):
            簽到q.setdefault(_簽(原[q['i']]), []).append(k)
        問式 = [p for p in 原 if p.get('概念') == '問題'][0]['參數'][0]

        def _時(pp):
            a = pp.get('參數', [])
            if a and isinstance(a[0], str) and ('｜' in a[0]):
                return a[0].split('｜', 1)[1].strip().lower()
            return str(a[3]).strip().lower() if pp.get('概念') == '擁有' and len(a) > 3 and isinstance(a[3], str) else ''
        問時 = _時(問式) if isinstance(問式, dict) else ''
        問主 = str(問式.get('參數', [''])[0]) + ' ' + 問時 if isinstance(問式, dict) else ''

        def _人(q):
            return tuple((str(x).split('｜', 1)[0].strip().lower() for x in q['主']))

        def _兩份都問(q, q2):
            return L.兩份都問(問主, ' '.join(_人(q)), ' '.join(_人(q2)))

        def _同類可換(q, q2):
            if 兩份都問 and _兩份都問(q, q2):
                return False
            if _人(q) and _人(q2) and (_人(q) != _人(q2)):
                return not (可合 and any((w and re.search('\\b' + re.escape(w) + '\\b', 句.lower()) for w in _人(q))))
            if 可合:
                return False
            t2 = _時(原[q2['i']])
            return bool(問時) and 問時 not in ('—', '-') and (t2 == 問時) and (_時(原[q['i']]) != t2)
        for k, q in enumerate(qs):
            p = 原[q['i']]
            for j, q2 in enumerate(qs):
                if j == k:
                    continue
                if 同類守門:
                    if q2['量綱'] == q['量綱']:
                        if not _同類可換(q, q2):
                            continue
                    elif q['量綱'] == 目標:
                        continue
                p2 = 原[q2['i']]
                v2 = p2.get('參數', [None] * 3)[_值位(p2)] if len(p2.get('參數', [])) > _值位(p2) else None
                if not isinstance(v2, dict):
                    continue
                if _簽(p) in _引用們(v2, set()) and len(簽到q.get(_簽(p), [])) == 1:
                    說明[k] = (j, '被引用')
                    break
                v1 = p.get('參數', [None] * 3)[_值位(p)] if len(p.get('參數', [])) > _值位(p) else None
                if isinstance(v1, dict) and p.get('句號') is not None and (p.get('句號') == p2.get('句號')):
                    n1 = _數們(v1, set())
                    if n1 and n1 <= _數們(v2, set()):
                        說明[k] = (j, '被吸收')
                        break
    說明 = {k: v for k, v in 說明.items() if v[0] not in 說明}
    core = [q for k, q in enumerate(qs) if k not in 說明]
    選量 = [q for k, q in enumerate(qs) if k in 說明] if 可選 else []
    if len(core) < (1 if 可選 else 2):
        raise 拒('說明後剩不到兩個量')

    def 解(core_, 加_, 選_):
        return _鏈(core_, 加_, 目標, 可合, 選_)
    r = None
    用換 = []
    if 說明 or 分數推算:
        r = 解(core, [], 選量)
    if (r is None or isinstance(r, str)) and 開G2:
        用換 = _換算們(qs, 目標)
        if 用換:
            r = 解(core, 用換, 選量)
    if r is None:
        raise 拒('沒有可說明的量、也沒有可補的換算（交回量綱鏈）')
    if isinstance(r, str):
        raise 拒(r)
    v, 式 = r
    if len(式) < 2:
        raise 拒('只用到一個量')
    用名 = {n for n, _ in 式}
    for k, (j, 因) in 說明.items():
        if qs[k]['名'] not in 用名 and qs[j]['名'] not in 用名:
            raise 拒(f"{qs[k]['名']}「{因}」，但說明它的那行沒進鏈")
    質 = L.質
    換值 = {id(q): F(質[i % len(質)]) for i, q in enumerate(core + 選量)}
    core2 = [dict(q, 值=換值[id(q)]) for q in core]
    選2 = [dict(q, 值=換值[id(q)]) for q in 選量]
    r2 = 解(core2, 用換, 選2)
    if isinstance(r2, str) or sorted(r2[1]) != sorted(式):
        raise 拒('換數字後選法變了（湊巧）')
    有 = {q['值'] for q in qs}
    for p in 原:
        a = p.get('參數', [])
        k = _值位(p)
        if len(a) > k:
            _數們(a[k], 有)
    if (漏 := (L.原文數(新) - 有)):
        raise 拒(f'原文有數沒寫成事實（{sorted(漏)[:3]}）')
    if v <= 0 or v.denominator != 1:
        raise 拒('非正整數')
    名值 = {q['名']: str(q['值']) for q in core + 選量 + list(用換)}
    from 說式 import 數 as _說
    return _說.交({'status': 'ok', 'value': str(v), '式': [[n, e] for n, e in 式], '說明': {qs[k]['名']: 因 for k, (j, 因) in 說明.items()}, '換算': [q['名'] for q in 用換 if q['名'] in 用名], '因子': [[n, e, 名值.get(n)] for n, e in 式]}, None, v, 格式=lambda z: str(F(z)))
