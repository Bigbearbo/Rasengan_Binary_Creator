# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_時 = '(?:second|minute|hour|day|night|week|month|year)'
_不碰 = re.compile('(?i)\\b(?:another|then|twice|half|percent|if|except|some|but|slides?|back|first [a-z]+ (?:and|then)|average|stops?|both|other)\\b|[%$]')
_倒 = re.compile('(?P<數>\\d+|[A-Z][a-z]+) (?P<物>[a-z]+s) (?P<動>[a-z]+) how many (?P<問>[a-z]+)\\?$')

def 照題(題: str) -> str:
    import 數詞
    m = _倒.search(題)
    if not m or not (m['數'].isdigit() or m['數'].lower() in 數詞.整數詞()):
        return 題
    return f"{題[:m.start()]}How many {m['問']} do {m['數'].lower()} {m['物']} {m['動']}?"

def _原(w: str) -> str:
    import 詞形
    return 標.單位名(w) or 詞形.幹(w) or w

def _跳(身: list, 問: str) -> str:
    文 = ' '.join(身)
    率 = re.search('(?i)(?<![\\w.])(?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+) (?:each|every) time\\b(?: (?:it|he|she|they) (?P<動>[a-z]+))?', 文) or re.search('(?i)(?<![\\w.])(?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+) (?:with|in|on|per) ?(?:each|every|1|a)? (?P<動>jump|hop|step|leap|stride|bounce)\\b', 文) or re.search('(?i)\\b(?:each|every|1) (?P<動>jump|hop|step|leap|stride) (?:is|takes?|covers?)(?: (?:it|him|her|the|a|[a-z]+)){0,2} (?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)\\b', 文)
    if not 率 or not 標.單位名(率['單']):
        return ''
    全 = f'{文} {問}'
    次 = [d for d in 標.數們(全.replace(率[0], '◯', 1))]
    動 = [w for w in ('jump', 'hop', 'step', 'leap', 'stride', 'bounce') if re.search(f'(?i)\\b{w}', 文)]
    if len(次) != 1 or (次[0]['名'] != 'time' and 次[0]['名'] not in 動) or (not (re.search('(?i)\\bhow far\\b', 問) or _原(率['單']) in [_原(w) for w in re.findall('[a-z]+', re.split('(?i)how many ', 問)[-1])[:1]])):
        return ''
    return 標.積(次[0]['值'], 率['數'])
_變 = re.compile(f'(?i)\\b(?:gets?|grows?|becomes?|is) (?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+) (?P<向>shorter|taller|longer|deeper|higher|lower|shallower|heavier|lighter|thinner) (?:each|every|per|an?) (?P<時>{_時})\\b')
_掉 = re.compile(f'(?i)\\b(?P<動>burns?|leaks?|drips?|drains?|melts?|evaporates?|loses?)(?: down| away| out)? (?P<數>\\d+(?:\\.\\d+)?) (?P<單>[a-z]+)(?: of [a-z]+)?(?: shorter)? (?:each|every|per|an?) (?P<時>{_時})\\b')

def _變短(身: list, 問: str, 問一題) -> str:
    文 = ' '.join(身)
    if (m := _變.search(文)):
        餘 = [d for d in 標.數們(f'{文} {問}'.replace(m[0], '◯', 1))]
        if len(餘) != 2 or not re.search('(?i)\\bhow (?:tall|long|deep|high|heavy|thick|many [a-z]+ (?:tall|long|deep|high))\\b', 問) or re.search('(?i)\\bhow (?:long|many [a-z]+) (?:does|will|did|do|until|before)\\b', 問):
            return ''
        起, 久 = (next((d for d in 餘 if d['名'] == 標.單位名(m['單'])), None), next((d for d in 餘 if d['名'] == m['時'].lower()), None))
        if not 起 or not 久 or 起 is 久:
            return ''
        變 = 標.問數(問一題, 標.積(久['值'], m['數']))
        少 = m['向'].lower() in ('shorter', 'lower', 'shallower', 'lighter', 'thinner')
        return '' if not 變 or (少 and F(變) > F(起['值'])) else 標.差(起['值'], 變) if 少 else 標.和(起['值'], 變)
    if (m := _掉.search(文)):
        根 = m['動'].lower().rstrip('s')
        if not re.search(f'(?i)\\b{根}(?:s|ed|t|ing)?\\b', 問) or re.search('(?i)\\b(?:left|remain\\w*|until|before|tall|now|still)\\b|\\bhow long\\b|\\bhow many (?:' + _時 + ')s\\b', 問):
            return ''
        餘 = [d for d in 標.數們(f'{文} {問}'.replace(m[0], '◯', 1))]
        久 = [d for d in 餘 if d['名'] == m['時'].lower()]
        起 = [d for d in 餘 if d['名'] == 標.單位名(m['單'])]
        if len(久) != 1 or len(餘) != len(久) + len(起) or len(起) > 1:
            return ''
        共 = 標.問數(問一題, 標.積(久[0]['值'], m['數']))
        return '' if not 共 or (起 and F(共) > F(起[0]['值'])) else 標.就是(共)
    return ''
_共用 = re.compile('(?i)\\bevery (?P<數>\\d+) (?P<人>[a-z]+) (?:will |can |must )?(?:share|shares|shared|get|gets|sit at|use|uses|need|needs|sleep in) (?:an?|1) (?P<物>[a-z]+)\\b')

def _每幾個一個(身: list, 問: str) -> str:
    文 = ' '.join(身)
    if not (m := _共用.search(文)):
        return ''
    餘 = [d for d in 標.數們(f'{文} {問}'.replace(m[0], '◯', 1))]
    問物 = [_原(w) for w in re.findall('[a-z]+', re.split('(?i)how many ', 問)[-1])[:2]]
    if len(餘) != 1:
        return ''
    人, 物 = (_原(m['人']), _原(m['物']))
    if 餘[0]['名'] == 人 and 問物[:1] == [物]:
        n, k = (int(float(餘[0]['值'])), int(m['數']))
        if n % k and (not re.search('(?i)\\b(?:need|needs|needed|use|used)\\b', 問)):
            return ''
        return f'Tom has {n} marbles. A box can hold {k} marbles. How many boxes are needed to hold all the marbles?'
    return 標.積(餘[0]['值'], m['數']) if 餘[0]['名'] == 物 and 問物[:1] == [人] else ''
_一個 = re.compile('(?i)^(?:an?|1|each|every) (?P<誰>[a-z]+(?: [a-z]+)?) (?:can )?(?P<動>[a-z]+) (?P<數>\\d+(?:\\.\\d+)?) (?P<物>[a-z]+)\\.$')
_幾個做 = re.compile('(?i)^how many (?P<物>[a-z]+) (?:do|does|can|will|could) (?P<幾>\\d+) (?P<誰>[a-z]+(?: [a-z]+)?) (?P<動>[a-z]+)(?: (?:in all|altogether|in total))?\\?$')

def _幾個一起(身: list, 問: str) -> str:
    import 詞形
    a, b = (_一個.match(身[0]) if len(身) == 1 else None, _幾個做.match(問))
    if not a or not b or _原(a['物']) != _原(b['物']) or (a['誰'] != ' '.join([*b['誰'].split()[:-1], _原(b['誰'].split()[-1])])) or (詞形.動詞原形(a['動']) != (詞形.動詞原形(b['動']) or b['動'])) or (a['動'] in ('shares', 'splits')):
        return ''
    return 標.積(b['幾'], a['數'])

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not re.search('(?i)\\b(?:each|every|per|an?|1|one)\\b', 題) or _不碰.search(題):
        return ''
    *身, 問 = 標.句們(照題(題)) or ['']
    if not 1 <= len(身) <= 3:
        return ''
    return _跳(身, 問) or _變短(身, 問, 問一題) or _每幾個一個(身, 問) or _幾個一起(身, 問)
