# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 單位換算
_成 = '(?:\\d+(?:\\.\\d+)?(?:%| percent\\b)|\\d+/\\d+|\\b(?:an? |one[- ]|1[- ]|two[- ]|three[- ])?(?:half|quarters?|thirds?|fourths?|fifths?|tenths?)\\b)'
_數 = re.compile(f'(?i)\\$ ?(?P<元>\\d+(?:\\.\\d+)?)|(?P<成>{_成})|(?P<元二>\\d+(?:\\.\\d+)?) dollars?\\b|(?P<數>(?<![\\d.])\\d+(?:\\.\\d+)?\\b)')
_定成 = re.compile('(?i)\\b(?:is|are|was|were|at|for|pays?|paid|equals?|costs?)(?: only| just)? ?$')
_的 = re.compile("(?i)^ of (?:the |its |that |this |his |her |their )?(?:(?P<起>\\$|(?:original|initial|purchase|wholesale|acquisition|production|total|store's) cost\\b|cost\\b|original\\b|initial\\b|starting\\b|purchase price|(?:[a-z]+ )?cost price|[a-z ]*?\\bcost of)|(?P<現>(?:[a-z-]+ )*?(?:price|amount|size|value)))")
_問終 = re.compile('(?i)\\b(?:(?:final|new|(?:re)?sale|selling|resulting|current) (?:price|value)|pays?|paid|charged|(?:is|was) it sold for|sells? for|for how much (?:does|did|will) [a-z ]+? sell|cost now|worth now|sold for)\\b')
_問賺 = re.compile('(?i)\\b(?:profit|earn|gain|make)\\b')
_問差 = re.compile('(?i)\\b(?:how (?:much|large|big) (?:is|was) the (?:discount|markup|reduction|increase)|(?:discount|markup|reduction) amount|amount of the (?:discount|markup|reduction)|net (?P<升>increase|gain)|net (?P<降>decrease|loss)|how much (?:(?P<升三>more|higher|greater)|(?P<降三>less|cheaper|lower))|by how (?:much|many [a-z]+) (?:is|was) [^?]*?(?:(?P<升四>higher|above|more|greater)|(?P<降四>lower|below|less|cheaper))|by how (?:much|many [a-z]+) did [^?]*?(?:(?P<升二>rise|increase|grow|go up)|(?P<降二>fall|drop|decrease|shrink|go down)))\\b')
_比的 = re.compile('(?i)\\b(?:than|below|above|difference|compared?|original(?:ly)?)\\b')
_不碰 = re.compile('(?i)\\b(?:each|every|per|if|might|may|not|never|twice|times|average|interest|tip|both|another (?!\\d)|other|two|first|ratio|probability|than|again)\\b')

def _份(字: str):
    import 價錢說法 as 價
    return 價.值(字)

def _進出(段: str) -> str:
    import 文法部件
    import 詞形
    向們 = {文法部件.動向(原) for w in re.findall('[a-z]+', re.split('(?i)\\b(?:of|in|is) (?:what|it)\\b', 段.lower())[0]) if (原 := 詞形.動詞原形(w)) and 原 not in ('have', 'be')} & {'得', '失', '看情況'}
    return {frozenset({'得'}): '升', frozenset({'失'}): '降'}.get(frozenset(向們), '升' if 向們 == {'看情況'} and re.search('(?i)\\badds?\\b|\\badded\\b', 段) else '')

def _幾個(前們: list, 問: str):
    import 詞形
    if not (頭 := re.match('(?i)^(?:an? |the )?[a-z]+(?: [a-z]+)? (?:has|had|contains?|holds?) (\\d+) ([a-z]+)\\.$', 前們[0])):
        return None
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    物, 變 = (幹(頭[2]), [])
    if not re.search(f'(?i)\\bhow many (?:[a-z]+ )?{頭[2]}\\b[^?]*\\b(?:left|remain\\w*|now|have|has|in it)\\b', 問):
        return None
    for 段 in [x for 句 in 前們[1:] for x in re.split('(?i), and then |, then |,? and then |,? and |, ', 句.rstrip('.'))]:
        們 = list(_數.finditer(段))
        往 = _進出(段)
        if len(們) != 1 or not 往:
            return None
        m, 後 = (們[0], 段[們[0].end():].strip().lower())
        if m['成']:
            if 後 and (not re.match('of (?:it|them|what|the rest|the remaining|its (?:current )?stock|the [a-z]+$)', 後)) and (not re.match('(?:its|the|his|her) (?:current |remaining )?(?:stock|supply|[a-z]+)$', 後)) or re.search('\\boriginal|\\bnew\\b', 後):
                return None
            變.append((往, '成', _份(m['成']), False))
        else:
            字 = [w for w in re.findall('[a-z]+', 後) if w not in ('more', 'new', 'extra', 'additional', 'other')]
            if not m['數'] or (字 and 幹(字[0]) != 物):
                return None
            變.append((往, '元', F(m['數']), False))
    return (F(頭[1]), 變) if 變 and any((x[1] == '成' for x in 變)) and any((x[1] == '元' for x in 變)) else None

def _往(段: str, 位: int, 尾: int) -> str:
    import 價錢說法 as 價
    import 量的說法 as 量
    後, 前 = (段[尾:], 段[:位])
    if (m := re.match('(?i)^ (?:(?P<降>off|less|lower|below|cheaper|loss|discount|reduction|markdown)|(?P<升>more|higher|above|over|profit|markup|increase|gain|(?:sales )?tax))\\b', 後)):
        return '降' if m['降'] else '升'
    if (m := re.search('(?i)\\b(?:(?P<降>loss|discount|reduction|markdown)|(?P<升>profit|markup|increase|gain|tax|tip|surcharge))(?: of| is)? ?$', 前)):
        return '降' if m['降'] else '升'
    if (m := re.search('(?i)\\b(?:marks?|marked|marking)\\b(?! price)(?: (?:it|them|the [a-z ]+?|a))?(?: (?P<下>down))?', 前)):
        return '降' if m['下'] or re.search('(?i)\\bdown\\b', 段) else '升'
    if (v := 價.往(前 + ' ' + 後)):
        return {'漲': '升', '跌': '降'}.get(v, '')
    return 量._哪邊(前 + '7%' + 後)
_那年 = re.compile('(?i),? (?:in |during |over )?(?:(?:the )?(?:1|one|first|second|next) (?:year|month|week|day)|the next)\\b(?=,| and| but|[.])')

def _段們(文: str) -> list:
    文 = re.sub('(?i)(^|(?<=[.] ))before ([a-z]+ing [^,]+), ([^.]+)\\.', lambda m: f'{m[3][:1].upper()}{m[3][1:]}, then {m[2]}.', 文)
    文 = re.sub('(?i)(^|(?<=[.] ))after ([a-z]+ing [^,]+), ', '\\2, then ', 文)
    出 = []
    for 塊 in re.split('(?i)(?<=[a-z%\\d])\\. |, then |,? (?:and|but)(?: then| later)? |, | before (?=[a-z]+ing\\b)', 文.rstrip('. ')):
        if 出 and (not _數.search(出[-1])):
            出[-1] = f'{出[-1]} ; {塊}'
        else:
            出.append(塊)
    return 出

def _讀(前們: list):
    起, 是錢, 變, 付 = (None, False, [], None)
    for 段 in _段們(' '.join(前們)):
        們 = list(_數.finditer(段))
        if not 們:
            if _往(段, 0, 0):
                return None
            continue
        if any((not _數.search(x) and _往(x, 0, 0) for x in 段.split(' ; '))):
            return None
        等 = []
        for m in 們:
            元 = m['元'] or m['元二']
            if (元 or m['數']) and 起 is None:
                if m is not 們[0] and (not re.search('(?i)\\b(?:of|to) (?:the |its |a |an )?$', 段[:m.start()])):
                    return None
                起, 是錢 = (F(元 or m['數']), bool(元))
                continue
            if m['數']:
                return None
            if 元 and re.search('(?i)\\bpa(?:ys?|id)(?: the [a-z]+)?(?: with)?(?: an?)? ?$', 段[:m.start()]) and (付 is None):
                付 = F(元)
                continue
            if 元 and re.search('(?i)\\b(?:at|for|to) ?$', 段[:m.start()]):
                return None
            等.append(m)
        if 等 and 起 is None:
            return None
        for m in 等:
            if len(等) > 1:
                return None
            留 = lambda a, b: re.sub('\\$ ?\\d+(?:\\.\\d+)?', '', 段[a:b])
            前, 後 = (段[:m.start()], 段[m.end():])
            的 = _的.match(後)
            if m['成'] and (not 的) and re.match('(?i) of\\b(?! \\$)', 後) and (not re.match('(?i) of (?:it|its value|them|what (?:is|it|he|she|they)|the (?:rest|remaining))\\b', 後)):
                return None
            if m['成'] and re.search('(?i)\\b(?:to|at)(?: only| just)? ?$', 前) and _往(前, len(前), len(前)):
                差 = _份(m['成']) - 1
                if not 差 or (後.strip() and (not 的) and (not re.match('(?i)^ of (?:it|its value)\\b|^[ ,]*$', 後))):
                    return None
                變.append(('升' if 差 > 0 else '降', '成', abs(差), bool(的 and 的['起'])))
                continue
            if m['成'] and 的 and _定成.search(前) and (not re.search('(?i)\\b(?:loss|profit|discount|gain|markup)\\b', 前[-20:])):
                差 = _份(m['成']) - 1
                if not 差:
                    return None
                變.append(('升' if 差 > 0 else '降', '成', abs(差), bool(的['起'])))
                continue
            前二, 後二 = (留(0, m.start()), 留(m.end(), len(段)))
            往 = _往(前二 + 段[m.start():m.end()] + 後二, len(前二), len(前二) + m.end() - m.start())
            if not 往 and 變 and re.match('(?i)^(?:then |again )?by\\b', 段.strip()):
                往 = 變[-1][0]
            if not 往:
                return None
            變.append((往, '成' if m['成'] else '元', _份(m['成']) if m['成'] else F(m['元'] or m['元二']), bool(的 and 的['起'])))
    return (起, 是錢, 變, 付) if 起 and 變 else None

def _做完(起, 變: list, 先, 問一題):
    句, 現, n = ([f'The price was {先.寫(起)} dollars.'], 起, 0)
    for i, (往, 種, 幾, 是起) in enumerate(變):
        動 = 'increased' if 往 == '升' else 'decreased'
        if 種 == '成' and 是起 and i:
            if not (多 := 先.答(問一題, f'The price was {先.寫(起)} dollars. The price increased by {_寫成(幾)}. By how much did the price rise?')):
                return None
            種, 幾 = ('元', 多)
        句.append(f"{('Then the' if i else 'The')} price {動} by {(_寫成(幾) if 種 == '成' else 先.寫(幾) + ' dollars')}.")
    return ' '.join([*句, 'What is the price now?'])

def _寫成(v) -> str:
    import 價錢說法 as 價
    return 價.寫成(v)
_反 = [re.compile(f"(?i)^(?:[a-z' ]+ )??(?:\\$ ?)?(?P<幾>\\d+(?:\\.\\d+)?)(?![%\\d.])(?P<物>[^.,%\\d]*?),? (?:which |that )?(?:is|are|was|were|represents?|equals?|makes? up|made up|accounts? for|amounts? to) (?P<成>{_成}) of (?P<全>[^.,]+)\\.$"), re.compile(f'(?i)^(?P<成>{_成}) of (?P<全>[^.,\\d]+?), or (?:\\$ ?)?(?P<幾>\\d+(?:\\.\\d+)?)(?P<物>[^.,%\\d]*), [^\\d]+\\.$'), re.compile(f'(?i)^(?P<成>{_成}) of (?P<全>[^.,\\d]+?) (?:is|are|was|equals?|amounts? to) (?:an? )?(?:\\$ ?)?(?P<幾>\\d+(?:\\.\\d+)?)(?P<物>[^.,%\\d]*)\\.$')]

def _反推(前們: list, 問: str) -> str:
    import 詞形
    if len(前們) != 1 or re.search('\\d', 問) or re.search('(?i)\\b(?:left|remain\\w*|rest|more|not|other|less|sale|new|final|now)\\b', 問):
        return ''
    句 = re.sub('(?i),? (?:since|because|as) [^.]*\\.$', '.', 前們[0])
    if not (m := next((m for 樣 in _反 if (m := 樣.match(句))), None)):
        return ''
    幹 = lambda s: {詞形.幹(w) or 詞形.動詞原形(w) or w for w in re.findall('[a-z]+', s.lower())} - {'the', 'a', 'an', 'of', 'his', 'her', 'its', 'in', 's', 'is', 'are', 'what', 'how', 'many', 'much', 'do', 'be', 'original'}
    起 = re.compile('(?i)\\b(?:original(?:ly)?|start(?:ed|ing)?|began|initial(?:ly)?|at first)\\b')
    if not (幹(m['全']) & 幹(問) or (起.search(m['全']) and 起.search(問)) or (re.search('(?i)\\bcan it hold\\b', 問) and 'capacity' in m['全'])) or not 0 < _份(m['成']) < 1:
        return ''
    from 概念 import 一群的一份
    if not 一群的一份.問的是它(m['物'], 問):
        return ''
    return f"{_寫成(_份(m['成']))} of a number is {m['幾']}. What is the number?"

def 先算(題: str, 問一題) -> str:
    import 先算再問 as 先
    *前們, 問 = 先.句們(re.sub('[’‘]', "'", 題)) or ['']
    if not 前們 or not 問.endswith('?') or (not re.search(f'(?i){_成}', ' '.join(前們))):
        return ''
    if (反 := _反推(前們, 問)):
        return 反
    前們 = [_那年.sub('', x) for x in 前們]
    if (個 := _幾個(前們, 問)):
        return _做完(*個, 先, 問一題) or ''
    if _不碰.search(' '.join(前們)) or any(((u := 單位換算.單位(w)) and u.dim.endswith('時間') for w in re.findall('[a-z]+', ' '.join(前們).lower()))) or re.search('(?i)\\bpercent\\w*\\b|%', 問) or ((讀 := _讀(前們)) is None):
        return ''
    起, 是錢, 變, 付 = 讀
    if (m := re.search('(?i)\\bfrom (?:a |the )?\\$ ?(\\d+(?:\\.\\d+)?)', 問)):
        付 = F(m[1])
    elif re.search('\\d', 問):
        return ''
    差 = _問差.search(問)
    if not 是錢 and (not 差):
        return ''
    if not (句 := _做完(起, 變, 先, 問一題)):
        return ''
    if re.search('(?i)\\bchange\\b', 問):
        末 = 先.答(問一題, 句) if 付 else None
        return f'Tom has {先.寫(付)} dollars. Tom spends {先.寫(末)} dollars. How many dollars does Tom have left?' if 末 and 付 > 末 else ''
    if 付 is not None:
        return ''
    if 差 or (_問賺.search(問) and (not _問終.search(問))):
        if 差 and (not any(差.groupdict().values())) and (len(變) != 1) or (not 差 and re.search('(?i)\\btax\\b', ' '.join(前們))):
            return ''
        末 = 先.答(問一題, 句)
        if not 末 or 末 == 起:
            return ''
        升 = bool(差 and (差['升'] or 差['升二'] or 差['升三'] or 差['升四'])) if 差 and any(差.groupdict().values()) else 末 > 起 if 差 else True
        if 升 != (末 > 起):
            return ''
        return f'Tom has {先.寫(max(末, 起))} dollars. Tom spends {先.寫(min(末, 起))} dollars. How many dollars does Tom have left?'
    return 句 if _問終.search(問) and (not _比的.search(問)) else ''
