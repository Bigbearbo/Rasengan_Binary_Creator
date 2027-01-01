# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 螺旋語 as 語
_換了樣 = frozenset({'different', 'new', 'unknown'})

def _同一種沒說過(身們: list, 問: str) -> str:
    from .認角色 import 問的樣沒說過
    import 明示二分
    樣 = 問的樣沒說過(身們, 問)
    if not 樣 or not 明示二分.是顏色(樣) or re.search(f'(?i)\\b{樣}\\b', ' '.join(身們)):
        return ''
    return f'題目沒提過 {樣} 的有多少'

def _換了沒說多快(身們: list, 問: str) -> str:
    from 基本 import 讀
    from 基本.查 import 字式, 字的用處
    有多快 = f"(?i)\\d[^.]*?(?:\\b{字式('每一個')}\\b|/|\\ban? )"
    if re.search(f"(?i)\\b(?:first|{字式('一開始')})\\b", 問) and (not any(('全部' in 字的用處(w) or '合起來' in 字的用處(w) for w in re.findall('[a-z]+', 問.lower())))):
        return ''
    for i, 句 in enumerate(身們):
        if not i or not any((re.search(有多快, s) for s in 身們[:i])) or any((re.search(有多快, s) for s in 身們[i:])):
            continue
        行 = 讀(句)
        快慢 = {d['號'] for d in 語.取欄(行, '詞') if '快慢的名字' in 字的用處(d['原形'].lower())}
        比字 = {d['原字'].lower() for d in 語.取欄(行, '字') if d['級'] == '比較'}
        修們 = [m for m in 語.取欄(行, '修') if m['號'] in 快慢]
        if any(('又一份' in 字的用處(m['修'].lower()) or m['修'].lower() in _換了樣 | 比字 for m in 修們)) and (not any((r['角色'] in ('比', '倍') for r in 語.取欄(行, '角')))):
            return '後來換成另一種快慢，題目沒說多快'
    return ''

def 沒說比例尺(身們: list, 問: str) -> str:
    身 = ' '.join(身們).lower()
    if not re.search('\\b(?:real|actual|actually|in real life)\\b', 問.lower()) or not re.search('\\bon (?:a|an|the) (?:[a-z]+ )?(?:map|drawing|blueprint|plan)\\b', 身):
        return ''
    說過 = re.search('\\b(?:scale|represents?|stands? for|equals?|corresponds?|for every|every|each|times)\\b|\\d ?: ?\\d|=', 身)
    return '' if 說過 or len(re.findall('\\d+(?:\\.\\d+)?', 身)) > 1 else '圖上一段是真的多長，題目沒說'

def 沒說從幾到幾(身們: list, 問: str) -> str:
    import 接基本行
    if any((re.search('\\d', s) for s in 身們)):
        return ''
    行 = 接基本行.基本行(問)
    倍 = [m.end() for m in re.finditer('(?i)\\b(?:multiples? of|divisible by)\\b', 問)]
    數 = [int(d['位']) for d in 語.取欄(行, '數') if d['值'] not in ('x', 'both')]
    return '從幾數到幾沒說' if 倍 and 數 and (min(數) >= 倍[0]) and (not re.search('(?i)\\b(?:less|greater|more|between|from|under|over|below|above|up to|digits?)\\b', 問)) else ''

def 缺什麼(題: str) -> str:
    if not 題 or not 題.isascii():
        return ''
    import 題文正規
    *身們, 問 = 題文正規.切句(題) or ['']
    return _同一種沒說過(身們, 問) or _換了沒說多快(身們, 問) if 身們 else ''
