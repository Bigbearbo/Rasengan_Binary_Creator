# -*- coding: utf-8 -*-
from __future__ import annotations
import calendar
import re
from 基本.查 import 字式
_數 = '\\d+(?:\\.\\d+)?'
_名 = '[a-z]+(?: [a-z]+)?'
_盒 = '[a-z]+(?:es|s)'
_每箱有 = f"^(?P<前>(?i:{字式('每一個')}) (?:(?:one )?of (?:the )?(?:\\d+|[a-z]+) )?(?P<盒>[a-z]+) (?:has|had|have|holds?|held|contains?|contained) (?:\\d+|[a-z]+) (?P<物>[a-z]+)),? including "
_反 = {'shorter': 'longer', 'longer': 'shorter', 'taller': 'shorter', 'smaller': 'larger', 'larger': 'smaller', 'heavier': 'lighter', 'lighter': 'heavier'}
_星期 = '|'.join(calendar.day_name)
_列們 = ((f'^(?P<前>.*\\b(?:[Oo]n|[Ll]ast|[Tt]his) (?:{_星期})) (?P<後>[A-Z][a-z]+ (?!and\\b)[a-z]+ .+)\\.$', ('{前}, {後}',)), (_每箱有 + '(?:1|one|an?) (?P<樣>[a-z]+) (?P<一>[a-z]+)\\.$', ('{前}', '1 {一} in each {盒單} is {樣}')), (_每箱有 + '(?P<幾>\\d+|[a-z]+) (?P<樣>[a-z]+) (?P=物)\\.$', ('{前}', '{幾} {物} in each {盒單} are {樣}')), (_每箱有 + '(?P<一個>1|one|an?) (?P<類>[a-z]+)\\.$', ('{前}', '1 {物單} in each {盒單} is {類}')), (_每箱有 + '(?P<幾>\\d+|[a-z]+) (?P<類>[a-z]+)\\.$', ('{前}', '{幾} {物} in each {盒單} are {類}')), (_每箱有.replace(',? including ', ', (?:exactly |only |just )?') + '(?P<幾>1|one) of (?:which is|them) (?P<樣>[a-z]+)\\.$', ('{前}', '1 {物單} in each {盒單} is {樣}')), (_每箱有.replace(',? including ', ', (?:exactly |only |just )?') + '(?P<幾>\\d+|[a-z]+) of (?:which are|them) (?P<樣>[a-z]+)\\.$', ('{前}', '{幾} {物} in each {盒單} are {樣}')), (f'^(?P<前>(?P<誰>An?|The) (?P<誰的>[a-z]+(?: [a-z]+)?) (?P<有>has|had|holds?|held|contains?|contained) (?P<裝的>(?:\\d+|[a-z]+) [a-z]+ of (?:\\d+|[a-z]+) (?:[a-z]+ )?(?P<物>[a-z]+))),? (?:and|plus) (?:another|an additional|an extra) (?P<多>\\d+|[a-z]+) (?:[a-z]+ )??(?P=物)\\.$', ('{誰} {誰的} has {裝的} and {多} {物}',)), (f"^(?P<前>.*?(?:\\d+|[a-z]+) (?:[a-z]+ )?(?P<盒>[a-z]+)),? (?:with|containing|holding) (?P<裝>(?:\\d+|[a-z]+) [a-z ]+? and (?:\\d+|[a-z]+) [a-z ]+?) (?:(?:in|on|inside) (?i:{字式('每一個')})(?: of them)?|(?:(?:in|on|inside) )?(?i:{字式('每一個')}) (?P<盒再>[a-z]+))\\.$", ('{前}', 'Each {盒單} has {裝}')), ('^(?P<前>.*\\d.*?),? (?:with|and) no (?:[a-z]+ )?(?:of )?(?:any )?other (?:[a-z]+)(?: [a-z]+)?\\.$', ('{前}',)), ('^(?:Exactly |Only |Just )?(?P<幾>\\d+|[a-z]+) of all (?:of )?(?:the|these|those) (?P<物>[a-z]+) (?P<後>(?:are|were) [a-z]+)\\.$', ('{幾} of the {物} {後}',)), ('^(?P<幾>\\d+|[A-Za-z]+) (?P<什麼>[a-z]+) per (?P<盒>[a-z]+) (?P<後>(?:is|are|was|were) (?:not )?[a-z]+)\\.$', ('{幾} {什麼} in each {盒單} {後}',)), (f"^(?P<前>(?i:{字式('每一個')}) (?!of\\b)[a-z]+(?: [a-z]+)? (?:has|had|gets?|got|holds?|contains?|carries|carried|receives?|received)) (?:an?|(?:its|his|her|their) own) (?P<後>(?!few\\b|lot\\b|couple\\b|dozen\\b|pair\\b|total\\b|number\\b|set\\b|pack\\b|box\\b|bag\\b)[a-z]+(?: [a-z]+)?(?:(?:,| and) .+)?)\\.$", ('{前} 1 {後}',)), (f'^(?:An?|The|One) [a-z]+(?: [a-z]+)? (?P<要>needs|requires|uses|takes) (?P<量>(?:{_數}|\\d+/\\d+|\\d+ \\d+/\\d+|[a-z]+) [a-z]+(?: of [a-z]+(?: [a-z]+)?)?) (?:for (?P<每>one|a|an|1|each|every)|per) (?P<份>[a-z]+)\\.$', ('Each {份} needs {量}',)), (f"^(?:There (?:are|were)|(?:An?|The) [a-z]+(?: of| has| had)) (?P<幾>\\d+|[a-z]+) (?P<群>[a-z]+),? (?:with|has|have) (?P<甲>\\d+|[a-z]+) (?P<什麼>[a-z]+) (?:and|plus) (?:exactly |only |just )?(?P<乙>\\d+|one) (?:separate |distinct |different )?(?P<另>[a-z]+) (?:(?:assigned to|on|in|at|for) )?(?:{字式('每一個')}) (?P<單>[a-z]+)\\.$", ('There are {幾} {群}', 'Each {單} has {甲} {什麼} and {乙} {另}')), (f'^(?P<前>.+ {_數} [a-z]+),? followed by (?P<後>(?:another |an? |{_數} ).+)\\.$', ('{前} and then {後}',)), ('^Every one of (?P<後>(?:the |his |her |their )?(?:\\d+|[a-z]+) [a-z]+ (?!.*\\bincluding\\b).*)$', ('Each of {後}',)), (f'^(?P<前>There (?:are|were) {_數} .+), (?:with|including) (?P<多>{_數} (?:more|fewer) {_名} than {_名})\\.$', ('{前}', 'There are {多}')), (f'^(?P<前>.+ )an? (?P<人>[a-z]+) (?:aged|who is) (?P<歲>\\d+)(?: years old)?(?P<後>,? .+)?\\.$', ('A {人} is {歲} years old', '{前}the {人}{後}')), (f'^To (?:complete|finish|fill) (?:an?|the|her|his|their) (?:set|collection|pack|album|box) of (?P<全>{_數} (?P<物>{_名})), (?P<誰>[A-Z][a-z]+|[Ss]he|[Hh]e) (?:still )?(?:lacks|needs|is missing|is short) (?P<缺>\\d+)(?: more)?(?: (?P=物))?\\.$', ('{誰} needs {缺} more {物} to have {全}',)), (f'^(?P<誰>An? [a-z]+) of (?P<全>\\d+ (?P<物>[a-z]+)) has (?P<甲>\\d+) (?P<甲樣>[a-z]+) (?P=物) and (?P<乙>\\d+) (?P<乙樣>[a-z]+) (?P=物)\\.$', ('{誰} has {全}', '{甲} {物} are {甲樣} {物}', '{乙} {物} are {乙樣} {物}')), (f'^(?P<甲>[Tt]he (?P<甲樣>shorter|longer|taller|smaller|larger|heavier|lighter) (?P<物>[a-z]+)) (?:is|measures) (?P<長>{_數} [a-z]+(?: long| tall)?), which is (?P<差>{_數} [a-z]+) (?P<向>less|more|shorter|longer) than (?:the (?:length|height) of )?(?P<乙>the [a-z]+ (?P=物))\\.$', ('{甲} is {長}', '{乙} is {差} {反向} than {甲後面}')), (f'^(?!.*\\b(?:is|are|was|were)\\b)(?:An? |The )?(?:[a-z]+ )*?[a-z]+ (?P<物>{_名}) in (?P<盒>{_盒}) of (?P<幾>\\d+)\\.$', ('Each {盒單} has {幾} {物}',)), (f'^(?P<甲>An? {_名}) (?P<有>holds|has|contains) (?P<數>\\d+ (?P<物>[a-z]+)),? and (?P<乙>an? {_名}) (?:holds|has|contains) (?P<多>\\d+) (?P<向>more|fewer)\\.$', ('{甲} {有} {數}', '{乙} {有} {多} {向} {物} than the {甲後}')), (f'^The number of (?P<物>{_名}) (?P<在>(?:in|on|at) (?:an?|the) [a-z]+) (?P<動>rose|grew|increased|fell|dropped|decreased) by (?P<幾>\\d+), reaching (?P<後>\\d+)\\.$', ('The number of {物} {在} {動} by {幾}', 'Now there are {後} {物} {在}')))
_先換的 = tuple((列 for 列 in _列們 if '<什麼>' in 列[0] or 'which' in 列[0]))

def 先換(句: str) -> list:
    段們 = 照句(句, _先換的)
    return [str(x) for x, *_ in 段們] or [句]

def 各有一個(句: str) -> list:
    return 照句(句, tuple((列 for 列 in _列們 if 列[1] == ('{前} 1 {後}',))))

def _是一個(後: str) -> bool:
    from 常識.常識預設 import 名詞標
    from 詞形 import 單
    名 = re.split(',| (?:and|for|of|in|on|at|with|to|from|that|which|each|every)\\b', 後)[0].split()[-1]
    import 文法部件
    標 = 名詞標(名).split()
    少量 = 後.startswith('little ') and '可數' not in 標
    return 單(名) == 名 and '不可數' not in 標 and ('錢' not in 文法部件.型別(名)) and (not 少量)

def 照句(句: str, 列們=()) -> list:
    import 單位換算
    import 拆兩句
    from 詞形 import 單
    from 讀者寫行 import 數們
    for 式, 寫法 in 列們 or _列們:
        if not (m := re.match(式, 句)):
            continue
        if 寫法 == ('{前} 1 {後}',) and (not _是一個(m['後'])):
            continue
        if '群' in m.groupdict() and '單' in m.groupdict() and (單(m['群']) != m['單']):
            continue
        補 = {}
        if '反向' in ''.join(寫法):
            補['反向'] = _反[m['甲樣']]
            補['甲後面'] = m['甲'][0].lower() + m['甲'][1:]
        if '盒' in m.groupdict():
            補['盒單'] = 單(m['盒'])
            if '什麼' in m.groupdict() and 補['盒單'] in 單位換算.時間單位():
                continue
        if '裝' in m.groupdict():
            兩段 = m['裝'].split(' and ')
            if m['盒再'] not in (None, 補['盒單']) or not all(((d := 數們(x)) and d[0].位 == 0 for x in 兩段)) or (not 數們(m['前'])) or (補['盒單'] in 單位換算.時間單位()):
                continue
        if '多' in m.groupdict() and '誰的' in m.groupdict() and (not 數們(m['多'])):
            continue
        if '類' in m.groupdict() or ('樣' in m.groupdict() and '物' in m.groupdict() and ('盒' in m.groupdict())):
            補['物單'] = 單(m['物'])
            if '幾' in m.groupdict() and (not (數們(m['幾']) and str(數們(m['幾'])[0].值).isdigit())) or ('一' in m.groupdict() and m['一'] not in (補['物單'], m['物'])):
                continue
        if '乙' in m.groupdict() and '甲' in m.groupdict() and (' ' in m['甲']):
            補['甲後'] = m['甲'].split(' ', 1)[1]

        def 塊(寫: str) -> list:
            出 = []
            for x in re.split('(\\{[^}]+\\})', 寫):
                名 = x[1:-1] if x.startswith('{') else ''
                if 名 in 補:
                    出.append(補[名])
                elif 名:
                    if m[名]:
                        出.append(m.span(名))
                elif x:
                    出.append(x)
            return 出
        出 = 拆兩句.寫(句, *map(塊, 寫法))
        if m.groupdict().get('每'):
            出[0][1].append(('就是每一個', m['每'], m.start('每')))
        return 出
    return []
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for x in sys.argv[1:]:
        print(x, '→', *(y for y, *_ in 照句(x)))
