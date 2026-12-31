# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
import 螺旋語 as 語
_元 = re.compile('(?i)(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ](?P<分>dollars?|cents?)\\b)')
_數 = re.compile('(?<![\\w.$-])\\d+(?:\\.\\d+)?(?![\\w%]|\\.\\d)')

@lru_cache(None)
def 字表() -> dict:
    import 載入
    from .附加費 import 費的字
    return {k: '(?:' + '|'.join(v) + ')' for k, v in {**載入.表('概念/逐筆認.json'), '費': 費的字('收')}.items() if k != '說明'}

def _幹(w: str) -> str:
    from . import 加工
    return 加工._幹(w.lower().split('-')[-1])

def _名(文: str) -> str:
    import 單位換算
    字們 = []
    for w in re.findall("[A-Za-z][A-Za-z'-]*|[,.;:?]", 文):
        if not w[0].isalpha() or (re.fullmatch(字表()['停'], w, re.I) and (字們 or w.lower() != 'long')) or (w.endswith('ed') and 字們):
            break
        字們.append(w)
        if len(字們) == 1 and 單位換算.單位(_幹(w)) and (_幹(w) != 'ticket'):
            break
    return ' '.join((w.lower() if w.lower().endswith('ed') else _幹(w) for w in 字們[-2:]))

def _每(右: str) -> str:
    from 基本.查 import 字式
    if re.match('(?i) ?(?:each|apiece|a piece|every one)\\b(?! [a-z]+ (?:costs?|fee))', 右) and (not re.match('(?i) each (?!of|and|with|for|from|to|on|in|at|plus|are|is|was|were|when|if)[a-z]', 右)):
        return '它'
    m = re.match(f"(?i)(?: ?/ ?| (?:per|an?|(?:for |on )?(?:{字式('每一個')})) )(?P<物>[a-z][a-z -]*)", 右)
    return _名(m['物']) if m else ''

def _那樣的價(左: str, 右: str, 每: str) -> str:
    import 單位換算
    單 = 每.split()[-1]
    if not 單位換算.單位(單) and (not re.fullmatch(字表()['包'], 單)) and (單 not in ('cup', 'slice', 'bottle', 'can', 'glass', 'bowl', 'scoop', 'loaf')):
        return ''
    if (m := re.match('(?i) ?(?:/ ?|per |an? |each |every )[a-z]+ (?:for|of) (?P<物>[a-z][a-z -]*)', 右)):
        名 = _名(m['物'])
        return 名 if 名 and 名 != 單 else ''
    價前 = '(?:the |its |their |some )?(?P<物>[a-z][a-z -]*?) (?:for|at|costs?|is|are|sells? for|go for|goes for|(?:is|are) (?:priced|sold|marked|listed) at) $'
    m = next((m for 頭 in ('\\b(?:sells|sold|selling|offers?|offered|stocks?|prices|carries|charges for) ', '(?:^|, |\\band |\\bbut |\\bwhile )') if (m := re.search(f'(?i){頭}{價前}', 左))), None)
    名 = _名(m['物'].split(' for ')[-1]) if m else ''
    return 名 if 名 and 名.split()[-1] != 單 else ''

def _多久一次(左: str, 右: str) -> str:
    m = re.match('(?i) (?:in |an |a )?(hourly|daily|weekly|monthly|yearly|annual)\\b(?! fee)', 右) or re.search('(?i)\\b(hourly|daily|weekly|monthly|yearly|annual) (?:rate|dues|rent|price|cost|charge|payment|rental) (?:of|is|was) $', 左)
    return {'hourly': 'hour', 'daily': 'day', 'weekly': 'week', 'monthly': 'month'}.get(m[1].lower(), 'year') if m else ''

def _錢值(m) -> F:
    return F(m['甲'] or m['乙']) / (100 if (m['分'] or '').lower().startswith('cent') else 1)

def _兩筆都是每個的(出: list) -> list:
    加們 = [x for x in 出 if 語.種類(x) == '加工']
    價 = {d['物'].split()[-1] for d in 語.取欄(出, '單價')}
    for x in 加們:
        d = 語.取欄([x], '加工')[0]
        if d['物'] != '它' and d['物'].split()[-1] not in 價 and (not d['字']) and (len(加們) > 1):
            出 = [語.行('單價', d['物'], d['多少'], '1', '') if y is x else y for y in 出]
            價.add(d['物'].split()[-1])
    return 出

def _寫的(錢們: list, 值: str) -> str:
    return next((m[0] for m in 錢們 if str(_錢值(m)) == 值), '?')

def 認(文: str, 問: bool=False, 平分: bool=False):
    表 = 字表()
    文 = re.sub('(?i)^(?:given that|given|if|because|since|when|suppose(?: that)?),? ', '', 文.strip().rstrip('.? '))
    if (開 := re.match('(?i)(?:before|after|during|while|because|since) [^,\\d$]*, (?=.*\\d)', 文)):
        文 = 文[開.end():]
    文 = re.sub('(?i)\\b(\\d+) (?:dozen|12)(?: of)?(?= [a-z])(?! (?:and|for|at|to|with|from|when|but|then)\\b)', lambda m: str(12 * int(m[1])), 文)
    文 = re.sub('(?i)\\b(\\d+) (?:dozen|12)\\b', lambda m: f'{12 * int(m[1])} thereof', 文)
    文 = re.sub('(?i)\\b(?:an?|per|each|every|by the) (?:12|dozen)\\b(?!-)(?! [a-z]+s\\b)', 'per dozen', 文)
    看 = re.sub(f"(?i)\\b{表['不算數']} [a-z]+" + ('|\\b(?:splits?|splitting|shares?|sharing|pools?)\\b' if 平分 else ''), '', 文)
    if _元.search(文):
        看 = re.sub('(?i)\\b(?:has|have|had|sells?|sold) (?=\\d)', '', 看)
    if re.search(f"(?i)(?<!\\w)(?:{表['不碰']})(?!\\w)", 看):
        return None
    錢們, 出, 用位 = (list(_元.finditer(文)), [], [])
    買的人 = bool(re.search(f"\\b(?:[A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey)(?: [a-z]+)? {表['買的動作']}\\b", 文)) or bool(re.search('(?i)^(?:after|having)\\b', 文))
    包 = re.search(f"(?i)\\b(?P<包>{表['包']}(?:e?s)?) of (?P<幾>\\d+)(?: (?P<物>[a-z][a-z -]*))?", 文)
    if 包:
        用位.append(包.start('幾'))
    for x in re.finditer('(?i)\\b(1) [a-z]+ at a time\\b', 文):
        用位.append(x.start(1))
    隻 = re.search(f"(?i)(?<![\\w.$])(?P<幾>\\d+)-(?P<物>[a-z]+) (?:[a-z]+ )?(?P<包>{表['包']})(?:e?s)?\\b", 文)
    if 隻 and (not 包):
        包 = 隻
        用位.append(隻.start('幾'))
    待, 價待 = ([], [])
    for i, m in enumerate(錢們):
        左 = 文[錢們[i - 1].end() if i else 0:m.start()]
        右 = 文[m.end():錢們[i + 1].start() if i + 1 < len(錢們) else len(文)]
        值, 每 = (_錢值(m), _多久一次(左, 右) or _每(re.sub(f'(?i)^ (?:more|extra)(?= (?:per|for|on|each)\\b)', '', 右)))
        加 = bool(re.search(f"(?i)\\b{表['另外加']} $", 左)) or bool(re.match('(?i) (?:more|extra)\\b', 右))
        if (張 := re.search('(?i)(?<![\\w.$])(\\d+) $', 左)) and 張[1] == '1':
            用位.append(文.rfind('1', 0, m.start()))
        elif 張:
            if not re.match('(?i) bills?\\b', 右):
                return None
            值 *= int(張[1])
            用位.append(m.start() - len(張[0]))
        費名 = re.match(f"(?i) (?:(?!(?:per|each|every|for|and|to|on|with|at)\\b)[a-z-]+ ){{0,4}}?{表['費']}\\b(?P<後>.*)", 右)
        費前 = re.search(f"(?i)\\b{表['費']}(?: (?:to|for|at|into) [a-z ]+?)? (?:of|is|was|costs?|costing) (?:only |just )?$", 左) or re.search(f"(?i)\\b{表['進場']} [a-z ]*?costs? $", 左)
        if re.match('(?i) bills?\\b', 右) or (re.search(f"(?i)\\b{表['付出去']} (?:(?:the|her|his|an?|their) (?:[a-z]+ )?)?(?:\\d+ )?$", 左) and (問 or not 每)):
            出.append(語.行('單付', str(值)))
        elif 費名 or 費前:
            後 = 費名['後'] if 費名 else 右
            哪 = re.match('(?i)(?: (?:was|were|is|are|also|then|added|charged|applied|tacked|put|included|for [a-z]+ing [a-z]+))*(?: (?:on|onto|for|to|with|into|against))?(?: top of)? (?:each|every|per)(?: single| one of the)? (?P<物>[a-z][a-z -]*)', 後)
            物 = _名(哪['物']) if 哪 else ''
            if 物 and (not re.search(f"(?i)\\b{表['只一次']}\\b", 物)):
                出.append(語.行('加工', 物, str(值), ''))
            else:
                出.append(語.行('單費', str(值)))
        elif (價字 := re.match('(?i) (?:[a-z]+ )?price (?:of|for|on) (?:each|every|an?|1|the) (?P<物>[a-z][a-z -]*)', 右)):
            出.append(語.行('單價', _名(價字['物']), str(值), '1', ''))
        elif (主 := re.search("(?i)\\b(?:the|its|an?) (?P<物>[a-z-]+)'s $", 左)) and re.match('(?i) (?:[a-z]+ )?price\\b', 右):
            出.append(語.行('單價', _名(主['物']), str(值), '1', ''))
        elif 加 and (到 := re.match('(?i) to (?:the|its|each|every|any)(?: single)? (?P<物>[a-z][a-z-]*(?: [a-z-]+)?)?', 右)) and re.search('(?i)\\badds? (?:an? )?$', 左):
            出.append(語.行('加工', '它' if not 到['物'] or i + 1 < len(錢們) else _名(到['物']), str(值), ' '.join((_幹(w) for w in re.findall('[a-z]+', 左.lower()) if len(w) > 3))))
        elif 加 and (not 每) and (隔 := re.match('(?i) (?:[a-z-]+ ){1,3}?(?:per|for each|for every|on each|on every) (?P<物>[a-z][a-z -]*)', 右)):
            出.append(語.行('加工', _名(隔['物']), str(值), ''))
        elif not 每 and re.search('(?i)\\beach (?:priced at|costing|costs|marked at|selling for) $', 左):
            價待.append((值, 左))
        elif not 每 and re.search('(?i)\\b(?:charges?|sells?|asks?|bills?) $', 左) and (一 := re.match('(?i) for (?:an?|1|each) (?P<物>[a-z][a-z -]*)', 右)):
            出.append(語.行('單價', _名(一['物']), str(值), '1', ''))
        elif 每 and 加:
            if 每 == '它':
                待.append(('加', 值))
            else:
                事 = ' '.join((_幹(w) for w in re.findall('[a-z-]+', 右.lower()) if len(w) > 3))
                if not [x for x in 事.split() if x not in (*每.split(), 'extra', 'more')] and (做 := re.search('(?i)(?:^|, |while |and |but )(?:the )?([a-z -]+?) (?:costs?|adds?|is) (?:an? )?$', 左)):
                    事 = ' '.join((_幹(w) for w in re.findall('[a-z-]+', 做[1].lower()) if len(w) > 3))
                出.append(語.行('加工', 每, str(值), '' if 買的人 or re.search('(?i)\\b(?:each|every)\\b[^,]*\\bwith an? $|\\bwith an? (?:added|extra|additional) $', 左) else ' '.join((x for x in 事.split() if x not in 每.split()))))
        elif 每 == '它' and 包 and (包.end('幾') <= m.start()):
            出.append(語.行('單價', _幹(包['包']), str(值), '1', ''))
        elif 每 == 'dozen':
            價待.append((值, 左, '12'))
        elif 每 == '它':
            價待.append((值, 左))
        elif 每 and (not 包) and (樣 := _那樣的價(左, 右, 每)):
            出.append(語.行('單價', 樣, str(值), '1', 每.split()[-1]))
        elif 每:
            出.append(語.行('單價', 每 if not 包 or 每.split()[-1] != _幹(包['包']) else 每.split()[-1], str(值), '1', ''))
        elif 包 and re.search('(?i)\\b(?:for|at|costs?|and) $', 左) and (包.end('幾') <= m.start()):
            出.append(語.行('單價', _幹(包['包']), str(值), '1', ''))
        elif (頭 := re.search('(?i)(?:^|, |and |\\. )(?:an?|each|every|one|1) (?P<物>[a-z][a-z -]*?) (?:costs?|sells for|is|is (?:priced|tagged|marked|listed) at|goes for|runs) $', 左)):
            論, _, 裝的 = 頭['物'].partition(' of ')
            出.append(語.行('單價', _名(裝的 or 論), str(值), '1', _幹(論) if 裝的 else ''))
        elif (頭 := re.search('(?i)\\b(?P<一>an?|1) (?P<物>[a-z][a-z -]*?) (?:for|at|costing|that costs?|which costs?) (?:only |just )?$', 左)):
            論, _, 裝的 = 頭['物'].partition(' of ')
            出.append(語.行('單價', _名(裝的 or 論), str(值), '1', _幹(論) if 裝的 else ''))
            if 頭['一'] != '1':
                出.append(語.行('單上', _名(裝的 or 論), '1', _幹(論) if 裝的 else '', ''))
        elif (頭 := re.search(f'(?i)\\beach (?P<物>[a-z][a-z -]*?) takes an? $', 左)):
            出.append(語.行('單價', _名(頭['物']), str(值), '1', ''))
        elif (名 := re.match(' (?P<物>[a-z][a-z -]*)', 右)) and _名(名['物']) and (名['物'].split()[0] not in ('in', 'for', 'and', 'on', 'to', 'at', 'with', 'altogether', 'total', 'online')) and re.search('(?i)\\b(?:of|some|several|the|buys?|bought|ordered|orders|each|every|\\d+) $', 左):
            出.append(語.行('單價', _名(名['物']), str(值), '1', ''))
        elif re.search(f"(?i)\\b{表['一共']} (?:a total of |only |just |exactly )?$", 左):
            出.append(語.行('單共', str(值), ''))
        else:
            return None
    數的 = []
    for m in _數.finditer(文):
        if m.start() in 用位 or 文.startswith('-time', m.end()) or any((x.start() <= m.start() < x.end() for x in 錢們)):
            continue
        if re.search('(?i)\\ball $', 文[:m.start()]) and (not _名(文[m.end():])):
            出.append(語.行('單又', m[0]))
            continue
        if m[0] == '1' and re.search('(?i)\\b(?:at|in|as|any|this|that|every|each|which|only) $', 文[:m.start()]):
            return None
        if m[0] == '1' and (not _名(文[m.end():])):
            continue
        後 = 文[m.end():]
        裝 = re.match(f'(?i) (?P<裝>[a-z]+) of (?P<物>[a-z][a-z -]*)', 後)
        名 = _名(裝['物']) if 裝 else 'thereof' if re.match('(?i) of (?:them|those|these)\\b', 後) else _名(後)
        if not 名:
            return None
        論, 名 = (_幹(裝['裝']) if 裝 else '', '它' if 名 == 'thereof' else 名)
        數的.append((名, 論, m[0], m.start()))
        出.append(語.行('單上', 名, m[0], 論, ''))
        if re.search(f"(?i)\\b{表['要夠']}\\b", 文):
            出.append(語.行('要夠', 名))
    for 值, 左, *份 in 價待:
        前 = [x for x in 數的 if x[3] < 文.find(左) + len(左)]
        頭 = re.search('(?i)(?:^|, |and |for |of |prices |sells |offers |stocks )(?:the )?(?P<物>[a-z][a-z -]*?),? (?:that |which )?(?:at|for|costs?|are|(?:normally |usually |regularly |originally |typically )?(?:fetch(?:e[sd])?|(?:sells?|sold|retails?|retailed) (?:for|at)|go for|goes for)|(?:is|are) (?:priced|tagged|marked) at) $', 左)
        if 頭 and (not 前):
            前 = [(_名(頭['物']), '', '', 0)]
        if not 前 and (not 份) and (後們 := [x for x in 數的 if re.fullmatch('(?i).*\\$?[\\d.]+(?: dollars?)? (?:each|apiece) for ', 文[:x[3]])]):
            前 = 後們[-1:]
        if not 前:
            return None
        出.append(語.行('單價', 前[-1][0], str(值), 份[0] if 份 else '1', 前[-1][1]))
    for _, 值 in 待:
        if len(數的) != 1:
            return None
        出.append(語.行('加工', 數的[0][0], str(值), ''))
    if any((not d['物'] for k in ('單價', '加工') for d in 語.取欄(出, k))):
        return None
    出 = _兩筆都是每個的(出)
    if 隻:
        出 = [語.改(x, 物=_幹(隻['包'])) if 語.種類(x) == '單價' and _幹(隻['包']) in x else x for x in 出]
    價名 = {d['物'].split()[-1] for d in 語.取欄(出, '單價')}
    出 = [語.行('單價', d['物'], d['多少'], '1', '') if 語.種類(x) == '加工' and (d := 語.取欄([x], '加工')[0])['物'].split()[-1] not in 價名 | {'它'} and re.search(f"(?i)\\bplus {re.escape(_寫的(錢們, d['多少']))}", 文) else x for x in 出]
    if __import__('概念.收費', fromlist=['費沒說多少']).費沒說多少(看):
        return None
    if 包:
        物 = _名(包['物'] or '')
        if not 物 and (賣 := re.search(f'(?i)\\b(?:sells?|sold|offers?|stocks?|carries) (?P<物>[a-z][a-z -]*?)(?: (?:only|solely|strictly|exclusively|just))? (?:in|by the)(?: [a-z]+){{0,2}} $', 文[:包.start()])) and (not re.search('(?i)\\b(?:them|it|those|these)\\b', 賣['物'])):
            物 = _名(賣['物'])
        出.append(語.行('包裝', _幹(包['包']), 包['幾'], 物 or '它'))
    return 出
