# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 價錢說法 as 價
import 題文正規
_錢, _成 = (價.錢, 價.成)
_不碰 = re.compile("(?i)\\b(?:if|unless|except|every|per (?:day|week|month|year)|each (?:day|week|month|year)|at least|at most|about|nearly|almost|roughly|tip|shipping|interest|twice|half as|not|never|members?|only)\\b|n't\\b")
_後來 = re.compile(f'(?i)(?P<成>{_成}) of (?:the|its) (?:increased|decreased|reduced|new|higher|lower|raised|marked-down|resulting|current) (?:price|value|cost)\\b')
_貴了 = re.compile(f'(?i)\\bbecomes? (?P<成>{_成}) (?P<向>more expensive|pricier|cheaper|less expensive)\\b')

def _元(x) -> str:
    return re.sub('[^0-9.]', '', str(x))

def _寫(x) -> str:
    return f'{float(F(str(x))):.6f}'.rstrip('0').rstrip('.')

def _答(問一題, 題: str):
    if len(題) < 4:
        return None
    r = 問一題(題)
    try:
        v = F(str(r['答'])) if r['判'] == '答' else None
    except (ValueError, TypeError):
        return None
    return v if v is not None and v > 0 and ((v * 100).denominator == 1) else None

def _句們(題: str) -> list:
    from 比例的說法 import _寫成數字
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題)
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    return [re.sub('(?<![\\w.])(1|2|3)[- ](third|quarter|fourth|fifth|tenth)(s?)\\b', lambda m: f"{['one', 'two', 'three'][int(m[1]) - 1]}-{m[2]}{m[3]}", x) for x in 句們]

def _數們(文: str) -> list:
    return re.findall('\\d+(?:\\.\\d+)?', 文)

def _變過(前們: list):
    import 量的說法 as 量
    身 = [re.sub('^A pair of ', 'A ', _貴了.sub(lambda m: f"{('rises' if m['向'][0] in 'mp' else 'falls')} by {m['成']}", _後來.sub(lambda m: m['成'], x))) for x in 前們]
    身 = [re.sub(f'(?i)\\b(?:(?:it|the [a-z]+) )?(?:is |was )?(?:then |later )?(?:sold|sells|offered) (?:for|at) (\\d+)% of (?:its|the) (?:new|increased|raised|higher|current) price', lambda m: f'the price drops by {100 - int(m[1])}%', x) for x in 身]
    身 = [re.sub('\\boriginally costs\\b', 'costs', re.sub('(?<=\\d),? and its price (?=[a-z]+s\\b)', '. Its price ', x)) for x in 身]
    身 = [y for x in 身 for y in 題文正規.切句(x)]
    身[0] = re.sub('^A (\\$\\d+(?:\\.\\d+)?) ([a-z]+) ((?:rises|falls) )', 'The price of a \\2 is \\1 and \\3', 身[0])
    if (m := re.match(f'^The price of an? ({_錢}) ([a-z]+) (.+)$', 身[0])):
        身[0] = f'The price of a {m[2]} is {m[1]} and {m[3]}'
    本 = 量._讀本來(身[0])
    if not 本 or 本[3] != 'dollars':
        return None
    _, 名們, 值, 單, 段們 = 本
    for s in 身[1:]:
        if (們 := 量._各段(s, 單, [*名們, 'price', 'cost'])) is None:
            return None
        段們 = 段們 + 們
    return (值, [(a, b) for a, b, _ in 段們]) if 段們 else None

def _現價(值: str, 段們: list, 問一題):
    return _答(問一題, ' '.join([f'The price was {_元(值)} dollars.'] + [f"{('Then the' if i else 'The')} price {('increased' if a == '升' else 'decreased')} by {b}." for i, (a, b) in enumerate(段們)] + ['What is the price now?']))
_問佔原 = re.compile('(?i)^what (?:percent|percentage) of (?:the|its) (?:original|initial|old|starting) (?:price|cost|value) is (?:the|its) (?:new|final|current|resulting|sale) (?:price|cost|value)\\?$')
_問變幾成 = re.compile('(?i)^(?:what (?:is|was) the (?:overall |total |net )?(?:percent|percentage) (?P<甲>increase|decrease|change)|by what (?:percent|percentage) (?:did|has) (?:the|its) (?:price|cost|value) (?P<乙>increase|decrease|change|rise|fall|drop)d?)\\b[^?]*\\?$')

def _比原來(前們: list, 問: str, 問一題) -> tuple:
    q = _問變幾成.match(問)
    if not (_問佔原.match(問) or q) or not (讀 := _變過(前們)) or len(_數們(' '.join(前們))) > 1 + len(讀[1]) + sum(('/' in b for _, b in 讀[1])) or (not (現 := _現價(*讀, 問一題))):
        return ()
    原 = F(_元(讀[0]))
    if not q:
        return (現, 原)
    字 = (q['甲'] or q['乙']).lower()
    if 現 == 原 or (字 != 'change' and (字 in ('increase', 'rise')) != (現 > 原)):
        return ()
    return (abs(現 - 原), 原)
_問差多少 = re.compile('(?i)^how much (?P<字>more|less|cheaper) (?:does|is|will) (?:it|the [a-z]+)(?: cost)?(?: now| than before)?\\?$|^by how much (?:did|does) (?:the|its) (?:price|cost|value) (?P<字二>increase|decrease|rise|fall|drop|go up|go down)\\?$')
_問變完 = re.compile('(?i)^(?:what (?:is|was) (?:the|its) (?:[a-z]+ )?(?:price|cost|value) (?:after|following) (?:both|the|these|all)(?: the)?(?: two| 2)? changes\\?|(?:what|how much) (?:is|does) (?:the|its|it)(?: (?:final|new|sale|current|selling) price| [a-z]+)?(?: cost)?(?: now| after (?:both|the|these)(?: 2| two)? changes)?\\?)$')

def _變了再問(前們: list, 問: str, 問一題=None) -> str:
    差, 完 = (_問差多少.match(問), _問變完.match(問))
    if not (差 or 完) or not (讀 := _變過(前們)) or len(_數們(' '.join(前們))) > 1 + len(讀[1]):
        return ''
    身 = ' '.join([f'The price was {_元(讀[0])} dollars.'] + [f"{('Then the' if i else 'The')} price {('increased' if a == '升' else 'decreased')} by {b}." for i, (a, b) in enumerate(讀[1])])
    if 完:
        return f'{身} What is the price now?' if len(讀[1]) > 1 or _貴了.search(' '.join(前們)) else ''
    升 = (差['字'] or 差['字二']).lower() in ('more', 'increase', 'rise', 'go up')
    return f"{身} By how much did the price {('rise' if 升 else 'drop')}?" if len(讀[1]) == 1 and (讀[1][0][0] == '升') == 升 else ''
_標 = re.compile(f'(?i)\\b(?:marks?|marked|prices?|priced|tags?|tagged|lists?|listed) (?:it|them|the [a-z]+) (?:at|for) (?P<標>{_錢})')
_進 = re.compile(f'(?i)\\b(?:buys?|bought|purchase[sd]?|gets?|got) (?:an?|the) (?P<物>[a-z]+(?: [a-z]+)?) (?:for|at) (?P<進>{_錢})|\\b(?:buys?|bought|purchase[sd]?) (?:an?) (?P<進二>{_錢}) [a-z]+|\\bpaid (?P<進三>{_錢}) for (?:an?|the) [a-z]+')
_賣 = re.compile(f'(?i)\\b(?:sells?|sold|resells?|resold|re-sold) (?:it |the [a-z]+ )?(?:again )?(?:for|at) (?P<賣>{_錢})')
_問賺元 = re.compile('(?i)^(?!.*\\bpercent)(?:how much|what|how many dollars)\\b[^?%]*\\b(?P<字>profit|gain|earn|loss|lose|make)\\b[^?%]*\\?$')
_問賺成 = re.compile('(?i)^(?:what|by what|' + 價.命令 + '|express)\\b[^?]*\\b(?:(?P<字>profit|gain|loss)\\b[^?]*\\b(?:percent|percentage)|(?:percent|percentage) (?:of (?:the|its) (?:cost|purchase)(?: price)? (?:is|was) (?:the|his|her|its|their) )?(?P<字二>profit|gain|loss))\\b[^?]*[?.]$')

def _賺(前們: list, 問: str, 問一題):
    描 = ' '.join(前們)
    成問 = _問賺成.match(問)
    if not (成問 or _問賺元.match(問)) or (成問 and re.search('(?i)\\bof the (?:selling|sale|marked) price\\b', 問)) or (not (進 := (_進.search(描) or re.search(f'(?i)\\b(?:bought|purchased) for (?P<進>{_錢})', 描)))):
        return ''
    進元 = _元(進['進'] or 進.groupdict().get('進二') or 進.groupdict().get('進三') or '')
    if (賣 := _賣.search(描)):
        if len(_數們(描)) != 2 or re.match('(?i) (?:more|less|over|above|below)\\b', 描[賣.end('賣'):]):
            return ''
        賣元 = _元(賣['賣'])
    else:
        成 = re.findall(_成, 描)
        if not (標 := _標.search(描)) or len(成) != 1 or len(_數們(描)) not in (2, 3) or (len(re.findall(_錢, 描)) != 2):
            return ''
        後 = 描[標.end():]
        if 成[0] not in 後 or 價.往(後.replace(成[0], ' ')) != '跌' or re.search(f'(?i)\\b(?:to|at|for) {re.escape(成[0])} of\\b', 後):
            return ''
        賣元 = _現價(標['標'], [('降', 價.寫成(價.值(成[0])))], 問一題)
        if 賣元 is None:
            return ''
        賣元 = _寫(賣元)
    if not 進元 or F(賣元) == F(進元):
        return ''
    虧 = (成問 and (成問['字'] or 成問['字二']) or (_問賺元.match(問) or {'字': ''})['字']).lower() in ('loss', 'lose')
    if 虧 != (F(賣元) < F(進元)):
        return ''
    大, 小 = (進元, 賣元) if 虧 else (賣元, 進元)
    return (F(大) - F(小), F(進元)) if 成問 else f'Tom has {大} dollars. Tom spends {小} dollars. How many dollars does Tom have left?'
_批買 = re.compile(f'^(?:A|The) (?:[a-z]+ )?[a-z]+ (?:buys?|bought) (?P<幾>\\d+) (?P<物>[a-z]+s) for (?P<共>{_錢})(?: in total| altogether)? and (?:re)?(?:sells?|sold) (?:each (?:one|[a-z]+)|them) (?:for|at) (?P<一>{_錢})(?P<各> each| apiece)?\\.$')

def _批賺(前們: list, 問: str, 問一題):
    if len(前們) != 1 or not (m := _批買.match(前們[0])) or ('them' in m[0] and (not m['各'])) or (not (_問賺元.match(問) or _問賺成.match(問))):
        return ''
    賣 = _答(問一題, _買(((m['幾'], _元(m['一'])),)))
    return _賺([f"A shop buys a watch for {_元(m['共'])} dollars and sells it for {_寫(賣)} dollars."], 問, 問一題) if 賣 else ''
_又買 = re.compile(f'^(?P<誰>[A-Z][a-z]+|He|She|They) (?:buys?|bought|purchases?|purchased) (?P<幾>\\d+|an?|one) (?:of )?(?:the |these |those |such )?(?P<物>[a-z]+)(?: at (?:the|this) (?:sale|new|reduced|discounted) price)? and (?P<餘>.+)\\.$')
_問花 = re.compile('(?i)^(?:how (?:much|many dollars)|what)\\b[^?]*\\b(?:pay|spend|cost|total|altogether|bill)\\b[^?]*\\?$')

def _折完再買(前們: list, 問: str, 問一題) -> str:
    import 找錢說法
    import 詞形
    if len(前們) != 2 or not _問花.match(問) or re.search('(?i)\\b(?:save|less|more|change|left)\\b', 問) or (not (m := _又買.match(前們[1]))) or (not (讀 := 價.讀一句(前們[0]))) or (not 讀[0]) or (not 讀[1]) or (len(_數們(前們[0])) != 2):
        return ''
    if 詞形.幹(m['物']) != 詞形.幹(讀[0].split()[-1]) or not (餘 := 找錢說法._列(m['餘'])) or len(餘) > 3 or 價.講的不是這個(前們, 問):
        return ''
    幾 = '1' if not m['幾'].isdigit() else m['幾']
    現 = _答(問一題, f'The hat costs {_元(讀[1])} dollars. {讀[2]} How much does the hat cost now?')
    return _買(((幾, _寫(現)), *餘)) if 現 else ''

def _買(樣們) -> str:
    import 找錢說法
    段 = [f'{n} {名}s for {錢} dollars each' if int(n) > 1 else f'a {名} for {錢} dollars' for (n, 錢), 名 in zip(樣們, 找錢說法._安全名)]
    串 = 段[0] if len(段) == 1 else ', '.join(段[:-1]) + (' and ' if len(段) == 2 else ', and ') + 段[-1]
    return f'Tom buys {串}. How much does Tom spend?'
_幾個折 = re.compile(f'^(?:[A-Z][a-z]+|(?:A|The) [a-z]+|He|She) (?:pays?|paid|spends?|spent) (?P<共>{_錢}) (?:for|on) (?P<幾>\\d+) (?:identical |equal |matching |such )?(?P<物>[a-z]+s) after (?:an? )?(?P<成>{_成}) (?:discount|markdown|reduction)(?: (?:on|off|from) (?:each|every|the|its)(?: [a-z]+){{0,3}})?\\.$')

def _幾個原價(前們: list, 問: str, 問一題) -> str:
    if len(前們) != 1 or not (m := _幾個折.match(前們[0])) or (not re.match(f'(?i)^(?:what|how much) (?:was|is|did)\\b[^?]*\\b(?:{價.哪個}|before)\\b[^?]*\\b(?:one|1|each|a single|a|per)\\b[^?]*\\?$', 問)):
        return ''
    一 = _答(問一題, f"Tom pays {_元(m['共'])} dollars for {m['幾']} books. How much does each book cost?")
    return f"The price of a coat drops by {價.寫成(價.值(m['成']))}. The coat costs {_寫(一)} dollars now. What was the original price?" if 一 else ''
_買剩的 = re.compile(f'^(?:[A-Z][a-z]+|(?:A|The) [a-z]+|He|She) (?:pays?|paid|spends?|spent) (?P<共>{_錢}) (?:for|on) (?P<甲>\\d+) (?P<物>[a-z]+s) (?:at|for) (?P<甲價>{_錢}) (?:each|apiece) and (?:some|several|a few|a number of) (?P<乙>[a-z]+s) (?:at|for) (?P<乙價>{_錢}) (?:each|apiece)\\.$')

def _買幾個(前們: list, 問: str, 問一題) -> str:
    if len(前們) != 1 or not (m := _買剩的.match(前們[0])) or (not re.match(f"(?i)^how many {m['乙']} (?:does|did|do) [a-z]+ (?:buy|get|purchase)\\?$", 問)):
        return ''
    花 = _答(問一題, f"Tom buys {m['甲']} books for {_元(m['甲價'])} dollars each. How much does Tom spend?")
    餘 = _答(問一題, f"Tom has {_元(m['共'])} dollars. Tom spends {_寫(花)} dollars. How many dollars does Tom have left?") if 花 else None
    return f"Tom spends {_寫(餘)} dollars on pens. Each pen costs {_元(m['乙價'])} dollars. How many pens does Tom buy?" if 餘 and (餘 / F(_元(m['乙價']))).denominator == 1 else ''
_一輛錢 = re.compile(f'(?i)(?:,? at (?P<甲>{_錢}) (?:per|a|each|for each) (?P<物>[a-z]+)|\\b(?:renting|hiring|buying|booking|reserving) (?:an?|each|one) (?P<物二>[a-z]+) costs (?P<乙>{_錢})|\\b(?:each|every|one|an?) (?P<物三>[a-z]+) (?:costs|rents for|is rented for) (?P<丙>{_錢})(?: to (?:rent|hire|buy|book))?|\\b(?P<物四>[a-z]+s) (?:cost|rent for) (?P<丁>{_錢}) (?:each|apiece)(?: to (?:rent|hire|buy|book))?)')

def _要幾輛(前們: list, 問: str, 問一題) -> str:
    import 詞形
    描 = ' '.join(前們)
    if not re.match(f'(?i)^(?:what|how much|{價.命令})\\b[^?]*\\b(?:cost|pay|spend)\\b[^?]*[?.]$', 問) or len((們 := [*_一輛錢.finditer(描)])) != 1 or len(_數們(描)) != 3:
        return ''
    m = 們[0]
    物, 錢 = (m['物'] or m['物二'] or m['物三'] or 詞形.幹(m['物四'].lower()), m['甲'] or m['乙'] or m['丙'] or m['丁'])
    整 = [s for s in 前們 if not re.search('\\$|dollar', s)]
    帶 = next((s for s in 前們 if m[0] in s), '')
    複 = 詞形.複(物) if hasattr(詞形, '複') else 物 + ('es' if 物.endswith(('s', 'x', 'ch', 'sh')) else 's')
    if len(_數們(' '.join(整))) != 2 or not re.search(f'\\b{物}|\\b{複}', ' '.join(整)) or re.search('\\d', 帶.replace(m[0], '')):
        return ''
    if (x := re.match(f'^(?:A|The) ([a-z]+) has (\\d+) ([a-z]+) and {複} for (\\d+) \\3 each\\.$', ' '.join(整))):
        整 = [f'There are {x[2]} {x[3]}. Each {物} can hold {x[4]} {x[3]}.']
    幾 = _答(問一題, ' '.join([*整, f'How many {複} are needed?']))
    return _買(((str(幾), _元(錢)),)) if 幾 and 幾.denominator == 1 and (幾 > 1) else ''
_每單位 = re.compile(f'(?i)(?P<錢>{_錢}) (?:per|an?|for (?:each|every|an?|one)|each|every) (?P<單>(?:square |cubic )?[a-z]+)\\b')
_單位複 = {'foot': 'feet', 'inch': 'inches'}

def _論單位賣(前們: list, 問: str, 問一題) -> str:
    描 = ' '.join(前們)
    if len((每 := [*_每單位.finditer(描)])) != 1 or len((成 := re.findall(_成, 描))) != 1 or len(_數們(描)) != 3 or _數們(問) or (not re.match('(?i)^(?:what|how (?:much|many dollars))\\b[^?]*\\b(?:(?:final|total|sale|discounted) (?:price|cost|bill)|costs?|pay|spend)\\b[^?]*\\?$', 問)) or re.search('(?i)\\b(?:per|each|every|one|1|new price|original|before|save[ds]?|less|more|discount)\\b', re.sub('(?i)\\bafter the discount\\b', '', 問)):
        return ''
    單 = 每[0]['單'].lower()
    頭, _, 尾 = 單.rpartition(' ')
    複 = f"{頭} {_單位複.get(尾, 尾 + 's')}".strip()
    if len((幾 := re.findall(f'(?i)(?<![\\d.$])(\\d+)[ -](?:{re.escape(複)}|{re.escape(單)})\\b', 描))) != 1 or re.search(f'(?i)\\ban? {re.escape(單)}\\b', 問) or re.search('(?i)\\b(?:half|third|quarter|only|part) of\\b', 描):
        return ''
    if re.search(re.escape(成[0]) + '(?i: of (?:the|its|his|her|their|this) (?!(?:[a-z]+ )?(?:price|cost|bill|total|fee|rate)))', 描):
        return ''
    段 = next((x for x in re.split('[.;]|, ', 描) if 成[0] in x))
    if (往 := 價.往(段.replace(成[0], ' '))) not in ('漲', '跌') or not (一 := _現價(每[0]['錢'], [('升' if 往 == '漲' else '降', 價.寫成(價.值(成[0])))], 問一題)):
        return ''
    return _買(((幾[0], _寫(一)),))
_省幾成 = re.compile(f'(?i)^(?:(?:a|an|the) (?P<錢>{_錢}) (?:discount|markdown|reduction|price cut|saving) (?:equals|is|was|represents|is equal to) (?P<成>{_成}) of|(?:a|the) (?:discount|markdown|reduction) of (?P<錢二>{_錢}) (?:equals|is|was|represents|is equal to) (?P<成二>{_成}) of) the (?:original|regular|list|full|old) price\\.$')

def _省的反推(前們: list, 問: str, 問一題=None) -> str:
    if len(前們) != 1 or not (m := _省幾成.match(前們[0])) or (not re.match('(?i)^(?:what|how much) (?:is|was) the (?:original|regular|list|full|old|sale|new|final) price\\?$', 問)):
        return ''
    if re.search('(?i)\\b(?:sale|new|final)\\b', 問):
        原 = _答(問一題, f"{m['成'] or m['成二']} of a number is {_元(m['錢'] or m['錢二'])}. What is the number?")
        return f"Tom has {_寫(原)} dollars. Tom spends {_元(m['錢'] or m['錢二'])} dollars. How many dollars does Tom have left?" if 原 else ''
    return f"{m['成'] or m['成二']} of a number is {_元(m['錢'] or m['錢二'])}. What is the number?"
_問動幾成 = re.compile('(?i)^what (?:percent|percentage) of (?:the|his|her|their|its|all the|all) (?P<物>[a-z]+(?: (?!is |are |was |were |did |does |do |has |have |had )[a-z]+)?)(?: that [a-z ]+)? (?:(?:is|are|was|were|did|does|do|has|have|had) (?:[^?]*? )?(?:been )?)?(?P<怎>[a-z]+)(?: (?:in|after|on|at) [a-z ]+)?\\?$')

def _動了幾成(前們: list, 問: str, 問一題):
    import 文法部件
    import 詞形
    描 = ' '.join(前們)
    數 = _數們(描)
    if len(前們) > 2 or len(數) != 2 or '.' in ''.join(數) or (not (q := _問動幾成.match(問))) or re.search('(?i)\\b(?:remaining|rest|more|gets?|buys?|bought|finds?|adds?)\\b', 描 + 問) or (not re.search(f"(?i)\\b(?:has|have|had|with|are|were|holds?|contains?) {數[0]} (?:[a-z]+ )*{re.escape(q['物'].split()[-1])}\\b", 描)):
        return ''
    if len((掉 := [w for w in re.findall('[a-z]+', 描.lower()) if (原 := 詞形.動詞原形(w)) and 文法部件.動向(原) == '失'])) != 1:
        return ''
    全, 掉數 = (F(數[0]), F(數[1]))
    if not 0 < 掉數 <= 全:
        return ''
    怎 = q['怎'].lower()
    if 怎 in ('remain', 'remains', 'remained', 'left', 'unsold', 'unused'):
        餘 = _答(問一題, f'Tom has {數[0]} pens. Tom gives away {數[1]} pens. How many pens does Tom have left?')
        return (餘, 全) if 餘 else ''
    return (掉數, 全) if 詞形.動詞原形(怎) == 詞形.動詞原形(掉[0]) else ''
_問佔 = re.compile('(?i)^what (?:percent|percentage)(?: of (?:the |all |all the |all of the )?(?P<物>[a-z]+(?: [a-z]+)?))? (?P<述>(?P<動>[a-z]+)\\b[^?]*)\\?$')
_全部 = re.compile('(?i)^(?:there (?:are|were) (?P<甲>\\d+) (?P<物>[a-z]+(?: [a-z]+)?)(?: in [a-z ]+| on [a-z ]+| at [a-z ]+)?|in an? (?:group|class|team|crowd|school|survey) of (?P<乙>\\d+) (?P<物二>[a-z]+), (?P<後>.+)|(?:a|the) [a-z]+ (?:has|had) (?P<丙>\\d+) (?P<物三>[a-z]+))\\.$')
_幾中 = re.compile('(?i)^[^.?]*?\\b(?P<部>\\d+) (?P<物>[a-z]+)(?: [a-z]+){0,3} out of (?P<全>\\d+)(?: \\2)?(?: [a-z]+)?\\.$')

def _佔幾成(前們: list, 問: str, 問一題):
    import 詞形
    q = _問佔.match(問)
    if not q or (q['動'].lower() not in ('are', 'is', 'were', 'was') and (not 詞形.查動詞(q['動'].lower()))):
        return ''
    if len(前們) == 1 and (m := _幾中.match(前們[0])) and (len(_數們(前們[0])) == 2) and (0 < int(m['部']) <= int(m['全'])) and (not re.search('(?i)\\b(?:wrong|incorrect|incorrectly|not|missed|left|remaining|other|rest)\\b', 問 + 前們[0])):
        return (F(m['部']), F(m['全']))
    if len(前們) == 1 and (n := re.match('(?i)^(\\d+)(?: out)? of (?:the )?(\\d+) ([a-z]+s|children|people) ([^,]+)\\.$', 前們[0])):
        前們 = [f'There are {n[2]} {n[3]}.', f'{n[1]} of the {n[3]} {n[4]}.']
    if len(前們) < 2 and ',' not in 前們[0] or not (m := _全部.match(前們[0])) or re.search('(?i)\\b(?:more|joins?|joined|leaves?|left|added|adds|then|after|new)\\b', ' '.join(前們[1:]) + 問):
        return ''
    全 = m['甲'] or m['乙'] or m['丙']
    物 = m['物'] or m['物二'] or m['物三']
    if q['物'] and q['物'].lower() != 物.lower():
        return ''
    首 = f'There are {全} {物}.'
    身 = [首, *([m['後'][:1].upper() + m['後'][1:] + '.'] if m['後'] else []), *前們[1:]]
    if len(前們) == 2 and (n := re.match('(?i)^(?:only )?(\\d+)(?: of (?:them|the [a-z]+))? (?!%)([a-z]+(?: [a-z]+){0,5})(?:,)? and (?:the (?:rest|others)|everyone else) ([a-z]+(?: [a-z]+){0,5})\\.$', 前們[1])):
        述 = [{w for w in re.findall('[a-z\\d]+', x.lower()) if w not in ('are', 'is', 'were', 'was', 'the', 'in', 'a', 'an', 'to', 'at', 'on', 'by', 'work', 'go', 'do')} for x in (q['述'], n[2], n[3])]
        if 述[0] and (述[0] == 述[1]) != (述[0] == 述[2]):
            return (F(n[1]) if 述[0] == 述[1] else F(全) - F(n[1]), F(全)) if 0 < int(n[1]) < int(全) else ()
    部 = _答(問一題, ' '.join([*身, f"How many {物} {q['述']}?"]))
    return (部, F(全)) if 部 and 部 < int(全) else ()
_剩的人 = re.compile('(?i)^in an? (?:group|class|crowd|club|school|choir) of (?P<甲>[a-z]+) and (?P<乙>[a-z]+), (?P<成>\\d+(?:\\.\\d+)?)(?:%| percent) are (?P<丙>[a-z]+)\\.$')

def _兩種人(前們: list, 問: str, 問一題=None) -> str:
    if len(前們) != 2 or not (m := _剩的人.match(前們[0])) or (not (n := re.match(f"(?i)^(?:the [a-z]+|it|there) (?:includes|has|are|contains) (\\d+) ({m['甲']}|{m['乙']})(?: in (?:it|the [a-z]+))?\\.$", 前們[1]))) or (not re.match('(?i)^how many (?:people|members|persons|[a-z]+) (?:are|were) (?:there )?(?:in (?:the [a-z]+|it))?(?: in total| altogether)?\\?$', 問)) or re.search(f"(?i)\\b(?:{m['甲']}|{m['乙']})\\b", 問) or (m['丙'] not in (m['甲'], m['乙'])):
        return ''
    成 = F(m['成']) if n[2] == m['丙'] else 100 - F(m['成'])
    return f'{_寫(成)}% of the marbles are red. There are {n[1]} red marbles. How many marbles are there?' if 0 < 成 < 100 else ''
_列價 = re.compile(f'^(?:[A-Z][a-z]+|(?:A|The) [a-z]+|He|She) (?:buys?|bought|purchases?|purchased|orders?|ordered) (?P<列>\\d+ {_錢} [a-z]+(?:(?:, | and |, and )\\d+ {_錢} [a-z]+)*)\\.$')
_各買 = re.compile(f'^(?:A|The) (?:[a-z]+ )?[a-z]+ sells (?P<甲>[a-z]+) (?:for|at) (?P<甲價>{_錢}) (?:each|apiece) and (?P<乙>[a-z]+) (?:for|at) (?P<乙價>{_錢}) (?:each|apiece)\\.$')

def _幾種東西(前們: list, 問: str, 問一題) -> str:
    if len(前們) == 1 and (m := _列價.match(前們[0])) and _問花.match(問) and (not re.search('(?i)\\b(?:more|less|change|left|save)\\b', 問)):
        return _買(tuple(((a, _元(b)) for a, b in re.findall(f'(\\d+) ({_錢}) [a-z]+', m['列']))))
    if len(前們) == 2 and (m := _各買.match(前們[0])) and (n := re.match(f"^(?:[A-Z][a-z]+|He|She) (?:buys?|bought|purchases?|purchased) (\\d+) {m['甲']} and (\\d+) {m['乙']}\\.$", 前們[1])) and (q := re.match(f"(?i)^how much more (?:does|did) [a-z]+ (?:spend|pay) (?:on|for) (?:the )?({m['甲']}|{m['乙']}) than (?:on |for )?(?:the )?({m['甲']}|{m['乙']})\\?$", 問)) and (q[1] != q[2]):
        花 = {名: _答(問一題, _買(((幾, _元(錢)),))) for 名, 幾, 錢 in ((m['甲'], n[1], m['甲價']), (m['乙'], n[2], m['乙價']))}
        大, 小 = (花[q[1]], 花[q[2]])
        return f'Tom has {_寫(大)} dollars. Tom spends {_寫(小)} dollars. How many dollars does Tom have left?' if 大 and 小 and (大 > 小) else ''
    return ''
_加稅 = re.compile(f'^(?:A|The|An) (?P<物>[a-z]+(?: [a-z]+)?) (?:costs?|is|was) (?P<錢>{_錢}) before (?:an? )?(?P<成>\\d+(?:\\.\\d+)?)% (?P<名>[a-z]+(?: tax)?) is added\\.$')
_是幾成 = re.compile(f'^The (?:sale|new|current|reduced|discounted) price of an? (?P<物>[a-z]+(?: [a-z]+)?) is (?P<錢>{_錢}),? which is (?P<成>{_成}) of (?:its|the) (?:{價.哪個}) price\\.$')
_一樣價 = re.compile(f'(?i)^(?:and )?(?:the|an?|his|her|their) (?P<物>[a-z]+(?: (?!cost|is|was)[a-z]+){{0,3}}) (?:costs?|is|was|are|were) (?:priced at )?(?P<錢>{_錢})$')
_問全付 = re.compile('(?i)^(?:how (?:much|many dollars) (?:money )?(?:does|do|did|will|would|must|should) (?:the |a )?[a-z]+(?: have to| need to)? (?:pay|spend|cost)(?: for (?:everything|them all|all of them|all (?:of )?(?:the|these) (?:items|things)|the (?:meal|items|groceries)))?(?: in total| altogether| in all| total)?|what (?:is|was) (?:the|his|her|their) total (?:cost|price|bill)(?: of (?:everything|the (?:meal|items|groceries)))?|how (?:much|many dollars) (?:do|did|is|are|does|would|will) (?:all (?:\\d|two|three|four|five)(?: of them| items)?|they|everything|the items|it)(?: all)? (?:cost|come to)?(?: in total| altogether| in all| together)?)\\?$')

def _各一樣(前們: list, 問: str, 問一題=None) -> str:
    if not _問全付.match(問) or not re.search('(?i)\\b(?:total|altogether|in all|everything|together|all)\\b', 問):
        return ''
    段們 = [y.strip() for x in 前們 for y in re.split(',? and |, ', x.rstrip('.'))]
    們 = [_一樣價.match(y) for y in 段們]
    if not 2 <= len(們) <= 5 or not all(們) or len({m['物'].lower() for m in 們}) != len(們) or any((re.search('(?i)\\b(?:tip|tax|fee|discount|coupon|change|bill|budget|total|price|cost)\\b', m['物']) for m in 們)):
        return ''
    return _買(tuple((('1', _元(m['錢'])) for m in 們)))
_賣掉 = re.compile(f'^(?P<誰>[A-Z][a-z]+|(?:A|The) [a-z]+) (?:has|had) (?P<有>{_錢})\\. (?:He|She|They|(?P=誰)) (?:sells|sold) (?P<賣>an? .+)\\.$')

def _賣了(前們: list, 問: str, 問一題) -> str:
    if not (m := _賣掉.match(' '.join(前們))) or (not 價.問剩錢.match(問) and (not re.match('(?i)^how (?:much money|many dollars) (?:does|did) [a-z]+ have (?:now|in total|altogether)\\?$', 問))):
        return ''
    if not (讀 := 價.讀一句(m['賣'][0].upper() + m['賣'][1:] + '.')) or not 讀[0] or (not 讀[1]) or (len(_數們(m[0])) != 3):
        return ''
    得 = _答(問一題, f'The hat costs {_元(讀[1])} dollars. {讀[2]} How much does the hat cost now?')
    return f"Tom has {_元(m['有'])} dollars. Tom gets {_寫(得)} dollars. How many dollars does Tom have now?" if 得 else ''

def _一步的(前們: list, 問: str, 問一題=None) -> str:
    if len(前們) == 1 and (m := _加稅.match(前們[0])) and re.match('(?i)^(?:what|how much)\\b[^?]*\\b(?:full|total|final|after|including|with|altogether)\\b[^?]*\\?$', 問) and (not re.search('(?i)\\bhow much (?:is|was) the tax\\b', 問)):
        return f"A book costs {_元(m['錢'])} dollars. A tax of {m['成']}% is added. How much is the total?"
    if len(前們) == 1 and (m := _是幾成.match(前們[0])) and re.match(f'(?i)^(?:what|how much) (?:is|was) (?:its|the) (?:{價.哪個}) price\\?$', 問) and (0 < (剩 := (1 - 價.值(m['成']))) < 1):
        return f"The price of a coat drops by {價.寫成(剩)}. The coat costs {_元(m['錢'])} dollars now. What was the original price?"
    if not 前們 and (m := re.match(f'(?i)^at ({_錢}) (?:apiece|each), (?:what is the (?:total )?cost of|how much (?:do|would|will)) (\\d+) [a-z]+(?: cost)?\\?$', 問)):
        return f'A pen costs {_元(m[1])} dollars. How much do {m[2]} pens cost?'
    return ''
_開多久 = re.compile('(?i)^(?P<誰>(?:A|An|The) [a-z]+|[A-Z][a-z]+) (?:travels?|drives?|rides?|cycles?|walks?|covers?|goes)(?: along)? (?:the|this) (?:(?:real|actual|whole|entire) )*(?:road|route|trail|distance|path|way) at (?P<速>.+)\\.$')

def _圖上開多久(題: str, 問一題) -> str:
    import 換算說法
    *前們, 問 = 題文正規.切句(題) or ['']
    if len(前們) < 2 or not (m := _開多久.match(前們[-1])) or (not re.match('(?i)^how (?:long|many (?:minutes|hours)) (?:does|will|would|did) (?:the trip|the journey|it|the drive|the ride|the [a-z]+|he|she) take\\b[^?]*\\?$', 問)):
        return ''
    小 = 換算說法.比例尺(' '.join([*前們[:-1], 'What is the actual length of the road?']))
    單 = re.search('How many ([a-z]+) long is the road\\?$', 小) if 小 else None
    if not 單 or not (長 := _答(問一題, 小)):
        return ''
    return f"A car travels {_寫(長)} {單[1]} at {m['速']}. {問}"

def _準備(題: str) -> tuple:
    題 = re.sub('(?i),? and (?:is |was )?not (?:put back|replaced|returned)\\b', '', 題)
    if not re.search('(?i)\\b(?:percent|percentage|profit|gain|loss|lose|cost|costs|pay|pays|paid|spend|price|discount)\\b|\\$|%', 題) or _不碰.search(題):
        return ()
    句們 = _句們(題)
    if not 1 <= len(句們) <= 5:
        return ()
    問 = 句們[-1]
    if 問.endswith('.') and (m := re.match(f'(?i)^{價.命令} (.+)\\.$', 問)):
        問 = f'What is {m[1]}?'
    return (句們[:-1], 問)

def _問一個人(前們: list, 問: str) -> bool:
    import 螺旋語 as 語
    from 接基本行 import 基本行
    行 = list(基本行(問))
    人 = {d['號']: d['原形'] for d in 語.取欄(行, '詞') if d['型別'] == '人' and d['單複'] == '單'}
    問的 = {人[r['誰']] for r in 語.取欄(行, '角') if r['角色'] == '主' and r['誰'] in 人}
    數們 = 語.取欄(行, '數')
    if any((n['跟'] == d['號'] and n['值'].isdigit() and (int(n['值']) > 1) and (d['型別'] not in ('人', '時間', '錢', '度量')) for d in 語.取欄(行, '詞') for n in 數們)) and any((r['角色'] == '主' and any((n['跟'] == r['誰'] for n in 數們)) for r in 語.取欄(行, '角'))):
        return True
    if not 問的 or not (any((d['哪種'] == '每一個' for d in 語.取欄(行, '用處'))) or any((n['值'] == '1' and any((d['號'] == n['跟'] and d['型別'] == '人' for d in 語.取欄(行, '詞'))) for n in 數們))):
        return False
    return any((d['原形'] in 問的 and any((n['跟'] == d['號'] and n['值'] not in ('1', '') for n in 語.取欄(前行, '數'))) for 前行 in (list(基本行(s)) for s in 前們) for d in 語.取欄(前行, '詞')))

def 先算(題: str, 問一題) -> str:
    if re.search('\\bat \\d', 題) and (換 := _圖上開多久(題, 問一題)):
        return 換
    if not (備 := _準備(題)):
        return ''
    前們, 問 = 備
    if _問一個人(前們, 問):
        return ''
    for 做 in (_省的反推, _論單位賣, _一步的, _各一樣, _賣了, _幾種東西, _兩種人, _變了再問, _批賺, _賺, _折完再買, _幾個原價, _買幾個, _要幾輛):
        if (換 := 做(前們, 問, 問一題)) and isinstance(換, str):
            return 換
    return ''
_含幾成 = re.compile('(?i)^[^.?]*?(?P<部>\\d+(?:\\.\\d+)?) (?P<位>[a-z]+) of (?P<物>[a-z]+) (?:in|out of) (?:an? |the )?(?:total of |whole of )?(?P<全>\\d+(?:\\.\\d+)?) (?P<位二>[a-z]+)(?: of (?:total |the |whole )?[a-z ]+?)?\\.$')
_問含 = re.compile('(?i)^what (?:percent|percentage)(?: of (?:the |this )?(?:[a-z]+ )?(?:mix|mixture|solution|punch|total|drink|blend|alloy))? is (?P<物>[a-z]+)\\?$')
_升到 = re.compile('(?i)\\b(?:from) (?P<起>\\d+(?:\\.\\d+)?)(?:%| percent) to (?P<終>\\d+(?:\\.\\d+)?)(?:%| percent)')
_問相對 = re.compile('(?i)^(?:what|by what)\\b[^?]*\\brelative\\b[^?]*\\?$')
_問現佔 = re.compile('(?i)^what (?:percent|percentage) of the (?:(?:resulting|remaining|new) )?(?P<全>[a-z]+)(?: (?:left|remaining|now))?(?: in the [a-z]+)?(?: now)? (?:are|is)(?: now)? (?P<物>[a-z]+)(?: now)?(?:, rounded [^?]*)?\\?$')

def _含在裡面(前們: list, 問: str, 問一題):
    q, m = (_問含.match(問), _含幾成.match(前們[0]) if len(前們) == 1 else None)
    if not q or not m or q['物'].lower() != m['物'].lower() or (m['位'].lower().rstrip('s') != m['位二'].lower().rstrip('s')) or (not 0 < F(m['部']) < F(m['全'])):
        return ''
    return (F(m['部']), F(m['全']))

def _相對變幾成(前們: list, 問: str, 問一題):
    描 = ' '.join(前們)
    m = _升到.search(描)
    if not m or not _問相對.match(問) or len(_數們(描)) != 2 or (not F(m['起'])) or (F(m['起']) == F(m['終'])):
        return ''
    升 = re.search('(?i)\\b(?:increase|rise|grow|gain)', 問)
    降 = re.search('(?i)\\b(?:decrease|drop|fall|decline|reduction)', 問)
    if 升 and F(m['終']) < F(m['起']) or (降 and F(m['終']) > F(m['起'])):
        return ''
    return (abs(F(m['終']) - F(m['起'])), F(m['起']))

def _進出後佔(前們: list, 問: str, 問一題):
    import 文法部件
    import 詞形
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    if len(前們) < 2 or not (q := _問現佔.match(問)) or (not (m := re.match('(?i)^[^.\\d]*\\b(?:has|had|holds?|contains?|are|with) (?P<甲數>\\d+) (?P<甲>[a-z]+)(?: [a-z]+)? and (?P<乙數>\\d+) (?P<乙>[a-z]+)(?: [a-z]+)?\\.$', 前們[0]))):
        return ''
    現 = {幹(m['甲']): F(m['甲數']), 幹(m['乙']): F(m['乙數'])}
    問物 = 幹(q['物'])
    if len(現) != 2 or 問物 not in 現:
        return ''
    for 段 in [x for 句 in 前們[1:] for x in re.split('(?i),? and (?!not\\b)|, ', 句.rstrip('.'))]:
        n = re.search('(?i)\\b(\\d+|an?|one) (?:of the )?([a-z]+)\\b', 段)
        種 = {k for w in re.findall('[a-z]+', 段.lower()) if (k := 幹(w)) in 現}
        往 = {'join': 1, 'enter': 1, 'leave': -1}.get(next((原 for w in re.findall('[a-z]+', 段.lower()) if (原 := 詞形.動詞原形(w)) in ('join', 'enter', 'leave')), '')) or {'得': 1, '失': -1}.get(next((文法部件.動向(原) for w in re.findall('[a-z]+', 段.lower()) if (原 := 詞形.動詞原形(w)) and 文法部件.動向(原) in ('得', '失')), '')) or (-1 if re.search('(?i)\\btaken (?:out|away)\\b', 段) else 0)
        if not n or len(種) != 1 or (not 往) or (len(_數們(段)) > 1) or re.search('(?i)\\b(?:replaced|put back|returned)\\b', 段):
            return ''
        k = 種.pop()
        現[k] += 往 * (F(n[1]) if n[1].isdigit() else 1)
        if 現[k] < 0:
            return ''
    return (現[問物], sum(現.values())) if sum(現.values()) else ''

def 答幾成(題: str, 問一題) -> tuple:
    if not re.search('(?i)\\bpercent(?:age)?\\b', 題) or not (備 := _準備(題)) or (not 備[0]):
        return (None, '')
    for 做 in (_批賺, _賺, _比原來, _動了幾成, _佔幾成, _含在裡面, _相對變幾成, _進出後佔):
        if (兩 := 做(*備, 問一題)) and isinstance(兩, tuple):
            得 = 兩[0] * 100 / 兩[1]
            return (str(得), f'佔幾成：{_寫(兩[0])} 是 {_寫(兩[1])} 的 {_寫(得)}%') if (得 * 100).denominator == 1 or 做 is _進出後佔 else (None, '')
    return (None, '')
寫 = _寫
答 = _答
買 = _買
數們 = _數們
句們 = _句們
元 = _元
準備 = _準備
if __name__ == '__main__':
    import sys
    import 描述入口
    for x in sys.argv[1:]:
        print(先算(x, 描述入口.解) or '（不換）')
