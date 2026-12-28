# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 動作類, 用處的字
_不歸 = (None, '不歸它', [])
_n = '\\$?\\d+(?:\\.\\d+)?'
_名 = '[A-Z][a-z]+'

def _說(話: str) -> tuple:
    from 事實種類 import 題目沒說
    return (None, 題目沒說(話), [])

def _分得開(物: str) -> bool:
    import 事實旁路
    import 文法部件
    import 詞形
    幹 = 詞形.幹(物.lower()) or 物.lower()
    return 幹 in 事實旁路._可分詞 or bool({'錢', '度量', '時間', '容器'} & set(文法部件.型別(幹)))
_暗示 = re.compile('\\b(?:equal(?:ly)?|evenly|same|half|halves|twice|doubles?|triples?|times|each|every|rest|remaining|(?:third|quarter|fourth|fifth|sixth|eighth|tenth)s?|average|dozen|couple|pair|none|no|zero|both|as (?:many|much))\\b', re.I)
_總 = re.compile('\\b(?:together|altogether|in all|in total|total(?: of)?|combined)\\b', re.I)
_幾 = '(?:some|several|many|a few|an? (?:handful|pile|bunch|number|lot|group) of|lots of)'

def _寫數(s: str) -> str:
    from 比例的說法 import _寫成數字
    return _寫成數字(s)

def _數們(s: str) -> list:
    return re.findall('\\d+(?:\\.\\d+)?', s)

def _不是一種(字: str, 物: str) -> bool:
    from 常識 import 集合
    import 文法部件
    return 集合.屬於(字, 物)['值'] == 0 and (not ('人' in 文法部件.型別(字) and '人' in 文法部件.型別(物)))

def 答(題: str) -> tuple:
    import 題文正規
    from 比例的說法 import _寫成數字
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if not 2 <= len(句們) <= 4 or not 句們[-1].endswith('?') or any((x.endswith('?') for x in 句們[:-1])):
        return _不歸
    身, 問 = (句們[:-1], 句們[-1])
    return next((x for 做 in (_比例, _和差, _混合, _機率) if (x := 做(' '.join(身), 問))), _不歸)

def _比例(文: str, 問: str):
    import 比例的說法 as 比
    if not re.match('How (?:many|much)\\b', 問) or _數們(問) or re.search('\\b(?:least|smallest|fewest|possible|for every|fraction|ratio)\\b', 問):
        return None
    新 = 比.照題(f'{文} {問}')
    if (m := re.match('^(?:There are (\\d+) ([a-z]+)\\. The ratio of .+ is ([\\d:]+)\\.|.+ share (\\d+) ([a-z]+) in the ratio ([\\d:]+)\\.)', 新)) and (not _分得開(m[2] or m[5])):
        n, 物, 幾比幾 = (int(m[1] or m[4]), m[2] or m[5], m[3] or m[6])
        if n % sum(map(int, 幾比幾.split(':'))):
            return _說(f'{n} 個 {物} 照 {幾比幾} 分，分不成整數個，題目的數對不起來')
    import 比例的認字 as 認
    if (種 := 認.種們(文)) and len(種[2]) == len(種[0]) + 1 and (len(種[1]) == len(種[0])) and (not re.search('\\b(?:rest|remaining|then|after|added)\\b', 文)):
        字們 = lambda x: {比._單(w) for w in re.findall('[a-z]+', x.lower())}
        說 = [字們(認._收名(x, 種[0])) for x in 種[1]]
        特 = set().union(*說) - set.intersection(*說)
        沒 = [y for x in 種[2] if not 字們((y := 認._收名(x, 種[0]))) & 特]
        if len(沒) == 1 and len(_數們(文.replace(種[3], ''))) <= 1:
            return _說(f"題目只說另外幾種的比是 {種[3].replace(' ', '')}，沒說 {沒[0]} 占多少")
    if 種 and len(種[1]) == len(種[0]) and (len(_數們((餘 := 文.replace(種[3], '')))) == 1):
        物 = next((w for w in re.search('\\d+((?: [a-z]+){0,3})', 餘)[1].split() if 比._單(w) != w), '')
        頭 = {比._單(認._收名(x, 種[0]).split()[-1].lower()) for x in 種[1]}
        if len(頭) == 1 and 物 and (not _分得開(物)) and _不是一種((某 := next(iter(頭))), 比._單(物)):
            return _說(f'題目只說有幾個 {物}，沒說 {比._複(某)} 一共有幾個')
    if _總.search(問):
        return None
    文 = re.sub('^\\d (?:[a-z]+ ){0,2}[a-z]+(?= (?:shared?|split|divided?)\\b|, |—)', 'They', 文)
    比們 = re.findall('\\d+(?: ?: ?\\d+| to \\d+)+', 文)
    if len(比們) == 1 and re.search('\\bratio\\b', 文) and (not _數們(文.replace(比們[0], ''))) and (not _暗示.search(f'{文} {問}')):
        return _說(f"題目只說比是 {比們[0].replace(' to ', ':').replace(' ', '')}，沒說一共有幾個")
    分 = re.search('\\b(?:shared?|split(?:s|ting)?|divided?s?)\\b', 文, re.I)
    if 分 and len(_數們(文)) == 1 and (not re.search('\\b(?:equal(?:ly)?|evenly|same|half|twice|times|than)\\b', f'{文} {問}')):
        if re.search('\\b(?:unevenly|unequally|according to|based on|depending on|in proportion to|in the (?:same )?ratio of (?:their|the))\\b', 文):
            return _說('題目沒說照什麼比例分')
        if (m := re.match(f'^(?:{_n}(?: [a-z]+)? (?:is|are|was|were) (?:shared|split|divided) (?:between|among) (?P<列>{_名}(?:, {_名})*,? and {_名})|(?P<列二>{_名}(?:, {_名})*,? and {_名}) (?:share|split|divide)d? {_n}(?: [a-z]+)?)\\.$', 文)):
            們 = 比._切列(m['列'] or m['列二'])
            if len([x for x in 們 if re.search(f'\\b{x}\\b', 問)]) == 1:
                return _說(f"題目沒說 {' 和 '.join(們)} 怎麼分")
    return None

def _量什麼(字: str) -> str:
    import 單位換算
    import 詞形
    u = 單位換算.單位(詞形.幹(字.lower()) or 字.lower())
    return u.dim[:2] if u else ''

def _和差(文: str, 問: str):
    import 句子成分
    import 和差的說法
    if (m := re.match('^Ann and Ben have (\\d+) ([a-z]+) in all\\. Ann has (\\d+) more ', 和差的說法.照題(f'{文} {問}'))):
        if (int(m[1]) - int(m[3])) % 2 and (not _分得開(m[2])):
            return _說(f'一共 {m[1]} 個 {m[2]}、差 {m[3]} 個，分不成整數個，題目的數對不起來')
        return None
    if (三 := _三個人(文, 問)):
        return 三
    if len(_數們(文)) != 1 or set(_數們(問)) - {'2'} or _暗示.search(f'{文} {問}') or (not re.match(f"How (?!(?:many |much )?(?:{'|'.join(和差的說法._向())})\\b)(?:many|much|old|tall|long|heavy|far|high)\\b", 問)) or re.search('\\b(?:than|left|now|ago)\\b', 問):
        return None
    們 = list(dict.fromkeys((x for x in re.findall('[A-Z][a-z]+', 文) if 句子成分.是人名(x))))
    問合 = _總.search(問) is not None
    if len(們) != 2 or (not 問合 and len([x for x in 們 if re.search(f'\\b{x}\\b', 問)]) != 1):
        return None
    甲, 乙 = 們
    一共處 = _總.search(文)
    一共 = 一共處 and (not 問合) and re.search(f'\\b{甲} and (?:[A-Z][a-z]+\\.? )?{乙}\\b', 文)
    if 一共 and 一共.start() < 一共處.start() and (一共處[0].lower() in 用處的字('一起做')) and ({'移動', '長度'} <= {y for w in 文[一共.end():一共處.start()].split() for y in (動作類(w), _量什麼(w))}):
        return None
    if 一共 and re.search(f'\\b(?:{甲}|{乙}) [a-z]+ (?:more|fewer|less) (?:[a-z]+ )?than (?:{甲}|{乙})\\b', 文):
        return _說(f'題目只說 {甲} 和 {乙} 一共多少、誰比較多，沒說差多少')
    if re.search('\\bthan\\b', 文):
        if re.search(f'\\b{甲}\\b.*\\d.*\\bthan\\b.*\\b{乙}\\b', 文) and (not _總.search(文)):
            return _說(f'題目只說 {甲} 和 {乙} 差多少，沒說其中一個是多少')
        return None
    if 一共:
        return _說(f'題目只說 {甲} 和 {乙} 一共多少，沒說各是多少')
    return None

def _三個人(文: str, 問: str):
    import 句子成分
    段 = [x for x in re.split('(?<=\\.) |; |(?<=[a-z]), and (?=[A-Z][a-z]+ [a-z]+ \\S*\\d[^.]* than )', 文) if x]
    if len(段) != 2 or [len(_數們(x)) for x in 段] != [1, 1] or _數們(問) or _暗示.search(f'{文} {問}') or _總.search(問) or (not re.match('How (?:many|much)\\b(?! (?:more|fewer|less)\\b)', 問)) or re.search('\\b(?:than|left|now)\\b', 問):
        return None
    共 = [x for x in 段 if _總.search(x) and ' than ' not in x]
    差 = [x for x in 段 if re.search('\\d+ (?:[a-z]+ )?(?:more|fewer|less)\\b.* than [A-Z]', x) and (not _總.search(x))]
    名 = lambda t: list(dict.fromkeys((x for x in re.findall('[A-Z][a-z]+', t) if 句子成分.是人名(x))))
    if len(共) != 1 or len(差) != 1 or (not 2 <= len(名(共[0])) <= 3) or (len(名(差[0])) != 2) or (not re.search('[A-Z][a-z]+,? and [A-Z][a-z]+', 共[0])):
        return None
    們 = list(dict.fromkeys([*名(共[0]), *名(差[0])]))
    if len(們) != 3 or len([x for x in 們 if re.search(f'\\b{x}\\b', 問)]) != 1:
        return None
    return _說(f"題目只說 {' 和 '.join(名(共[0]))} 一共多少、{' 和 '.join(名(差[0]))} 差多少，三個人還少一個條件")
_另一種 = ('a', 'an', 'another', 'different', 'second', 'stronger', 'weaker')
_缺量成 = re.compile(f'\\b(?:an?|some|the)(?: [a-z]+ of)?(?: an?)? (?P<p>{_n})% (?P<料>[a-z]+(?: [a-z]+)?)')
_缺量價 = re.compile(f'\\b(?P<料>(?!(?:mixes|blends|combines|with|and|of|the|an?)\\b)[a-z]+(?: (?!(?:with|and|at|worth|costing|priced|that)\\b)[a-z]+){{0,2}}) (?:at|costing|worth|priced at|that costs?|selling for) \\$(?P<p>{_n}) (?:per|a|an) (?P<u>[a-z]+)')

def _混合(文: str, 問: str):
    import 混合的說法 as 混
    if _暗示.search(re.sub('\\beach\\b', '', 文)) or not any((混._是混(w) or w in ('into', 'stirs', 'stirred') for w in re.findall('[a-z]+', 文))):
        return None
    文 = re.sub('\\$(\\d+(?:\\.\\d+)?)-per-([a-z]+) ([a-z]+(?: (?!with\\b|and\\b|to\\b)[a-z]+)?)', '\\3 at $\\1 per \\2', 文)
    文 = re.sub('\\b(an?) (\\d+)/(\\d+) (?=[a-z]+ [a-z]+)', lambda m: f'{m[1]} {float(100 * int(m[2]) / int(m[3])):g}% ', 文)
    文 = re.sub('(?<=\\d) percent\\b', '%', 文)
    幾成 = re.search('\\b(?:percent|percentage|concentration|fraction)\\b', 問)
    單價 = re.search('\\b(?:price|cost|costs|worth)\\b', 問) and re.search('\\b(?:per|a|an|1|each) [a-z]+\\b', 問)
    if not (幾成 or 單價) or [x for x in _數們(問) if x != '1']:
        return None
    骨, 份 = 混._份們(re.sub('(?<=\\d )([a-z]+ of )([A-Z][a-z]+)(?= [a-z]+)', lambda m: m[1] + m[2].lower(), 文))
    種 = [d['種'] for d in 份]
    if 幾成:
        另 = [d for d in 份 if d['種'] == '光' and re.match(f"(?:{'|'.join(_另一種[2:])}|an? (?:{'|'.join(_另一種[3:])}))\\b", d['料'])]
        if (m := re.search(f'\\b{_n} [a-z]+ of (?:another|an? (?:different|second|stronger|weaker)) (?P<料>[a-z]+)', 骨)) and 種 == ['成'] and (len(_數們(骨)) == 1):
            return _說(f"題目沒說另一份的 {m['料']} 占幾成")
        if len(另) == 1 and sorted(種) == ['光', '成'] and (not _數們(骨)):
            return _說(f"題目沒說另一份的 {next((x for x in 另[0]['料'].split() if x not in _另一種))} 占幾成")
        if (缺 := list(_缺量成.finditer(骨))) and len(缺) == 1 and (種 == ['成']) and (_數們(骨) == [缺[0]['p']]):
            return _說(f"題目沒說 {缺[0]['p']}% 的那份有多少")
        if len(缺) == 2 and (not 種) and (_數們(骨) == [d['p'] for d in 缺]):
            return _說(f"題目沒說 {缺[0]['料'].split()[0]} 的那兩份各有多少")
        if 種 == ['成'] and (not _數們(骨)) and (m := re.match('^(?:Some )?(?:[Pp]ure |[Pp]lain )?(?P<料>[A-Za-z]+) (?:is|was) (?P<動>[a-z]+) (?:to|into|with) §\\.$', 骨)) and 混._是混(m['動']):
            return _說(f"題目沒說 {m['料'].lower()} 加了多少")
        return None
    缺 = list(_缺量價.finditer(骨))
    if 缺 and len(缺) + 種.count('價') == 2 and (len(種) == 種.count('價')) and (_數們(骨) == [d['p'] for d in 缺]):
        return _說(f"題目沒說 {' 和 '.join((d['料'] for d in 缺))} {('各' if len(缺) > 1 else '')}用了多少")
    if sorted(種) == ['價', '光'] and (not _數們(骨)) and ('water' not in (料 := next((d for d in 份 if d['種'] == '光'))['料'])):
        return _說(f'題目沒說 {料} 多少錢')
    return None

def _機率(文: str, 問: str):
    import 抽的說法 as 抽
    if not re.search(f'\\b(?:{抽._機率})\\b', 問):
        return None
    前, 後 = 抽._問法(問)
    句們 = [x for x in re.split('(?<=\\.) ', f'{文} {前}'.strip()) if x and (not 抽._抽句(x)) and (not re.match('^(?:If )?[A-Z][a-z]* (?:[a-z]+ )?(?:1|one|an?) [a-z]+(?: (?:at random|randomly|without looking))+\\.$', x))]
    if len(句們) != 1 or _暗示.search(re.sub('\\bno\\b', '', 句們[0])):
        return None
    s = 句們[0].rstrip('.')
    import 抽的認字
    抽的 = {抽._單(一[0]) for x in re.split('(?<=\\.) ', f'{文} {前}'.strip()) if (一 := 抽._抽句(x)) and 一[0]} - {'one', ''}
    裝 = 抽的認字._裝(_寫數(s))
    if len(抽的) == 1 and 裝 and (裝[0][0] != '全'):
        物 = next(iter(抽的))
        不是 = [w[-1] for _, w in 裝 if w[-1] != 物 and _不是一種(w[-1], 物)]
        if 不是 and len(不是) < len(裝):
            return _說(f"抽的是 {物}，可是裡面的 {'、'.join(map(抽._複, 不是))} 不是 {物}，題目說不清楚")
    if (m := (re.match('^An empty [a-z]+(?: (?:has|contains|holds) (?:0|no) (?P<物>[a-z]+))?$', s) or re.match('^An? [a-z]+ (?:has|contains|holds) (?:0|no) (?P<物>[a-z]+)$', s))):
        return _說(f"裡面一個 {m['物'] or '東西'} 都沒有，抽不到")
    if re.search('\\bno\\b', s):
        return None
    問的 = {抽._單(w) for w in re.findall('[a-z]+', 後)}
    if (m := (re.search('(?:\\b(?:holds?|has|have|contains?|includes?)|\\bthere are|^There are) (?P<列>[^:]+)$', s) or re.match('^(?P<列>[^:]+?) (?:are|is|were) (?:[a-z]+ )?(?:in|inside|into) an? [a-z]+$', s))):
        項 = [re.match(f'^(?:(?P<n>\\d+)|(?P<些>{_幾})) (?P<樣>[a-z]+)(?P<後>(?: [a-z]+){{0,3}})$', x.strip()) for x in re.split(',? and |, ', m['列'])]
        if len(項) > 1 and all(項):
            少 = [x['樣'] for x in 項 if x['些']]
            樣們 = [抽._單(x['樣']) for x in 項]
            物 = 抽._單((項[-1]['後'].split() or [''])[-1])
            if 少 and len(少) < len(項) and (len(set(樣們)) == len(樣們)) and 物 and (物 not in 樣們) and (問的 & set(樣們)) and (_數們(s) == [x['n'] for x in 項 if x['n']]):
                return _說(f"題目沒說 {' 和 '.join(少)} 的有幾個")
    if (m := re.search(f'\\b(?P<n>\\d+) (?P<物>[a-z]+(?: [a-z]+)?)(?: in an? [a-z]+(?: [a-z]+)?)?,? (?:(?:that|which) are(?: either)?|made up of|consisting of|including|has|have|in \\d+ (?:different )?colors:|in|some) (?P<列>(?:some )?[a-z]+(?: [a-z]+)?(?:, (?:some )?[a-z]+)*,? (?:and|or) (?:some )?[a-z]+(?: [a-z]+)?)$', s)):
        們 = [re.sub('^some ', '', x.strip()).split()[0] for x in re.split(',? and |,? or |, ', m['列']) if x.strip()]
        if len(們) > 1 and 問的 & {抽._單(x) for x in 們} and (not re.search('\\d', m['列'])) and (not {抽._單(w) for w in m['物'].split()} & {抽._單(x) for x in 們}):
            return _說(f"題目只說一共 {m['n']} 個，沒說 {' 和 '.join(們)} 各有幾個")
    elif (m := re.match('^An? [a-z]+ (?:has|contains|holds) (?P<n>\\d+) (?P<列>[a-z]+ and [a-z]+) (?P<物>[a-z]+)$', s)) and 問的 & {抽._單(x) for x in m['列'].split(' and ')}:
        return _說(f"題目只說一共 {m['n']} 個，沒說 {m['列'].replace(' and ', ' 和 ')} 各有幾個")
    return None
