# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
from fractions import Fraction as F
import 規則語言

def 開():
    try:
        import 引擎請求開關 as 請求開關
        v = 請求開關.取('事件框架_時點位移')
    except Exception:
        v = None
    if v is None:
        v = os.environ.get('事件框架_時點位移')
    return str(v) not in ('0', 'False', 'false')
_N = '\\d+(?:\\.\\d+)?'
_主 = '(?:(?i:the|his|her|their|my|a|an) [a-z]+|[A-Z][a-z]+)'
_數詞 = {'twice': '2 times', 'thrice': '3 times'}

def _年齡帳():
    import 概念詞
    d = (概念詞.節點們().get('量·年齡') or {}).get('槽位對應') or {}
    return (d.get('帳', 'age'), F(str(d.get('率', '1'))), d.get('每', 'year'))

def 正規(q):
    if not 開():
        return q
    齡 = 規則語言.編譯('量·年齡')
    名 = 規則語言.編譯('量·年齡·名詞')
    倍 = 規則語言.編譯('量·年齡·倍')
    差 = 規則語言.編譯('量·年齡·差')
    if not re.search('(?i)\\b(?:' + 齡 + '|' + 倍 + '|' + 差 + ")\\b|'s " + 名 + '\\b', q):
        return q
    帳 = _年齡帳()[0]
    現 = 規則語言.編譯('時點·現在')
    s = q
    for a, b in _數詞.items():
        s = re.sub('(?i)\\b' + a + '\\b', b, s)
    import 事件框架 as 框
    s = re.sub('(?i)\\b(?:' + '|'.join(框._數詞) + ')\\b(?= (?:times|years?)\\b)', lambda m: str(框._數詞[m.group(0).lower()]), s)
    s = re.sub('(' + _主 + ")['’]s " + 名 + ' (?:is|was) (?:(?:' + 現 + ') )?(' + _N + ')\\b(?! times)(?: ' + 齡 + '\\b)?', lambda m: f'{m.group(1)} has {m.group(2)} {帳}', s)
    s = re.sub('(' + _主 + ")['’]s " + 名 + ' (is|was|be|will be)\\b', '\\1 \\2', s)
    s = re.sub('\\b(\\d+(?:\\.\\d+)?|\\d+/\\d+) times (' + _主 + ")['’]s " + 名 + '\\b', '\\1 times as old as \\2', s)
    s = re.sub('\\b(' + _主 + ') (?:is|was|be) (?:(?:' + 現 + ') )?(' + _N + ') ' + 齡 + '\\b(?: (?:' + 現 + ')\\b)?', lambda m: f'{m.group(1)} has {m.group(2)} {帳}', s)
    s = re.sub('\\b(' + _主 + ') (?:(?:' + 現 + ') )?(' + _N + ') ' + 齡 + '\\b', lambda m: f'{m.group(1)} has {m.group(2)} {帳}', s)
    s = re.sub('\\b(' + _主 + ') (?:is|was|be) (?:(?:' + 現 + ') )?(\\d+(?:\\.\\d+)?|\\d+/\\d+) times (?:' + 倍 + ') ', lambda m: f'{m.group(1)} has {m.group(2)} times as much {帳} as ', s)
    號 = 規則語言.值('量·年齡·差', '正負')
    s = re.sub('\\b(' + _主 + ') (?:is|was|be) (?:(?:' + 現 + ') )?(' + _N + ') years? (' + 差 + ') than ', lambda m: f"{m.group(1)} has {m.group(2)} {('more' if int(號.get(m.group(3).lower(), 1)) > 0 else 'fewer')} {帳} than ", s)
    return s

def 問(R, 句):
    if not 開():
        return None
    import 事件框架 as 框
    s = 句.strip().rstrip('?').strip()
    import 概念詞
    for 節 in ('時點·位移未知·之前', '時點·位移未知'):
        m = re.match('(?i)^(?P<w>' + 規則語言.編譯(節) + ')\\b,? (?P<r>.+)$', s)
        if m:
            break
    else:
        return None
    向 = int((概念詞.節點們()[節].get('槽位對應') or {}).get('向', '1'))
    單 = 框._單(re.search('(?i)how many ([a-z]+)', m.group('w')).group(1))
    子 = re.match('(?i)^(?:will|would|was|were|did|does|do|is|are|has|had|have) (?P<s>' + _主 + "(?:['’]s [a-z]+)?) (?:(?P<v>be|have|has|had) )?(?P<r>.+)$", m.group('r'))
    if not 子:
        raise 框.讀不出('時點位移：問句的比較子句讀不出', m.group('r').split())
    v = (子.group('v') or 'be').lower()
    述 = f"{子.group('s')} {('is' if v == 'be' else 'has')} {子.group('r')}"
    述 = 正規(述)
    W = R.W
    for 名, 號 in sorted(R.名表.items(), key=lambda kv: -len(kv[0])):
        述 = re.sub('(?i)\\b(?:the|his|her|their|my) ' + re.escape(名) + '\\b', 號, 述)
    述 = R.代號(框._正規(述))
    帳物, 率, 每 = _年齡帳()
    x名 = 'x:時點位移'
    視, 動 = ({}, False)
    for (p, y), f in W.帳.items():
        d = F(0)
        if y == 帳物 and 框._單(每) == 單:
            d = 率
        for c, y2, r, u in W.率:
            if c == p and y2 == y and (u == 單):
                d += r
        視[p, y] = 框._加(f, {x名: d * 向}) if d else f
        動 = 動 or bool(d)
    if not 動:
        raise 框.讀不出(f'時點位移：沒有隨 {單} 變的帳')
    原帳 = W.帳
    W.帳 = 視
    方程數 = len(W.方程)
    try:
        R.句(述, 原=句)
    finally:
        R.W.帳 = 原帳
    if len(R.W.方程) <= 方程數:
        raise 框.讀不出('時點位移：比較子句沒寫成方程')
    R.W.事件[-1]['屬性'] = f"時點位移（{('+' if 向 > 0 else '−')}x {單}）"
    return ({x名: F(1)}, 單, False)
