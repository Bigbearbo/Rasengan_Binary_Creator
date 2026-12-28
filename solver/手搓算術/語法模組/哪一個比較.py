# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 標準問 as 標

@lru_cache(1)
def 字表() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _哪種量(m) -> str:
    import 單位換算
    if m['錢']:
        return '錢'
    字 = (m['單'] or '').lower()
    if 字.startswith(('dollar', 'cent')):
        return '錢'
    if 字.startswith('year'):
        return '年紀'
    if (u := 單位換算.單位(字)):
        return next((k for k in ('長度', '重量') if u.dim.startswith(k)), '裝' if u.dim.startswith('容量') else '')
    return '裝' if re.search('(?i)hold', m['動']) else ''

def _說的們(身: list) -> tuple | None:
    import 詞形
    式 = re.compile(f"(?:(?P<冠>[Tt]he|[Aa]n?) )?(?P<名>(?:[a-z]+ )?[a-z]+|[A-Z][a-z]+(?: [A-Z0-9])?) (?P<動>{字表()['說它多少']}) (?P<錢>\\$ ?)?(?P<數>\\d+(?:\\.\\d+)?)(?: (?P<單>[a-z]+)(?: (?:long|tall|old|heavy|deep|wide|high|of [a-z]+))?)?")
    出, 種們, 剩 = ([], set(), [])
    for 句 in 身:
        段們 = [x.strip() for x in re.split(',? and |, |; ', 句.rstrip('. '))]
        中 = [式.fullmatch(x) for x in 段們]
        if not all(中):
            剩.append(句)
            continue
        for m in 中:
            頭 = m['名'].split()[0].lower() if re.fullmatch('[A-Z][a-z]+ [A-Z0-9]', m['名']) else m['名'].split()[-1]
            出.append((f"the {m['名']}" if m['冠'] else m['名'], 詞形.幹(頭) or 頭.lower(), m['數'], (m['單'] or '').lower()))
            種們.add(_哪種量(m))
    if len(出) < 2 or len(種們) != 1 or (not (種 := 種們.pop())) or (len({x[3].rstrip('s') for x in 出}) > 1):
        return None
    return (出, 種, 剩)

def 先算(題: str, 問一題) -> str:
    import 文法部件
    import 詞形
    from 事實種類 import 分不清
    全字 = {w: (k, 邊) for k, v in 字表()['量'].items() for 邊 in ('大', '小') for w in v[邊]}
    指 = re.compile(f"(?i)\\bthe (?P<比>{'|'.join(sorted(map(re.escape, 全字), key=len, reverse=True))}) (?P<物>[a-z]+)\\b")
    if not 題.isascii() or not (指.search(題) or _都(題)):
        return ''
    *身, 問 = 標.句們(題) or ['']
    if not 身 or not (讀 := _說的們(身)):
        return ''
    們, 種, 剩 = 讀
    頭們 = {x[1] for x in 們}
    文 = ' '.join([*剩, 問])
    m = 指.search(文)
    if not re.search(f"(?i){字表()['量'][種]['問']}", 指.sub('', 問)) and (not (種 == '錢' and re.search('(?i)\\bchange\\b', 問))):
        return ''
    if not m:
        頭 = re.search(f"(?i){字表()['都要']} (?P<物>[a-z]+)\\b", 問)
        if 剩 or not 頭 or (len(頭們) > 1 and 詞形.幹(頭['物']) not in 字表()['通稱']) or (len(頭們) == 1 and 詞形.幹(頭['物']) not in 頭們) or (種 != '錢') or (len(們) != 2) or 標.數們(re.sub('\\b2\\b', 'two', 問)) or re.search('(?i)\\b(?:more|less|difference|each|average|left|change)\\b', 問):
            return ''
        return 標.和(們[0][2], 們[1][2])
    量, 邊 = 全字[m['比'].lower()]
    物 = m['物'].lower()
    人 = '人' in 文法部件.型別(物)
    if 量 != 種 or (物 not in 頭們 and (not (物 in 字表()['通稱'] and len(頭們) > 1 or (種 == '年紀' and 人)))) or len(指.findall(文)) != 1:
        return ''
    最 = bool(re.search('(?i)(?:^most|^least|est$)', m['比']))
    if not 最 and len(們) != 2:
        return ''
    值們 = [F(x[2]) for x in 們]
    要 = max(值們) if 邊 == '大' else min(值們)
    if 值們.count(要) > 1:
        raise 分不清(f"{len(們)} 樣都是 {們[0][2]}，沒有哪一個 {m['比']}" if len(set(值們)) == 1 else f"有兩樣一樣是 {們[值們.index(要)][2]}，分不出哪一個 {m['比']}")
    誰 = 們[值們.index(要)]
    if not 剩 and (not 標.數們(問)):
        if re.search(f"(?i){字表()['差多少']}", 問):
            return 標.差(str(max(值們)), str(min(值們))) if len(們) == 2 and all((v.denominator == 1 for v in 值們)) else ''
        if re.search(f"(?i){字表()['問它自己']}", 問) and (not re.search('(?i)\\b(?:than|together|average|total|left|change|times)\\b', 問)):
            return 標.就是(誰[2])
    換 = ' '.join([*剩, 問])
    換 = 換[:m.start()] + 誰[0] + 換[m.end():]
    if 種 == '錢' and 剩 and (買 := re.fullmatch(f'[A-Z][a-z]+ (?:buys|bought|chooses|picks|gets) {re.escape(誰[0])}(?: (?:and pays |and paid )?with an? (?:\\$ ?(\\d+)|(\\d+)[- ]dollars?)(?: bill)?)?\\.', 換[:換.find('.') + 1])) and (len(剩) == 1):
        付 = 買[1] or 買[2]
        if 付 and re.search('(?i)\\bchange\\b', 問):
            return 標.差(付, 誰[2])
        return 標.就是(誰[2]) if not 付 and re.search('(?i)\\bhow (?:much|many dollars)\\b.*\\b(?:pay|spend|cost)\\b', 問) else ''
    return ''

def _都(題: str) -> bool:
    return bool(re.search(f"(?i){字表()['都要']} [a-z]+", 題))
