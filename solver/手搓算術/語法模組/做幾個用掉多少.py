# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_用 = '(?:needs?|takes?|uses?|requires?)'
_率們 = (re.compile('(?i)^(?:it takes|you need|(?:[a-z]+ )?uses?) (?P<數>\\d+) (?P<材>[a-z]+) (?:to (?:make|build|bake|knit|sew|decorate|mail|fill|cook|wrap)|for) (?:an?|each|1|every) (?P<品>[a-z]+(?: [a-z]+)?)$'), re.compile(f'(?i)^(?:an?|each|every|1) (?P<品>[a-z]+(?: [a-z]+)?) {_用} (?P<數>\\d+) (?P<材>[a-z]+)$'), re.compile(f'(?i)^(?:she|he|they|[A-Z][a-z]+) {_用} (?P<數>\\d+) (?P<材>[a-z]+) (?:for|on|in|to (?:make|build|bake)) (?:an?|each|every|1) (?P<品>[a-z]+(?: [a-z]+)?)$'))
_問剩 = re.compile('(?i)\\b(?:left|left over|leftover|remain|remains|remaining)\\b')
_不碰 = re.compile('(?i)\\b(?:another|more|fewer|less|then|again|breaks?|broke|gives?|gave|buys?|bought|sells?|sold|wants?|half|twice|percent|dollars?|if|plans?|some)\\b|[%$/]')

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _問剩.search(題) or _不碰.search(題):
        return ''
    import 詞形
    from 事實種類 import 分不清
    句們 = 標.句們(題)
    if not 2 <= len(句們) <= 4 or not _問剩.search(句們[-1]):
        return ''
    段們 = [y.strip(' .?') for x in 句們 for y in re.split(' and (?=(?:has|makes|made|bakes|builds?|built|then)\\b)| after (?=(?:she|he|they) )', x)]
    率, 餘 = (None, [])
    for x in 段們:
        m = next((m for 式 in _率們 if (m := 式.match(x))), None)
        if m and 率:
            return ''
        if m:
            率 = m
        else:
            餘.append(x)
    if not 率:
        return ''
    原 = lambda w: 詞形.幹(w.lower()) or w.lower()
    材, 品 = (原(率['材']), 原(率['品'].split()[-1]))
    數 = [{**d, '段': x} for x in 餘 for d in 標.數們(x)]
    if len(數) != 2 or 材 == 品 or 材 in ('minute', 'hour', 'day', 'second'):
        return ''
    有, 做 = (next((d for d in 數 if d['名'] == 材), None), next((d for d in 數 if d['名'] == 品 or 品 in d['修']), None))
    問的 = [原(w) for w in re.findall('[a-z]+', re.split('(?i)how many ', 段們[-1] if 'ow many' in 段們[-1] else 句們[-1])[-1])[:2]]
    if not 有 or not 做 or 材 not in 問的 or (not re.search('(?i)\\b(?:has|have|had|there (?:is|are|was|were)|with|starts?|started)\\b', 有['段'])):
        return ''
    用掉 = 標.問數(問一題, 標.積(做['值'], 率['數']))
    if not 用掉:
        return ''
    if F(用掉) > F(有['值']):
        raise 分不清(f"做 {做['值']} 個要 {用掉}，只有 {有['值']}，不夠")
    return 標.差(有['值'], 用掉)
