# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 拆兩句
import 詞形
from 基本.共用 import 表
from 基本.查 import 字式, 用處的字
_寫每, _寫最多, _寫裝 = ('Each ', ' at most ', ' can hold at most ')
_一 = 字式('每一個')
_比 = 字式('跟誰比')
_其餘 = 'the rest'
_多 = '|'.join(表()['範圍的說法']['最多'])
_能 = 'can|may|could|should|will|is allowed to'
_裝 = 字式('裝得下')
_數 = '(?:\\d[\\d,]*|[a-z]+(?:-[a-z]+)?)'
_名 = '[a-z]+(?: [a-z]+)?'
_沒有超過 = re.compile(f'^(?:No|Not one|No single) (?P<箱>{_名}) (?P<能>{_能}) (?P<動>[a-z]+) more {_比} (?P<後>{_數} {_名})(?P<又>,? and .+)?\\.$')
_那些裡的 = re.compile(f'^(?i:{_一}|an?) (?P<箱>{_名}) (?P<能>{_能}) (?P<動>{_裝}) (?:{_多}) (?P<幾>{_數}) of (?:the|these|those) (?P<總>\\d[\\d,]*) (?P<物>{_名})\\.$')
_用的箱 = re.compile(f'^(?P<前>.*\\b(?P<總>\\d[\\d,]*) (?P<物>{_名}?)) (?:using|into|in|with) (?P<箱>[a-z]+) (?:that|which) (?:can )?(?:{_裝}) (?:{_多}) (?P<幾>{_數})(?: (?P<物二>[a-z]+))?(?: {_一})?\\.$')
_分成組 = re.compile(f'^(?P<前>.*\\b\\d[\\d,]* (?P<物>{_名}?)) (?:who|that|which) (?:must|have to|need to|should|are to|will) be (?:divided|split|put|placed|arranged|separated|organized) into (?P<箱>[a-z]+) of (?:{_多}) (?P<幾>{_數})(?: [a-z]+)?\\.$')
_和箱子 = re.compile(f'^(?P<前>[A-Z].*? (?:has|have|had) (?P<總>\\d[\\d,]*) (?P<物>[a-z]+)) and (?P<箱>[a-z]+) of (?P<幾>\\d+) (?P<物二>[a-z]+)\\.$')
_坐不超過 = re.compile(f'^(?i:{_一}) (?P<箱>{_名}) (?P<動>[a-z]+) (?P<多>{_多}) (?P<後>{_數}(?: [a-z]+)?)\\.$')
_最多在後 = re.compile(f'^(?i:{_一}|an?) (?P<箱>{_名}) (?:can )?(?P<動>{_裝})s? (?P<後>\\d[\\d,]* {_名}){_寫最多.rstrip()}\\.$')
_開車的 = re.compile('^(?P<前>.*\\d.*?),? (?:excluding|not including|not counting|besides|in addition to|apart from) (?:the|its|a|an|their) (?P<人>[a-z]+)(?P<又>,? and .+)?\\.$')
_每個要一個 = re.compile(f'^(?P<前>.*\\d.*), (?P<一>one|\\d+) (?:is |are )?(?:needed|required) (?:{_一}|for (?:{_一})) (?P<箱>[a-z]+)\\.$')
_給幾個人 = re.compile(f'^(?P<前>{_數} (?P<甲>[a-z]+) (?:are|is) available) for (?P<後>\\d[\\d,]* {_名})\\.$', re.I)
_一群 = re.compile('^(?:An? (?:group|party|crowd|total) of|All(?: of)?(?: the)?) (?P<群>\\d[\\d,]* [a-z]+) (?P<動>must|needs?|has to|have to)(?P<後> .+)\\.$')
_要載的 = re.compile('^ (?:transport|transportation|an? ride|rides|travel|to travel|seats?|seating)\\b')
_要座位 = re.compile(f'^(?:An? |The )[a-z]+ (?:requires?|needs?) (?:seating|seats|room|places|space) for (?P<群>\\d[\\d,]* {_名})\\.$')
_倒掉再裝 = re.compile(f'^After (?P<前>\\d[\\d,]* [^,]+), {_其餘} (?:is|are|was|were) (?:divided|poured|put|packed|placed|split|distributed) into (?P<箱>[a-z]+s) (?:holding|containing|of|that hold) (?P<後>\\d+ [a-z]+)(?: (?:{_一}))?\\.$')
_已經有的 = re.compile(f'^(?P<幾>{_數}) (?P<箱>[a-z]+s) with (?P<後>\\d+ {_名})(?: (?:{_一}))? are already (?:available|there|booked|reserved|ready)\\.$', re.I)
_多派的 = re.compile(f"^(?P<又>(?:{字式('又一份')}) )(?P<箱>[a-z]+s) have (?P<後>\\d+ {_名}) (?:{_一})\\.$", re.I)
_都是這樣 = re.compile('^(?P<前>The [a-z]+s) all (?P<後>(?:have|are|come|look) [^\\d]+)\\.$')

def _原(動: str) -> str:
    return 詞形.動詞原形(動) or 動

def 是開車的(人: str) -> bool:
    from 常識 import 集合
    return 集合.屬於(人, 'operator', 用候選=False).get('值') == 1

def _又(句: str, m) -> list:
    if not m['又']:
        return []
    起 = m.start('又') + m['又'].index('and ') + 4
    return [[(起, m.end('又')), '.']]

def 拆(句: str) -> list:
    if not 句.isascii() or 句.rstrip().endswith('?'):
        return []
    塊 = lambda m, 名: (m.start(名), m.end(名))
    if (m := _沒有超過.match(句)):
        (段, _), *餘 = 拆兩句.寫(句, [_寫每, 塊(m, '箱'), ' ', 塊(m, '能'), ' ', 塊(m, '動'), _寫最多, 塊(m, '後'), '.'], *_又(句, m))
        return [(段, [('沒有一個', '0', 0)]), *餘]
    if (m := _那些裡的.match(句)):
        return 拆兩句.寫(句, ['There are ', 塊(m, '總'), ' ', 塊(m, '物'), '.'], [_寫每, 塊(m, '箱'), _寫裝, 塊(m, '幾'), ' ', 塊(m, '物'), '.'])
    if (m := (_用的箱.match(句) or _分成組.match(句))) and 詞形.單(m['箱']) != m['箱']:
        return 拆兩句.寫(句, [塊(m, '前'), '.'], [_寫每, 詞形.單(m['箱']), _寫裝, 塊(m, '幾'), ' ', 塊(m, '物'), '.'])
    if (m := _和箱子.match(句)) and m['物'] == m['物二'] and (詞形.單(m['箱']) != m['箱']):
        return 拆兩句.寫(句, [塊(m, '前'), '.'], [_寫每, 詞形.單(m['箱']), ' holds ', 塊(m, '幾'), ' ', 塊(m, '物二'), '.'])
    if (m := _坐不超過.match(句)) and (m['多'] != _寫最多.strip() or _原(m['動']) == 'take') and (_原(m['動']) in 用處的字('裝得下')):
        return 拆兩句.寫(句, [_寫每, 塊(m, '箱'), ' can ', 'carry' if _原(m['動']) == 'take' else _原(m['動']), _寫最多, 塊(m, '後'), '.'])
    if (m := _最多在後.match(句)):
        return 拆兩句.寫(句, [_寫每, 塊(m, '箱'), ' can ', 塊(m, '動'), _寫最多, 塊(m, '後'), '.'])
    if (m := _開車的.match(句)) and 是開車的(m['人']):
        return 拆兩句.寫(句, [塊(m, '前'), '.'], *_又(句, m))
    if (m := _每個要一個.match(句)):
        誰 = re.search('\\b(?:\\d+|[a-z]+) ([a-z]+s)\\b', m['前'])
        return 拆兩句.寫(句, [塊(m, '前'), '.'], [_寫每, 塊(m, '箱'), ' needs ', 塊(m, '一'), ' ', 詞形.單(誰[1]) if m['一'] in ('one', '1') else 誰[1], '.']) if 誰 else []
    if (m := _給幾個人.match(句)):
        return 拆兩句.寫(句, [塊(m, '前'), '.'], ['There are ', 塊(m, '後'), '.'])
    if (m := _一群.match(句)) and m['動'] != 'must' and _要載的.match(m['後']):
        return 拆兩句.寫(句, ['There are ', 塊(m, '群'), '.'])
    if m:
        return 拆兩句.寫(句, [塊(m, '群'), ' ', {'needs': 'need', 'has to': 'have to'}.get(m['動'], m['動']), 塊(m, '後'), '.'])
    if (m := _要座位.match(句)):
        return 拆兩句.寫(句, ['There are ', 塊(m, '群'), '.'])
    if (m := _倒掉再裝.match(句)) and 詞形.單(m['箱']) != m['箱']:
        return 拆兩句.寫(句, [塊(m, '前'), '.'], [_寫每, 詞形.單(m['箱']), ' holds ', 塊(m, '後'), '.'])
    if (m := _已經有的.match(句)) and 詞形.單(m['箱']) != m['箱']:
        return 拆兩句.寫(句, ['There are ', 塊(m, '幾'), ' old ', 塊(m, '箱'), '.'], [_寫每, 'old ', 詞形.單(m['箱']), ' has ', 塊(m, '後'), '.'])
    if (m := _多派的.match(句)) and 詞形.單(m['箱']) != m['箱']:
        return 拆兩句.寫(句, [_寫每, m['又'].lower(), 詞形.單(m['箱']), ' has ', 塊(m, '後'), '.'])
    if (m := _都是這樣.match(句)):
        return 拆兩句.寫(句, [塊(m, '前'), ' ', 塊(m, '後'), '.'])
    return []
