# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
_數 = '(?:\\d+(?:\\.\\d+)?/\\d+|\\d+(?:\\.\\d+)?|\\.\\d+)'

def _表():
    import 問句讀法
    return 問句讀法.載().get('算式問') or {}

def _值(s: str) -> F:
    s = s.strip()
    if '/' in s:
        a, b = s.split('/')
        return F(a) / F(b)
    return F(s)

def _式(表: dict, s: str):
    s = re.sub('\\s+', ' ', s.strip().rstrip('?.!').strip())
    for 頭 in sorted(表.get('問頭') or [], key=len, reverse=True):
        if s.lower().startswith(頭 + ' '):
            s = s[len(頭) + 1:]
            break
    else:
        return None
    s = re.sub('^(?:the value of )', '', s, flags=re.I)
    m = re.fullmatch(f'({_數})\\s*(?:%|percent) of ({_數})', s, re.I)
    if m:
        return ('百分之', _值(m.group(1)), _值(m.group(2)))
    m = re.fullmatch(f'(\\d+/\\d+) of ({_數})', s, re.I)
    if m:
        return ('分之', _值(m.group(1)), _值(m.group(2)))
    for 運, 詞們 in (表.get('運算詞') or {}).items():
        for w in sorted(詞們, key=len, reverse=True):
            m = re.fullmatch(f'({_數})\\s*{re.escape(w)}\\s*({_數})', s, re.I)
            if m:
                return (運, _值(m.group(1)), _值(m.group(2)))
    for 運, 樣們 in (表.get('名詞式') or {}).items():
        for 樣 in 樣們:
            m = re.fullmatch(re.escape(樣).replace('A', f'({_數})', 1).replace('B', f'({_數})', 1), s, re.I)
            if m:
                return (運, _值(m.group(1)), _值(m.group(2)))
    return None

def 讀(讀者, s: str):
    表 = _表()
    if not 表:
        return '不歸'
    簿 = 讀者.簿
    行們 = []
    t = s.strip()
    m百 = re.fullmatch(f'(?:What|Which) percent(?:age)? of ({_數}) is ({_數})\\s*\\?', t, re.I) or re.fullmatch(f'({_數}) is what percent(?:age)? of ({_數})\\s*\\?', t, re.I)
    m分 = re.fullmatch(f'What fraction of ({_數}) is ({_數})\\s*\\?', t, re.I)
    轉 = None
    for 詞, 型 in (表.get('轉寫詞') or {}).items():
        m = re.fullmatch(f"(?:{'|'.join(map(re.escape, 表.get('轉寫頭') or []))}) ({_數}) (?:as|to|into) (?:an? )?{re.escape(詞)}(?: in (?:its )?(?:simplest|lowest) (?:form|terms))?\\s*[.?!]?", t, re.I)
        if m:
            轉 = (型, _值(m.group(1)))
            break
    式 = None if m百 or m分 or 轉 else _式(表, t)
    if not (m百 or m分 or 轉 or 式):
        return '不歸'
    物 = 簿.物號('數')
    簿.物註[物] = '可分'

    def 開(值, 前='a'):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        簿.量註[名] = '可負'
        return 名
    簿.量名['答'] = None
    簿.量註['答'] = '可負'
    if m百 or m分:
        if m百 and re.match('(?i)what|which', t):
            全, 部 = (_值(m百.group(1)), _值(m百.group(2)))
        elif m百:
            部, 全 = (_值(m百.group(1)), _值(m百.group(2)))
        else:
            全, 部 = (_值(m分.group(1)), _值(m分.group(2)))
        if 全 == 0:
            return '【規則守門】算式問：除以 0'
        a, b, r = (開(部), 開(全), 開(None, 'r'))
        行們.append(('比較', 'W算式', 0, a, b, 物, '倍', r))
        行們.append(('比較', 'W算式答', 0, '答', r, 物, '倍', F(100) if m百 else F(1)))
    elif 轉:
        型, v = 轉
        a = 開(v)
        行們.append(('比較', 'W算式答', 0, '答', a, 物, '倍', F(100) if 型 == '百分' else F(1)))
    else:
        運, x, y = 式
        a, b = (開(x), 開(y))
        if 運 == '加':
            行們.append(('加總', 'W算式', 0, '答', [a, b]))
        elif 運 == '減':
            行們.append(('加總', 'W算式', 0, a, ['答', b]))
        elif 運 == '乘':
            行們.append(('比較', 'W算式', 0, '答', a, 物, '倍', b))
        elif 運 == '除':
            if y == 0:
                return '【規則守門】算式問：除以 0'
            行們.append(('比較', 'W算式', 0, a, '答', 物, '倍', b))
        elif 運 == '百分之':
            行們.append(('比較', 'W算式', 0, '答', b, 物, '倍', x / 100))
        elif 運 == '分之':
            行們.append(('比較', 'W算式', 0, '答', b, 物, '倍', x))
        else:
            return '不歸'
    簿.事實.extend(行們)
    簿.問 = '答'
    return None
