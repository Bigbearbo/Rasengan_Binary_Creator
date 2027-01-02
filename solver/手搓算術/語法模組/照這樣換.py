# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from math import gcd
_n = '\\d+(?:\\.\\d+)?'
_虛 = '(?:for|and|to|in|on|at|is|are|was|were|per|every|each|when|that|which|with|from|by|has|have|uses?|needs?|requires?|makes?|serves?|represents?|stands?|equals?|weighs?|costs?|contains?|holds?|apiece|long|away|altogether|remains?|left|of|the|a|an|does|do|did|can|will|would|be|this|same|after|if|using|she|he|it|they)'
_量 = re.compile(f'\\$(?P<錢>{_n})|(?P<n>{_n})[- ](?P<u>(?!{_虛}\\b)[a-z]+)(?P<物>(?: of (?:the |this |his |her )?(?!{_虛}\\b)[a-z]+)?(?: (?!{_虛}\\b)[a-z]+)?)', re.I)
_每 = re.compile(f'\\b(?:for |to |in )?(?:per|every|each|an?|one) (?P<u>(?!{_虛}\\b)[a-z]+)(?P<物>(?: of (?!{_虛}\\b)[a-z]+)?)', re.I)
_連著 = re.compile('\\b(?:per|every|each|for|represents?|stands? for|scale|equals?|corresponds?|needs?|requires?|uses?|serves?|makes?|yields?|shares?|combines?|melts?|apiece|at|across|with|to)\\b', re.I)
_不碰 = re.compile('\\b(?:more|fewer|less|than|twice|half|double|triple|times|extra|additional|another|already|discount|increase[sd]?|decrease[sd]?|off|except|faster|slower|together|both|or|not|no|some|several|few|first|second|third|then|later|remaining|rest|full|empty|minimum|maximum|least|most|average|profit|tax|area|perimeter|per hour)\\b|%|\\bpercent|\\d/\\d', re.I)
_照樣 = re.compile('\\b(?:exchanged?|trade[sd]?|swap(?:s|ped)?) (?:(?:for )?(?:\\d+|each|an?|one)\\b[^.?]*? )?for\\b|\\b(?:at (?:this|that|the same|this same|that same) (?:rate|price|pace)|for every|for each)\\b', re.I)
_買賣 = re.compile('\\b(?:free|coupons?|refund\\w*|returns?|returned|includ\\w+|broken|cancell?ed|charges?|fees?|speed|starts?|every (?:day|week|month|year))\\b', re.I)
_剩 = re.compile('\\b(?:left|remains?|remaining)\\b', re.I)
_泛問 = re.compile('\\b(?:lengths?|long|distances?|far|amounts?|weights?|mass|much|cost|price)\\b', re.I)
from 詞形 import 單 as _單

def _數(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f'{float(x):g}'

def _整(s: str) -> str:
    from 比例的說法 import _寫成數字
    s = _寫成數字(s)
    return re.sub('\\b(\\d+) and (?:a|1) (half|quarter)\\b', lambda m: _數(F(m[1]) + (F(1, 2) if m[2] == 'half' else F(1, 4))), s)

class _量卡:
    份 = False

    def __init__(self, n, u: str, 物: str=''):
        import 換成問的單位
        self.n, self.u = (F(n), _單(u))
        self.單位 = 換成問的單位.倍(self.u, self.u) is not None
        字 = [_單(w) for w in re.findall('[a-z]+', 物.lower()) if w not in ('of', 'the', 'this', 'his', 'her')]
        self.物 = set(字) if self.單位 or 物.strip().startswith('of') else {_單(u), *字}

    def 同(self, 他) -> bool:
        import 文法部件
        import 換成問的單位
        if self.份 or 他.份:
            return bool(self.物 & 他.物)
        if self.單位 and 他.單位:
            return 換成問的單位.倍(self.u, 他.u) is not None and (not (self.物 and 他.物 and (not self.物 & 他.物)))
        if self.單位 or 他.單位:
            return False
        人 = lambda x: '人' in 文法部件.型別(x.u) or x.u == 'serving'
        if self.u == 他.u and self.物 - {self.u} and 他.物 - {他.u} and (not self.物 & 他.物 - {self.u}):
            return False
        return self.u == 他.u or bool(self.物 & 他.物) or (人(self) and 人(他))

    def 換成(self, 他) -> F:
        import 換成問的單位
        return self.n * (F(換成問的單位.倍(self.u, 他.u)) if self.單位 and 他.單位 else 1)

def _抄(s: str) -> list:
    出 = [_量卡(m['錢'], 'dollar') if m['錢'] else _量卡(m['n'], m['u'], '' if m[0][len(m['n'])] == '-' else m['物']) for m in _量.finditer(s)]
    return 出 if len(出) == len(re.findall(_n, s)) else []

def _照重量比(s: str):
    比 = re.findall('\\b(\\d+) ?(?::|to) ?(\\d+)\\b', s)
    名 = re.search('\\bratio of ([a-z]+) to ([a-z]+)\\b', s) or re.search('\\b([a-z]+) and ([a-z]+)\\b', s)
    if len(比) != 1 or not 名 or (not re.search('\\bratio\\b', s)) or (len(re.findall(_n, s)) != 2):
        return ()
    出 = tuple((_量卡(n, 'part', 'of ' + w) for n, w in zip(比[0], 名.groups())))
    for x in 出:
        x.份 = True
    return 出

def _一對(s: str):
    if (比 := _照重量比(s)):
        return 比
    if not _連著.search(s):
        return ()
    量 = _抄(s)
    if len(量) == 2 and re.search('\\b(?:apiece|each)\\.$', s):
        量[0].n = F(1)
    if len(量) == 2 and (not re.search('\\b(?:apiece|each)\\.$', s)):
        甲, 乙 = _量.finditer(s)
        間 = s[甲.end('u') if 甲['u'] else 甲.end():乙.start()]
        if re.search('\\band\\b', 間) or (not _連著.search(間) and (not _每.search(s[:甲.start()])) and (not re.match('(?:For|To|Every|With)\\b', s))):
            return ()
    if len(量) == 1:
        單 = [m for m in _每.finditer(_量.sub('§', s)) if re.search('\\b(?:per|every|each)\\b', m[0], re.I)]
        if len(單) == 1:
            量 = [_量卡(1, 單[0]['u'], 單[0]['物']), *量]
    if len(量) == 2 and (not any((x.單位 for x in 量))) and (共 := (量[0].物 & 量[1].物)) and 量[0].物 - 共 and 量[1].物 - 共:
        for x in 量:
            x.物 -= 共
    return tuple(量) if len(量) == 2 and (not 量[0].同(量[1])) else ()

def _人越多越快(a, b) -> bool:
    import 文法部件
    型 = lambda x: set(文法部件.型別(x.u))
    return any(('時間' in 型(x) and (not y.單位) for x, y in ((a, b), (b, a))))

def _問的(q: str, a, b):
    import 換成問的單位
    字 = [w for w in re.findall('[a-z]+', re.sub('\\bfor \\d.*$', '', _量.sub(' ', q)).lower())]
    單 = [_單(w) for w in 字]
    中 = [x for x in (a, b) if x.物 & set(單) or x.u in 單]
    if len(中) == 2 and len((點 := [x for x in (a, b) if x.物 - {x.u} & set(單)])) == 1:
        return 點[0]
    if len(中) == 2:
        中 = [x for x in 中 if x.單位 and x.u in 單 and (not (x.物 & set(單) and x.u not in 單))]
    if len(中) == 1:
        return 中[0]
    單位們 = [w for w in 單 if 換成問的單位.倍(w, w) is not None]
    對 = [x for x in (a, b) if x.單位 and any((換成問的單位.倍(w, x.u) is not None for w in 單位們))]
    if len(對) == 1:
        return 對[0]
    return '另' if not 中 and (not 單位們) and _泛問.search(q) else None

def _問的單位(字們: list) -> set:
    import 換成問的單位
    return {w for w in 字們 if 換成問的單位.倍(w, w) is not None}

def 換(題: str, 問一題) -> str:
    import 題文正規
    import 換成問的單位
    import 句子成分
    from 概念.閒話 import 每個不一樣
    from 和差的認字 import 問成平句
    句們 = [_整(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if 句們 and (m := re.match('^((?:(?!\\?).)+?)(?:;|,) ((?:how|what) .+\\?)$', 句們[-1])) and (';' in 句們[-1] or re.match('If |When ', m[1])):
        前 = re.sub('^(?:If|When) ', '', m[1])
        句們 = [*句們[:-1], 前[:1].upper() + 前[1:] + '.', m[2][:1].upper() + m[2][1:]]
    句們 = [re.sub('\\b[a-z]+-[a-z]+ (?=[a-z]+)', '', x) for x in 句們]
    句們 = [re.sub('^2 ([a-z]+) (?=appear|are|lie|sit)', 'The \\1 ', x) for x in 句們]
    if not 2 <= len(句們) <= 4:
        return ''
    問 = 句們[-1]
    if (m := re.match('^(?:Keeping .+?|At (?:this|the same) (?:rate|price|speed)), (.+)$', 問)):
        問 = m[1][:1].upper() + m[1][1:]
    問 = 問成平句(問)
    問 = re.sub(f'\\b(?:when|if) ([a-z]+) (?:weighs?|is|measures?) ({_n} [a-z]+)\\?', 'for \\2 of \\1?', 問)
    if not 問.endswith('?') or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    身 = [re.sub('(?i)^all \\w+ are the same size\\.$|^(?:all|each) \\w+ (?:are|is) equal\\.$', '', x) for x in 句們[:-1]]
    身 = [y[:1].upper() + y[1:].rstrip('.') + '.' for x in 身 if x for y in re.split(',? where (?=1 )', re.sub('\\bequal\\b | at first\\b', '', x))]
    身 = [re.sub(' between (?:the )?2 [a-z]+\\b', '', x) for x in 身]
    剩 = _剩.search(問) is not None
    文 = ' '.join([*身, _剩.sub('', 問)])
    if _不碰.search(文) or len({x for x in re.findall('(?<!^)(?<![.?] )\\b[A-Z][a-z]+', 文) if 句子成分.是人名(x)}) > 1:
        return ''
    if any((每個不一樣(s) for s in 身)):
        return ''
    對們 = [(i, p) for i, s in enumerate(身) if (p := _一對(s))]
    if 剩 and len(對們) > 1:
        對們 = [x for x in 對們 if not re.search('\\b(?:has|have|had)\\b', 身[x[0]])]
    if len(對們) != 1:
        return ''
    i, (a, b) = 對們[0]
    import 文法部件
    from 比例的說法 import 後來有動
    if a.份 and 後來有動(身, i):
        return ''
    if re.search('(?i)\\b(?:per|an?|each|every) (?:second|minute|hour|day|week|month|year)\\b', 身[i]):
        return ''
    if re.search('(?i)\\b(?:each|every one) of (?:the |his |her |their |its )?\\d', 身[i]) or any((x.n != 1 and re.search(f'(?i)\\b(?:each|every) {re.escape(_單(x.u))}\\b', 身[i]) for x in (a, b))):
        return ''
    if _人越多越快(a, b) or any(('時間' in 文法部件.型別(x.u) for x in (a, b))) or _買賣.search(文):
        return ''
    照 = _照樣.search(題) is not None
    if not 照 and (1 in (a.n, b.n) or any((x.u == 'dollar' for x in (a, b)))):
        return ''
    問帶 = _抄(問)
    別 = [x for j, s in enumerate(身) if j != i for x in _抄(s)]
    if any((re.search('\\d', s) and (not _抄(s)) for j, s in enumerate(身) if j != i)) or (re.search('\\d', 問) and (not 問帶)):
        return ''
    if 問帶 and (not 剩):
        別 = 問帶
    if (m := re.match('How much ([a-z]+)(?= (?:is|are|was|will|would|does|do|did|should|must)\\b)', 問)) and _單(m[1]) not in {_單(w.lower()) for w in re.findall('[A-Za-z]+', ' '.join(身))} and (not _泛問.search(m[0])) and (m[1] != 'money'):
        return ''
    求 = _問的(問, a, b)
    if 求 is None:
        return ''
    庫 = None
    if 剩:
        別 = [*別, *問帶]
        if 求 == '另' or len(別) != 2:
            return ''
        庫們 = [x for x in 別 if x.同(求)]
        if len(庫們) != 1:
            return ''
        庫 = 庫們[0]
        別 = [x for x in 別 if x is not 庫]
    if len(別) != 1:
        return ''
    給 = 別[0]
    if a.份 and re.search('\\b(?:combined|total|altogether|in all|whole)\\b', 問) or (a.份 and (not 問帶) and (not 剩) and any((re.search(f'\\b{re.escape(w)}', s) for w in (b if a.物 & 給.物 else a).物 for j, s in enumerate(身) if j != i))):
        return ''
    同們 = [x for x in (a, b) if 給.同(x)]
    if len(同們) != 1:
        return ''
    知 = 同們[0]
    另 = b if 知 is a else a
    if 求 not in ('另', 另):
        return ''
    問字 = [_單(w) for w in re.findall('[a-z]+', _量.sub(' ', 問).lower())]
    if not 另.單位 and _問的單位(問字) - {給.u} and (換成問的單位.倍(給.u, 給.u) is not None):
        return ''
    倍 = next((F(r) for w in 問字 if 另.單位 and w != 給.u and ((r := 換成問的單位.倍(另.u, w)) is not None)), F(1))
    甲, 乙, 丙 = (知.n, 另.n * 倍, 給.換成(知))
    通 = 甲.denominator * 乙.denominator
    甲, 乙 = (甲 * 通, 乙 * 通)
    if 甲 % 1 == 0 and (公 := gcd(int(甲), int(乙))) > 1 and (通 > 1):
        甲, 乙 = (甲 / 公, 乙 / 公)
    首 = f'{_數(甲)} pens cost ${_數(乙)}.' if 甲 != 1 else f'Each pen costs ${_數(乙)}.'
    新 = f'{首} How much do {_數(丙)} pens cost?'
    if not 另.單位 and (丙 * 乙 / 甲).denominator != 1:
        return ''
    if 庫 is None:
        return 新
    果 = 問一題(新)
    if 果['判'] != '答':
        return ''
    用 = F(str(果['答']))
    有 = 庫.換成(另) * 倍
    return f'Tom has {_數(有)} dollars. He spends {_數(用)} dollars. How many dollars does he have left?' if 0 < 用 <= 有 else ''
_錢問 = re.compile('\\b(?:how much (?:(?:money|would|will|does|do|did|should|must|it|to|is|are)\\b)|(?:how many|what amount in) (?:dollars|cents) (?:will|would|does|do|did|should|must|is|are)\\b|what (?:would|will|is|does) .*\\b(?:cost|price|pay)|the (?:total )?(?:cost|price))\\b', re.I)
_買 = "(?:\\b|'s )(?:(?:(?:is|are|am) |(?<='s ))(?:buying|getting|purchasing)|will (?:buy|get|need|purchase)|buys?|bought|purchase[sd]?|wants?|needs?|gets?|(?:is|are) being bought)\\b"
_錢不碰 = re.compile('\\b(?:average|mean|each|every|per|apiece|more|less|than|off|discount|sale price|coupons?|free|tax|tip|change|left|profit|save[sd]?|cheaper|additional|extra|shipping|fees?|only (?:has|have)|both|and (?:a|an|\\d+))\\b|%|\\d/\\d', re.I)

def 買幾個(文: str, 位: int) -> bool:
    前 = 文.rfind('. ', 0, 位) + 2 if '. ' in 文[:位] else 0
    句 = 文[前:文.find('.', 位) + 1]
    return re.search(_買, 句) is not None and '$' not in 句 and 文.rstrip().endswith(句.strip())

def 幾個多少(題: str) -> str:
    import 題文正規
    import 文法部件
    if re.search('\\bsame price\\b', 題):
        題 = re.sub('\\b(\\d+) more (?=[a-z])', '\\1 ', re.sub(' at the (?:exact )?same price(?: each)?\\b', '', 題))
    題 = re.sub('\\s?(?:—|;|, so) ?(?=how\\b)', ', ', 題)
    題 = re.sub('\\b(\\d+) (?:identical|matching) (?=[a-z])', '\\1 ', 題)
    題 = re.sub('\\b(\\d+) of (?:those|these|the) (?:same |identical )?(?=[a-z])', '\\1 ', 題)
    照率 = re.search('\\bsame (?:rate|pace|speed)\\b|\\b(?:at|assuming|with) (?:this|that|an?) (?:(?:steady|constant|even|regular) )?(?:rate|pace|speed)\\b', 題, re.I)
    if re.match('How\\b', 題):
        from 整體的幾成 import 問句分開
        題 = 問句分開(題)
    import 拔問
    from 整體的幾成 import 叫算分開, 沒提過的人
    題 = 叫算分開(題)
    題 = re.sub('(?:,? and |(?<=[.?!] )|^)(?:every|each|all(?: the)?|the) [a-z]+ (?:has|have|costs?|are|is)(?: all)? (?:the same(?: price)?|priced the same)[.,]? ?', lambda m: '. ' if m[0].startswith((',', ' and')) else '', 題, flags=re.I)
    題 = re.sub('\\b(\\d+|an?) dozen (?=[a-z])', lambda m: f'{(int(m[1]) * 12 if m[1].isdigit() else 12)} ', re.sub('(?<![$\\d.])\\b(\\d+(?:\\.\\d+)?) dollars?\\b', '$\\1', 題))
    文 = ' '.join((_整(x.strip()) for x in 題文正規.切句(題) if x.strip()))
    if re.search("\\b(?:not|n't|different)\\b|n't\\b", 文):
        return ''
    if 文.count('?') + (not 文.endswith('?') and 拔問.是問(文[文.rfind('. ') + 2:])) != 1 or _錢不碰.search(文):
        return ''
    數們 = list(re.finditer(f'(?P<錢>\\$)?(?P<n>{_n})(?: (?P<u>[a-z]+)(?: of (?P<物>[a-z]+))?)?', 文))
    if len(數們) == 4 and 數們[2][0].strip() == 數們[3][0].strip() and (數們[3].start() > 文.rfind('. ')):
        數們 = [*數們[:2], 數們[3]]
    問頭 = max(文.rfind('. '), -1)
    if len(數們) == 4 and 數們[2].end() <= 問頭 + 1 <= 數們[3].start() and re.search(f'{_買}[^.]*$', 文[:數們[2].start()]):
        數們 = [*數們[:2], 數們[3]]
    if len(數們) != 3:
        return ''
    件 = [m for m in 數們 if not m['錢'] and m['u'] and ('時間' not in 文法部件.型別(_單(m['u'])))]
    餘 = [m for m in 數們 if m not in 件]
    if len(件) != 2 or len(餘) != 1 or _單(件[0]['u']) != _單(件[1]['u']) or (件[0]['物'] and 件[1]['物'] and (_單(件[0]['物']) != _單(件[1]['物']))):
        return ''
    價 = 餘[0]
    if 價.start() > 數們[2].start() - 1 or 數們[2] is 價 or (數們[2].start() < 問頭 and (not 買幾個(文[:問頭 + 1], 數們[2].start()))) or (F(件[0]['n']) in (0, 1)):
        return ''
    間 = 文[min(件[0].end(), 價.end()):max(件[0].start(), 價.start())]
    if re.search('[.?;]', 間):
        return ''
    問 = 文[問頭 + 1:]
    if not re.search('\\b(?:same|this|that) (?:rate|price|pace|speed)\\b', 題) and re.search('(?<!^)(?<![.?] )\\b[A-Z][a-z]+|^[A-Z][a-z]+ (?!\\d)', re.sub('^(?:He|She|They|It|We|I|You)\\b', '', 文[:問頭 + 1])) and 沒提過的人(文[:問頭 + 1], re.sub('\\bif [^?]*|^ ?If [^,]*,', '', 問)):
        return ''
    if 價['錢']:
        if not _錢問.search(問):
            return ''
    else:
        單 = _單(價['u'] or '')
        if re.match(' long\\b', 文[件[0].end():]) and any(('車' in 文法部件.型別(_單(w.lower())) for w in re.findall('[A-Za-z]+', 文[:件[0].start()]))):
            return ''
        if not 照率 or not re.search(f'\\bhow (?:long|much time|many {re.escape(單)}s?)\\b', 問, re.I):
            return ''
        if any(('人' in 文法部件.型別(_單(m['u'])) or re.search('(?:^|[.,?] |\\b(?:[Ii]f|[Ww]hen|for|would|will|do|does|with|take|takes) )$', 文[:件[0].start()]) for m in 件)):
            return ''
    錢 = _數(F(價['n']) * 100) if re.search('\\bcents\\b', 問) and 價['錢'] else 價['n']
    return f"{件[0]['n']} pens cost ${錢}. " + ('How much does each pen cost?' if F(件[1]['n']) == 1 else f"How much do {件[1]['n']} pens cost?")

def 先換(題: str, 問一題) -> str:
    import 兩個在動
    import 單位換算
    身, _, 末 = 題.rstrip().rpartition('. ')
    if re.search('\\bcost\\b', 末) and (not re.search('[$€£¥]|\\b(?:costs?|pr?ices?d?|pays?|paid|sells?|sold|dollars?|cents?|worth|for)\\b', 身)):
        return ''
    if not re.search('\\d', _整(題)) or sum((x[3] == '速' for x in 兩個在動._數們(單位換算.速率全名(題)))) > 1:
        return ''
    return 換(題, 問一題) or 幾個多少(題)

def 買幾送幾(題: str, 問一題) -> str:
    import 題文正規
    from 比例的說法 import _寫成數字
    from 整體的幾成 import 身和問
    題 = re.sub('(?i)\\b(?:at|for|with) no (?:extra |additional )?(?:charge|cost)\\b|\\bon the house\\b', 'free', 題)
    if not re.search('\\bfree\\b', 題, re.I) or re.search("(?i)\\b(?:half|off|discount\\w*|coupons?|tax|tip|shipping|delivery|refund\\w*|returns?|save[sd]?|change|fee|without|second)\\b|%|n't\\b|\\bnot\\b", 題):
        return ''
    題 = re.sub('\\b[A-Z]-(?=[a-z])', '', re.sub('(?i)\\b(buy|get)-', '\\1 ', re.sub('(?i)-(get|free)\\b', ' \\1', 題)))
    前們, 問 = 身和問(題)
    題 = ' '.join([*前們, 問])
    if (m := re.match('^((?:At|In|With|Under) [^.?]+?), ([Hh]ow (?:many|much)\\b[^.?]+\\?)$', 題)):
        題 = f'{m[1]}. {m[2][:1].upper()}{m[2][1:]}'
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 4:
        return ''
    問 = 句們[-1]
    if not re.search('(?i)\\b(?:costs?|pays?|paid|price|spend|spent|amount due|charged?|total|bill)\\b', 問) or re.search('(?i)\\bhow many (?!dollars\\b)', 問):
        return ''
    文 = ' '.join([*句們[:-1], 問])
    文 = re.sub('(?i),? and the offer applies once per (?:complete )?group of \\d+|\\bper (?:complete )?group of \\d+|\\bon every pair\\b', '', 文)
    價 = re.findall('\\$(\\d+(?:\\.\\d+)?)(?= (?:each|apiece|per|an?|for (?:each|every|1)|[a-z]+s)\\b)|\\b(?:[Ee]ach|[Oo]ne|1|[Ee]very) (?:paid |full-price )?[a-z]+(?: of [a-z]+)? (?:costs|is) \\$(\\d+(?:\\.\\d+)?)', 文)
    if len(價) != 1 or 文.count('$') != 1:
        return ''
    價 = 價[0][0] or 價[0][1]
    文 = re.sub('\\$\\d+(?:\\.\\d+)?|\\b1 (?=(?:paid |full-price )?[a-z]+ (?:costs|is) \\$)', '', 文)
    段們 = [x for 句 in 題文正規.切句(文) for x in re.split(', (?=and |with |so )|(?<=[a-z]) and (?=(?:every|each|for every|a|the|gives?) )', 句) if x]
    段們 = [y for x in 段們 for y in re.split(' (?=under (?:an?|the) )', x)]
    免 = [x for x in 段們 if re.search('(?i)\\bfree\\b', x)]
    if len(免) != 1:
        return ''
    免 = 免[0]
    餘 = ' '.join((x for x in 段們 if x is not 免))

    def 幾(問的):
        return str(果['答']) if (果 := 問一題(問的))['判'] == '答' else ''
    送 = re.findall('(?i)(?<![\\d.])(\\d+|an?|another)(?: (?:extra|more|additional))?(?: (?!(?:for|every|each|and|get|buy)\\b)[a-z]+)?(?: (?:is|are|given|for|bottle|item))? free\\b|(?<![\\d.])(\\d+|an?|another) free\\b', 免)
    數 = re.findall('(?<![\\d.])\\d+(?![\\d.]\\d)', 免)
    if len(送) != 1:
        return ''
    送名 = re.search('(?i)\\bfree ([a-z]+)\\b(?! (?:sale|offer|deal|promotion))|\\b([a-z]+) (?:is|are|given|for )? ?free\\b', 免)
    送名 = {_單(w.lower()) for w in (送名[1], 送名[2]) if w} - {'for', 'one', 'get', 'is', 'are', 'given', 'extra', 'more', 'whenever', 'with', 'sale', 'offer', 'deal', 'promotion', 'under', 'when', 'every', 'on'} if 送名 else set()
    if 送名 and (not 送名 <= {_單(w) for w in re.findall('[a-z]+', 餘.lower())}):
        return ''
    送 = 送[0][0] or 送[0][1]
    剛好 = re.search(f'(?i)\\bexactly {送}\\b', 免) is not None
    送 = 送 if 送.isdigit() else '1'
    買 = list(數)
    if 送 in 買 and len(買) > 1 or 剛好:
        買.remove(送)
    if 送 != '1' and (not 剛好) or len(買) != (0 if 剛好 else 1) or (not 剛好 and (not re.search('(?i)\\b(?:buy|bought|purchased?|every|each|paid|whenever)\\b', 免))):
        return ''
    要 = re.findall('(?<![\\d.])\\d+(?:\\.\\d+)?', 餘)
    if len(set(要)) != 1 or not re.search(f'(?<![\\d.]){要[0]} [a-z]', 餘):
        return ''
    付 = 要[0]
    if 剛好:
        付 = 幾(f'Tom has {付} marbles. He gives away {送} marbles. How many marbles does he have left?')
    else:
        輪 = 幾(f'Tom has {買[0]} marbles. He gets 1 more marble. How many marbles does he have now?')
        if not 輪:
            return ''
        if int(付) >= int(輪):
            送的 = 幾(f'There are {付} marbles. Each bag holds {輪} marbles. How many full bags can be filled?')
            付 = 送的 and 幾(f'Tom has {付} marbles. He gives away {送的} marbles. How many marbles does he have left?')
    return f'Each muffin costs ${價}. How much do {付} muffins cost?' if 付 else ''
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(先換(q, lambda x: {'判': '拒', '答': None}) or '（不換）')
