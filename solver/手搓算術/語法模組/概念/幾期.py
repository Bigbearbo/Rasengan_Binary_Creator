# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
_日 = {'morning': 'day', 'evening': 'day', 'night': 'day', 'afternoon': 'day', 'workday': 'day'}
_段 = '(?:day|week|month|year|morning|evening|night|afternoon|workday)'
_一 = '(?:an?|per|each|every)'
_開 = re.compile(f'(?i),? ?(?:\\b(?:if|when) (?:(?:he|she|it|they|the [a-z]+|[A-Z][a-z]+) )?|\\band )?\\b(?:works?|worked|opens?|(?:is|are|was) open|operates?|runs?)(?: for| only)? (?P<幾>\\d+) days {_一} (?P<段>week|month|year)\\b')
_每 = re.compile(f'(?i),? ?(?:\\b(?:on|in|for) )?\\b(?:{_一} (?:typical |normal |single )?(?P<段>{_段})|in (?:one|1) (?:typical )?(?P<段二>{_段})|(?:for|in|over) the (?P<段三>{_段}))\\b,?(?! of\\b)')
_問幾 = re.compile(f'(?i),? ?\\b(?:in|over|during|for) (?:(?:an?|the|one|1) (?P<天>\\d+)-day [a-z]+|(?P<幾>\\d+) (?P<段>{_段})s?|(?:an?|the|one|1) (?P<段二>{_段}))\\b(?: like (?:that|this))?')

def _行(*格) -> str:
    import 螺旋語 as 語
    return 語.行(*格)

def _期(字: str) -> str:
    return _日.get(字.lower(), 字.lower())

def 抽(文: str, 問: bool=False) -> tuple:
    import 到那麼多
    出 = []
    if (m := _開.search(文)):
        出.append(_行('開幾天', m['幾'], m['段'].lower()))
        文 = 文[:m.start()] + 文[m.end():]
    if 問 and (m := _問幾.search(文)):
        出.append(_行('問期', 'day', m['天']) if m['天'] else _行('問期', _期(m['段'] or m['段二']), m['幾'] or '1'))
        文 = 文[:m.start()] + 文[m.end():]
    elif (m := _每.search(文)):
        段 = _期(m['段'] or m['段二'] or m['段三'])
        出.append(_行('問期', 段, '1') if 問 else _行('每期', 段))
        頭 = m.start() == 0
        文 = 文[:m.start()] + (文[m.end():] if not 頭 else 文[m.end():].lstrip(' ,'))
        文 = 文[:1].upper() + 文[1:] if 頭 else 文
    elif 問 and (字 := next((w for w in re.findall('[a-z]+', 文) if 到那麼多.多久一次(w)), '')):
        出.append(_行('問期', 到那麼多.多久一次(字), '1'))
        文 = 文.replace(字 + ' ', '', 1)
    return (文, 出) if 出 else (文, [])

def _星期們(文: str) -> list:
    import 休息日
    return [(m, m['日']) for m in re.finditer(',? ?\\b(?:on |last |this )?(?P<日>[A-Z][a-z]+day)\\b,?', 文, re.I) if 休息日.第幾天(m['日']) is not None]

def 抽日子(文: str) -> tuple:
    們 = _星期們(文)
    if not 們 and (週 := re.search('(?i),? ?\\b(?P<日>(?:this|last|next|that) (?:week|month|year|weekend))$', 文)):
        return (文[:週.start()], 週['日'].lower())
    if len(們) != 1:
        return (文, '')
    m, 日 = 們[0]
    剩 = (文[:m.start()] + (',' if m[0].endswith(',') and m.start() else '') + 文[m.end():]).strip()
    return (剩[:1].upper() + 剩[1:], 日)

def 拆日子(文: str) -> list:
    們, 出, 起 = (_星期們(文), [], 0)
    if len(們) < 2 or 文[們[-1][0].end():].strip(' ,.'):
        return []
    for m, 日 in 們:
        段 = re.sub('^,? ?(?:and )?', '', 文[起:m.start()]).strip()
        if not re.search('\\d', 段):
            return []
        出.append((段 if not 出 else ('He did ' if 段[:1].isdigit() else 'He ') + 段, 日))
        起 = m.end()
    return 出

def 幾倍(行們: list) -> F:
    import 螺旋語 as 語
    每, 問, 開 = ({d['期'] for d in 語.取欄(行們, '每期')}, 語.取欄(行們, '問期'), {(d['期'], d['幾']) for d in 語.取欄(行們, '開幾天')})
    if len(每) > 1 or len(問) > 1 or len(開) > 1:
        raise ValueError('一期是多久，說了不只一種')
    if not 問:
        return F(1)
    要, n = (問[0]['期'], F(問[0]['幾']))
    if not 每:
        if n == 1:
            return n
        raise ValueError('做的那些是多久的，沒說')
    每 = 每.pop()
    if 每 == 要:
        if 開 and n > 7:
            raise ValueError('問的那幾天有沒有算休息，看不出來')
        return n
    if 每 == 'day' and 開 and ((開們 := next(iter(開)))[0] == 要):
        return F(開們[1]) * n
    if 每 == 'day' and 要 == 'week' and (not 開):
        return 7 * n
    raise ValueError(f'題目沒說：一個 {要} 做幾個 {每}')

def 一期多少(文: str) -> tuple:
    文, 錢, 每 = (文.strip().rstrip('. '), '(?:\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?)', '(?:each|every|a|per)')
    m = re.fullmatch(f'(?i)(?:then,? )?(?:each|every) (?P<期>{_段}),? [^$\\d]*?\\b(?:pays?|costs?|charges?) (?:[a-z]+ )?(?P<錢>{錢})(?: to [^$\\d]*)?', 文) or re.fullmatch(f'[A-Z][a-z]+ing [^$\\d]*?costs? (?P<錢>{錢}) {每} (?P<期>{_段})', 文)
    return (_期(m['期']), m['錢']) if m else ()

def 付幾期(行們: list) -> list:
    import 螺旋語 as 語
    期價 = {d['物'] for d in 語.取欄(行們, '單價')}
    if 語.取(行們, '每期'):
        return 行們
    return [語.行('單上', d['期'], d['幾'], '', '接') if 語.種類(x) == '問期' and (d := 語.拆(x)[1])['期'] in 期價 else x for x in 行們]
