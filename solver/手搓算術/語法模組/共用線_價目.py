# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '共用線_價目.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(map(re.escape, 詞們), key=len, reverse=True)) + ')'
_錢 = '(?:\\$(?P<元>\\d+(?:\\.\\d+)?)|(?P<元2>\\d+(?:\\.\\d+)?) dollars?)'
_各 = '(?: (?P<各>each|apiece))?'
_物 = '(?P<物>(?:(?!(?:and|for|at|from|with|that|which|he|she|this|last|next|on|in|to|of|each|yesterday|today)\\b)[a-z]+(?:-[a-z]+)* ){0,2}(?!(?:and|for|at|from|this|last|next|on|in|to|of|each|yesterday|today)\\b)[a-z]+(?:-[a-z]+)*?)'
_十 = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_數詞 = '(?:' + '|'.join(_十) + ')'
_容 = '(?:(?:loaf|loaves|bottles?|cans?|cups?|bars?|slices?|pieces?|bags?|boxes|box|packs?|cartons?|jars?|glass|glasses|bunch|bunches|kilograms?|grams?|pounds?|ounces?|liters?|gallons?|quarts?|pints?|yards?|meters?|feet|foot) of )?'
_場景 = re.compile('^(?:(?:At|In|From|On) [^,\\d$]+, |[^\\d$]*?\\b(?:where|which sells|that sells) )(?=\\S)')
_店 = re.compile(f"^(?:An?|The|One) [a-z' ]+? {_或(_表['店賣'])} (?=\\S)", re.I)
_給誰 = '(?:(?:him|her|them|himself|herself|themselves|(?:his|her|their) (?:[a-z]+ )?[a-z]+|(?-i:[A-Z][a-z]+)) )?'
_件 = re.compile(f"^(?:(?P<動>[a-z]+(?: up)?) )?{_給誰}(?P<數>\\d+|{_數詞}|an?|another)(?: (?:more|other))? (?P<容>{_容}){_物}(?: (?:for|at|priced at|costing|that costs?|which costs?) {_錢}{_各})?(?P<尾>{_表['尾']})$", re.I)
_包件 = re.compile(f"^(?:(?P<動>[a-z]+(?: up)?) )?{_給誰}(?P<包>\\d+|{_數詞}|an?) (?P<器>[a-z]+) (?:of|with|containing) (?P<數>\\d+|{_數詞}) {_物}(?P<尾>{_表['尾']})$", re.I)
_不接 = re.compile(_表['不接'], re.I)
_人 = '(?:[A-Z][a-z]+)'
_花問 = re.compile(f"^How much(?: money)? (?:does|did|do) (?P<主>{_人}(?:(?:, {_人})*,? and {_人})?|he|she|they) {_或(_表['花'])}(?P<共> in total| altogether| in all| together)?(?: (?:on|for) (?:everything|all of them|them|the items|(?:the |all the )?(?P<只>(?:[a-z]+ )?[a-z]+s)))?\\?$")
_花問二 = re.compile(f"^How much(?: money)?(?P<更> more)?(?: money)? (?:does|did|do|will|would|must|should) (?P<主>{_人}(?:(?:, {_人})*,? and {_人})?|he|she|they) {_或(_表['花'])}(?P<後>[^?]*)\\?$")
_多少錢問 = re.compile(f"^(?:How much (?:does|did) |What (?:is|was) the (?:cost|price) of )(?:the |his |her |{_人}'s )(?P<物>(?!cost\\b)[a-z]+(?: (?!cost\\b)[a-z]+)?)(?: cost)?\\?$")
_同花 = re.compile(f'^(?:(?P<甲>{_人}) and (?P<乙>{_人})|They)(?: both| each)? (?:spent|spend|paid) (?:the same|an? equal|equal|identical)(?: amounts?)?(?: of money)?$')
_有數 = re.compile(f'\\d|\\$|\\b{_數詞}\\b', re.I)
_非人 = {'The', 'A', 'An', 'Each', 'Every', 'There', 'It', 'One', 'Then', 'This', 'That', 'These', 'Those', 'They', 'He', 'She', 'All', 'Both', 'His', 'Her', 'Their', 'At', 'In', 'On', 'For', 'Later', 'Some'}

def _單(w: str) -> str:
    import 共用線
    w = w.lower().split()[-1]
    return {'loaves': 'loaf'}.get(w) or 共用線._單數(w)

def _鍵(m) -> tuple:
    容 = (m.groupdict().get('容') or '').split()
    return ((_單(容[0]) + ' of',) if 容 else ()) + tuple(m['物'].lower().split()[:-1]) + (_單(m['物']),)

def _元(m) -> F:
    return F(m['元'] or m['元2'])

def _值(w: str) -> F:
    return F(w) if w.isdigit() else F(_十.index(w.lower()) + 1) if w.lower() in _十 else F(1)
_錢們 = re.compile('\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?')

def _讀標價(s: str) -> dict | None:
    if (場 := _場景.match(s)):
        s = s[場.end():]
    if (店 := _店.match(s)):
        s = s[店.end():]
    出 = {}
    for 段 in re.split(',? (?:and|while|but|or) |, ', s):
        錢 = list(_錢們.finditer(段))
        if len(錢) != 1:
            return None
        前, 後 = (段[:錢[0].start()], 段[錢[0].end():])
        各 = bool(re.search('\\b(?:each|apiece|a piece|per piece|every one)\\b', 段, re.I))
        詞們 = [w for w in re.findall("[A-Za-z'-]+|\\d+", 前 + ' ' + 後)]
        if any((w[0].isupper() and i for i, w in enumerate(詞們))):
            return None
        中 = re.sub(f"\\b(?:{'|'.join(_表['標價字'])})\\b", ' ⋯ ', 前, flags=re.I)
        塊 = [x.strip() for x in 中.split('⋯') if x.strip()]
        餘 = re.sub(f"\\b(?:{'|'.join(_表['標價字'])})\\b", ' ', 後, flags=re.I)
        if len(塊) != 1 or 餘.strip() or (not (m := re.fullmatch(f'(?:(?P<冠>an?|one|1|each|every|the) )?(?P<容>{_容}){_物}', 塊[0], re.I))):
            return None
        散 = not m['冠'] and (not m['容']) and re.search('[a-z]s$', m['物']) and re.search('\\b(?:are|cost|sell for|go for)\\b', 前)
        if not (各 or 散 or (m['冠'] or '').lower() in ('a', 'an', 'one', '1', 'each', 'every')) or m['物'].lower().split()[0] in ('total', 'it', 'they'):
            return None
        if (鍵 := _鍵(m)) in 出:
            return None
        出[鍵] = F(錢[0][1] or 錢[0][2])
    return 出 or None
_天然份 = {'loaf of', 'bottle of', 'glass of', 'can of', 'carton of'}

def _對(鍵: tuple, 價: dict) -> tuple | None:
    裝 = lambda k: k[0] if k[0].endswith(' of') else ''
    中 = [k for k in 價 if k[-1] == 鍵[-1] and (裝(k) == 裝(鍵) or (not 裝(k) and 裝(鍵) in _天然份)) and (set(k) - {裝(k)} <= set(鍵) or set(鍵) <= set(k))]
    return 中[0] if len(中) == 1 else None

def _讀(句們: list[str]):
    import 詞形
    原 = lambda w: 'pick up' if w.startswith('pick') and w.endswith('up') else 詞形.動詞原形(w.lower()) or w.lower()
    價, 餘, 同 = ({}, [], False)
    for s in 句們:
        s = s.rstrip('.! ')
        if (p := _讀標價(s)) is not None:
            if set(p) & set(價):
                return None
            價.update(p)
            if (場 := _場景.match(s)):
                餘 += [x + ' are here' if ' and ' in x else x + ' is here' for x in re.findall(f'^{_人} and {_人}(?= (?:are|were|go|went|visit))|^{_人}(?= (?:is|was|goes|went|visits|visited)\\b)', 場[0]) if x.split()[0] not in _非人]
        elif _同花.match(s):
            同 = True
        else:
            餘.append(s)
    買, 前, 全, 自做 = ({}, None, set(), set())
    餘 = [x for s in 餘 for x in _分人(s, 原)]
    for s in 餘:
        頭 = re.match(f'(?:(?:Then|Later|Next|Finally|Yesterday|Today|Also),? )?(?P<主>{_人}(?: and {_人})?)\\b ?', s)
        有數 = bool(_有數.search(s))
        if not 頭 or 頭['主'] in _非人 - {'He', 'She', 'They'}:
            if 有數 or any((原(w) in _表['買'] for w in re.findall('[a-z]+', s))):
                return None
            continue
        for 義, 詞 in _表['換動詞'].items():
            s = s[:頭.end()] + re.sub(f"\\b(?:{'|'.join(詞)})\\b", 義, s[頭.end():])
        主 = 頭['主']
        if ' and ' in 主:
            全 |= set(主.split(' and '))
            if 有數:
                return None
            continue
        if 主 in ('He', 'She', 'They'):
            if not 前 or len(全 | {前}) > 1 or 主 == 'They':
                if 有數:
                    return None
                continue
            主 = 前
        前 = 主
        全.add(主)
        動 = None
        for 段 in re.split(',? (?:and|but) |, ', s[頭.end():]):
            段 = re.sub('^(?:(?:then|later|also|only|just|has|had|was|were|been|already) )+(?=[a-z])', '', 段)
            段 = re.sub('(?<! for) (?:(?:him|her|them)sel(?:f|ves)|on (?:his|her|their) own|too|as well)$', '', 段)
            整, m = (None, _包件.match(段))
            if m and m['器'].lower().rstrip('es') and (_單(m['器']) in _表['包']):
                一, 件 = (_值(m['包']) * _值(m['數']), m)
                整包 = (_單(m['器']) + ' of', _單(m['物']))
                if 整包 in 價 or _對((_單(m['器']),), 價):
                    if 整包 not in 價:
                        return None
                    一, 整 = (_值(m['包']), 整包)
                else:
                    整 = None
            elif (m := _件.match(段)):
                一, 件 = (_值(m['數']), m)
            else:
                if _有數.search(段) or re.search('\\b(?:each|both)\\b', 段) or any((re.search(f'\\b{re.escape(k[-1])}(?:e?s)?\\b', 段) for k in 價)):
                    return None
                if (動詞 := next((原(w) for w in re.findall('[a-z]+', 段)[:1] if 詞形.動詞原形(w)), None)):
                    動 = 動詞
                if 動 in _表['買']:
                    return None
                continue
            動 = 原(件['動']) if 件['動'] else 動
            if 動 is None:
                return None
            if 動 in _表['不是買的'] and _對(_鍵(件), 價):
                自做.add(主)
            if 動 not in _表['買'] or re.search('\\b(?:for free|as (?:a )?gifts?)\\b', 段):
                if '元' in 件.groupdict() and (件['元'] or 件['元2']):
                    return None
                continue
            單價 = None
            if '元' in 件.groupdict() and (件['元'] or 件['元2']):
                if not 件['各'] and 一 != 1:
                    return None
                單價 = _元(件)
            買.setdefault(主, []).append((整 or _鍵(件), 一, 單價))
    return (價, 買, 同, 全, 自做)

def _分人(s: str, 原) -> list[str]:
    import 詞形
    段 = ['']
    s = re.sub('\\b([Hh]is|[Hh]er|[Tt]heir) (sister|brother|mom|mother|dad|father|friend|cousin|wife|husband|son|daughter|aunt|uncle|neighbor|classmate|teacher)(?= ([a-z]+)\\b)', lambda m: m[1].capitalize() + m[2] if 詞形.動詞原形(m[3]) else m[0], s)
    for x in re.split(f'(,? (?:and|while|but) (?={_人} [a-z]+))', s):
        名 = re.match(f'({_人}) (?:also |then )?([a-z]+)', x)
        if len(段[-1]) and 名 and (名[1] not in _非人) and 詞形.動詞原形(名[2]) and re.search(' [a-z]+ .*(?:\\d|\\b(?:an?|' + '|'.join(_十) + ')\\b)', 段[-1]):
            段[-1] = re.sub(',? (?:and|while|but) $', '', 段[-1])
            段.append(x)
        else:
            段[-1] += x
    return 段

def _花(項們, 價):
    合, 缺 = (F(0), [])
    for 鍵, 數, 單價 in 項們:
        if 單價 is None:
            k = _對(鍵, 價)
            單價 = 價[k] if k else None
        if 單價 is None:
            缺.append((鍵, 數))
        else:
            合 += 數 * 單價
    return (合, 缺)
_兩樣 = re.compile('\\b(?:an?|the|one) (?P<甲>[a-z]+)(?: and|,? along with|,? together with|,? plus) (?:an?|the|one) (?P<乙>[a-z]+)\\b', re.I)
_一樣 = re.compile('\\b(?:an?|the) (?!price|cost|total)([a-z]+)\\b', re.I)
_純錢 = re.compile('\\$(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?|(\\d+(?:\\.\\d+)?)(?= (?:more|fewer|less) dollars?)', re.I)

def _剩字(s: str, *式們) -> set:
    for 式 in 式們:
        s = 式.sub(' ', s, count=2)
    s = re.sub(f"\\b({_人})'s\\b", '\\1', s)
    return {w for w in re.findall("[A-Za-z']+|\\d+|%", s) if not re.fullmatch(_人, w) or w.lower() in _表['和差字']['非人']}

def _共幾(s: str) -> dict | None:
    錢, 樣 = (_純錢.findall(s), _兩樣.search(s))
    if len(錢) != 1 or not 樣 or (not {w.lower() for w in _剩字(s, _兩樣, _純錢)} <= set(_表['和差字']['合計'])):
        return None
    return {'甲': 樣['甲'].lower(), '乙': 樣['乙'].lower(), '錢': ''.join(錢[0])}

def _比幾(s: str) -> dict | None:
    錢, 段 = (_純錢.findall(s), re.split('\\bthan\\b', s))
    if len(錢) != 1 or len(段) > 2:
        return None
    甲, 乙 = (_一樣.findall(段[0]), _一樣.findall(段[1]) if len(段) == 2 else [''])
    向 = [v for k, v in _表['和差字']['向'].items() if re.search(f'\\b{k}\\b', 段[0], re.I)]
    if len(甲) != 1 or len(乙) != 1 or len(set(向)) != 1 or (not {w.lower() for w in _剩字(s, _一樣, _純錢)} <= set(_表['和差字']['比較'])):
        return None
    return {'甲': 甲[0].lower(), '乙': 乙[0].lower(), '錢': ''.join(錢[0]), '向': 向[0]}
_哪個問 = re.compile('^(?:(?:How (?:much|many dollars)|What) (?:does|did|is|was) (?:the|an?) (?P<物>[a-z]+)(?: cost)?(?:, in dollars| in dollars)?|(?:What|How much) (?:is|was) the (?:price|cost) of (?:the|an?) (?P<物二>[a-z]+))\\?$|^Find the (?:price|cost) of the (?P<物三>[a-z]+)\\.$')

def _和差(句們, 解):
    import 共用線
    if len(句們) == 2 and (m := re.match('If (the [^,]+), (h.*)$', 句們[1])):
        句們 = [句們[0], m[1][0].upper() + m[1][1:] + '.', m[2][0].upper() + m[2][1:]]
    句們 = [re.sub('^(?:At|In) (?:an?|the) [a-z]+, | (?:at|in) (?:an?|the) (?:restaurant|store|shop|market|cafe|mall|bakery)\\b', '', s) for s in 句們]
    if len(句們) != 3 or not (問 := _哪個問.match(句們[2])):
        return None
    一, 二 = (句們[0].rstrip('.'), 句們[1].rstrip('.'))
    共, 比 = (_共幾(一) or _共幾(二), _比幾(二) or _比幾(一))
    if 共 and 比 and (not 比['乙']) and (比['甲'] in (共['甲'], 共['乙'])):
        比['乙'] = 共['乙'] if 比['甲'] == 共['甲'] else 共['甲']
    if not 共 or not 比 or {共['甲'], 共['乙']} != {比['甲'], 比['乙']} or (共['甲'] == 共['乙']) or ((問['物'] or 問['物二'] or 問['物三']) not in (共['甲'], 共['乙'])):
        return None
    T, D, 向 = (共['錢'], 比['錢'], 比['向'])
    名 = {比['甲']: 'Ann', 比['乙']: 'Ben'}
    子 = f"Ann and Ben have {T} dollars in total. Ann has {D} dollars {向} than Ben. How many dollars does {名[問['物'] or 問['物二'] or 問['物三']]} have?"
    r = 解(子) or {}
    if r.get('判') != '答' or not re.fullmatch('\\d+(?:[./]\\d+)?', str(r.get('答'))):
        return None
    return 共用線._成(r, F(str(r['答'])), '和差', f'{子}')

def _不猜(因: str, 守: bool=False) -> dict:
    類 = '規則守門' if 守 else '漏讀'
    return {'判': '拒', '答': None, '因': f'【{類}】{因}', '表': '', '類': 類, '來源': '共用線·價目'}
_序詞 = {'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10}
_第 = '(?P<n>\\d+(?:st|nd|rd|th)|' + '|'.join(_序詞) + ')'
_免 = _或(_表['附']['免費'])
_免每 = re.compile(f'^(?:every|each) {_第}(?: one| {_物})?,? {_免}$', re.I)
_免第 = re.compile(f'^(?:the|your|his|her) {_第}(?: one| {_物})?,? {_免}$', re.I)
_免幾 = re.compile(f'^(?:but |and )?(?P<n>\\d+|{_數詞})(?: of (?:the|those|these|his|her|their|them))?(?: {_物})?,? {_免}$', re.I)
_現 = '\\$?(?P<f>\\d+(?:\\.\\d+)?)(?:[- ]dollars?)?'
_加費 = re.compile(f"^(?P<前>.+?),? (?:plus|with|and) (?:an? )?(?:extra |additional )?{_現}(?: [a-z]+){{0,2}}? {_或(_表['附']['手續'])} (?:per|for each|for every|on each|on every) (?P<單>[a-z]+)$", re.I)
_另費 = re.compile(f"^(?:There is|The [a-z]+ (?:charges|adds)|They charge) an? (?:extra |additional )?{_現}(?: [a-z]+){{0,2}}? {_或(_表['附']['手續'])} (?:per|for each|for every|on each|on every) (?P<單>[a-z]+)$", re.I)
_運 = re.compile(f'^(?P<主>{_人}|He|She) (?:also |then )?(?:pays|paid) (?:an? |another |an extra |an additional )?{_現}(?: (?P<用>[a-z]+))?(?: for (?:the )?(?P<用二>[a-z]+))?$')
_貴 = re.compile(f'^(?:An?|One|Each|The) {_物} (?:is|costs?) {_現} (?P<向>more expensive|more|cheaper|less)(?: than (?:an?|the|one) (?P<比>[a-z]+))?$', re.I)
_每天 = re.compile(f"^(?:Every|Each) (?:{'|'.join(_表['附']['每天'])}),? (?=[A-Z])|(?:,? (?:every|each) (?:{'|'.join(_表['附']['每天'])})| daily)$")
_期 = re.compile(f'\\b(?:(?:in|for|over|during) )?(?:(?P<一>an?|one|the|1) week|(?P<n>\\d+|{_數詞}) (?P<單>days|weeks))\\b', re.I)
_薪 = re.compile(f'^(?P<主>{_人}) (?:earns|makes|gets|charges|is paid|gets paid|earned|made) {_現} (?:per|an|every|for every|for each) hour\\b')

def _別人的時薪(句們: list[str]) -> dict | None:
    薪 = {m['主'] for s in 句們[:-1] if (m := _薪.match(s)) and m['主'] not in _非人}
    問 = re.match(f'How much(?: money)? (?:does|did|will) ({_人}|(?:his|her) [a-z]+) (?:earn|make|get|receive)\\b', 句們[-1])
    身 = ' '.join(句們[:-1])
    if not 薪 or not 問 or 問[1] in 薪 or re.search('\\b(?:same|also|both|each|too|than|twice|half|times|as much|rate|hires?|hired|pays?|employ[a-z]*)\\b', 身) or (not re.search(f'\\b{問[1]} (?:works?|worked)\\b', 身, re.I)):
        return None
    if re.search(f'\\b{問[1]}\\b[^.]*(?:\\$|dollars|per hour|an hour)', 身):
        return None
    return _不猜(f"題目只說了 {'、'.join(sorted(薪))} 的時薪，沒說 {問[1]} 的", True)

def _序數(w: str) -> int:
    return _序詞.get(w.lower()) or int(re.match('\\d+', w)[0])

def _附帶(句們: list[str]) -> dict | None:
    import 共用線
    問 = _花問二.match(句們[-1])
    if not 問:
        return None
    後, 期, 件, 只, 比 = (問['後'].strip(), None, None, None, None)
    if (m := _期.search(後)):
        期字 = m[0]
        期 = 7 * (1 if m['一'] else _值(m['n'])) if m['一'] or m['單'].lower() == 'weeks' else _值(m['n'])
        後 = (後[:m.start()] + 後[m.end():]).strip()
    後 = re.sub('\\b(?:in total|altogether|in all|together|total)\\b', '', 後).strip()
    if (m := re.search(f'\\bthan (?:(?:he|she|they|{_人}) (?:did|does|spent|spends) )?(?:on|for) (?:the )?((?:[a-z]+ )?[a-z]+)$', 後)):
        比, 後 = (m[1], 後[:m.start()].strip())
    if 後 and (not re.fullmatch('(?:on|for) (?:everything|all of them|them|the items)', 後)):
        if not (m := re.fullmatch(f'(?:on|for) (?:the |all the |all of the |his |her )?(?:(?P<n>\\d+|{_數詞}) )?(?P<物>(?:[a-z]+ )?[a-z]+)', 後)):
            return None
        件, 只 = (m['n'] and _值(m['n']), m['物'])
    if 問['更'] and (not 只):
        return None
    免, 費, 運, 貴, 每天, 餘 = ([], [], [], [], False, [])
    for s in 句們[:-1]:
        s = s.rstrip('.! ')
        if (m := _每天.search(s)):
            每天, s = (True, s[:m.start()] + s[m.end():])
        s = re.sub(f"^(?P<主>{_人}|He|She)\\b(.*?),? and (?=(?:pays|paid) (?:an? |another |an extra )?\\$?\\d[^,]*? for (?:the )?(?:{'|'.join(_表['附']['運費'])})$)", '\\1\\2; \\1 ', s)
        for c in re.split('; |,? (?:and|but) (?=(?:every|each|the|your) (?:\\d+(?:st|nd|rd|th)|' + '|'.join(_序詞) + ')\\b|(?:\\d+|' + '|'.join(_十) + f')\\b[^,]*? {_免}$)', s):
            c = c.strip()
            if (m := _免每.match(c)):
                免.append(('每', _序數(m['n']), m['物']))
            elif (m := _免第.match(c)):
                免.append(('第', _序數(m['n']), m['物']))
            elif (m := _免幾.match(c)):
                免.append(('幾', _值(m['n']), m['物']))
            elif (m := _加費.match(c)):
                費.append((m['單'], F(m['f'])))
                餘.append(m['前'])
            elif (m := _另費.match(c)):
                費.append((m['單'], F(m['f'])))
            elif (m := _運.match(c)) and (用 := next((w for w in (m['用'], m['用二']) if w in _表['附']['運費']), None)):
                運.append((m['主'], 用, F(m['f'])))
            elif (m := re.match(f"^(?:The )?(?P<用>{'|'.join(_表['附']['運費'])}) (?:costs?|is|was) (?:an? (?:extra|additional) )?{_現}(?: extra| more)?$", c, re.I)):
                運.append((None, m['用'].lower(), F(m['f'])))
            elif (m := _貴.match(c)):
                貴.append(((_單(m['物']),), F(m['f']), 1 if m['向'].startswith('more') else -1, m['比']))
            else:
                餘.append(c)
    有事 = bool(免 or 費 or 運 or 貴 or 每天)
    if not (有事 or 問['更'] or 只):
        return None
    身 = ' '.join((x for x in 餘 if not _讀標價(x)))
    if 每天 != bool(期) or _不接.search(身) or re.search('\\bfree\\b', 身):
        return None
    if not (讀 := _讀(餘)):
        return None
    價, 買, _, 全, _ = 讀
    for 鍵, 差, 向, 對 in 貴:
        if 對 is None:
            return _不猜('只說比較貴、比較便宜，沒說跟誰比', True)
        源 = [k for k in 價 if k[-1] == _單(對)]
        if len(源) != 1 or 鍵 in 價:
            return None
        價[鍵] = 價[源[0]] + 向 * 差
    主 = 問['主']
    if 件 and (not 買):
        買 = {主: [((_單(只),), F(件), None)]}
        只 = None
    elif 件:
        return None
    if 主 in ('he', 'she'):
        if len(買) != 1 or len(全) > 1:
            return None
        主 = next(iter(買))
    if 主 not in 買 or any((p not in (None, 主, 'He', 'She') for p, *_ in 運)):
        return None
    項 = 原項 = 買[主]
    運合 = sum((f for *_, f in 運))
    單只 = 只 and _單(只)
    if 單只 and 單只 in {用 for _, 用, _ in 運} and (len(運) == 1) and (not 問['更']):
        return 共用線._成({}, 運合, '價目', f'只問 {只}')
    if 單只 and (not any((k[-1] == 單只 for k, *_ in 項))):
        if re.fullmatch('|'.join(_表['統稱']), 只.split()[-1]):
            return None
        return _不猜(f'題目沒說 {主} 買了 {只}', True)
    for 型, n, 物 in 免:
        的 = [i for i, x in enumerate(項) if 物 is None or x[0][-1] == _單(物)]
        if len(的) != 1:
            return None
        k, 數, 價錢 = 項[的[0]]
        import 一輪事件
        少 = F(n) if 型 == '幾' else 數 - 付 if (付 := 一輪事件.普通幾個(n, 數, 型 == '每')) is not None else 數 + 1
        if 少 > 數 or 數.denominator != 1:
            return _不猜('免費的比買的還多')
        項 = [*項[:的[0]], (k, 數 - 少, 價錢), *項[的[0] + 1:]]
    加 = F(0)
    算 = [x for x in 項 if not 單只 or (x[0][-1] == 單只 and set(只.split()[:-1]) <= set(x[0]))]
    if not 算:
        return None
    for 單, f in 費:
        的 = [x for x in 項 if x[0][-1] == _單(單)]
        if not 的:
            return None
        加 += sum((f * x[1] for x in 算 if x in 的))
    得, 缺 = _花(算, 價)
    if 缺:
        return _不猜(f"買了 {' '.join(缺[0][0])}，題目沒給價錢")
    值 = 得 + 加 + (0 if 單只 else 運合)
    if 問['更']:
        別 = [x for x in 項 if x not in 算 and (not 比 or x[0][-1] == _單(比))]
        if 費 or not 別 or len({x[0] for x in 別}) != 1:
            return None
        他, 缺 = _花(別, 價)
        if 缺 or 他 > 值:
            return None if 缺 else _不猜('說多花，照題目的數算出來卻是少花')
        值 -= 他
    if not 有事 and (not 問['更']):
        return None
    return 共用線._成({}, 值 * (期 or 1), '價目', '＋'.join((f"{共用線._寫(n)} {' '.join(k)}" for k, n, _ in [x for x in 原項 if x[0] in {y[0] for y in 算}])) + (f'（免費的不算，付 {共用線._寫(sum((x[1] for x in 算)))} 個）' if 免 else '') + (f'＋手續費 {共用線._寫(加)}' if 加 else '') + (f'＋{共用線._寫(運合)}' if 運 and (not 單只) else '') + (f' × {期} 天（{期字}）' if 期 else ''))

def 答(句們: list[str], 解) -> dict | None:
    import 共用線
    if (r := _和差(句們, 解)):
        return r
    if (r := _別人的時薪(句們)):
        return r
    if (r := _附帶(句們)) is not None:
        return r or None
    花, 物 = (_花問.match(句們[-1]), _多少錢問.match(句們[-1]))
    if not (花 or 物) or _不接.search(' '.join((x for x in 句們 if not _讀標價(x.rstrip('.! '))))):
        return None
    if not (讀 := _讀(句們[:-1])):
        return None
    價, 買, 同, 全, 自做 = 讀
    if 花 and (not 買) and (len(自做) == 1) and (花['主'] in 自做 or 花['主'] in ('he', 'she')):
        return _不猜('標了價，可是東西是自己做的、摘的，題目沒說花了錢', True)
    if not 買:
        return None
    if 花:
        if not 價:
            return None
        主 = 花['主']
        if 主 in ('he', 'she'):
            import 每句出事實
            同性 = [p for p in 全 if len(全) == 1 or 每句出事實._人性別(p) == ('f' if 主 == 'she' else 'm')]
            不明 = [p for p in 全 if len(全) > 1 and (not 每句出事實._人性別(p))]
            if len(同性) != 1 or 不明:
                return _不猜(f'{主} 指誰不明') if len(買) > 1 else None
            if 同性[0] not in 買:
                return None
            們 = 同性
        elif 主 == 'they':
            if len(全) < 2:
                return None
            們 = list(買)
        else:
            們 = re.split(',? and |, ', 主)
            if not set(們) <= set(買):
                return None
        只 = 花['只'] and tuple(花['只'].split()[:-1]) + (_單(花['只']),)
        if 只:
            買 = {p: [x for x in 買[p] if x[0][-1] == 只[-1] and set(只) <= set(x[0])] for p in 們}
            if not any(買.values()):
                return None
        合 = F(0)
        for p in 們:
            得, 缺 = _花(買[p], 價)
            if 缺:
                return _不猜(f"買了 {' '.join(缺[0][0])}，題目沒給價錢")
            合 += 得
        說 = '；'.join((f'{p} 買 ' + '、'.join((f"{共用線._寫(n)} {' '.join(k)}" for k, n, _ in 買[p])) for p in 們))
        return 共用線._成({}, 合, '價目', 說)
    if not 同 or len(買) != 2:
        return None
    鍵 = tuple(物['物'].split()[:-1]) + (_單(物['物']),)
    賬 = {p: _花(項, 價) for p, 項 in 買.items()}
    缺人 = [p for p, (_, 缺) in 賬.items() if 缺]
    if len(缺人) != 1 or len(賬[缺人[0]][1]) != 1 or 賬[缺人[0]][1][0][0][-1] != 鍵[-1]:
        return None
    別 = next((p for p in 買 if p != 缺人[0]))
    值 = (賬[別][0] - 賬[缺人[0]][0]) / 賬[缺人[0]][1][0][1]
    return 共用線._成({}, 值, '價目', f'花一樣多：{別} 花 {共用線._寫(賬[別][0])} − {缺人[0]} 其他的 {共用線._寫(賬[缺人[0]][0])}') if 值 > 0 else _不猜('說花一樣多，照題目的數算出來卻不是正的')
