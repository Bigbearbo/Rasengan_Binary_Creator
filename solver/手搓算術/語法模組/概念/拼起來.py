# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
import 尺寸句 as 法
import 數詞
import 螺旋語 as 語
from 基本.查 import 用處的字
from .圍一圈 import 是長度
_幾 = '|'.join((w for w in 數詞.一到(12) if w != 'one'))
_每 = '|'.join(sorted(用處的字('每一個')))
_條 = f'[\\d./]+ [a-z]+ (?:long|wide|tall|high|deep|on (?:{_每}|a) side)'
_前 = '[\\d./]+[- ][a-z]+ by [\\d./]+[- ][a-z]+'
_不名 = f'(?!(?:an?|the|and|or|of|to|in|on|at|by|with|from|that|which|is|are|measuring|measures?|joined|placed|laid|put|together|along|edge|side|one|no|all|next|without|{_每})\\b)'
_塊 = re.compile(f'(?P<冠>(?i:an?|one|{_幾}|\\d+)) (?:(?:identical|equal|separate|non-overlapping) )?(?:(?P<寬>[\\d./]+)[- ](?P<單>[a-z]+) by (?P<高>[\\d./]+)[- ](?P<單2>[a-z]+) )?(?P<名>{_不名}[a-z]+(?:-[a-z]+)*(?: {_不名}[a-z]+){{0,3}})(?:,? (?:(?P<每>that|which) (?:is|are)(?: (?:{_每}))?|(?:that |which )?(?P<量>measuring|measures?)) (?P<多>{_條}(?: and {_條})?|{_前}))?')
_不影響 = re.compile('(?:,? (?:without (?:any )?overlap(?:ping)?(?: them| [a-z]+ other)?|with no overlap(?:ping)?|with (?:the|its|their) (?:two |three )?(?:parts|pieces|shapes) not overlapping|(?:all )?(?:meeting |touching )?edge to edge|side by side|next to (?:one another|[a-z]+ other)|end to end|(?:laid out|laid|placed|put|joined|glued|set)(?= (?:side|edge|next|end|together))|together|along (?:one|an|a common|a shared) (?:edge|side)|at (?:one|the) end|on (?:a|the) [a-z]+(?: [a-z]+)?)|;? ?(?=\\.$))*\\.$')
_組成的 = '(?:consists? of|(?:is|was) (?:made(?: up)? of|made by (?:placing|putting|joining|gluing|sewing)|composed of|formed (?:from|of|by (?:placing|putting|joining|gluing|sewing))|built (?:from|of)|divided into|split into|put together from))'
_動塊 = '(?:join|attach|connect|glue|sew|put|place|combine|fit)'
_開頭 = [re.compile(x) for x in (f'^(?P<整>(?i:an?|the) [A-Za-z][a-zA-Z-]*(?: [a-z]+){{0,3}}?) {_組成的} ', f'^(?P<誰>[A-Z][a-z]*\\.?(?: [A-Z][a-z]+)?) (?:draws?|drew|builds?|built|makes?|made|creates?|created|forms?|formed) (?P<整>an? [a-zA-Z-]+(?: [a-z]+){{0,3}}?) by (?:joining|attaching|connecting|gluing|sewing|putting|placing|combining|fitting)(?: together)? ', f'^(?P<誰>[A-Z][a-z]*\\.?(?: [A-Z][a-z]+)?) {_動塊}(?:s|es|ed|d)? (?=.* (?:to|and|with) )', f'^To (?:make|build|draw|create|form) (?P<整>an? [a-zA-Z-]+(?: [a-z]+){{0,3}}?), (?P<誰>[A-Z][a-z]+) {_動塊}(?:s|es|ed|d)? (?P<總>(?i:{_幾}) [a-z -]+?) (?:together )?(?:edge to edge|side by side)?: ')]
_一塊 = f'(?i:the|one) [a-z]+(?: [a-z]+){{0,2}}? (?:is|measures) (?:[\\d./]+ [a-z]+ by [\\d./]+ [a-z]+|{_條}(?: and {_條})?)'
_各塊 = re.compile(f'^{_一塊}(?:,? (?:and )?{_一塊})+\\.$')
_下一塊 = re.compile(f'(?:,? (?:and )?)?({_一塊})')
_放著 = re.compile(f'^(?P<塊>(?i:{_幾}) [a-z]+(?: [a-z]+){{1,3}}?) (?:are|were) (?:placed|put|laid|set|joined|glued)(?= (?:next to|side by|edge to|end to|together))')
_接 = re.compile(',? and |, | joined(?: at (?:one|the) end)? to | attached to | (?:to|with) ')

def _是面(名: str) -> bool:
    return any((w.removesuffix('s') in ('square', 'rectangle') or w in ('rectangular', 'shapes') for w in 名.split()))

def 拆(句: str) -> list:
    import 拆兩句
    if ' not ' in 句.replace(' not overlapping', '') or "n't " in 句:
        return []
    if (m := _各塊.match(句)):
        塊們, 起 = ([], 0)
        while (k := _下一塊.match(句, 起)):
            塊們.append([k.span(1)])
            起 = k.end()
        return 拆兩句.寫(句, *塊們)
    if (m := _放著.match(句)):
        return 拆兩句.寫(句, ['There are ', m.span('塊')]) if _是面(m['塊']) and _不影響.match(句, m.end()) else []
    m = next((m for 式 in _開頭 if (m := 式.match(句))), None)
    if not m:
        return []
    塊們, 起 = ([], m.end())
    while (塊 := _塊.match(句, 起)):
        塊們.append(塊)
        起 = 塊.end()
        if not (接 := _接.match(句, 起)) or not _塊.match(句, 接.end()):
            break
        起 = 接.end()
    if not 塊們 or not _不影響.match(句, 起) or (not all((_是面(b['名']) or b['寬'] or b['多'] for b in 塊們))):
        return []
    幾個 = [1 if b['冠'].lower() in ('a', 'an', 'one') else 數詞.一到(12).get(b['冠'].lower()) or int(b['冠']) for b in 塊們]
    if len(塊們) < 2 and 幾個[0] < 2:
        return []
    同名 = {b['名'] for b in 塊們 if sum((c['名'] == b['名'] for c in 塊們)) > 1}
    出, 名們, 序 = ([], [], 數詞.第幾字[1:])
    for i, (b, n) in enumerate(zip(塊們, 幾個)):
        名 = ([f'{序[i]} '] if b['名'] in 同名 else []) + [b.span('名')]
        名們.append([b.span('冠') if n > 1 else 'the', ' ', *名])
        誰 = ['Each ', *名[:-1], (b.start('名'), b.end('名') - 1)] if n > 1 else ['The ', *名]
        if b['寬']:
            出.append([*誰, ' is ', b.span('寬'), ' ', b.span('單'), ' by ', b.span('高'), ' ', b.span('單2')])
        elif b['多']:
            邊 = re.match('[\\d./]+ [a-z]+(?= on )', b['多'])
            出.append([*誰, ' has a side length of ', (b.start('多'), b.start('多') + 邊.end())] if 邊 else [*誰, ' is ', b.span('多')])
    整 = m.groupdict().get('整')
    if 整:
        頭 = re.match('\\S+ (?:[A-Z]-shaped )?', 整).end()
        出 += [['The ', (m.start('整') + 頭, m.end('整')), ' is constructed from ', *名] for 名 in 名們]
    elif not 出 or len(出) < len(塊們):
        return []
    一們 = [('每一個', '1', b.start('冠')) for b in 塊們 if b['冠'].lower() == 'one']
    import 接基本行
    一們 += [('塊數', n['值'], int(n['位'])) for n in 語.取欄(接基本行.基本行(句), '數') if n['值'].isdigit() and n['原字'].isalpha() and (n['原字'].lower() not in ('a', 'an')) and n['位'] and (int(n['位']) >= 起 or 句[:int(n['位'])].endswith(' at '))]
    if m.groupdict().get('總') and 數詞.一到(12)[m['總'].split()[0].lower()] == sum(幾個):
        一們 += [('塊數', str(sum(幾個)), m.start('總'))]
    elif m.groupdict().get('總'):
        return []
    return [(段, 一們 if i == 0 else 連) for i, (段, 連) in enumerate(拆兩句.寫(句, *出))]
_冠名 = "(?P<冠>(?i:an?|the|his|her|their|[A-Z][a-z]+'s)) (?P<名>[a-z]+(?: [a-z]+)?)"
_剪成兩段 = re.compile(f'^{_冠名}(?:,? (?:that (?:is|was) )?(?P<長>[\\d./]+ [a-z]+ long),?)? (?:is|was) (?:cut|sawed|sawn|split|broken|divided|snapped) into (?P<幾>two|2) (?P<段>pieces|parts|sections|segments)\\.$')
_排一排 = re.compile(f'^(?P<幾>(?i:{_幾}|\\d+)) (?P<名>[a-z]+(?: [a-z]+)?s)(?:, (?:{_每}|all) (?P<長>[\\d./]+ [a-z]+ long),)? are (?:laid|placed|put|set|arranged|lined up) (?:end to end )?in an? (?:straight |single )?(?P<排>row|line) with (?:an? )?(?P<隔>[\\d./]+)[- ](?P<單>[a-z]+) (?:[a-z]+ )?(?:gaps?|spaces?) between (?:adjacent|neighboring|the|(?:{_每}) (?:pair of|two)) (?:[a-z]+ )?[a-z]+\\.$')
_被剪掉 = re.compile(f'^(?P<冠>An?|The|His|Her) (?P<長>[\\d./]+[- ][a-z]+)(?:[- ]long)? (?P<名>[a-z]+(?: [a-z]+)?) (?:has|had) (?P<掉>[\\d./]+ [a-z]+) (?:cut|trimmed|snipped|sawed|chopped) (?:off|away)(?: (?:of )?it)?\\.$')
_路 = '(?:an? )?(?P<{0}>[\\d./]+|{1}|one|half an?)[- ](?P<{0}單>[a-z]+)(?: (?P<{0}名>[a-z]+))?'
_接著走 = re.compile(f"^(?P<冠>An?|The) (?P<整>[a-z]+(?: [a-z]+)?) (?:consists? of|is made up of) {_路.format('甲', _幾)},? (?:followed by|and then|and) {_路.format('乙', _幾)}\\.$")
_小方塊 = re.compile(f'^(?P<冠>An?|The) (?P<整>(?:[a-z]+ )?cube) is (?:made(?: up)? of|built (?:from|of)|formed (?:from|of)) unit cubes(?: of side (?P<一>1) (?P<單>[a-z]+))?,? with (?P<幾>\\d+)(?: of them| cubes)? along (?:{_每}) edge\\.$')
_占整條 = re.compile('^(?P<前>The (?P<哪>[a-z]+) [a-z]+) (?:accounts for|makes up|is|takes up) (?P<分>one[- ][a-z]+|an? [a-z]+|half|\\d+/\\d+|[a-z]+[- ][a-z]+s) (?:of )?the (?:original|total|whole|entire|full) length\\.$')
_原來多長 = re.compile('^The original (?P<名>[a-z]+(?: [a-z]+)?) (?:is|was|measured) (?P<長>[\\d./]+ [a-z]+)(?: long)?\\.$')
_幾條各長 = re.compile(f'^(?P<前>(?:{_每})(?: one)? of (?:the |these )?(?:\\d+|[a-z]+) [a-z]+s) measures? (?P<長>[\\d./]+ (?P<單>[a-z]+))\\.$', re.I)
_排成方的 = re.compile(f"^(?P<幾>(?i:{'|'.join(數詞.一到(12))})|\\d+) (?:(?:equal|identical|small) )*(?:square )?(?P<名>[a-z]+)s (?:of side|with sides of|with side length) (?P<長>(?:[\\d./]+|[a-z]+) (?P<單>[a-z]+)) (?:form|make|are (?:laid|arranged|placed|put together)(?: in| into| to form| to make)?) an? (?:(?:large|big|larger|bigger) )?(?:(?P<橫>[a-z]+|\\d+)[- ]by[- ](?P<直>[a-z]+|\\d+) )?square(?: (?:of|with) (?P<橫二>[a-z]+|\\d+) rows and (?P<直二>[a-z]+|\\d+) columns)?(?: without (?:any )?gaps)?\\.$")

def 拼成方的(句: str) -> list:
    import 拆兩句
    if not (m := _排成方的.match(句)) or not 是長度(m['單']):
        return []
    數 = lambda 字: int(字) if 字.isdigit() else 數詞.一到(12).get(字.lower())
    幾們 = [(哪, 數(m[哪])) for 哪 in ('橫', '直', '橫二', '直二') if m[哪]]
    if 幾們 and (len({n for _, n in 幾們}) != 1 or 幾們[0][1] is None or 幾們[0][1] ** 2 != 數(m['幾'])):
        return []
    出 = 拆兩句.寫(句, ['The large square is constructed from ', m.span('幾'), ' ', m.span('名'), 's'], ['Each ', m.span('名'), ' has a side length of ', m.span('長')])
    return [(出[0][0], [*出[0][1], *(('塊數', str(n), m.start(哪)) for 哪, n in 幾們)]), 出[1]]

def 拆長的(句: str) -> list:
    import 拆兩句
    if (m := _剪成兩段.match(句)):
        塊 = lambda 名: m.span(名)
        return 拆兩句.寫(句, *([['The ', 塊('名'), ' is ', 塊('長')]] if m['長'] else []), ['The ', 塊('名'), ' is constructed from ', 塊('幾'), ' ', 塊('段')])
    if (m := _被剪掉.match(句)):
        數 = re.match('[\\d./]+', m['長']).end() + m.start('長')
        return 拆兩句.寫(句, ['The ', m.span('名'), ' is ', (m.start('長'), 數), ' ', (數 + 1, m.end('長')), ' long'], [m.span('掉'), ' are cut off the ', m.span('名')])
    if (m := _幾條各長.match(句)) and 是長度(m['單']):
        return 拆兩句.寫(句, [m.span('前'), ' is ', m.span('長'), ' long'])
    if (m := _排一排.match(句)):
        return 拆兩句.寫(句, *([['Each ', (m.start('名'), m.end('名') - 1), ' is ', m.span('長')]] if m['長'] else []), ['The gap is ', m.span('隔'), ' ', m.span('單'), ' wide'], ['The ', m.span('排'), ' is constructed from ', m.span('幾'), ' ', m.span('名')])
    if (m := _接著走.match(句)) and all((是長度(m[x]) for x in ('甲單', '乙單'))):
        甲名 = m.span('甲名') if m['甲名'] else 'stretch'
        乙名 = m.span('乙名') if m['乙名'] else 甲名
        return 拆兩句.寫(句, ['The first ', 甲名, ' is ', m.span('甲'), ' ', m.span('甲單'), ' long'], ['The second ', 乙名, ' is ', m.span('乙'), ' ', m.span('乙單'), ' long'], *(['The ', m.span('整'), ' is constructed from the ', 序, ' ', 名] for 序, 名 in (('first', 甲名), ('second', 乙名))))
    if (m := _小方塊.match(句)):
        (段, _), = 拆兩句.寫(句, ['The ', m.span('整'), ' has edges of ', m.span('幾'), ' ', m.span('單') if m['單'] else 'units'])
        return [(段, [('塊數', '1', m.start('一'))] if m['一'] else [])]
    return []
_剪幾條 = re.compile(f'^(?:An?|The) [a-z]+(?: [a-z]+)? (?P<動>[a-z]+) (?P<幾>\\d+|[a-z]+) (?P<段>[a-z]+)s of (?P<料>[a-z]+),? (?:(?P<每>(?:{_每}) )|that are |measuring )?(?P<長>[\\d./]+ (?P<單>[a-z]+))(?: long)?(?P<每二>(?: long)? (?:{_每}))?\\.$')

def 各長幾條(句: str, 帳) -> list:
    import 拆兩句
    import 詞形
    from 基本.查 import 動作類
    from .接和剪 import 是在剪
    if 帳.事實 or not (m := _剪幾條.match(句)) or (not (動作類((原 := (詞形.動詞原形(m['動']) or m['動']))) in ('有', '做出', '用錢換進來') or 是在剪(原))) or (not (m['每'] or m['每二'])) or (not 是長度(m['單'])):
        return []
    return 拆兩句.寫(句, ['There are ', m.span('幾'), ' pieces of ', m.span('料')], ['Each piece is ', m.span('長'), ' long'])

def 剪下來的(句: str, 帳) -> list:
    import 拆兩句
    整們 = {f[3] for f in 帳.事實 if f[0] == '佔' and f[5] == '一部分' and (f[3] in 帳.提過)}
    if len(整們) != 1:
        return []
    名 = 帳.提過[min(整們)].字
    if (m := _原來多長.match(句)) and m['名'].split()[-1] == 名.split()[-1]:
        return 拆兩句.寫(句, ['The ', m.span('名'), ' is ', m.span('長'), ' long'])
    if (m := _占整條.match(句)):
        值 = _幾分之幾(m['分'])
        if 值 and 0 < 值 < 1:
            (段, _), = 拆兩句.寫(句, [m.span('前'), f' is {值} as long as the {名}'])
            return [(段, [('分', str(值), m.start('分'))])]
    return []

def _幾分之幾(字: str):
    if '/' in 字:
        return Fraction(字)
    甲, _, 乙 = 字.replace('-', ' ').rpartition(' ')
    上, 下 = ((數詞.一到(12) | {'a': 1, 'an': 1, '': 1}).get(甲), 數詞.分母字.get(乙))
    return Fraction(上, 下) if 上 and 下 else None
_組成 = re.compile(f'The (?P<整>[a-z]+(?:[ -][a-z]+)*?) is constructed from (?P<幾>the|{_幾}|\\d+) (?P<塊>[a-z]+(?:[ -][a-z]+)*)\\.')

def 組成(句: str) -> tuple | None:
    m = _組成.fullmatch(句)
    return (m.span('整'), m.span('塊'), None if m['幾'] == 'the' else m.start('幾')) if m else None
_合 = '|'.join(sorted(用處的字('說加起來')))
_圈字 = '|'.join((w for w, 種 in 法.說尺寸的字('屬').items() if 種 == '周長' and ' ' not in w))
_固定問法 = [(re.compile(x), 種) for x, 種 in ((f'The outer (?:{_圈字}) is x (?P<單>[a-z]+) long\\.', '周長'), (f'The (?:(?:{_合}) )?length of the (?:outer )?(?:{_圈字})(?: in (?P<單前>[a-z]+))? is x(?: (?P<單>[a-z]+))?\\.', '周長'), ('The remaining area(?: in (?P<單前>square [a-z]+))? is x\\.(?P<單>)', '剩面積'), (f'The (?:(?:{_合}) )?area of the (?:bottom|base) and (?:the |its |all )?(?P<四>four|4)? ?(?:side )?(?:walls|sides)(?: (?:in total|combined|together))?(?: in (?P<單前>square [a-z]+))? is x(?: (?P<單>square [a-z]+))?\\.', '沒蓋面積'))]

def 固定問法(句: str) -> tuple | None:
    for 式, 種 in _固定問法:
        if (m := 式.fullmatch(句)):
            g = m.groupdict()
            return (種, next((m.span(k) for k in ('單', '單前') if g.get(k)), None), m.start('四') if g.get('四') else None)
    return None

def 全部(行們: list) -> tuple | None:
    詞, 角, 數們 = ({d['號']: d for d in 語.取欄(行們, '詞')}, 語.取欄(行們, '角'), 語.取欄(行們, '數'))
    頭 = [x for x, d in 詞.items() if 法.說尺寸的字('屬').get(d['原形']) in ('面積', '體積') and any((r['誰'] == x and r['角色'] == '主' for r in 角))]
    if not 頭 and len((長 := [x for x, d in 詞.items() if d['原形'] in ('length', 'distance') and any((r['誰'] == x and r['角色'] == '主' for r in 角))])) == 1:
        頭 = 長
    if any((d['原形'] != 'be' for d in 語.取欄(行們, '動'))):
        return None
    if len(頭) != 1 or [n['值'] for n in 數們] != ['x'] or any((r['號'] == 頭[0] for r in 角)):
        return None
    修 = {m['修'].lower() for m in 語.取欄(行們, '修') if m['號'] == 頭[0]}
    單 = [d for x, d in 詞.items() if x != 頭[0]]
    if not 修 or 修 - {*用處的字('說加起來')} or len(單) > 1 or (單 and 單[0]['型別'] != '度量'):
        return None
    return (法.說尺寸的字('屬').get(詞[頭[0]]['原形'], '長'), 單[0] if 單 else None)
