# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 數詞
_n = '\\d+(?:\\.\\d+)?'
_錢 = f'\\$({_n})'
_不碰 = re.compile('\\b(?:more|fewer|less|than|twice|double|triple|times|discount|off|average|percent|ratio|extra|another|already|before|free|refund\\w*|change|buys? back)\\b|%', re.I)
from 詞形 import 單 as _單

def _數(x) -> str:
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else f'{float(x):g}'

def _每種(文: str) -> tuple:
    if (m := re.search(f'(?:The )?(?:price|cost) of (?:each|a|every) [a-z]+ is (?:either )?{_錢} or {_錢}|[Ee]ach (?:[a-z]+ )?(?:costs?|is) either {_錢} or {_錢}', 文)):
        價 = [x for x in m.groups() if x]
        return ([('', F(價[0])), ('', F(價[1]))], 文.replace(m[0], ' '))
    if (m := re.search(f'\\b(?:[Ss]ome|[Pp]art)(?: of (?:them|the [a-z]+))?(?: [a-z]+)? (?:costs?|were|are|sold (?:for|at)|at|for)+ {_錢}(?: each| apiece)?,?(?: and| while|;) (?:the )?(?:others?|rest|remaining ones)(?: (?:costs?|were|are|at|for))* {_錢}(?: each| apiece)?', 文)):
        return ([('', F(m[1])), ('', F(m[2]))], 文.replace(m[0], ' '))
    if (m := re.search(f'\\b(?:[Ee]ach|[Ee]very|[Aa]n?) ([a-z]+) has ({_n}) ([a-z]+),? (?:and|while|but) (?:each|every|an?) ([a-z]+) has ({_n})(?: \\3)?', 文)):
        return ([(m[1], F(m[2])), (m[4], F(m[5]))], 文.replace(m[0], ' '))
    if (m := re.search(f',? (?:(?:all|each|every one)(?: of them)? )(?:is |are |being )?(?:worth|valued at) (?:either )?{_錢} or {_錢}', 文)):
        return ([('', F(m[1])), ('', F(m[2]))], 文.replace(m[0], ' '))
    if (m := re.search(f'\\b({_n})-(wheeled|legged|seat|seater|wheel) and ({_n})-\\2 [a-z]+', 文)):
        return ([(f'{m[1]}-{m[2]}', F(m[1])), (f'{m[3]}-{m[2]}', F(m[3]))], 文.replace(m[0], ' '))
    件 = '(?!(?:some|the|a|an|and|for|at|from|in|to)\\b)[a-z]+'
    if len((ms := [*re.finditer(f'(?:\\$({_n})|\\b(\\d+)-(?:seat|seater|wheel|wheeled|legged|passenger|person|leg|door|string)) ({件}(?: {件})?)', 文)])) == 2 and all((any((_單(w) != w or w in ('mice',) for w in m[3].split())) for m in ms)):
        return ([(m[3], F(m[1] or m[2])) for m in ms], 文.replace(ms[0][0], ' ').replace(ms[1][0], ' '))
    if (m := re.search('\\beither (\\d+) ([a-z]+) or (\\d+) \\2\\b', 文)):
        return ([('', F(m[1])), ('', F(m[3]))], 文.replace(m[0], ' '))
    if (m := re.search(f'\\b([A-Za-z]+) (?:have|with|on) ({_n}) ([a-z]+)(?: each)?,? (?:and|while|but) ([a-z]+) (?:have|with|on) ({_n})(?: \\3)?', 文)):
        return ([(m[1], F(m[2])), (m[4], F(m[5]))], 文.replace(m[0], ' '))
    if (ms := [*re.finditer(f'\\b({_n})-(?:wheeled|legged) ((?:[a-z]+ )?[a-z]+)', 文)]):
        別 = [m for m in re.finditer(f'\\b(?:[Ee]ach|[Ee]very|[Aa]) ((?:[a-z]+ )?[a-z]+) (?:has|rolls on|rides on|uses) ({_n}) wheels', 文)]
        if len(ms) == len(別) == 1:
            return ([(next((w for w in ms[0][2].split() if _單(w) != w), ms[0][2]), F(ms[0][1])), (別[0][1], F(別[0][2]))], 文.replace(ms[0][0], ' ').replace(別[0][0], ' '))
    式 = f'\\b((?!(?:for|and|the|some|at|of)\\b)[A-Za-z]+(?: (?!(?:for|and|the|some|at|of)\\b)[a-z]+)?) (?:(?:is|are|costs?|at|for|worth|priced at|sells? for) )+{_錢}(?: each| apiece| per [a-z]+)?'
    中 = [m for m in re.finditer(式, 文) if m[1].split()[0].lower() not in ('revenue', 'total', 'was', 'were', 'sold', 'pays', 'spends', 'she', 'he', 'it', 'is', 'bill')]
    if len(中) > 2:
        中 = [m for m in 中 if not re.search(' for \\$', m[0])]
    if len(中) == 2:
        文 = 文.replace(中[0][0], ' ').replace(中[1][0], ' ')
        return ([(m[1].lower(), F(m[2])) for m in 中], 文)
    return ([], 文)

def _哪種(字: str, 種: list):
    if (m := re.search(f'{_錢}', 字)):
        中 = [i for i, (_, v) in enumerate(種) if v == F(m[1])]
        return 中[0] if len(中) == 1 else None
    if (m := (re.search('\\b(\\d+)-[a-z]+', 字) or re.match('How many (?:of them |[a-z]+ )?(?:have|has|had) (\\d+) [a-z]+\\?$', 字))):
        中 = [i for i, (_, v) in enumerate(種) if v == F(m[1])]
        return 中[0] if len(中) == 1 else None
    if (m := re.search('\\b(higher|lower|cheaper|expensive|costlier)\\b', 字)):
        值 = [v for _, v in 種]
        return 值.index(min(值) if m[1] in ('lower', 'cheaper') else max(值))
    詞 = [{_單(w) for w in k.split()} for k, _ in 種]
    共 = 詞[0] & 詞[1]
    有 = {_單(w) for w in re.findall('[a-z]+', 字.lower())}
    中 = [i for i, x in enumerate(詞) if x - 共 and x - 共 & 有]
    return 中[0] if len(中) == 1 else None

def _標準(n, t, 種, i: int) -> str:
    return f'A theater sold {_數(n)} tickets for ${_數(t)}. Adult tickets cost ${_數(種[i][1])} and child tickets cost ${_數(種[1 - i][1])}. How many adult tickets were sold?'

def _幾(問一題, 題: str):
    果 = 問一題(題)
    try:
        return F(str(果['答'])) if 果['判'] == '答' else None
    except ValueError:
        return None

def _已知一種(身: list, 問: str, 問一題) -> str:
    if not re.search('(?i)\\bhow many\\b|\\bnumber of\\b', 問):
        return ''
    文 = re.sub(f'\\bthe balance pays for {_錢}[- ]([a-z]+ [a-z]+)', 'and some \\2 at $\\1', ' '.join(身))
    價 = {}
    for m in re.finditer(f'((?:[A-Za-z]+ ){{1,2}})(?:costs?|at|for|are|sells? for) {_錢}(?: each| apiece)?', 文):
        名 = [w for w in m[1].lower().split() if w not in ('some', 'a', 'the', 'and', 'pays', 'of')]
        if 名 and (not {'total', 'charge'} & set(名)):
            價[' '.join(名)] = F(m[2])
    總 = re.findall(f'\\b(?:pays?|paid|spends?|spent|charge of|total of)(?: a total of)? {_錢}(?! each| apiece)', 文)
    if len(價) != 2 or len(總) != 1:
        return ''
    種 = list(價.items())
    知 = [(int(m[1]), _哪種(m[2], 種)) for m in re.finditer('\\b(\\d+) ([a-z]+(?: [a-z]+)?)', re.sub(_錢, ' ', 文)) if _哪種(m[2], 種) is not None]
    知 = list(dict.fromkeys(知))
    求 = _哪種(問, 種)
    if len(知) != 1 or 求 is None or 求 == 知[0][1] or (len(re.findall(_n, 文)) != 4):
        return ''
    花 = _幾(問一題, f'Each pen costs ${_數(種[知[0][1]][1])}. How much do {知[0][0]} pens cost?')
    剩 = 花 is not None and F(總[0]) > 花 and _幾(問一題, f'Tom has {_數(總[0])} dollars. He spends {_數(花)} dollars. How many dollars does he have left?')
    if not 剩 or 剩 % 種[求][1]:
        return ''
    通 = 剩.denominator * 種[求][1].denominator
    return f'Tom has ${_數(剩 * 通)}. Each pen costs ${_數(種[求][1] * 通)}. How many pens can he buy?'

def 換(題: str, 問一題) -> str:
    import 題文正規
    from 概念.每個帶幾 import _每件
    from 和差的認字 import 問成平句
    from 照這樣換 import _整
    句們 = [_整(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 5:
        return ''
    句們 = [re.sub(f'(?<![$\\d.])\\b({_n})[- ]dollars?\\b', '$\\1', x) for x in 句們]
    問 = 問成平句(句們[-1])
    身 = 句們[:-1]
    if (m := re.match('^(?:Given that|If|When) (.+), (how .+)$', 句們[-1])):
        身, 問 = ([*身, m[1][:1].upper() + m[1][1:] + '.'], m[2][:1].upper() + m[2][1:])
    if (m := re.match('^([^?]+); (how .+)$', 句們[-1])):
        身, 問 = ([*身, m[1] + '.'], m[2][:1].upper() + m[2][1:])
    if not re.match('How (?:many|much)\\b', 問) or any((x.endswith('?') for x in 身)) or _不碰.search(' '.join(身 + [問])):
        return ''
    if (新 := _已知一種(身, 問, 問一題)):
        return 新
    走 = None
    末 = 身[-1].rstrip('.')
    if len(身) > 1 and (m := (re.search('\\b(?:sells?|sold|gives? away|loses?) (?:(?:1|one|a) (half|third|quarter|fourth|fifth)|(half)) of (?:the |his |her )?([a-z]+)$', 末) or re.fullmatch('(\\d+) ([a-z]+) (?:leave|left|are sold|are taken away|are removed|run away|escape)', 末))):
        走, 身 = (m.groups(), 身[:-1])
    種, 餘 = _每種(' '.join(身))
    if not 種:
        if not (m := re.search('\\b(?!(?:in|of)\\b)([a-z]+) and ([a-z]+)\\b', 餘)):
            return ''
        部 = next((w for w in re.findall('\\b(?:legs|wheels|feet|arms)\\b', 餘) if all((_每件(_單(k), _單(w)) for k in m.groups()))), '')
        if not 部:
            return ''
        種 = [(k, F(_每件(_單(k), _單(部)))) for k in m.groups()]
    if len(re.findall(_n, 餘)) != 2 or 種[0][1] == 種[1][1]:
        return ''
    if any((x in 餘 for x in (' or some ', 'several'))):
        return ''
    錢 = re.findall(_錢, 餘)
    if len(錢) == 1:
        t, 部 = (F(錢[0]), '錢')
        數 = re.findall('(?<![$\\d.])\\b(\\d+)\\b', re.sub(_錢, ' ', 餘))
    else:
        兩 = [int(x) for x in re.findall(_n, 餘) if x.isdigit()]
        小, 大 = (min((v for _, v in 種)), max((v for _, v in 種)))
        m = re.search('\\b(\\d+) (?:[a-z]+ )?(legs|wheels|feet|arms|seats|doors|strings)\\b', 餘) or re.search('\\b(legs|wheels|feet|arms)\\b[a-z ]*? (?:number|total|is|are|add up to) (\\d+)', 餘)
        if not m and len(兩) == 2 and (小 * min(兩) < max(兩) < 大 * min(兩)):
            m = re.search(f'\\b({max(兩)}) ([a-z]+)', 餘)
        if not m:
            return ''
        t, 部 = (F(m[1]), m[2]) if m[1].isdigit() else (F(m[2]), m[1])
        數 = re.findall('\\b(\\d+)\\b', 餘.replace(m[0], ' '))
    if len(數) != 1:
        return ''
    n = F(數[0])
    if not min((v for _, v in 種)) * n < t < max((v for _, v in 種)) * n:
        return ''
    if len(re.findall('\\b(?:[a-z]+), ([a-z]+),? and ', 餘)) > 0:
        return ''
    問 = 問.replace('’', "'")
    問部 = re.search(f'(?<!have \\d )\\b{部}\\b', 問) is not None if 部 != '錢' else re.search('\\b(?:money|revenue|dollars)\\b|^How much\\b', 問) is not None
    if 走 and len(走) == 2:
        i = _哪種(走[1], 種)
        if i is None:
            return ''
        if 問部 and re.search('\\b(?:remaining|left|remain|rest)\\b', 問) and (_哪種(問, 種) is None):
            return f'Tom has {_數(t)} dollars. He buys {走[0]} pens for {_數(種[i][1])} dollars each. How many dollars does he have left?'
        k = _哪種(問, 種)
        幾 = k is not None and (not 問部) and _幾(問一題, _標準(n, t, 種, k))
        if not 幾 or k != i or F(走[0]) > 幾:
            return ''
        return f'Tom has {_數(幾)} apples. He gives away {走[0]} apples. How many apples does he have left?'
    k = _哪種(問, 種)
    if k is None:
        return ''
    if 走:
        幾 = _幾(問一題, _標準(n, t, 種, k)) if _哪種(走[2], 種) == k and (not 問部) and re.search('\\b(?:remain|left|remaining)\\b', 問) else None
        去 = 幾 and 幾 * 數詞.分數值[走[0] or 走[1]]
        if not 幾 or 去 % 1:
            return ''
        return f'Tom has {_數(幾)} apples. He gives away {數詞.分數值[走[0] or 走[1]]} of the apples. How many apples does he have left?'
    if 問部:
        幾 = _幾(問一題, _標準(n, t, 種, k))
        return f'Each pen costs ${_數(種[k][1])}. How much do {_數(幾)} pens cost?' if 幾 else ''
    return _標準(n, t, 種, k)

def 有比例的(題: str, 問一題) -> str:
    import 題文正規
    from 和差的認字 import 問成平句
    from 照這樣換 import _整
    import 句子成分
    from 量的式子 import _袋, _算, 讀不出
    句們 = [_整(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 3 <= len(句們) <= 6 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    文, 問 = (' '.join(句們[:-1]), 問成平句(句們[-1]))
    倍詞 = '|'.join(數詞.倍數詞)
    比 = [*re.finditer(f'\\b(?:(?P<k>{倍詞})|(?P<n>\\d+) times) as many (?P<甲>[a-z]+)(?: [a-z]+)? as (?P<乙>[a-z]+)\\b|\\b(?P<d>\\d+) (?P<向>more|fewer) (?P<丙>[a-z]+)(?: [a-z]+)? than (?P<丁>[a-z]+)\\b', 文)]
    件 = [*re.finditer('\\b(?P<名>[a-z]+) (?P<器>[a-z]+) (?:of|with|holding|containing|that hold|\\() ?(?P<n>\\d+) (?P<物>[a-z]+)\\b', 文)]
    if len(比) != 1 or len(件) != 2 or 件[0]['名'] == 件[1]['名'] or (件[0]['物'] != 件[1]['物']) or re.search('\\d|\\$', 問):
        return ''
    餘 = 文
    for m in [*比, *件]:
        餘 = 餘.replace(m[0], ' ', 1)
    全 = re.findall('\\b\\d+\\b', 餘)
    每 = {m['名']: F(m['n']) for m in 件}
    m = 比[0]
    甲, 乙 = (m['甲'], m['乙']) if m['甲'] else (m['丙'], m['丁'])
    求 = [k for k in 每 if re.search(f'\\bmany {k}\\b', 問)]
    if len(全) != 1 or not re.search('\\b(?:in all|in total|altogether|total)\\b', 餘, re.I) or len({w for w in re.findall('\\b[A-Z][a-z]+\\b', 文) if 句子成分.是人名(w)}) > 1 or ({甲, 乙} != set(每)) or (len(求) != 1):
        return ''
    算, 共 = (_算(問一題), F(全[0]))
    try:
        if m['甲']:
            倍 = F(數詞.倍數詞[m['k']]) if m['k'] else F(m['n'])
            組 = 算.做('加', 每[乙], 算.做('乘', 每[甲], 倍))
            乙個 = 算.做('除', 共, 組)
            答 = 乙個 if 求[0] == 乙 else 算.做('乘', 乙個, 倍)
        else:
            多, 少 = (甲, 乙) if m['向'] == 'more' else (乙, 甲)
            少個 = 算.做('除', 算.做('減', 共, 算.做('乘', 每[多], F(m['d']))), 算.做('加', 每[多], 每[少]))
            答 = 少個 if 求[0] == 少 else 算.做('加', 少個, F(m['d']))
    except 讀不出:
        return ''
    return _袋(答)

def _同面額(題: str) -> str:
    問 = re.search('\\b[Hh]ow many (\\d+)-(cent|dollar) ([a-z]+)\\b', 題)
    if not 問 or '$' in 題:
        return ''
    價, 幣, 物 = 問.groups()
    if set(re.findall('\\b(cent|dollar)s?\\b', 題)) != {幣}:
        return ''
    文 = re.sub(f'(?<![\\d.])\\b(\\d+) {幣}s?\\b', '$\\1', 題[:問.start()])
    值 = '(?:worth|valued at)'
    選 = re.search(f'\\b{物} {值} either {_錢} or {_錢}\\b', 文)
    合 = re.search(f'\\b\\d+ {物} (?:{值}|for) {_錢}\\b', 文)
    if not 選 or not 合 or 價 not in 選.groups() or (len(re.findall(_錢, 文)) != 3):
        return ''
    return 文[:選.start()] + 物 + ', all ' + 文[選.start() + len(物) + 1:] + 題[問.start():]

def 先換(題: str, 問一題) -> str:
    if ' either ' in 題 and re.search('\\b\\d+-(?:cent|dollar)\\b', 題):
        return 換(新, 問一題) if (新 := _同面額(題)) else ''
    if (新 := 有比例的(題, 問一題)):
        return 新
    return 換(題, 問一題) if re.search('\\$|\\bdollars?\\b|\\b(?:legs|wheels|feet|arms|seats?)\\b|\\d-(?:seat|passenger|person)', 題) else ''
if __name__ == '__main__':
    import sys
    from 描述入口 import 解
    for q in sys.argv[1:]:
        print(先換(q, 解) or '（不換）')
