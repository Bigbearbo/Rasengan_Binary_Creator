# -*- coding: utf-8 -*-
import re
import 文法部件
import 詞形
from 分著給的說法 import _數字
_不是這種 = re.compile('\\b(?:more|fewer|less|than|percent|probability|chance|likely|times|twice|half|third|quarter|left|remain\\w*|average|random|ratio|leave|leaves|join|joins|total of|area|perimeter|volume|square|cubic|rectangular|triangular|circular|divided into|cut into|split into|consists? of|composed of|made up of|combinations?)\\b|%|\\d/\\d|\\$', re.I)
_虛 = {'a', 'an', 'the', 'of', 'in', 'at', 'on', 'to', 'for', 'them', 'these', 'those', 'their', 'his', 'her', 'its', 'and', 'or', 'but', 'not', 'only', 'just', 'also', 'is', 'are', 'was', 'were', 'do', 'does', 'did', 'who', 'that', 'this', 'there', 'have', 'has', 'had', 'as', 'well', 'exactly', 'either', 'among', 'with', 'while', 'x'}
_沒有不算的 = re.compile('\\b(?:every\\w*|each|all)\\b.*(?: or |\\bat least one\\b|\\beither\\b)', re.I)
_都不字 = re.compile(" (?:neither|nor|none) | (?:not|n't|cannot) [^,]*\\b(?:either|any|or)\\b| no [a-z]+ $| no (?:languages?|sports?|pets?|classe?s?) ")
_總 = re.compile('\\b(?:in total|in all|altogether|total|surveyed|interviewed|asked|polled|there|(?:are|were) in the)\\b', re.I)

def _幹(句: str) -> list:
    return [詞形.動詞原形(w) or 詞形.幹(w) or w for w in re.findall('[a-z]+', 句.lower()) if w not in _虛]

def _是動作(w: str) -> bool:
    return bool(詞形.查動詞(w)) or 文法部件.動型(w)[0] == '有'

def _段們(句們: list) -> list:
    出 = []
    for 句 in 句們:
        位 = [m for m in re.finditer('(?<![\\w.])\\d+\\b(?![.,]\\d)', 句)]
        尾 = 0
        for i, m in enumerate(位):
            迄 = 位[i + 1].start() if i + 1 < len(位) else len(句)
            後 = 句[m.end():迄]
            接 = re.search('(?:[,;]|\\band\\b|\\bwhile\\b|\\bbut\\b|\\s)*(?:\\b(?:only|exactly|just|about|of (?:them|these|those),?|among them,?|another|the other)\\s*)*$', 後, re.I)
            出.append((int(m[0]), 句[尾:m.start()].strip(' ,'), 後[:接.start()].strip(' ,.;')))
            尾 = m.end() + 接.start()
        if not 位:
            出.append((None, 句, ''))
    return 出
_在哪帶什麼 = re.compile('^(?:[a-z]+ )?(?:are |is |were )?(?:in|on|with|at) |^[a-z]+ [a-z]+s$|^(?:[a-z]+ )?(?:are|is|were) [a-z]+$', re.I)
_群的字 = '(?:clubs?|teams?|groups?|class|choir|band|squad|set)'
_換成在哪 = [(f'\\b(the (?:[a-z]+ ){{1,2}}{_群的字}) (?:has|had|contains?|contained|includes?|included) (\\d+)(?: (?:of them|[a-z]+))?(?= and\\b|[,;.]|$)', '\\2 are in \\1'), ('\\bthe ([a-z]+) count is (\\d+)\\b', '\\2 are in the \\1 group'), ('\\bthe ([a-z]+) [a-z]+ers number (\\d+)\\b', '\\2 are in the \\1 group'), ('\\bthe counts for ([a-z]+) and ([a-z]+) are (\\d+) and (\\d+)\\b', '\\3 are in the \\1 group and \\4 are in the \\2 group'), ('\\b(?:the|their) (?:intersection|overlap) (?:is|has|contains) (\\d+)(?: [a-z]+)?\\b', '\\1 are in both groups'), ('^(?:none(?: of (?:them|the [a-z]+))?|no [a-z]+) (?=(?:[a-z]+ )?(?:[a-z]+ )?both\\b)', '0 ')]

def _寫成在哪(句: str) -> str:
    for 式, 成 in _換成在哪:
        句 = re.sub(式, 成, 句, flags=re.I)
    return 句

def _哪一塊(前: str, 後: str, 第一: bool) -> str:
    低 = f' {後.lower()} '
    if re.search('(?i)\\b(?:all|each|every)\\b', 前) and ' or ' in 低:
        return '全'
    是全 = 第一 and re.search('\\b(?:out of|of the|of|had|has|have|are|were|was|asked|interviewed|surveyed|polled)$', 前.lower()) and (not re.match('(?:of|among) (?:them|these|those)$', 前.lower()))
    if 是全:
        return '全'
    if _都不字.search(低):
        return '都不'
    if re.search(' both\\b| intersection |\\bin common\\b| overlap ', 低 + (' ' + 前.lower() + ' ' if 'intersection' in 前.lower() else '')):
        return '都'
    字們 = re.findall('[a-z]+', 後.lower())
    動 = next((i for i, w in enumerate(字們[:3]) if (w not in _虛 or w in ('have', 'had')) and _是動作(w) and (i or not 第一 or re.match('(?:of|among) ', 前.lower()))), None)
    if 第一 and (動 is None or 字們[動] in ('ask', 'asked', 'survey', 'surveyed')):
        return '全'
    return '樣' if 動 is not None else ''

def _只有那一樣(段們: list) -> list:
    切 = [re.match("(?i)(.+?),? (?:but (?:no|not|don't have|do not have)|without)(?: any| an?)? ([a-z]+)$", 後) if n is not None else None for n, _, 後 in 段們]
    有 = [k for k, m in enumerate(切) if m]
    說 = lambda k: {詞形.單(w) for w in re.findall('[a-z]+', (切[k][1] if 切[k] else 段們[k][2]).lower())}
    if not 有 or any((not any((j != k and n is not None and (詞形.單(切[k][2].lower()) in 說(j)) for j, (n, _, _) in enumerate(段們))) for k in 有)):
        return 段們
    return [(n, 前, f'only {切[k][1]}' if k in 有 else 後) for k, (n, 前, 後) in enumerate(段們)]

def _其餘的裡面(段們: list) -> list:
    其 = [(k, m[1]) for k, (n, _, 後) in enumerate(段們) if n is not None and (m := re.match('(?i)of the (?:rest|others|other [a-z]+) (.+)$', 後))]
    if len(其) != 1 or sum((n is not None for n, _, _ in 段們)) != 3 or 段們[-1][2] != 段們[其[0][0]][2]:
        return 段們
    return [*段們[:-1], (段們[-1][0], 段們[-1][1], 其[0][1]), (0, '', 'are both')]

def _合起來叫(問: str, 甲: set, 乙: set) -> bool:
    from 大類小類 import 是一種
    return any((all((any((是一種(x, w) for x in 們)) for 們 in (甲, 乙))) for w in _幹(問.lower()) if w not in 甲 | 乙))

def _問哪一塊(問: str, 甲: set, 乙: set, 同=()) -> str:
    低 = ' ' + 問.lower().rstrip('?. ') + ' '
    字 = {*_幹(低)}
    有甲, 有乙 = (bool(甲 & 字), bool(乙 & 字))
    if re.search('\\boutside both\\b', 低):
        return '都不'
    if (m := re.search('\\b(?:but|and|with|who have|who has) no\\b', 低)):
        早, 晚 = ({*_幹(低[:m.start()])}, {*_幹(低[m.end():])})
        if 甲 & 早 and 乙 & 晚 and (not 乙 & 早):
            return '只甲'
        if 乙 & 早 and 甲 & 晚 and (not 甲 & 早):
            return '只乙'
    if _都不字.search(低) or re.search(' fail(?:ed)? both ', 低):
        return '都不'
    if re.search('\\bbut not both\\b|\\b(?:only|exactly|just|precisely) one\\b|\\bone [a-z ]*\\bonly\\b|\\ba single\\b', 低):
        return '只有一樣'
    if 有甲 and 有乙 and (' or ' in 低) and (len(re.findall('\\b(?:only|just|alone|solely)\\b', 低)) >= 2):
        return '只有一樣'
    if re.search('\\bat least one\\b|\\bone or (?:both|more)\\b|\\bany of (?:the|these|those)\\b|\\b(?:different|distinct|unique)\\b|\\bunion\\b|\\bor both\\b|\\bone or the other\\b|\\beither\\b', 低) or (有甲 and 有乙 and (' or ' in 低)):
        return '至少一樣'
    if (m := re.search("\\b(?:cannot|can't|don't|didn't|doesn't)\\b|\\b(?:but|and|who do|yet) (?:do )?not\\b|\\bwithout\\b|\\bbut (?:do|does|did) not\\b|\\bnot\\b", 低)):
        早, 晚 = ({*_幹(低[:m.start()])}, {*_幹(低[m.end():])})
        if 甲 & 早 and 乙 & 晚 and (not 乙 & 早):
            return '只甲'
        if 乙 & 早 and 甲 & 晚 and (not 甲 & 早):
            return '只乙'
        return ''
    if ' both ' in 低 or ' bilingual ' in 低 or (有甲 and 有乙 and (' and ' in 低)):
        return '都'
    if 有甲 != 有乙:
        只 = re.search(' (?:only|just|solely|exclusively|alone|merely) ', 低)
        return ('只' if 只 else '') + ('甲' if 有甲 else '乙')
    if not 有甲 and {*同} & 字 and _合起來叫(問, 甲, 乙):
        return '至少一樣'
    return '全' if not 有甲 and _總.search(低) else ''
_後來變了 = re.compile('(?i)^(?:then,? |later,? |afterwards?,? )?(?:\\d+|[a-z]+)(?: of (?:those|the|these|them))?\\b.*(?:\\b(?:only|neither|both|bilingual)\\b.*\\b(?:stops?|stopped|quits?|leaves?|left|drops?|dropped|joins?|joined|starts?|started|begins?|began|switch(?:es|ed)?)\\b|\\b(?:neither|both) (?:then |later |now )?(?!of\\b|and\\b|in\\b|on\\b|at\\b)[a-z]+ an? )')

def 照題(題: str) -> str:
    if not re.search('(?i)\\b(?:intersection|overlap|but no|without|both|neither|nor|either|at least one|only|just|exactly one|or|but not)\\b', 題) or _不是這種.search(re.sub('(?i)\\bone or more\\b|\\ba total of (?=\\d)', '', 題)) or len(re.findall('\\d+', 題)) > 5:
        return 題
    if re.search('(?i)\\b(?:half|thirds?|quarters?|fourths?|fifths?|sixths?|eighths?|tenths?|percent)\\b|%|\\d/\\d', 題) and re.search('(?i)\\bof the (?:others|rest|remaining|remainder|other [a-z]+)\\b', 題):
        return 題
    import 題文正規
    *句們, 問 = 題文正規.切句(題)
    if (幾個 := re.search('(?i)\\b(?:how many|(?:number|count|total) of) ([a-z]+) .*\\b(?:in|on|at|across|over) both (?:of the )?[a-z]+s\\b', 問)) and '人' not in __import__('文法部件').型別(幾個[1]):
        return 題
    if (m := re.search('\\bare neither ([a-z]+) nor ([a-z]+)\\?$', 問)):
        import 事實_份
        if 事實_份.不會重疊(m[1], m[2]):
            return 題
    句們 = [re.sub('\\b[Aa] total of (?=\\d)', '', x) for x in 句們]
    if (m := re.match('(?:If|When|Suppose) (.+), ((?:how many|what) .+)$', 問)):
        句們, 問 = ([*句們, m[1]], m[2])
    if (m := re.match('(.+?) if (.*\\d.*)$', 問.rstrip('?'))):
        句們, 問 = ([*句們, f'{m[2][:1].upper()}{m[2][1:]}.'], m[1] + '?')
    句們, 問 = ([re.sub('\\b([A-Z]?[a-z]+) ([A-H])\\b', lambda m: f'{m[1]} {m[2].lower() * 3}', x) for x in 句們], re.sub('\\b([A-Z]?[a-z]+) ([A-H])\\b', lambda m: f'{m[1]} {m[2].lower() * 3}', 問))
    if any((_後來變了.search(x) for x in 句們)):
        return 題
    句們 = [_寫成在哪(_數字(x)) for x in 句們]
    if not 句們 or re.search('\\d', 問):
        return 題
    塊, 樣們, 沒數, 也 = ({}, [], [], [])
    段們 = _其餘的裡面(_只有那一樣(_段們(句們)))
    判們 = [_哪一塊(前, 後, False) for n, 前, 後 in 段們]
    有都 = sum((x == '都' for x in 判們)) == 1
    有數的 = [k for k, (n, _, _) in enumerate(段們) if n is not None]
    一員 = {}
    if len(有數的) == 2 and re.match('of (?:them|these|those|the)\\b(?: [a-z]+)? also ', 段們[有數的[1]][2]) and (判們[有數的[0]] == '樣'):
        一員 = {有數的[0]: 段們[有數的[0]][2]}
    if 有都:
        候 = [k for k in 有數的 if not (k == 有數的[0] and re.fullmatch('[a-z]+', 段們[k][2])) and (判們[k] == '樣' or (not 判們[k] and _在哪帶什麼.search(段們[k][2])))]
        一員 = {k: re.sub(',? with$', '', 段們[k][2]) for k in 候} if len(候) == 2 else {}
    for i, (n, 前, 後) in enumerate(段們):
        if n is None:
            if _沒有不算的.search(前) and '都不' not in 塊:
                塊['都不'] = 0
            else:
                沒數.append(前)
            continue
        if re.search('\\b(?:each|every\\w*)\\b', f'{前} {後}', re.I) and (not _沒有不算的.search(f'{前} {n} {後}')):
            return 題
        哪 = '樣' if i in 一員 else _哪一塊(前, 後, not {*塊} - {'都不'} and (not 樣們))
        if 哪 in ('', '樣') and len(樣們) == 1 and (m := re.match('of (?:them|these|those|the)\\b(?: [a-z]+)? also (.+)$', 後)):
            也.append((n, m[1]))
            continue
        if 哪 == '樣':
            樣們.append((n, 一員.get(i, 後)))
        elif not 哪 or 哪 in 塊:
            return 題
        else:
            塊[哪] = n
        if 哪 != '全' and _沒有不算的.search(後) and ('都不' not in 塊):
            塊['都不'] = 0
        if 哪 == '全' and _沒有不算的.search(f'{前} {n} {後}'):
            塊['都不'] = 0
    if len(樣們) == 3 and '全' not in 塊 and (_幹(樣們[1][1])[:1] == _幹(樣們[2][1])[:1]) and (_幹(樣們[1][1])[0] not in _幹(樣們[0][1])):
        塊['全'] = 樣們.pop(0)[0]
    if not 樣們 and {*塊} == {'全', '都不'} and re.search('\\bat least one\\b|\\beither\\b| or ', 問):
        return f"There are {塊['全']} people. {塊['都不']} people do not speak English. How many people speak English?"
    if len(樣們) == 1 and '都' not in 塊 and 也:
        塊['都'], 另 = 也[0]
        樣們.append((None, 另))
    elif len(樣們) == 1 and '都' in 塊 and ('都不' not in 塊) and (另 := next((m[1] for _, _, x in 段們 if (m := re.search('\\bboth (.+ and .+)$', x))), '')):
        甲字 = {*_幹(樣們[0][1])}
        樣們.append((None, ' '.join((w for w in 另.split() if w == 'and' or not {*_幹(w)} & 甲字))))
    if len(樣們) == 2 and 樣們[1][0] is None and 塊.keys() - {'都'}:
        return 題
    if len(樣們) == 1 and {*塊} == {'全', '都不'} and (not 塊['都不']) and re.search('\\bonly\\b', 問) and (not {*_幹(樣們[0][1])} - {*_幹(段們[0][2])}):
        另 = {*_幹(段們[0][2])} - {*_幹(樣們[0][1])}
        if 另 & {*_幹(問)} and (not {*_幹(樣們[0][1])[-1:]} & {*_幹(問)}):
            return f"There are {塊['全']} people. {樣們[0][0]} people speak English. How many people do not speak English?"
    if len(樣們) != 2 or any((re.search('\\b(?:every|each|all|no one|nobody|everyone|then|later)\\b', x, re.I) for x in 沒數)):
        return 題
    a, b = ({*_幹(x)} for _, x in 樣們)
    甲, 乙 = (a - b, b - a)
    同 = _幹(樣們[1][1])[:1]
    頭 = 樣們[0][1].lower().split()
    人 = [] if 頭[0] in _虛 or (len(頭) == 2 and (not _是動作(頭[1]))) else _幹(樣們[0][1])[:1]
    甲 -= {*人} if not set(人) & b else set()
    if not 甲 or not 乙 or (not 同):
        return 題
    if not (什麼 := _問哪一塊(問, 甲, 乙, a & b)):
        return 題
    if '都' not in 塊 and len(甲) == len(乙) == 1 and all((re.search('\\b(?:is|are|was|were)\\b', x) for _, x in 樣們)):
        from 概念.類別卡 import _不同時
        if _不同時(*甲, *乙):
            塊['都'] = 0
    if not ({'都', '都不'} & {*塊} or 什麼 in ('都', '都不', '至少一樣', '只有一樣', '只甲', '只乙') or re.search('\\bonly\\b', 樣們[0][1] + 樣們[1][1])):
        return 題
    if 樣們[1][0] is None:
        return f"There are {樣們[0][0]} people. {塊['都']} people speak English. How many people do not speak English?" if 什麼 == '只甲' else 題
    if 什麼 == '全' and (not {'全', '都不'} & {*塊}) and all((re.search(f'\\b(?:in|on) the [a-z ]*{_群的字}\\b', x, re.I) for _, x in 樣們)):
        什麼 = '至少一樣'
    說 = {'甲': 'speak English', '乙': 'speak French', '都': 'speak both', '都不': 'speak neither', '至少一樣': 'speak either', '只有一樣': 'speak only one', '只甲': 'speak only English', '只乙': 'speak only French'}
    行 = [f"There are {塊['全']} people."] if '全' in 塊 else []
    只 = ['only ' if re.search('\\b(?:only|just)\\b', x) else '' for _, x in 樣們]
    行 += [f'{n} people speak {只[k]}{語}.' for k, (n, 語) in enumerate(zip((x[0] for x in 樣們), ('English', 'French'))) if n is not None] + [f'{塊[k]} people {說[k]}.' for k in ('都', '都不') if k in 塊]
    return ' '.join(行) + (' How many people are there?' if 什麼 == '全' else f' How many people {說[什麼]}?')

def 不是那樣的就是其餘(題: str) -> str:
    if re.search('(?i)\\bneither [a-z]+ nor [a-z]+\\?$', 題) and (not re.search('(?<![\\d/])\\d+ of the (?!(?:[a-z]+) (?:are|is|were|was|have|has|had)\\b)[a-z-]+ ', 題)):
        return 題
    們 = list(re.finditer('\\bof the ([a-z-]+) (?:one|[a-z]+)s\\b(?= (?:are|is|were|have|has|had)\\b)', 題))
    if len(們) != 1 or len(re.findall(f'\\b{們[0][1]}\\b', 題)) != 1:
        return 題
    from 集合讀者 import 字表
    m = 們[0]
    前 = re.findall('\\b(?:are|is|were) ([a-z]+)(?=[ ,.]|$)', 題[:m.start()])
    if len(前) != 1 or not (m[1] in (f'un{前[0]}', f'non-{前[0]}', f'not-{前[0]}') or [前[0], m[1]] in 字表()['反面'] or [m[1], 前[0]] in 字表()['反面']):
        return 題
    return f'{題[:m.start()]}of the rest{題[m.end():]}'
不是那樣的就是其餘.說得出 = lambda 題, 句: bool(re.search('\\bof the (?:un|non-|not-|[a-z]+ )', 句)) and '前面只說過一種，不是那種的就是剩下的那些'
