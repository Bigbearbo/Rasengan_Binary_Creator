# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_不碰 = re.compile('(?i)\\b(?:twice|half|double|triple|faster|slower|times as|percent|more|fewer|less|another|breaks?|broke|leaves?|joins?|rest|if|then|after|already|left|costs?|paid|pays?|dollars?)\\b|[%$]')
_一台 = re.compile('(?i)\\b(?:each|every|one|1|a single) (?=[a-z]+\\b)')

def _時(名: str) -> bool:
    import 文法部件
    return 名 in ('second', 'minute', 'hour', 'day', 'week', 'month', 'year') or (bool(名) and 文法部件.主型(名) == '時間')

def _三格(句: str) -> dict | None:
    得, 別 = ({}, [])
    for d in 標.數們(句):
        if not d['名']:
            return None
        if _時(d['名']):
            if '時' in 得:
                return None
            得['時'] = (d['值'], d['名'], d['修'])
        else:
            別.append(d)
    if len(別) > 2:
        return None
    台 = next((d for d in 別 if re.search('(?i)\\bby (?:the |these |those )?$', 句[:d['起']])), None)
    for d in 別:
        得['台' if d is 台 or (not 台 and d is 別[0]) else '做'] = (d['值'], d['名'], d['修'])
    return 得

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not re.search('(?i)\\b(?:seconds?|minutes?|hours?|days?|weeks?)\\b', 題) or len((句們 := 標.句們(題))) != 2:
        return ''
    身, 問 = 句們
    題文 = ' '.join(句們)
    if _不碰.search(題文) or len(標.數們(身)) != 3 or (not (前 := _三格(身))) or (len(前) != 3) or re.search('(?i)\\b(?:each|every|per)\\b', 身):
        return ''
    台名, 做名, 時名 = (前['台'][1], 前['做'][1], 前['時'][1])
    import 詞形
    問 = re.sub(f'(?i)\\b(?:per|(?<!in )an|in an|in a|a|each|every) (?={時名}\\b(?!s))', 'in 1 ', 問)
    問 = _一台.sub(lambda m: '1 ' if (詞形.幹(問[m.end():].split()[0].strip('?.,')) or '') in (台名,) or 問[m.end():].split()[0].strip('?.,') == 台名 else m[0], 問)
    m = re.search('(?i)\\bhow (many|much|long)\\b(?P<物>(?: [a-z]+){0,3})', 問)
    if not m:
        return ''
    後 = {}
    for d in 標.數們(問):
        格 = next((k for k in ('台', '時', '做') if d['名'] == 前[k][1]), '')
        if not 格 or 格 in 後 or d['修'] != 前[格][2]:
            return ''
        後[格] = d['值']
    字們 = [標.單位名(w) or 詞形.幹(w) or w for w in m['物'].split()]
    問的 = '時' if m[1].lower() == 'long' or 時名 in 字們[:1] else '台' if 台名 in 字們 else '做' if 做名 in 字們 or (m[1].lower() == 'much' and 標.單位名(做名) and ((字們[:1] or [''])[0] in ('water', 'work', 'oil', 'fuel', 'gas', 'sand', 'dirt', 'soil', *re.findall('[a-z]+', 身)))) else ''
    if not 問的 or 問的 in 後 or len(後) != 2:
        return ''
    if 問的 == '做':
        上, 下 = ((前['做'][0], 後['台'], 後['時']), (前['台'][0], 前['時'][0]))
    else:
        他 = '時' if 問的 == '台' else '台'
        上, 下 = ((前[問的][0], 前[他][0], 後['做']), (前['做'][0], 後[他]))
    問數 = lambda 句: 標.問數(問一題, 句)
    乘 = lambda 甲, 乙: 問數(標.積(甲, 乙)) if 甲 and 乙 else ''
    全, 份 = (乘(乘(上[0], 上[1]), 上[2]), 乘(下[0], 下[1]))
    return 標.商(全, 份) if 全 and 份 else ''
