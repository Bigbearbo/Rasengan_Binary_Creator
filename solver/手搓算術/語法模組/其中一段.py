# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
import 做和休息

@lru_cache(None)
def _字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(類: str, 文: str):
    return re.search(f"(?i)\\b(?:{'|'.join(sorted(_字()[類], key=len, reverse=True))})\\b", 文)

def 照題(題: str) -> str:
    if not re.search('(?i)\\b(?:minutes?|hours?)\\b', 題) or re.search('[\\u4e00-\\u9fff$%:]', 題):
        return 題
    from 概念 import 分到兩處
    if 分到兩處.問的是其中一處(題):
        return 題
    import 題文正規
    *句, 問 = 題文正規.切句(題)
    身 = ' '.join(句)
    單 = re.search('(?i)\\b(minutes|hours)\\b', 問)
    if not 句 or not 單 or (not re.match('(?i)how (?:many|long|much)\\b', 問)) or re.search('\\d', 問):
        return 題
    問 = re.sub('(?i)\\bother than\\b', 'not', 問)
    if _有('看不懂', 身) or _有('看不懂', 問) or _有('問合起來', 問) or ('third' in 身):
        return 題
    文 = re.sub('(?i)^of the ', 'Of the ', re.sub('(?i)\\b(?:a|each|per) day\\b', '', 身) if re.search('(?i)\\b(?:a|each|per) day\\b', 身) else 身)
    段們, 文 = 做和休息._幾段(做和休息._那幾個小時(文))
    if not 段們 or len(段們) < 2 or any((x[4] != 1 for x in 段們)) or (len(做和休息._誰們(文)) > 1 and (not re.search('(?i)\\bthe rest\\b', 文))):
        return 題
    整, *份 = 段們
    if sum((x[2] for x in 份)) >= 整[2]:
        return 題
    界 = [0, *[m.start() for m in re.finditer('(?i)[,;.] |,? (?:and|but|then|including|includes?|with) ', 文)], len(文)]
    片們 = [文[max((x for x in 界 if x <= a[0])):min((x for x in 界 if x >= a[1]))] for a in 段們]
    明 = _有('問剩下的', 問)
    if not 明 and any((做和休息._停在(x) for x in 片們)):
        return 題
    if any((_另一件(x) for x in 片們[1:])):
        return 題
    沒數 = [文[a:b] for a, b in zip(界, 界[1:]) if not any((a <= x[0] < b for x in 段們)) and re.search('[a-z]{3}', 文[a:b])]
    小 = {做和休息._原(w) for w in ('spend', 'take', 'time', 'minute', 'hour', 'rest', 'remain', 'other', 'use', 'long', 'left', 'many', 'not', 'remaining', 'the')}
    意們 = [做和休息._意(x) - 小 for x in 片們]
    問意 = 做和休息._意(re.sub('(?i)\\bhow (?:many|long|much)\\b', '', 問)) - 小
    沒數意 = set().union(*(做和休息._意(x) - 小 for x in 沒數)) if 沒數 else set()
    還有多少 = bool(re.search('(?i)\\b(?:has|had|have) $', 文[:整[0]])) and bool(re.search('(?i)\\bleft\\b', 問))
    兩樣 = _兩樣(句[0], 問意) and 問意 & (意們[0] | 沒數意) and (not 問意 & set().union(*意們[1:]))
    if not (_有('在裡面', 身) or any((_有('剩下', x) for x in 沒數)) or (意們[0] and all((意們[0] & x for x in 意們[1:]))) or 還有多少):
        return 題
    分到的 = set().union(*意們[1:]) - 意們[0]
    那樣 = 問意 & 沒數意 - 分到的 - 意們[0] and any((_有('剩下', x) for x in 沒數))
    if 問意 & 分到的 and (not 那樣) and (not 還有多少) and (not re.search('(?i)\\b(?:not|without|besides|outside)\\b', 問)):
        return 題
    if not (明 or 那樣 or 兩樣):
        return 題
    停 = ' '.join((f'The worker rests for {x[3]}.' for x in 份))
    return f'A shift lasts {整[3]}. {停} How many {單[1].lower()} does the worker work?'

def _另一件(片: str) -> bool:
    import 詞形
    from 時間速度讀者 import 說多久
    m = re.match('(?i)\\W*(?:an?|another) (?:[a-z]+ ){1,3}?([a-z]+) (?=\\d|an? )', 片)
    return bool(m) and 說多久(詞形.動詞原形(m[1].lower()) or m[1].lower())

def _兩樣(句: str, 問意: set) -> bool:
    m = re.search('(?i)\\b([a-z]+(?:ing|s|ed)) and ([a-z]+(?:ing|s|ed)) (?:for|in|$)|\\b([a-z]+ing) and ([a-z]+ing)\\b', 句)
    return bool(m) and any((做和休息._原(w) in 問意 for w in m.groups() if w))
