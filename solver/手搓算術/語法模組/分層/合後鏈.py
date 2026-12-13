# -*- coding: utf-8 -*-
import copy
import collections
import re
from fractions import Fraction as F
from 分層 import 量綱鏈 as L, 拆所求 as S
from 分層 import 多步換算 as G7

def _字(u):
    return str(u).strip().lower().split()

def _別名表(parsed):
    率位 = set()
    全 = set()
    for p in parsed:
        c, a = (p.get('概念'), p.get('參數', []))
        if c in ('擁有', '速率'):
            for i in (1, 3) if c == '速率' else (1,):
                if len(a) > i and isinstance(a[i], str):
                    全.add(a[i].strip().lower())
                    if c == '速率':
                        率位.add(a[i].strip().lower())
    表 = {}
    for u in 全:
        wu = _字(u)
        if not wu:
            continue
        候 = [v for v in 率位 if v != u and _字(v) and (_字(v)[0] == wu[0]) and (set(_字(v)) < set(wu))]
        if len(候) == 1:
            表[u] = 候[0]
    return 表

def _改名(x, 表):
    if isinstance(x, dict):
        c, a = (x.get('概念'), list(x.get('參數', [])))
        if c in ('擁有', '速率'):
            for i in (1, 3) if c == '速率' else (1,):
                if len(a) > i and isinstance(a[i], str) and (a[i].strip().lower() in 表):
                    a[i] = 表[a[i].strip().lower()]
        return dict(x, 參數=[_改名(y, 表) for y in a])
    if isinstance(x, list):
        return [_改名(y, 表) for y in x]
    return x

def _解(qs, 目標, 原名=None, 被引=frozenset()):
    原名 = 原名 or {}
    群 = collections.defaultdict(list)
    for q in qs:
        群[q['量綱']].append(q)
    qs2, 用合 = ([], False)
    for d, g in 群.items():
        if len(g) > 1 and (not any((q.get('i') in 被引 for q in g))) and (len({(q['主'], 原名.get(q.get('i'))) for q in g}) == len(g)):
            qs2.append({'量綱': d, '值': sum((q['值'] for q in g)), '主': ('合計',), '句': None, '名': '合計(' + '+'.join((q['名'] for q in g)) + ')', '含': g})
            用合 = True
        else:
            qs2 += g
    結 = L.候選(qs2, 目標, 可合=False)
    if not 結:
        return '單位鏈不出所求'
    全 = frozenset((id(q) for q in qs))
    滿 = [r for r in 結 if r[3] == 全]
    if not 滿:
        return f'有量用不到（最多一條鏈用 {max((len(r[3]) for r in 結))}／{len(全)} 個）'
    值們 = {r[1] for r in 滿}
    if len(值們) != 1:
        return f'歧義（{len(值們)} 個值）'
    r = min(滿, key=lambda r: len(r[2]))
    if len(r[2]) < 2:
        return '鏈只有一個因子（單純相加交給家族合計／問句合計）'
    鏈用合 = any(('合計(' in str(n) for n, _ in r[2]))
    return (r[1], r[2], 鏈用合 and 用合)

def 答(parsed):
    if L.答(copy.deepcopy(parsed)).get('status') == 'ok':
        return {'status': '拒', 'reason': '合後鏈：量綱鏈本身答得出，不歸這裡'}
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        return {'status': '拒', 'reason': '合後鏈：問題不是剛好一個'}
    if (e := [p.get('概念') for p in parsed if p.get('概念') in L.事件]):
        return {'status': '拒', 'reason': f'合後鏈：有事件（{e[0]}）'}
    if any((p.get('概念') == '未讀' for p in parsed)):
        return {'status': '拒', 'reason': '合後鏈：有未讀行'}
    原 = copy.deepcopy(parsed)
    p, why = L.解推算(copy.deepcopy(parsed))
    if why:
        return {'status': '拒', 'reason': '合後鏈：' + why}
    表 = _別名表(p)
    原名 = {i: str(q.get('參數', ['', ''])[1]).strip().lower() if len(q.get('參數', [])) > 1 else '' for i, q in enumerate(p)}
    被引 = frozenset((i for i, q in enumerate(原) if q.get('概念') in ('擁有', '速率', '單價') and (not str(q.get('原文') or '').strip())))
    p = _改名(p, 表)
    ask = [q for q in p if q.get('概念') == '問題'][0]
    句 = str(ask.get('原文') or '')
    if re.search('\\b(average|mean)\\b', 句, re.I):
        return {'status': '拒', 'reason': '合後鏈：所求是平均（交給均分類）'}
    if L.所求句減字(L._時段片語.sub(' ', 句)):
        return {'status': '拒', 'reason': f"合後鏈：所求句有「{L.所求句減字(L._時段片語.sub(' ', 句))}」"}
    時段 = bool(L.所求句減字(句))
    品名 = S.品名們(p)
    qs = L.量們(p, 品名)
    if len(qs) > 12:
        return {'status': '拒', 'reason': '合後鏈：事實太多'}
    if len(qs) < 2:
        return {'status': '拒', 'reason': '合後鏈：不到兩個量'}
    目d, _ = L._綱(ask['參數'][0], 品名)
    包名 = False
    if len(目d) == 1 and '·' in next(iter(目d)):
        已有 = {u for q in qs for u, _ in q['量綱']}
        拆 = [w for w in next(iter(目d)).split('·') if w in 已有]
        if len(拆) != 1:
            return {'status': '拒', 'reason': '合後鏈：所求包成名值、拆不出唯一單位'}
        目d, 包名 = (collections.Counter({拆[0]: 1}), True)
    if not 目d:
        return {'status': '拒', 'reason': '合後鏈：所求沒有單位'}
    目標 = frozenset(目d.items())
    r1 = _解(qs, 目標, 原名, 被引)
    if isinstance(r1, str):
        return {'status': '拒', 'reason': '合後鏈：' + r1}
    v, 式, 用合 = r1
    if not (用合 or 時段 or 表 or 包名):
        return {'status': '拒', 'reason': '合後鏈：沒用上任何放寬（交回量綱鏈）'}
    r2 = _解([dict(q, 值=F(L.質[i % len(L.質)])) for i, q in enumerate(qs)], 目標, 原名, 被引)
    if isinstance(r2, str) or sorted(r2[1]) != sorted(式):
        return {'status': '拒', 'reason': '合後鏈：換數字後選法變了（湊巧）'}
    出處 = {q['值'] for q in qs}
    for q in 原:
        for a in q.get('參數', []):
            if isinstance(a, dict):
                G7._數們(a, 出處)
    if (漏 := (L.原文數(原) - 出處)):
        return {'status': '拒', 'reason': f'合後鏈：原文有數沒寫成事實（{sorted(漏)[:3]}）'}
    if (why := L.沒用到有數事實(p)):
        return {'status': '拒', 'reason': '合後鏈：' + why}
    if v <= 0 or v.denominator != 1:
        return {'status': '拒', 'reason': '合後鏈：非整數或非正'}
    return {'status': 'ok', 'value': str(v), '式': [式], '用了': len(qs), '放寬': '＋'.join((n for n, b in (('合計', 用合), ('時段', 時段), ('別名', bool(表)), ('包名', 包名)) if b))}
