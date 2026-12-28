# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_時 = '(?:second|minute|hour|day|night|week|month|year)'
_每 = f'(?:(?:an?|each|every|per) (?P<時>{_時})|(?P<時形>daily|weekly|hourly))'
_名 = '(?P<人>[A-Z][a-z]+)'
_基 = re.compile(f'^{_名} (?P<動>[a-z]+) (?P<數>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?)(?: (?P<單>[a-z]+))? {_每}\\.$')
_比 = re.compile(f'^{_名} (?P<動>[a-z]+) (?P<數>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?) (?:(?P<向>more|fewer|less) (?P<單>[a-z]+)|(?P<單二>[a-z]+) (?P<向二>more|less|fewer)|(?P<向三>more|less))(?: than (?P<他二>[A-Z][a-z]+))? {_每}(?: than (?P<他>[A-Z][a-z]+)(?: does)?)?\\.$')
_倍 = re.compile(f'^{_名} (?P<動>[a-z]+) (?P<倍>twice|\\d+ times) as (?:many|much) (?P<單>[a-z]+)(?: as (?P<他二>[A-Z][a-z]+))? {_每}(?: as (?P<他>[A-Z][a-z]+)(?: does)?)?\\.$')

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not re.search(' (?:than|as) [A-Z]', 題) or len((句們 := 標.句們(題))) != 3:
        return ''
    甲, 乙, 問 = 句們
    a, b, c = (_基.match(甲), _比.match(乙), _倍.match(乙))
    b = b or c
    if not a or not b or (b['他'] or b['他二']) != a['人'] or (b['人'] == a['人']) or ((a['時'] or a['時形']) != (b['時'] or b['時形'])):
        return ''
    import 單位換算
    期 = {'daily': 'day', 'weekly': 'week', 'hourly': 'hour'}.get(a['時形'] or '', a['時'])
    數 = lambda s: s.lstrip('$ ')
    單 = lambda m, *k: 'dollar' if '$' in m['數'] else next((m[x] for x in k if m[x]), '')
    import 詞形
    原 = lambda w: 標.單位名(w) or 詞形.幹(w) or w
    甲單 = 'dollar' if '$' in a['數'] else 原(a['單'] or '')
    乙單 = 原(c['單']) if c else 原(單(b, '單', '單二'))
    if 甲單 != 乙單 and 乙單:
        return ''
    問數 = lambda 句: 標.問數(問一題, 句)
    基 = 數(a['數'])
    if c:
        別 = 問數(標.積('2' if c['倍'] == 'twice' else c['倍'].split()[0], 基))
        差 = 問數(標.差(別, 基)) if 別 else ''
        少 = False
    else:
        差, 少 = (數(b['數']), (b['向'] or b['向二'] or b['向三']) in ('fewer', 'less'))
        if 少 and F(差) >= F(基):
            return ''
        別 = 問數(標.差(基, 差) if 少 else 標.和(基, 差))
    if not 別 or re.search('(?i)\\b(?:left|until|take|average|long)\\b', 問):
        return ''
    們 = [d for d in 標.數們(re.sub(f'(?i)\\b(in|for|over|after) an? (?={_時}\\b)', '\\1 1 ', 問))]
    每期 = re.search(f'(?i)\\b(?:each|every|per|an?) {期}\\b', 問)
    if len(們) == 1 and (u := 單位換算.單位(們[0]['名'])) and (u.dim == '時間') and (not 每期) or (len(們) == 1 and 們[0]['名'] == 期):
        倍 = 單位換算.單位(們[0]['名']).factor / 單位換算.單位(期).factor if 們[0]['名'] != 期 else F(1)
        if 倍.denominator != 1:
            return ''
        幾 = 問數(標.積(們[0]['值'], str(倍))) if 倍 != 1 else 們[0]['值']
    elif not 們 and 每期:
        幾 = '1'
    else:
        return ''
    if not re.search('(?i)\\bhow (?:many|much|far)\\b', 問) or (甲單 != 'dollar' and 'ow many' in 問 and (甲單 not in [原(w) for w in re.findall('[a-z]+', re.split('(?i)how many ', 問)[-1])[:2]])):
        return ''
    有甲, 有乙 = (bool(re.search(f"\\b{a['人']}\\b", 問)), bool(re.search(f"\\b{b['人']}\\b", 問)))
    多問 = re.search('(?i)\\b(more|fewer|less)\\b', 問)
    if 多問:
        if not (有甲 and 有乙):
            return ''
        先 = 問.find(b['人']) < 問.find(a['人'])
        return 標.積(幾, 差) if (多問[1].lower() == 'more') == (先 != 少) else ''
    if re.search('(?i)\\b(?:they|both|together|altogether)\\b', 問) and 有甲 == 有乙:
        一起 = 問數(標.和(基, 別))
        return 標.積(幾, 一起) if 一起 else ''
    return '' if 有甲 == 有乙 else 標.積(幾, 基 if 有甲 else 別)
