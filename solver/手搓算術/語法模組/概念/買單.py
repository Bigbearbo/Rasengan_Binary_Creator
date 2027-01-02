# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
from 基本.查 import 字式, 字的用處, 用處的字
我 = '買單'
_元 = '(?:\\$ ?(?P<甲>\\d+(?:\\.\\d+)?)|(?P<乙>\\d+(?:\\.\\d+)?)[- ](?P<分>dollars?|cents?)\\b)'
_論 = '(?: ?(?:each|apiece|a piece)\\b| (?:per|a|an|for each|for every|for one|for an?|/) (?P<論>[a-z]+)\\b)'

@lru_cache(None)
@lru_cache(1)
def _哪段() -> str:
    from 讀者寫行 import 字表 as 共用
    return f"(?:in the|at|on|in) (?i:{'|'.join(sorted((w for w in 共用()['哪天的字'] if w.isascii())))})"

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

def _品(字: str) -> str:
    名, 論 = _名(字)
    return 名 or 論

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
        if (份 := re.match(f"(?i)\\s*(?!(?:the|a|an|some|several|then|sells?|sold|resells?|resold)\\b)(?![a-z ]*\\b(?:it|them)\\b){_樣} (?:for|at) (?P<錢>{_元.replace('甲', '甲二').replace('乙', '乙二').replace('分', '分二')})(?!{_論.replace('論', '論二')}|,? each)", 文)) and _名(份['名'])[0]:
            return (_名(份['名'])[0], '份', F(1), _值(re.match(_元, 份['錢'])), None, 份.end())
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

def _各付各的(文: str) -> list:
    import 螺旋語 as 語
    文 = re.sub('^(?:Because|Since) [^,$\\d]*, ', '', 文.strip().rstrip('. '))
    出 = []
    from . import 塗掉幾成
    for k, 段 in enumerate(re.split(', and |, but |, while |, | and | but | while ', 文)):
        塗了, 成們 = 塗掉幾成.塗(段, None)
        if len(成們) == 1 and (m := re.fullmatch(f"(?P<誰>(?:(?:[Hh]er|[Hh]is|{字表()['稱呼']}) )?[A-Za-z]+(?:'s [a-z]+)?) (?:paid|pays|covered|covers|contributed|chipped in) {塗掉幾成.記號} of (?:the|their|this) (?:[a-z]+ )?(?:bill|cost|total|check|tab|price|rent)", re.sub('[’‘]', "'", 塗了))) and (_付的人(m['誰']) != '接'):
            出.append(語.行('各付', _付的人(m['誰']), f'{成們[0][0]}*'))
            continue
        m = re.fullmatch(f"(?P<誰>(?:(?:[Hh]er|[Hh]is|[Tt]heir|{字表()['稱呼']}) )?[A-Za-z]+(?:'s [a-z]+)?|[Tt]he {字表()['第幾個人']}(?: [a-z]+)?) (?:paid|pays|gave|gives|chipped in|contributed|covered|covers) (?:(?P<全>{_元})|(?P<剩>the (?:rest|remainder|remaining (?:amount|cost|balance|money)|other part)(?: of the [a-z]+)?))(?: (?:for|toward|towards) (?:the|a|an) [a-z ]+)?", 段)
        if not m:
            return []
        誰 = _付的人(m['誰'])
        出.append(語.行('各付', 誰, '剩' if m['剩'] else str(_值(m))))
    if len(出) == 1 and re.match(f"(?i)the {字表()['第幾個人']}\\b|[A-Z][a-z]+ gave ", 文):
        return 出
    return 出 if len(出) > 1 or (出 and (語.拆(出[0])[1]['多少'].endswith('*') or 文.endswith(('rest', 'remainder', 'amount', 'cost', 'balance')))) else []

def 各付幾成(文: str) -> bool:
    import 螺旋語 as 語
    們 = 語.取欄(_各付各的(文), '各付')
    return len(們) > 1 and any((d['多少'].endswith('*') for d in 們))

def _付的人(字: str) -> str:
    字 = re.sub(f"^(?:her|his|their|the|{字表()['稱呼'].lower()}) ", '', 字.lower())
    return '接' if 字 in 用處的字('做事的代名詞') and 字 != 'it' else 字

def _先拆開(句: str) -> list:
    元 = '(?:\\$\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars)'
    if (m := re.fullmatch(f'When (?P<前>[^,]*), (?P<後>(?:the|his|her|their) (?:receipt|bill|total|cashier)\\b[^,]*{元}[^,]*)', 句)):
        return [f"{m['前'][:1].upper()}{m['前'][1:]}.", m['後'][:1].upper() + m['後'][1:]]
    if (m := re.fullmatch(f'(?P<誰>[A-Z][A-Za-z. ]*?) (?:spent|paid|spends|pays) (?P<共>{元}) (?:on|for) (?P<甲>[a-z][a-z ]*?) at (?P<甲價>{元}) each and (?P<乙>[a-z][a-z ]*?) at (?P<乙價>{元}) each\\.', 句)):
        return [f"{m['誰'].split()[-1]} spent {m['共']}.", *(f"{m[k][:1].upper()}{m[k][1:]} cost {m[k + '價']} each." for k in ('甲', '乙'))]
    新 = re.sub(f', whereas (?=[^,]*{元})', ', and ', 句)
    新 = re.sub('(?i)\\b(total [a-z]+) for the (?:day|week|month|trip|visit)\\b(?= (?:is|was|came))', '\\1', 新)
    新 = re.sub(f'(?i)^((?:an?|the) [a-z]+ [a-z]+) for the [a-z ]+?(?= costs? {元})', '\\1', 新)
    return [新] if 新 != 句 else []

def _價目表(句: str) -> list:
    頭 = re.match('(?:[^,$\\d]*?(?:, where|:|\\b(?:lists?|listed|sells?|sold|offers?|offered|stocks?|posts?|posted|shows?|advertises?|prices)\\b)) ', 句)
    項式 = f"(?:the )?(?P<物>[a-z][a-z' -]*?) (?:at|for|costs?|are|is|sells? for|sells? at) (?P<錢>{_元})(?P<每> each| apiece| (?:per|an?) [a-z]+)?"
    段們 = re.split(', and |, | and ', 句[頭.end():].rstrip('. ')) if 頭 else []
    項們 = [re.fullmatch(項式, x) for x in 段們]
    if len(項們) < 2 or not all(項們):
        return []
    return [f"{m['物'][:1].upper()}{m['物'][1:]} cost {m['錢']}{m['每'] or ' each'}." for m in 項們]

def _換個次序(文: str) -> list:
    import 螺旋語 as 語
    if (m := re.fullmatch(f'For (?P<買>\\d+ .+), (?P<誰>[A-Za-z]+) (?:hands? over|handed over|pays?(?: with)?|paid(?: with)?|gives?|gave) (?P<錢>{_元})', 文.rstrip('. '))):
        誰 = m['誰'][:1].upper() + m['誰'][1:]
        return [*讀(f"{誰} buys {m['買']}."), 語.行('帶錢', '' if _付的人(誰) == '接' else 誰, str(_值(m)))]
    if (m := re.fullmatch(f'(?i)(?:the|his|her|their) payment (?:is|was) {_元}', 文.rstrip('. '))):
        return [語.行('帶錢', '', str(_值(m)))]
    if (m := re.fullmatch('(?:To|In order to) (?:obtain|get|have|buy) (?P<要>(?:no fewer than|no less than|at least) \\d+ [a-z]+), (?P<問>.+\\?)', 文)):
        return [*讀(f"He needs {re.sub('no (?:fewer|less) than', 'at least', m['要'])}."), *讀(m['問'][:1].upper() + m['問'][1:])]
    if (m := re.fullmatch(f"(?i)(?P<一>an?|each|every|one) (?P<包>[a-z]+) (?:contains|holds|has) (?P<裡>\\d+ [a-z]+(?: [a-z]+)?) and (?P<價>{字表()['是價錢']} {_元})", 文.rstrip('. '))):
        return 讀(f"{m['一']} {m['包']} of {m['裡']} {m['價']}.")
    if (m := re.fullmatch(f'After (?:paying for|buying) (?:both|all of them|them all|all (?:three|four|\\d+))(?: with (?:an? |her |his )?(?:(?:initial|starting|original) )?(?:balance|purse|budget) of {_元})?, (?P<問>.+\\?)', 文)):
        return [語.行('單上', '每樣', '1', '', ''), *([語.行('帶錢', '', str(_值(m)))] if m['甲'] or m['乙'] else []), *讀(m['問'][:1].upper() + m['問'][1:])]
    return []

def _同一個意思(文: str) -> str:
    if (m := re.fullmatch(f'[A-Z][a-z]+ (?:spends|spent|pays|paid) (?P<錢>{_元}) (?:buying|on|for) (?:each|every) (?P<物>[a-z]+(?: [a-z]+)?)', 文.rstrip('. '))):
        return f"Each {m['物']} costs {m['錢']}."
    if re.match(f"(?:One|1) [^$\\d]*{字表()['是價錢']} {_元}", 文):
        return re.sub('^(?:One|1) ', 'Each ', 文)
    if (m := re.fullmatch(f"[A-Z][^,$\\d]*? (?:{字表()['買']}|(?:is|are|was|were) buying) (?P<物>[a-z]+(?: [a-z]+)??)(?: from [a-z ]+?)? (?:for|at) (?P<錢>{_元}) (?:each|apiece)", 文.rstrip('. '))):
        return f"{m['物'][:1].upper()}{m['物'][1:]} cost {m['錢']} each."
    if re.match('All (?:of )?(?:the|his|her|their) [a-z]+ (?:cost|came|come)\\b', 文):
        return re.sub('^All (?:of )?(?:the|his|her|their) ', 'The ', 文)
    return ''

def _進場(文: str) -> list:
    import 螺旋語 as 語
    m = re.fullmatch(f'(?:An?|The) [a-z ]+? (?:costs?|charges?) {_元} to (?:enter|get in|get into|join|visit)(?:,? and (?P<後>.+))?', 文.rstrip('. '))
    if not m:
        return []
    餘 = 讀(m['後'][:1].upper() + m['後'][1:] + '.') if m['後'] else []
    return [語.行('單費', str(_值(m))), *餘]

def _一組各要(文: str) -> list:
    m = re.fullmatch('(?:Each|Every one) of (?:the |his |her |their )?(?P<幾>\\d+) (?:[a-z]+ ){1,2}?(?:needs?|gets?|got|requires?|has|orders?|ordered|buys?|bought) (?P<樣>.+)', 文.rstrip('. ')) or re.fullmatch('(?P<幾>\\d+) (?:[a-z]+ ){1,2}each (?:[a-z]+ed|gets?|got|buys?|bought|orders?|has|had|have|takes?|took|needs?) (?P<樣>.+)', 文.rstrip('. '))
    項們, 餘 = _項們(m['樣']) if m else ([], '')
    if not 項們 or 餘.strip() or any((x[2] is None or x[3] is not None or x[4] is not None for x in 項們)):
        return []
    import 螺旋語 as 語
    return [語.行('用到的', '、'.join((str(v) for v in (m['幾'], *(x[2] for x in 項們))))), *_寫([(x[0], x[1], x[2] * int(m['幾']), None, None, 0) for x in 項們], '')]

def _賣的那邊(文: str) -> list:
    import 螺旋語 as 語
    from . import 幾期, 賣的那邊
    問 = 文.rstrip().endswith('?')
    if 問 and (拆 := re.fullmatch('(?i)(?:if|when|suppose|given that) (?P<事>[^?]*\\d[^?]*), (?P<問>how (?:much|many (?:dollars|cents))\\b.+\\?)', 文.strip())) and 賣的那邊.問賺(幾期.抽(拆['問'], True)[0]):
        return [*讀(拆['事'][:1].upper() + 拆['事'][1:] + '.'), *讀(拆['問'][:1].upper() + 拆['問'][1:])]
    if (目 := ([] if 問 else 賣的那邊.各花多少(文))):
        return [y for 物, 錢 in 目 for 名 in [_品(物)] for y in (語.行('單價', 名, str(_值(re.match(_元, 錢))), '1', '份'), 語.行('單上', 名, '1', '份', ''))]
    if (目 := ([] if 問 else 賣的那邊.價目(文))):
        return [語.行('收錢', ''), *(語.行('單價', _品(物), str(_值(re.match(_元, 錢))), '1', _名(物)[1] if _名(物)[0] else '') for 物, 錢 in 目)]
    if not 問 and (賺了 := 賣的那邊.拆賺了(文)):
        餘 = 讀(賺了[0] + '.') if 賺了[0] else []
        return [*餘, 語.行('單共', str(_值(re.match(_元, 賺了[1]))), '')]
    if not 問 and (花 := 賣的那邊.拆花掉(文)):
        餘 = [語.行('收錢', ''), *讀(花[0] + '.')] if 花[0] else []
        return [*餘, 語.行('花掉的', str(_值(re.match(_元, 花[1]))))]
    if not 問 and 賣的那邊.賣一種(文):
        元三 = re.sub('<(甲|乙|分)>', '<\\1三>', _元)
        if (每 := re.fullmatch(f"[^$\\d]*?\\b(?:sells?|sold) {字式('每一個')} (?P<物>[a-z]+(?: [a-z]+)?) (?:for|at) (?P<錢>{元三})", 文.rstrip('. '))):
            return [語.行('收錢', ''), 語.行('單價', _名(每['物'])[0], str(_值(re.match(_元, 每['錢']))), '1', '')]
        餘 = _讀整句(文)
        return [語.行('收錢', ''), *餘] if 語.取(餘, '單價') else []
    if not 問 and (期 := 幾期.一期多少(文)):
        return [語.行('單價', 期[0], str(_值(re.match(_元, 期[1]))), '1', '')]
    if not 問 and re.search(_元, 文) and (_有('買', 文) or _有('付', 文)):
        餘 = _讀整句(文)
        return [語.行('買的價', ''), *餘] if 語.取(餘, '單價') else []
    if re.search(_元, 文):
        return []
    if not 問 and (日們 := 幾期.拆日子(文)):
        段們 = [(日, 讀(段 + '.')) for 段, 日 in 日們]
        return [y for 日, 們 in 段們 for y in (語.行('哪天', 日), *們)] if all((any((語.取(們, k) for k in ('單上', '送掉', '做出幾個'))) and (not 語.取(們, '不懂')) for _, 們 in 段們)) else []
    剩, 日 = 幾期.抽日子(文.strip().rstrip('.? '))
    if 問:
        if not 日 and (段 := re.search(f' {_哪段()}$', 剩)):
            剩, 日 = (剩[:段.start()], 段[0].split()[-1])
        剩 = re.sub(f"(?i) {字表()['說今天']}$", '', 剩)
    剩, 期們 = 幾期.抽(剩, 問)
    期們 = [*期們, 語.行('問哪天' if 問 else '哪天', 日)] if 日 else 期們
    if 問 and (賺 := 賣的那邊.問賺(剩)):
        return [*期們, 語.行('求單', '共', _名(賺[0])[0] if 賺[0] else '', '', 賺[1], ''), 語.行('求收', '')]
    if not 問 and (樣們 := 賣的那邊.做了什麼(剩)):
        return [*期們, *(語.行('做出幾個', _品(物), 幾, _名(物)[1] if _名(物)[0] else '') for 幾, 物 in 樣們)]
    if not 期們:
        return []
    if not re.search('\\d', 剩) and (not 問):
        return 期們 if len(剩.split()) < 3 else []
    餘 = 讀(剩 + ('?' if 問 else '.'))
    return [*期們, *餘] if 餘 and (not any((語.種類(x) == '不懂' for x in 餘))) else []

def 讀(句: str, 底=None) -> list:
    if re.search('(?i)\\b(?:spen[dt]|paid|pay) (?:on )?net\\b', 句):
        return []
    if re.search('(?i)\\b(?:deposit|withdr[ae]w)', 句) and __import__('放在別處').有存進去([句]):
        return []
    import 先算再問
    from . import 賣的那邊
    句 = 賣的那邊.一個的價(句)
    數寫 = ' '.join(先算再問.句們(句))
    if 句.rstrip().endswith('?'):
        if (假 := re.fullmatch('If (?P<事>[^,?]*\\d[^,?]*), (?P<問>[^?]+\\?)', 數寫)) and (事 := 讀(假['事'][:1].upper() + 假['事'][1:] + '.')) and 事[0].startswith('單共｜') and (問 := 讀(假['問'][:1].upper() + 假['問'][1:])):
            return [*事, *問]
        if (期 := re.fullmatch(f"(?:{__import__('拔問')._或('命令')}|What (?:is|was)) the (?P<期>monthly|weekly|daily|yearly|hourly) (?:cost|price|fee|charge|rate)(?: in (?:dollars|cents))?[.?]", 數寫)):
            import 螺旋語 as 語
            return [語.行('求單', '價', {'daily': 'day'}.get(期['期'], 期['期'][:-2]), '', '元', '')]
        if (原 := re.fullmatch('What (?:is|was) the (?:original|regular|full|normal) price (?:per|of each|of one|for each|for one) (?P<物>[a-z]+)(?: before the (?:coupon|discount|voucher))?\\?', 數寫)):
            import 螺旋語 as 語
            return [語.行('求單', '價', _品(原['物']), '', '元', '原')]
        if (貴 := re.fullmatch('How (?:much|many (?P<幣>[a-z]+)) more (?:does|do|did|is|are|will) (?:the |an? )?(?P<甲>[a-z]+(?: of [a-z]+| [a-z]+)??) cost(?: than (?:the |an? )?(?P<乙>[a-z]+(?: of [a-z]+| [a-z]+)?))?\\?', 數寫)) and (not 貴['幣'] or 貴['幣'] in 用處的字('錢的單位')):
            import 螺旋語 as 語
            兩 = [(' of '.join((y for y in (_名(x)[1], _名(x)[0]) if y)), '') if x else ('', '') for x in (貴['甲'], 貴['乙'])]
            return [語.行('求單', '價差', 兩[0][0], 兩[1][0], '分' if (貴['幣'] or '').startswith('cent') else '元', '')]
        if (付 := re.fullmatch('How (?:much|many dollars) (?:do|will|did|would) (?P<們>\\d+ [a-z]+(?:,? (?:and )?\\d+ [a-z]+)+) (?:pay|spend)(?: in all| in total| altogether)?\\?', 數寫)):
            return 讀(f"How much do {付['們']} cost?")
        if (剩 := re.fullmatch(f'How (?:much|many dollars)(?: money)? (?:is|are|will be) left from (?:an?|the|his|her|their) (?P<錢>{_元}|\\d+(?:\\.\\d+)?-dollar) budget\\?', 數寫)):
            import 螺旋語 as 語
            return [語.行('單付', str(F(re.search('\\d+(?:\\.\\d+)?', 剩['錢'])[0]))), 語.行('求單', '找', '', '', '元', '')]
    elif (免 := __import__('概念.收費', fromlist=['滿了免']).滿了免(數寫)):
        import 螺旋語 as 語
        return [語.行('滿免', *(str(_值(re.match(_元, x))) for x in 免[:2]), 免[2])]
    elif (少 := re.search(f'(?i)(?P<錢>{_元}|\\d+(?:\\.\\d+)?%) off\\b.*\\bminimum (?:spend|spending|purchase|order|amount)\\b', 數寫)) and len(re.findall('\\d+', 數寫)) == 1:
        import 螺旋語 as 語
        return [語.行('滿減', '沒說', '算', *(('成', str(F(少['錢'][:-1]) / 100)) if 少['錢'].endswith('%') else ('元', str(_值(re.match(_元, 少['錢']))))))]
    elif (第 := 賣的那邊.第幾個的價(句)) and (前 := [x for x in 讀(第[0]) if not x.startswith('收錢｜')]) and (len((價 := __import__('螺旋語').取欄(前, '單價'))) == 1) and (not any(('不懂｜' in x for x in 前))):
        import 螺旋語 as 語
        那個 = F(價[0]['多少']) / 2 if 第[2].startswith('half') else F(0) if 第[2] == 'free' else _值(re.match(_元, 第[2]))
        return [*前, 語.行('第幾個', 價[0]['物'], str(第[1]), str(那個), '每' if 第[3] else '')]
    elif (工 := re.fullmatch(f"(?:An?|The|[A-Z][a-z]+'s) [a-z]+(?: [a-z]+)? pa(?:ys|id) (?:(?:(?:its|the|his|her|their) )?(?P<誰>[a-z]+s|him|her|them|[A-Z][a-z]+) )?(?P<錢>.+?) (?P<每>(?:for (?:each|every)|per) .+?)(?P<做> (?:made|[a-z]+ed))?\\.?", 數寫)) and re.fullmatch(_元, 工['錢']) and (工['誰'] or 工['做']):
        return ['收錢｜', *(x for x in 讀(f"He is paid {工['錢']} {工['每']}.") if x not in ('收錢｜', '買的價｜'))]
    elif (兩段 := re.fullmatch(f'(?P<前>.+? \\d+ (?P<物>[a-z]+(?: [a-z]+)??)) (?:(?P<時>{_哪段()}) and (?P<又>\\d+)(?: more)?(?: (?P=物))? (?P<時二>{_哪段()})|and then (?P<又二>\\d+)(?: more)? (?P=物))\\.?', 數寫)) and any((__import__('螺旋語').取(讀(兩段['前'] + '.'), k) for k in ('單上', '做出幾個'))):
        import 螺旋語 as 語
        前 = 讀(兩段['前'] + '.')
        單 = [d for 種 in ('單上', '做出幾個') for d in 語.取欄(前, 種)]
        if len(單) != 1 or not 單[0]['幾個'] or (not 兩段['又二'] and 兩段['時'] == 兩段['時二']):
            return [語.行('不懂', 我, '分兩段說的，讀不懂', '')]
        if 兩段['又二']:
            return [語.改(x, 幾個=str(F(單[0]['幾個']) + F(兩段['又二']))) if 語.種類(x) in ('單上', '做出幾個') else x for x in 前]
        各 = [y for 時, 幾 in ((兩段['時'], 單[0]['幾個']), (兩段['時二'], 兩段['又'])) for y in (語.行('哪天', 時.split()[-1]), 語.行('單上', 單[0]['物'], 幾, 單[0]['論'], 單[0].get('誰', '')))]
        return [*(x for x in 前 if 語.種類(x) not in ('單上', '做出幾個')), *各]
    elif not 句.rstrip().endswith('?') and (沒 := re.search('(?i)\\b(?P<誰的>its|their|the) (?:price|cost)s?(?: of (?:the |each |a |an )?(?P<物>[a-z]+))? (?:is|are|was|were) (?:not (?:stated|given|known|said|listed|mentioned|told)|unknown|unstated)\\b', 數寫)) and (not re.search('\\d', 數寫)):
        import 螺旋語 as 語
        頭 = re.match('(?i)(?:the|his|her|their) (?P<物>[a-z]+)', 數寫)
        return [語.行('單上', 'the ' + (沒['物'] or (頭['物'] if 頭 and 沒['誰的'].lower() != 'the' else '') or 'other thing'), '', '', '')]
    elif (特 := re.fullmatch(f'(?:An?|The) [a-z]+ (?:(?:is|was) offering|offers|offered|has|had) an? (?:special|deal|sale|special offer|promotion) on (?P<物>[a-z]+(?: [a-z]+)?) (?:for|at) (?P<錢>.+?) (?:each|apiece)\\.?', 數寫)) and re.fullmatch(_元, 特['錢']):
        return 讀(f"The {特['物']} cost {特['錢']} each.")
    elif (加每 := (re.fullmatch('(?P<東>An? [a-z]+(?: [a-z]+)?) costs? (?P<固>[^,]+?) for (?:an? |the )?[a-z]+ plus (?P<每>[^,]+?) (?:per|for each|for every) (?P<位>[a-z]+)(?: for (?:an? |the )?[a-z]+)?\\.?', 數寫) if 賣的那邊.兩筆都是錢(數寫) else None)):
        import 螺旋語 as 語
        return [語.行('單價', _名(re.sub('^An? ', '', 加每['東']))[0], str(_值(re.match(_元, 加每['每']))), '1', _品(加每['位'])), 語.行('單費', str(_值(re.match(_元, 加每['固']))))]
    elif (券 := re.fullmatch(f'(?P<前>.+?) after (?:using|applying|redeeming) (?:an?|one|the) (?P<錢>{_元}|\\d+(?:\\.\\d+)?-dollar)(?: off)? (?:coupon|voucher|gift card)(?: (?:on|for|to|toward) (?:the|his|her|their) (?:(?:entire|whole|total) )?(?:order|purchase|bill))?\\.?', 數寫)):
        import 螺旋語 as 語
        前 = 讀(券['前'] + '.')
        return [*前, 語.行('滿減', '0', '算', '元', re.search('\\d+(?:\\.\\d+)?', 券['錢'])[0])] if 語.取(前, '單共') and (not any(('不懂｜' in x for x in 前))) else [語.行('不懂', 我, '用折價券以前那一段沒讀懂', '')]
    elif (整折 := re.fullmatch('(?i)(?:(?P<前>.+?),? (?:but|and) )?(?:the |an? )?[a-z]+ (?:receives?|received|gets?|got) (?:an? )?(?P<成>\\d+(?:\\.\\d+)?)(?:%| percent) (?:discount|off)(?: on| off)? (?:the|his|her|their) (?:entire|whole|total) (?:purchase|order|bill)\\.?', 數寫)):
        import 螺旋語 as 語
        前 = 讀(整折['前'] + '.') if 整折['前'] else []
        return [*(x for x in 前 if x != '收錢｜'), 語.行('滿減', '0', '算', '成', str(F(整折['成']) / 100))] if not any(('不懂｜' in x for x in 前)) else [語.行('不懂', 我, '打折以前那一段沒讀懂', '')]
    elif (每裝 := re.fullmatch('(?i).+? (?:packs?|packed|puts?|places?|placed|loads?|loaded) (?P<幾>\\d+) (?P<物>[a-z]+) (?:into|in) each of (?:the )?(?P<個>\\d+) (?P<包>[a-z]+)\\.?', 數寫)):
        import 螺旋語 as 語
        return [語.行('單上', _品(每裝['物']), str(int(每裝['幾']) * int(每裝['個'])), '', '')]
    elif (退 := re.fullmatch(f'(?P<前>.+?),? and (?:then |later )?(?:receives?|gets?|got|received) an? (?P<錢>{_元}) (?:refund|rebate)\\.?', 數寫)):
        import 螺旋語 as 語
        前 = 讀(退['前'] + '.')
        return [*前, 語.行('滿減', '0', '算', '元', str(_值(re.match(_元, 退['錢']))))] if 前 and (not any(('不懂｜' in x for x in 前))) else [語.行('不懂', 我, '退錢以前那一段沒讀懂', '')]
    elif (起 := re.fullmatch(f'(?P<誰>[A-Z][a-z]+) (?:starts?|started|begins?|began) with (?P<有>{_元}),? (?:and )?(?P<後>(?:pays?|paid|spends?|spent) [^,]+?)(?P<退>,? and (?:then |later )?(?:receives?|gets?|got|received) an? [^,]+ (?:refund|rebate))?\\.?', 數寫)) and re.fullmatch(f'[a-z]+ {_元}', 起['後']):
        import 螺旋語 as 語
        尾 = [語.行('滿減', '0', '算', '元', str(_值(re.search(_元, 起['退']))))] if 起['退'] else []
        return [*尾, 語.行('帶錢', 起['誰'], str(_值(re.match(_元, 起['有'])))), 語.行('單共', str(_值(re.search(_元, 起['後']))), '')]
    elif (桌 := 賣的那邊.一個坐幾個(數寫)):
        import 螺旋語 as 語
        return [語.行('單價', _品(桌[0]), str(_值(re.match(_元, 桌[3]))), '1', ''), 語.行('包裝', _品(桌[0]), 桌[1], _品(桌[2])), 語.行('要夠', _品(桌[2]))]
    elif (幾月 := re.fullmatch(f'(?P<東>.+?) costs? (?P<錢>{_元}) for (?P<幾>\\d+) (?P<期>[a-z]+)(?: at an? (?:(?:constant|fixed|flat|steady|equal) )?[a-z]+ (?:price|rate|cost|fee))\\.?', 數寫)):
        import 螺旋語 as 語
        return [語.行('單上', _品(幾月['期']), 幾月['幾'], '', ''), 語.行('單共', str(_值(re.match(_元, 幾月['錢']))), '')]
    elif (包 := re.fullmatch(f'(?P<包>An? (?P<包名>[a-z]+)(?: of (?P<裡>[a-z]+))?) costs? (?P<錢>{_元}) and (?:contains?|holds?|has|includes?) (?P<幾>\\d+) (?P<物>[a-z]+)\\.?', 數寫)):
        import 螺旋語 as 語
        return [語.行('單價', _品(包['包名']), str(_值(re.match(_元, 包['錢']))), '1', ''), 語.行('包裝', _品(包['包名']), 包['幾'], _品(包['物']))]
    elif (只 := 賣的那邊.只說第幾個(句)):
        import 螺旋語 as 語
        return [語.行('第幾個', '', str(只[0]), f'原價×{只[1]}', '每' if 只[2] else '')]
    elif (加 := re.fullmatch(f'(?P<前>.+?),? (?:plus|and) an? (?:1-time|one-time|flat|single|extra) (?P<錢>{_元}) (?:bonus|fee|charge|tip)\\.?', 數寫)) and (前 := 讀(加['前'] + '.')) and (not any(('不懂｜' in x for x in 前))):
        import 螺旋語 as 語
        return [*前, 語.行('單費', str(_值(re.match(_元, 加['錢']))))]
    elif (半 := 賣的那邊.半價的(數寫)):
        import 螺旋語 as 語
        值 = _值(re.match(_元, 半[0]))
        return [語.行('單價', 半[1], str(值), '1', ''), 語.行('單價', 半[2], str(值 / 2), '1', ''), 語.行('用到的', '1/2')]
    elif (個 := 賣的那邊.每個多少幾個(數寫)) and (一個 := 讀(個[0])) and (not any(('不懂｜' in x for x in 一個))) and (len(__import__('螺旋語').取欄(一個, '單價')) == 1):
        import 螺旋語 as 語
        return [*一個, 語.行('單上', 語.取欄(一個, '單價')[0]['物'], 個[2], '', '')]
    elif len((段們 := (__import__('概念.收費', fromlist=['幾筆']).幾筆(數寫) if re.search('(?i)\\bha(?:s|ve)\\b|\\bplus\\b.*\\bper\\b.* for [a-z]+\\.?$', 數寫) else []))) == 2 and all((讀們 := [讀(str(x)) for x, _ in 段們])) and (not any(('不懂｜' in x for 讀的 in 讀們 for x in 讀的))):
        return [x for 讀的 in 讀們 for x in 讀的]
    elif (那些 := __import__('概念.收費', fromlist=['那些個每一個']).那些個每一個(數寫)) and (not __import__('概念.收費', fromlist=['每件的筆']).每件的筆(那些[2])) and (一個 := 讀(re.sub('(?<!^)\\b(?:for|on) one\\b', 'a', 那些[2]))) and ([d['物'] for d in __import__('螺旋語').取欄(一個, '單價')] == [那些[1]]) and (not any(('不懂｜' in x or x.startswith('單上｜') for x in 一個))):
        import 螺旋語 as 語
        return [*一個, 語.行('單上', 那些[1], 那些[0], '', '')]
    elif (筆們 := 賣的那邊.幾筆沒名字的(數寫)):
        import 螺旋語 as 語
        出 = [x for i, 筆 in enumerate(筆們, 1) for x in (語.行('單價', f'purchase {i}', str(_值(re.match(_元, 筆))), '1', ''), 語.行('單上', f'purchase {i}', '1', '', ''))]
        後 = 數寫.split(筆們[-1], 1)[1].strip(' .,')
        餘 = [語.行('單付', 語.拆(x)[1]['多少']) if 語.種類(x) == '單共' else x for x in 讀(f'He {後[4:]}.')] if 後.startswith('and ') else []
        return [*出, *餘] if not 後 or (餘 and (not any(('不懂｜' in x for x in 餘)))) else [語.行('不懂', 我, '有一個數不知道是單子上的哪一格', '')]
    elif (m := (re.fullmatch(f"(?:If )?(?:The |An? )?(?P<誰>[A-Za-z']+)(?: [a-z]+)*? (?:items|goods|products|things|groceries|merchandise|an order|a purchase|cart|basket|order|purchase)(?: that)? (?:total|totals|totaling|totalling|worth|costing|cost|of|for|is|comes to) (?P<錢>{_元})\\.?", 數寫) or re.fullmatch(f"(?:If )?(?P<誰>[A-Za-z']+)(?: [a-z]+)*? (?P<錢>{_元}) (?:worth )?of (?:items|goods|products|things|groceries|merchandise)\\.?", 數寫))):
        import 螺旋語 as 語
        return [語.行('單共', str(_值(re.match(_元, m['錢']))), '')]
    import 分段價
    if 分段價.字表()['包含'].search(數寫) and any((x.startswith('段期｜頭｜') for x in 分段價.讀(句))):
        import 螺旋語 as 語
        return [語.行('不懂', 我, '一個月裡包著幾個，歸 分段價', '')]
    行 = _賣的那邊(數寫) or _讀整句(句, 底)
    if 行 and (not 句.rstrip().endswith('?')) and re.search('(?i)\\b(?:must|ha(?:s|ve) to|needs? to)(?: also)? (?:pay|spend)\\b', 數寫) and ('不懂｜' not in ''.join(行)):
        import 螺旋語 as 語
        return [*(x for x in 行 if 語.種類(x) != '買的價'), *(語.行('跟著付', d['物']) for d in 語.取欄(行, '單價'))]
    if 行 and '不懂｜' in 行[0] and (not 句.rstrip().endswith('?')) and (花 := 賣的那邊.花在幾樣(數寫)) and (len({x[1] for x in 花[1]}) == len(花[1])):
        import 螺旋語 as 語
        誰 = '接' if 花[0] in ('He', 'She', 'They', 'It') else 花[0] if _是人(花[0]) or (花[0][:1].isupper() and ' ' not in 花[0]) else ''
        return [語.行('買的價', ''), *([語.行('誰買', 誰)] if 誰 not in ('', '接') else []), *(x for 錢, 名 in 花[1] for x in (語.行('單價', _品(名), str(_值(re.match(_元, 錢))), '1', ''), 語.行('單上', _品(名), '1', '', 誰)))]
    if 行 and '不懂｜' in 行[0] and (那裡 := re.fullmatch('(?:There (?:are|were)|(?:The |An? )?[A-Za-z]+(?: [a-z]+)? (?:has|have|had)) (?P<幾>\\d+) (?P<物>[a-z]+)\\.?', 數寫)):
        import 螺旋語 as 語
        return [語.行('那裡有', _名(那裡['物'])[0], 那裡['幾'])]
    if 行:
        import 螺旋語 as 語
        from . import 漲跌
        if 語.取欄(行, '單價') and 漲跌.逐筆存領(句):
            return [語.行('不懂', 我, '逐筆存領給的是每筆金額', '')]
    from . import 賣的那邊
    if 句.rstrip().endswith('?') and 賣的那邊.問淨(數寫):
        import 螺旋語 as 語
        行 = [*(行 or [語.行('求單', '淨', '', '', '元', '')]), 語.行('求淨', '')]
    if not 行 and 句.rstrip().endswith('?') and (一件 := __import__('概念.收費', fromlist=['問一件的']).問一件的(數寫)):
        import 螺旋語 as 語
        行 = [語.行('求單', '價', 一件, '', '元', '')]
    if 行 and 句.rstrip().endswith('?') and (哪 := __import__('概念.收費', fromlist=['問哪筆']).問哪筆(數寫)):
        import 螺旋語 as 語
        行 = [*行, 語.行('問哪筆', 哪[0]), 語.行('問哪樣的', 哪[1])]
    if not 行 and (not 句.rstrip().endswith('?')):
        import 接基本行
        import 螺旋語 as 語
        if any((d['怎麼跟'] == '倍' for d in 語.取欄(底 or 接基本行.基本行(句), '數'))):
            return [語.行('不懂', 我, '有一句說幾倍，沒讀進單子', '')]
        這句 = 底 or 接基本行.基本行(句)
        if any((d['哪種'] == '又一份' for d in 語.取欄(這句, '用處'))) and any(('沒說幾個' in 字的用處(d['值'].lower()) for d in 語.取欄(這句, '數'))):
            return [語.行('不懂', 我, '另一個裡面有幾個，沒說', '')]
    if (打 := (re.search(f'{_元} (?:a|per|each|every|for a|by the) (?:12|dozen)\\b', 數寫) if 行 and (not any(('不懂｜' in x for x in 行))) else None)):
        import 螺旋語 as 語
        行 = [*行, 語.行('用到的', f'{_值(打)}、12')]
    if (分們 := (re.findall('\\b(\\d+(?:\\.\\d+)?) cents?\\b', 數寫) if 行 and (not any(('不懂｜' in x for x in 行))) else [])):
        import 螺旋語 as 語
        行 = [*行, 語.行('用到的', '、'.join(分們))]
    return 行

def _讀整句(句: str, 底=None) -> list:
    import 螺旋語 as 語
    from . import 分攤, 固定加每次, 收費, 退和減
    import 先算再問
    數寫 = ' '.join(先算再問.句們(句))
    if not re.search('\\d', 數寫) and re.search('(?i)\\b(?:costs?|is|are|charges?) extra\\b', 數寫):
        return [語.行('不懂', 我, '另外加的那筆，多少沒說', '')]
    if (m := (re.fullmatch(f'(?i)(?:not (?:counting|including)|excluding|without(?: counting)?) (?:an?|the|his|her|their) (?P<費>{_元}) (?P<名>[a-z ]+?), (?P<後>.+)', 數寫.rstrip('. ')) or re.fullmatch(f'(?i)(?P<後>.+?),? (?:not (?:counting|including)|excluding) (?:an?|the|his|her|their) (?P<費>{_元}) (?P<名>[a-z ]+)', 數寫.rstrip('. ')))):
        餘, 費 = (讀(m['後'][:1].upper() + m['後'][1:] + '.'), _值(re.match(_元, m['費'])))
        共們 = 語.取欄(餘, '單共')
        return [語.行('用到的', 共們[0]['多少']), 語.行('單費', str(費)), *(語.改(x, 多少=str(F(共們[0]['多少']) + 費)) if 語.種類(x) == '單共' else x for x in 餘)] if len(共們) == 1 else [語.行('不懂', 我, '不含的那筆，不知道加在哪裡', '')]
    if (每個 := 收費.那些個每一個(數寫)) and (筆們 := 收費.每件的筆(每個[2])):
        return [語.行('單上', 每個[1], 每個[0], '', ''), *(語.行('每件一筆', 物, str(_值(re.match(_元, 錢))), 名) for 物, 錢, 名 in 筆們)]
    if (筆們 := 收費.每件的筆(數寫)):
        return [語.行('每件一筆', 物, str(_值(re.match(_元, 錢))), 名) for 物, 錢, 名 in 筆們]
    if (行 := (_進場(數寫) or _一組各要(數寫))):
        return 行
    if (m := re.match(f"(?:[A-Z][a-z]+'s|His|Her|Their) (?P<稱>[a-z]+) (?={字表()['買']} )", 數寫)) and _是人(' for ' + m['稱']):
        稱 = m['稱'][:1].upper() + m['稱'][1:]
        return [語.行('誰買', 稱), *(語.改(x, 誰=稱) if 語.種類(x) in ('單上', '單共') else x for x in 讀(f'He {數寫[m.end():]}') if 語.種類(x) != '誰買')]
    if (m := re.fullmatch(f"(?P<問>How (?:much|many (?:dollars|cents))\\b[^?$\\d]*?) if (?P<事>[A-Z][a-z]+ {字表()['買']} \\d.*? and (?:his|her) [a-z]+ {字表()['買']} \\d[^?]*)\\?", 數寫.strip())):
        return [*讀(m['事'] + '.'), *讀(m['問'] + '?')]
    if (m := re.fullmatch('(?i)how (?:much|many (?:dollars|cents)) more (?:does|do|did|is) (?:an?|one|the) (?P<甲>[a-z]+(?: [a-z]+)??)(?: costs?)?(?: than (?:an?|one|the) (?P<乙>[a-z]+(?: [a-z]+)??))?(?: costs?)?\\?', 數寫.strip())):
        return [語.行('求單', '價差', _名(m['甲'])[0], _名(m['乙'])[0] if m['乙'] else '', '元', '')]
    if (m := re.fullmatch('(?i)how (?:much|many [a-z]+) more [a-z]+ (?P<甲幾>\\d+) (?P<甲>[a-z]+(?: [a-z]+){0,2}?)(?: costs?)? than (?P<乙幾>\\d+) (?P<乙>[a-z]+(?: [a-z]+){0,2}?)(?: costs?)?\\?', 數寫.strip())):
        樣們 = [(_名(m[k]), m[k + '幾']) for k in ('甲', '乙')]
        return [*(語.行('單上', 名[0], 幾, 名[1], '問') for 名, 幾 in 樣們), 語.行('求單', '價差', 樣們[0][0][0], 樣們[1][0][0], '元', '')]
    if (m := re.fullmatch(f'(?P<樣們>\\d+ [a-z]+(?:, \\d+ [a-z]+)*,? and \\d+ [a-z]+) (?:cost|costs|cost a total of) {_元}', 數寫.rstrip('. '))) and any((not _名(w)[0] for _, w in re.findall('(\\d+) ([a-z]+)', m['樣們']))):
        return [*(語.行('單上', _品(w), 幾, '', '') for 幾, w in re.findall('(\\d+) ([a-z]+)', m['樣們'])), 語.行('單共', str(_值(m)), '')]
    if (換 := _同一個意思(數寫)):
        return 讀(換)
    if (m := re.fullmatch(f"(?i)(?:the|his|her|their) (?:sales )?(?:tax|{收費.字表()['自己就是一筆費']})(?: (?:fee|charge|cost)s?)? (?:is|was|costs?|comes? to|came to) {_元}", 數寫.rstrip('. '))):
        return [語.行('單費', str(_值(m)))]
    if (換 := re.fullmatch('(?P<買>\\d+ [a-z ]+?) (?:was|were) (?:bought|purchased|ordered) by (?P<誰>[A-Z][a-z]+)(?P<後>[^.]*)\\.', 數寫 if 數寫.endswith('.') else 數寫 + '.')):
        return 讀(f"{換['誰']} bought {換['買']}{換['後']}.")
    if (m := re.fullmatch(f"(?i)[a-z]+ (?:also )?{字表()['付']} (?:another |an (?:extra|additional) )?{_元} (?:for|in) (?:the )?{收費.字表()['自己就是一筆費']}(?: (?:fee|charge|cost)s?)?", 數寫.rstrip('. '))):
        return [語.行('單費', str(_值(m)))]
    if re.search('(?i)\\b(?:in all|in total|altogether|total)\\b', 數寫) and (去 := re.sub('(?i),? including (?:the )?(?:sales )?(?:tax|tip|shipping|delivery|fees?)(?: and (?:the )?(?:tax|tip|shipping|delivery|fees?))?(?=\\.?$)', '', 數寫)) != 數寫 and (not re.search('\\d%', 數寫)):
        return 讀(去)
    if (m := re.fullmatch(f"(?P<誰>[A-Za-z]+) {字表()['買']} (?:both(?: of them)?|all (?:of them|two|three|four|\\d+)|one of each)", 數寫.rstrip('. '))):
        return [語.行('誰買', m['誰']), 語.行('單上', '每樣', '1', '', '' if _付的人(m['誰']) == '接' else m['誰'])]
    if (行 := _換個次序(數寫)):
        return 行
    if (換 := re.match('(?:His|Her|Their|My) (?:[a-z]+ ){1,3}(?=[A-Z][a-z]+ [a-z])', 句)):
        return 讀(句[換.end():])
    if (換 := re.match('(?:At|In|On|During|After|Before|Inside|Meanwhile|Later|Then|Next)\\b[^,\\d$]*, (?=(?:(?:[Hh]is|[Hh]er|[Tt]heir) [a-z ]+)?[A-Z][a-z]+ [a-z]|(?:he|she|they) [a-z])', 句)):
        餘 = 句[換.end():]
        return 讀(餘[:1].upper() + 餘[1:])
    段們 = re.split(f"(?:,| ;)? (?:while|and|but|whereas) (?=(?:(?:(?:his|her) [a-z ]+)?[A-Z][a-z]+|(?:his|her) [a-z]+) {字表()['買']} )", 句) if re.match(f"[A-Z][a-z]+ {字表()['買']} ", 句) else []
    if len(段們) > 1:
        return [x for 段 in 段們 for x in 讀(段.rstrip('. ,')[:1].upper() + 段.rstrip('. ,')[1:] + '.')]
    if (換 := re.match('(?P<誰>(?:An?|The) (?:[a-z]+ ){1,2})of (?P<們>\\d+ [a-z]+ and (?:some|several|\\d+) [a-z]+) (?P<付>(?:paid|pays|spent|spends) \\$?\\d+(?: dollars)?)(?P<後>[^\\d]*)$', 數寫)):
        return 讀(f"{換['誰']}{換['付']} for {換['們']}.")
    if (換 := (re.match('(?:An?|The) (?:[A-Za-z]+ ){1,3}of (?=\\d+ (?:[a-z]+ )?(?P<人>[a-z]+) (?!of\\b)(?:who |that )?' + 字表()['買'] + ')', 數寫) or re.match('(?:An?|The) (?:[A-Za-z]+ ){1,3}of (?=\\d+ (?P<人>[a-z]+) (?!of\\b))', 數寫))):
        import 文法部件
        from 大類小類 import 屬於
        if {*文法部件.型別(_幹(換['人'])), *文法部件.型別(換['人'])} & {'人', '一群人'} or 屬於(_幹(換['人']), 'person'):
            return 讀(數寫[換.end():].rstrip('. ') + '.')
    if (換 := re.fullmatch('(?P<買>\\d+ [a-z ]+?) (?:was|were) (?:bought|purchased|ordered)\\.?', 數寫)):
        return [語.改(x, 誰='有人') if 語.種類(x) == '單上' else x for x in 讀(f"He bought {換['買']}.")]
    if 句.rstrip().endswith('?'):
        問 = re.sub('(?i),? (?:after|with|including) (?:checking for |applying |counting )?(?:any|the|all|all the|every) (?:possible |applicable |available )?discounts?(?: (?:is|are|was|were) (?:applied|taken|given))?(?=\\?)', '', 句.rstrip())
        問 = re.sub("(?i)^what (?:is|was|will be) each (?P<人>[a-z]+)(?:'s|’s) (?:equal |fair )?(?:share|part|portion)(?: of the (?:cost|bill|total|total cost))?\\?$", 'How much did each \\g<人> pay?', 問)
        問 = re.sub('(?i)\\b(?P<做>do|does|did|will|must|should) each of (?:the|these|those) \\d+ (?=(?:[a-z]+ )?[a-z]+ (?:pay|owe|spend|contribute)\\b)', '\\g<做> each ', 問)
        if 問 != 句.rstrip():
            return 讀(問)
        if (m := 固定加每次.說了不算(數寫)):
            return [*讀(數寫[:m.start()] + 數寫[m.end():]), 語.行('單費', '不算')]
        if re.search('\\bowes? (?:[A-Z][a-z]+|him|her|them)\\b', 數寫):
            return [語.行('不懂', 我, '誰欠誰多少，不歸單子', '')]
        if (m := re.fullmatch(f"(?i)how (?:much(?: money)?|many dollars) (?:did|does|will) the (?P<誰>{字表()['第幾個人']}(?: [a-z]+)?) (?:pay|have to pay|need to pay|contribute)\\?", 數寫.strip())):
            return [語.行('求單', '共', '', '', '元', m['誰'].lower()), 語.行('求分', '一人')]
    elif (m := re.fullmatch(f'[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+ (?:shared?|split|ordered|had) (?:a|an|the) {_元} [a-z ]+\\.?', 數寫.strip())):
        return [語.行('一起買', str(len(re.findall('[A-Z][a-z]+', 數寫)))), 語.行('單共', str(_值(m)), '')]
    elif (付們 := _各付各的(句)):
        return 付們
    elif (段們 := _先拆開(句.strip())):
        return [x for 段 in 段們 for x in 讀(段)]
    elif (段們 := _價目表(句.strip())):
        return [x for 段 in 段們 for x in 讀(段)]
    elif (換 := re.fullmatch('(?P<前>[^,]*\\$[^,]*), (?:and|but) (?P<後>(?:any |all |every |the )?(?:orders?|purchases?|bills?|totals?)\\b[^,]*(?:discount|off)\\b[^,]*)', 句.strip())):
        return [*讀(換['前'] + '.'), *讀(換['後'][:1].upper() + 換['後'][1:])]
    if re.search('\\bof each\\b', 數寫) and (拿 := 退和減.抽(數寫))[1] and re.search('\\bof each\\b', 拿[0]):
        return [*拿[1], *讀(拿[0] + '.')]
    if (m := re.match(f"(?P<誰>[A-Z][a-z]+) {字表()['買']} (?P<幾>\\d+|one) of each(?: {字表()['每一樣']})?(?: and (?=[a-z]+ ))?(?P<後>[^,]*)$", 數寫.rstrip('. '))):
        後 = 讀(f"{m['誰']} {m['後']}.") if m['後'].strip() else []
        return [語.行('誰買', m['誰']), 語.行('單上', '每樣', '1' if m['幾'] == 'one' else m['幾'], '', '' if _付的人(m['誰']) == '接' else m['誰']), *後]
    if (換 := re.search('\\bamong (?:the |all )?(?P<幾>\\d+) of them\\b', 數寫)):
        return 讀(f"{數寫[:換.start()]}among all {換['幾']} people{數寫[換.end():]}")
    if 底 is None:
        import 接基本行
        底 = 接基本行.基本行(句)
    if (m := re.fullmatch(f'(?i)(?:each|every) (?P<物>[a-z]+) (?:also (?:had|has|needed|needs|required|requires)|(?:had|has|needed|needs|required|requires) also|(?:had|has|came with|comes with) (?:an? )?(?:extra|additional)) (?:an? )?{_元}(?: (?P<費>[a-z ]+?))?(?: (?:for|to|on) [a-z ]+)?', 數寫.rstrip('. '))):
        return [語.行('加工', _名(m['物'])[0], str(_值(m)), '')]
    if (m := re.fullmatch(f'(?P<誰們>[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+) (?:paid|pay|chipped in|contributed) {_元} each(?: (?:for|toward|to) (?:the|a|an) [a-z ]+)?', 數寫.rstrip('. '))):
        return [語.行('一起買', str(len(re.findall('[A-Z][a-z]+', m['誰們'])))), 語.行('人付', str(_值(m)))]
    if (m := re.fullmatch(f'(?i)(?:(?P<幾>\\d+) (?P<人>[a-z]+) each|(?:each|every) (?:of them |of (?:the|these|those) (?P<幾二>\\d+ )?(?P<人三>[a-z]+) |(?P<人二>[a-z]+) )?) ?(?:paid|pays?|chips? in|chipped in|contributed|contributes) {_元}(?: (?:for|toward|to) (?:the|a|an) [a-z ]+)?', 數寫.rstrip('. '))):
        from 大類小類 import 屬於
        人, 幾 = (_幹(m['人'] or m['人二'] or m['人三'] or 'person'), (m['幾'] or m['幾二'] or '').strip())
        if 人 == 'person' or 屬於(人, 'person'):
            return [*([語.行('一起買', 幾)] if 幾 else []), 語.行('人付', str(_值(m)))]
    if re.search('\\d', 數寫) and (not 數寫.rstrip().endswith('?')) and 分攤.各買各的(底):
        return [語.行('不懂', 我, '每個人各買各的，還不會', '')]
    if not (人 := 分攤.幾個人(底)):
        if (幾 := 分攤.一起的(底)):
            買的 = _讀(句, 底)
            if (m := re.match('\\d+ (?=[a-z]+(?: [a-z]+)? )(?![a-z ]*\\band\\b [^$]*\\d+ [a-z]+ (?:paid|pay|bought|buy|ordered|order)\\b)', 數寫)):
                少 = _讀('The ' + 數寫[m.end():], 底)
                買的 = 少 if 語.取欄(少, '單上') else 買的
            return [語.行('一起買', str(幾)), *(語.改(x, 誰='') if 語.種類(x) in ('單上', '單共') else x for x in 買的)]
        行 = _讀(句, 底)
        if [語.種類(x) for x in 行] == ['不懂']:
            行 = _沒說幾個的價(數寫) or 行
        買的人 = {d['誰'] for d in 語.取欄(行, '單上')} - {'', '接', '問'}
        return [語.行('誰買', 買的人.pop()), *行] if len(買的人) == 1 and (not 句.rstrip().endswith('?')) else 行
    if (換 := re.fullmatch('(?i)how many (?P<人>[a-z]+) (?:shared|split|divided|paid for) (?:the|this|that) [a-z ]+\\?', 數寫.strip())):
        return 讀(f"How many {換['人']} were there?")
    if 人 == -1 and (們 := 分攤.一起的(底)) > 1:
        人 = 們
    if 人 == '他們' and (not re.search('\\d', 數寫)):
        return [語.行('分攤', '他們')]
    if 人 == -1 and (m := (re.search(f'(?i)\\b(?:totaling|totalling|for a total of) {_元}', 數寫) or (len(re.findall('\\d+', 數寫)) == 1 and re.search(f'(?i){_元}(?= (?:[a-z]+ )?(?:bill|cost|price|tab|check|expense))', 數寫)))):
        return [語.行('分攤', '不知道'), 語.行('單共', str(_值(m)), '')]
    if 人 in ('他們', -1):
        return [語.行('不懂', 我, '平分給幾個人，看不出來', '')]
    if re.findall('\\d+', 數寫) == [str(人)] and 'bill' in 數寫.split():
        return [語.行('分攤', str(人))]
    from 大類小類 import 屬於
    if re.findall('\\d+', 數寫) == [str(人)]:
        return [語.行('分攤', str(人))]
    if (換 := re.match(f"{人} (?:[a-z]+ )?[a-z]+ (?={字表()['買']} )", 數寫)):
        return [語.行('分攤', str(人)), *_讀('They ' + 數寫[換.end():].rstrip('. ') + '.', None, True)]
    return [語.行('分攤', str(人)), *(x for x in _讀(句, 底, True) if not (語.種類(x) == '單上' and (d := 語.拆(x)[1])['幾個'] == str(人) and (d['物'] == 'person' or 屬於(d['物'].split()[-1], 'person'))))]

def _沒說幾個的價(文: str) -> list:
    import 螺旋語 as 語
    段們 = [re.fullmatch(f"(?i)(?P<物>[a-z]+(?: [a-z]+)?) {字表()['是價錢']} {_元}", x) for x in re.split(',? and |, ', 文.rstrip('. '))]
    if not all(段們) or any((_有('總價叫', m['物']) or not _名(m['物'])[0] for m in 段們)):
        return []
    那些 = lambda 物: re.match('(?i)(?:the|these|those|his|her|their) ', 物) and _幹(物.split()[-1]) != 物.split()[-1].lower()
    return [語.行('單價', _名(m['物'])[0], str(_值(m)), '1', '那些' if 那些(m['物']) else '沒說') for m in 段們]

def _價差(價們: list, 求: dict, 單們=()) -> tuple:
    甲 = [d for d in 價們 if _是(d, 求['物'])]
    乙 = [d for d in 價們 if (_是(d, 求['論']) if 求['論'] else d not in 甲)]
    袋 = not 單們 and all((d['論'] in ('', *求['物'].split(), *求['論'].split()) for d in (甲 if not 求['論'] else [*甲, *乙])))
    if len(甲) != 1 or len(乙) != 1 or 甲 == 乙 or (甲[0]['論'] != 乙[0]['論'] and (not 袋)) or (not 求['論'] and len(價們) != 2):
        raise _不會('比的是哪兩樣，看不出來')
    要 = [next((F(x['幾個']) for x in 單們 if _是(d, x['物']) and x['論'] == d['論']), None) if 單們 else F(1) for d in (甲[0], 乙[0])]
    if None in 要:
        raise _不會('兩邊各買幾個，論的單位對不起來')
    a, b = (F(d['多少']) / F(d['幾個一份']) * n for d, n in zip((甲[0], 乙[0]), 要))
    if a <= b:
        raise _不會('問貴多少，算出來沒有比較貴')
    return (str((a - b) * (100 if 求['分或元'] == '分' else 1)), f'{a} − {b}')

def _問的那樣(行們: list) -> list:
    import 螺旋語 as 語
    求 = 語.取欄(行們, '求單')[0]
    if 求['問'] != '幾' or not 語.取(行們, '單共') or any((_是({'物': 求['物']}, d['物']) for d in 語.取欄(行們, '單上'))):
        return 行們
    那 = [d for d in 語.取欄(行們, '單價') if d['物'] == 求['物']]
    return [*行們, 語.行('單上', 那[0]['物'], '', 那[0]['論'], '')] if len(那) == 1 else 行們

def _那幾個一共(行們: list) -> dict:
    import 螺旋語 as 語
    出, 買了 = ({}, {})
    for x in 行們:
        d = 語.拆(x)[1]
        if 語.種類(x) == '單上' and d['幾個'] and (not d['論']):
            買了[d['物']] = d['幾個']
        elif 語.種類(x) == '單價' and d['論'] == '那些' and (d['物'] in 買了):
            出[d['物']] = 買了[d['物']]
    return 出

def 說那幾個一共(題: str) -> bool:
    import 題文正規
    return bool(re.search('(?i)\\b(?:the|these|those) [a-z ]+ cost ', 題)) and bool(_那幾個一共([x for s in 題文正規.切句(題)[:-1] for x in 讀(s)]))

def _每樣都買(行們: list) -> list:
    import 螺旋語 as 語
    價們, 單們 = (語.取欄(行們, '單價'), 語.取欄(行們, '單上'))
    每們 = [d for d in 單們 if d['物'] == '每樣']
    if not 每們:
        全們 = _那幾個一共(行們)
        行們 = [語.改(x, 論='' if (物 := 語.拆(x)[1]['物']) in 全們 else '沒說', 幾個一份=全們.get(物, '1')) if 語.種類(x) == '單價' and 語.拆(x)[1]['論'] == '那些' else x for x in 行們]
        價們 = 語.取欄(行們, '單價')
        個的 = {d['物'] for d in 價們 if d['論'] == '沒說' and any((x['物'] == d['物'] and x['幾個'] == '1' and (not x['論']) for x in 單們))}
        if any((d['論'] == '沒說' and d['物'] not in 個的 for d in 價們)):
            raise _不會('這個價錢是幾個的，沒說')
        return [語.改(x, 論='') if 語.種類(x) == '單價' and 語.拆(x)[1]['物'] in 個的 else x for x in 行們]
    if len(每們) != len(單們) or len({d['物'] for d in 價們}) != len(價們) or len(價們) < 2:
        raise _不會('每一樣是哪幾樣，看不出來')
    出 = []
    for x in 行們:
        d = 語.拆(x)[1]
        if 語.種類(x) == '單上':
            出 += [語.改(x, 物=價['物'], 論='' if 價['論'] in ('沒說', '那些') else 價['論']) for 價 in 價們]
        else:
            出.append(語.改(x, 論='') if 語.種類(x) == '單價' and d['論'] in ('沒說', '那些') else x)
    return 出

def _讀(句: str, 底=None, 平分=False) -> list:
    import 螺旋語 as 語
    from . import 退和減
    行們 = _讀一句(句, 底, 平分)
    回 = 句.rstrip().endswith('?') and re.search('(?i)\\b(?:gets?|receives?|given|be) (?:[a-z]+ )?back\\b|\\brefund', 句) and (not re.search(f"(?i)\\b{退和減.字表()['收入']}\\b", 句))
    return [語.改(x, 問='回') if 回 and 語.種類(x) == '求單' and (語.拆(x)[1]['問'] == '共') else x for x in 行們]

def _讀一句(句: str, 底=None, 平分=False) -> list:
    import 先算再問
    import 拔問
    import 螺旋語 as 語
    from . import 何時一樣, 分攤, 收費, 退和減, 逐筆認
    文 = ' '.join(先算再問.句們(句)).strip()
    是問 = 句.rstrip().endswith('?') or 拔問.是問(句)
    換 = re.sub(f'(?i)\\b(?:an?|1) pair of (?=[a-z -]+? (?:at|for|priced at|costing|that cost|which cost) {_元} (?:each|apiece)\\b)', '2 ', 文)
    換 = re.sub('(?i) during (?:the|a|this) (?:[a-z]+ )?(?:sale|promotion|event|clearance)\\b', '', 換)
    換 = 換 if 是問 or 退和減.抽(換)[1] else 退和減.平常價(換)
    if 換 != 文:
        return _讀(換, 底, 平分)
    if not 是問 and (拿 := 退和減.抽(文))[1]:
        剩 = [] if not re.search('\\d', 拿[0]) or any((語.種類(x) == '不懂' for x in 拿[1])) else _讀(拿[0] + '.', 底, 平分)
        return [*拿[1], *剩]
    if 是問 and (比 := 退和減.比誰(文)):
        return [語.行('求單', 比[0], '', '', '元', 比[1]), 語.行('跟誰比', 比[2])]
    if 是問 and (拿 := 退和減.問(文))[1]:
        剩 = 逐筆認.認(拿[0], True, 平分) if re.search('\\d', 拿[0]) else []
        問誰 = next((x for x in 何時一樣.名們(底 or []) if re.search(f'\\b{re.escape(x)}\\b', 文)), '')
        return [語.行('不懂', 我, '問句裡有一個數不知道是單子上的哪一格', '')] if 剩 is None else [*(語.改(x, 誰='問') if 語.種類(x) == '單上' else x for x in 剩), 語.改(拿[1], 誰=問誰)]
    行們 = _照句讀(句, 底)
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        每人 = [語.行('求分', 問的)] if (問的 := 分攤.問一個人的(底 or [])) else []
        if not 每人 and re.search("(?i)\\b(?:combined|both|their (?:purchases|orders|total|supplies)|(?:did|do|will|would) they\\b|(?-i:[A-Z][a-z]+) and (?-i:[A-Z][a-z]+)(?:'s [a-z]+)? (?:spend|pay)|(?:altogether|together) did they)\\b", 文):
            每人 = [語.行('求分', '大家')]
        if re.search('(?i)\\b(?:(?:get|got|receive|given) (?:[a-z]+ ){0,3}?back|refund(?:ed)?)\\b', 文) and (not re.search('\\d', 文)):
            每人 = [*每人, 語.行('問拿回', '')]
        整 = any((d['問'] == '價' and (bool(每人) or (d['物'].split()[-1:] and d['物'].split()[-1] in ('order', 'trip', 'purchase', 'bill', 'package', 'everything'))) for d in 語.取欄(行們, '求單')))
        行們 = _只問那樣(行們, 文)
        if 行們 and 'change' not in 文 and (not 整):
            return [*(語.改(x, 誰='問') if 語.種類(x) == '單上' else x for x in 行們), *每人]
        求, 餘 = _求什麼(re.sub('(?i)\\beach\\b(?= [a-z]+ (?:pay|owe|spend|paid)\\b)|(?<=has )each\\b', 'the', 文))
        事 = 逐筆認.認(餘, True, 平分) if 求 and re.search('\\d', 餘) else []
        if not 求 or 事 is None:
            if not 句.rstrip().endswith('?') and re.search('\\d', 文):
                return 逐筆認.認(文) or [語.行('不懂', 我, '有一個數不知道是單子上的哪一格', '')]
            return []
        return [*(語.改(x, 誰='問') if 語.種類(x) == '單上' else x for x in 事), *每人, *_只問那樣([求], 文)]
    if not any((語.種類(x) == '不懂' for x in 行們)):
        return 行們
    if (事 := 逐筆認.認(文, 平分=平分)) is None:
        段們 = [逐筆認.認(str(段)) for 段, _ in 收費.幾筆(句)]
        if not 段們 or None in 段們:
            return 行們
        事 = [x for 段 in 段們 for x in 段]
    有了 = {d['物'] for d in 語.取欄(事, '單上')}
    if 有了:
        事 = [*事, *(語.行('單上', 物, '', '', '') for w in re.findall(f"(?i)\\band (?:an? )?(?:{字式('沒說幾個')}) (?:[a-z]+ (?=[a-z]+s\\b))?([a-z]+)", 文) if (物 := _幹(w)) not in 有了)]
        事 = [*事, *(語.行('單上', 物, '', '', '') for 物 in _沒寫幾個的(句, 底) if not any((_是({'物': 物}, x) for x in {*有了, *(d['物'] for k in ('單上', '單價') for d in 語.取欄(事, k))})))]
    誰 = next((x for x in 何時一樣.名們(底) if re.match(f'(?i){re.escape(x)}\\b', 文)), '接' if re.match('(?:He|She|They|It)\\b', 文) else '')
    return [語.改(x, 誰=誰) if 語.種類(x) in ('單上', '單共') else x for x in 事]

def _沒寫幾個的(句: str, 底) -> list:
    import 接基本行
    import 螺旋語 as 語
    from 基本.查 import 動作是
    行 = 底 or 接基本行.基本行(句)
    買 = {d['號'] for d in 語.取欄(行, '動') if d['原形'] in 動作是('買')}
    有數, 沒有 = ({d['跟'] for d in 語.取欄(行, '數') if '沒說幾個' not in 字的用處(d['值'].lower())}, {d['號'] for d in 語.取欄(行, '提到') if d['怎麼'] == '沒有'})
    受 = {r['誰'] for r in 語.取欄(行, '角') if r['號'] in 買 and r['角色'] == '受'}
    if not 受 & 有數:
        return []
    return [d['原形'] for d in 語.取欄(行, '詞') if d['號'] in 受 - 有數 - 沒有 and d['單複'] == '多' and (d['型別'] not in ('錢', '人', '時間', '度量'))]

def _只問那樣(行們: list, 文: str) -> list:
    import 螺旋語 as 語
    m = re.search('(?i)\\b(?:spen[dt]|pa(?:y|id)) (?:on|for) (?:the |her |his |their )?(?P<物>[a-z]+(?: [a-z]+){0,2}?(?: and (?:the |an? |her |his |their )?[a-z]+(?: [a-z]+)?)?)(?: in all| in total| altogether| alone| only)?\\??$', 文.strip())
    if not m:
        return 行們
    名 = '、'.join((_品(x) for x in re.split(' and (?:the |an? |her |his |their )?', m['物'])))
    return [語.改(x, 物=名) if 名 and 語.種類(x) == '求單' and ((d := 語.取欄([x], '求單')[0])['問'] == '共') and (not d['物']) else x for x in 行們]

def _問身上(文: str) -> bool:
    return bool(re.search("(?i)\\bhow (?:much(?: money)?|many dollars) (?:does|did|do|will|would) (?:[a-z']+ ){1,3}?(?:walk|come|go|leave|keep|bring|have(?! (?:to|spent|paid)\\b))\\b", 文))

def _求什麼(文: str) -> tuple:
    import 螺旋語 as 語
    分 = '分' if re.search('(?i)\\bhow many cents\\b', 文) else '元'
    文 = re.sub('(?i)\\bleft (?=(?:his|her|the|their|my) [a-z]+)', 'parked ', 文)
    if re.search('(?i)\\b(?:average|percent|left|more|less|each|per|if [a-z]+ (?:had|were))\\b(?! (?:$|[\\d$]))', re.sub('(?i)\\b(?:if|when)\\b.*|\\$?\\d.*', '', 文)):
        return ('', 文)
    小 = 'change|if|back' + ('|receive|collect|make' if re.search('(?i)\\bchange\\b|\\bhow many (?!dollars|cents)', 文) else '')
    if _有('問別的', re.sub(f'(?i)\\b(?:{小})\\b', '', 文)):
        return ('', 文)
    if re.search('(?i)\\bchange\\b', 文):
        return (語.行('求單', '找', '', '', 分, ''), 文)
    if (m := re.search(f"(?i)\\b(?:how many|number of) (?!{字表()['錢']}\\b)(?P<物>[a-z-]+(?: [a-z-]+)??)(?= (?:does|did|do|were|was|are|is|can|could|must|should|has|have|had|will|he|she|they)\\b|\\?|$)", 文)):
        名, 論 = _名(m['物'])
        return (語.行('求單', '幾', 名, 論, 分, ''), 文[:m.start()] + 文[m.end():])
    if _問身上(文):
        return (語.行('求單', '身', '', '', 分, '') if not re.search('\\d', 文) else '', 文)
    if re.search('(?i)\\b(?:how much|how many (?:dollars|cents)|total|cost|bill|price|owe|minimum|least)\\b', 文):
        return (語.行('求單', '共', '', '', 分, ''), 文)
    return ('', 文)

def _照句讀(句: str, 底=None) -> list:
    import 先算再問
    import 拔問
    import 螺旋語 as 語
    from . import 何時一樣, 加工, 收費
    句 = next((str(段) for 段, _ in 收費.賣一包(句)), 句)
    文 = ' '.join(先算再問.句們(句)).strip()
    文 = re.sub('(?i)\\b(?:a|per|each|every|by the) 12\\b(?![-.]\\w)(?! (?!and\\b|or\\b|for\\b|to\\b|plus\\b)[a-z])', 'per doz', 文)
    文 = re.sub('(?i)\\b(\\d+) (?:dozen|12)(?: of)? (?=[a-z])', lambda m: f'{int(m[1]) * 12} ', 文)
    名們 = 何時一樣.名們(底)
    if 句.rstrip().endswith('?') or 拔問.是問(句):
        文, 要們 = 加工.讀要(文.rstrip('? '))
        return [*要們, *求] if (求 := _求(文, 名們)) else []
    if not re.search('\\d', 文) and 收費.費沒說多少(文):
        return [語.行('不懂', 我, '還有一筆費，多少沒說', '')]
    if (m := re.fullmatch(f"(?i)(?:then )?[a-z]+ (?:also|then) {字表()['買']} an? (?P<物>[a-z]+(?: [a-z]+)?)", 文.rstrip('. '))):
        return [語.行('單上', _名(m['物'])[0], '1', '', '接')]
    if not re.search('\\d', 文):
        return [語.行('不懂', 我, '有折扣、免費那些，不歸這裡', '')] if _有('沒數也要看', 文) else [語.行('也買', 文)] if re.search(f"(?i)\\b{字表()['買']}\\b", 文) else []
    if (行 := _加工的(文.rstrip('. '))):
        return 行
    原, (文, 要們) = (文, 加工.讀要(文.rstrip('. ')))
    if 要們 or 文 != 原.rstrip('. '):
        return [*要們, *讀(文 + '.', 底)]
    文 = 原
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
    import 文法部件
    if (m := re.fullmatch(f"(?i)(?:then,? |after that,? )?{字式('每一個')} (?P<每>[a-z]+) [^$\\d]*\\b{字表()['付']} {_元}(?: (?:to|for) [a-z ]+)?", 文)) and 文法部件.型別(m['每'].lower())[0] == '時間':
        return [語.行('單價', m['每'].lower(), str(_值(m)), '1', '')]
    if (行 := _標價(文)) or (行 := _總價句(文, 誰)) or (行 := _買的(文, 誰)):
        return [*行, *(語.行('要夠', d['物']) for d in 語.取欄(行, '單上') if _有('要夠', 文))]
    return [語.行('不懂', 我, '有一個數不知道是單子上的哪一格', '')]

def _加工的(文: str) -> list:
    import 螺旋語 as 語
    from . import 加工
    if (行 := 加工.讀加(文)):
        return 行
    if (m := re.fullmatch(f'(?i)(?P<前>.+?),? (?:and|but|plus|while) (?P<後>.+)', 文)):
        for 接 in re.finditer('(?i),? (?:and|but|plus|while) ', 文):
            前, 後 = (文[:接.start()], 文[接.end():])
            店 = re.fullmatch(f'(?i)(?P<主>.+? charges?) (?P<錢>{_元}) (?:for|per) (?:an?|each|every|one) (?P<物>[a-z]+(?:[ -][a-z]+)?)', 前)
            後行 = 加工.讀加(後) or (加工.讀加(f"{店['主']} {後}") if 店 else [])
            if not 後行:
                continue
            前行 = [語.行('單價', _名(店['物'])[0], str(_值(店)), '1', '')] if 店 else _標價(前)
            價們 = 語.取欄(前行, '單價')
            if len(價們) != 1 or any((d['物'] not in ('它', 價們[0]['物'].split()[-1]) for d in 語.取欄(後行, '加工'))):
                return []
            return [*前行, *(語.改(x, 物=價們[0]['物'].split()[-1]) for x in 後行)]
    return []

def _是人(文: str) -> bool:
    from 大類小類 import 屬於
    們 = [_幹(w.lower()) for w in re.findall(' for ([a-z]+)', 文)]
    return bool(們) and all((屬於(w, 'person') for w in 們))

def _標價(文: str) -> list:
    import 螺旋語 as 語
    表, 出 = (字表(), [])
    if (m := re.match(f"(?i)(?:the |an? |each )?(?P<物>[a-z]+(?: [a-z]+)?) {表['是價錢']} (?=\\d+ for [a-z]+ and \\d+ for [a-z]+)", 文)) and _是人(文):
        文 = 文[:m.end()] + re.sub('\\b(\\d+)(?= for )', '$\\1', 文[m.end():])
    價 = f"(?:{表['是價錢']}|charges?)" if _是人(文) else 表['是價錢']
    if (m := re.match(f'(?i)(?:an?|each|the|one)? ?(?P<物>[a-z]+(?: [a-z]+)?) {價} (?P<餘>.*\\$? ?\\d.* for .*)$', 文)):
        段們 = [re.fullmatch(f'(?i){_元} (?:for|per) (?:(?:an?|each|every|one) )?(?P<人>[a-z]+(?: [a-z]+)?)', x) for x in re.split('(?i), and |, | and ', m['餘'])]
        if len(段們) > 1 and all(段們):
            return [語.行('單價', _名(x['人'])[0], str(_值(x)), '1', '') for x in 段們]
    for 段 in re.split('(?i); |,? (?:and|but|while) (?=(?:an? |each |the |one |\\d+ )?(?:[a-z-]+ ){1,3}(?:costs?|sells?|is|are|for) )|, (?=(?:an? |each |the |one |\\d+ )?(?:[a-z-]+ ){1,3}(?:costs?|sells?|is|are) )', 文):
        段 = re.sub('(?i)^(?:at (?:the|a) [a-z ]+?, |in (?:the|a) [a-z ]+?, )', '', 段)
        if (包 := re.fullmatch(f"(?i)(?:an?|each|every|one) (?P<包>[a-z]+) of (?P<幾>\\d+) (?P<物>[a-z]+(?: [a-z]+)?) {表['是價錢']} {_元}", 段)):
            名 = _名(包['物'])[0]
            出 += [語.行('單價', 名, str(_值(包)), '1', _幹(包['包'])), 語.行('包裝', _幹(包['包']), 包['幾'], 名)]
            continue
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
        if 每 and 名.split()[-1] in ('price', 'rate', 'cost', 'charge', 'fee', 'fare'):
            名, 論, 每 = (每, '', 每)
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
    if _有('問別的', 文) or _問身上(文):
        return []
    問 = re.sub('(?i) in dollars\\b', '', 文.rstrip('? '))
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
        elif m['物'] and re.search(f"(?i)\\bthe {re.escape(m['物'])} cost$", 問) and m['物'].endswith('s') and (not m['物'].endswith('ss')):
            return [語.行('求單', '共', 名, '', 分, 誰)]
        elif (名 or 論) and (not re.fullmatch(f"(?i){字表()['總價叫']}", m['物'] or m['物二'] or m['物三'])):
            return [語.行('求單', '價', 名, 論, 分, 誰)]
    if (m := re.search(f"(?i)\\b(?:how many|number of) (?!{字表()['錢']}\\b)(?P<物>[a-z]+(?: [a-z]+)??(?: of [a-z]+)?)(?: (?:does|did|do|were|was|are|is|can|could|has|have|will|he|she|they)\\b.*)?$", 問)):
        名, 論 = _名(m['物'])
        return [語.行('求單', '幾', 名, 論, 分, 誰)] if (名 or 論) and (not re.search('\\d', 問)) else []
    if re.search('(?i)\\b(?:do|did|would|will) (?:they|both|both items|all (?:of them|\\d+)|the \\d+(?: items)?|these) cost\\b|\\bcost of (?:both|one of each|all \\d+)\\b|\\bbuy one of each\\b', 問):
        說幾 = re.search('(?i)\\b(?:all|the) (\\d+)\\b', 問)
        return [語.行('求單', '共', '每樣一個', 說幾[1] if 說幾 else '', 分, 誰)]
    if _有('問共', 問) and (餐 := re.search('(?i)\\b(?:on|for) (?:his |her |their )?([a-z]+)(?: (?:in all|in total|altogether))?$', 問)) and __import__('大類小類').屬於(餐[1].lower(), 'meal'):
        return [語.行('不懂', 我, f'哪幾樣是 {餐[1]} 的，還不會分', '')]
    if _有('問共', 問):
        m = re.search('(?i)\\b(?:of|for|do|does|would|will|did|on|order|buy|get)(?: (?:buying|ordering|getting))? (?=\\d|an? |one |the )(.+?)(?: cost| pay| come to)?(?: (?:in all|in total|altogether|together))?$', 問)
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

def _各人的(行們: list) -> dict:
    import 螺旋語 as 語
    誰, 們 = ('', {})
    for x in 行們:
        if 語.種類(x) == '誰買':
            誰 = 語.拆(x)[1]['誰']
        elif 誰 and 語.種類(x) in ('單價', '單上') and ((d := 語.拆(x)[1]).get('誰') != '問'):
            們.setdefault(誰, ([], []))[語.種類(x) == '單上'].append(d)
    return 們

def _分人算(行們: list, 求: dict) -> tuple:
    import 螺旋語 as 語
    們, 比 = (_各人的(行們), 語.取欄(行們, '跟誰比'))
    要 = [x for x in (求['誰'], *(d['誰'] for d in 比)) if x]
    if not 比 and len(們) > 1 and (求['問'] == '共') and any((d['誰'] == '大家' for d in 語.取欄(行們, '求分'))):
        if 要 and len(們) > 2:
            raise _不會('問的是哪幾個人，看不出來')
        要 = list(們)
    if not 比 and len(們) < 2 or 求['問'] not in ('共', '差') or (not 要) or 求['物']:
        return ()
    if any((x not in 們 for x in 要)):
        raise _不會('有一個人買了什麼，沒說')
    if any((語.取(行們, k) for k in ('單共', '包裝', '加工', '要加', '單費', '單付', '單退', '單減', '只加', '單又', '分攤', '滿減', '也買'))):
        raise _不會('好幾個人各買各的，又有別的事，還不會')
    全價, 出 = (語.取欄(行們, '單價'), [])
    for x in 要:
        價, 單 = 們[x]
        有 = {d['物'] for d in 價}
        出.append(_算([*價, *(d for d in 全價 if d['物'] not in 有 and any((_是(d, y['物']) or d['物'] == y['論'] for y in 單)))], 單, [], {**求, '問': '共', '誰': ''})[0])
    if 求['問'] == '差':
        if 出[0] < 出[1]:
            raise _不會('問多花多少，算出來是少花')
        return (出[0] - 出[1], f'{出[0]} − {出[1]}')
    return (sum(出), ' + '.join(map(str, 出)))

def _付剩下的(行們: list, 求: dict) -> tuple:
    import 螺旋語 as 語
    付 = {d['誰']: d['多少'] for d in 語.取欄(行們, '各付')}
    自付 = {_付的人(d['誰']): d['多少'] for d in 語.取欄(行們, '單共') if d['誰']}
    人數 = {d['幾人'] for k in ('一起買', '分攤') for d in 語.取欄(行們, k)}
    問誰們 = [x for x in (_付的人(求['誰']) if 求['誰'] else '', *(d['誰'].lower() for d in 語.取欄(行們, '跟誰比'))) if x]
    if 求['問'] == '找' or (not 付 and (not (自付 and len(人數) == 1))):
        return ()
    付 = {**自付, **付}
    沒說 = [x for x in 問誰們 if x not in 付 and '接' not in 付]
    if '剩' not in 付.values() and len(人數) == 1 and (len(沒說) == 1) and (人數 == {str(len(付) + 1)}):
        付[沒說[0]] = '剩'
    剩的 = [k for k, v in 付.items() if v == '剩']
    幾成的 = {k for k, v in 付.items() if v.endswith('*')}
    if len(剩的) > 1 or 求['問'] not in ('共', '價', '差') or any((語.取(行們, k) for k in ('人付', '單付', '帶錢'))) or (語.取(行們, '分攤') and (not 剩的) and 問誰們):
        raise _不會('誰付多少，對不上')
    別 = [x for x in 行們 if 語.種類(x) not in ('各付', '誰買', '求單', '求分', '跟誰比', '一起買', '分攤') and (not (語.種類(x) == '單共' and 語.拆(x)[1]['誰']))]
    價們, 單們, 共們 = (語.取欄(別, k) for k in ('單價', '單上', '單共'))
    if len(共們) == 1:
        全 = F(共們[0]['多少'])
    elif len(價們) == 1 and (not 單們):
        全 = F(價們[0]['多少'])
    elif 價們 and 單們 or 幾成的:
        全 = F(_算(價們, [{**d, '誰': ''} for d in 單們], [], {**求, '問': '共', '物': '', '論': '', '誰': ''})[0])
    else:
        已 = sum((F(v) for v in 付.values() if v != '剩'), F(0))
        全 = 已 if not 剩的 and len(付) > 1 and (人數 <= {str(len(付))}) else None
    付 = {k: str(全 * F(v[:-1])) if k in 幾成的 else v for k, v in 付.items()}
    已 = sum((F(v) for v in 付.values() if v != '剩'), F(0))
    if 幾成的 and (not 剩的) and (全 is not None) and (已 <= 全) and 問誰們 and all((x in 付 for x in 問誰們)) and (求['問'] in ('共', '價')):
        return (F(付[問誰們[0]]), f'{全} 的幾成')
    if any((x not in 付 for x in 問誰們)) and '接' not in 付 and (len(人數) == 1) and all((x.isdigit() and int(x) > len(付) + 1 for x in 人數)):
        raise _不會('題目沒說：還有別人付多少沒說')
    if 全 is None or 全 < 已 or (not 剩的 and 全 != 已 and (問誰們 or 人數 <= {str(len(付))})):
        raise _不會('一共多少沒說，或付的比一共還多')
    付 = {k: 全 - 已 if v == '剩' else F(v) for k, v in 付.items()}
    if 求['問'] == '差':
        if len(問誰們) != 2 or any((x not in 付 for x in 問誰們)) or 付[問誰們[0]] < 付[問誰們[1]]:
            raise _不會('比的人付多少，沒說')
        return (付[問誰們[0]] - 付[問誰們[1]], f'{付[問誰們[0]]} − {付[問誰們[1]]}')
    if not 問誰們:
        return (全, f'{全}')
    誰 = 問誰們[0]
    if 誰 not in 付 and '接' in 付 and (len(付) == 2):
        誰 = '接'
    if 誰 not in 付:
        raise _不會('問的人付多少，沒說')
    return (付[誰], f'{全} − {已}' if 誰 in 剩的 else f'{付[誰]}')

def _每人付的(行們: list, 求: dict) -> tuple:
    import 螺旋語 as 語
    from 大類小類 import 屬於
    取 = lambda k: 語.取欄(行們, k)
    付們 = {d['多少'] for d in 取('人付')}
    if not 付們:
        return ()
    if len(付們) > 1 or any((取(k) for k in ('單價', '單費', '單付', '帶錢', '單減', '滿減', '單退', '加工', '要加', '只加', '包裝'))):
        raise _不會('每個人付多少說了，又有別的錢，還不會')
    付, 人 = (F(付們.pop()), {d['幾人'] for k in ('分攤', '一起買') for d in 取(k)} - {'他們', '不知道'})
    共們 = {F(d['多少']) for d in 取('單共')}
    if 求['問'] == '幾' and 求['物'] and 屬於(求['物'].split()[-1], 'person') and (len(共們) == 1) and (not 人) and 付:
        幾 = 共們.pop() / 付
        if 幾.denominator != 1:
            raise _不會('算出來不是整個人')
        return (幾, f'{幾 * 付} ÷ {付}')
    if len(人) != 1 or 共們 or 求['問'] not in ('共', '價') or 求['誰'] or any((d['誰'] == '每人' for d in 取('求分'))):
        raise _不會('幾個人付，或問的是什麼，對不上')
    全, 怎 = (付 * int((n := 人.pop())), f'{n}×{付}')
    問件 = [d for d in 取('單上') if d['誰'] == '問' and d['幾個']]
    件 = [d for d in 取('單上') if d['誰'] != '問' and d['幾個'] and (not 屬於(d['物'].split()[-1], 'person'))]
    if 問件:
        if len(問件) != 1 or len(件) != 1 or (not _是(件[0], 問件[0]['物'])) or (件[0]['論'] != 問件[0]['論']):
            raise _不會('問的那幾個，跟買的對不上')
        return (全 * F(問件[0]['幾個']) / F(件[0]['幾個']), f"({怎}) × {問件[0]['幾個']} ÷ {件[0]['幾個']}")
    if 求['問'] == '價' and 件:
        if len(件) != 1 or not _是(件[0], 求['物']):
            raise _不會('不只買一種，一個多少看不出來')
        return (全 / F(件[0]['幾個']), f"({怎}) ÷ {件[0]['幾個']}")
    return (全, 怎)

def _折得了嗎(行們: list, 求: dict) -> None:
    import 螺旋語 as 語
    別 = {語.種類(x) for x in 行們} & {'單共', '單減', '滿減', '單退', '包裝', '要夠', '人付', '各付', '跟誰比', '送掉', '加工', '要加', '只加', '單又'}
    if 別 or 求['問'] not in ('共', '找', '省', '幾') or (求['物'] and 求['問'] == '共') or (len({d['誰'] for d in 語.取欄(行們, '單上')} - {'', '接'}) > 1):
        raise _不會('只有幾個打折，又有別的事，還不會')

def _折掉多少(折們: list, 價們: list, 單們: list) -> F:
    共 = F(0)
    for 折 in 折們:
        名 = 單們[0]['物'] if 折['物'] == '它' and len(單們) == 1 else 折['物']
        買 = [d for d in 單們 if d['物'] == 名 or (折['物'] == '它' and len(單們) == 1)]
        價 = 價們[0] if len(價們) == 1 and 名 == '它' else _對(名, 買[0]['論'] if 買 else '', 價們)
        if len(買) != 1 or not 價 or (not 買[0]['幾個']) or (F(折['幾個']) > F(買[0]['幾個'])) or (價['幾個一份'] != '1'):
            raise _不會('打折的是哪幾個，跟買的對不上')
        共 += F(折['幾個']) * F(價['多少']) * (1 - F(折['付幾成']))
    return 共

def _買得到(字: str) -> bool:
    from 大類小類 import 屬於
    return any((屬於(字, 類) for 類 in ('instrumentality', 'clothing', 'food', 'toy', 'animal')))

def _只問其中一樣(行們: list, 求: dict) -> tuple:
    import 文法部件
    import 螺旋語 as 語
    from 大類小類 import 屬於
    取 = lambda k: 語.取欄(行們, k)
    買, 問, 共 = ([d for d in 取('單上') if d['誰'] != '問'], [d for d in 取('單上') if d['誰'] == '問'], 取('單共'))
    if 求['問'] != '共' or len(問) + bool(求['物']) != 1 or 求['物'] == '每樣一個' or {語.種類(x) for x in 行們} - {'單價', '單上', '單共', '單費', '求單', '誰買', '也買', '單付', '帶錢', *(['求分'] if all((d['誰'] == '大家' for d in 取('求分'))) else [])} or (len({d['誰'] for d in 買} - {'', '接'}) > 1):
        return ()
    名 = 求['物'] or 問[0]['物']
    是它 = lambda d, 名: _是({'物': 名}, d['物']) or (d['論'] and d['論'] == 名) or 屬於(d['物'].split()[-1], 名.split()[-1])
    中 = [d for d in 買 if any((是它(d, x) for x in 名.split('、')))]
    if '、' in 名 and any((not any((是它(d, x) for d in 買)) for x in 名.split('、'))):
        raise _不會(f'題目沒說：沒說買了 {名}')
    if not 中 and len(買) > 1 and 名.split() and (not {*文法部件.型別(名.split()[-1])} & {'一群人', '人', '時間', '錢'}) and _買得到(名.split()[-1]) and (not any((屬於(名.split()[-1], d['物'].split()[-1]) for d in 買))):
        raise _不會(f'題目沒說：沒說買了 {名}')
    if len(中) == len(買) and (not (len(買) == 1 and 問 and (中[0]['論'] == 名))) or not 中 or (問 and len(中) != 1) or any((not d['幾個'] for d in 買)):
        return ()
    價 = [_對(d['物'], d['論'], 取('單價')) for d in 買]
    元 = [F(p['多少']) / F(p['幾個一份']) if p else None for p in 價]
    裡 = [any((d is x for x in 中)) for d in 買]
    if all((v is not None for v, 是 in zip(元, 裡) if 是)):
        值 = sum((F(d['幾個']) * v for d, v, 是 in zip(買, 元, 裡) if 是))
    elif len(中) == 1 and len(共) == 1 and (not 取('單費')) and all((v is not None for v, 是 in zip(元, 裡) if not 是)):
        值 = F(共[0]['多少']) - sum((F(d['幾個']) * v for d, v, 是 in zip(買, 元, 裡) if not 是))
    else:
        return ()
    if 問:
        if not 問[0]['幾個'] or F(問[0]['幾個']) > F(中[0]['幾個']) or (not F(中[0]['幾個'])) or (值 < 0):
            raise _不會('問的那幾個，跟買的對不上')
        值 = 值 * F(問[0]['幾個']) / F(中[0]['幾個'])
    return (值, f'只算 {名}') if 值 >= 0 else ()

def _照說的一共(行們: list) -> tuple:
    import 螺旋語 as 語
    求, 共, 種們 = (語.取欄(行們, '求單')[0], 語.取欄(行們, '單共'), [語.種類(x) for x in 行們])
    if any((d['誰'] == '問' for d in 語.取欄(行們, '單上'))):
        return ()
    誰們 = {d['誰'] for k in ('單上', '單共', '求單') for d in 語.取欄(行們, k)} - {'', '接'}
    if 求['問'] != '共' or 求['物'] or 求['分或元'] == '分' or (len(共) != 1) or (len(誰們) > 1) or ('單上' not in 種們) or {*種們} - {'單價', '單上', '單共', '單費', '求單', '誰買', '也買'}:
        return ()
    後 = [語.拆(x)[1]['多少'] for x in 行們[種們.index('單共'):] if 語.種類(x) == '單費']
    return (F(共[0]['多少']) + sum(map(F, 後)), ' + '.join([共[0]['多少'], *後]))

def _問到的那幾筆(行們: list) -> list:
    import 螺旋語 as 語
    from . import 收費
    if len((那裡 := 語.取欄(行們, '那裡有'))) == 1 and any((d['物'] == 那裡[0]['物'] for d in 語.取欄(行們, '要夠'))) and (not 語.取(行們, '單上')):
        行們 = [語.行('單上', 那裡[0]['物'], 那裡[0]['幾個'], '', '') if 語.種類(x) == '那裡有' else x for x in 行們]
    if (那裡 := 語.取欄(行們, '那裡有')):
        件物 = {d['物'] for d in 語.取欄(行們, '每件一筆')}
        if len(那裡) > 1 or not 件物 & {那裡[0]['物'], ''} or 語.取(行們, '單上'):
            raise _不會('有一個數不知道是單子上的哪一格')
        行們 = [語.行('單上', 那裡[0]['物'], 那裡[0]['幾個'], '', '') if 語.種類(x) == '那裡有' else x for x in 行們]
    件們, 一件, 單上們 = ({}, [], {d['物'] for d in 語.取欄(行們, '單上')})
    for d in 語.取欄(行們, '每件一筆'):
        if not d['物']:
            if len(單上們) != 1:
                raise _不會('每一個什麼要這一筆，看不出來')
            d['物'] = next(iter(單上們))
        if 件們.setdefault(d['物'], {}).setdefault(d['叫什麼'], d['多少']) != d['多少']:
            raise _不會(f"{d['物']} 的 {d['叫什麼']} 說了兩個價錢")
    問 = {'叫什麼': '', '物': '', **{k: v for 種 in ('問哪筆', '問哪樣的') for d in 語.取欄(行們, 種)[:1] for k, v in d.items()}}
    if 件們.keys() == {'整單'} and (not any((語.取(行們, k) for k in ('單價', '單共', '加工', '單費')))):
        行們 = [*(x for x in 行們 if 語.種類(x) != '單上'), 語.行('單上', 'order', '1', '', ''), 語.行('單價', 'order', '0', '1', '')]
        件們['order'] = {}
    整單, 整單要 = (件們.pop('整單', {}), {})
    if 整單 and len(件們) != 1:
        raise _不會('整張單子一次的那筆，不知道跟哪樣東西一起算')
    for 物 in 件們:
        問的 = [x for x in 行們 if 語.種類(x) == '單上' and (d := 語.拆(x)[1])['物'] == 物 and ('問' in d.values())]
        if 問的 or not any((d['物'] == 物 for d in 語.取欄(行們, '單上'))):
            行們 = [語.行('單上', 物, d['幾個'], '', '') if 語.種類(x) == '送掉' and (d := 語.拆(x)[1])['物'] == 物 and (not 問的) else x for x in 行們 if 語.種類(x) != '單上' or 語.拆(x)[1]['物'] != 物 or x in 問的]
        if any((d['誰'] == '每人' for d in 語.取欄(行們, '求分'))) and __import__('大類小類').屬於(物, 'person'):
            行們 = [*(x for x in 行們 if 語.種類(x) != '求分' and (語.種類(x) != '單上' or 語.拆(x)[1]['物'] != 物)), 語.行('單上', 物, '1', '', '問')]
        if any((d['問'] == '價' and d['物'] == 物 for d in 語.取欄(行們, '求單'))):
            行們 = [語.改(x, 問='共', 物='') if 語.種類(x) == '求單' else x for x in 行們 if 語.種類(x) != '單上' or 語.拆(x)[1]['物'] != 物] + [語.行('單上', 物, '1', '', '問')]
        if (標 := ([d for d in 語.取欄(行們, '單價') if d['物'] == 物 and d['幾個一份'] == '1' and (not d['論'])] if not 問['叫什麼'] else [])):
            行們 = [x for x in 行們 if 語.種類(x) != '單價' or 語.拆(x)[1]['物'] != 物]
            件們[物] = {'本身': 標[0]['多少'], **件們[物]}
    for 物, 筆們 in 件們.items():
        點 = 問['叫什麼'].split() if 問['物'] in ('', 物) else []
        有 = {w for 名 in [*筆們, *整單] for w in 名.split()}
        整單要 = {名: 錢 for 名, 錢 in 整單.items() if {*點} & {*名.split()}} if {*點} & 有 else 整單
        if (沒標 := [w for w in 點 if w not in 有 and (not 收費.整件都算(w) or 有 & {*點})]):
            raise _不會(f'題目沒說：{物} 的 {沒標[0]} 要多少錢')
        要 = [錢 for 名, 錢 in 筆們.items() if {*點} & {*名.split()}] or ([*筆們.values()] if not {*點} & 有 else ['0'])
        一件.append(語.行('單價', 物, str(sum(map(F, 要))), '1', ''))
    if 件們 and (not 語.取(行們, '單上')) and (問['物'] in 件們 or (問['叫什麼'] and len(件們) == 1)):
        一件.append(語.行('單上', 問['物'] if 問['物'] in 件們 else next(iter(件們)), '1', '', '問'))
    一件 += [語.行('單費', str(sum(map(F, 整單要.values()))))] if 整單要 else []
    return [*(x for x in 行們 if 語.種類(x) not in ('每件一筆', '問哪筆', '問哪樣的')), *一件]

def _跟著付的(行們: list) -> list:
    import 螺旋語 as 語
    if not 語.取(行們, '跟著付'):
        return 行們
    跟 = {d['物'] for d in 語.取欄(行們, '跟著付')}
    餘 = [x for x in 行們 if 語.種類(x) not in ('跟著付', '問哪筆', '問哪樣的')]
    價 = {d['物'] for d in 語.取欄(餘, '單價')} - 跟
    單 = [語.拆(x)[1] for x in 餘 if 語.種類(x) == '單上']
    if len(價) != 1 or 語.取欄(餘, '求單')[0]['問'] != '共':
        raise _不會('跟著要付的那筆，不知道算不算進去')
    物 = next(iter(價))
    幾 = {d['幾個'] for d in 單 if d['物'] == 物} or {'1'}
    if len(幾) != 1:
        raise _不會(f'{物} 說了兩次，不知道是不是同一批')
    return [*(語.改(x, 物='') if 語.種類(x) == '求單' else x for x in 餘 if 語.種類(x) != '單上' or 語.拆(x)[1]['物'] != 物), 語.行('單上', 物, 幾.pop(), '', '')]

def _第幾個不一樣(行們: list) -> list:
    import 螺旋語 as 語
    特 = 語.取欄(行們, '第幾個')
    餘 = [x for x in 行們 if 語.種類(x) != '第幾個']
    價 = 語.取欄(餘, '單價')
    if not 特[0]['物']:
        if len(價) != 1:
            raise _不會('第幾個另一個價，說的是哪一樣看不出來')
        特 = [{**特[0], '物': 價[0]['物'], '多少': str(F(價[0]['多少']) * F(特[0]['多少'].removeprefix('原價×')))}, *特[1:]]
    物, 第 = (特[0]['物'], int(特[0]['第幾']))
    單 = [d for d in 語.取欄(餘, '單上') if d['物'] == 物]
    if len(特) != 1 or len(單) != 1 or (not 單[0]['幾個']) or (語.取欄(餘, '求單')[0]['問'] != '共'):
        raise _不會('第幾個另一個價，問的不是買幾個一共多少')
    n = F(單[0]['幾個'])
    次 = n // 第
    if 次 > 1 and 特[0]['每'] != '每':
        raise _不會(f'題目沒說：是不是每第 {第} 個都這樣')
    if not 次:
        return 餘
    餘 = [語.改(x, 幾個=str(n - 次)) if 語.種類(x) == '單上' and 語.拆(x)[1]['物'] == 物 else x for x in 餘]
    return [*(x for x in 餘 if 語.種類(x) != '單上' or 語.拆(x)[1]['幾個'] != '0'), 語.行('單費', str(次 * F(特[0]['多少'])))]

def _滿了免運(行們: list) -> list:
    import 螺旋語 as 語
    免 = 語.取欄(行們, '滿免')
    餘 = [x for x in 行們 if 語.種類(x) != '滿免']
    if len(免) != 1 or 語.取欄(餘, '求單')[0]['問'] != '共' or 語.取(餘, '單費'):
        raise _不會('滿多少免運費，問的不是一共')
    出 = 補(餘)
    if not (好 := 語.取欄(出, '補好')):
        return 出
    值, 檻 = (F(好[0]['值']), F(免[0]['門檻']))
    滿 = 值 > 檻 or (值 == 檻 and 免[0]['剛好'] == '算')
    return [語.行('補好', '求單', str(值 if 滿 else 值 + F(免[0]['多少'])), f"{好[0]['怎麼算']}，滿 {檻} 免運費" if 滿 else f"({好[0]['怎麼算']}) + {免[0]['多少']}，沒滿 {檻}", 我)]

def 補(行們: list, 回條們=()) -> list:
    import 螺旋語 as 語
    from . import 幾期, 賣的那邊
    try:
        if any((d['門檻'] == '沒說' for d in 語.取欄(行們, '滿減'))):
            raise _不會('題目沒說：最少要買多少，才少那一筆')
        if (語.取(行們, '滿免') or 語.取(行們, '滿減')) and len((共 := 語.取欄(行們, '單共'))) == 1 and (not any((語.取(行們, k) for k in ('單價', '單上', '單付', '帶錢')))):
            行們 = [*(x for x in 行們 if 語.種類(x) != '單共'), 語.行('單價', 'order', 共[0]['多少'], '1', ''), 語.行('單上', 'order', '1', '', '')]
        if 語.取(行們, '第幾個'):
            行們 = _第幾個不一樣(行們)
        if 語.取(行們, '滿免'):
            return _滿了免運(行們)
        行們 = _問到的那幾筆(_跟著付的(行們))
    except ValueError as e:
        return [語.行('不懂', 我, str(e), '')]
    期的 = ('每期', '開幾天', '問期', '求收', '收錢', '哪天', '問哪天', '做出幾個', '買的價', '花掉的', '求淨', '用到的')
    if not any((語.種類(x) in 期的 for x in 行們)):
        return _補(行們)
    if 語.取(行們, '求收') and (語.取(行們, '單共') and 語.取欄(行們, '求單')[0]['問'] == '共' or any((語.取(行們, k) for k in ('買的價', '單付', '帶錢', '單費', '單退', '單減', '滿減', '加工')))):
        return [語.行('不懂', 我, '賺多少不歸單子', '')]
    行們 = 幾期.付幾期(行們)
    if 語.取(行們, '求淨') and 語.取(行們, '做出幾個'):
        行們 = 賣的那邊.材料是花掉的(行們)
    花 = [F(d['多少']) for d in 語.取欄(行們, '花掉的')]
    if 語.取(行們, '求淨'):
        if not 花 and (not 語.取(行們, '收錢')) and ('them' in {d['物'] for d in 語.取欄(行們, '單價')}):
            return [語.行('不懂', 我, '買進又賣出，歸 買賣', '')]
        if 花 and (語.取(行們, '收錢') or 語.取(行們, '做出幾個')):
            淨 = 補([*(x for x in 行們 if 語.種類(x) not in ('求單', '求淨', '花掉的', '問拿回')), 語.行('求單', '共', '', '', '元', ''), 語.行('求收', '')])
            if not (好 := 語.取欄(淨, '補好')):
                return 淨
            值 = F(好[0]['值']) - sum(花)
            return [語.行('補好', '求單', str(值), f"({好[0]['怎麼算']}) − {sum(花)}", 我)] if 值 >= 0 else [語.行('不懂', 我, '花的比賣的還多', '')]
        if 語.取欄(行們, '求單')[0]['問'] == '淨':
            return [語.行('不懂', 我, '賺多少要扣什麼，沒讀到', '')]
        return 補([x for x in 行們 if 語.種類(x) != '求淨'])
    if 花 and (not 語.取(行們, '求收')):
        return [語.行('不懂', 我, '有賣進來的，也有花出去的，問的是哪一邊看不出來', '')]
    try:
        倍 = 幾期.幾倍(行們)
        用掉的 = {d['物'] for d in 語.取欄(行們, '送掉')}
        對 = 賣的那邊.對上價目 if 語.取(行們, '收錢') or 語.取(行們, '求收') or (用掉的 and (not 語.取(行們, '單上')) and (用掉的 <= {d['物'] for d in 語.取欄(行們, '單價')})) else lambda x: x
        別的 = 對(行們)
        if not 語.取(行們, '哪天') and any((d['哪天'].islower() and len(d['哪天'].split()) == 1 for d in 語.取欄(行們, '問哪天'))):
            行們 = [x for x in 行們 if 語.種類(x) != '問哪天']
            別的 = 對(行們)
        if 語.取(行們, '哪天') or 語.取(行們, '問哪天'):
            別的 = 對(賣的那邊.合起來(別的))
        if 語.取(別的, '做出幾個'):
            raise ValueError('做的、賣的不是買的，問的不是賺多少')
        別的 = [x for x in 別的 if 語.種類(x) not in 期的]
    except ValueError as e:
        return [語.行('不懂', 我, str(e), '')]
    出 = _補(別的)
    if 倍 == 1 or not (好 := 語.取欄(出, '補好')):
        return 出
    if 語.取欄(別的, '求單')[0]['問'] != '共':
        return [語.行('不懂', 我, '問的不是一共，不知道要不要乘幾天', '')]
    return [語.行('補好', '求單', str(F(好[0]['值']) * 倍), f"({好[0]['怎麼算']})×{倍}", 我)]

def _補(行們: list) -> list:
    import 螺旋語 as 語
    from . import 兩張單子
    try:
        try:
            兩 = 兩張單子.解(行們)
        except ValueError as e:
            raise _不會(f'題目沒說：{e}，不知道哪一張對') from e
        if 兩:
            return [語.行('補好', '求單', str(兩[0]), 兩[1], 我)]
        求的 = 語.取欄(行們, '求單')[0]
        問們, 沒幾個 = ({d['物'] for d in 語.取欄(行們, '單上') if d['誰'] == '問' and d['幾個']}, {d['物'] for d in 語.取欄(行們, '單上') if d['誰'] != '問' and (not d['幾個'])})
        if 求的['問'] == '共' and (not 求的['物']) and 問們 and 沒幾個 and (not 問們 & 沒幾個) and (問們 <= {d['物'] for d in 語.取欄(行們, '單價')}) and ({語.種類(x) for x in 行們} <= {'單上', '單價', '求單', '買的價', '誰買', '用到的'}):
            行們 = [x for x in 行們 if 語.種類(x) != '單上' or 語.拆(x)[1]['誰'] == '問']
        if 求的['問'] in ('找', '回') and 語.取(行們, '單價') and 語.取(行們, '單付') and (not any((語.取(行們, k) for k in ('單上', '單退', '單共', '帶錢', '單費', '包裝', '單減', '滿減', '加工')))) and (max((i for i, x in enumerate(行們) if 語.種類(x) == '單價')) < min((i for i, x in enumerate(行們) if 語.種類(x) == '單付'))):
            行們 = [*(語.改(x, 問='找') if 語.種類(x) == '求單' else x for x in 行們 if 語.種類(x) != '問拿回'), *(語.行('單上', d['物'], '1', d['論'], '') for d in 語.取欄(行們, '單價'))]
        if 求的['問'] == '身' and len((帶 := 語.取欄(行們, '帶錢'))) == len((共 := 語.取欄(行們, '單共'))) == 1 and (退 := 語.取欄(行們, '滿減')) and all((d['門檻'] == '0' and d['種'] == '元' for d in 退)) and (not any((語.取(行們, k) for k in ('單價', '單上', '單付', '單退', '單費', '單減', '送掉')))):
            有 = F(帶[0]['多少']) - F(共[0]['多少']) + sum((F(d['多少']) for d in 退))
            if 有 >= 0:
                return [語.行('補好', '求單', str(有), f"{帶[0]['多少']} − {共[0]['多少']} + 退的", 我)]
        if 求的['問'] == '價' and 求的['誰'] == '原' and (len((共 := 語.取欄(行們, '單共'))) == len((件 := 語.取欄(行們, '單上'))) == len((減 := 語.取欄(行們, '滿減'))) == 1) and 件[0]['幾個'] and _是(件[0], 求的['物']) and (減[0]['門檻'] == '0') and (減[0]['種'] == '元') and (not any((語.取(行們, k) for k in ('單價', '單費', '單退', '單減')))):
            return [語.行('補好', '求單', str((F(共[0]['多少']) + F(減[0]['多少'])) / F(件[0]['幾個'])), f"({共[0]['多少']} + {減[0]['多少']}) ÷ {件[0]['幾個']}", 我)]
        if 求的['問'] == '價' and len((包 := 語.取欄(行們, '包裝'))) == 1 and (求的['物'] == 包[0]['物']) and (len((價 := 語.取欄(行們, '單價'))) == 1) and (價[0]['物'] == 包[0]['包']) and (not 語.取(行們, '單上')):
            return [語.行('補好', '求單', str(F(價[0]['多少']) / F(包[0]['幾個'])), f"{價[0]['多少']} ÷ {包[0]['幾個']}", 我)]
        if (差 := [d for d in 語.取欄(行們, '求單') if d['問'] == '價差']):
            return [語.行('補好', '求單', *_價差(語.取欄(行們, '單價'), 差[0], [d for d in 語.取欄(行們, '單上') if d['誰'] == '問']), 我)]
        if (問價 := [d for d in 語.取欄(行們, '求單') if d['問'] == '價' and d['物']]) and (not 語.取(行們, '單上')) and ({語.種類(x) for x in 行們} == {'單價', '求單'}):
            標 = [d for d in 語.取欄(行們, '單價') if _是(d, 問價[0]['物']) and d['論'] == 問價[0]['論'] and (d['幾個一份'] == '1')]
            if len(標) == 1:
                return [語.行('補好', '求單', 標[0]['多少'], '標的價錢', 我)]
        行們 = _問的那樣(_每樣都買(_照大類的價(_同一種的價(行們))))
        取 = lambda k: 語.取欄(行們, k)
        求 = 取('求單')[0]
        if any((d['多少'] == '不算' for d in 取('單費'))):
            費 = [F(d['多少']) for d in 取('單費') if d['多少'] != '不算']
            行們 = [語.改(x, 多少=str(F(語.拆(x)[1]['多少']) - sum(費))) if 語.種類(x) == '單共' else x for x in 行們 if 語.種類(x) != '單費']
        if 取('滿減') and 求['問'] == '共' and (not 求['物']) and all((d['門檻'] == '0' for d in 取('滿減'))) and (not any((取(k) for k in ('單減', '單退', '單費', '加工', '分攤')))):
            if len(取('單共')) == 1 and (not 取('單價')):
                全 = F(取('單共')[0]['多少'])
                少 = sum((F(d['多少']) for d in 取('滿減')))
                return [語.行('補好', '求單', str(全 - 少), f'{全} − {少}', 我)]
            if len(取('單價')) == 1 and (not 取('單上')) and (not 取('單共')) and all((d['種'] == '元' for d in 取('滿減'))):
                行們 = [*行們, 語.行('單上', 取('單價')[0]['物'], '1', 取('單價')[0]['論'], '')]
        if (樣 := _只問其中一樣(行們, 求)):
            return [語.行('補好', '求單', str(樣[0]), 樣[1], 我)]
        if '、' in 求['物'] and {*求['物'].split('、')} == {d['物'] for d in 取('單上')} == {d['物'] for d in 取('單價')} and (求['問'] == '共') and (not any((取(k) for k in ('單共', '單費', '加工', '要加', '單減', '滿減', '單退')))):
            求 = {**求, '物': ''}
        if '、' in 求['物']:
            raise _不會('只問其中兩樣，還有別的事，還不會')
        if (折們 := 取('單折')):
            _折得了嗎(行們, 求)
        if 求['問'] == '身':
            if not 取('單退') or not 取('單價') or len(取('帶錢')) != 1 or any((取(k) for k in ('單付', '送掉', '單共'))):
                raise _不會('問身上有多少，不歸單子')
            求 = {**求, '問': '找'}
        if 求['問'] == '共' and re.fullmatch(字表()['統稱'], 求['物']) and (not any((_是(d, 求['物']) for k in ('單價', '單上') for d in 取(k)))):
            求 = {**求, '物': ''}
        if (取('問拿回') or (求['問'] == '找' and (not 取('單付')) and (not 取('帶錢')))) and 取('單退') and 取('單價') and (not any((取(k) for k in ('單減', '滿減', '分攤', '單共', '單費', '加工')))):
            全求 = {**求, '問': '共', '物': '', '論': '', '誰': ''}
            全, 剩 = (_算(取('單價'), 取('單上'), [], 全求, 退們=退)[0] for 退 in ([], 取('單退')))
            return [語.行('補好', '求單', str(全 - 剩), f'{全} − {剩}', 我)]
        if 求['問'] == '找' and 取('各付') and (not 取('單付')):
            行們 = [語.行('單付', 語.拆(x)[1]['多少']) if 語.種類(x) == '各付' else x for x in 行們]
        if (各 := _付剩下的(行們, 求)):
            return [語.行('補好', '求單', str(各[0]), 各[1], 我)]
        if (各 := _每人付的(行們, 求)):
            return [語.行('補好', '求單', str(各[0]), 各[1], 我)]
        if 取('分攤') and any((d['誰'] != '大家' for d in 取('求分'))):
            求 = {**求, '誰': '', '物': ''}
        if (各 := _分人算(行們, 求)):
            return [語.行('補好', '求單', str(各[0]), 各[1], 我)]
        if 求['問'] == '差':
            raise _不會('比的是誰跟誰，看不出來')
        if any((d['幾人'] == '不知道' for d in 取('分攤'))):
            raise _不會('平分給幾個人，沒說')
        if 求['問'] == '幾' and len(取('包裝')) == 1 and 取('要夠') and (not 取('單共')) and (len(取('單上')) == 1) and (取('包裝')[0]['包'] in (求['論'], *求['物'].split()[-1:])):
            n = F(取('單上')[0]['幾個']) / F(取('包裝')[0]['幾個'])
            return [語.行('補好', '求單', str(-(-n.numerator // n.denominator)), f"{取('單上')[0]['幾個']} ÷ {取('包裝')[0]['幾個']}，不滿一包也要買一包", 我)]
        if 求['問'] == '價' and 求['物'] and (not 求['論']) and (not 取('單共')) and (len((量 := [d for d in 取('單上') if d['論'] and d['幾個'] and _是(d, 求['物'])])) == 1) and any((d['論'] == 量[0]['論'] and _是(d, 求['物']) for d in 取('單價'))):
            求 = {**求, '問': '共'}
        價們, 單們, 共們, 求, 倍 = _包好(取('單價'), _說兩次(取('單上'), 取('單又')), 取('單共'), 求, 取('包裝'), 取('要夠'))
        省 = _折掉多少(折們, 價們, 單們) if 折們 else 0
        if 折們 and 求['問'] == '省':
            return [語.行('補好', '求單', str(省), '只有那幾個少付的', 我)]
        值, 怎 = _算(價們, 單們, 共們, 求, 取('加工'), 取('要加'), 取('單費'), [*取('單付'), *_帶的(取('帶錢'), 取('單上'), 求)], 取('單退'), 取('單減'), 取('只加'), 取('也買'), 取('送掉'))
        值 *= 倍
        if 折們 and 求['問'] != '幾':
            值, 怎 = (值 + 省, f'{怎} + {省}') if 求['問'] == '找' else (值 - 省, f'{怎} − {省}')
        if (滿 := 取('滿減')):
            值, 怎 = _滿了沒(值, 怎, 滿, 求, bool(取('分攤') or 取('單減')))
        if not 取('分攤') and any((d['誰'] == '每人' for d in 取('求分'))):
            raise _不會('問一個人多少，幾個人平分沒說')
        攤 = 取('分攤')
        攤 = list({d['幾人']: d for d in 攤 if d['幾人'] != '他們'}.values()) or 攤
        if 攤 and (any((d['誰'] != '大家' for d in 取('求分'))) or len(攤) > 1):
            if len(攤) > 1 or 求['問'] != '共':
                raise _不會('說了平分，問的不是一個人付多少')
            幾 = {d['幾人'] for d in 取('一起買')} if 攤[0]['幾人'] == '他們' else {攤[0]['幾人']}
            if len(幾) != 1:
                raise _不會('幾個人平分，前面沒說')
            值, 怎 = (值 / int((幾 := 幾.pop())), f'({怎}) ÷ {幾}')
    except _不會 as e:
        if (一共 := _照說的一共(行們)):
            return [語.行('補好', '求單', str(一共[0]), 一共[1], 我)]
        return [語.行('不懂', 我, str(e), '')]
    from . import 退和減
    別樣 = [d for d in 取('單減') if len(單們) == 1 and 退和減.不是同一樣(d['物'], 單們[0]['物'])]
    return [語.行('補好', '求單', str(值), 怎, 我), *(語.行('丟', str(F(d['多少']) * (100 if d['種'] == '成' else 1)), f"打折的是 {d['物']}，不是買的那樣", 我) for d in 別樣)]

def _對(名: str, 論: str, 價們: list):
    中 = [d for d in 價們 if d['物'] == 名]
    if not 中 and 名:
        中 = [d for d in 價們 if set(名.split()) < set(d['物'].split()) and (名.split()[-1] == d['物'].split()[-1] or len(名.split()) == 1)] or [d for d in 價們 if set(d['物'].split()) < set(名.split()) and 名.split()[-1] == d['物'].split()[-1]]
    if not 中 and 論 and (包價 := [d for d in 價們 if d['物'] == 論 and (not d['論'])]):
        if len({d['多少'] for d in 包價}) > 1:
            raise _不會(f'一 {論} 有好幾種價錢，{名} 是哪一種看不出來')
        return 包價[0]
    if len({(d['物'], d['多少'], d['幾個一份']) for d in 中}) > 1:
        raise _不會(f'{名} 有兩種價錢，不知道是哪一種')
    from 常識 import 問值
    if 中 and {中[0]['論'], 論} == {'', 'pair'} and (問值.問('pair', '一組幾個', 名.split()[-1]) == 1):
        return 中[0]
    if 中 and (中[0]['論'] or 論) and (中[0]['論'] != 論):
        raise _不會(f"{名} 是論 {中[0]['論'] or '個'} 賣的，單子上寫的是 {論 or '個'}")
    return 中[0] if 中 else None

def _都是人(合: dict, 價們: list) -> dict:
    from 大類小類 import 屬於
    人價 = {d['物'] for d in 價們 if d['物'] and 屬於(d['物'].split()[-1], 'person')}
    人們 = [k for k in 合 if k[0] and 屬於(k[0].split()[-1], 'person')]
    if len(人價) == 1 and len(人們) == 1 and (not any((_是({'物': x}, 人們[0][0]) for x in 人價))):
        return {(next(iter(人價)), '') if k == 人們[0] else k: v for k, v in 合.items()}
    return 合

def _說兩次(單們: list, 又們: list) -> list:
    前 = [d for d in 單們 if d['誰'] != '問']
    後 = [d for d in 單們 if d['誰'] == '問' and (not any((_是(d, x['物']) and d['論'] == x['論'] and (d['幾個'] == x['幾個']) for x in 前)))]
    後 = [d for d in 後 if not any((x['物'] == d['論'] and x['幾個'] == d['幾個'] for x in 前))]
    if any((d['幾個'] not in {x['幾個'] for x in 單們} for d in 又們)):
        raise _不會('說全部幾個，前面沒說過')
    return [*前, *({**d, '誰': ''} for d in 後)]

def _包好(價們: list, 單們: list, 共們: list, 求: dict, 包們: list, 要夠: list) -> tuple:
    if not 包們:
        return (價們, 單們, 共們, 求, 1)
    if len({(d['包'], d['幾個'], d['物']) for d in 包們}) > 1:
        raise _不會('不只一種包裝')
    包, 新 = (包們[0], [])
    if 包['物'] != '它' and any((d['論'] == 包['包'] and (not _是({'物': 包['物']}, d['物'])) for d in 單們)):
        raise _不會(f"題目沒說：一{包['包']} {包['物']} 說了，別的東西一{包['包']}多少沒說")
    if 包['物'] == '它':
        物們 = {d['物'] for d in 單們 if d['物'].split()[-1] != 包['包']} or ({求['物']} if 求['物'] else set())
        if not 物們 and 單們:
            物們 = {包['包']}
        if len(物們) != 1:
            raise _不會('一包一包賣的是哪一樣，沒說')
        包 = {**包, '物': 物們.pop()}
    價們 = [{**d, '物': 包['物'], '論': 包['包']} if d['物'].split()[-1] == 包['包'] and (not d['論']) else d for d in 價們]
    for d in 單們:
        if not d['論'] and d['物'].split()[-1] == 包['包']:
            d = {**d, '物': 包['物'], '論': 包['包']}
        elif not d['論'] and _是({'物': 包['物']}, d['物']) and d['幾個']:
            n = F(d['幾個']) / F(包['幾個'])
            if n.denominator != 1:
                if not any((_是({'物': 包['物']}, x['物']) for x in 要夠)):
                    raise _不會(f"{d['物']} 一包 {包['幾個']} 個，買的不是整包")
                n = F(-(-n.numerator // n.denominator))
            d = {**d, '幾個': str(n), '論': 包['包']}
        新.append(d)
    if 求['問'] == '幾' and (not 新) and (_是({'物': 包['物']}, 求['物']) or 求['物'] == 包['包']):
        return (價們, [{'物': 包['物'], '幾個': '', '論': 包['包'], '誰': ''}], 共們, {**求, '物': 包['物']}, 1 if 求['物'] == 包['包'] else F(包['幾個']))
    if 求['問'] == '幾' and len(新) == 1 and 新[0]['幾個'] and (新[0]['論'] == 包['包']) and (求['物'] != 包['包']) and (包['物'] in ('它', 包['包']) or _是({'物': 包['物']}, 求['物'])):
        return (價們, 新, 共們, {**求, '問': '裡面'}, F(包['幾個']))
    if 求['問'] not in ('共', '找'):
        raise _不會('賣的是一包一包，這樣問還不會')
    return (價們, 新, 共們, 求, 1)

def _帶的(帶們: list, 單們: list, 求: dict) -> list:
    買的 = {x for x in [求['誰'], *(d['誰'] for d in 單們)] if x and x not in ('接', '問')}
    if 帶們 and 求['問'] != '找':
        return []
    if (本人 := [d for d in 帶們 if d['誰'] in 買的]):
        return 本人
    if any((d['誰'] and 買的 and (d['誰'] not in 買的) for d in 帶們)):
        raise _不會('題目沒說：帶錢的是別人，買東西的人有多少錢沒說' if len(帶們) == 1 else '帶錢的不只一個人，是誰的錢分不清')
    return 帶們

def _它是誰(價們: list, 單們: list) -> list:
    物們 = {(d['物'], d['論']) for d in 單們} or {(d['物'], d['論']) for d in 價們 if d['物'] != '它'}
    它們 = [d for d in 價們 if d['物'] == '它']
    if not 它們:
        return 價們
    if len(物們) != 1:
        raise _不會('說的價錢是哪一樣的，看不出來')
    (物, 論), = 物們
    別 = [d for d in 價們 if d['物'] != '它']
    return 別 + [{**d, '物': 物, '論': 論} for d in 它們 if not any((F(x['多少']) == F(d['多少']) for x in 別))]

def _退掉(單們: list, 退們: list) -> list:
    from . import 退和減
    for 退 in 退們:
        if 退['物'] == '全都':
            單們 = [{**d, '幾個': '0'} for d in 單們]
            continue
        中 = [d for d in 單們 if 退['物'] == '它' or _是({'物': 退['物']}, d['物']) or 退['物'] == d['論']] or [d for d in 單們 if d['物'].split()[-1].endswith(退['物'].split()[-1]) or not 退和減.不是同一樣(d['物'], 退['物'])]
        if len(中) == 1 and 退['幾個'] == '全部' and (not 中[0]['誰']):
            raise _不會('退的東西沒說是誰買的')
        if len(中) == 1 and 退['幾個'] == '全部':
            退 = {**退, '幾個': 中[0]['幾個']}
        if len(中) != 1 or not 中[0]['幾個'] or F(中[0]['幾個']) < F(退['幾個']):
            raise _不會('退的是哪一樣，或買了幾個，看不出來')
        單們 = [{**d, '幾個': str(F(d['幾個']) - F(退['幾個']))} if d is 中[0] else d for d in 單們]
    return 單們

def _滿了沒(值, 怎: str, 滿們: list, 求: dict, 還有: bool) -> tuple:
    if len(滿們) != 1 or 還有 or 求['問'] not in ('共', '找') or (求['分或元'] == '分'):
        raise _不會('滿多少才少收，又有別的折扣或分攤，還不會')
    滿 = 滿們[0]
    if 求['問'] == '找' and 滿['門檻'] == '0' and (滿['種'] == '元'):
        return (值 + F(滿['多少']), f"{怎} + {滿['多少']}")
    if 求['問'] == '找':
        raise _不會('滿多少才少收，問找多少，還不會')
    if not (值 > F(滿['門檻']) or (值 == F(滿['門檻']) and 滿['剛好'] == '算')):
        return (值, f"{怎}，沒滿 {滿['門檻']}")
    少 = 值 * F(滿['多少']) if 滿['種'] == '成' else F(滿['多少'])
    return (值 - 少, f'({怎}) − {少}')

def _留著(單們: list, 退們: list, 求: dict) -> tuple:
    中 = [d for d in 單們 if not 求['物'] or _是({'物': 求['物']}, d['物']) or 求['物'] == d['論']]
    if not 退們 or len(中) != 1 or len(單們) != 1 or (中[0]['論'] and 求['物'] != 中[0]['論'] and (求['論'] != 中[0]['論'])):
        raise _不會('留著幾個，單子上看不出來')
    return (F(中[0]['幾個']), '買的 − 退的')

def _少收(價們: list, 單們: list, 共們: list, 求: dict, 減們: list, 別的: list) -> tuple:
    from . import 退和減
    if len(減們) != 1 or len(單們) != 1 or (not 單們[0]['幾個']) or 共們 or any(別的[:3]) or (求['問'] not in ('省', '共', '找')):
        raise _不會('少收的不只一筆，或單子上不只一樣')
    減, 件 = (減們[0], 單們[0])
    if 退和減.不是同一樣(減['物'], 件['物']) and 求['問'] in ('共', '找'):
        減 = {**減, '種': '元', '多少': '0'}
    elif 退和減.不是同一樣(減['物'], 件['物']):
        raise _不會(f"題目沒說：打折的是 {減['物']}，買的是 {件['物']}")
    價 = _對(件['物'], 件['論'], 價們)
    if len(價們) > 1 or (價們 and (not 價)) or (not 價們 and (減['種'] == '成' or 求['問'] != '省')) or (價 and F(價['幾個一份']) != 1):
        raise _不會('少收以前一個多少，看不出來')
    n, 少 = (F(件['幾個']), F(減['多少']) * (F(價['多少']) if 減['種'] == '成' else 1))
    if 價 and 少 > F(價['多少']):
        raise _不會('少收的比價錢還多')
    if 求['問'] == '省':
        return (n * 少, f'{n}×{少}')
    付 = n * (F(價['多少']) - 少)
    if 求['問'] == '共':
        return (付, f"{n}×({價['多少']} − {少})")
    if len(別的[3]) != 1 or F(別的[3][0]['多少']) < 付:
        raise _不會('付多少沒說，或不夠付')
    return (F(別的[3][0]['多少']) - 付, f"{別的[3][0]['多少']} − {付}")

def _算(價們: list, 單們: list, 共們: list, 求: dict, 加們=(), 要們=(), 費們=(), 付們=(), 退們=(), 減們=(), 只們=(), 也買=(), 送們=()) -> tuple:
    from . import 加工
    單們 = [{**d, '物': 價們[0]['物'], '論': 價們[0]['論']} if d['物'] == '它' and len({x['物'] for x in 價們}) == 1 else d for d in 單們]
    價們 = _它是誰(價們, 單們)
    期價 = [d for d in 價們 if '一段時間' in 字的用處(d['物'])]
    if len(價們) > 1 and 期價 and (not (len(期價) == 1 and all((any((_是(d, x['物']) for x in 單們)) for d in 價們)))):
        raise _不會('有一個價錢只知道是一小時的，不知道是哪一樣的')
    if 求['問'] == '回' and 退們 and (not 付們):
        全, 留 = (_算(價們, x, (), {**求, '問': '共'}, 加們, 要們) for x in (單們, _退掉(單們, 退們)))
        return (全[0] - 留[0], f'({全[1]}) − ({留[1]})')
    if 求['問'] == '回':
        if 退們:
            raise _不會('付了多少、又退了東西，拿回多少分不清')
        求 = {**求, '問': '找'}
    if 送們 and (not 價們) and (not 共們):
        raise _不會('沒有說價錢，不是買東西的帳')
    if 退們:
        單們 = _退掉(單們, 退們)
    if 求['問'] == '留':
        return _留著(_退掉(單們, 送們) if 送們 else 單們, [*退們, *送們], 求)
    if 送們 and 求['問'] in ('幾', '裡面'):
        raise _不會('後來又用掉、送掉幾個，問的是哪時候的')
    if 求['問'] == '裡面':
        return (F(單們[0]['幾個']), '幾包 × 一包幾個')
    if 減們 or 求['問'] == '省':
        return _少收(價們, 單們, 共們, 求, 減們, [加們, [*要們, *只們], 費們, 付們])
    if 加們 or 要們:
        價們 = [{**d, '物': ' '.join((w for w in d['物'].split() if not 加工.是素的(w))) or d['物']} for d in 價們]
    部分 = F(0)
    if 只們:
        if len(單們) != 1 or not 單們[0]['幾個'] or any((F(d['幾個']) > F(單們[0]['幾個']) for d in 只們)) or ((剩 := 加工.只加幾個(加們, 只們)) is None):
            raise _不會('只有幾個要另外加，加的是哪一樣看不出來')
        加們, 部分 = 剩
    if 要們 and (not 加們):
        raise _不會(f"另外要的 {要們[0]['字']} 要不要錢，沒說")
    if 求['誰'] and 單們 and all((d['誰'] not in ('', '接') for d in 單們)) and (len({d['誰'] for d in 單們}) > 1):
        別人 = {d['物'] for d in 單們 if d['誰'] != 求['誰']}
        單們, 共們 = ([d for d in 單們 if d['誰'] == 求['誰']], [d for d in 共們 if d['誰'] == 求['誰']])
        價們 = [d for d in 價們 if d['物'] not in 別人 or any((_是(d, x['物']) for x in 單們))]
    if len(價們) == 1 and 價們[0]['論'] and (not any((_是(價們[0], d['物']) for d in 單們))):
        單們 = [{**d, '物': 價們[0]['物'], '論': 價們[0]['論']} if d['物'] == 價們[0]['論'] and (not d['論']) else d for d in 單們]
    if 求['問'] == '共' and 求['物'] and (求['物'] != '每樣一個') and any((_是({'物': 求['物']}, d['物']) for d in 價們)) and (not any((_是({'物': 求['物']}, d['物']) for d in 單們))):
        raise _不會(f"題目沒說：買了幾個 {求['物']}")
    if 求['問'] == '共' and 求['物'] and (求['物'] != '每樣一個') and (len(單們) > 1):
        那樣 = [d for d in 單們 if _是({'物': 求['物']}, d['物'])]
        if len(那樣) == 1 and (not 共們):
            價們 = [d for d in 價們 if _是(d, 那樣[0]['物']) or d['物'] == 那樣[0]['論']]
            單們 = 那樣
    if 求['問'] == '共' and 求['物'] and (求['物'] != '每樣一個') and 費們 and (not 共們) and any((_是({'物': 求['物']}, d['物']) for d in 單們)):
        費們 = []
    if 求['誰'] and any((d['誰'] not in ('', '接', 求['誰']) for d in 單們)) and any((d['誰'] in ('', '接') for d in 單們)):
        raise _不會('有一筆不知道是誰買的')
    if 求['物'] == '每樣一個' and (not 單們) and (len(價們) > 1):
        if 求['論'] and F(求['論']) != len(價們):
            raise _不會(f"問 {求['論']} 樣，只說了 {len(價們)} 樣的價錢")
        單們 = [{'物': d['物'], '幾個': '1', '論': d['論'], '誰': ''} for d in 價們]
    誰們 = {d['誰'] for d in [*單們, *共們] if d['誰'] not in ('', '接')} | ({求['誰']} if 求['誰'] else set())
    if len(誰們) > 1:
        raise _不會('不只一個人在買')
    if not 單們 and 求['問'] == '價' and 加們 and 求['物']:
        單們, 求 = ([{'物': 求['物'], '幾個': '1', '論': 求['論'], '誰': ''}], {**求, '問': '共'})
    if not 單們 and 求['問'] == '價' and (len(價們) == 1) and any((d['物'].split()[-1] == 價們[0]['論'].split()[-1] for d in 送們 if d['物'] and 價們[0]['論'])):
        raise _不會('用掉了幾個、一個多少都說了，問的是那些一共還是一個，看不出來')
    if not 單們 and 求['問'] == '價' and (len(價們) == 1) and _是(價們[0], 求['物'] or 價們[0]['物']) and (not 共們):
        if 求['論'] and 價們[0]['論'] and (求['論'] != 價們[0]['論']) and (倍 := __import__('單位換算').倍(價們[0]['論'], 求['論'])):
            return (F(價們[0]['多少']) / F(價們[0]['幾個一份']) / F(倍) * (100 if 求['分或元'] == '分' else 1), f'一份的錢 ÷ {倍}')
        if 求['論'] and 求['論'] != 價們[0]['論']:
            raise _不會(f"價錢是論 {價們[0]['論'] or '個'} 說的，問的是論 {求['論']}")
        return (F(價們[0]['多少']) / F(價們[0]['幾個一份']) * (100 if 求['分或元'] == '分' else 1), '一份的錢 ÷ 一份幾個')
    if 求['問'] == '幾' and 求['論'] and 共們 and 單們 and any((d['物'] == 求['論'] for d in 價們)) and (not any((d['物'] == 求['論'] or _是({'物': 求['物']}, d['物']) for d in 單們))):
        單們, 求 = ([*單們, {'物': 求['論'], '幾個': '', '論': '', '誰': ''}], {**求, '物': 求['論'], '論': ''})
    if not 單們 and 求['問'] == '幾' and 共們 and (len(價們) == 1) and (_是(價們[0], 求['物']) or 求['論'] == 價們[0]['物']):
        單們 = [{'物': 價們[0]['物'], '幾個': '', '論': 價們[0]['論'], '誰': ''}]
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
    if len(付們) != (求['問'] == '找') or len(費們) > 1:
        raise _不會('付出去的錢說了，問的不是找錢；或收了兩次費' if 付們 or 費們 else '付了多少沒說')
    合 = _都是人(合, 價們)
    對上 = []
    已, 缺, 式, 加了 = (sum((F(d['多少']) for d in 費們), 部分), [], [*([str(部分)] if 部分 else []), *(d['多少'] for d in 費們)], [])
    for (名, 論), n in 合.items():
        價 = _對(名 if not 加們 or any((d['物'] == 名 for d in 價們)) else 名.split()[-1], 論, 價們)
        對上 += [價['物']] if 價 else []
        if 加們:
            加, 用 = 加工.加多少(名, 論, 加們, 要們, len(合) == 1)
            if 加 is None or (not 價 and 用):
                raise _不會(用 if 加 is None else f'{名} 本來多少錢沒說')
            加了 += 用
            價 = {**價, '多少': str(F(價['多少']) + 加 * F(價['幾個一份']))} if 價 else 價
        if 價 and n is not None:
            份 = n / F(價['幾個一份'])
            if F(價['幾個一份']) != 1 and 份.denominator != 1:
                raise _不會(f'{名} 是幾個一份賣的，買的不是整份')
            已 += 份 * F(價['多少'])
            式.append(f"{份}×{價['多少']}")
        elif not (費們 and n == 1 and (名 in ('day', 'week', 'month'))):
            缺.append((名, 論, n, 價))
    if (沒用 := [d['物'] for d in 價們 if d['物'] not in 對上 and (not any((_是(d, 名) for 名, _ in 合)))]):
        if 也買 or 求['問'] not in ('共', '找') or 缺 or any((not n for n in 合.values() if n is None)):
            raise _不會(f'{沒用[0]} 說了價錢，沒說買幾個')
    if len(加了) < len(加們):
        raise _不會('有一種另外加的錢，不知道加在哪一樣')
    分 = 100 if 求['分或元'] == '分' else 1
    if 求['問'] == '共' and 求['物'] and (len(缺) == 1) and (缺[0][0] == 求['物']) and 共們 and (F(共們[0]['多少']) >= 已):
        return ((F(共們[0]['多少']) - 已) * 分, f"{共們[0]['多少']} − {已}")
    from 大類小類 import 屬於
    if 求['問'] == '幾' and 求['物'] == 'person' and (len(缺) == 1) and (缺[0][2] is None) and 共們 and all((屬於(名.split()[-1], 'person') for 名, _ in 合)):
        有 = sum((n for n in 合.values() if n is not None))
        值, 怎 = _算(價們, 單們, 共們, {**求, '物': 缺[0][0], '論': 缺[0][1]}, 加們, 要們, 費們, 付們, 退們, 減們, 只們, 也買, 送們)
        return (值 + 有, f'{有} + {怎}')
    if 求['問'] == '共' and 求['物'] and 缺 and (知 := [(名, n) for (名, 論), n in 合.items() if 名 == 求['物'] and n is not None and all((x[0] != 名 for x in 缺))]):
        名, n = 知[0]
        if len((價 := [d for d in 價們 if d['物'] == 名])) == 1 and 價[0]['幾個一份'] == '1':
            return (n * F(價[0]['多少']) * 分, f"{n}×{價[0]['多少']}")
    if 求['問'] in ('共', '找'):
        if (沒數 := [x[0] for x in 缺 if x[2] is None and x[3] is None]):
            raise _不會(f'題目沒說：{沒數[0]} 買幾個、多少錢')
        if 缺:
            raise _不會(f'{缺[0][0]} 一個多少或幾個，沒說')
        if 共們 and F(共們[0]['多少']) != 已:
            raise _不會('一共說了，加起來又不一樣')
        if 求['問'] == '找':
            if F(付們[0]['多少']) < 已:
                raise _不會('付的錢不夠')
            return ((F(付們[0]['多少']) - 已) * 分, f"{付們[0]['多少']} − ({' + '.join(式)})")
        return (已 * 分, ' + '.join(式))
    if not 共們:
        raise _不會('一共多少沒說')
    if len(缺) != 1:
        raise _不會('不知道的不只一格' if 缺 else '每一格都知道了，問的不是單子上的')
    (名, 論, n, 價), 餘 = (缺[0], F(共們[0]['多少']) - 已)
    if 求['物'] and (not _是({'物': 求['物']}, 名)) and (求['物'] != 論) or (not 求['物'] and 求['論'] and (求['論'] not in (論, 名))) or 餘 < 0 or (餘 == 0 and 求['問'] != '幾'):
        raise _不會('問的不是缺的那一樣' if 餘 > 0 else '剩下的不夠付')
    if 求['問'] == '價' and n and (not 價):
        return (餘 / n * 分, f"({共們[0]['多少']} − {已}) ÷ {n}")
    if 求['問'] == '幾' and 價 and (n is None):
        if 論 and (餘 / F(價['多少'])).denominator != 1 and (論 not in ('pound', 'kilogram', 'meter', 'foot', 'yard', 'gram', 'liter', 'ounce')):
            raise _不會('算出來不是整包')
        幾 = 餘 / F(價['多少']) * F(價['幾個一份'])
        if 幾.denominator != 1 and (not 論):
            raise _不會('算出來不是整個的')
        return (幾, f"({共們[0]['多少']} − {已}) ÷ {價['多少']}")
    raise _不會('問的那一格，題目已經說了，或還差一格')

def _同一種的價(行們: list) -> list:
    import 螺旋語 as 語
    價們, 單們 = (語.取欄(行們, '單價'), 語.取欄(行們, '單上'))
    if len(價們) != 1 or len(單們) < 2 or 價們[0]['論'] or (len(價們[0]['物'].split()) < 2) or any((d['論'] or len(d['物'].split()) < 2 or d['物'].split()[-1] != 價們[0]['物'].split()[-1] for d in 單們)) or (價們[0]['物'] in {d['物'] for d in 單們}):
        return 行們
    from 常識 import 集合
    *形, 頭 = 價們[0]['物'].split()
    if any((集合.屬於(w, 類)['值'] == 1 for w in 形 for 類 in ('color', 'size'))):
        return 行們
    return [語.改(x, 物=頭) if 語.種類(x) == '單價' else x for x in 行們]

def _照大類的價(行們: list) -> list:
    import 螺旋語 as 語
    from 常識 import 集合
    價們, 單們 = (語.取欄(行們, '單價'), 語.取欄(行們, '單上'))
    沒價, 沒買 = ([d for d in 單們 if not any((_是(x, d['物']) for x in 價們))], [x for x in 價們 if not any((_是(x, d['物']) for d in 單們))])
    if len(沒價) != 1 or len(沒買) != 1 or 沒買[0]['論'] not in (沒價[0]['論'], '沒說') or ((說 := 集合.屬於(沒價[0]['物'], 沒買[0]['物']))['值'] != 1) or (說['方式'] != '類'):
        return 行們
    if any((d['包'] == 沒買[0]['物'].split()[-1] and _是(d, 沒價[0]['物']) for d in 語.取欄(行們, '包裝'))):
        return 行們
    return [語.改(x, 物=沒買[0]['物']) if 語.種類(x) == '單上' and 語.拆(x)[1] == 沒價[0] else x for x in 行們]

def _是(價: dict, 名: str) -> bool:
    甲, 乙 = (價['物'].split(), 名.split())
    return bool(甲 and 乙) and (set(甲) <= set(乙) or set(乙) <= set(甲)) and (甲[-1] == 乙[-1] or len(甲) == 1 or len(乙) == 1)

def 自己交代完(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好'))

def 補出沒說的(行們: list) -> bool:
    import 螺旋語 as 語
    return bool(語.取欄(行們, '補好') and (語.取(行們, '人付') or (語.取(行們, '單退') and 語.取(行們, '單價') and (not 語.取(行們, '單付'))) or (語.取欄(行們, '單共') and any((not d['幾個'] for d in 語.取欄(行們, '單上'))))))

def 退了錢(行們: list) -> bool:
    import 螺旋語 as 語
    合買 = 語.取(行們, '一起買') and 語.取(行們, '單價') and any((d['誰'] for d in 語.取欄(行們, '單共')))
    return bool(語.取欄(行們, '補好') and (合買 or (語.取(行們, '單退') and 語.取(行們, '帶錢'))))
