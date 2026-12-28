# -*- coding: utf-8 -*-
import os
import re
import sys
import 英文樣板_A1四十二 as A42

def 全關():
    return '--不要A1四十三' in sys.argv or os.environ.get('A1四十三') == '0'

def _開():
    return '--不要A1四十三族內綁定' not in sys.argv and (not 全關())

def _同1(x, y):
    if x == y:
        return True
    try:
        b = A42._集合().屬於(x, y)
        return b.get('種') == '答' and b.get('值') == 1 and (b.get('方式') != '部分')
    except Exception:
        return False

def _同(x, y):
    return _同1(x, y) or _同1(y, x)
_前可跳 = set('new more other extra additional times as many much fewer less different whole full half the a an'.split())
_虛 = set('are is was were be been being will would can could did does do have has had them it they him her he she us we you i\nits this that these those there'.split())

def _寬物們(st):
    W = A42._詞(st)
    w = [x.lower() for x in W]
    out = []
    for i, x in enumerate(w):
        是數 = re.fullmatch(A42._數, x) is not None
        if not (是數 or x in ('more', 'fewer', 'less') or (x in ('many', 'much') and i and (w[i - 1] == 'as'))):
            continue
        if 是數 and i and (w[i - 1] == '$' or w[i - 1] in A42._境介):
            continue
        run, j = (set(), i + 1)
        while j < len(w) and j < i + 5:
            y = w[j]
            if y in ('of',) and run:
                j += 1
                continue
            if not re.fullmatch('[a-z]+', y) or re.fullmatch(A42._數, y) or W[j][0].isupper() or (y in _虛):
                break
            if y not in A42._停 and y not in A42._非物:
                run.add(A42._單(y))
            elif run or y not in _前可跳:
                break
            j += 1
        if run:
            out.append(frozenset(('$' if a in A42._錢 else a for a in run)))
    return out

def 帳物核(問, 帳句們, 可換=()):
    if not _開():
        return None
    可換 = {A42._單(w) for w in 可換}
    帳句們 = [re.sub('(?i)\\b(?:left|remaining|left over|in all|in total)\\b|\\b\\d+(?:st|nd|rd|th)\\b', ' ', st) for st in 帳句們]
    物 = [a for st in 帳句們 for a in _寬物們(st) if not a <= 可換]
    X = A42.問物(問)
    if X:
        壞 = sorted({'/'.join(sorted(a)) for a in 物 if not any((_同(x, X) for x in a))})
        return f"族內物沒綁：所求 {X}，帳句有 {'、'.join(壞)}" if 壞 else None
    for a in 物[1:]:
        if not any((_同(x, y) for x in a for y in 物[0])):
            return f"族內物沒綁：帳句的物 {'/'.join(sorted(物[0]))}、{'/'.join(sorted(a))} 不一致"
    return None
from fractions import Fraction
import 數詞 as _數詞表
_免 = '(?:free(?: of charge)?|for free|complimentary|at no (?:extra )?(?:cost|charge)|on the house)'
_N = '(\\d+(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'
_詞數 = {**_數詞表.一到(12)}

def _值(x):
    return Fraction(_詞數.get(x.lower(), x))

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': Fraction(v), '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}
_錢增減60 = '\\$|dollars?|cents?|bucks?|pay|pays|paid|paying|fee|fees|delivery|shipping|postage|handling|discount|off|coupon|tax|taxes|tip|tips|charge[sd]?|cost|costs|price|prices|save[sd]?|extra|plus|surcharge|refund|rebate|deposit|total|spend|spent|bill'

def _干擾句60(文, x, X):
    頭 = 文.rfind('.', 0, x.start()) + 1
    尾 = 文.find('.', x.end())
    句 = 文[頭:尾 if 尾 >= 0 else len(文)].strip()
    if re.fullmatch(f"(?:[A-Z][a-z]+|He|She|They)(?:'s [a-z]+)? (?:is|was|are|were|turned|turns) {re.escape(x.group(0))} years? old", 句):
        return True
    if re.search(f'(?i)\\b(?:{_錢增減60})\\b', 句) or '$' in 句:
        return False
    if X and re.search(f"(?i)\\b{re.escape(X.rstrip('s'))}", 句):
        return False
    return True
_長單 = '(?:inch(?:es)?|feet|foot|yards?|miles?|meters?|metres?|centimeters?|centimetres?|millimeters?|kilometers?|cm|mm|m|km|ft|in)'
_縮詞 = '(?:shorter|reduced|decreased|shortened|smaller|less)'

def problem_問長(問):
    return re.search("(?i)^(?:how long is (?:the|its|it)\\b|what (?:is|was) (?:the|its|it'?s) (?:[a-z]+'s )?(?:new |current |final |remaining )?length\\b|what (?:is|was) the (?:[a-z]+ )?[a-z]+'s (?:new |current |final )?length\\b|what (?:is|was) the (?:new |current |final )length of\\b)", 問) is not None
族們 = ()

def 試(q):
    if '--不要A1四十三樣板' in sys.argv or 全關():
        return None
    for 名, f in 族們:
        if f'--不要A1四十三{名}' in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
_代 = {'He', 'She', 'They', 'It', 'We', 'I', 'You'}

def 帳人(問, 主詞們, 帳句們):
    if not _開():
        return None
    名 = {n for n in 主詞們 if re.fullmatch('[A-Z][a-z]+', n) and n not in _代}
    for st in 帳句們:
        名 |= set(re.findall("\\b([A-Z][a-z]+)['’]s\\b", st))
    問2 = re.sub('^\\W*[A-Za-z]+', '', 問)
    名 |= {n for n in re.findall('\\b[A-Z][a-z]+\\b', 問2) if n not in A42._非名}
    return f"族內人沒綁：帳主有 {'、'.join(sorted(名))}" if len(名) > 1 else None
