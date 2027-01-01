# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 數詞
import 題文正規
_字數 = {k: v for k, v in 數詞.整數詞(百=False, 打=False).items() if v < 100}
_第 = {k: v for k, v in 數詞.第幾.items() if re.fullmatch('[a-z]+', k)}
_數詞 = '|'.join(sorted(_字數, key=len, reverse=True))
_序 = '|'.join(sorted(_第, key=len, reverse=True))
_幾 = f'(?:\\d+|{_數詞})'
_值 = '\\$?\\d+(?:\\.\\d+)?'
_均 = '(?:average[sd]?|mean)'
_單 = '(?: (?!and\\b|over\\b|on\\b|in\\b|across\\b|for\\b|points? on\\b)[a-z]+)?'
_項 = f'{_值}{_單}(?: (?:on|in) (?:the )?[A-Z][a-z]+)?'
_串 = re.compile(f'{_項}(?:, {_項})*,? and {_項}')
_量名 = '(?:(?:score|grade|mark|weight|mass|height|length|price|cost|age|time|temperature) )?'
_平均句 = [re.compile(f'(?i)\\b(?:takes?|took|plays?|played|writes?|wrote|has|had) (?P<個>{_幾}) [a-z]+ and (?:has|had|gets|got|earned) an? {_均} {_量名}of (?P<均>{_值})'), re.compile(f'(?i)\\b{_均}(?: (?:score|grade|mark|weight|height|length|price|cost|age|number|amount)(?: of [a-z]+)?)? of (?P<個>{_幾}) (?:[a-z]+ ){{1,2}}(?:is|was) (?P<均>{_值})'), re.compile(f'(?i)\\b(?P<個>{_幾}) (?:other )?[a-z]+(?: of [a-z]+)? (?:(?:have|had|has|with) (?:an? )?{_均} {_量名}(?:of )?|{_均} )(?P<均>{_值})'), re.compile(f'(?i)\\b{_均} {_量名}(?:of )?(?P<均>{_值})(?: (?:[a-z]+)){{0,4}}? (?:over|across|on|in|for|after) (?:(?:the|his|her|their|its) )?(?:first )?(?P<個>{_幾})(?: [a-z]+)'), re.compile(f'(?i)\\ban? (?P<均>{_值}) {_均} (?:over|across|on|in|for) (?P<個>{_幾}) [a-z]+'), re.compile(f'(?i)\\b{_均} (?:[a-z]+ )?of (?:the )?(?P<個>{_幾}) [a-z]+ (?:is|was) (?P<均>{_值})'), re.compile(f'(?i)\\b{_均} (?:[a-z]+ )?(?:on|over|for|across|in) (?:(?:the|his|her|their|its) )?(?:first )?(?P<個>{_幾}) [a-z]+ (?:is|was) (?P<均>{_值})'), re.compile(f'(?i)\\b(?P<個>{_幾}) [a-z]+ [a-z]+ (?P<均>{_值})(?: [a-z]+)?(?: (?:a|an|per|each) [a-z]+)? on average')]
_不碰 = re.compile("(?i)\\b(?:lowest|highest|drop(?:s|ped)?|double[sd]?|twice|half|times|percent|instead|corrected|weighted|counts?|at least|at most|more than|less than|fewer|if|unless|each of|both|than|median|mode|range|total|sum|mistake\\w*|wrong\\w*|excluding|except|not|never|about|around|nearly|speed|rate|velocity)\\b|%|(?<![\\w.])-\\d|\\b(?:hours?|minutes?) (?:in|for)\\b|n't\\b")
_走 = re.compile('(?i)\\b(?:leaves?|left|removed?|removes|taken (?:out|away)|quits?|withdr[ae]ws?|drops out|dropped out)\\b')
_來 = re.compile('(?i)\\b(?:added|adds?|joins?|joined|then|another|new|next|fifth|sixth|fourth)\\b')
_星期 = '(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day'

def _冒出來的(問: str, 描: str) -> list:
    from 問平均 import _不算
    import 詞形
    幹 = lambda w: re.sub('(?:es|s|d|ed)$', '', 詞形.動詞原形(w) or w)
    說過 = {幹(w) for w in re.findall('[a-z]+', 描.lower())}
    return [w for w in re.findall('[a-z]+', 問.lower()) if len(w) > 2 and w not in _不算 and (幹(w) not in 說過) and (w not in ('total', 'all', 'altogether', 'sum', 'score', 'have', 'has', 'get', 'make', 'they', 'she', 'need'))]

def _整(字: str) -> int:
    return int(字) if 字.isdigit() else _字數[字.lower()]

def _數們(句: str) -> list:
    return re.findall(f'(?i){_值}|\\b(?:{_數詞})\\b', 句)

def _拿(句: str, m) -> str:
    return 句[:m.start()] + ' ◯ ' + 句[m.end():]

def _寫(n: int) -> str:
    return next((k for k, v in _字數.items() if v == n and '-' not in k), str(n))

def _缺(個: int, 均: str, 值們: list) -> str:
    return f"The average of {個} numbers is {均}. {_寫(個 - 1).capitalize()} of the numbers {('are' if 個 > 2 else 'is')} {_列(值們)}. What is the last number?"

def _列(值們: list) -> str:
    return ', '.join(值們[:-1]) + (', and ' if len(值們) > 2 else ' and ' if len(值們) > 1 else '') + 值們[-1]
_量 = re.compile('(?i)(?<![\\d.$-])(?P<前>(?:over|across|on|in|for|after|(?:the|his|her|their|its) (?:first|last|next)|of the|these|those) )?(?P<數>\\d+(?:\\.\\d+)?)(?P<單>[- ][a-z]+)?|\\$(?P<元>\\d+(?:\\.\\d+)?)')

def _同單位(題: str) -> str:
    import 換成問的單位 as 換
    import 單位換算
    *前們, 問 = 題文正規.切句(題)
    描 = ' '.join(前們)
    單 = lambda w: next((u for u in [單位換算.單位(w.strip(' -').lower())] if u), None)
    有 = []
    描 = re.sub('(?<![\\d.$])\\d+(?:\\.\\d+)?(?:, (?:and )?\\d+(?:\\.\\d+)?)*(?:,? and \\d+(?:\\.\\d+)?) ([a-z]+)', lambda m: re.sub('\\d+(?:\\.\\d+)?(?=,| and |$)', f'\\g<0> {m[1]}', m[0][:-len(m[1]) - 1]) + ' ' + m[1] if 單(m[1]) else m[0], 描).replace('  ', ' ')
    描 = re.sub('\\b([a-z]+) \\1\\b', lambda m: m[1] if 單(m[1]) else m[0], 描)
    for m in _量.finditer(描):
        if m['元']:
            有.append((m, 'dollars'))
        elif m['單'] and (not m['前']) and 單(m['單']):
            有.append((m, m['單'].strip(' -').lower()))
    if not 有:
        return 題
    種們 = {單(w).dim for _, w in 有}
    問的 = [w for w in re.findall('[a-z]+', ' '.join(re.findall('(?i)\\b(?:in|how many) ([a-z]+)', 問)).lower()) if 單(w) and 單(w).dim in 種們]
    if len({單(w).factor for _, w in 有} | {單(w).factor for w in 問的}) == 1 and len(種們) == 1:
        return ' '.join([*前們, 問])
    if len(種們) != 1 or len(set(問的)) > 1:
        return 題 if len({單(w).factor for _, w in 有}) == len(種們) and (not 問的) else ''
    到 = 問的[0] if 問的 else min((w for _, w in 有), key=lambda w: 單(w).factor)
    出, 末 = ('', 0)
    for i, (m, w) in enumerate(有):
        倍 = 換.倍(w, 到)
        if 倍 is None:
            return ''
        值 = 倍 * F(m['元'] or m['數'])
        出 += 描[末:m.start()] + f'{float(值):g} {到}'
        末 = m.end()
    出 += 描[末:]
    if re.search(f'(?<![\\d.])\\d+(?:\\.\\d+)?(?=,| and \\d)', 出):
        return ''
    return f'{出} {問}'
_一串同單位 = re.compile('(?<![\\d.$])(?P<列>\\d+(?:\\.\\d+)?(?:, \\d+(?:\\.\\d+)?)*,? and \\d+(?:\\.\\d+)?) (?P<單>[a-z]+)\\b')

def 換成問的(題: str) -> str:
    import 單位換算
    *前們, 問 = 題文正規.切句(題) or ['']
    m = re.search(f'(?i)\\b{_均}\\b.* in ([a-z]+)\\?$', 問)
    描 = ' '.join(前們)
    串們 = [*_一串同單位.finditer(描)]
    if not m or len(串們) != 1 or (not (倍 := 單位換算.倍(串們[0]['單'], m[1]))) or (F(倍) == 1) or re.search('\\d', 描.replace(串們[0][0], '')):
        return 題
    新 = re.sub('\\d+(?:\\.\\d+)?', lambda x: f'{float(F(x[0]) * F(倍)):.10g}', 串們[0]['列'])
    return f"{描.replace(串們[0][0], f'{新} {m[1]}')} {問}"
_人數 = '(?:students|pupils|children|people|players|members|boys|girls|kids|workers|tests|exams|boxes)'

def _兩班(題: str) -> str:
    *前們, 問 = 題文正規.切句(題) or ['']
    if len(前們) == 1 and (m := re.match(f'(?i)^(?:the |in a class, )?(\\d+) [a-z]+(?: (?:in|of|on) [a-z ]+?)? averaged? (\\d+(?:\\.\\d+)?)(?: points?| percent)?(?: on [a-z ]+)?,? (?:and|while|but) (?:the )?(?:other )?(\\d+) [a-z]+ averaged? (\\d+(?:\\.\\d+)?)(?: points?| percent)?(?: on [a-z ]+)?\\.$', 前們[0])) and re.match(f'(?i)^what (?:is|was) the (?:average (?:score )?(?:of|for) (?:the (?:whole|entire) [a-z]+|(?:all|everyone)[a-z \\d]*)|(?:class|group|overall|combined|whole class|team) {_均}(?: score)?)\\?$', 問):
        return f'The average of {m[1]} numbers is {m[2]}. The average of another {m[3]} numbers is {m[4]}. What is the average of all {int(m[1]) + int(m[3])} numbers?'
    幾總 = re.findall('\\d+', 問)
    if not re.search(f'(?i)\\b{_均}\\b', 問) or not re.search('(?i)\\b(?:all|combined|merged|together|single group|overall|both)\\b', 問) or len(幾總) > 1 or re.search('(?i)\\b(?:left|joins?|joined|more|fewer|than|then|third|three|moves?|moved)\\b', 題):
        return ''
    文 = re.sub(f'(?i)\\b({_數詞})\\b(?= {_人數}\\b|[.?,]| points)', lambda m: str(_字數[m[1].lower()]), ' '.join(前們))
    段們 = re.split('(?=\\b(?:In )?(?:Class|Group|Team|School|Section) [A-Z1-9]\\b)|(?=\\bA second (?:class|group)\\b)', 文)
    出 = []
    for 段 in 段們:
        段 = re.sub('(?i)\\b(?:class|group|team|school|section|room|page) (?:\\d+|[A-Z])\\b', '', 段)
        個, 段二 = (re.findall(f'(?i)\\b(\\d+) {_人數}\\b', 段), re.sub(f'(?i)\\b\\d+ {_人數}\\b', ' ', 段))
        首 = '. '.join((x for x in re.split('\\. ', 段二) if re.search(f'(?i)\\b{_均}|averaging\\b', x)))
        均 = re.findall('\\d+(?:\\.\\d+)?', 首)
        if not 個 and (not 均):
            continue
        if len(個) != 1 or len(均) != 1:
            return ''
        出.append((int(個[0]), 均[0]))
    if len(出) != 2:
        return ''
    (甲, 甲均), (乙, 乙均) = 出
    if 幾總 and int(幾總[0]) != 甲 + 乙:
        return ''
    return f'The average of {甲} numbers is {甲均}. The average of another {乙} numbers is {乙均}. What is the average of all {甲 + 乙} numbers?'

def 照題(題: str) -> str:
    try:
        if not re.search(f'(?i)\\b{_均}\\b|\\bevenly\\b', 題):
            return 題
        if (兩 := _兩班(題)):
            return 兩
        同 = _同單位(題)
        return 同 and _照題(同) or 題
    except (KeyError, ValueError, IndexError):
        return 題

def _平均說得出(題: str, 句: str) -> str:
    問 = 題文正規.切句(題)[-1]
    if re.search('(?i)\\b(?:known|given|listed)\\b', 問) and re.search(f'(?i)\\b{_均}\\b', 句) and (not _串.search(句)):
        return '問的是寫出來的那幾個，平均用不到'
    return ''
照題.說得出 = _平均說得出

def _照題(題: str) -> str:
    *前們, 問 = 題文正規.切句(題)
    if len(前們) > 3 or not re.search(f'(?i)\\b{_均}\\b|\\bevenly\\b', 題) or _不碰.search(re.sub('(?i)\\bif (?=(?:his|her|the)\\b)', '', re.sub('(?i)^if the [a-z]+ were shared evenly\\b', '', 問) if 'evenly' in 問 else ' '.join([*前們, re.sub('(?i)\\btotal\\b|\\bsum of the (?=(?:[a-z]+ )?known\\b)', '', 問)]))):
        return ''
    if (m := re.match(f'(?i)to (?P<目>[^,]+), (?P<問>what .+?) if (?P<列>(?:his|her|the) .+)\\?$', 問)):
        前們, 問 = ([*前們, f"The {m['目'].split(' ', 2)[-1]}.", m['列'][0].upper() + m['列'][1:] + '.'], m['問'] + '?')
    if (m := re.match('^(After [^,?]+), ((?:what|how) [^?]+\\?)$', 問)):
        前們, 問 = ([*前們, m[1] + '.'], m[2])
    群, 值們, 剩 = ([], [], [])
    for 句 in 前們:
        while (m := next((m for 樣 in _平均句 if (m := 樣.search(句))), None)):
            群.append((_整(m['個']), m['均'].lstrip('$')))
            句 = _拿(句, m)
        if (m := _串.search(句)):
            if 值們:
                return ''
            值們 = [v.lstrip('$') for v in re.findall(_值, m[0])]
            句 = _拿(句, m)
            幾個們 = _數們(句)
            if len(幾個們) > 1 or (幾個們 and _整(幾個們[0]) != len(值們)) or _走.search(句):
                return ''
            有幾 = bool(幾個們)
        elif _數們(句):
            剩.append(句)
    問均 = re.search(f'(?i)\\b{_均}\\b', 問)
    if len(群) == 1 and (not 值們) and (not 剩) and (not 問均) and (len(前們) == 1) and re.search('(?i)\\b(?:total|in all|altogether)\\b', 問) and (not _數們(問)) and (not re.search('(?i)\\b(?:how many|number of) (?:[a-z]+ )?(?:games?|days?|weeks?|tests?|friends|people|players|boxes|bags)\\b', 問)) and (not _冒出來的(問, 前們[0])):
        return f'The average of {群[0][0]} numbers is {群[0][1]}. What is the sum of the numbers?'
    if len(群) == 1 and (not 剩) and re.search('(?i)\\b(?:total|sum|altogether|in all)\\b', 問):
        幾, 均 = 群[0]
        問數 = [_整(x) for x in _數們(問) if re.fullmatch('\\d+|[A-Za-z-]+', x)]
        if 值們 and 問數 == [len(值們)] and re.search('(?i)\\b(?:known|given|listed|these|those)\\b', 問) and (len(值們) < 幾):
            return f'The numbers are {_列(值們)}. What is the sum of the numbers?'
        if not 值們 and len(問數) == 1 and (len(前們) == 1) and re.search(f'(?i)\\b(?:this|that|the same) {_均}\\b', 問):
            return f'The average of {問數[0]} numbers is {均}. What is the sum of the numbers?'
    if len(群) == 1 and (not 值們) and (not 剩) and (m := re.search(f'(?i)\\b{_均} (?:[a-z]+ )?(?:to|of) (?P<均>{_值})', 問)):
        幾, 均 = 群[0]
        第 = [_第[w] for w in re.findall('[a-z]+', 問.lower()) if w in _第]
        if 第 == [幾 + 1] and 1 < 幾 <= 12 and (not _數們(_拿(問, m))) and re.search('(?i)\\b(?:score|grade|mark|points?|must|need|needs|have to|has to)\\b', 問):
            return _缺(幾 + 1, m['均'].lstrip('$'), [均] * 幾)
        return ''
    if (m := re.search(f'(?i)\\b(?:{_均} (?:[a-z]+ )?of|{_均} to) (?P<均>{_值})', 問)):
        第 = [_第[w] for w in re.findall('[a-z]+', 問.lower()) if w in _第]
        if 群 or 剩 or len(第) != 1 or (第[0] != len(值們) + 1) or len(_數們(_拿(問, m))):
            return ''
        return _缺(第[0], m['均'].lstrip('$'), 值們)
    問的數 = [_整(x) for x in _數們(問) if '$' not in x]
    要缺 = not 問均 and re.search(f'(?i)\\b(?:{_序}|missing|last|other|remaining|final)\\b|\\bon (?:{_星期}|day)\\b', 問)
    if 要缺 and len(群) == 1 and (not 剩) and (len(值們) == 群[0][0] - 1):
        第 = [_第[w] for w in re.findall('[a-z]+', 問.lower()) if w in _第]
        if 第 and 第 != [群[0][0]] or [x for x in 問的數 if x not in (1, 群[0][0])] or re.search('(?i)\\bmore\\b', 問):
            return ''
        return _缺(*群[0], 值們)
    if re.search('(?i)\\b(?:need|needs|must|should|has to|have to|target|goal|desired|reach|raise|bring|want|wants)\\b', 問):
        return ''
    if not 問均 and (not ('evenly' in 問 and re.search('(?i)\\beach\\b', 問))):
        return ''
    if (物 := re.search('(?i)\\b(?:average|mean) (?:number|amount) of ([a-z]+)', 問)):
        幹 = re.escape(物[1].rstrip('s'))
        if not re.search(f'(?i)\\b{幹}', ' '.join(前們)) or re.search(f'(?i)\\b{_幾} {幹}', ' '.join((_串.sub('◯', x) for x in 前們))):
            return ''
    if 值們 and (not 群) and (not 剩) and (len(值們) > 1):
        from 概念.一列數的動作 import 說到最大最小
        if any((_走.search(x) or 說到最大最小(x) for x in [*前們, 問] if not _串.search(x))):
            return ''
        if 問的數 and 問的數 != [len(值們)] or (not 有幾 and re.search('(?i)\\b(?:per|each|every|daily|weekly|a day)\\b|evenly', 問)):
            return ''
        return f'The numbers are {_列(值們)}. What is the average of the numbers?'
    if len(群) == 2 and (not 值們) and (not 剩) and re.search('(?i)\\b(?:overall|all|combined|altogether)\\b', 問) and re.search('(?i)\\b(?:other|another)\\b', 題) and (問的數 in ([], [群[0][0] + 群[1][0]])):
        (甲, 甲均), (乙, 乙均) = 群
        return f'The average of {甲} numbers is {甲均}. The average of another {乙} numbers is {乙均}. What is the average of all {甲 + 乙} numbers?'
    單 = ' '.join(剩) or next((x for x in 前們 if '◯' in x), '')
    if len(群) == 1 and (not 值們) and (len(剩) == 1):
        幾, 均 = 群[0]
        if re.search(f'(?i)\\b{_均}\\b', 單):
            return ''
        數們 = [x for x in _數們(單) if x.lower() != 'one']
        if len(數們) != 1 or not re.fullmatch(_值, 數們[0]) or any((_第[w] != 幾 + 1 for w in re.findall('[a-z]+', 單.lower()) if w in _第)):
            return ''
        走, 來 = (bool(_走.search(單)), bool(_來.search(單)))
        v = 數們[0].lstrip('$')
        if 走 and (not 來) and re.search('(?i)\\b(?:remaining|other|rest|new|now)\\b', 問) and (問的數 in ([], [幾 - 1])):
            return f'The average of {幾} numbers is {均}. One of the numbers is {v}. What is the average of the other {幾 - 1} numbers?'
        if 來 and (not 走) and (re.search('(?i)\\b(?:new|all|now|overall)\\b', 問) or any((_第.get(w) == 幾 + 1 for w in re.findall('[a-z]+', 單.lower())))) and (問的數 in ([], [幾 + 1])):
            return f'The average of {幾} numbers is {均}. Another number is {v}. What is the average of the {幾 + 1} numbers?'
    return ''
