# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_合 = re.compile('(?i)\\b(?:altogether|in total|in all|together|between them|combined|add(?:s|ed)? up to|sum|total(?:s|ed)?|have a total of)\\b')
_不碰 = re.compile('(?i)\\b(?:each|every|more|fewer|less|than|twice|half|times|percent|gives?|gave|loses?|lost|buys?|bought|sells?|sold|eats?|ate|then|finds?|found|average|difference|product|if|now|left)\\b|[%/]')

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not re.search('(?i)\\bother\\b', 題) or _不碰.search(題):
        return ''
    if len((句們 := 標.句們(題))) != 3:
        return ''
    甲, 乙, 問 = 句們
    問了 = re.search('(?i)\\bthe other(?: (?P<幾>\\d+))?(?: (?P<名>[a-z]+))?\\b', 問)
    前 = 標.數們(甲)
    幾們 = [d for d in 前 if d['值'] in ('2', '3', '4')]
    if not 問了 or len(前) != 2 or (not 幾們) or (not re.match('(?i)^(?:1|the first|the) ', 乙)):
        return ''
    乙們 = [d for d in 標.數們(re.sub('^1 (?:of (?:them|the [a-z]+) )?', 'One ', 乙))]
    if len(乙們) != 1 or not re.match('^1 ', 乙):
        return ''
    b = 乙們[0]
    幾 = next((d for d in 幾們 if d['名'] and d['名'] != b['名']), None)
    if 幾 is None:
        return ''
    全 = next((d for d in 前 if d is not 幾))
    if 全['名'] != b['名'] or not (_合.search(甲) or re.search(f"(?i)\\bin {幾['值']} ", 甲)):
        return ''
    import 詞形
    乙名 = re.match('^1 ([a-z]+)', 乙)[1]
    if 詞形.幹(乙名 + 's') == 幾['名'] and 乙名 != 幾['名'] or (乙名 != 幾['名'] and 乙名 in ('man', 'woman', 'child', 'person')):
        return ''
    剩 = int(幾['值']) - 1
    if (問了['幾'] or '1') != str(剩):
        return ''
    return 標.差(全['值'], b['值'])
