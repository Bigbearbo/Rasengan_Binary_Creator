# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
import 數詞
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_或 = lambda k: '(?:' + '|'.join(sorted(map(re.escape, _表[k]), key=len, reverse=True)) + ')'
_幾 = '\\d+|[A-Za-z]+(?:-[a-z]+)?'
_車 = '(?P<冠>[Aa]n?|[Tt]he) (?P<車>(?:[a-z]+ )?[a-z]+?)'
_載 = _或('載著')
_沒人 = re.compile(f"(?i)(?:,? (?:and|but|while) |^){_或('沒有人')} (?:gets?|got|boards?|boarded|comes?|came|leaves?|left|joins?|joined)(?: (?:on|off|in|out|aboard|the bus|the train))?(?=\\.$)")
_句們 = [re.compile(f"^{_車} {_載} (?P<n>{_幾}) (?P<物>[a-z]+) {_或('停下來')}(?: (?:at|in|from) [^,.\\d]*?)?(?:(?:,? and|,) (?P<後>.+))?\\.$"), re.compile(f"^{_車} {_或('停下來')}(?: [^,.\\d]*?)? with (?P<n>{_幾}) (?P<物>[a-z]+)(?:(?:,? and|,) (?P<後>.+))?\\.$"), re.compile(f'^{_車} (?:is|was) carrying (?P<n>{_幾}) (?P<物>[a-z]+) when (?P<後>.+)\\.$'), re.compile(f'^[Oo]f (?:the |all )?(?P<n>{_幾}) (?P<物>[a-z]+) (?:on|in|aboard) {_車}, (?P<後>.+)\\.$'), re.compile(f'^(?P<後>(?:{_幾})(?: [a-z]+)? [a-z]+(?: off| out| down)?(?: of)?) {_車} {_載} (?P<n>{_幾}) (?P<物>[a-z]+)\\.$')]

def _是數(字: str) -> bool:
    return 字.isdigit() or all((x in 數詞.整數詞() for x in 字.lower().split('-')))

def _是車(字: str, 物: str) -> bool:
    from 文法部件 import 型別
    尾 = 字.split()[-1]
    return ('車' in 型別(尾) or 尾 in _表['也是車']) and '度量' not in 型別(物)

def _拆(句: str) -> list:
    for 式 in _句們:
        m = 式.match(句)
        if m and _是車(m['車'], m['物']) and _是數(m['n']):
            後 = m['後']
            return [f"{m['冠'][:1].upper()}{m['冠'][1:]} {m['車']} has {m['n']} {m['物']}.", *([f'{後[:1].upper()}{後[1:]}.'] if 後 else [])]
    return [句]

def _問現在(問: str, 車: str, 物: str) -> str:
    if {*re.findall('[a-z]+', 問.lower())} & {*_表['那時候']} or re.search('\\b(?:can|could)\\b', 問):
        return 問
    頭 = f'^How many(?: (?P<問的>{物}|people|passengers))?'
    時 = '(?: (?:now|then|afterwards?|when it (?:leaves|left|departs|departed)(?: (?:the|that) [a-z]+)?|after (?:that|the|this) (?:stop|station)))?'
    if re.match(f'{頭} (?:are|were)(?: still)? on the {車}(?: now)?\\?$', 問):
        return 問
    for 式 in (f'{頭} (?:does|did) (?:the {車}|it) (?:carry|hold|have|contain){時}\\?$', f'{頭} is (?:the {車}|it) (?:carrying|holding){時}\\?$', f"{頭} (?:are|were)(?: still| now)? {_或('在車上')}(?: the {車})?{時}\\?$", f"{頭} (?:will )?{_或('還留著')}(?: (?:{_或('在車上')}|on the {車}|the trip|the ride|the journey))?{時}\\?$"):
        if (m := re.match(式, 問)):
            return f"How many {m['問的'] or 物} are on the {車} now?"
    return 問

def 照題(題: str) -> str:
    import 題文正規
    身們 = 題文正規.切句(題)
    if len(身們) == 1 and (m := re.match('^After (?P<事>.+), (?P<問>how many .+\\?)$', 身們[0])):
        身們 = [f"{m['事']}.", f"H{m['問'][1:]}"]
    if len(身們) < 2:
        return 題
    前 = [y for i, x in enumerate(身們[:-1]) for y in (_拆(x) if i == 0 else [x])]
    頭 = re.match(f'^(?:{_車} (?:has|had|(?:is|was) carrying|carries|carried|holds|held|starts with|started with|begins with|began with) (?P<n>{_幾}) (?P<物>[a-z]+)|There (?:are|were) (?P<n二>{_幾}) (?P<物二>[a-z]+) (?:on|in|aboard) (?:an?|the) (?P<車二>(?:[a-z]+ )?[a-z]+))(?P<趟> on its first trip)?\\.$', 前[0])
    if not 頭 or not _是車(頭['車'] or 頭['車二'], 頭['物'] or 頭['物二']) or (not _是數(頭['n'] or 頭['n二'])) or (len(前) < 2) or re.search('(?i)\\b(?:seats?|each|every|per|capacity)\\b', 題):
        return 題
    if 頭['趟'] and len(re.findall('\\btrip', 題)) == 1:
        前[0] = 前[0].replace(頭['趟'], '')
    前 = [x for y in 前 if (x := _沒人.sub('', y)) not in ('', '.')]
    新 = ' '.join([*前, _問現在(身們[-1], 頭['車'] or 頭['車二'], 頭['物'] or 頭['物二'])])
    return 新 if len(前) > 1 and 新 != ' '.join(身們) or (len(身們) > 1 and 新 != 題) else 題
