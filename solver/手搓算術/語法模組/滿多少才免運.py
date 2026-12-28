# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 標準問 as 標
_運 = re.compile('(?i)\\b(?:shipping|delivery|ships?|postage|handling)\\b')
_錢 = '(?:\\$ ?(\\d+(?:\\.\\d+)?)|(\\d+(?:\\.\\d+)?) dollars?)'
_要加 = re.compile(f'(?i)\\b(?:orders?|purchases?)(?: (?:is|are|totals?|costs?|of|worth|that (?:is|are|cost)))* (?:below|under|less than|smaller than) {_錢}')
_免 = re.compile(f'(?i)\\b(?:orders?|purchases?)(?: (?:is|are|totals?|costs?|of|worth|that (?:is|are|cost)))* (?P<到>(?:of |is |are )?(?:at least|over|above|more than)? ?){_錢}(?P<以上> (?:or (?:more|over|above)|and (?:up|over|above)))?')
_訂單 = re.compile(f'(?i)\\border (?:is|comes to|came to|totals?|totaled|costs?|was|is worth) {_錢}(?=[.,]|$)')
_幾個每個 = re.compile(f'(?i)(?<![\\w.$])(\\d+) (?P<物>[a-z]+)(?:,? (?:that |which )?(?:are |is )?(?:priced|costing|cost|sold))?(?: at| for)? {_錢} (?:each|apiece)\\b')
_問付 = re.compile('(?i)\\b(?:pays?|paid|charged?|total|in all|altogether|cost|spends?|owes?)\\b')
_問東西 = re.compile('(?i)\\b(?:before|without|not including|excluding) (?:the |any )?(?:[a-z]+ )?(?:shipping|delivery|fee)\\b')
_問還差 = re.compile('(?i)\\bhow much more\\b.*\\bfree\\b')

def 說門檻(句: str) -> bool:
    return bool(_運.search(句) and (_要加.search(句) or _免.search(句)))

def _數(m, 起: int=1) -> str:
    return m[起] or m[起 + 1] or ''

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or not _運.search(題) or re.search('(?i)\\b(?:discount|coupon|tax|percent|members?|express|overnight|returns?)\\b|%', 題):
        return ''
    *身, 問 = 標.句們(題) or ['']
    規, 買 = ([], [])
    for x in 身:
        (規 if _運.search(x) or re.match('(?i)^(?:otherwise|smaller|other|all other)\\b', x) else 買).append(x)
    文 = ' '.join(規)
    if (m := _要加.search(文)):
        門檻, 剛好要加 = (_數(m), False)
    elif re.search('(?i)\\bfree\\b|\\bno (?:shipping|delivery)\\b', 文) and (m := _免.search(文)) and (m['到'].strip() or m['以上']):
        門檻 = m[2] or m[3]
        剛好要加 = bool(re.search('(?i)\\b(?:over|above|more than)\\b', m['到'])) and (not m['以上'])
    else:
        return ''
    餘 = 文[:m.start()] + 文[m.end():]
    費們 = re.findall(_錢, 餘)
    if len(費們) != 1 or not 買 or len(標.數們(餘)) != 1:
        return ''
    費 = 費們[0][0] or 費們[0][1]
    問數 = lambda 句: 標.問數(問一題, 句)
    描 = ' '.join(買)
    if (單 := _訂單.search(描)) and len(標.數們(描)) == 1:
        花 = _數(單)
    elif (個 := _幾個每個.search(描)) and len(標.數們(描)) == 2:
        花 = 問數(標.積(個[1], 個[3] or 個[4]))
    elif (誰 := re.match("[A-Z][a-z]+(?='s\\b| )", 描)):
        花 = 問數(f'{描} How much does {誰[0]} spend in all?') if len(標.數們(描)) > 1 else ''
    else:
        花 = ''
    if not 花 or 標.數們(問):
        return ''
    if _問還差.search(問):
        return 標.差(門檻, 花)
    if not _問付.search(問) or re.search('(?i)\\b(?:save|left|change)\\b', 問):
        return ''
    加 = F(花) < F(門檻) or (F(花) == F(門檻) and 剛好要加)
    return 標.和(花, 費) if 加 and (not _問東西.search(問)) else 標.就是(花)
