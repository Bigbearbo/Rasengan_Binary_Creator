# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '共用線_同一堆.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(詞們, key=len, reverse=True)) + ')'
_十 = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_數 = '(?:\\d+|' + '|'.join(_十) + ')'
_數們 = re.compile('\\d+(?:\\.\\d+)?(?:/\\d+)?|\\b(?:' + '|'.join(_十) + ')\\b', re.I)
_人 = '[A-Z][a-z]+'
_合 = re.compile(f"\\b{_或(_表['合計'])}\\b", re.I)
_時 = re.compile(f"\\b{_或(_表['時段'])}\\b", re.I)
_倍 = re.compile(f"\\b(?P<倍>{_或(_表['倍'])}|(?P<n>\\d+|{'|'.join(_十)}) times) (?:as (?:many|much)(?: [a-z]+)?|that (?:many|much|number|amount)|the (?:number|amount)|the same (?:number|amount)|it|this)\\b|\\b(?P<倍二>doubled|tripled) (?:that|it|the (?:number|amount))\\b", re.I)

def _值(w: str) -> F:
    return F(w) if w[0].isdigit() else F(_十.index(w.lower()) + 1)

def _其中(句們: list[str]) -> tuple | None:
    import 共用線
    問 = re.match('^How many (?P<形>[a-z]+ )??(?P<物>[a-z]+) (?:are|were|(?:does|do|did) (?P<主>[A-Z][a-z]+|the [a-z]+) have) (?P<餘>.*)\\?$', 句們[-1])
    if not 問 or not _合.search(問['餘']) or re.search('\\b(?:left|not|now|remain[a-z]*|more|of|without)\\b', 問['餘']):
        return None
    if re.search('[a-z]', re.sub(f'\\b(?:{_合.pattern[2:-2]}|(?:in|on|at|inside) (?:the|this|that|his|her|their) [a-z]+(?: [a-z]+)?|in)\\b', '', 問['餘'].lower())):
        return None
    身 = [x for s in 句們[:-1] for x in re.split(f', (?={_數} of (?:whom|which) )', s)]
    身 = [s if s.endswith('.') else s + '.' for s in 身]
    全 = re.match(f"^(?:There (?:are|were) |[A-Z][a-z' ]*? (?:has|have|had|holds?|contains?) )(?P<w>{_數}) (?P<形>[a-z]+ )??(?P<物>[a-z]+)(?: (?:on|in|at|under|inside) [a-z ]+)?\\.$", 身[0])
    if not 全 or 共用線._單數(全['物']) != 共用線._單數(問['物']) or len(身) < 2 or (全['形'] and 全['形'].strip() not in 句們[-1]):
        return None
    if 問['形'] and 問['形'].strip() != (全['形'] or '').strip():
        return None
    if 問['主'] and (not re.match(f"{問['主']} (?:has|had|have)\\b", 身[0], re.I)):
        return None
    W, 物 = (_值(全['w']), re.escape(全['物']))
    有其中 = False
    for s in 身[1:]:
        數 = _數們.findall(s)
        if not 數:
            if re.search('\\b(?:gives?|gave|takes?|took|adds?|added|buys?|bought|los[et]s?|sells?|sold|eats?|ate|all|half|some|removes?d?|twice|times|as many|more|fewer|another|other|has|have|had|puts?|gets?|got|finds?|found|makes?|made)\\b', s):
                return None
            continue
        有其中 = True
        中 = re.findall(f'\\b({_數}) of (?:them|these|those|whom|which|the {物}|the)\\b', s, re.I)
        動 = re.search(f"\\b{_或(_表['靜態'])}\\b", s, re.I)
        if len(中) != len(數) or not 動 or any((_值(x) > W for x in 中)) or re.search('\\b(?:lost|sold|broken|gone|removed|eaten|taken|given|stolen|missing|added|thrown)\\b', s):
            return None
    if not 有其中:
        return None
    return (W, f"{全['w']} 個裡的一部分，不另外加")

def _兩段(句們: list[str]) -> tuple | None:
    import 共用線
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    倍們 = list(_倍.finditer(身))
    問段 = {w.lower() for w in _時.findall(問)}
    if not re.match('^How (?:many|much)\\b', 問) or len(倍們) != 1 or (not (_合.search(問) or 問段)) or re.search('\\b(?:more|fewer|less|left|each|per|average|than|will|would|plans?|wants?|remain[a-z]*)\\b', 身 + ' ' + 問):
        return None
    倍 = 倍們[0]
    k = _值(倍['n']) if 倍['n'] else F(_表['倍'][(倍['倍'] or 倍['倍二']).lower()])
    餘 = 身[:倍.start()] + ' ⋯ ' + 身[倍.end():]
    數 = _數們.findall(餘)
    段 = {x.lower() for x in _時.findall(身)}
    人 = {w for w in re.findall(f'\\b{_人}\\b', 身) if not re.search(f"^(?:{_或(_表['時段'])}|This|Last|The|She|He|They|On|In|Then|It|Yesterday|Today|Next)$", w, re.I)}
    if len(數) != 1 or len(段) != 2 or len(人) != 1 or _數們.search(re.sub('\\b(?:the|both|these) two\\b', '', 問)):
        return None
    n, 同句 = (_值(數[0]), '.' not in re.sub('\\d\\.\\d', '', 餘[餘.index(數[0]):餘.index('⋯')]) if 餘.index(數[0]) < 倍.start() else None)
    if 同句 is None:
        return None
    句 = next((s for s in 句們[:-1] if 倍[0] in s))
    比於 = re.search(f'\\bas (?:in |on )?({_時.pattern})', 句[句.index(倍[0]) + 3:], re.I)
    if 同句 and 比於:
        大, 小, 大段 = (n, n / k, None)
    else:
        大, 小 = (n * k, n)
        剩 = 句[:句.index(倍[0])] * (not 同句) + re.sub(f'\\bas (?:in |on )?{_時.pattern}', '', 句[句.index(倍[0]) + len(倍[0]):], flags=re.I)
        大段 = next((w.lower() for w in _時.findall(剩)), None)
    動們 = re.findall('\\b(?:[Ss]he|[Hh]e|[Tt]hey|' + next(iter(人)) + ') ([a-z]+)', 身 + ' ' + 問)
    import 詞形
    if len({詞形.動詞原形(v) or v for v in 動們 if v not in ('doubled', 'tripled')}) > 1:
        return None
    if len(問段) == 1 and (not _合.search(問)):
        if 大段 is None or not 問段 <= 段:
            return None
        return (大 if 問段 == {大段} else 小, f'{n} 和它的 {k} 倍，只問一段')
    return (大 + 小, f'兩段：{共用線._寫(大)} ＋ {共用線._寫(小)}')

def _年齡(句們: list[str], 解) -> dict | None:
    import 共用線
    身 = re.sub('(\\d+) years old\\b', '\\1', ' '.join(句們[:-1]))
    名 = list(dict.fromkeys((w for w in re.findall(f'\\b{_人}\\b', 身) if w not in ('The', 'Their', 'Together', 'If', 'They', 'He', 'She', 'In', 'There'))))
    差 = re.search('\\b(?:age difference|difference (?:in|between)[^.]*?ages?|ages? (?:differ|difference)|ages?\\b[^.]*\\bdiffer by|years apart)\\b|\\bolder than\\b|\\byounger than\\b', 身, re.I)
    小 = re.search(f'\\b(?P<甲>{_人})(?: being| is| was)?(?: the)? (?P<向>younger|older|elder)\\b', 身)
    合句 = [s for s in 句們[:-1] if re.search('\\b(?:add up|sum|total|combined|together)\\b', s, re.I)]
    問 = re.match(f"^(?:What is (?P<a>{_人})'s (?:age|current age)|How old is (?P<b>{_人})|What is the age of (?P<c>{_人}))(?: now| today)?\\?$", 句們[-1])
    if len(名) != 2 or not (差 and 小 and 問) or len(合句) != 1 or re.search('\\b(?:ago|will|twice|times|after|in \\d+ years)\\b', 身):
        return None
    數合, 數餘 = (_數們.findall(合句[0]), _數們.findall(' '.join((s for s in 句們[:-1] if s != 合句[0]))))
    誰 = 問['a'] or 問['b'] or 問['c']
    if len(數合) != 1 or len(數餘) != 1 or 誰 not in 名 or (小['甲'] not in 名):
        return None
    別 = next((x for x in 名 if x != 小['甲']))
    大, 小名 = (別, 小['甲']) if 小['向'].lower() == 'younger' else (小['甲'], 別)
    代 = {大: 'Ann', 小名: 'Ben'}
    子 = f'Ann and Ben have {數合[0]} dollars in total. Ann has {數餘[0]} more dollars than Ben. How many dollars does {代[誰]} have?'
    r = 解(子) or {}
    if r.get('判') != '答' or not re.fullmatch('\\d+(?:[./]\\d+)?', str(r.get('答'))):
        return None
    return 共用線._成(r, F(str(r['答'])), '年齡差', 子)

def _硬幣(句們: list[str]) -> tuple | None:
    import 共用線
    問 = re.match('^(?:How many (?P<分>cents)|How much money) (?:(?:does|do|did) (?:[A-Za-z]+) have|(?:are|is) (?:there|in (?:the|his|her) [a-z ]+?))(?: in total| altogether| in all)?(?:, in (?P<單>cents|dollars))?\\?$', 句們[-1])
    身 = ' '.join(句們[:-1])
    if not 問 or re.search(_表['花掉'], 身, re.I):
        return None
    幣 = re.findall(f'\\b({_數}|an?) (quarters?|dimes?|nickels?|penn(?:y|ies))\\b', 身, re.I)
    數 = [x for x, _ in 幣 if x.lower() not in ('a', 'an')]
    if not 幣 or len(_數們.findall(身)) != len(數):
        return None
    分 = sum(((F(1) if x.lower() in ('a', 'an') else _值(x)) * _表['硬幣'][共用線._單數(y.lower())] for x, y in 幣))
    return (分 if 問['分'] or 問['單'] == 'cents' else 分 / 100, '＋'.join((f'{x} {y}' for x, y in 幣)))
_成數 = re.compile(f'(?P<百>\\d+(?:\\.\\d+)?)%|(?P<子>{_數}) (?P<母>halves|thirds?|fourths?|quarters?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b|(?P<分>\\d+/\\d+)|\\b(?:one |a )?(?P<半>half|third|quarter|fourth|fifth)\\b', re.I)
_母 = {'hal': 2, 'thi': 3, 'fou': 4, 'qua': 4, 'fif': 5, 'six': 6, 'sev': 7, 'eig': 8, 'nin': 9, 'ten': 10}

def _幾成(m) -> F:
    if m['百']:
        return F(m['百']) / 100
    if m['分']:
        return F(m['分'])
    return F(1, _母[m['半'][:3].lower()]) if m['半'] else _值(m['子']) / _母[m['母'][:3].lower()]

def _座位(句們: list[str]) -> tuple | None:
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    空, 滿 = (re.compile(f"\\b{_或(_表['空'])}\\b", re.I), re.compile(f"\\b{_或(_表['滿'])}\\b", re.I))
    問物 = re.match('^How many (?:(?:empty|free|open|available|vacant|unoccupied|occupied|taken|filled) )?(?P<物>[a-z]+) (?:are|were|remain)\\b', 問)
    if not 問物 or bool(空.search(問)) == bool(滿.search(空.sub(' ', 問))) or _數們.search(問) or re.search('\\b(?:more|fewer|than|each|per|before|if|at first|originally|initially|(?:at|in) the (?:start|beginning))\\b', 問):
        return None
    物 = re.escape(問物['物'])
    全 = re.search(f'\\b(?:has|have|had|with|are|were|holds|contains) (?P<w>\\d+) (?:[a-z]+ )?{物}\\b', 身)
    if not 全:
        return None
    地 = {x.lower() for x in re.findall('\\b(?:in|on|at|inside) (?:the|this|that|another|an?) ([a-z]+)\\b', 身 + ' ' + 問) if x.lower() not in ('next', 'stop', 'station', 'first', 'end', 'beginning', 'row', 'morning', 'afternoon', 'evening', 問物['物'])}
    主 = re.match('^(?:An?|The|One) ((?:[a-z]+ )*?[a-z]+) (?:has|had|holds|with)\\b', 身)
    if len(地 | ({主[1].split()[-1]} if 主 else set())) > 1 or re.search('(?i)\\b(?:last|yesterday|earlier|ago|tomorrow|usually)\\b', 身):
        return None
    日 = lambda s: set(re.findall('\\b(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day\\b', s))
    if len(日(身)) > 1 or (日(身) and 日(身) != 日(問)):
        return None
    W, 有人, 說 = (F(全['w']), None, [])
    餘 = 身[:全.start()] + ' ⋯ ' + 身[全.end():]
    for 段 in re.split('[.;]\\s*|,? (?:and|(?<![Aa]ll )but|while) |, ', 餘):
        成, 數 = (_成數.search(段), _數們.findall(_成數.sub(' ', 段)))
        if not 成 and (not 數):
            if re.search('\\b(?:some|several|few|many|double[sd]?|twice)\\b', 段):
                return None
            continue
        if len(數) + bool(成) != 1 or re.search('\\b(?:each|per|every|more than|times|rows?|who|if)\\b', 段):
            return None
        甲, 乙 = (空.search(段), 滿.search(空.sub(' ', 段)))
        走, 來 = (re.search(f'\\b{_或(_表[k])}\\b', 段, re.I) for k in ('走掉', '進來'))
        if 有人 is None:
            if bool(甲) == bool(乙) or 走 or 來 or (成 and (not re.search(f'\\bof (?:the|its|them|these|those|all)\\b', 段))):
                return None
            k = W * _幾成(成) if 成 else _值(數[0])
            if re.search('(?i)\\ball (?:but|except(?: for)?)\\b', 段):
                k = W - k
            有人 = W - k if 甲 else k
        else:
            if bool(走) == bool(來) or 甲 or 乙 or (not 數):
                return None
            有人 += _值(數[0]) * (-1 if 走 else 1)
        說.append(段.strip())
    if 有人 is None or 有人.denominator != 1 or (not 0 <= 有人 <= W):
        return None
    return (W - 有人 if 空.search(問) else 有人, f"{W} 個{問物['物']}，有人的 {有人}")
_量 = re.compile('(?P<數>\\d+(?:\\.\\d+)?(?:/\\d+)?)[- ](?P<單>[a-z]+)')

def _量們(s: str) -> list:
    import 單位換算
    return [(m, F(m['數']), m['單']) for m in _量.finditer(s) if 單位換算.單位(m['單'])]

def _分之前(句們: list[str]) -> tuple | None:
    import 共用線
    import 單位換算
    身, 問 = (' '.join(句們[:-1]), 句們[-1])
    分 = _或(_表['分開'])
    m = re.search(f'\\b(?:before|prior to)\\b[^?]*?\\b{分}\\b', 問, re.I)
    if not m or not re.search('\\b(?:total|how much|combined|altogether|in all|how many|whole)\\b', 問, re.I) or _數們.search(問) or re.search('\\b(?:each|per|left|more|than)\\b', 問):
        return None
    開 = re.search(f'(?:,|\\band\\b|\\bthen\\b|\\.(?!\\d)|\\bbefore\\b)[^.,]*?\\b{分}\\b[^.,]*?\\b(?:into|among|between|in|onto)\\b', 身, re.I)
    前 = 身[:開.start()] if 開 else 身
    量們 = _量們(前)
    if len(量們) < 2 or len(_數們.findall(re.sub(f"^(?:{('two|2' if len(量們) == 2 else 'three|3')}) ", '', 前, flags=re.I))) != len(量們) or (not re.search(f"\\b{_或(_表['混'])}\\b", 前, re.I)) or re.search('\\b(?:each|per|every|spill[a-z]*|los[a-z]*|remov[a-z]*|times|twice|half|more|less)\\b|%', 前):
        return None
    if _量們(re.sub('\\b(?:into|among|between|in|onto) \\d+ [a-z]+', '', 身[len(前):])):
        return None
    要 = next((w for w in re.findall('[a-z]+', 問.lower()) if 單位換算.單位(w)), None) or 量們[0][2]
    倍們 = [1 if 單 == 要 else 單位換算.倍(單, 要) for _, _, 單 in 量們]
    if any((b is None for b in 倍們)):
        return None
    return (sum((n * F(b) for (_, n, _), b in zip(量們, 倍們))), '＋'.join((f'{共用線._寫(n)} {單}' for _, n, 單 in 量們)), 要)

def _幾份量(句們: list[str]) -> tuple | None:
    import 共用線
    import 單位換算
    if len(句們) != 2:
        return None
    身, 問 = (句們[0], 句們[1])
    q = re.match('^How many (?P<單>[a-z]+)\\b(?P<餘>.*)\\?$', 問)
    量們 = _量們(身)
    if not q or not 單位換算.單位(q['單']) or len(量們) != 1 or (len(_數們.findall(re.sub('\\b[Oo]ne\\b', '', 身))) != 1) or re.search('\\b(?:more|less|than|left|total of|altogether hold|minutes?|hours?|days?)\\b|\\$', 身 + 問):
        return None
    份 = re.search(f'\\b(?P<n>{_數}) (?:(?:full|such|of these|of the|of those|identical|equal) )?(?:[a-z]+ ){{0,2}}?(?P<器>[a-z]+s)\\b', q['餘'])
    if not 份 or len(_數們.findall(q['餘'])) != 1 or (not re.search(f"\\b(?:[Aa]n?|[Ee]ach|[Ee]very|[Oo]ne|[Tt]he) [a-z ]*?\\b{re.escape(共用線._單數(份['器']))}\\b", 身)):
        return None
    _, v, 單 = 量們[0]
    b = 1 if 單 == q['單'] else 單位換算.倍(單, q['單'])
    if b is None:
        return None
    n = _值(份['n'])
    return (n * v * F(b), f"{份['n']} {份['器']} × {共用線._寫(v)} {單}", q['單'])

def 答(句們: list[str], 解) -> dict | None:
    import 共用線
    if len(句們) < 2:
        return None
    for 名, 做 in (('其中', _其中), ('兩段', _兩段), ('硬幣', _硬幣), ('座位', _座位), ('分之前', _分之前), ('幾份量', _幾份量)):
        if (r := 做(句們)):
            出 = 共用線._成({}, r[0], 名, r[1])
            if len(r) > 2:
                出['單位'] = r[2]
            return 出
    return _年齡(句們, 解)
