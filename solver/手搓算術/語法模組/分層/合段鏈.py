# -*- coding: utf-8 -*-
import copy
import itertools
import re
from fractions import Fraction as F
from 分層 import 量綱鏈 as L, 拆所求 as S
from 分層 import 多步換算 as G7
總字 = re.compile('\\b(total|in all|altogether|combined|in total|overall)\\b', re.I)

def _鍵(p):
    a = p.get('參數', [])
    return (p.get('概念'), str(a[0]).strip().lower() if a else '', str(a[1]).strip().lower() if len(a) > 1 else '')

def _被引(parsed):
    引 = set()

    def 走(z):
        if isinstance(z, dict):
            if z.get('概念') in ('擁有', '速率', '單價'):
                引.add(_鍵(z))
            for y in z.get('參數', []):
                走(y)
        elif isinstance(z, list):
            for y in z:
                走(y)
    for p in parsed:
        if p.get('概念') in ('速率', '單價'):
            for y in p.get('參數', []):
                if isinstance(y, dict):
                    走(y)
    return {i for i, p in enumerate(parsed) if p.get('概念') in ('擁有', '速率', '單價') and _鍵(p) in 引 and (not any((isinstance(y, dict) for y in p.get('參數', []))))}

def _分法(qs, 目標, 可省, 准單段):
    結 = [r for r in L.候選(qs, 目標, 可合=False) if len(r[2]) == 1 or not any((q.get('i') in 可省 and id(q) in r[3] for q in qs))]
    結 = [r for r in 結 if len(r[2]) >= 2 or 准單段]
    必 = frozenset((id(q) for q in qs if q.get('i') not in 可省))
    out = []
    for k in (1, 2, 3):
        for 組 in itertools.combinations(結, k):
            ids = [r[3] for r in 組]
            用 = frozenset().union(*ids)
            if sum(map(len, ids)) != len(用):
                continue
            if not 必 <= 用:
                continue
            if max((len(r[2]) for r in 組)) < 2:
                continue
            out.append((len(用), -k, sum((r[1] for r in 組)), tuple(sorted((tuple(sorted(r[2])) for r in 組)))))
    if not out:
        return []
    最 = max((o[:2] for o in out))
    return [(v, 式) for n, k, v, 式 in out if (n, k) == 最]

def 答(parsed):
    if L.答(copy.deepcopy(parsed)).get('status') == 'ok':
        return {'status': '拒', 'reason': '合段鏈：量綱鏈本身答得出，不歸這裡'}
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        return {'status': '拒', 'reason': '合段鏈：問題不是剛好一個'}
    if (e := [p.get('概念') for p in parsed if p.get('概念') in L.事件]):
        return {'status': '拒', 'reason': f'合段鏈：有事件（{e[0]}）'}
    if any((p.get('概念') == '未讀' for p in parsed)):
        return {'status': '拒', 'reason': '合段鏈：有未讀行'}
    原 = copy.deepcopy(parsed)
    可省 = _被引(原)
    p, why = L.解推算(copy.deepcopy(parsed))
    if why:
        return {'status': '拒', 'reason': '合段鏈：' + why}
    ask = [q for q in p if q.get('概念') == '問題'][0]
    句 = str(ask.get('原文') or '')
    if (w := L.所求句減字(句)):
        return {'status': '拒', 'reason': f'合段鏈：所求句有「{w}」'}
    品名 = S.品名們(p)
    qs = L.量們(p, 品名)
    if len(qs) > 10:
        return {'status': '拒', 'reason': '合段鏈：事實太多'}
    if len(qs) < 2:
        return {'status': '拒', 'reason': '合段鏈：不到兩個量'}
    目d, _ = L._綱(ask['參數'][0], 品名)
    if not 目d:
        return {'status': '拒', 'reason': '合段鏈：所求沒有單位'}
    目標 = frozenset(目d.items())
    准單段 = bool(總字.search(句))
    分 = _分法(qs, 目標, 可省, 准單段)
    if not 分:
        return {'status': '拒', 'reason': '合段鏈：分不出合格的段'}
    if len({v for v, _ in 分}) != 1:
        return {'status': '拒', 'reason': f'合段鏈：歧義（{len({v for v, _ in 分})} 個值）'}
    v, 式 = 分[0]
    單段 = any((len(s) == 1 for s in 式))
    問鍵 = _鍵(ask['參數'][0])
    單名 = {n for s in 式 if len(s) == 1 for n, _ in s}
    if any((q['名'] in 單名 and _鍵(p[q['i']]) == 問鍵 for q in qs)):
        return {'status': '拒', 'reason': '合段鏈：單段就是所求那一格（題目已給總數）'}
    if not 單段 and (not any((q.get('i') in 可省 for q in qs))):
        return {'status': '拒', 'reason': '合段鏈：沒用上任何放寬（交回量綱鏈）'}
    分2 = _分法([dict(q, 值=F(L.質[j % len(L.質)])) for j, q in enumerate(qs)], 目標, 可省, 准單段)
    if not 分2 or len({v2 for v2, _ in 分2}) != 1 or sorted(分2[0][1]) != sorted(式):
        return {'status': '拒', 'reason': '合段鏈：換數字後分法變了（湊巧）'}
    出處 = {q['值'] for q in qs}
    for q in 原:
        for a in q.get('參數', []):
            if isinstance(a, dict):
                G7._數們(a, 出處)
    if (漏 := (L.原文數(原) - 出處)):
        return {'status': '拒', 'reason': f'合段鏈：原文有數沒寫成事實（{sorted(漏)[:3]}）'}
    if (why := L.沒用到有數事實(p)):
        return {'status': '拒', 'reason': '合段鏈：' + why}
    if v <= 0 or v.denominator != 1:
        return {'status': '拒', 'reason': '合段鏈：非整數或非正'}
    return {'status': 'ok', 'value': str(v), '式': [list(s) for s in 式], '用了': len(qs), '放寬': '＋'.join((n for n, b in (('可省', any((q.get('i') in 可省 for q in qs))), ('單段', 單段)) if b))}
