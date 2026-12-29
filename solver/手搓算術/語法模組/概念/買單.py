# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
我 = '買單'
_元 = '(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ](?P<分>dollars?|cents?)\\b)'
_論 = '(?: ?(?:each|apiece|a piece)\\b| (?:per|a|an|for each|for every|for one|for an?|/) (?P<論>[a-z]+)\\b)'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    return {k: '(?:' + '|'.join(v) + ')' for k, v in 載入.表('概念/買單.json').items() if k != '說明'}

def _有(格: str, 文: str):
    return re.search(f'(?i)(?<![a-z]){字表()[格]}(?![a-z])', 文)

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

@lru_cache(None)
def _賣家大類() -> tuple:
    import 載入
    return (*載入.表('概念/一進一出.json')['賣東西的地方'], 'building', 'establishment', 'facility', 'institution', 'organization', 'person')

@lru_cache(None)
def _是賣家(詞: str) -> bool:
    from 大類小類 import 屬於
    w = _幹(詞)
    return any((w == 類 or 屬於(w, 類) for 類 in _賣家大類()))

def _名(字: str) -> tuple:
    import 單位換算
    論 = ''
    if (m := re.match("(?i)^([a-z]+) of ([a-z' -]+)$", 字.strip())):
        論, 字 = (_幹(m[1]), m[2])
        if 論 == 'dozen':
            論 = ''
    字們 = [w for w in re.findall('[a-z]+', 字.lower()) if w not in ('the', 'a', 'an', 'his', 'her', 'their', 'of', 'same', 'identical', 'new', 'such', 'these', 'those', 'one', 'single', 'more')]
    if not 字們:
        return ('', 論)
    頭 = _幹(字們[-1])
    if not 論 and len(字們) == 1 and 單位換算.單位(字們[0]) and (頭 not in ('ticket',)):
        return ('', 頭)
    return (' '.join([*sorted((_幹(w) for w in 字們[:-1])), 頭]), 論)

def _是單位(w: str) -> bool:
    import 單位換算
    return bool(單位換算.單位(w.lower()))

def _值(m) -> F:
    return F(m['甲'] or m['乙']) / (100 if (m['分'] or '').lower().startswith('cent') else 1)
_樣 = "(?P<名>(?!(?:for|at|and|or|cost|costs|costing|priced|that|which|worth|plus|with|in|on|to|from|come|comes|is|are|each|apiece|of)\\b)[a-z][a-z'-]*(?: (?!(?:for|at|and|or|cost|costs|costing|priced|that|which|worth|plus|with|in|on|to|from|come|comes|came|total|totals|is|are|was|were|each|apiece|of|sells?|together|altogether|does|do|did|will|if|using|when)\\b)[a-z][a-z'-]*){0,2}(?: of (?!(?:equal|the same|which|equally)\\b)[a-z]+(?: (?!(?:for|at|and|or|cost|costs|costing|priced|that|which|worth|plus|with|in|on|to|from|come|comes|came|total|totals|is|are|each|apiece|of)\\b)[a-z]+)?)?)"

def _項(文: str):
    表 = 字表()
    m = re.match(f"(?i)\\s*(?:(?:an? )?(?P<幾>\\d+(?:\\.\\d+)?)|(?P<些>some|several|a few)|(?P<一>an?|one|the|his|her|another))(?: (?P<打>dozens?)(?: of)?)?(?: {表['一樣價']})?(?: {_元})? {表['一樣價']}?\\s*{_樣}", 文)
    if not m:
        return None
    名, 論 = _名(m['名'])
    if not 名:
        return None
    n = None if m['些'] else F(m['幾'] or 1) * (12 if m['打'] else 1)
    單 = _值(m) if m['甲'] or m['乙'] else None
    行 = None
    尾 = m.end()
    if (後 := re.match(f"(?i) {表['一樣價在後']}", 文[尾:])):
        尾 += 後.end()
    elif 單 is None and (後 := re.match(f"(?i),? {表['帶價錢']} (?:only )?{_元}(?P<每>{_論})?", 文[尾:])):
        值, 每 = (_值(後), 後['論'])
        if 每 and _幹(每) == 'doz':
            單 = 值 / 12
        elif 每 and n is None and (not 論) and _是單位(每):
            單, 論 = (值, _幹(每))
        elif 每 and _幹(每) not in (論 or 名.split()[-1], 'one', 'piece', 'item'):
            return None
        elif 後['每'] or n == 1 or re.match('(?i),? each\\b', 文[尾:]):
            單 = 值
        else:
            行 = 值
        尾 += 後.end()
        if 行 is not None and (都 := re.match('(?i) (?:altogether|in all|in total|total)\\b', 文[尾:])):
            尾 += 都.end()
    return (名, 論, n, 單, 行, 尾)

def _項們(文: str) -> tuple:
    出, 起 = ([], 0)
    while True:
        接 = re.match('(?i)\\s*(?:,? (?:and )?(?:together with|along with|as well as|plus|with) |,? and |, )', 文[起:]) if 出 else re.match('', 文)
        if not 接 or not (項 := _項(文[起 + 接.end():])):
            return (出, 文[起:])
        出.append(項)
        起 += 接.end() + 項[5]

def _寫(項們: list, 誰: str) -> list:
    import 螺旋語 as 語
    出 = []
    for 名, 論, n, 單, 行, _ in 項們:
        if 行 is not None:
            出 += [語.行('單價', 名, str(行), str(n), 論)]
        if 單 is not None:
            出.append(語.行('單價', 名, str(單), '1', 論))
        出.append(語.行('單上', 名, '' if n is None else str(n), 論, 誰))
    return 出

def 讀(句: str, 底=None) -> list:
    import 先算再問
    import 拔問
    import 螺旋語 as 語
    from . import 何時一樣
    文 = ' '.join(先算再問.句們(句)).strip()
    文 = re.sub('(?i)\\b(?:a|per|each|every|by the) 12\\b(?![-.]\\w)(?! (?!and\\b|or\\b|for\\b|to\\b|plus\\b)[a-z])', 'per doz', 文)
    文 = re.sub('(?i)\\b(\\d+) (?:dozen|12)(?: of)? (?=[a-z])', lambda m: f'{int(m[1]) * 12} ', 文)
    名們 = 何時一樣.名們(底)
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        return _求(文, 名們)
    if not re.search('\\d', 文):
        return [語.行('不懂', 我, '有折扣、免費那些，不歸這裡', '')] if _有('沒數也要看', 文) else []
    if (m := re.fullmatch(f'(?i)(?:.{{0,30}} )?(?:has|have|had|gets?|got|receives?|received) an? (?:total )?(?:bill|check) (?:of|for) {_元}(?: [a-z ]+)?\\.?', 文)):
        return [語.行('單共', str(_值(m)), '')]
    if _有('不碰', re.sub('(?i)\\bone another\\b', '', 文)):
        return [語.行('不懂', 我, '有折扣、剩下、條件那些，不歸這裡', '')]
    誰 = next((x for x in 名們 if re.match(f'(?i){re.escape(x)}\\b', 文)), '接' if re.match('(?:He|She|They|It)\\b', 文) else '')
    文 = 文.rstrip('. ')
    if (m := re.fullmatch(f"(?i)(?:(?P<前>.+?),? (?:and|then)(?: then)? |(?:he|she|they|[A-Z][a-z]+) )?{字表()['付']} the (?:rest|remainder|remaining money|rest of (?:it|the money)) (?:on|for) (?P<後>.+)", 文)):
        前 = _標價(m['前']) or _買的(m['前'], 誰) if m['前'] else []
        項們, 餘 = _項們(m['後'])
        return [*前, *_寫(項們, 誰)] if 項們 and (not 餘.strip()) and (前 or not m['前']) else [語.行('不懂', 我, '剩下的錢買什麼，沒讀懂', '')]
    文 = re.sub('(?i),? and the (?:rest|remainder) (?:was|is|went|goes) (?:for|to|on) the [a-z ]+$', '', 文)
    if (m := re.fullmatch('(?i)(?P<前>.+?),? and the (?:rest|remainder) (?:was|is|went|goes) (?:for|to|on) (?P<後>\\d.*)', 文)):
        前, (項們, 餘) = (_標價(m['前']) or _買的(m['前'], 誰), _項們(m['後']))
        return [*前, *_寫(項們, 誰)] if 前 and 項們 and (not 餘.strip()) else [語.行('不懂', 我, '剩下的錢買什麼，沒讀懂', '')]
    if (行 := _標價(文)) or (行 := _總價句(文, 誰)) or (行 := _買的(文, 誰)):
        return 行
    return [語.行('不懂', 我, '有一個數不知道是單子上的哪一格', '')]

def _標價(文: str) -> list:
    import 螺旋語 as 語
    表, 出 = (字表(), [])
    if (m := re.match(f"(?i)(?:an?|each|the|one) (?P<物>[a-z]+(?: [a-z]+)?) {表['是價錢']} (?P<餘>.*\\$? ?\\d.* for .*)$", 文)):
        段們 = [re.fullmatch(f'(?i){_元} (?:for|per) (?:an?|each|every|one)?\\s*(?P<人>[a-z]+(?: [a-z]+)?)', x) for x in re.split('(?i), and |, | and ', m['餘'])]
        if len(段們) > 1 and all(段們):
            return [語.行('單價', _名(x['人'])[0], str(_值(x)), '1', '') for x in 段們]
    for 段 in re.split('(?i); |,? (?:and|but|while) (?=(?:an? |each |the |one |\\d+ )?(?:[a-z-]+ ){1,3}(?:costs?|sells?|is|are|for) )|, (?=(?:an? |each |the |one |\\d+ )?(?:[a-z-]+ ){1,3}(?:costs?|sells?|is|are) )', 文):
        段 = re.sub('(?i)^(?:at (?:the|a) [a-z ]+?, |in (?:the|a) [a-z ]+?, )', '', 段)
        m = re.fullmatch(f"(?i)(?:(?P<頭>an?|each|every|one|the|\\d+) )?(?P<物>(?!total|bill)[a-z][a-z'-]*(?: (?!of\\b)[a-z'-]+)??(?: of [a-z]+)?)(?: each)? {表['是價錢']} {_元}(?P<每>{_論})?", 段)
        店 = re.fullmatch('(?i)(?:an?|the) (?:[a-z]+ )?(?P<店>[a-z]+) (?:sells?|charges?) (?P<餘>.+)', 段)
        if 店 and _是賣家(店['店']) and (項 := re.fullmatch(f"(?i)(?P<物>[a-z][a-z'-]*(?: [a-z'-]+)??) (?:for|at) {_元}(?P<每>{_論})?", 店['餘'])):
            m, 頭 = (項, '')
        elif m:
            頭 = (m['頭'] or '').lower()
        if not m and (份 := re.fullmatch(f"(?i)(?P<物>[a-z][a-z'-]*(?: [a-z'-]+)??) (?:are|cost|sell(?: at)?|are sold(?: at)?|come) (?P<幾>\\d+) for {_元}", 段)):
            出.append(語.行('單價', _名(份['物'])[0], str(_值(份)), 份['幾'], ''))
            continue
        if not m:
            return []
        名, 論 = _名(m['物'])
        每 = _幹(m['論']) if m['論'] else ''
        if not 名 or _有('總價叫', m['物']):
            return []
        份 = F(12) if 每 == 'doz' else F(頭) if 頭.isdigit() and (not m['每']) else F(1)
        if 頭.isdigit() and m['每'] and (份 == 1):
            出 += [語.行('單價', 名, str(_值(m)), '1', 論), 語.行('單上', 名, 頭, 論, '')]
            continue
        if 頭 == '' and (not m['每']) and (not re.search('s$', m['物'])) or (頭 == 'the' and re.search('s$', m['物']) and (not m['每'])):
            return []
        出.append(語.行('單價', 名, str(_值(m)), str(份), 論 or (每 if 每 not in ('doz', 名.split()[-1], 'one', 'piece', 'item') else '')))
    return 出

def _總價句(文: str, 誰: str) -> list:
    import 螺旋語 as 語
    表 = 字表()
    共 = f"(?: {表['一共']})?"
    if (m := re.fullmatch(f"(?i)(?:the|her|his|their|[a-z']+'s) (?:[a-z]+ )?{表['總價叫']}(?: (?:for|of) [a-z ]+)? {表['一共是']} {_元}{共}", 文)):
        return [語.行('單共', str(_值(m)), 誰)]
    if (m := re.fullmatch(f"(?i)(?:they|he|she|it|together,? they|all of them|[A-Z][a-z]+|the [a-z]+) (?:{表['付']}|{表['一共是']}) (?:a total of )?{_元}(?: {表['一共']}| at (?:the|a) [a-z ]+| for (?:everything|all of them|them all))?", 文)):
        return [語.行('單共', str(_值(m)), 誰)] if re.search(f"(?i)a total of|{表['一共']}|everything|{表['付']}", 文) else []
    項們, 餘 = _項們(文)
    if 項們 and (m := re.fullmatch(f"(?i)(?: together)?,? {表['一共是']} (?:a total of )?{_元}{共}", 餘)) and (len(項們) > 1 or (項們[0][2] != 1 and 項們[0][3] is None)):
        return [*_寫(項們, 誰), 語.行('單共', str(_值(m)), 誰)]
    if (m := re.match(f"(?i)(?:.{{0,30}}?) ?{表['付']} (?:a total of )?{_元}(?: {表['一共']})? (?:for|on|to buy) ", 文)):
        項們, 餘 = _項們(文[m.end():])
        if 項們 and re.fullmatch(f"(?i)(?: {表['一共']})?(?: at (?:a|the) [a-z ]+)?", 餘) and (not re.search('\\d', 文[:m.start()])) and (not (len(項們) == 1 and 項們[0][4] is not None)):
            return [*_寫(項們, 誰), 語.行('單共', str(_值(m)), 誰)]
    return []

def _為(餘: str) -> str:
    m = re.search('(?i) for ((?:[a-z]+(?:, | and |, and | ))*[a-z]+s)$', 餘)
    return m[1] if m else ''

def _買的(文: str, 誰: str) -> list:
    import 螺旋語 as 語
    表 = 字表()
    m = re.match(f"(?i)(?:[^$\\d]{{0,40}}? )?(?:{表['買']}|{表['付']} for|{表['付']}(?= {_元} (?:each|apiece))) ", 文)
    if not m:
        return []
    if (每 := re.fullmatch(f"(?i){_元}(?: each| apiece)(?: for| on)? (?P<後>\\d+ [a-z' -]+)", re.sub(f'(?i)^for ', '', 文[m.end():]))):
        項們, 餘 = _項們(每['後'])
        return _寫([(*項們[0][:3], _值(每), None, 0)], 誰) if len(項們) == 1 and (not 餘.strip()) else []
    項們, 餘 = _項們(文[m.end():])
    if not 項們:
        return []
    if len(項們) > 1 and 項們[-1][4] is not None and all((x[3] is None and x[4] is None for x in 項們[:-1])) and (not 餘.strip()):
        return [*_寫([*項們[:-1], (*項們[-1][:4], None, 0)], 誰), 語.行('單共', str(項們[-1][4]), 誰)]
    if (共 := re.fullmatch(f"(?i),? (?:(?:and )?{表['付']} |paying |for |spending )(?:a total of )?{_元}(?: {表['一共']})?", 餘.replace(f' for {為}', '') if (為 := _為(餘)) else 餘)):
        for 物 in re.split(', and | and |, ', 為) if 為 else ():
            物 = 物 if 物.split()[-1] == 為.split()[-1] else f'{物} {為.split()[-1]}'
            if not any((_是({'物': _名(物)[0]}, x[0]) for x in 項們)):
                項們.append((*_名(物), None, None, None, 0))
        if len(項們) == 1 and (not re.search(f"(?i)a total of|{表['一共']}|pay|paid|spen", 餘)) and (項們[0][3] is None):
            return [語.行('單價', 項們[0][0], str(_值(共)), str(項們[0][2] or 1), 項們[0][1]), *_寫(項們, 誰)] if 項們[0][2] else []
        return [*_寫(項們, 誰), 語.行('單共', str(_值(共)), 誰)]
    return _寫(項們, 誰) if not re.search('\\d', 餘) else []

def _求(文: str, 名們: list) -> list:
    import 螺旋語 as 語
    if _有('問別的', 文):
        return []
    問 = 文.rstrip('? ')
    分 = '分' if re.search('(?i)\\bhow many cents\\b', 問) else '元'
    誰 = next((x for x in 名們 if re.search(f'\\b{re.escape(x)}\\b', 問)), '')
    前 = []
    if (m := re.match(f'(?i)at {_元}(?P<每>{_論}), (?P<餘>.+)$', 問)):
        問, 每 = (m['餘'], _幹(m['論']) if m['論'] else '')
        n = re.search('(?i)\\b(?:of|do|does|for) (.+?)(?: cost)?$', 問)
        項們, 餘 = _項們(n[1]) if n else ([], 'x')
        if len(項們) != 1 or 餘.strip() or 每 not in ('', 'doz', 項們[0][1], 項們[0][0].split()[-1]):
            return []
        return [語.行('單價', 項們[0][0], str(_值(m)), '12' if 每 == 'doz' else '1', 項們[0][1]), *_寫(項們, 誰), 語.行('求單', '共', '', '', 分, 誰)]
    if re.fullmatch(f"(?i)how much (?:does|did|is|was|will) (?:the|his|her|their) {字表()['整頓']}(?: cost)?(?: {字表()['一共']})?", 問):
        return [語.行('求單', '共', '', '', 分, 誰)]
    if (m := re.search('(?i)\\bhow (?:much|many (?:dollars|cents)) (?:does|did|do|is|was|would|will) (?:(?:one|each|a|an|the|a single|every|1)(?: of the)? |the price of (?:one|each|a|an) )(?P<物>[a-z]+(?: [a-z]+)??(?: of [a-z]+)?)(?: cost| sell for)?$|\\b(?:price|cost) (?:of|for|per) (?:(?:one|each|a|an|a single|every|1) )?(?P<物二>[a-z]+(?: [a-z]+)?)$|\\bhow much (?:does|did) (?:he|she|they|[A-Z][a-z]+) pay (?:for (?:each|one)|per) (?P<物三>[a-z]+(?: [a-z]+)?)$', 問)):
        名, 論 = _名(m['物'] or m['物二'] or m['物三'])
        if m['物二'] and re.search('(?i)\\b(?:total|combined)\\b', 問) or (m['物二'] and re.search('s$', m['物二']) and (not re.search('(?i)\\b(?:one|each|per) ', 問))):
            pass
        elif (名 or 論) and (not re.fullmatch(f"(?i){字表()['總價叫']}", m['物'] or m['物二'] or m['物三'])):
            return [語.行('求單', '價', 名, 論, 分, 誰)]
    if (m := re.search(f"(?i)\\b(?:how many|number of) (?!{字表()['錢']}\\b)(?P<物>[a-z]+(?: [a-z]+)??(?: of [a-z]+)?)(?: (?:does|did|do|were|was|are|is|can|could|has|have|will|he|she|they)\\b.*)?$", 問)):
        名, 論 = _名(m['物'])
        return [語.行('求單', '幾', 名, 論, 分, 誰)] if (名 or 論) and (not re.search('\\d', 問)) else []
    if re.search('(?i)\\b(?:do|did|would|will) (?:they|both|both items|all (?:of them|\\d+)|the \\d+(?: items)?|these) cost\\b|\\bcost of (?:both|one of each|all \\d+)\\b|\\bbuy one of each\\b', 問):
        說幾 = re.search('(?i)\\b(?:all|the) (\\d+)\\b', 問)
        return [語.行('求單', '共', '每樣一個', 說幾[1] if 說幾 else '', 分, 誰)]
    if _有('問共', 問):
        m = re.search('(?i)\\b(?:of|for|do|does|would|will|did|on) (?=\\d|an? |one |the )(.+?)(?: cost| come to)?(?: (?:in all|in total|altogether|together))?$', 問)
        if m and (項們 := _項們(m[1]))[0] and (not 項們[1].strip()):
            前 = _寫(項們[0], '') if re.search('\\d', m[1]) else []
            if not 前:
                return []
        elif re.search('\\d', 問):
            return []
        return [*前, 語.行('求單', '共', '', '', 分, 誰)]
    return []

class _不會(ValueError):
    pass

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    try:
        值, 怎 = _算(*(語.取欄(行們, k) for k in ('單價', '單上', '單共')), 語.取欄(行們, '求單')[0])
    except _不會 as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求單', str(值), 怎, 我)]

def _對(名: str, 論: str, 價們: list):
    中 = [d for d in 價們 if d['物'] == 名]
    if not 中 and 名:
        中 = [d for d in 價們 if set(名.split()) < set(d['物'].split()) and (名.split()[-1] == d['物'].split()[-1] or len(名.split()) == 1)] or [d for d in 價們 if set(d['物'].split()) < set(名.split()) and 名.split()[-1] == d['物'].split()[-1]]
    if len({(d['物'], d['多少'], d['幾個一份']) for d in 中}) > 1:
        raise _不會(f'{名} 有兩種價錢，不知道是哪一種')
    if 中 and (中[0]['論'] or 論) and (中[0]['論'] != 論):
        raise _不會(f"{名} 是論 {中[0]['論'] or '個'} 賣的，單子上寫的是 {論 or '個'}")
    return 中[0] if 中 else None

def _算(價們: list, 單們: list, 共們: list, 求: dict) -> tuple:
    if 求['誰'] and 單們 and all((d['誰'] not in ('', '接') for d in 單們)) and (len({d['誰'] for d in 單們}) > 1):
        別人 = {d['物'] for d in 單們 if d['誰'] != 求['誰']}
        單們, 共們 = ([d for d in 單們 if d['誰'] == 求['誰']], [d for d in 共們 if d['誰'] == 求['誰']])
        價們 = [d for d in 價們 if d['物'] not in 別人 or any((_是(d, x['物']) for x in 單們))]
    if 求['物'] == '每樣一個' and (not 單們) and (len(價們) > 1):
        if 求['論'] and F(求['論']) != len(價們):
            raise _不會(f"問 {求['論']} 樣，只說了 {len(價們)} 樣的價錢")
        單們 = [{'物': d['物'], '幾個': '1', '論': d['論'], '誰': ''} for d in 價們]
    誰們 = {d['誰'] for d in [*單們, *共們] if d['誰'] not in ('', '接')} | ({求['誰']} if 求['誰'] else set())
    if len(誰們) > 1:
        raise _不會('不只一個人在買')
    if not 單們 and 求['問'] == '價' and (len(價們) == 1) and _是(價們[0], 求['物'] or 價們[0]['物']) and (not 共們):
        if 求['論'] and 求['論'] != 價們[0]['論']:
            raise _不會(f"價錢是論 {價們[0]['論'] or '個'} 說的，問的是論 {求['論']}")
        return (F(價們[0]['多少']) / F(價們[0]['幾個一份']) * (100 if 求['分或元'] == '分' else 1), '一份的錢 ÷ 一份幾個')
    if not 單們:
        raise _不會('買了什麼、幾個，沒說')
    if len(共們) > 1:
        raise _不會('一共說了兩次')
    合 = {}
    for d in 單們:
        鍵 = (d['物'], d['論'])
        if 鍵 in 合:
            raise _不會(f"{d['物']} 說了兩次，不知道是不是同一批")
        合[鍵] = F(d['幾個']) if d['幾個'] else None
    已, 缺, 式 = (F(0), [], [])
    for (名, 論), n in 合.items():
        價 = _對(名, 論, 價們)
        if 價 and n is not None:
            份 = n / F(價['幾個一份'])
            if F(價['幾個一份']) != 1 and 份.denominator != 1:
                raise _不會(f'{名} 是幾個一份賣的，買的不是整份')
            已 += 份 * F(價['多少'])
            式.append(f"{份}×{價['多少']}")
        else:
            缺.append((名, 論, n, 價))
    if (沒用 := [d['物'] for d in 價們 if not any((_是(d, 名) for 名, _ in 合))]):
        raise _不會(f'{沒用[0]} 說了價錢，沒說買幾個')
    分 = 100 if 求['分或元'] == '分' else 1
    if 求['問'] == '共':
        if 缺:
            raise _不會(f'{缺[0][0]} 一個多少或幾個，沒說')
        if 共們 and F(共們[0]['多少']) != 已:
            raise _不會('一共說了，加起來又不一樣')
        return (已 * 分, ' + '.join(式))
    if not 共們:
        raise _不會('一共多少沒說')
    if len(缺) != 1:
        raise _不會('不知道的不只一格' if 缺 else '每一格都知道了，問的不是單子上的')
    (名, 論, n, 價), 餘 = (缺[0], F(共們[0]['多少']) - 已)
    if 求['物'] and (not _是({'物': 求['物']}, 名)) and (求['物'] != 論) or (not 求['物'] and 求['論'] and (求['論'] != 論)) or 餘 <= 0:
        raise _不會('問的不是缺的那一樣' if 餘 > 0 else '剩下的不夠付')
    if 求['問'] == '價' and n and (not 價):
        return (餘 / n * 分, f"({共們[0]['多少']} − {已}) ÷ {n}")
    if 求['問'] == '幾' and 價 and (n is None):
        幾 = 餘 / F(價['多少']) * F(價['幾個一份'])
        if 幾.denominator != 1 and (not 論):
            raise _不會('算出來不是整個的')
        return (幾, f"({共們[0]['多少']} − {已}) ÷ {價['多少']}")
    raise _不會('問的那一格，題目已經說了，或還差一格')

def _是(價: dict, 名: str) -> bool:
    甲, 乙 = (價['物'].split(), 名.split())
    return bool(甲 and 乙) and (set(甲) <= set(乙) or set(乙) <= set(甲)) and (甲[-1] == 乙[-1] or len(甲) == 1 or len(乙) == 1)

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))
