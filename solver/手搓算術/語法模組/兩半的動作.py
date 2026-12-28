# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 標準問 as 標
_第三種 = re.compile('(?i)\\b(?:blank|skip\\w*|ties?|tied|draws?|drew|absent|unanswered|not (?:answer|finish|take)|some|another|more|fewer|less|than|twice|half|percent|each|every|points?|then|if)\\b|[%$/]')

@lru_cache(1)
def _對們() -> list:
    return json.loads((Path(__file__).with_name('常識') / '兩半.json').read_text(encoding='utf-8'))['動作']

def _哪邊(對: dict, 文: str) -> str:
    字 = set(re.findall('[a-z]+', 文.lower()))
    甲, 乙 = (bool(字 & set(對['甲'])), bool(字 & set(對['乙'])))
    return '' if 甲 == 乙 else '甲' if 甲 else '乙'

def 認得(題: str) -> bool:
    return bool(先算(題, None))

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not re.search('(?i)\\bhow many\\b', 題) or len(標.句們(題)) < 2:
        return ''
    *身, 問 = 標.先乘(標.句們(題), 問一題) if 問一題 else 標.句們(題)
    if not 身 or 標.數們(問):
        return ''
    import 句子成分
    import 詞形
    文 = ' '.join(身)
    if _第三種.search(f'{文} {問}') or len({w for w in re.findall('\\b[A-Z][a-z]+\\b', f'{文} {問}') if 句子成分.是人名(w)}) > 1:
        return ''
    段們 = [x for 句 in 身 for x in re.split(',? and (?=[a-z]+ )|, (?=\\d)', 句)]
    數們 = [(d, x) for x in 段們 for d in 標.數們(x)]
    if len(數們) != 2:
        return ''
    (全, 甲段), (份, 乙段) = 數們
    for 對 in _對們():
        說, 要 = (_哪邊(對, 乙段), _哪邊(對, 問))
        if not 說 or not 要 or 說 == 要 or _哪邊(對, 甲段) or (對.get('只限') and 全['名'] not in 對['只限']) or (對.get('要說') and (not any((k in 題.lower() for k in 對['要說'])))):
            continue
        問物 = [詞形.幹(w) for w in re.findall('[a-z]+', re.split('(?i)how many ', 問)[1])[:2]]
        動 = {*對['甲'], *對['乙']}
        問物 = [x for w, x in zip(re.findall('[a-z]+', re.split('(?i)how many ', 問)[1])[:1], 問物) if x and x != w and (w not in 動)]
        if 份['名'] and 份['名'] != 全['名'] or (問物 and 問物[0] != 全['名']) or (not 全['名']):
            return ''
        return 標.差(全['值'], 份['值'])
    return ''
