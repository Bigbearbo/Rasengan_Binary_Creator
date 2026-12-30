# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_不碰 = re.compile('\\b(?:after|before|then|later|joined?|leaves?|left|added|adds?|removed?|each|every|per|if|when|twice|half|times|another|also|remaining|rest|equal(?:ly)?|same|cost|costs|area|perimeter|length|width|not|no|at least|at most|about|over|than|increased?|decreased?|some|several|few)\\b|\\$|%', re.I)
_比 = re.compile('\\b\\d+(?: ?: ?\\d+)+\\b|\\b\\d+(?: to \\d+)+\\b')
_樣 = '\\b(?:(?:the|a|an) )?[A-Za-z][a-z]+(?: [a-z]+)?'

def _列們(s: str) -> list:
    from 比例的說法 import _切列
    return [_切列(re.sub(' to ', ' and ', m[0])) for m in re.finditer(f'{_樣}(?:, {_樣})*,? and {_樣}|(?<=ratio of ){_樣}(?: to {_樣})+', s)]

def 種們(文: str) -> tuple:
    比們 = _比.findall(文)
    if len(比們) != 1 or 'ratio' not in 文:
        return ()
    比 = [int(x) for x in re.findall('\\d+', 比們[0])]
    句 = next((s for s in re.split('(?<=\\.) ', 文) if 比們[0] in s))
    列們 = [x for x in _列們(句) if len(x) == len(比)]
    全列 = max((x for x in _列們(文)), key=len, default=[])
    return (比, 列們[-1] if 列們 else [], 全列, 比們[0])

def _收名(x: str, 比: list) -> str:
    import 比例的說法 as 舊
    import 詞形
    詞 = x.split()
    while len(詞) > 1 and (詞[0] in ('from', 'of', 'with', 'in', 'uses', 'has', 'holds', 'contains', 'displays', 'by', 'for', 'mixes', 'has', 'into', 'between', 'among', 'on', 'his', 'her') or (詞[0].islower() and 詞形.動詞原形(詞[0]) and (詞形.動詞原形(詞[0]) != 詞[0]) and (not 詞[0].endswith('ed')))):
        詞 = 詞[1:]
    while len(詞) > 1 and (詞[-1] in ('in', 'at', 'on', 'for', 'to', 'of', 'with', 'from', 'into', 'is', 'are', 'was', 'were') or (not re.search('[A-Z]', 詞[0]) and 詞[-1] in ('used', 'mixed', 'shared', 'split', 'divided'))):
        詞 = 詞[:-1]
    if len(詞) == 2 and 詞[0][:1].isupper() and 詞[1].islower() and (舊._是人名(詞[0]) or 詞形.動詞原形(詞[1]) not in ('', None, 詞[1])):
        詞 = 詞[:1]
    return ' '.join(詞)

def _裝得下(名: list, 物: str) -> bool:
    from 常識 import 集合
    import 文法部件
    import 比例的說法 as 舊
    頭 = {舊._單(x.split()[-1]) for x in 名}
    w = 舊._單(物)
    if any(('分割' in 集合.屬於(h, w)['句'] for h in 頭)):
        return False
    return 頭 == {w} or bool({'度量', '單位', '容器', '錢'} & {*文法部件.型別(w)}) or all((h == w or 集合.屬於(h, w)['值'] == 1 or ('人' in 文法部件.型別(h) and '人' in 文法部件.型別(w)) for h in 頭))

def _兩種單位(文: str, 問: str) -> bool:
    import 文法部件
    import 詞形
    幾種 = lambda x: {詞形.幹(w) for w in re.findall('\\b(?:\\d+|[Hh]ow many) ([a-z]+) of\\b', x) if {'度量', '單位', '容器'} & {*文法部件.型別(詞形.幹(w))}}
    a, b = (幾種(文), 幾種(問))
    return bool(a and b and (not a & b))

def _差幾個(文: str, 問: str) -> str:
    比們 = _比.findall(文)
    差 = re.findall('([A-Z][a-z]+) [a-z]+ (\\d+) (more|fewer|less) [a-z ]*?than ([A-Z][a-z]+)', 文)
    if len(比們) != 1 or len(差) != 1 or 'ratio' not in 文 or (len(re.findall('\\d+', 文.replace(比們[0], ''))) != 1):
        return ''
    甲, d, 向, 乙 = 差[0]
    比 = [int(x) for x in re.findall('\\d+', 比們[0])]
    前 = re.search('([A-Z][a-z]+) and ([A-Z][a-z]+)', 文)
    問到 = [x for x in (甲, 乙) if re.search(f'\\b{x}\\b', 問)]
    if len(比) != 2 or not 前 or {前[1], 前[2]} != {甲, 乙} or (len(問到) != 1) or (not re.match('How many [a-z]+(?: [a-z]+)? (?:does|did|do)\\b', 問)) or _不碰.search(re.sub('\\d+ (?:more|fewer|less)\\b|\\bthan\\b', '', 文)):
        return ''
    色 = {前[1]: 'red', 前[2]: 'blue'}
    多, 少 = (甲, 乙) if 向 == 'more' else (乙, 甲)
    return f'The ratio of red marbles to blue marbles is {比[0]}:{比[1]}. There are {d} more {色[多]} marbles than {色[少]} marbles. How many {色[問到[0]]} marbles are there?'

def _切幾段(文: str, 問: str) -> str:
    比們 = _比.findall(文)
    if len(比們) != 1 or 'ratio' not in 文 or (not re.search('\\b(?:2|3) (?:pieces|parts|sections)\\b', 文)):
        return ''
    數 = re.findall('(\\d+)[- ]([a-z]+)', re.sub('\\b(?:2|3) (?:pieces|parts|sections)\\b', '', 文.replace(比們[0], '')))
    比 = [int(x) for x in re.findall('\\d+', 比們[0])]
    q = re.search('\\b(shorter|smaller|shortest|smallest|longer|larger|bigger|longest|largest)\\b (?:piece|part|section)\\b', 問)
    if len(數) != 1 or not q or len(set(比)) != len(比) or (not re.match('(?:How long is|What is the length of|How many [a-z]+ (?:long )?(?:is|are in)) the ', 問)) or _不碰.search(re.sub('\\b(?:length|long)\\b', '', 文)):
        return ''
    i = 比.index(min(比) if q[1] in ('shorter', 'smaller', 'shortest', 'smallest') else max(比))
    人 = ['Ann', 'Ben', 'Cal'][:len(比)]
    return f"{', '.join(人[:-1])} and {人[-1]} share {數[0][0]} dollars in the ratio {':'.join(map(str, 比))}. How much does {人[i]} get?"

def 換(題: str) -> str:
    題 = re.sub('\\bin (?:the|a) proportions?(?: of)? (?=\\d|[a-z]+ to )', 'in the ratio ', 題)
    import 文法部件
    import 題文正規
    from 和差的認字 import 問成句
    import 比例的說法 as 舊
    句們 = [舊._寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    句們 = [*句們[:-1], 問成句(句們[-1])] if 句們 else 句們
    if not 2 <= len(句們) <= 4 or not 句們[-1].endswith('?') or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    身, 問 = (句們[:-1], 句們[-1])
    if (m := re.match('^(?:If|When) ([^?]+?), ([Hh]ow .+\\?)$', 問)):
        身, 問 = ([*身, 舊._大(m[1]) + '.'], 舊._大(m[2]))
    文 = ' '.join(身)
    if (差 := (_差幾個(文, 問) or _切幾段(文, 問))):
        return 差
    if _兩種單位(文, 問):
        return ''
    問總 = re.match('What is the (?:combined|total) (?:weight|amount|number|mass|volume|length)\\b', 問) is not None
    if not (種 := 種們(文)) or not (問總 or re.match('How (?:many|much)\\b', 問)) or _不碰.search(文) or re.search('\\d', 問) or _不碰.search(re.sub('\\bmore\\b(.*)\\bthan\\b', '\\1', re.sub('\\badd\\?$', '', 問))):
        return ''
    比, 名, 全列, 比字 = 種
    名 = [_收名(x, 比) for x in 名]
    if len(名) != len(比) or len(名) > 4 or 0 in 比 or (len(全列) > len(比)):
        return ''
    題物 = 舊._題()
    題物.比, 題物.名 = (比, 名)
    if not all((x[:1].isupper() and ' ' not in x for x in 名)):
        舊._補全名(題物)
    名 = 題物.名
    餘 = re.sub('^\\d (?=[a-z]+(?:, | (?:share|split|divide)))', '', 文.replace(比字, ''))
    數 = re.findall('(\\d+)((?: [a-z]+){0,6})', 餘)
    if len(數) != 1 or not 數[0][1]:
        return ''
    n, 後 = (int(數[0][0]), 數[0][1].split())
    物 = next((w for w in 後 if 舊._單(w) != w), '')
    if not 物 or 後[0] in ('more', 'fewer', 'less'):
        return ''
    中 = 舊._哪一種(題物, ' '.join(後))
    句 = next((s for s in re.split('(?<=\\.) |, ', 餘) if re.search(f'\\b{n}\\b', s)))
    if len(中) == 1 and len(舊._哪一種(題物, 句)) != len(名) or ('of' in 後 and len(舊._哪一種(題物, ' '.join(後[後.index('of'):]))) == 1):
        知 = 中[0]
    elif not 中 and len(舊._哪一種(題物, 句)) == 1 and all((x[:1].isupper() for x in 名)):
        知 = 舊._哪一種(題物, 句)[0]
    elif len(中) in (0, len(名)) or len(舊._哪一種(題物, 句)) == len(名):
        知 = None
        if 舊.不是合起來的(名, 物) or (not all((x[:1].isupper() for x in 名)) and len(舊._哪一種(題物, 句)) != len(名) and (not _裝得下(名, 物))):
            return ''
    else:
        return ''
    if 知 is None and n % sum(比) or (知 is not None and n % 比[知]):
        return ''
    人 = ['Ann', 'Ben', 'Cal', 'Dan'][:len(名)]
    問中 = 舊._哪一種(題物, 問)
    多 = re.match('How (?:many|much) more (.+?) than (.+)\\?$', 問) or re.match('How (?:many|much) more (.+) than (.+)\\?$', 問)
    問物 = next((w for w in re.findall('[a-z]+', 問)[1:] if 舊._單(w) != w and w not in ('does', 'is', 'was', 'has')), '')
    頭 = {舊._單(x.split()[-1]) for x in 名}
    if 問總 and 知 is None:
        return ''
    if 知 is None and 舊._單(問物) not in {舊._單(物)} | 頭 and ('much' not in 問):
        return ''
    列 = ', '.join(人[:-1]) + (',' if len(人) > 2 else '') + ' and ' + 人[-1]
    比 = ':'.join(map(str, 比))
    if 知 is None:
        物 = 'dollars' if {'度量', '時間', '單位'} & {*文法部件.型別(舊._單(物))} else 物
        首 = f'{列} share {n} {物} in the ratio {比}.'
        if 多:
            a, b = (舊._哪一種(題物, 多[1]), 舊._哪一種(題物, 多[2]))
            return f'{首} How many more {物} does {人[a[0]]} get than {人[b[0]]}?' if len(a) == len(b) == 1 and a != b else ''
        return f'{首} How many {物} does {人[問中[0]]} get?' if len(問中) == 1 and ' more ' not in 問 else ''
    from 和差的說法 import _共
    色, 首 = (['red', 'blue'], f"The ratio of red marbles to blue marbles is {比}. There are {n} {('red' if 知 == 0 else 'blue')} marbles.")
    if len(名) != 2:
        return ''
    if 多:
        a, b = (舊._哪一種(題物, 多[1]), 舊._哪一種(題物, 多[2]))
        if not a and (k := re.search('\\bmore [a-z ]+? (?:does|did|do) (.+?) [a-z]+ than', 問)):
            a = 舊._哪一種(題物, k[1])
        return f'{首} How many more {色[a[0]]} marbles than {色[b[0]]} marbles are there?' if len(a) == len(b) == 1 and a != b else ''
    if 問總 and len(問中) in (0, 2) or (not 問中 and re.search(_共, 問, re.I) and (舊._單(問物) in 頭) and (len(頭) == 1)):
        return f'{首} How many marbles are there in all?'
    if len(問中) != 1 or 問中[0] == 知:
        return ''
    return f'The ratio of red marbles to blue marbles is {比}. There are {n} {色[知]} marbles. How many {色[問中[0]]} marbles are there?'
_大小 = {'longer': 1, 'larger': 1, 'bigger': 1, 'greater': 1, 'longest': 1, 'largest': 1, 'shorter': 0, 'smaller': 0, 'shortest': 0, 'smallest': 0}
_全的 = re.compile('\\b(?:total|altogether|in all|originally|original|at first|at the (?:start|beginning)|to start with|whole|entire|combined)\\b', re.I)
_每份 = 'for (?:every|each)'

def _比的兩邊(句: str) -> tuple:
    from 一群分幾種 import _單 as 根
    from 一次拿幾成 import _虛
    字 = lambda x: {根(w) for w in re.findall('[a-z]+', x.lower())} - _虛 - {'ratio', 'part', 'to'}
    if (m := re.search('(\\d+) parts? (?:of )?([a-z ]+?) (?:with|to|and|for every) (\\d+) parts? (?:of )?([a-z ]+)', 句)):
        return (int(m[1]), int(m[3]), 字(m[2]), 字(m[4]))
    if (m := re.search(f'{_每份} (\\d+) ([a-z]+) (?:of )?([a-z ]+?),? (?:(?:it|they|he|she|we) (?:needs?|uses?|adds?) |there (?:are|is) |(?:with|to|and|add|use|mix) )?(\\d+) \\2 (?:of )?([a-z]+(?: (?!(?:is|are|was|were|in|to|for|and|on)\\b)[a-z]+)?)', 句, re.I)):
        return (int(m[1]), int(m[4]), 字(m[3]), 字(m[5]))
    比 = _比.findall(句)
    if len(比) != 1 or 'ratio' not in 句 or len((數 := [int(x) for x in re.findall('\\d+', 比[0])])) != 2:
        return ()
    if re.search('\\b(?:2|two) (?:[a-z]+ )?(?:pieces|parts|sections|numbers)\\b', 句):
        大 = [w for w, v in _大小.items() if v]
        小 = [w for w, v in _大小.items() if not v]
        return (*數, set(大), set(小)) if 數[0] > 數[1] else (*數, set(小), set(大))
    m = re.search('\\bratio (?:of|between) (.+?) (?:to|and) (.+?)(?: (?:on|in|at|among|for) [^:]*?)? (?:is|was|were|are|of|=) ', 句) or re.search('\\b(?:number of )?([A-Za-z]+(?: [a-z]+)?) and ([a-z]+(?: [a-z]+)?)\\b.*\\bratio\\b', 句)
    return (*數, 字(m[1]), 字(m[2])) if m else ()
_混 = '(?:mixing|combining|blending|stirring together|mixes|combines|blends) '

def _一句一件(身: list, 問: str) -> tuple:
    出 = []
    for x in 身:
        x = re.sub(f' {_混}', ', ', re.sub(' (?:in|for) (?:an?|the|her|his) (?:[a-z]+ )?(?:mix|mixture|blend|recipe|drink|salad|batch)\\b', '', x))
        if 'ratio' in x and (m := re.search(',? (?:using|with|from) (\\d+ [a-z]+ (?:of )?[a-z ]+)\\.$', x)) and _比.search(x[:m.start()]):
            出 += [x[:m.start()] + '.', f'There are {m[1]}.']
        else:
            出.append(x)
    if (m := re.search(' (?:with|to go with|to|for) (\\d+ [a-z]+ of [a-z ]+)\\?$', 問)) and re.search('\\b(?:mix(?:ed)?|add(?:ed)?|combined?|used?|needed|go)\\b', 問[:m.start()]):
        出, 問 = ([*出, f'There are {m[1]}.'], re.sub(' (?:should|must|can) be (?:mixed|added|combined|used)$| (?:is|are) needed(?: to go)?$', ' are there', 問[:m.start()]) + '?')
    return (出, 問)

def 一個數(題: str) -> str:
    import 比例的說法 as 舊
    from 一群分幾種 import _單 as 根
    from 和差的認字 import 問成平句
    if not re.search(f'\\bratio\\b|\\bparts\\b|\\b{_每份} \\d', 題, re.I):
        return ''
    from 整體的幾成 import 叫算分開, 身和問, 沒提過的人
    題 = re.sub('(?<=[a-z\\d]), and (?=(?:there|he|she|they|it) [a-z]+ \\d)', '. ', 叫算分開(題))
    前們, 問 = 身和問(re.sub('^(?:At|In|On) (?:an?|the) [a-z ]+, (?=the ratio)', '', 題))
    句們 = [*map(舊._大, 前們), 問]
    if not 2 <= len(句們) <= 5 or any((x.endswith('?') for x in 句們[:-1])):
        return ''
    身, 問 = (句們[:-1], 問成平句(句們[-1]))
    if (m := re.match('^(?:If|When) (.+), ((?:how|what)\\b.+\\?)$', 問)):
        身, 問 = ([*身, 舊._大(m[1]) + '.'], 舊._大(m[2]))
    身, 問 = _一句一件(身, 問)
    if _兩種單位(' '.join(身), 問):
        return ''
    比們 = [(s, x) for s in 身 if (x := _比的兩邊(s))]
    if len(比們) != 1 or re.search('\\b\\d|\\$|\\b(?:percent(?:age)?|fraction|probability|chance)\\b', 問) or (not re.match('(?:How|What)\\b', 問)) or re.search('\\$|%|\\b(?:each|every|per|then|after|added?|joined|left|cost)\\b', ' '.join((re.sub(f'\\b{_每份}\\b', '', re.sub(' (?:is|are) added\\b', '', x) if x is 比們[0][0] else x, flags=re.I) for x in 身))):
        return ''
    if 沒提過的人(' '.join(身), 問):
        return ''
    比句, (a, b, 甲, 乙) = 比們[0]
    甲, 乙 = (甲 - 乙, 乙 - 甲)
    from 造表線.名詞片語 import 形容詞
    import 文法部件
    from 基本.查 import 動作類
    if len((甲形 := (甲 & {*形容詞}))) == len((形 := (乙 & {*形容詞}))) == 1 and len(乙) == 2 and all((文法部件.主型(w) == '不明' or 動作類(w) == '有' for w in 甲 - 甲形)):
        甲, 乙 = (甲形, 形)
    別 = [(s, n) for s in 身 if s is not 比句 for n in re.findall('(?<![\\w.])\\d+(?![\\d.:]*:)', re.sub('\\b1 day\\b|\\b2 (?:[a-z]+ )?(?:pieces|parts|sections)\\b', '', s))]
    if not 甲 or not 乙 or a == b or (0 in (a, b)) or (len(別) != 1) or (len(re.findall('\\b\\d+', 比句)) - (0 if re.search('\\d parts?\\b.*\\d parts?\\b', 比句) else len(re.findall('\\b2 (?:[a-z]+ )?(?:pieces|parts|sections|numbers)\\b', 比句))) != 2):
        return ''
    數句, n = 別[0]
    片 = next((x for x in re.split(', | and (?:the )?rest\\b', 數句) if re.search(f'\\b{n}\\b', x)))
    邊 = lambda 文: [i for i, 字 in enumerate((甲, 乙)) if 字 & {w if w in _大小 else 根(w) for w in re.findall('[a-z]+', 文.lower())}]
    色 = ('red', 'blue')
    大, 小 = (0, 1) if a > b else (1, 0)
    說 = 邊(片)
    兩種一起 = re.match('\\s*[a-z]+ and [a-z]+\\b', 片.split(n, 1)[1]) is not None
    if len(說) == 1 and _全的.search(片) and (len((甲, 乙)[說[0]]) > 1) and ((甲, 乙)[說[0]] & {根(w) for w in re.findall('[a-z]+', 片.lower())} == {根(re.findall('[a-z]+', 片.split(n, 1)[1])[0])}):
        說 = []
    if len(說) == 2 and (not 兩種一起) and (not re.search('\\bdifference\\b|\\b\\d+ (?:more|fewer)\\b', 片)) and (len((近 := 邊(' '.join(re.findall('[A-Za-z]+', 片.split(n, 1)[1])[:2])))) == 1):
        說 = 近
    if re.search('\\bdifference\\b|\\b\\d+ (?:more|fewer)\\b', 片):
        if len(說) != 2:
            return ''
        知 = f'There are {n} more {色[大]} marbles than {色[小]} marbles.'
    elif len(說) == 1:
        知 = f'There are {n} {色[說[0]]} marbles.'
    elif not 說 and ((物 := re.search(f'\\b{n} ([a-z]+)', 片)) and 根(物[1]) in {根(w) for w in re.findall('[a-z]+', 問.lower())} or _全的.search(片) or re.search('\\bfill\\b', 片)) or (len(說) == 2 and _全的.search(片)):
        知 = f'There are {n} marbles in all.'
    else:
        return ''
    全給 = 'in all' in 知
    if 全給 and (not 說) and (別的 := re.search(f'\\b{n} [a-z]+ of (?:the )?([a-z]+)', 片)) and (根(別的[1]) not in {根(w) for w in re.findall('[a-z]+', (問 + ' ' + ' '.join((x for x in 身 if x is not 數句))).lower())}):
        return ''
    首 = f'The ratio of red marbles to blue marbles is {a}:{b}. {知}'
    if (m := re.match('^How (?:many|much) more (.+) than (.+)\\?$', 問)):
        前, 後 = (邊(m[1]), 邊(m[2]))
        return f'{首} How many more {色[前[0]]} marbles are there than {色[後[0]]} marbles?' if len(前) == len(後) == 1 and 前 != 後 else ''
    求 = 邊(re.sub('\\bnumber of\\b', '', 問))
    if len(求) == 1 and (not _全的.search(問)):
        return '' if not 全給 and 知.endswith(f' {色[求[0]]} marbles.') and ('more' not in 知) else f'{首} How many {色[求[0]]} marbles are there?'
    if 全給 or len(求) == 1:
        return ''
    if 甲 <= {*_大小} and (not {*re.findall('[a-z]+', 問.lower())} & {*_大小}) and re.match('How (?:long|heavy|tall)\\b|What (?:is|was) the (?:length|weight|height) of (?:the|his|her)\\b', 問):
        return f'{首} How many marbles are there in all?'
    return f'{首} How many marbles are there in all?' if _全的.search(問) or re.search('\\b(?:blended|mixture|mix)\\b', 問) or (len(求) == 2 and re.search('\\band\\b', 問)) else ''
_合 = '(?i)\\b(?:mixture|total|altogether|in all|combined|together|both)\\b'

def _又加一種(句們: list, 問一題) -> str:
    if len(句們) < 4 or not re.match('^How (?:many|much)\\b.*\\bnow\\?$', 句們[-1]) or (not (m := re.match('^(?:Then,? |Later,? )?(\\d+) (?:more )?(?:[a-z]+ of )?([a-z ]+?) (?:are|is|were|was) (?:then |later )?(added|removed|poured (?:in|out)|taken out)(?: to the [a-z]+| from the [a-z]+)?\\.$', 句們[-2]))):
        return ''
    字們 = {w for x in 句們[:-2] for w in re.findall('[a-z]+', x.lower())}
    if not set(m[2].split()) <= 字們 or any((re.search('\\b(?:red|blue|green|yellow|white|black)\\b', x) for x in 句們[-1:])):
        return ''
    問 = 一個數(' '.join([*句們[:-2], re.sub(' (?:is|are) there now\\?$| now\\?$', lambda k: (' is there' if 'is' in k[0] else ' are there' if 'are' in k[0] else '') + ' in total?', 句們[-1])]))
    if not 問 or not 問.endswith('How many marbles are there in all?') or (果 := 問一題(問))['判'] != '答':
        return ''
    得 = m[3].startswith(('add', 'poured in'))
    return f"Tom has {果['答']} marbles. He {('gets ' + m[1] + ' more' if 得 else 'gives away ' + m[1])} marbles. How many marbles does he have now?"

def _一種是另一種的幾成(句們: list) -> str:
    from 造表線.名詞片語 import 形容詞
    from 一次拿幾成 import _成, _寫
    if len(句們) != 3 or not re.match('How (?:many|much)\\b', 句們[2]) or (not re.search(_合, 句們[2])) or re.search('\\d', 句們[2]):
        return ''
    for x, y in ((句們[0], 句們[1]), (句們[1], 句們[0])):
        m = _成.search(x)
        if not m or '%' in m[0] or re.search('\\b(?:more|less|fewer|than|not)\\b', x + y) or (len((數 := re.findall('(?<![\\d./])\\d+(?![\\d./]|[- ](?:third|quarter|fourth|half|fifth))', y))) != 1):
            continue
        甲, 乙 = [set(re.findall('[a-z]+', z.lower())) & {*形容詞} for z in (x[:m.start()], x[m.end():])]
        知 = set(re.findall('[a-z]+', y.lower())) & {*形容詞}
        成 = re.fullmatch('(\\d+)/(\\d+)', _寫(m))
        if len(甲) == len(乙) == len(知) == 1 and 甲 != 乙 and (知 <= 甲 | 乙) and 成 and re.match(' of the\\b', x[m.end():]) and (not set(re.findall('[a-z]+', 句們[2].lower())) & (甲 | 乙)):
            return f"The ratio of red marbles to blue marbles is {成[1]}:{成[2]}. There are {數[0]} {('red' if 知 == 甲 else 'blue')} marbles. How many marbles are there in all?"
    return ''

def 先分(題: str, 問一題) -> str:
    import 題文正規
    import 文法部件
    import 比例的說法 as 舊
    句們 = [舊._寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if (混 := (_一種是另一種的幾成(句們) or _又加一種(句們, 問一題))):
        return 混
    if not 3 <= len(句們) <= 5 or not 句們[-1].endswith('?'):
        return ''
    前, 後 = ([], [])
    for s in 句們[:-1]:
        (後 if 後 or re.search('\\b(?:each|every|per)\\b', s, re.I) else 前).append(s)
    文 = ' '.join(前)
    if not 後 or not 前 or _不碰.search(文) or (not (種 := 種們(文))):
        return ''
    比, 名, 全列, 比字 = 種
    題物 = 舊._題()
    題物.比, 題物.名 = (比, [_收名(x, 比) for x in 名])
    餘 = 文.replace(比字, '')
    數 = re.findall('(\\d+)[- ]((?:[a-z]+[ -]?){1,4})', 餘)
    if len(題物.名) != len(比) or len(全列) > len(比) or len(數) != 1 or any((x[:1].isupper() and 舊._是人名(x) for x in 題物.名)) or (len(re.findall('\\d+', 餘)) != 1):
        return ''
    舊._補全名(題物)
    物 = next((w for w in re.split('[ -]', 數[0][1]) if w and 舊._單(w) != w), '')
    if not 物 or {'度量', '時間', '單位', '錢'} & {*文法部件.型別(舊._單(物))}:
        return ''
    人 = ['Ann', 'Ben', 'Cal', 'Dan'][:len(比)]
    首 = f"{', '.join(人[:-1])}{(',' if len(人) > 2 else '')} and {人[-1]} share {數[0][0]} {物} in the ratio {':'.join(map(str, 比))}."
    幾們 = [問一題(f'{首} How many {物} does {x} get?') for x in 人]
    if any((x['判'] != '答' for x in 幾們)):
        return ''
    樣 = [x if 舊._單(x.split()[-1]) == 舊._單(物) else f'{x.split()[0]} {物}' for x in 題物.名]
    if 舊._單(物) not in {舊._單(x.split()[-1]) for x in 題物.名} and (not all((any((舊._單(x.split()[0]) in map(舊._單, re.findall('[a-z]+', s.lower())) for s in [*後, 句們[-1]])) for x in 題物.名))):
        return ''
    if all((' ' not in x and 舊._單(x) != x for x in 題物.名)):
        樣 = 題物.名
    列 = [f"{x['答']} {w}" for x, w in zip(幾們, 樣)]
    return ' '.join(['There are ' + (', '.join(列[:-1]) + (', and ' if len(列) > 2 else ' and ') + 列[-1]) + '.', *後, 句們[-1]])
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(換(q) or '（不換）')
