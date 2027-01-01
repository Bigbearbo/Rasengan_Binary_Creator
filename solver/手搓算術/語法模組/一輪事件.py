# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '一輪事件.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(詞們, key=len, reverse=True)) + ')'
_十 = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_序 = {w: i + 2 for i, w in enumerate('second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split())}
_數 = '(?:\\d+(?:\\.\\d+)?|' + '|'.join(_十) + ')'
_第 = '(?:\\d+(?:st|nd|rd|th)|' + '|'.join(_序) + ')'
_每第 = re.compile(f',? ?\\b(?:on |to |for )?(?:every|each) (?P<x>{_第}) (?P<單>[a-z]+)\\b(?: (?:on|in) (?:a|the|his|her) [a-z]+)?,?', re.I)
_每幾有一 = re.compile(f',? ?\\b(?:to )?(?:one|1) (?:in|out of|of|from) every (?P<x>{_數}) (?P<單>[a-z]+)\\b', re.I)
_買送 = re.compile(f'\\b(?:buy|for every) (?P<k>{_數}) (?:(?!you\\b)(?P<單>[a-z]+)\\b ?)?(?:you buy|bought|purchased)?,? ?(?:and |you )*(?:get|gets|receive) (?P<m>{_數})(?: more| (?!free)[a-z]+)? free\\b', re.I)
_買這個打那個 = re.compile(f'\\bbuy (?:an?|{_數})\\b[^.?]*\\bget (?:an?|another|the|{_數})\\b(?! ?(?:%|percent))[^.?]*\\b(?:half|off|price)\\b', re.I)
_做停 = re.compile(f'^(?P<誰>.+?) (?P<甲>[a-z]+)(?: for)? (?P<k>{_數}) (?P<單>[a-z]+?)s?,? (?:and |then )+(?P<乙>[a-z]+)(?: for)? (?P<m>{_數}) (?:(?P<單二>[a-z]+?)s?)\\b(?P<尾>.*)$', re.I)
_錢 = re.compile('\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?')

def _值(w: str) -> F:
    w = w.lower()
    return F(_序[w]) if w in _序 else F(_十.index(w) + 1) if w in _十 else F(re.match('[\\d.]+', w)[0].rstrip('.'))

def _單(w: str) -> str:
    import 共用線
    w = 共用線._單數(w.lower())
    return next((k for k, v in _表['週期單位'].items() if w in v), w)

def _原(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or w.lower()

def _走(一輪, 步: int, 重複: bool=True):
    長 = sum((k for k, *_ in 一輪))
    輪 = 步 // 長 if 重複 else min(1, 步 // 長)
    剩, 尾 = (步 - 輪 * 長, [])
    if 輪 and (not 重複):
        return (輪, [(0, 剩)] if 剩 else [])
    for i, (k, *_) in enumerate(一輪):
        做 = min(k, 剩)
        if 做:
            尾.append((i, 做))
        剩 -= 做
    return (輪, 尾)

def 寫表(一輪, 步: int, 帳: str, 重複: bool=True) -> str:
    import 共用線
    輪, 尾 = _走(一輪, 步, 重複)
    寫 = 共用線._寫
    行 = ['名 人1 = 這一邊 ;', f'名 {帳} = {帳} ; 可分', f't0 量(人1, {帳}, 0)']
    if 輪:
        行 += [f't1 重複({輪}, 移轉(外 -> 人1, {帳}, {k} * {寫(F(加.get(帳, 0)))}))          # 一輪裡的「{名}」{k} 次' for k, 名, 加 in 一輪]
    行 += [f't2 移轉(外 -> 人1, {帳}, {k} * {寫(F(一輪[i][2].get(帳, 0)))})          # 尾巴從頭走：「{一輪[i][1]}」{k} 次' for i, k in 尾]
    return '\n'.join([*行, f'問 人1.{帳}@t{(2 if 尾 else 1)}'])

def 算(一輪, 步: int, 帳: str, 重複: bool=True):
    import 交模擬算
    表 = 寫表(一輪, 步, 帳, 重複)
    r = 交模擬算.算一張表(表)
    return (F(str(r['值'])) if r.get('判') == '答' else None, 表)

def 普通幾個(第幾: int, 總: F, 重複: bool=True) -> F | None:
    if 總.denominator != 1 or 第幾 < 2:
        return None
    return 算([(第幾 - 1, '普通', {'件': 1}), (1, '特殊', {'件': 0})], int(總), '件', 重複)[0]

def _有(名: str, s: str) -> bool:
    return bool(re.search(f'\\b{_或(_表[名])}(?!\\w)', s, re.I))

def _步數(句們, 單: str):
    出 = set()
    for s in 句們:
        for m in re.finditer(f'\\b(?P<n>{_數}|an?|the) (?:(?!more\\b)[a-z]+ )??(?P<w>[a-z]+)\\b', s, re.I):
            w = _單(m['w'])
            if m['n'].lower() in ('a', 'an', 'the'):
                continue
            if w == 單:
                出.add(_值(m['n']))
            elif 單 == 'day' and w == 'week':
                出.add(7 * _值(m['n']))
        if 單 == 'day' and re.search('\\b(?:in|over|during|for) (?:a|one) week\\b', s):
            出.add(F(7))
    return 出.pop() if len(出) == 1 else None

def _找一輪(句們):
    中 = []
    for i, s in enumerate(句們[:-1]):
        if re.search(_表['條件'], s, re.I):
            if _每第.search(s) or _買送.search(s):
                return None
        for 式, 比 in ((_每第, False), (_每幾有一, True)):
            for m in 式.finditer(s):
                中.append((i, int(_值(m['x'])) - 1, 1, _單(m['單']), (s[:m.start()] + ' ⋯ ' + s[m.end():]).strip(), 比))
        if (m := _買送.search(s)):
            句們[i] = re.sub('\\b(?:in|during|under|with|using) an? [\\"\']*⋯[\\"\']* (?:sale|offer|deal|promotion)\\b', '⋯', s[:m.start()] + ' ⋯ ' + s[m.end():]).strip()
            中.append((-1, int(_值(m['k'])), int(_值(m['m'])), m['單'] and _單(m['單']), '⋯ is free', False))
    return 中 if 中 and all((c[1] >= 1 for c in 中)) else None

def _兩種(中, 問, 餘):
    from math import lcm
    if len(中) != 2 or 中[0][3] != 中[1][3] or any((c[5] for c in 中)):
        return None
    帳 = '都沒有' if re.search('\\bneither\\b|\\bnot [^?]*\\beither\\b', 問) else '都有' if re.search('\\bboth\\b', 問) else None
    步 = _步數([*餘, 問], 中[0][3])
    a, b = (中[0][1] + 1, 中[1][1] + 1)
    if not 帳 or not 步 or 步.denominator != 1 or (lcm(a, b) > 400) or (sum((len(re.findall(f'(?<![\\w.]){_數}(?!\\w)', s, re.I)) for s in [*餘, 問])) != 1):
        return None
    輪 = []
    for i in range(1, lcm(a, b) + 1):
        有 = (i % a == 0) + (i % b == 0)
        名 = ('都沒有', '只有一種', '都有')[有]
        if 輪 and 輪[-1][1] == 名:
            輪[-1] = (輪[-1][0] + 1, *輪[-1][1:])
        else:
            輪.append((1, 名, {名: 1}))
    return (輪, 步, 帳, False)

def _做停輪(句們):
    全 = ' '.join(句們[:-1])
    for i, s in enumerate(句們[:-1]):
        m = _做停.match(s.rstrip('.'))
        if m and _單(m['單']) == _單(m['單二']) and _有('再來', 全):
            return (i, m)
    return None

def _每次量(s: str, 單: str):
    m = re.search(f'\\b(?P<動>[a-z]+) (?P<n>{_數}) (?P<物>[a-z-]+)(?: (?:a|per|each|every) ([a-z]+))?', s, re.I)
    if not m or (m[4] and _單(m[4]) != 單):
        return None
    return (_值(m['n']), _單(m['物']), _原(m['動']), bool(m[4]))

def 讀一輪(句們: list[str]):
    import 共用線_價目
    if (m := re.match('If ([^,]+), (how .*)$', 句們[-1])):
        句們 = [*句們[:-1], m[1][0].upper() + m[1][1:] + '.', 'H' + m[2][1:]]
    句們 = list(句們)
    問, 身 = (句們[-1], 句們[:-1])
    if not re.match('^How (?:many|much)\\b', 問) or re.search('\\b(?:left|more|fewer|less|than|each|per|every|average)\\b', 問):
        return None
    if (做 := _做停輪(句們)):
        i, m = 做
        單, 甲, 乙 = (_單(m['單']), _原(m['甲']), _原(m['乙']))
        步 = _步數([s for j, s in enumerate(身) if j != i] + [問], 單)
        q = re.match(f'^How many (?P<單>[a-z]+) (?:does|do|did|will) .+? (?P<動>[a-z]+)\\b', 問)
        餘數 = sum((len(re.findall(f'\\b{_數}\\b', s, re.I)) for j, s in enumerate(身) if j != i)) + len(re.findall(f'\\b{_數}\\b', 問))
        動 = next((v for w in re.findall('[a-z]+', 問) if (v := _原(w)) in (甲, 乙)), None)
        if not q or _單(q['單']) != 單 or (not 步) or (not 動) or (餘數 != 1):
            return None
        return ([(int(_值(m['k'])), 甲, {甲: 1}), (int(_值(m['m'])), 乙, {乙: 1})], 步, 動, False)
    if not (中 := _找一輪(句們)):
        return None
    身 = 句們[:-1]
    if len(中) > 1:
        return _兩種(中, 問, [s for j, s in enumerate(身) if j not in {c[0] for c in 中}])
    if re.search('\\b(?:both|neither|either)\\b', 問):
        return None
    i, 普, 特, 單, 話, 比例 = 中[0]
    別句 = [s for j, s in enumerate(身) if j != i]
    價, 餘 = ({}, [])
    for s in 別句:
        if (p := 共用線_價目._讀標價(s.rstrip('.! '))) is not None:
            價.update(p)
        else:
            餘.append(s)
    if len(價) > 1:
        return None
    if 單 is None or 單 == 'one':
        if not 價:
            return None
        單 = next(iter(價))[-1]
    if 價 and next(iter(價))[-1] != 單:
        return None
    步 = _步數([*餘, 問], 單)
    if not 步 or 步.denominator != 1:
        return None
    數共 = sum((len(re.findall(f'(?<![\\w.]){_數}(?!\\w)', s, re.I)) for s in [*餘, 問]))
    普事, 特事 = ({}, {})
    if 價 or re.search('\\b(?:pay|spend|cost)\\b', 問):
        if not 價:
            內 = re.search(f'\\b{_數} (?:[a-z]+ )?[a-z]+ (?:at|for) (?:\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?) (?:each|apiece)', ' '.join(餘))
            if not 內:
                return None
            p, 數共 = (F(內[1] or 內[2]), 數共 - 1)
        else:
            p = next(iter(價.values()))
        特錢 = _錢.findall(話)
        if _有('半價', 話):
            特價 = p / 2
        elif _有('免費', 話) and (not 特錢):
            特價 = F(0)
        elif len(特錢) == 1 and re.search('\\b(?:costs?|is|for|sells? for)\\b', 話) and (not re.search('\\b(?:off|less|more|discount)\\b', 話)):
            特價 = F(''.join(特錢[0]))
        else:
            return None
        if 數共 != 1:
            return None
        普事, 特事 = ({'錢': p, '付錢的': 1}, {'錢': 特價, '免費的': int(特價 == 0), '付錢的': int(特價 != 0)})
        if re.search('\\b(?:pay|spend|cost|total)\\b', 問) and 問.startswith('How much'):
            return ([(普, '照價', 普事), (特, '特價', 特事)], 步, '錢', False)
        問的 = re.match('^How many (?:free )?(?:[a-z-]+ )??([a-z-]+) (?:are|were|is|was|will|does|do|did|can|free)\\b', 問)
        if 問的 and _單(問的[1]) != 單:
            return None
        if re.search('\\bfree\\b', 問) and 特價 == 0:
            return ([(普, '照價', 普事), (特, '免費', 特事)], 步, '免費的', False)
        return None
    問 = re.sub('^How much(?: money)? (?=(?:does|did|will|do) .*\\b(?:save|earn|make|collect|get)\\b)', 'How many dollars ', 問)
    if re.search('\\$|\\bdollars?\\b', 話) and 'dollars' not in 問:
        return None
    問物 = re.match('^How many (?:free )?(?P<物>(?:[a-z-]+ )??[a-z-]+) (?P<餘>(?:have|has|had|contain|do|does|did|are|were|is|was|will|get|gets|got|receive|receives|received|win|won)\\b.*)\\?$', 問)
    if not 問物:
        return None
    問單, 句 = (_單(問物['物'].split()[-1]), ' '.join(餘))
    送 = re.search(f"\\b(?:{_或(_表['得到'] + _表['給'])}) (?P<n>an?|{_數}) (?:free )?(?P<物>(?:[a-z]+ )??[a-z]+)\\b", 話, re.I)
    if 送 and 問單 == _單(送['物'].split()[-1]) and (數共 == 1):
        n = F(1) if 送['n'].lower() in ('a', 'an') else _值(送['n'])
        return ([(普, '沒有', {'送': 0}), (特, '送', {'送': n})], 步, '送', 比例)
    if 送 and 問單 == 單 and (數共 == 1) and _有('得到', 問) and re.search(f"\\b{送['物'].split()[-1]}\\b", 問):
        沒 = bool(re.search("\\b(?:not|never|without)\\b|n't\\b", 問))
        return ([(普, '沒有', {'人': 0, '沒': 1}), (特, '有', {'人': 1})], 步, '沒' if 沒 else '人', 比例)
    停 = _有('停', 話)
    每 = next((v for s in [話, *餘] if (v := _每次量(s, 單)) and v[1] != 單 and v[3]), None)
    if 每 and 問單 == 每[1]:
        特量 = None if 停 else next((v for s in [話.replace(f'{每[0]} ', '⋯ ', 1) if _每次量(話, 單) == 每 else 話] if (v := _每次量(s, 單)) and v[1] == 每[1]), None)
        if not 停 and (not 特量) or 數共 != 1 + sum((_每次量(s, 單) == 每 for s in 餘)):
            return None
        return ([(普, 每[2], {'量': 每[0]}), (特, '停' if 停 else 每[2], {'量': 0 if 停 else 特量[0]})], 步, '量', False)
    if 問單 != 單 or 數共 != 1:
        return None
    if 停:
        問停 = _有('停', 問) or re.search('\\b(?:rest|off|closed)\\b', 問)
        做動 = [_原(w) for w in re.findall('[a-z]+', (話 + ' ' + 句).lower())]
        問動 = [_原(w) for w in re.findall('[a-z]+', 問物['餘'].lower()) if _原(w) not in ('do', 'be', 'will', 'in', 'he', 'she', 'they', 'it', 'the')]
        if not 問停 and (not (問動 and (問動[-1] in 做動 or any((v in 做動 for v in 問動)) or 'open' in 問動))):
            return None
        return ([(普, '做', {'做': 1}), (特, '停', {'停': 1})], 步, '停' if 問停 else '做', 比例)
    特形 = re.search('\\b(?:is|are|was|were|has|have|contains?|gets|goes) (?:an? |painted |colou?red )?(?P<形>[a-z]+)\\b', 話)
    if not 特形:
        return None
    形, 尾問 = (特形['形'], 問物['餘'])
    其餘 = re.search('\\b(?:the )?(?:others?|rest|remaining(?: [a-z]+)?) (?:are|is|were) (?:all )?(?:painted |colou?red )?(?P<形>[a-z]+)\\b', 話 + ' ' + 句)
    if re.search(f'\\bnot (?:[a-z]+ )?{形}\\b', 尾問) or (其餘 and re.search(f"\\b{其餘['形']}\\b", 尾問 + ' ' + 問物['物'])):
        帳 = '普'
    elif re.search(f'\\b{形}\\b', 尾問 + ' ' + 問物['物']):
        帳 = '特'
    else:
        return None
    return ([(普, '其他', {'普': 1}), (特, 形, {'特': 1})], 步, 帳, 比例)

def 沒讀懂(句們: list[str]) -> dict | None:
    if not re.match('^How much\\b.*\\b(?:pay|spend|cost)\\b', 句們[-1]):
        return None
    for s in 句們[:-1]:
        if re.search(f'\\b{_第} [a-z]+\\b', s, re.I) and (_有('免費', s) or _有('半價', s)) or _買送.search(s) or _買這個打那個.search(s):
            return {'判': '拒', '答': None, '因': f'【規則守門】第幾個才特殊，這句還讀不懂：{s}', '表': '', '類': '規則守門', '來源': '一輪事件'}
    return None

def 答(句們: list[str]) -> dict | None:
    import 共用線
    if len(句們) < 2 or not (讀 := 讀一輪(句們)):
        return None
    一輪, 步, 帳, 比例 = 讀
    if 比例 and 步 % sum((k for k, *_ in 一輪)):
        return None
    值, 表 = 算(一輪, int(步), 帳)
    if 值 is None:
        return None
    出 = 共用線._成({}, 值, '一輪事件', '一輪＝' + '、'.join((f'{名}×{k}' for k, 名, _ in 一輪)) + f'，照順序走 {int(步)} 個')
    出['表'] = f"{表}\n{出.get('表') or ''}"
    return 出
