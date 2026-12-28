# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
_色 = ('red', 'blue', 'green', 'yellow', 'white', 'black', 'purple', 'orange')
_沒說幾個 = re.compile('\\b(?:some|several|few|many|more|fewer|less|than|each|every|twice|half|times|no|not|none|equal(?:ly)?|same|if|or|replaced|replacement|second|another|both|random(?:ly)?|blind(?:ly|fold(?:ed)?)?|looking)\\b', re.I)
_什麼都是 = {'prize', 'item', 'object', 'thing', 'piece'}
_容器 = '(?:[A-Za-z]+ )*?'

def _單(w: str) -> str:
    return 詞形.幹(w.lower()) or w.lower()

def _切段(句: str) -> list:
    句 = 句.rstrip('.')
    if (m := re.match('^(?:After|When|Once) (.+?), (.+)$', 句)):
        return [*_切段(m[1]), *_切段(m[2])]
    片 = re.split('; |,? while |, (?:and |but |then )?(?=(?:[A-Z][a-z]+ [A-Z] |the |an? |one |1 |\\d+ [a-z ]+? (?:is|are|was|were) )[^,]*?\\b(?:is|are|was|were|holds?|has|have|contains?)\\b)', 句)
    return [x.strip() for x in 片 if x.strip()]

def _項(列: str) -> list:
    出 = []
    for x in re.split(',? and |,? along with |,? as well as |,? plus |, ', 列):
        m = re.fullmatch('(?:only |just )?(\\d+) ([a-z]+(?:[- ][a-z]+){0,3})', x.strip())
        if not m:
            return []
        出.append((int(m[1]), [_單(w) for w in re.findall('[a-z]+', m[2])]))
    return 出

def _裝(段: str) -> list:
    if (m := re.match('^(?:An?|The) [a-z]+ of (\\d+) [a-z ]+? (?:includes?|has|contains?|holds?) (\\d.+)$', 段)):
        項 = _項(m[2])
        return 項 if 項 and sum((n for n, _ in 項)) == int(m[1]) else []
    m = re.match(f'^(?:(?:In|On|Inside|At) {_容器}[a-z]+,? )?(?:there (?:are|were|is)|{_容器}[A-Za-z]+(?: [A-Z])? (?:holds?|has|have|had|contains?|contained|held)|{_容器}[a-z]+ (?:is|are) filled with) (?P<列>\\d.*)$', 段, re.I)
    if not m:
        return []
    列 = re.sub('(?:,? (?:in all|in total|altogether))?(?: (?:in|inside|on) (?:an?|the|his|her) (?:[a-z]+ )?[a-z]+)?$', '', m['列'])
    if (k := re.match('^(?P<全>\\d+) (?P<物>[a-z]+(?: [a-z]+)?)(?:,? (?:in all|in total|altogether))?(?: (?:in|inside|on) an? [a-z]+)?[,:] (?P<後>.*\\b(?:the )?(?:rest|others)\\b.*|.+ of (?:which|them) .+)$', m['列'])):
        出 = []
        for x in re.split(',? and |, ', re.sub('^of (?:which|them),? ', '', k['後'])):
            if (a := re.fullmatch('(\\d+)(?: of (?:which|them|these))?(?: (?:are|is))? ([a-z]+(?: [a-z]+)?)', x)):
                出.append((int(a[1]), [_單(w) for w in a[2].split()]))
            elif (a := re.fullmatch('(?:the )?(?:rest|others)(?: of (?:which|them))?(?: (?:are|is))? ([a-z]+(?: [a-z]+)?)', x)):
                出.append((None, [_單(w) for w in a[1].split()]))
            else:
                return []
        已 = sum((n for n, _ in 出 if n is not None))
        剩 = [i for i, (n, _) in enumerate(出) if n is None]
        return [('全', int(k['全']), 出, {_單(w) for w in k['物'].split()})] if len(剩) <= 1 and (已 < int(k['全']) if 剩 else 已 == int(k['全'])) else []
    return _項(列)

def _動了(段: str) -> tuple:
    import 文法部件
    from 抽的說法 import _是抽
    m = re.fullmatch('(?P<n>\\d+) (?P<樣>[a-z]+(?: [a-z]+){0,2}) (?:is|are|was|were|get) (?P<動>[a-z]+)(?: (?P<小>out|away|up|in))?(?: (?:to|from|into|of|by) (?:an?|the|it) ?[a-z]*)?', 段) or re.fullmatch('(?:[A-Z][a-z]+|(?:[Tt]he|[Aa]n?) [a-z]+|[Hh]e|[Ss]he) (?P<動>[a-z]+)(?: (?P<小>out|away|up|in))? (?P<n>\\d+) (?P<樣>[a-z]+(?: [a-z]+){0,2}?)(?: (?:to|from|into|out of|in) (?:the [a-z]+|it))?', 段)
    if not m:
        return ()
    原 = 詞形.動詞原形(m['動']) or m['動']
    類 = 文法部件.動型(原, False, tuple((x for x in (m['小'],) if x)))[0]
    if _是抽(原) and m['n'] == '1':
        return ()
    向 = '少' if _是抽(原) or 類 in 文法部件._失的 else '多' if 類 == '放' or 原 == 'add' else ''
    return (向, int(m['n']), [_單(w) for w in m['樣'].split()]) if 向 else ()

def _倒一起(段: str) -> bool:
    from 混合的說法 import _是混
    import 文法部件
    m = re.match('^(?:All|Everything|They|The)\\b(?: (?:of )?[a-z]+)*? (?:is|are|were|was) (?:all )?(?P<動>[a-z]+)(?: together)?(?: (?:in|into|in to) (?:1|one|an?|the) (?:[a-z]+ )?[a-z]+)?$', 段)
    原 = m and (詞形.動詞原形(m['動']) or m['動'])
    return bool(m) and (_是混(m['動']) or 文法部件.動型(原)[0] == '放' or 原 in ('dump', 'empty', 'pour'))

def _抽一個(段: str):
    from 抽的說法 import _是抽
    m = [x for x in re.finditer('\\b([a-z]+)(?: (?:out|up))? (?:one|1|an?) ([a-z]+)(?: ([a-z]+))?', 段) if _是抽(x[1])]
    if len(m) != 1 or not re.search('\\b(?:at random|randomly|without (?:looking|peeking)|blindly|blindfolded|eyes (?:closed|shut)|(?:closes|shuts) (?:his|her|their) eyes|in the dark)\\b', 段) or re.search('\\b(?:then|and (?:keeps?|eats?)|two|another|second|again|replac\\w*|puts?|back|each|if)\\b|[2-9]', 段):
        return None
    後 = m[0][3] if m[0][3] and _單(m[0][3]) == m[0][3] and (m[0][3] not in ('from', 'at', 'in', 'without', 'with', 'out', 'slip', 'of', 'blindly', 'randomly', 'while')) else ''
    return (後 or m[0][2], [])

def 省了名(項: list, 抽物: set) -> bool:
    return len(抽物) == 1 and len(項[-1][1]) > 1 and (項[-1][1][-1] in 抽物) and all((len(w) == 1 or w[-1] in 抽物 for _, w in 項))

def 換(題: str) -> str:
    import 文法部件
    import 題文正規
    from 常識 import 集合
    from 抽的說法 import _抽句, _問, _問中, _問法
    from 比例的說法 import _寫成數字
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2 or not _問.search(句們[-1]) or any((_問.search(x) for x in 句們[:-1])):
        return ''
    前, 問 = _問法(句們[-1])
    if not 問 or not 問.startswith('What is the probability ') or re.search('\\d', _寫成數字(問)):
        return ''
    裝, 動, 倒, 抽了, 抽物 = ([], [], False, 0, set())
    for s in [*句們[:-1], *([前] if 前 else [])]:
        for 段 in _切段(s):
            if (一 := (_抽句(段[:1].upper() + 段[1:]) or _抽一個(段))) is not None:
                if 一[1]:
                    return ''
                抽物 |= {_單(一[0])} - {'one', ''}
                抽了 += 1
                continue
            段 = _寫成數字(段)
            if 抽了:
                return ''
            if len(裝) > 1 and _倒一起(段):
                倒 = True
                continue
            if _沒說幾個.search(段):
                return ''
            if (有 := _裝(段)):
                if 動:
                    return ''
                裝.append(有)
            elif (變 := _動了(段)):
                動.append(變)
            else:
                return ''
    if 抽了 != 1 and (not (抽了 == 0 and 'pick' in _問中(問, '', False)[0])) or not 裝 or (len(裝) > 1 and (not 倒)) or (len(裝) > 1 and 動):
        return ''
    全 = 裝[0][0][1] if len(裝) == 1 and 裝[0][0][0] == '全' else None
    項 = [x for 有 in 裝 for x in (有[0][2] if 有[0][0] == '全' else 有)]
    if any((有[0][0] == '全' for 有 in 裝)) and len(裝) > 1 or (全 is not None and 動):
        return ''
    種們 = [set(w) for _, w in [*項, *((n, w) for _, n, w in 動)]]
    共有 = set.intersection(*種們) if len({frozenset(x) for x in 種們}) > 1 else set()
    頭 = {w[-1] for _, w in 項}
    全物 = 裝[0][0][3] if 裝[0][0][0] == '全' else set()
    if any((d not in 共有 | _什麼都是 | 全物 and len(頭) > 1 and (not all((h == d or 集合.屬於(h, d)['值'] == 1 or ('人' in 文法部件.型別(d) and '人' in 文法部件.型別(h)) for h in 頭))) for d in 抽物)) and (not 省了名(項, 抽物)):
        return ''
    種們 = [frozenset(x - 共有) for x in 種們]
    if any((not x for x in 種們)) or len(set(種們)) < 2 or any((a < b for a in 種們 for b in 種們)):
        return ''
    if any((x not in 種們[:len(項)] for x in 種們[len(項):])) or len(set(種們)) > len(_色):
        return ''
    色 = {x: _色[i] for i, x in enumerate(dict.fromkeys(種們))}
    問了 = _問中(問, '', False)[0]
    成 = ' as a percent' if ' as a percent' in 問了 else ''
    核 = re.sub('^What is the probability (?:of|that)|as a percent|(?:, )?(?:expressed |written )?as a (?:simplified )?fraction(?: in (?:its )?(?:simplest|lowest) (?:form|terms))?|in (?:simplest|lowest) (?:form|terms)|\\?$|\\brandomly\\b|\\bat random\\b', ' ', 問了)
    不 = len(re.findall('\\bnot\\b', 核))
    段們 = re.split('\\bor\\b', re.sub('\\b(?:not|either)\\b', ' ', 核))
    if 'neither' in 核 or re.search('\\b(?:and|both|two|same|again|first|second|then)\\b', 核) or 不 > 1 or (不 and len(段們) > 1):
        return ''
    中 = []
    for 段 in 段們:
        字 = {_單(w) for w in re.findall('[a-z]+', 段)}
        對 = [x for x in 色 if x <= 字]
        if len(對) != 1:
            return ''
        中.append(色[對[0]])
        剩 = 字 - 對[0] - 共有 - {'the', 'a', 'an', 'be', 'is', 'it', 'one', 'that', 'of', 'will', 'color', 'was', 'do', 'she', 'he', 'you'}
        if any((re.search(f'\\b{re.escape(w)}', ' '.join((' '.join(x) for x in 色))) for w in 剩)):
            return ''
        if [w for w in 剩 if not (w in _抽的字() or re.search(f'\\b{re.escape(w)}', 題.lower().split(' probability ')[0]) or w == 'get')]:
            return ''
    if len(set(中)) != len(中):
        return ''
    if 全 is not None:
        出 = [f'A bag contains {全} marbles.']
        有 = [f'{n} of the marbles are {色[k]}' if n is not None else f'the rest are {色[k]}' for (n, _), k in zip(項, 種們)]
        出.append(('' if len(有) == 1 else ', '.join(有[:-1]) + (' and ' if len(有) == 2 else ', and ')) + 有[-1] + '.')
    else:
        列 = [f'{n} {色[k]} marbles' for (n, _), k in zip(項, 種們)]
        出 = ['A bag contains ' + (', '.join(列[:-1]) + (', and ' if len(列) > 2 else ' and ') + 列[-1]) + '.']
        出 += [f"{n} {色[k]} marbles are {('added' if 向 == '多' else 'removed')}." for (向, n, _), k in zip(動, 種們[len(項):])]
    if len(動) > 1:
        return ''
    return ' '.join([*出, 'One marble is drawn at random.', f"What is the probability{成} that it is {('not ' if 不 else '')}{' or '.join(中)}?" if not 成 else f"What is the probability that it is {('not ' if 不 else '')}{' or '.join(中)} as a percent?"])

def _抽的字() -> set:
    from 抽的說法 import _字表
    return {_單(w) for w in _字表['抽']} | {w + 'ing' for w in _字表['抽']} | {_單(w + w[-1] + 'ing') for w in _字表['抽']} | {'picking', 'choosing', 'taking', 'getting', 'drawing'}
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(換(q) or '（不換）')
