# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 標準問 as 標
_每箱 = re.compile('(?i)(?<![\\w.])(?P<箱>\\d+) (?P<箱名>[a-z]+)(?:,? (?:with|of|containing|holding|each (?:with|holding|containing)|that (?:each )?(?:hold|contain))) (?P<瓶>\\d+) (?P<瓶名>[a-z]+)(?= apiece| each| in each| per|[.,])(?: apiece| each| in each(?: [a-z]+)?| per [a-z]+)?')
_不碰 = re.compile('(?i)\\b(?:twice|half|double|percent|another|then|later|some|costs?|dollars?|or|not all|empty|if|bigger|smaller|at least|at most|about)\\b|[%$]')
_問剩 = re.compile('(?i)\\b(?:left|remain|remains|remaining|kept|keep|still|not (?:broken|returned|damaged|sold|given)|now)\\b')
_怎樣的 = '(?:(?:full|whole|entire|complete|unopened|loose|single|separate|individual|more|extra|additional) )?'

def 先算(題: str, 問一題) -> str:
    if not 題.isascii() or _不碰.search(題) or len((句們 := 標.句們(題))) != 3:
        return ''
    import 文法部件
    import 詞形
    甲, 乙, 問 = 句們
    if not (m := _每箱.search(甲)) or len(標.數們(甲)) != 2:
        return ''
    原 = lambda w: 詞形.幹(w) or w.lower()
    箱名, 瓶名 = (原(m['箱名']), 原(m['瓶名']))
    if 箱名 == 瓶名:
        return ''
    乙 = re.sub(f"(?i)\\b(?:opens?|opened|unpacks?|unpacked) \\d+ (?:of the )?{m['箱名']} and (?=[a-z ]*\\d+ )", '', 乙)
    if (m2 := re.fullmatch('(?i)(?P<前>.*?)(?<![\\w.])(?P<數>\\d+) (?:of (?:the|his|her) )?(?P<名>[a-z]+)\\.', 乙)):
        if 乙 != 句們[1] and 原(m2['名']) == 瓶名 and _問剩.search(問) and any((文法部件.動向(詞形.動詞原形(w) or w) == '失' for w in re.findall('[a-z]+', m2['前']))):
            全 = 標.問數(問一題, 標.積(m['箱'], m['瓶']))
            return 標.差(全, m2['數']) if 全 else ''
    找 = re.search(f'(?i)(?<![\\w.])(\\d+) {_怎樣的}([a-z]+) and (\\d+) {_怎樣的}([a-z]+)', 乙)
    if not 找 or len(標.數們(乙)) != 2:
        return ''
    名們 = (原(找[2]), 原(找[4]))
    if 名們 == (箱名, 瓶名):
        箱, 瓶 = (找[1], 找[3])
    elif 名們 == (瓶名, 箱名) or (名們[1] in ('full', 'whole', 'entire') and 名們[0] == 瓶名):
        箱, 瓶 = (找[3], 找[1])
    else:
        return ''
    問東西 = re.search('(?i)\\bhow many (?:[a-z]+ )?([a-z]+)\\b', 問)
    if not 問東西 or 瓶名 not in [原(w) for w in 問東西[0].split()]:
        return ''
    前, 後 = (乙[:找.start()], 乙[找.end():])
    被 = re.search('(?i)^ (?:are|were|is|was|get|got|have been) (?:then )?([a-z]+)', 後)
    動 = 被[1] if 被 else next((w for w in reversed(re.findall('[a-z]+', 前)) if 文法部件.動向(詞形.動詞原形(w) or w)), '')
    根 = 詞形.動詞原形(動) or 動
    向 = '失' if 根 == 'return' or (被 and 文法部件.動向(根) in ('失', '看情況') and (根 != 'receive')) else 文法部件.動向(根)
    if re.match('(?i)^(?:a|the|one|1) (?:customer|shopper|buyer|visitor)\\b', 前) and 向 == '得':
        向 = '失'
    問數 = lambda 句: 標.問數(問一題, 句)
    if 動 and re.search(f'(?i)\\b(?:{動}|{根})\\b', 問) and (not _問剩.search(問)):
        拿 = 問數(標.積(箱, m['瓶']))
        return 標.和(拿, 瓶) if 拿 else ''
    甲動 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 甲[:m.start()])}
    if not _問剩.search(問):
        問動 = {詞形.動詞原形(w) or w for w in re.findall('[a-z]+', 問)}
        return 標.積(m['箱'], m['瓶']) if 甲動 & 問動 - {'be', 'do', 'a', 'the'} else ''
    if 向 != '失' or int(箱) >= int(m['箱']):
        return ''
    全, 拿 = (問數(標.積(m['箱'], m['瓶'])), 問數(標.積(箱, m['瓶'])))
    共 = 問數(標.和(拿, 瓶)) if 拿 else ''
    return 標.差(全, 共) if 全 and 共 else ''
