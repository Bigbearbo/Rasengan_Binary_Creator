# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
from 基本.查 import 字的用處
_不碰 = re.compile('\\b(?:more|fewer|less|than|twice|double|triple|times|half as|ratio|average|later|another (?!\\d)|increas\\w*|decreas\\w*|gr[eo]ws?|raised?|interest|tax|tip|discount|off|per|each|every|added?|joins?|joined|gained|borrow\\w*|hours?|minutes?|days?|weeks?|years?|months?|score[sd]?|chance|probability|at least|at most|now|left|area|sides?|square|perimeter|they make|prices?|drops?|rises?|rose (?=by|\\d)|dimes?|nickels?|penn(?:y|ies)|by (?=\\d+(?:\\.\\d+)?(?: ?%|/| percent)|half\\b|(?:a|1) (?:third|quarter)))\\b', re.I)
_母 = 'half|halves|' + '|'.join(sorted((w for w in 數詞.分母字 if w not in ('half', 'halves', 'second', 'seconds')), key=len, reverse=True))
_成 = re.compile(f'(?P<百>\\d+(?:\\.\\d+)?) ?(?:%|percent\\b)|(?P<分>\\d+/\\d+)(?:ths?|rds?|nds?)?\\b|(?P<小>0?\\.\\d+)(?= (?:of|going|are|is|on)\\b)|(?:(?:(?P<幾>\\d+)[- ]|\\b(?:an?|1)[- ])\\b(?P<母>{_母})|\\b(?P<半>half|halves))\\b(?![- ]grade)', re.I)
_餘 = re.compile('\\b(?:the |all (?:the )?)?(?:rest|others|remainder|remaining(?: ones)?|other (?=\\d))\\b|\\bthe other (?=\\d)', re.I)
_數 = re.compile('(?<![\\w./])\\$?(?P<n>\\d+(?:\\.\\d+)?)(?![\\d/%]|\\.\\d| ?percent)')
_虛 = {'the', 'a', 'an', 'of', 'to', 'in', 'on', 'for', 'and', 'or', 'is', 'are', 'was', 'were', 'be', 'been', 'it', 'its', 'their', 'his', 'her', 'my', 'our', 'with', 'have', 'has', 'had', 'by', 'at', 'from', 'do', 'does', 'did', 'that', 'who', 'which', 'whom', 'there', 'them', 'these', 'those', 'they', 'he', 'she', 'we', 'you', 'i', 'this', 'how', 'many', 'much', 'what', 'number', 'total', 'all', 'only', 'if', 'when', 'then', 'other', 'either', 'out', 'also', 'whole', 'entire', 'amount', 'fraction', 'percent', 'percentage', 'will', 'would', 'can', 'as', 'while', 'but', 'both', 'altogether', 'together', 'original', 'originally', 'dollar', 's', 'not', 'same', 'first', 'just', 'another', 'some', 'up', 'about', 'most'}
_倍比 = re.compile('\\b(?:(?P<倍>twice|half)|(?P<n>\\d+) times) as many (?P<甲>[a-z ]+?) as (?P<乙>[a-z]+(?: [a-z]+)?)\\b', re.I)
_一共 = re.compile('\\b(?:in all|in total|altogether|total)\\b', re.I)
_沒做 = re.compile("\\b(?:(?:do|does|did|are|is|was|were|have|has) not|never|(?:do|does|did|are|is|was|were|have|has)n't|(?:prefer(?:s|red)? to )?(?:avoid|skip)(?:s|ed|ped)?)\\b")
_代 = {'them', 'these', 'those', 'whom', 'which', 'it', 'this'}

def _寫成數字(x: str) -> str:
    import 比例的說法
    return 比例的說法._寫成數字(x)

def _單(w: str) -> str:
    from 一群分幾種 import _單 as 單
    return 單(w)

def _字(s: str) -> set:
    return {x for w in re.findall('[A-Za-z]+', re.sub("'s\\b|n't\\b", '', s)) if w.lower() not in _虛 and (x := _單(w.lower())) not in _虛}

def _幾成(m) -> F:
    if m['百']:
        return F(m['百']) / 100
    if m['分']:
        return F(m['分'])
    if m['半']:
        return F(1, 2)
    return F(m['小']) if m['小'] else F(int(m['幾'] or 1), 數詞.分母字[m['母'].lower()])

def _寫(x: F) -> str:
    return str(x) if x.denominator != 1 else str(x.numerator)

class _行:

    def __init__(self, 名, 底, 成):
        self.名, self.底, self.成 = (名, 底, 成)
        self.沒說 = False
        self.幾個 = None
        self.倍 = self.不 = False
        self.都: set = set()
        self.點底 = None

def _切(身: list) -> list:
    出 = []
    for i, s in enumerate(身):
        s = s.rstrip('.')
        s = re.sub('^(?:If|When|Since|After) ', '', s)
        點 = [m.start() for m in _成.finditer(s)] + [m.start() for m in _餘.finditer(s)] + [m.start() for m in _數.finditer(s)] + [m.start() for m in _倍比.finditer(s)]
        頭, 前 = (0, None)
        for p in sorted(set(點)):
            if 前 is not None:
                間 = s[前:p]
                刀 = [m for m in re.finditer('(?:,|;)? (?:and|while|but|with|along with)\\b(?: then\\b)?|[,;:]', 間)]
                if 刀:
                    出.append((i, s[頭:前 + 刀[-1].start()]))
                    頭 = 前 + 刀[-1].end()
            前 = p
        出.append((i, s[頭:]))
    return [(i, x.strip(' ,')) for i, x in 出 if x.strip(' ,')]

def _底片(後: str, 知物: set):
    m = re.match("^\\s+(?:all )?of (?:all )?(?:the |his |her |their |its |my |an? |[A-Z][a-z]+'s )?(?:total |whole |entire |original )?|^ (?=(?:the|his|her|their) )(?:the|his|her|their) ", 後)
    if not m:
        return None
    剩 = 後[m.end():]
    剩 = re.sub('^(?:donated|sold|new|remaining|chosen) (?=[a-z]+s\\b)', '', 剩) if not 剩.startswith('remaining') else 剩
    詞 = 剩.split()
    if 詞 and re.sub('\\W', '', 詞[0]).lower() in _代:
        return ('代', ' '.join(詞[1:]))
    if 詞 and re.match('^(?:remaining|rest|remainder|others?)\\b', 剩):
        return ('餘', re.sub('^(?:remaining|rest|remainder|others?)(?: of)?(?: the)?(?: [a-z]+s\\b)?', '', 剩))
    for i, w in enumerate(詞[:4]):
        x = _單(re.sub('\\W', '', w).lower())
        if x in 知物:
            while i + 1 < len(詞) and _單(re.sub('\\W', '', 詞[i + 1]).lower()) in 知物 - _虛:
                i += 1
            return ({_單(re.sub('\\W', '', y).lower()) for y in 詞[:i + 1]} - _虛, ' '.join(詞[i + 1:]))
    for i, w in enumerate(詞[:3]):
        y = re.sub('\\W', '', w).lower()
        if _單(y) != y and y not in _虛 or y in ('people', 'money', 'children'):
            return ({_單(re.sub('\\W', '', z).lower()) for z in 詞[:i + 1]} - _虛, ' '.join(詞[i + 1:]))
    return ({_單(re.sub('\\W', '', 詞[0]).lower())}, ' '.join(詞[1:])) if 詞 else None

def 叫算分開(題: str) -> str:
    import 拔問
    return re.sub(', (?:and )?([a-z]+ (?:the|how|what)\\b[^.?]*[.?])', lambda m: f'. {m[1][:1].upper()}{m[1][1:]}' if 拔問.是問(m[1]) else m[0], 題)

def 問句分開(題: str) -> str:
    import 描述搬到前面
    題 = re.sub(', leaving ([A-Z][a-z]+|him|her|them) with how (many|much) ([a-z ]+)\\?$', lambda m: f". How {m[2]} {m[3]} {('do' if m[1] == 'them' else 'does')} { {'him': 'he', 'her': 'she', 'them': 'they'}.get(m[1], m[1])} have left?", 題)
    題 = re.sub('(?:, so |; |—\\s?|, and )(how (?:many|much)|what)\\b', lambda m: '. ' + m[1][:1].upper() + m[1][1:], 題)
    題 = re.sub('\\b(?:Knowing|Given|Suppose|Supposing|Assuming)(?: that)? ([^.?]+), (how (?:many|much)|what)\\b', lambda m: m[1][:1].upper() + m[1][1:] + '. ' + m[2][:1].upper() + m[2][1:], 題)
    if (m := re.search('((?:How|What)\\b[^.?]*?) if ([^?]+?),? (?:and )?(?:given that|knowing that) ([^?]+)\\?$', 題)):
        題 = 題[:m.start()] + '. '.join((x[:1].upper() + x[1:] for x in (m[2], m[3], m[1]))) + '?'
    import 拔問
    題 = 描述搬到前面.照題(叫算分開(題))
    頭, 尾 = (題[:(i := (題.rfind('. ') + 2 if '. ' in 題 else 0))], 題[i:])
    return f'{頭}{尾[:-1]}.' if 尾.endswith('?') and 拔問.是問(尾) and (not re.match('(?:How|What)\\b', 尾)) else 題

def 身和問(題: str) -> tuple:
    import 題文正規
    from 和差的認字 import 問成平句
    大 = lambda s: s[:1].upper() + s[1:]
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.replace('’', "'").replace('“', '"').replace('”', '"'))
    題 = re.sub('\\s*—\\s*', ', ', 題)
    題 = re.sub('(?i),? \\b(?:one after (?:another|the other)|one by one|in a row|back to back)\\b', '', 題)
    題 = re.sub('"([^".?]+),?"', '\\1', 題)
    import 拔問
    在問 = lambda s: re.match('(?:(?:after|in|for|to) )?(?:how|what|which)\\b', s, re.I) is not None or 拔問.是問(大(s))
    if (m := re.match('^(.+); ([a-z][^;]+[.?])$', 題)) and 在問(m[2]):
        題 = f'{m[1]}. {大(m[2])}'
    if (m := (re.match('^([^?]*\\d[^?]*|[^?]*\\b(?:two|three|four|five|half|third|quarter)[^?]*), ((?:how|what) (?:many|much|must|is|was|will|should)\\b[^?]+\\?)$', 題) if '. ' not in 題 and (not re.match('(?:If|Since|When|Because|As) ', 題)) else None)):
        題 = f'{m[1]}. {大(m[2])}'
    句們 = [x.strip() for x in 題文正規.切句(問句分開(題)) if x.strip()]
    if not 句們:
        return ([], '')
    身, 問 = (句們[:-1], 句們[-1])
    if (m := re.match('^(?:If|Since|When|Because|As|Given that|Suppose|Once) (.+)$', 問, re.I)):
        段 = m[1].split(', ')
        if (k := next((k for k in range(1, len(段)) if 在問(', '.join(段[k:]))), 0)):
            身, 問 = ([*身, 大(', '.join(段[:k])) + '.'], 大(', '.join(段[k:])))
    if 問.endswith('.') or 問.endswith('?'):
        問 = 問成平句(問)
    if (m := re.match('^((?:How (?:many|much)|What) [^?]+?) (?:if|when|given that|since|assuming(?: that)?) ([^?]*\\d[^?]*)\\?$', 問)):
        身, 問 = ([*身, 大(m[2]) + '.'], m[1] + '?')
    if (m := re.match('^[A-Z][a-z]+ (?:this|that|the) (?:distance|length|time|amount|weight|volume|capacity|duration) in ([a-z]+)\\.$', 問)):
        問 = f'How many {m[1]} is that?'
    身 = [y.rstrip('.') + '.' for x in 身 for y in re.split('(?<=[a-z0-9]); (?=[A-Za-z])', x)]
    身 = [re.sub('^(?:If|Since|When|Because|Given that|Suppose) (?=[^,]*$)', '', x) for x in 身]
    身 = [大(x) for x in 身 if x.strip(' .')]
    數 = lambda x: re.sub('\\b(\\d+)[- ](?=(?:half|halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b)', '\\1 ', _寫成數字(x))
    return ([數(x) for x in 身], 數(問))

def _留著不(新: str, 問: str) -> str:
    if not re.search("\\bnot\\b|n't\\b|\\bneither\\b", 問) or re.search('\\bnot\\b', 新):
        return 新
    if (m := re.match('^(There are (\\d+) marbles in a bag\\. )(\\S+)( of the marbles are red\\. (?:How many|What percentage of the) marbles are) red\\?$', 新)):
        幾 = F(m[3]) if '/' not in m[3] else None
        return f'{m[1]}{_寫(1 - F(m[3]) if 幾 is None else F(m[2]) - 幾)}{m[4]} not red?'
    return 新

def 補另一半(題: str) -> str:
    import 題文正規
    from 常識 import 集合
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 3:
        return 題
    if (m := re.match('^How many un([a-z]+) ([a-z ]+?) (?:remain|are left|are there|remained|were left)\\?$', 句們[-1])) and re.search(f'\\b{m[1]}\\b', ' '.join(句們[:-1])):
        句們[-1] = f'How many {m[2]} are not {m[1]}?'
    出 = []
    說過餘 = _餘.search(題) is not None
    for i, x in enumerate(句們):
        出.append(x)
        k = not 說過餘 and re.search("(?:/\\d+|%|percent|half|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?)(?: of [a-z' ]+?)? (?:are|is|were|was) ([a-z]+)\\.$", x, re.I)
        if not k or i + 1 >= len(句們):
            continue
        for w in dict.fromkeys(re.findall('\\bof the ([a-z]+)\\b', ' '.join(句們[i + 1:]), re.I)):
            if _單(w) != _單(k[1]) and (not re.search(f'\\b{w}\\b', ' '.join(句們[:i + 1]), re.I)) and ('分割' in 集合.互斥(_單(k[1]), _單(w))[1]):
                出.append(f'The rest are {w}.')
                break
    return ' '.join(出)

def 另外那種(題: str) -> str:
    import 題文正規
    if not re.search('(?i)\\b(?:other|remaining|non-?[a-z]+)\\b', 題):
        return 題
    句們 = [_寫成數字(x) for x in 題文正規.切句(題)]
    分 = [(i, m) for i, x in enumerate(句們[:-1]) if (m := re.match(f'^(?:Of (?:the )?[^,]+, )?(?:{_成.pattern})(?: of (?:the |her |his |their |its )?(?:\\d+ )?[a-z]+)? (?:is|are|were|was) (?P<種>[a-z]+)\\.$', x, re.I))]
    if not 分 or any((m['種'] == 分[0][1]['種'] for _, m in 分[1:])):
        return 題
    i, m = 分[0]
    種, 後 = (m['種'], 句們[i + 1:])
    那種 = [x for x in 後 if re.search(f'(?i)\\bof (?:the |these |those )?{種}\\b', x) and _成.search(x)]
    別 = re.compile(f'(?i)\\b(of (?:the |these |those )?)(?:other|remaining|non-?{種})\\b(?= [a-z]+)')
    別們 = [x for x in 後 if 別.search(x) and _成.search(x)]
    if len(別們) != 1 or len(那種) > 1 or any((re.search('(?i)\\bthe rest\\b', x) for x in 後[:後.index(別們[0])])):
        return 題
    叫 = f'non{種}' if 那種 else 'other'
    新後 = [別.sub(lambda k: f'{k[1]}{叫}', x) if x is 別們[0] else x for x in 後]
    return ' '.join([*句們[:i + 1], *([f'The rest are {叫}.'] if 那種 else []), *新後])

def 沒提過的人(身: str, 問: str) -> bool:
    import 句子成分
    return any((句子成分.是人名(w) and (not re.search(f'\\b{w}\\b', 身)) for w in re.findall('(?<!^)\\b[A-Z][a-z]+\\b', 問)))
_原價 = '(?:the |its )?(?:regular|original|normal|usual|full|list|old) price'

def 打折回推(題: str) -> str:
    import 題文正規
    from 和差的認字 import 問成平句
    題 = re.sub('(?<![$\\d.])\\b(\\d+(?:\\.\\d+)?) dollars?\\b', '$\\1', re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題.replace("What's", 'What is')))
    句們 = [_寫成數字(re.sub('\\bone(?= for \\$)', 'it', x.strip())) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 4 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    文, 問 = (' '.join(句們[:-1]), 問成平句(句們[-1]))
    if not re.match(f'(?:What|How much) (?:is|was) {_原價}(?: of (?:the|this|that|his|her) [a-z]+)?\\?$', 問):
        return ''
    折 = re.findall(f'(\\d+(?:\\.\\d+)?) ?(?:%|percent) (off|of) (?:of )?{_原價}', 文)
    錢 = re.findall('\\$(\\d+(?:\\.\\d+)?)', 文)
    if len(折) != 1 or len(錢) != 1 or len(re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?', 文)) != 2 or (not 0 < F(折[0][0]) < 100) or re.search("\\b(?:not|and then|another|coupons?|tax|tip|each|per|more|less|total|profit|sells?|sold for (?=\\$))\\b|n't\\b", 文):
        return ''
    物 = re.search(' of (?:the|this|that|his|her) ([a-z]+)\\?$', 問)
    買的 = re.search('\\b(?:buys?|bought|buying|pays? for|paid for) (?:the|a|an|his|her|this|that) ([a-z]+)', 文)
    if 買的 and (物 and 物[1] != 買的[1] or (not 物 and len(re.findall(f'\\b{買的[1]}\\b', 文)) < 2 and (not re.search(f'{買的[1]} (?:at|for|on) ', 文)))):
        return ''
    省 = re.search('\\b(?:saves?|saved|saving)\\b[^.]*\\$', 文) is not None
    if not 省 and (not re.search('\\b(?:buys?|bought|buying|pays?|paid|paying|costs?|spends?|spent|for|is|was|at)\\b[^.]*\\$', 文)):
        return ''
    付占 = F(折[0][0]) if (折[0][1] == 'of') != 省 else 100 - F(折[0][0])
    折扣 = 100 - 付占
    return f'After a {(_寫(折扣) if 折扣.denominator == 1 else float(折扣))}% discount, a jacket costs ${錢[0]}. What was the original price of the jacket?'

def _有句看不出會不會少(身: list, 問: str) -> bool:
    import 文法部件
    import 詞形
    import 一次拿幾成
    if len([x for x in 身 if _成.search(x)]) < 2 or not re.search('\\b(?:left(?!-)|remain\\w*|still|stay(?:s|ed)?|surviv(?:e|ed)|now|un[a-z]+ed|unbroken)\\b', 問):
        return False
    原 = lambda w: 詞形.動詞原形(w) or w
    東西 = {_單(w.lower()) for w in re.findall('[A-Za-z]+', 身[0] + ' ' + 問)}
    靜 = 一次拿幾成.說樣子的()
    首 = {_單(w.lower()) for w in re.findall('[A-Za-z]+', 身[0])}
    特 = {_單(w) for w in re.findall('[a-z]+', 問.split(' are ')[0].split(' did ')[0].split(' does ')[0])} - 首 - {'how', 'many'}
    別的 = lambda x: bool(特) and any((特 & {_單(w) for w in re.findall('[a-z]+', y)} for y in 身[1:] if y != x)) and (not 特 & {_單(w) for w in re.findall('[a-z]+', x)})
    return any((not 別的(x) and 原(k[0]) != k[0] and (_單(k[0]) not in 東西) and (原(k[0]) not in 靜) and (文法部件.動型(原(k[0]))[0] not in ('是', '有', '不明', '')) and (not (k[0].endswith('s') and (not re.match(' (?:\\d|half\\b|an? )', x[k.end():])))) for x in 身[1:] if _成.search(x) for k in re.finditer('\\b[a-z]+', x)))

def _問的是一共(身: list, 問: str) -> str:
    if not re.match('What (?:fraction|percentage|percent|part|portion)\\b', 問) or _一共.search(問) or len(身) != 1 or (len((成 := list(_成.finditer(身[0])))) < 2):
        return 問
    段們 = [_字(身[0][m.end():n.start() if n else len(身[0])]) for m, n in zip(成, [*成[1:], None])]
    自己 = [w - set().union(*(x for x in 段們 if x is not w)) for w in 段們]
    底 = _字(re.split('\\b(?:is|are|was|were|has|have|did|does|do)\\b', 問)[0])
    if _字(re.sub('^What [a-z]+ |\\b(?:these|those|the two) [a-z]+', '', 問)) - _字(身[0]):
        return 問
    if len({m['百'] is None for m in 成}) == 1 and all((x - 底 for x in 自己)) and (not any((x - 底 & _字(問) for x in 自己))):
        return 問[:-1] + ' altogether?'
    return 問

def _各說各的(題: str) -> bool:
    import 事實_取分
    import 題文正規
    import 句子成分
    帶數 = [x for x in 題文正規.切句(_寫成數字(題))[:-1] if re.search('\\d', x)]
    if len(帶數) == 1 and len([*_成.finditer(帶數[0])]) == 1 and re.search(' of (?:his|her|its|their) ', 帶數[0]) and 事實_取分.寫明另一次(帶數[0], 帶數[0]):
        return True
    if len(帶數) != 2 or sum((bool(_成.search(x)) for x in 帶數)) != 1:
        return False
    成, 個 = sorted(帶數, key=lambda x: not _成.search(x))
    if re.search(' of (?:his|her|its|their) ', 成) and 事實_取分.寫明另一次(*帶數):
        return True
    人 = lambda x: {w for w in re.findall('\\b[A-Z][a-z]+\\b', x) if 句子成分.是人名(w, 題)}
    return bool(re.search(' of (?:his|her) ', 成) and 人(成) and 人(個) and (not 人(成) & 人(個))) and (not re.search('\\b(?:from|to|gave|gives) (?:him|her|[A-Z])', 個))

def 先換(題: str, 問一題) -> str:
    題 = re.sub('\\bNOT\\b', 'not', 題)
    分兩邊 = 'The rest are non' in 另外那種(題)
    原, 題 = (題, 補另一半(另外那種(題)))
    if (新 := 打折回推(題)):
        return 新
    if re.search('(?i)\\band (?:a|one|three) (?:half|third|quarter|fourth|fifth|quarters)\\b', 題):
        return ''
    if re.search('(?i)\\bin(?:to)? (?:half|halves|thirds|quarters)\\b', 題):
        return ''
    import 題文正規
    from 和差的認字 import 問成平句
    if not _成.search(題) and (not _餘.search(題)):
        return ''
    import 一次拿幾成
    if 一次拿幾成.問別種樣子(題):
        return ''
    if 一次拿幾成.不是幾成(_寫成數字(題)):
        return ''
    if _各說各的(題):
        return ''
    if (拿 := 一次拿幾成.先換(題, 問一題)):
        return 拿 if 題 != 原 and (not 一次拿幾成.先換(原, 問一題)) else ''
    if 一次拿幾成.換了東西(題):
        return ''
    題 = 問句分開(re.sub('\\b(\\d+)-([a-z]+) (?=[a-z]+\\b)', '\\1 \\2 ', 題.replace('’', "'")))
    題 = re.sub(' (?:over|in|during|within) (?:the )?(?:\\d+|two|three|four|five|six|seven) (?:days|weeks|months|hours)\\b|(?<=[a-z]) right now\\b', '', 題)
    題 = re.sub('\\b(remain|remains|remained|be|is|are|was|were) un([a-z]+ed|sold|read|used)\\b', 'were not \\2', re.sub(' one\\?$', ' it?', 題))
    if (m := re.search('(?<=[a-z]) in an? ([a-z]+) of (\\d+) ([a-z]+)(?=[^.]*\\?$)', 題)):
        題 = f"{(題[:m.start()].rpartition('. ')[0] + '. ' if '. ' in 題[:m.start()] else '')}There are {m[2]} {m[3]}. {題[:m.start()].rpartition('. ')[2]}{題[m.end():]}"
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(re.sub('(?<=\\d),(?=\\d{3}\\b)', '', 題)) if x.strip()]
    if not 1 <= len(句們) <= 6 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    身, 問 = (句們[:-1], 問成平句(句們[-1]))
    if (m := re.match('^(?:(If|When|Since) )?(.+?), ((?:and )?(?:how|what)\\b.+\\?)$', 問)):
        if m[1] or re.search('\\d', m[2]) or _餘.search(m[2]):
            身 = [*身, m[2][:1].upper() + m[2][1:] + '.']
        問 = 問成平句(m[3][:1].upper() + m[3][1:])
        if re.match('^(?:Altogether|In all|In total|Together)$', m[2]):
            問 = 問[:-1] + ' altogether?'
    elif (m := re.match('^(.+?) (?:if|when) (.+\\d.*)\\?$', 問)):
        身, 問 = ([*身, m[2][:1].upper() + m[2][1:] + '.'], m[1] + '?')
    for i, x in enumerate(身):
        if i and (k := re.match('^(?:Of|Among|Out of) (the [a-z ]+?), (.+)$', x)) and (c := _成.match(k[2])) and re.match(' (?!of\\b)[a-z]', k[2][c.end():]):
            身[i] = f'{c[0]} of {k[1]}{k[2][c.end():]}'
    if _有句看不出會不會少(身, 問):
        return ''
    if _不碰.search(' '.join([*(_倍比.sub('', x) for x in 身), 問])) or re.search('\\d|\\$', 問) or (not re.match('(?:How|What|In total|Altogether)\\b', 問)) or re.search('\\b(?:left|remain\\w*|difference)\\b', 問):
        return ''
    if 沒提過的人(' '.join(身), 問):
        return ''
    import 句子成分
    if any((句子成分.是人名(x.split()[0]) for x in 身 if _成.search(x))) and any((句子成分.是人名(x.split()[0].strip(',')) for x in 身 if _餘.search(x) and (not _成.search(x)))) and 一次拿幾成.剩的說不準(身, 問):
        return ''
    問 = _問的是一共(身, 問)
    try:
        if (m := re.search('\\bneither ([a-z]+) nor ([a-z]+)\\b', 問)):
            有 = _算(_切(身), f'{問[:m.start()]}{m[1]} or {m[2]}{問[m.end():]}')
            return 有[:-5] + ' not red?' if re.fullmatch('There are \\d+ marbles in a bag\\. \\S+ of the marbles are red\\. How many marbles are red\\?', 有) else ''
        if re.search('\\bneither\\b', 問):
            return ''
        if 分兩邊 and (m := re.search('\\b(are|were) not (?=[a-z ]+\\?$)', 問)):
            有 = _算(_切(身), f'{問[:m.start()]}{m[1]} {問[m.end():]}')
            return 有[:-5] + ' not red?' if re.fullmatch('There are \\d+ marbles in a bag\\. \\S+ of the marbles are red\\. How many marbles are red\\?', 有) else ''
        return _留著不(_算(_切(身), 問), 問)
    except _不懂:
        return ''

class _不懂(Exception):
    pass

def _要(b):
    if not b:
        raise _不懂
    return b

def _是物(w: str) -> bool:
    from 比例的說法 import _單 as 單
    return 單(w + 's') == w

def _算(片們: list, 問: str) -> str:
    import 換成問的單位
    import 句子成分
    import 文法部件
    from 常識 import 集合
    數句 = []
    行們: list = []
    知物 = set()
    for _, x in 片們:
        for m in _數.finditer(x):
            if not any((p.start() <= m.start() < p.end() for p in _成.finditer(x))):
                後 = re.sub('^ of (?:the |his |her )?', ' ', x[m.end():])
                名 = [_單(w.lower()) for w in re.findall('[A-Za-z]+', 後)[:2] if w.lower() not in _虛]
                知物 |= set(名)
    前句 = -1
    起 = 0
    人: set = set()
    前底, 前 = (None, None)
    if (m := re.match('^(?:Of|Out of|Among) (?:all )?(?:the|his|her|their) ([a-z]+)', 片們[0][1])):
        前底 = frozenset({_單(m[1])})
    for 句號, x in 片們:
        if (m := _倍比.search(x)):
            乙 = [y for y in 行們 if y.名 & _字(m['乙'])]
            _要(len(乙) == 1 and _字(m['甲']) and (not _數.search(x.replace(m[0], ''))))
            行們.append(_行(_字(m['甲']), 乙[0], F(m['n']) if m['n'] else F(數詞.倍數詞[m['倍'].lower()])))
            前 = 行們[-1]
            前.倍 = True
            continue
        成 = list(_成.finditer(x))
        餘 = None if 成 else _餘.search(x)
        數 = [m for m in _數.finditer(x) if not any((p.start() <= m.start() < p.end() for p in 成))]
        _要(len(成) <= 1)
        if 成:
            m = 成[0]
            _要(not 數)
            底 = _底片(x[m.end():], 知物)
            if 底 is None:
                _要(前底 is not None or not 行們)
                底, 尾 = (前底 or '全', x[m.end():])
            else:
                底, 尾 = 底
                if 底 == '代' and isinstance(前, _行) and (句子成分.是人名(x.split()[0]) or (句號 == 前句 and re.search('\\bof them\\b', x))):
                    _要(句子成分.是人名(x.split()[0]) and 前底)
                    底 = 前底
                elif 底 == '代':
                    底 = 前 if isinstance(前, _行) else 前底 or '全'
                elif 底 == '餘':
                    _要(行們)
                    底 = ('餘', 前底, len(行們))
                else:
                    特 = 底 - _共底字(行們) or 底
                    像 = [y for y in 行們 if 特 <= y.名 or (y.名 & 特 and (not 特 & _共底字(行們)))]
                    if len(像) == 1 and (not any((特 & set(數名) for _, _, 數名, *_ in 數句))):
                        底 = 像[0]
                    else:
                        底 = frozenset(底)
            if (k := re.match("^(?:that|who|which) (?:(?:are|is|were|was|do|does|did|have|has) not|[a-z]+n't) (?:in |on |like |play |have )?([a-z]+) (.+)$", 尾.strip())):
                _要(len(行們) == 1 and _字(k[1]) & 行們[0].名 and isinstance(底, frozenset))
                底, 尾 = (('餘', 前底, 1), k[2])
            elif re.match('(?:that|who|which)\\b', 尾.strip()):
                raise _不懂
            不 = (_沒做.search(尾) is not None) != (re.search('\\b[Aa]ll (?:but|except(?: for)?) $', x[:m.start()]) is not None)
            _要(不 or not re.search("\\b(?:not|never)\\b|n't\\b", x))
            if 不:
                尾 = re.split(' (?:and|but) ', _沒做.sub(' ', 尾))[0]
            尾 = re.sub('^(?:in|on|at) (?:(?:an?|the|his|her|their) [a-z]+ (?=(?:is|are|was|were|has|have|had|do|does|did)\\b)|(?:[A-Z][a-z]+ )+(?:[a-z]+ )?)', '', 尾.strip())
            名 = _字(re.sub('^(?:In|At|During|On|For|Inside|By|Of|Out of) [^,]*(?:,|$)', '', x[:m.start()]) + ' ' + 尾) - (set(底) if isinstance(底, frozenset) else set())
            起 = 句號 if not 行們 else 起
            人 = _字(頭字) & 名 if 句子成分.是人名((頭字 := x.split()[0])) else set()
            y = _行(名, 底, _幾成(m))
            if re.match('^(?:which|that|this|these|they|it) (?:is|was|are|were|makes? up|made up|represents?) ', x, re.I) and 數句:
                n, 字, *_ = 數句.pop()
                y.名, y.幾個 = (字 - (set(底) if isinstance(底, frozenset) else set()), n)
            y.沒說, y.不 = (not _字(尾), 不)
            行們.append(y)
            前底, 前, 前句 = (底, y, 句號)
            continue
        if 餘:
            _要(行們 and len(數) <= 1)
            尾 = re.sub("^ of (?:the |his |her |their |its |[A-Z][a-z]+'s )?[a-z]+", '', x[餘.end():])
            if re.search('\\bor\\b', 尾):
                raise _不懂
            名 = _字(x[:餘.start()] + ' ' + 尾)
            y = _行(名, 前底, None)
            if not x[:餘.start()].strip() and re.match(' (?:on|for|to|in|into|at) ', x[餘.end():]):
                名 |= 人
            if (k := re.match('^ of (?:the |his |her |their |its )?([a-z]+)', x[餘.end():])):
                y.點底 = _單(k[1])
                y.都 = _字(x[餘.end():])
            if 數:
                y.幾個 = F(數[0]['n'])
            行們.append(y)
            前 = y
            continue
        for m in 數:
            _要(len(數) == 1)
            後 = re.sub('^ of (?:the |his |her )?', ' ', x[m.end():])
            名 = [_單(w.lower()) for w in re.findall('[A-Za-z]+', 後)[:2] if w.lower() not in _虛]
            數句.append((F(m['n']), _字(x), 名, 句號, re.search("\\b(?:not|never)\\b|n't\\b", x) is not None))
            if not 行們:
                前底 = frozenset(名)
    _要(行們)
    是一種 = lambda 甲們, 乙們: any((集合.屬於(w, b)['值'] == 1 for w in 甲們 for b in 乙們))
    認得 = set().union(*[y.名 for y in 行們]) | _共底字(行們)
    for _, 字, 名, *_ in 數句:
        _要(not 名 or 換成問的單位.倍(名[0], 名[0]) is not None or 認得 & set(名) or _共底字(行們) & 字 or (not _是物(名[0])) or 是一種(字 - 認得, _共底字(行們)))
    for i in range(len(行們) - 2, -1, -1):
        if 行們[i].沒說 and 行們[i].成 is not None and (行們[i + 1].成 is not None) and (行們[i].底 != 行們[i + 1].底):
            行們[i].名 = 行們[i + 1].名 = 行們[i].名 | 行們[i + 1].名
    共 = set.intersection(*[y.名 for y in 行們]) if len(行們) > 1 else set()
    重 = len({frozenset(y.名 - 共) for y in 行們}) < len(行們)
    if 共 and (not 重):
        for y in 行們:
            y.名 = y.名 - 共
    底們 = []
    for y in 行們:
        b = y.底
        while isinstance(b, tuple):
            b = b[1]
        if not isinstance(b, _行) and b not in 底們:
            底們.append(b)
    if len(底們) > 1 and any((b == '全' or not b for b in 底們)):
        底們 = [b for b in 底們 if b != '全' and b]
        _要(len(底們) == 1)
    量: dict = {}
    餘數句 = []
    在哪句 = {}
    for n, 字, 名, 句, 沒 in 數句:
        if 句 >= 起 and any(('剩下來' in 字的用處(w) for w in 字)):
            raise _不懂
        if len(底們) == 1 and 句 >= 起 and any((len(y.名 & 字 - _共底字(行們)) * 2 >= len(y.名) > 0 for y in 行們)):
            餘數句.append((n, 字, 沒))
            continue
        中 = [] if any((y.名 - _共底字(行們) & set(名) for y in 行們)) else [b for b in 底們 if b != '全' and len(b & set(名)) == max((len(c & set(名)) for c in 底們 if c != '全')) > 0] or [b for b in 底們 if b != '全' and b & 字 and (not any((y.名 & 字 for y in 行們)))] or [b for b in 底們 if b != '全' and (not any((y.名 & 字 for y in 行們))) and 是一種(字 - 認得, b)]
        if len(中) == 1 and 中[0] not in 量:
            量[中[0]] = n
            在哪句[中[0]] = 句
        else:
            餘數句.append((n, 字, 沒))
    _要(len(底們) < 2 or all((b in 量 for b in 底們)))
    if len(底們) > 1 and len({*在哪句.values()}) > 1 and (not any((y.成 is None and all((b & y.都 for b in 底們)) for y in 行們))):
        return _大裡有小(行們, 底們, 量, 問)
    給了 = [y for y in 行們 if y.幾個 is not None]
    占 = {}

    def 占幾(y):
        if id(y) in 占:
            return 占[id(y)]
        r = _乘(底占(y.底), y.成) if y.成 is not None else _減(底占(y.底), [占幾(z) for z in 行們[:行們.index(y)] if _同群(z, y.底) and z.成 is not None])
        _要(all((0 <= v <= 1 for v in r.values())))
        占[id(y)] = r
        return r

    def 底占(b):
        if isinstance(b, _行):
            return 占幾(b)
        if isinstance(b, tuple):
            return _減(底占(b[1]), [占幾(z) for z in 行們[:b[2]] if z.底 == b[1]])
        return {b if b in 底們 else 底們[0]: F(1)}
    全占 = {b: F(1) for b in 底們}
    if any((y.成 is None for y in 行們)) and len(底們) > 1:
        餘行 = [y for y in 行們 if y.成 is None]
        _要(len(餘行) == 1 and 行們[-1] is 餘行[0])
        占[id(餘行[0])] = _減(全占, [占幾(z) for z in 行們[:-1]])
    for y in 行們:
        占幾(y)
    for b in 底們:
        _要(sum((占幾(y).get(b, 0) for y in 行們 if y.底 == b and y.成 is not None)) <= 1)
    _要(all((y.名 for y in 行們 if y.成 is not None)) or len(行們) == 1)

    def 哪(字):
        分 = [len(y.名 & 字) / (len(y.名) or 1) if y.名 & 字 else 0 for y in 行們]
        高 = max(分)
        中 = [y for y, v in zip(行們, 分) if v == 高 and v]
        中 = [y for y in 中 if not any((z.底 is y for z in 中))]
        return 中 if 中 and all((y.名 == 中[0].名 for y in 中)) else []

    def 做的那些(問):
        import 詞形
        原 = lambda w: 詞形.動詞原形(w) or w
        if not (m := re.search('\\b(?:does|did|will) ([A-Z][a-z]+) ([a-z]+)\\b', 問)) or 原(m[2]) in ('have', 'be', 'own'):
            return []
        有她 = [y for y in 行們 if _單(m[1].lower()) in y.名] if 文法部件.動型(原(m[2]))[0] == '拿到' else [y for y in 行們 if any((原(w) == 原(m[2]) for w in y.名))]
        叫她 = [y for y in 行們 if _單(m[1].lower()) in y.名]
        return 有她 if len(有她) == 1 and (not 叫她 or 有她[0] in 叫她) else []
    頭片 = next((p for p in 片們 if _成.search(p[1]) or _餘.search(p[1]) or _倍比.search(p[1])))
    頭段 = 頭片[1][:(_成.search(頭片[1]) or _餘.search(頭片[1]) or _倍比.search(頭片[1])).start()]
    反 = re.search('\\boutside\\b', 問) is not None and (not any(('outside' in y.名 for y in 行們)))
    問字 = _字(問) - ({'outside'} if 反 else set())
    if (m := re.match('^How many (?:of (?:the|those|these|his|her|their) )?(?:pieces of )?(?:[a-z-]+ )??([a-z]+)(?= (?:in|on|at|did|do|does|are|were|is|was|have|has|need|will|went|from|that|who|read|sold)\\b)', 問)):
        物 = _單(m[1])
        頭們 = [b for b in 底們 if b != '全' and b]
        人 = lambda w: '人' in 文法部件.型別(w)
        if 物 not in 認得 and 物 not in _虛 and any((all((集合.屬於(w, 物)['值'] == 0 and (not (人(w) and 人(物))) for w in b)) for b in 頭們)):
            raise _不懂
    成問 = re.search('\\b(?:fraction|percent(?:age)?)\\b', 問) is not None
    否 = re.search("\\b(?:not|never)\\b|n't\\b", 問) is not None or 反
    段 = re.split('\\b(?:or|and)\\b', 問)
    各 = 成問 and re.search('\\b(?:altogether|in all|in total|total|combined)\\b', 問, re.I) is not None and all((y.成 is not None and y.底 == 行們[0].底 for y in 行們))
    if 各 and len(段) == 1:
        求 = _加([占幾(y) for y in 行們])
    elif len(段) == 2 and all((len(哪(_字(x))) == 1 for x in 段)) and (哪(_字(段[0]))[0] is not 哪(_字(段[1]))[0]):
        _要(not 否)
        求們 = [哪(_字(段[0]))[0], 哪(_字(段[1]))[0]]
        _要(all((y.底 == 求們[0].底 for y in 求們)))
        求 = _加([占幾(y) for y in 求們])
    elif not 成問 and (not 否) and (len(底們) == 1) and (len(行們) > 1) and all((y.成 is not None and y.底 == 行們[0].底 and (not y.倍) and (not y.不) for y in 行們)) and (前字 := _字(頭段)) and (問字 & 前字) and (not 問字 - 前字 & set().union(*(y.名 for y in 行們))) and (not any((re.search('\\b[A-Z][a-z]+\\b', x) and 句子成分.是人名(x.split()[0]) and _成.search(x) for _, x in 片們[片們.index(頭片) + 1:]))):
        求 = _加([占幾(y) for y in 行們])
    elif not 成問 and (not 否) and (len(底們) == 1) and _一共.search(問) and (底們[0] == '全' or 底們[0] & 問字) and (not any((len(y.名 & 問字) * 2 > len(y.名) for y in 行們))):
        求 = 全占
    elif not 成問 and (not 否) and (len(底們) == 1) and (底們[0] != '全') and (底們[0] <= 問字 <= 底們[0] | _字(片們[0][1])) and (not any((y.名 - 底們[0] & 問字 for y in 行們))):
        求 = 全占
    elif (中 := (做的那些(問) or 哪(問字))):
        求 = _加([占幾(y) for y in 中])
        if 否 != 中[0].不:
            _要(not isinstance(中[0].底, tuple))
            往上 = lambda b: 往上(b.底) if isinstance(b, _行) and (not b.名 - _共底字(行們) & 問字) and (底們[0] != '全') and 底們[0] & 問字 else b
            底 = _加([底占(往上(y.底)) for y in 中])
            求 = _減(底, [求])
    elif not 成問 and (not 否) and (len(底們) == 1 and 底們[0] != '全' and 底們[0] & 問字 or re.search('\\b(?:in all|in total|altogether|original\\w*)\\b', 問)):
        求 = 全占
    else:
        raise _不懂
    if 成問:
        _要(not 量 and (not 餘數句) and (len(底們) == 1) or len(底們) == 1)
        v = 求[底們[0]]
        _要(0 < v < 1)
        首 = f'There are {_寫(F(v.denominator))} marbles in a bag. {_寫(F(v.numerator))} of the marbles are red.'
        return f'{首} What percentage of the marbles are red?' if 'percent' in 問 else f'{首} One marble is drawn at random. What is the probability of picking a red marble?'
    if len(底們) > 1:
        _要(求 != 全占)
        _要(not 餘數句 and all((b in 量 for b in 底們)))
        共底 = frozenset.intersection(*底們)
        if len((只 := [b for b in 底們 if b - 共底 & 問字])) == 1:
            f = 求.get(只[0], F(0))
            _要(0 < f < 1)
            return f'There are {_寫(量[只[0]])} marbles in a bag. {_寫(f)} of the marbles are red. How many marbles are red?'
        份 = [量[b] * 求.get(b, 0) for b in 底們]
        if 否:
            共 = sum((量[b] for b in 底們))
            _要(sum(份).denominator == 1 and all((x.denominator == 1 for x in 份)) and (0 < sum(份) < 共))
            return f'There are {_寫(共)} marbles in a bag. {_寫(共 - sum(份))} of the marbles are red. How many marbles are not red?'
        _要(len(份) == 2 and all((x.denominator == 1 for x in 份)))
        return f'Tom has {_寫(份[0])} red marbles and {_寫(份[1])} blue marbles. How many marbles does he have in all?'
    b = 底們[0]
    _要(len(餘數句) + len(量) + len(給了) == 1)
    if 給了:
        n, 知占 = (給了[0].幾個, 占幾(給了[0])[b])
    elif 量:
        _要(求 != 全占)
        n, 知占 = (量[b], F(1))
    else:
        n, 字, 沒 = 餘數句[0]
        中 = 哪(字)
        if 中:
            知占 = _加([占幾(y) for y in 中])[b]
            if 沒 != 中[0].不:
                知占 = 底占(中[0].底)[b] - 知占
                _要(知占 > 0)
        else:
            _要(b == '全' or not b)
            知占 = F(1)
    比 = 求[b] / 知占
    _要(比 > 0 and 比 != 1)
    if 比 < 1:
        return f'There are {_寫(n)} marbles in a bag. {_寫(比)} of the marbles are red. How many marbles are red?'
    _要(1 / 比 < 1)
    return f'{_寫(1 / 比)} of the marbles are red. There are {_寫(n)} red marbles. How many marbles are there in all?'

def _同群(z, b) -> bool:
    return z.底 == b or (z.倍 and _同群(z.底, b))

def _大裡有小(行們, 底們, 量, 問) -> str:
    餘行 = [y for y in 行們 if y.成 is None]
    _要(len(餘行) == 1 and 行們[-1] is 餘行[0] and 餘行[0].點底)
    大 = [b for b in 底們 if 餘行[0].點底 in b]
    _要(len(大) == 1 and 量[大[0]] == max(量.values()) and all((isinstance(y.底, frozenset) for y in 行們)))
    字 = _字(問)
    _要(餘行[0].名 & 字 and (not any((y.名 & 字 - 餘行[0].名 for y in 行們[:-1]))) and (not re.search("\\bnot\\b|n't\\b", 問)))
    份 = [量[y.底] * y.成 for y in 行們[:-1]]
    _要(all((x.denominator == 1 and x > 0 for x in 份)) and sum(份) < 量[大[0]] and (2 <= len(份) <= 3))
    色 = ('red', 'blue', 'white')
    return f'There are {_寫(量[大[0]])} marbles in a bag. ' + ', '.join((f"{_寫(x)} {('of the marbles ' if i == 0 else '')}are {色[i]}" for i, x in enumerate(份))) + ', and the rest are green. How many marbles are green?'

def _共底字(行們) -> set:
    出 = set()
    for y in 行們:
        if isinstance(y.底, frozenset):
            出 |= y.底
    return 出

def _乘(d: dict, f) -> dict:
    return {k: v * f for k, v in d.items()}

def _加(ds: list) -> dict:
    出: dict = {}
    for d in ds:
        for k, v in d.items():
            出[k] = 出.get(k, F(0)) + v
    return 出

def _減(d: dict, ds: list) -> dict:
    出 = dict(d)
    for x in ds:
        for k, v in x.items():
            出[k] = 出.get(k, F(0)) - v
    return 出
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
