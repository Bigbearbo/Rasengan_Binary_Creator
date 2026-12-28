# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _或(項: str) -> str:
    return '(?:' + '|'.join(_表[項]) + ')'

def _第(k: int) -> str:
    return f"{k}{('th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th'))}"

def 先換(題: str, 問一題) -> str:
    return _照說法(題, 問一題) or _看兩段(題)

def _字們(文: str) -> set:
    import 詞形
    文 = re.sub("(?i)\\b(?:in|at|along|inside|from|for|by|under|near|on|onto) (?:the|a|an|this|that|these|his|her|their|its|today)(?: [a-z']+){1,3}(?= (?:are|is|were|was|have|has|had)\\b|[,.;?]|$)", ' ', 文)
    return {詞形.動詞原形(詞形.幹(w) or w) or 詞形.幹(w) or w for w in re.findall('[a-z]+', re.sub("['’]s\\b", '', 文.lower()))} - {*_表['不算的字']}

def _看兩段(題: str) -> str:
    import 題文正規
    import 詞形
    from . import 一進一出 as 進出
    if re.search(f"(?i)\\b{_或('不碰')}\\b", re.sub('(?i)\\bif (?=[^.]*\\d[^.]*, how many)', '', 題)):
        return ''
    *身, 問 = [進出._數字(x.strip()) for x in 題文正規.切句(題) if x.strip()] or ['']
    if (m := re.match('((?:If|With|When|Among|Of|Out of|Since|From) .*\\d.*), (how many .+)$', 問)):
        身, 問 = ([*身, m[1] + '.'], m[2])
    問低 = 問.lower()
    if re.search('\\d', 問) and (m := re.search(' (?:on|in|from|out of|of|among) (?:the |a |an )?(?:[a-z]+ )?(?:[a-z]+ of )?\\d+ [a-z]+\\?$', 問)):
        身, 問低 = ([*身, m[0].strip(' ?') + '.'], 問低[:m.start()] + '?')
    if re.search('\\d', 問低) or not re.match('how many\\b', 問低) or re.search('\\b(?:more|fewer|than|both|in all|altogether|total)\\b', 問低):
        return ''
    文 = ' '.join(身)
    文 = re.sub('\\b[Oo]ne\\b(?= (?:[a-z]+ ){0,3}(?:out of|in|of|from|for) every)', '1', 文)
    m = re.search(f'\\b(?P<子>\\d+) (?P<前>(?:[a-z]+ ){{0,3}}?)(?:out of|in|of|from|for) every (?P<k>\\d+)\\b', 文) or re.search(f"\\b{_或('一組')} of (?P<k>\\d+)\\b(?P<前>)[^.]*?(?:includes?|contains?|has|with|tucking in|adding|putting in|using) (?P<子>\\d+)\\b", 文)
    if not m:
        return ''
    餘下 = [x for x in re.finditer('\\d+(?: ([a-z]+(?: [a-z]+)?))?', 文) if not m.start() <= x.start() < m.end()]
    子, k = (int(m['子']), int(m['k']))
    if len(餘下) != 1 or not 0 < 子 < k or int((總 := re.match('\\d+', 餘下[0][0])[0])) % k:
        return ''
    起 = max(文.rfind('. ', 0, m.start()) + 2, 0) if '. ' in 文[:m.start()] else 0
    句 = 文[起:].split('. ')[0]
    if not (分 := re.search(f"(?i)(?:,| and| while| but| leaving| with)*(?: filling| all)*(?: the)? \\b{_或('其餘')}\\b", 句)) or 分.start() < m.end() - 起 - 1:
        if 分 is None and (m2 := re.search(f"(?i)[^.]*\\b{_或('其餘')}\\b[^.]*", 文[起 + len(句):])):
            甲段, 乙段 = (句, m2[0])
        else:
            甲段, 乙段 = (句, '')
    else:
        甲段, 乙段 = (句[:分.start()], 句[分.start():])
    甲段 = 甲段[m.start() - 起:].split(' instead of ')[0].split(' rather than ')[0]
    乙段 = re.sub(f"(?i)\\b{_或('其餘')}\\b", ' ', 乙段)
    物 = _字們(' '.join((x[1] or '' for x in 餘下))) & (_字們(甲段) | _字們(' '.join(身[:1])))
    甲, 乙 = (_字們(甲段) - 物, _字們(乙段) - 物)
    甲, 乙 = (甲 - 乙, 乙 - 甲)
    問字 = _字們(問低)
    反 = any((re.search(f'\\b(?:not|un|non-?)\\s?(?:have |an? )?{w}', 問低) for w in 甲))
    是餘, 是那 = (反 or bool(乙 & 問字), not 反 and bool(甲 & 問字))
    if 是餘 == 是那 or 甲 & set(_表['不是樣子']):
        return ''
    return f"There are {總} tiles. {子}/{k} of the tiles are red. The rest are blue. How many tiles are {('red' if 是那 else 'blue')}?"

def _照說法(題: str, 問一題) -> str:
    import 數詞
    import 題文正規
    import 詞形
    from . import 一進一出 as 進出
    句們 = [進出._數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    if len(句們) < 2 or re.search(f"(?i)\\b{_或('不碰')}\\b", 題):
        return ''
    *身, 問 = 句們
    文 = ' '.join(身)
    if re.search(f'(?i)\\b(?:one|1)(?: [a-z]+)? (?:in|out of|of|from) every (?:few|several|couple)\\b', 文):
        from 事實種類 import 分不清
        raise 分不清('幾個裡有一個，沒說是幾個')
    子 = ''
    if (m := re.search('\\b(\\d+)(?= (?:[a-z]+ ){0,2}(?:out of|in|of|from) every \\d+ )', 文)):
        子, 文 = (m[1], 文[:m.start()] + '1' + 文[m.end():])
        子 = '' if 子 == '1' else 子
    文 = re.sub('\\b[Ee]very ([a-z]+)(?= [a-z])', lambda m: f'every {_第(數詞.第幾[m[1]])}' if 數詞.第幾.get(m[1], 0) > 2 else m[0], 文)
    文 = re.sub('\\b[Ee]very (?:group|set|row|block|batch|bunch) of (?=\\d)', 'every ', 文)
    文 = re.sub('\\b(?:[Oo]ut of|[Ii]n|[Ff]or|[Oo]f)(?: every| each) (?=\\d)', 'every ', 文)
    文 = re.sub('\\b(?:exactly |just |only )?[Oo]ne\\b(?= (?:[a-z]+ ){0,3}(?:every|out of|of (?:the|every)|in (?:a|each|every)|is|in \\d))|\\b(?:exactly |just |only )?one\\b', '1', 文)
    單 = 那 = k = ''
    if (m := re.search('\\bevery (\\d+)(?:th|st|nd|rd) ([a-z]+)(?: (?:in|of|on|along) [^.;]*?)? (?:is|was|gets|comes) (?:painted |colored |marked )?([a-z]+)\\b', 文, re.I)):
        k, 單, 那 = m.groups()
    elif (m := re.search('\\bevery (\\d+)(?: ([a-z]+))?,? (?:has |have |includes? |contains? |there is |comes? with )?1(?: ([a-z]+))?(?: is| has| are)?(?: an?| painted| colored)? ([a-z]+(?: [a-z]+)?)\\b', 文, re.I)):
        k, 單 = (m[1], m[2] or '')
        那 = f"{m[3] or ''} {m[4]}"
    elif (m := re.search('\\b1(?: ([a-z]+(?: [a-z]+)?))? (?:out of |in |of |from )?every (\\d+)(?: (?!is\\b|was\\b|are\\b)([a-z]+))?(?: (?:is|was|are) (?:an? |painted |colored |marked )?([a-z]+))?', 文, re.I)):
        k, 單 = (m[2], m[3] or '')
        那 = m[4] or m[1] or ''
        單 = 單 or (m[1] if m[4] else '') or ''
    elif (m := re.search(f"\\b{_或('一組')} of (\\d+)\\b", 文)) and (n := re.search('\\b1 ([a-z]+) ([a-z]+)\\b(?=[^.;]*\\b(?:per|each|every)\\b)', 文)):
        k, 那, 單 = (m[1], n[1], n[2])
    if not k or int(k) < 2:
        return ''
    內 = next((x.start() for x in re.finditer('\\d+', 文) if x.start() >= m.start() and x[0] == k))
    其他 = [(x[0], 文[x.end():x.end() + 60]) for x in re.finditer('\\d+', 文) if x.start() != 內 and x[0] != '1']
    組 = re.search(f"\\b(\\d+) {_或('一組')} of {k}\\b", 文)
    後事 = [x for x in 其他 if re.match(' of the ', x[1])]
    總們 = [x for x in 其他 if x not in 後事 and (not (組 and x[0] == 組[1]))]
    if 組 and (not 總們):
        果 = 問一題(f'There are {組[1]} boxes. Each box has {k} marbles. How many marbles are there in all?')
        if 果['判'] != '答':
            return ''
        總 = str(果['答'])
    elif len(總們) == 1 and (not 組):
        總 = 總們[0][0]
    else:
        return ''
    物 = 單 and (詞形.幹(單) or 單) or next((詞形.幹(w) for w in re.findall('[a-z]+', 總們[0][1] if 總們 else '')[:3] if 詞形.幹(w) and 詞形.幹(w) != w), '')
    if not 物 or not 總.isdigit() or int(總) % int(k):
        return ''
    全物 = {w for x in 總們 for w in (re.findall('[a-z]+', x[1])[:4] if not re.match(' (?:is|are|was|were|and|in|on)\\b|\\W', x[1] or '.') else [])}
    那字 = {詞形.幹(w) or w for w in 那.split()} - {物, '', 'a', 'an', 'the', 'is'}
    if not 那字 or 那字 & set(_表['不是樣子']):
        return ''
    if 全物 and (not {物, 物 + 's'} & {詞形.幹(w) or w for w in 全物} | {物} & 全物) and (not any(((詞形.幹(w) or w).endswith(物) for w in 全物))):
        return ''
    餘 = re.search(f"(?i)\\b{_或('其餘')}\\b(?: of the)?(?: ones?)?(?: {物}[a-z]*)?(?: (?:are|is|were|have|all))* ((?:[a-z]+ ?){{1,3}})", 文)
    餘字 = {詞形.幹(w) or w for w in (餘[1].split() if 餘 else [])} - {物, '', 'a', 'of', 'the', 'in', 'on', 'each', 'block'} - 那字
    問低 = 問.lower().split(' rather than ')[0].split(' instead of ')[0]
    if re.search('\\d', 問低) or not re.search('\\b(?:how many|number)\\b', 問低) or re.search('\\b(?:more|fewer|than|both)\\b|\\bhow many (?:groups|rows|blocks|sets)\\b', 問低):
        return ''
    問字 = {詞形.幹(w) or w for w in re.findall('[a-z]+', 問低)}
    樣 = next(iter(sorted(那字)))
    不 = any((re.search(f'\\b(?:not|un|non-?)\\s?(?:an? )?{w}', 問低) for w in 那字))
    是餘, 是那 = (不 or bool(餘字 & 問字), not 不 and bool(那字 & 問字))
    if 是餘 == 是那:
        return ''
    頭 = f'There are {總} tiles. ' + (f'{子}/{k} of the tiles are red.' if 子 else f'Every {_第(int(k))} tile is red.') + ' The rest are blue.'
    if 子 and (not int(子) < int(k)):
        return ''
    本 = f"{頭} How many tiles are {('red' if 是那 else 'blue')}?"
    if not 後事:
        return 本
    餘 = 餘[1].split()[0] if 餘 else ''
    if len(後事) != 1 or not 是餘 or (not re.match(f" of the (?:(?:un|non-?){樣}|{餘 or '@'}|others|rest|remaining)\\b", 後事[0][1])) or (not re.search('\\b(?:still|left|remain\\w*|not)\\b', 問低)):
        return ''
    果 = 問一題(本)
    if 果['判'] != '答':
        return ''
    return f"There are {果['答']} marbles in a bag. {後事[0][0]} marbles are taken out. How many marbles are left in the bag?"
