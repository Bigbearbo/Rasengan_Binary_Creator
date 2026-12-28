# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 尺寸句 as 法
import 數詞
_幾 = '(?P<幾>\\d+|' + '|'.join((k for k, v in 數詞.一到(20).items() if v > 1)) + ')'
_同 = '(?:such |identical |of these |of those |of them |equal |congruent |such identical |of the same )'
_哪 = '(?P<哪>area|volume|perimeter)'
_問 = [re.compile(f'(?i)what (?:is|would be|will be) the (?:total |combined )?{_哪} of {_幾} {_同}(?P<誰>[a-z]+s)(?: together| altogether| in all| combined| in total)?(?P<單>,? in [a-z ]+)?\\?'), re.compile(f'(?i)how much (?:total )?(?P<哪>area|volume) (?:do|would|will) {_幾} {_同}(?P<誰>[a-z]+s) (?:cover|take up|have|fill)(?: together| altogether| in all| in total)?(?P<單>,? in [a-z ]+)?\\?')]
_每塊 = re.compile(f'(?i){_幾} (?:identical |equal |congruent )?(?P<誰>(?:[a-z]+ )?[a-z]+s) (?:each (?P<動>have|are|measure)|(?P<動二>have|are|measure)) (?P<多>.*\\d.*?)(?: each)?\\.')

def _值(字: str) -> int:
    return int(字) if 字.isdigit() else 數詞.一到(20)[字.lower()]
_有幾 = re.compile(f'(?i)there (?:are|were) {_幾} (?:identical |equal )?(?P<樣>[a-z]+ )??(?P<誰>[a-z]+s)\\.')
_每一 = re.compile('(?i)each (?P<誰>(?:[a-z]+ )?[a-z]+) (?P<動>has|is|measures) (?P<多>[^.]*\\d.*)\\.')
_合問 = re.compile(f"(?i)what is (?:the (?:total |combined ){_哪} of (?:all )?(?:the |these )?(?:\\d+ )?(?P<誰>[a-z]+s)|their (?:total |combined ){_哪.replace('哪', '哪二')}|the total {_哪.replace('哪', '哪三')})(?P<單>,? in [a-z ]+)?\\?")

def _先問(句們: list) -> list:
    m = len(句們) == 1 and re.fullmatch(f'(?i)what is the (?:total |combined )?{_哪} of {_幾} (?:{_同})?(?P<誰>(?:[a-z]+ )?[a-z]+s),? (?:if|when) each (?:one )?(?P<多>(?:has|is|measures) .*\\d.*)\\?', 句們[0])
    if not m:
        return 句們
    誰 = m['誰'].split()
    return [f"Each {' '.join([*誰[:-1], 法._單數(誰[-1])])} {m['多']}.", f"There are {m['幾']} {誰[-1]}.", f"What is the total {m['哪'].lower()} of the {誰[-1]}?"]

def _每一塊(句們: list) -> list:
    if len(句們) != 3 or not (問 := _合問.fullmatch(句們[-1])):
        return 句們
    幾 = next((m for s in 句們[:2] if (m := _有幾.fullmatch(s))), None)
    每 = next((m for s in 句們[:2] if (m := _每一.fullmatch(s))), None)
    if not 幾 or not 每 or 法._單數(幾['誰'].lower()) != 每['誰'].lower().split()[-1] or (問['誰'] and 問['誰'].lower() != 幾['誰'].lower()):
        return 句們
    一塊 = 每['誰'] if ' ' in 每['誰'] else f"{幾['樣'] or ''}{每['誰']}"
    哪 = (問['哪'] or 問['哪二'] or 問['哪三']).lower()
    return [f"{('An' if 一塊[0].lower() in 'aeiou' else 'A')} {一塊} {每['動']} {每['多']}.", f"There are {_值(幾['幾'])} {幾['誰']}.", f"What is the total {哪} of the {幾['誰']}{問['單'] or ''}?"]

def 照題(句們: list) -> list:
    句們 = _先問(句們)
    if len(句們) < 2:
        return 句們
    句們 = _每一塊(句們)
    if len(句們) == 2 and (m := _每塊.fullmatch(句們[0])) and (問 := _合問.fullmatch(句們[1])):
        句們 = [句們[0], f"What is the total {(問['哪'] or 問['哪二'] or 問['哪三']).lower()} of the {m['誰'].split()[-1]}{問['單'] or ''}?"]
    if (m := next((m for 式 in _問 if (m := 式.fullmatch(句們[-1]))), None)):
        頭 = 法._單數(m['誰'].lower())
        文 = ' '.join(句們[:-1]).lower()
        if re.search(f"\\b{re.escape(m['誰'].lower())}\\b", 文) or len(re.findall(f'\\b(?:an?|the|each) (?:[a-z]+ )*?{re.escape(頭)}\\b', 文)) < 1 or (not re.match(f'(?i)(?:an?|the|each) (?:[a-z]+ )*?{re.escape(頭)}\\b', 句們[0])):
            return 句們
        return [*句們[:-1], f"There are {_值(m['幾'])} {m['誰']}.", f"What is the total {m['哪'].lower()} of the {m['誰']}{m['單'] or ''}?"]
    from 一塊地的幾格 import _長度
    if (m := _每塊.fullmatch(句們[0])) and re.search(f'\\d (?:square )?(?:{_長度})\\b', m['多']) and (m['動'] or 句們[0].endswith('each.')) and re.search('(?i)\\b(?:total|combined|altogether|in all)\\b', 句們[-1]):
        誰 = m['誰'].split()
        一塊 = ' '.join([*誰[:-1], 法._單數(誰[-1])])
        動 = {'have': 'has', 'are': 'is', 'measure': 'measures'}[(m['動'] or m['動二']).lower()]
        return [f"{('An' if 一塊[0] in 'aeiou' else 'A')} {一塊} {動} {m['多']}.", f"There are {_值(m['幾'])} {誰[-1]}.", *句們[1:]]
    return 句們
