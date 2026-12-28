# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 先算再問 as 先
import 題文正規
_錢 = '(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? ?dollars?)'
_期 = '(?:week|month|day|year|hour|hr|minute|mile|kilometer|km|visit|class|lesson|session|night|pound|kilogram|kg|ounce|page|copy|item|gigabyte|GB|text|message|call|ride|person|guest)'
_每 = f'(?:(?:each|every|per|an?|/) ?(?:additional |extra |further )?{_期}\\b|\\b(?:weekly|monthly|daily|hourly|yearly)\\b)'
_不是量 = re.compile('(?:,? (?:who|which) (?:lives|is located|is|was|sits) )?(?:\\b(?:at|on|to) )?\\b\\d+ (?:[A-Z][a-z]+ )+(?:Street|Avenue|Road|Lane|Drive|Boulevard|St|Ave)\\b,?|,? ?(?:who is )?\\b\\d+ years? old\\b,?|\\bsince (?:19|20)\\d\\d\\b|\\bin (?:19|20)\\d\\d\\b|\\b(?:room|page|number|bus|gate|floor|apartment) \\d+\\b')
_多的 = re.compile('(?i)\\b(?:then|but|spends?|(?<!hours were )(?<!days were )spent|withdr\\w+|except|if (?!the total|a total|\\d|she|he|they)|twice|double[sd]?|half|percent|average|more (?:[a-z]+ ){0,2}than|less than|at least|tip|tax|discount|coupon|also saves|sister|brother|friend|split|share[sd]?)\\b|%|\\beach (?:save|earn|put|make|charge|pay|deposit)|\\b(?:they|both) each\\b')

def _切段(文: str) -> list:
    段們, 出 = ([x.strip(' .?') for x in re.split('[,;.?!] |[.?!]$| and (?=[^,.]*\\d)| plus | for which |,? (?=including \\ba?\\b)|(?<=[a-z])(?<!off) (?=(?:he|she|they) (?:takes?|took|rests?|rested)\\b)| (?=with a (?:total|monthly|weekly))', 文) if x.strip(' .?')], [])
    for i, x in enumerate(段們):
        if not re.search('\\d', x) and re.fullmatch(f'(?i)(?:and |then |for )*{_每}', x) and (i + 1 < len(段們)):
            段們[i + 1] = f'{x} {段們[i + 1]}'
        else:
            出.append(x)
    return 出

def _數(字: str) -> str:
    return re.sub('[^0-9.]', '', 字)

def _清(題: str) -> list:
    句們 = 先.句們(re.sub('\\$ ?(\\d+(?:\\.\\d+)?)/(?:hr|hour)\\b', '\\1 dollars per hour', 題))
    if not 2 <= len(句們) <= 5 and (not (len(句們) == 1 and ',' in 題)):
        return []
    出 = []
    for i, s in enumerate(句們):
        t = re.sub(' {2,}', ' ', _不是量.sub(' ', s)).replace(' ,', ',').strip()
        if i < len(句們) - 1 and (not re.search('\\d', t)):
            continue
        出.append(t)
    return 出
_錢們 = lambda 段: re.findall(_錢, 段)
_一次的 = re.compile('(?i)\\b(?:flat|fixed|base|basic|service|sign-?up|call-?out|(?:one|1)-?time|setup|booking|inspection|entry|cover|delivery|registration)(?: [a-z]+)? (?:fee|charge)\\b')
_手上 = re.compile('(?i)\\b(?:already|had|has|have|holds?|raised|possession|held|starts?|started|begins?|began|so far|saved|is|was|are|were)\\b')
_目標 = re.compile('(?i)\\b(?:reach(?:es|ed)?|goal|target|until|must|wants?|wanted|needs?|needed|hopes?|owe[sd]?|sav(?:es?|ed|ing) (?:up )?for|costs?|costing|priced|worth|to (?:buy|afford|save|have|get|earn|pass|win|finish)|bill|invoice|total(?:s|ed)?|paid|pays?|came to|comes? to|in all|altogether|ends? up|ended|now|finally|scored?|scores|got|made|earned|charged)\\b')
_要湊 = re.compile('(?i)\\b(?:wants?|wanted|needs?|needed|goal|target|reach(?:es|ed)?|hopes?|until|must|owe[sd]?|afford|sav(?:es?|ed|ing) (?:up )?for|to (?:buy|save|pass|win))\\b')
_全部 = re.compile('(?i)\\b(?:has|have|had|in total|in all|altogether|now|total|be|is|was)\\b')
_期形 = re.compile('(?i)\\b(hourly|daily|weekly|monthly|yearly)\\b')
_期名 = {'hourly': 'hour', 'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year'}

def _項們(句: str) -> tuple:
    import 基本
    行 = [x.split('｜') for x in 基本.讀(句)]
    數, 修 = ({}, {})
    for x in 行:
        if x[0] == '數' and x[3].isdigit():
            if x[2].lower() not in ('a', 'an') or x[4] not in 數:
                數[x[4] or f'空{x[3]}'] = (x[1], x[2], int(x[3]))
        elif x[0] == '修':
            修.setdefault(x[1], []).append(x[2].lower())
    出, 見 = ({}, set())
    for x in 行:
        if x[0] == '詞' and x[1] not in 見:
            見.add(x[1])
            出[x[1]] = {'原': 'dollar' if x[5].lower() in ('$', 'dollar', 'money', 'bill') or 數.get(x[1], ('', ''))[1].startswith('$') else x[5].lower(), '種': x[2], '字': x[4], '數': 數.get(x[1], ('', ''))[0], '寫': 數.get(x[1], ('', ''))[1], '位': int(x[7] or 0), '修': frozenset(修.get(x[1], [])) - {'more', 'additional', 'extra', 'further', 'other'}}
    for 號, (值, 寫, 位) in 數.items():
        if 號 not in 出:
            後 = re.match('[\\d.]+ ([a-z]+)', 句[位:])
            出[號] = {'原': '', '種': '', '字': '', '數': 值, '寫': 寫, '位': 位, '修': frozenset([後[1]] if 後 else [])}
    for v in 出.values():
        if v['修'] & {'dollar', 'dollars'}:
            v['原'], v['修'] = ('dollar', frozenset())
    return (出, {x[1]: x[3] for x in 行 if x[0] == '角' and x[2] == '每'}, [(int(x[6]), x[3].lower()) for x in 行 if x[0] == '動' and x[6].isdigit()])

def _先有加每次(句們: list, 問一題) -> str:
    from 事實種類 import 分不清
    import 文法部件
    if not 句們:
        return ''
    if (m := re.match('(?i)^(?:if|when) (.+?), ((?:in |after |for )?(?:how|what)\\b.+\\?)$', 句們[-1])):
        句們 = [*句們[:-1], m[1][:1].upper() + m[1][1:] + '.', m[2][:1].upper() + m[2][1:]]
    文, 問 = (' '.join(句們), 句們[-1])
    費 = bool(re.search('(?i)\\b(?:fee|charges?|charged|bills?|invoice|bonus|plus)\\b|(?:\\d|dollars) to (?:set up|join|start|enter|install)\\b|\\bcosts?\\b(?=[^.]*\\b(?:each|every|per|an?) [a-z]+)[^.]*\\d[^.]*\\d', 文))
    平 = re.sub('(?i)\\band then\\b(?= [^.]*\\b(?:each|every|per)\\b)|\\bspends?\\b(?= [^.]*\\b(?:each|every|per|a) (?:day|week|month|year)\\b)' + ('|\\b(?:spends?|spent)\\b' if 費 else '') + '|(?<=\\d dollar )tip\\b', 'and', 文)
    if _多的.search(平) or not re.search('\\?$', 問):
        return ''
    率, 別, 用了, 問的 = (None, [], 0, None)
    if (m := re.search('(?i)(?<![\\d.])\\b(\\d+(?:\\.\\d+)?)-([a-z]+) (?=[a-z]+)', 問)):
        別.append(({'原': m[2].lower(), '數': m[1], '修': frozenset(), '位': -1}, 問))
        句們, 用了 = ([*句們[:-1], 問[:m.start()] + 問[m.end():]], 1)
    for i, 句 in enumerate(句們):
        項, 每, 動 = _項們(re.sub('(?i)\\b(?:one|1)-time\\b', 'flat', 句))
        們 = {k: v for k, v in 項.items() if re.fullmatch('[\\d./]+', v['數']) and v['寫'].lower() not in ('a', 'an')}
        次號 = [k for k, v in 項.items() if v['寫'].lower() in ('each', 'every') and v['原']] or [k for k in 每.values() if k in 項 and k not in 們][:1]
        if len(set(次號)) > 1:
            return ''
        if i == len(句們) - 1:
            x們 = [v for v in 項.values() if v['數'] == 'x']
            if 次號:
                return ''
            問的 = x們[0] if len(x們) == 1 and x們[0]['種'] and (x們[0]['原'] not in ('length', 'number', 'total', 'score', 'cost', 'charge', 'amount', 'price', 'payment')) else {'原': m[1].lower()} if (m := re.search('(?i)\\bnumber of ([a-z]+?)s\\b', 句)) else {'原': '久'} if re.match('(?i)^(?:(?:for )?how long\\b|what (?:is|was) the length\\b)', 句) else {'原': '遠'} if re.match('(?i)^how far\\b', 句) else {'原': '全部'} if re.match('(?i)^(?:how (?:much|tall|deep|high|heavy|wide|hot|cold|big)|what)\\b', 句) else None
        中 = None
        if 次號 and 們:
            次 = 項[次號[0]]
            掛 = [k for k, v in 每.items() if v == 次號[0] and k in 們]
            近 = _那段(句, {'數': 次['字']})
            近們 = sorted([k for k in 們 if re.search(f"(?<![\\d.]){re.escape(們[k]['寫'].lstrip('$ '))}(?!\\d|\\.\\d)", 近)] or 們, key=lambda k: 們[k]['位'])
            中 = 掛[0] if len(掛) == 1 and 掛[0] in 近們 else ([k for k in 近們 if 們[k]['位'] < 次['位']] or 近們[:1])[-1]
        elif (形 := _期形.search(句)) and len(們) == 1 and (not _一次的.search(句)):
            中, 次 = (next(iter(們)), {'原': _期名[形[1].lower()], '修': frozenset(), '種': '時間', '字': ''})
        if 中:
            if 率:
                return ''
            率 = (們[中], 次, ([v for 位, v in sorted(動) if 位 < 們[中]['位']] or [v for _, v in sorted(動)][:1])[-1:], 句)
        別 += [(v, 句) for k, v in 們.items() if k != 中]
        用了 += len(們)
    if not 率 or len(re.findall('(?i)\\b(?:each|every|per)\\b', 率[3])) > 1 or (率[1]['字'] and len(re.findall(f"(?i)\\b{re.escape(率[1]['字'])}s?\\b", 率[3])) > 1) or re.search('(?i)\\b(?:first|previous|before|last)\\b', ' '.join(句們[:-1])):
        return ''
    if not 問的 or 用了 != len(先.數們(re.sub('(?i)\\b1-time\\b', '', 文))):
        return ''
    單, 次 = (率[0]['原'], 率[1])
    if not 單 and len((同原 := {v['原'] for v, _ in 別 if v['原'] and v['原'] != 次['原']})) == 1:
        單 = 同原.pop()
    幾次, 同 = ([], [])
    for v, 句 in 別:
        if v['原'] == 'time' and re.search(f"(?i)\\b{次['原']}(?:s|es|ed)?\\b", 句) or (v['原'] == 次['原'] and v['修'] == 次['修']) or (not v['原'] and v['修'] and (v['修'] <= 次['修'])):
            幾次.append(v['數'])
        elif v['原'] == 單 or 單 in v['修'] or (not v['原'] and re.search(f"(?<![\\d.]){re.escape(v['數'])} (?:more )?(?:$|[.,?]|for|to|in|when|at)", 句)):
            同.append((先.寫(F(v['數'])), 句, v))
        elif re.search('(?i)^(?:a|the|an) (?:[a-z]+ )?(?:test|quiz|exam|contest)\\b[^,]* (?:has|had|have|contains|with)\\b', 句) and 次['修']:
            continue
        else:
            return ''
    if len(幾次) > 1 or len(同) > 2 or (not 單 and (not 同)):
        return ''
    if 單 == 'dollar' and 次.get('種') != '時間':
        if re.search('(?i)\\b(?:perimeter|area|rectangular|square|triangular|circular|sides?|edges?|long|wide|high)\\b', 文):
            return ''
        的 = {m[1].lower() for m in re.finditer(f"(?i)\\b{re.escape(次['原'])}(?:s|es)? of (?:[a-z]+ )*?([a-z]+)(?=[.,?]| [a-z]+ing\\b|$)", 文.replace(率[3], ' '))}
        if 的 and (not all((re.search(f"(?i)\\b{re.escape(x.rstrip('s'))}", 率[3]) for x in 的))):
            return ''
    每次 = F(率[0]['數'])
    if len(同) + bool(同 and 幾次) == 0 and (not (單 == 'dollar' or 單 == 'point' or 次['修'])) or re.search('(?i)\\b(?:and back|round trip|each way|remain\\w*)\\b', 文):
        return ''
    費 = 費 or (單 == 'dollar' and len(同) == 1 and (同[0][1] == 率[3]) and (not _手上.search(率[3])))
    if 問的.get('寫', '').lower() == 'what' and any((re.search(f"(?i)\\b{問的['原']}\\b", x[1]) for x in 同)):
        問的 = {'原': 單}
    if 問的['原'] == '全部' and (單 == 'dollar' or re.search('(?i)\\b(?:total|score|left|how (?:tall|deep|high|heavy|wide|hot|cold|big))\\b', 問)):
        問的 = {'原': 單}
    import 到那麼多
    失 = any((到那麼多._往哪(_那段(率[3], 率[0])) < 0 and 文法部件.動向(v) != '得' and (v not in ('give', 'pay', 'put', 'spend' if 費 else 'give') or re.search('(?i)\\b(?:gives?|gave) (?:away|out)\\b', 率[3])) or (單 == 'dollar' and 文法部件.動型(v)[0] == '用錢換進來') for v in 率[2])) or bool(re.search('(?i)\\b(?:(?:pays?|paid|gives?|gave|hands?|handed) [^,.]* to (?:each|every)\\b|(?:takes?|took|steals?|stole) [^,.]* from (?:him|her|it|them|(?-i:[A-Z])[a-z]+)|takes? away|takes? off|shorter|lower|colder|cooler|lighter|smaller|fewer|down)\\b', 率[3]))
    if 失 and len(同) == 1 and _要湊.search(同[0][1]) and (not _手上.search(同[0][1])):
        失 = False
    問次 = (問的['原'] == 次['原'] or (問的['原'] != 單 and bool(re.search(f"(?i)\\b(?:did|does|do|will|has|have)\\b.* {次['原']}\\b", 問)))) and (not 幾次) or (問的['原'] == '久' and 次.get('種') == '時間') or (問的['原'] == '遠' and 次['原'] in ('mile', 'kilometer', 'km'))
    import 做和休息
    if not 費 and (失 or (同 and (幾次 or len(同) > 1))) and (len([x for x in 做和休息._誰們(文) if 文法部件.主型(x.lower()) != '時間']) > 1 or 到那麼多._有('問動了', 問)):
        return ''
    if 問次 and 失:
        裡 = [x for x in 同 if x[1] == 句們[-1]]
        外 = [x for x in 同 if x[1] != 句們[-1]]
        if len(外) != 1 or re.search('(?i)\\b(?:can hold|holds?|capacity)\\b', 外[0][1]) or (not _手上.search(外[0][1])) or _要湊.search(外[0][1]) or (not 裡 and (not re.search('(?i)\\b(?:empty|run out|runs out|gone|nothing left|none left|no [a-z]+ left|last)\\b', 問))):
            return ''
        餘 = F(外[0][0]) if not 裡 else 先.答(問一題, f'Tom has {外[0][0]} dollars. Tom spends {裡[0][0]} dollars. How many dollars does Tom have left?')
        return f'Tom saves {先.寫(每次)} dollars each week. How many weeks does it take to save {先.寫(餘)} dollars?' if 餘 and (餘 / 每次).denominator == 1 else ''
    if 問次:
        if 幾次 or not 同:
            return ''
        到 = [x for x in 同 if x[1] == 句們[-1]] or (費 and len(同) == 2 and [x for x in 同 if x[1] != 率[3]]) or [x for x in 同 if _目標.search(_那段(x[1], x[2])) and (not _一次的.search(_那段(x[1], x[2]))) and (not re.search('(?i)\\balready\\b', _那段(x[1], x[2])))]
        if not 到 and len(同) == 1 and (次.get('種') != '時間'):
            到 = 同
        if 費 and len(到) == 2 and (m := [x for x in 到 if not re.search('(?i)\\b(?:fee|charge|bonus)\\b', _那段(x[1], x[2]))]):
            到 = m
        if len(同) == 2 and len(到) == 2:
            到 = [x for x in 到 if _要湊.search(_那段(x[1], x[2]))] if not 費 else [x for x in 到 if x[1] != 率[3]]
        if len(到) != 1:
            return ''
        起 = [x for x in 同 if x is not 到[0]]
        if not 費 and len({x for x in (_頭上的人(同[0][1]), _頭上的人(率[3]), *map(_頭上的人, [x[1] for x in 起])) if x}) > 1:
            return ''
        if 起 and (失 or not (_手上.search(起[0][1]) or 費 or _一次的.search(起[0][1]))) or F(到[0][0]) <= (F(起[0][0]) if 起 else 0):
            return ''
        餘 = F(到[0][0])
        if 起:
            餘 = 先.答(問一題, f'Tom has {到[0][0]} dollars. Tom spends {起[0][0]} dollars. How many dollars does Tom have left?')
        if not 餘:
            return ''
        if (餘 / 每次).denominator == 1:
            return f'Tom saves {先.寫(每次)} dollars each week. How many weeks does it take to save {先.寫(餘)} dollars?'
        return f'A box holds {先.寫(每次)} pens. How many boxes are needed for {先.寫(餘)} pens?' if _要湊.search(文.replace(率[3], ' ')) and (not re.search('(?i)\\bcan\\b', 問)) and (not 費) and (每次.denominator == 1) and (餘.denominator == 1) else ''
    if not 費 and 同 and (len({x for x in (_頭上的人(同[0][1]), _頭上的人(率[3]), *re.findall('\\b(?:does|did|will|do) ([A-Z][a-z]+(?: [A-Z]\\b)?)', 問)) if x}) > 1):
        return ''
    if 問的['原'] == 單 and 失 and (len(同) == len(幾次) == 1) and _手上.search(同[0][1]) and (同[0][1] != 句們[-1]) and re.search('(?i)\\b(?:has|have|left|now|is|be|after)\\b', 問) and (not re.search('(?i)\\b(?:more|less|change|difference)\\b', 問)) and (F(幾次[0]).denominator == 1):
        共 = 先.答(問一題, f'Tom saves {先.寫(每次)} dollars each week. How many dollars does Tom save in {幾次[0]} weeks?')
        return f'Tom has {同[0][0]} dollars. Tom spends {先.寫(共)} dollars. How many dollars does Tom have left?' if 共 and 共 < F(同[0][0]) else ''
    if 問的['原'] != 單 or len(同) > 1 or 失 or re.search('(?i)\\b(?:more|less|left|change|difference|first|start|need)\\b', 問):
        return ''
    if 同:
        段 = _那段(同[0][1], 同[0][2])
        if 同[0][1] == 句們[-1] or (次.get('種') != '時間' and (not 費) and (not _手上.search(段))) or (not (費 and (同[0][1] == 率[3] or _一次的.search(段) or re.search('(?i)\\b(?:fee|charge|bonus)\\b', 段))) and (not (_手上.search(段) and _全部.search(問)))):
            return ''
    if not 幾次:
        if 同 and 費 and (len(別) == 1) and (not re.search('\\bor\\b', 率[3])) and re.match('(?i)^how much (?:do|does|did|will|is) [^?]*\\b(?:charge|pay|cost|make|get|earn|bill)\\?$', 問):
            raise 分不清(f"題目沒說有幾個 {次['原']}")
        return ''
    if not 同:
        return f'Tom saves {先.寫(每次)} dollars each week. How many dollars does Tom save in {幾次[0]} weeks?' if F(幾次[0]).denominator == 1 else ''
    return 先.買((('1', 同[0][0]), (幾次[0], 先.寫(每次)))) if F(幾次[0]).denominator == 1 else f'Tom has {同[0][0]} dollars. Tom saves {先.寫(每次)} dollars each week. How many dollars does Tom have after {幾次[0]} weeks?'

def _頭上的人(句: str) -> str:
    m = re.match("((?!He\\b|She\\b|It\\b|They\\b|The\\b|A\\b|An\\b|In\\b|On\\b|At\\b|Each\\b|Every\\b|After\\b|If\\b|When\\b|How\\b|For\\b|There\\b|Now\\b|By\\b|To\\b|His\\b|Her\\b)[A-Z][a-z]+(?: [A-Z]\\b)?)(?!')|(?:His|Her) ([a-z]+)", 句)
    return m[1] or f'的{m[2]}' if m else ''

def _那段(句: str, 項: dict) -> str:
    for 段 in _切段(句):
        if re.search(f"(?<![\\d.]){re.escape((項.get('寫') or 項['數']).lstrip('$ '))}(?![\\da-z]|\\.\\d)", 段):
            return 段
    return 句
_前幾 = re.compile(f'(?i)\\bthe first (?:(?P<幾>\\d+) )?(?P<期>{_期}|hrs)s?\\b')
_再來 = re.compile(f'(?i)\\b(?:(?:each|every|per|an?|any) (?:additional|extra|further|other|subsequent|following|later|more) (?P<期>{_期})|(?:each|every|per) (?P<期二>{_期}) (?:after (?:that|the first)|beyond|thereafter|from then on))\\b')

def _付了問多久(文: str, 錢們: list, 幾: int, 期: str, 乙, 問一題) -> str:
    起, 每, 共 = (_數(x[0]) for x in 錢們)
    if 錢們[2].start() < 乙.end() or not re.search('(?i)\\b(?:paid|pays?|charged|bill|cost|total)\\b', 文[乙.end():錢們[2].start()]) or (not re.search(f'(?i)\\bhow (?:many {期}s|long)\\b', 文[錢們[2].end():])) or (len(先.數們(文)) != 3 + (幾 > 1)):
        return ''
    餘 = 先.答(問一題, f'Tom has {共} dollars. Tom spends {起} dollars. How many dollars does Tom have left?')
    多 = 先.答(問一題, f'Each hat costs {每} dollars. Tom spends {先.寫(餘)} dollars on hats. How many hats does Tom buy?') if 餘 and (餘 / F(每)).denominator == 1 else None
    return f'Tom has {幾} marbles. Tom finds {先.寫(多)} marbles. How many marbles does Tom have now?' if 多 else ''

def _前幾個一個價(句們: list, 問一題) -> str:
    文 = ' '.join(句們)
    if re.search('\\d cents?\\b', 文) and '$' not in 文 and ('dollar' not in 文):
        文 = re.sub('(?i)\\bcent(?=s?\\b)', 'dollar', 文)
    文 = re.sub('(?i)\\bcopies\\b', 'copys', 文)
    甲, 乙 = (_前幾.search(文), _再來.search(文))
    錢們 = [*re.finditer(_錢, 文)]
    if not 甲 or not 乙 or len(錢們) not in (2, 3) or (甲.start() > 乙.start()) or (錢們[0].start() > 乙.start()) or _多的.search(文) or (not re.search('(?i)\\b(?:how (?:much|many (?:dollars|cents|hours|minutes|miles)|long)|cost|fee|charged?|price)\\b', 句們[-1])):
        return ''
    幾 = int(甲['幾'] or 1)
    餘 = 文[:甲.start()] + 文[甲.end():]
    期 = 甲['期'].lower().replace('hrs', 'hour').replace('hr', 'hour')
    if len(錢們) == 3 and (反 := _付了問多久(文, 錢們, 幾, 期, 乙, 問一題)):
        return 反
    if len(錢們) != 2:
        return ''
    n = [m for m in re.finditer(f'(?i)(?<![\\d.])(\\d+)[- ]({_期})s?\\b', re.sub(_錢, '◯', 餘)) if m[2].lower().replace('hr', 'hour') == 期]
    if len(n) != 1 or len(先.數們(文)) != (4 if 甲['幾'] else 3) or (乙['期'] or 乙['期二']).lower().replace('hr', 'hour') != 期:
        return ''
    多 = max(0, int(n[0][1]) - 幾)
    起, 每 = (_數(x[0]) for x in 錢們)
    if re.search('(?i)\\b(?:more|less|difference|left|change)\\b', 句們[-1]):
        return ''
    if re.match(f'(?i) ?(?:per|an?|each|every|/) ?{期}', 文[錢們[0].end():]):
        n總 = int(n[0][1])
        return 先.買(((str(min(幾, n總)), 起), *(((str(多), 每),) if 多 else ())))
    return 先.買((('1', 起), (str(多), 每))) if 多 else f'A book costs {起} dollars. How much does 1 book cost?'
_幾年 = re.compile('(?i)(?<![\\d.])(\\d+(?:\\.\\d+)?) (?:years?|yrs?)\\b')
_幾成 = re.compile('(?i)\\b(\\d+(?:\\.\\d+)?)(?:%| percent)')
_年 = re.compile('(?i)\\b(?:annual(?:ly)?|yearly|per year|a year|each year|every year|per annum)\\b')

def _利息(句們: list, 問一題) -> str:
    文, 問 = (' '.join(句們), 句們[-1])
    錢, 成, 年 = (_錢們(文), _幾成.findall(文), _幾年.findall(文))
    if len(年) == 2 and 年[0] == 年[1]:
        文, 年 = (文[:文.rindex(年[1])] + 文[文.rindex(年[1]) + len(年[1]):], 年[:1])
    if 'interest' not in 文.lower() or not len(錢) == len(成) == len(年) == 1 or len(先.數們(文)) != 3 or (not _年.search(文)) or re.search('(?i)\\b(?:monthly|quarterly|semi|half|withdr\\w+|deposits? (?:another|an additional)|tax|fee)\\b', 文):
        return ''
    本, n = (_數(錢[0]), F(年[0]))
    問息 = re.search('(?i)\\binterest\\b', re.sub('(?i)\\b(?:with|including|plus) (?:the )?interest\\b', '', 問))
    問全 = re.search('(?i)\\b(?:in the account|balance|account (?:have|hold|contain)|total (?:amount )?(?:owed|repaid|due)|owe[sd]?|repaid|repay|pay back|paid back|be worth|(?:he|she|they|[a-z]+) (?:have|has))\\b', 問)
    if re.match('(?i)^how much (?:simple |total )?interest\\b', 問):
        問全 = None
    if bool(問息) == bool(問全):
        return ''
    if re.search('(?i)\\bsimple\\b', 文):
        一 = 先.答(問一題, f'The price was {本} dollars. The price increased by {成[0]}%. By how much did the price rise?')
        if not 一:
            return ''
        if 問息 and re.search('(?i)\\b(?:yearly|annual|each year|per year|one year|1 year|a year)\\b', 問):
            return f'The price was {本} dollars. The price increased by {成[0]}%. By how much did the price rise?'
        if 問息:
            return f'Tom gets {先.寫(一)} dollars each year. How many dollars does Tom get in {先.寫(n)} years?'
        return f'Tom has {本} dollars. Tom saves {先.寫(一)} dollars each year. How many dollars does Tom have after {先.寫(n)} years?'
    if 'compound' in 文.lower() and n.denominator == 1 and (1 <= n <= 5):
        變 = ' '.join((f"{('Then the' if i else 'The')} price increased by {成[0]}%." for i in range(int(n))))
        return f'The price was {本} dollars. {變} ' + ('How much higher is the final price than the original price?' if 問息 else 'What is the price now?')
    return ''

def _不是這裡(句們: list) -> bool:
    import 買賣對得上
    *前們, 問 = 句們
    文 = ' '.join(前們)
    if 買賣對得上.對不上(前們, 問):
        return True
    if re.search('(?i)\\b(?:several|a few) [a-z]+s\\b', 文):
        return True
    if re.search('(?i)\\btiles?\\b', 文 + 問) and re.search('(?i)\\b(?:perimeter|area|sides?|square)\\b', 文):
        return True
    if re.search('(?i)\\bhow many [a-z]+ and [a-z]+\\b', 問) and re.search('(?i)\\bfor (?:each|every)\\b', 文):
        return True
    if re.search('(?i)\\b\\d+ (?:[a-z]+ )?[a-z]+ (?:are|were|is|was) (?:used|broken|lost|gone|missing|eaten|taken|given|thrown|sold|removed|stolen|[a-z]+ed)\\b', 文) and re.search('(?i)\\bin all\\b|\\btotal\\b|\\baltogether\\b', 問):
        return True
    if re.search('(?i)\\b(?:has|have)\\b[^?]*\\bnow\\b', 問) and re.search('(?i)\\bafter \\d+ [a-z]+, (?:he|she|they|it|[A-Z][a-z]+) (?:has|have|had) \\$?\\d', 文):
        return True
    路 = lambda s: {(m[2].lower(), m[1].lower()) for m in re.finditer('(?i)\\b(?:on|in|at|along) the ([a-z]+) ([a-z]+)\\b', s)}
    if any((尾 == 尾二 and 修 != 修二 for 尾, 修 in 路(問) for 尾二, 修二 in 路(文))):
        return True
    價的 = {(m[2].lower().rstrip('s'), m[1].lower()) for m in re.finditer('\\b([A-Z]?[a-z]+) ([a-z]+) costs?\\b', 文)}
    import 份與整體
    return any((m[2].lower().rstrip('s') == 尾 and 份與整體.互斥(m[1].lower(), 修) for 尾, 修 in 價的 for m in re.finditer('(?i)\\b([a-z]+) ([a-z]+)\\b', 文)))

def 先算(題: str, 問一題) -> str:
    if not re.search('(?i)\\b(?:each|every|per|additional|extra|annual\\w*|interest|off)\\b|/h', 題) and (not re.search('(?i)\\d(?: [a-z]+)? an? [a-z]+', 題)):
        return ''
    import 到那麼多
    if 到那麼多.照題(題) != 題:
        return ''
    if re.search('(?i)\\b(?:half|third|quarter|fourth|fifth)s? of (?:the|it|its|his|her|their|this)\\b|\\d/\\d of\\b', 題):
        return ''
    沒數 = [x for x in 先.句們(題)[:-1] if not re.search('\\d', x) and re.search('(?i)\\b(?:into|out|away|stop(?:s|ped)?|some|rest|all|second|another|also|too|half|twice|double|triple|times|than|as (?:many|much))\\b', x)]
    if 沒數:
        return ''
    翻 = re.sub('(?i)((?:for |in |after )?\\b(?:how|what)\\b[^.?!,]*?),? if ([^?]*\\d[^?]*)\\?$', lambda m: f'{m[2][:1].upper()}{m[2][1:]}. {m[1][:1].upper()}{m[1][1:]}?', 題.strip())
    if _不是這裡(先.句們(翻)):
        return ''
    if 翻 != 題.strip() and (換 := _先有加每次(_清(翻), 問一題)):
        return 換
    if not (句們 := _清(題)):
        return ''
    for 做 in (_利息, _前幾個一個價, _先有加每次):
        if (換 := 做(句們, 問一題)):
            return 換
    return ''
if __name__ == '__main__':
    import sys
    import 描述入口
    for x in sys.argv[1:]:
        print(先算(x, 描述入口.解) or '（不換）')
