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
_標價 = re.compile(f"^(?:(?P<冠>an?|one|1|each|every|the) )?(?P<容>{_容}){_物} {_或(_表['標價'])} {_錢}{_各}$", re.I)
_續價 = re.compile(f"^(?:(?P<冠>an?|one|1|each|every|the) )?(?P<容>{_容}){_物} (?:for |at |{_或(_表['標價'])} ){_錢}{_各}$", re.I)
_店 = re.compile(f"^(?:An?|The|One) [a-z' ]+? {_或(_表['店賣'])} (?=\\S)", re.I)
_件 = re.compile(f"^(?:(?P<動>[a-z]+(?: up)?) (?:(?:him|her|them|(?-i:[A-Z][a-z]+)) )?)?(?P<數>\\d+|{_數詞}|an?|another)(?: (?:more|other))? (?P<容>{_容}){_物}(?: (?:for|at|priced at|costing|that costs?|which costs?) {_錢}{_各})?(?P<尾>{_表['尾']})$", re.I)
_包件 = re.compile(f"^(?:(?P<動>[a-z]+(?: up)?) (?:(?:him|her|them|(?-i:[A-Z][a-z]+)) )?)?(?P<包>\\d+|{_數詞}|an?) (?P<器>[a-z]+) (?:of|with|containing) (?P<數>\\d+|{_數詞}) {_物}(?P<尾>{_表['尾']})$", re.I)
_不接 = re.compile(_表['不接'], re.I)
_人 = '(?:[A-Z][a-z]+)'
_花問 = re.compile(f"^How much(?: money)? (?:does|did|do) (?P<主>{_人}(?:(?:, {_人})*,? and {_人})?|he|she|they) {_或(_表['花'])}(?P<共> in total| altogether| in all| together)?(?: (?:on|for) (?:everything|all of them|them|the items|(?:the |all the )?(?P<只>(?:[a-z]+ )?[a-z]+s)))?\\?$")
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

def _讀標價(s: str) -> dict | None:
    if (店 := _店.match(s)):
        s = s[店.end():]
    出 = {}
    for k, 段 in enumerate(re.split(',? (?:and|while|but) |, ', s)):
        m = (_續價 if k or 店 else _標價).match(段)
        if not m or not (m['各'] or (m['冠'] or '').lower() in ('a', 'an', 'one', '1', 'each', 'every')) or m['物'].lower().split()[0] in ('total', 'it', 'they'):
            return None
        if (鍵 := _鍵(m)) in 出:
            return None
        出[鍵] = _元(m)
    return 出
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
        elif _同花.match(s):
            同 = True
        else:
            餘.append(s)
    買, 前, 全 = ({}, None, set())
    for s in 餘:
        頭 = re.match(f'(?:(?:Then|Later|Next|Finally|Yesterday|Today|Also),? )?(?P<主>{_人}(?: and {_人})?)\\b ?', s)
        有數 = bool(_有數.search(s))
        if not 頭 or 頭['主'] in _非人 - {'He', 'She', 'They'}:
            if 有數 or any((原(w) in _表['買'] for w in re.findall('[a-z]+', s))):
                return None
            continue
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
            段 = re.sub('^(?:(?:then|later|also|only|just) )+', '', 段)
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
                if _有數.search(段) or re.search('\\b(?:each|both)\\b', 段):
                    return None
                if (動詞 := next((原(w) for w in re.findall('[a-z]+', 段)[:1] if 詞形.動詞原形(w)), None)):
                    動 = 動詞
                if 動 in _表['買']:
                    return None
                continue
            動 = 原(件['動']) if 件['動'] else 動
            if 動 is None:
                return None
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
    return (價, 買, 同, 全)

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
_共買 = re.compile(f"^(?:{_人}|He|She|They|Together,? they)(?:'s bill)?(?: [a-z' ]+?)? (?:spends?|spent|pays?|paid) {_錢}(?: in total| altogether| in all)? (?:on|for) an? (?P<甲>[a-z]+) and an? (?P<乙>[a-z]+)(?: (?:in total|altogether|combined))?$")
_共價 = re.compile(f'^(?:An?|The) (?P<甲>[a-z]+) and (?:an?|the) (?P<乙>[a-z]+) (?:together )?cost (?:a total of )?{_錢}(?: in total| altogether| together| in all| combined)?$')
_比價 = re.compile(f'^(?:The|An?) (?P<甲>[a-z]+) (?:(?:costs?|is) {_錢} (?P<向>more|less|cheaper)(?: expensive)? than|(?:costs?) (?P<差>\\d+(?:\\.\\d+)?) (?P<向2>more|less|fewer) dollars than) (?:the|an?) (?P<乙>[a-z]+)$')
_哪個問 = re.compile('^How (?:much|many dollars) (?:does|did) the (?P<物>[a-z]+) cost(?:, in dollars)?\\?$')

def _和差(句們, 解):
    import 共用線
    if len(句們) != 3 or not (問 := _哪個問.match(句們[2])):
        return None
    一, 二 = (句們[0].rstrip('.'), 句們[1].rstrip('.'))
    共 = _共買.match(一) or _共價.match(一) or _共買.match(二) or _共價.match(二)
    比 = _比價.match(二) or _比價.match(一)
    if not 共 or not 比 or {共['甲'], 共['乙']} != {比['甲'], 比['乙']} or (共['甲'] == 共['乙']) or (問['物'] not in (共['甲'], 共['乙'])):
        return None
    T, D = (共['元'] or 共['元2'], 比['元'] or 比['元2'] or 比['差'])
    向 = 'more' if (比['向'] or 比['向2']) == 'more' else 'less'
    名 = {比['甲']: 'Ann', 比['乙']: 'Ben'}
    子 = f"Ann and Ben have {T} dollars in total. Ann has {D} dollars {向} than Ben. How many dollars does {名[問['物']]} have?"
    r = 解(子) or {}
    if r.get('判') != '答' or not re.fullmatch('\\d+(?:[./]\\d+)?', str(r.get('答'))):
        return None
    return 共用線._成(r, F(str(r['答'])), '和差', f'{子}')

def _不猜(因: str) -> dict:
    return {'判': '拒', '答': None, '因': f'【漏讀】{因}', '表': '', '類': '漏讀', '來源': '共用線·價目'}

def 答(句們: list[str], 解) -> dict | None:
    import 共用線
    if (r := _和差(句們, 解)):
        return r
    花, 物 = (_花問.match(句們[-1]), _多少錢問.match(句們[-1]))
    if not (花 or 物) or _不接.search(' '.join(句們)):
        return None
    if not (讀 := _讀(句們[:-1])):
        return None
    價, 買, 同, 全 = 讀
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
