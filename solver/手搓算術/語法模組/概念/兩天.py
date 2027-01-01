# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
from 基本.查 import 字式
_連 = '(?:,? (?:and|while|but)|;)'
_時 = '(?:(?:last|this|that) [a-z]+|(?:on|in|during) (?:the )?[a-z]+(?: (?:one|two|three|[1-9]))?|yesterday|today)'
_兩天 = re.compile(f'^(?P<甲時>{_時}),? (?P<甲>[^,;]+?){_連} (?P<乙時>{_時}),? (?P<乙>[^,;]+)\\.$', re.I)

def _是時候(段: str) -> bool:
    import 到哪
    from 文法部件 import 型別
    return any(('時間' in 型別(w) or 到哪._是時間(w) for w in 段.lower().split() if w not in ('on', 'in', 'the', 'during', 'last', 'this', 'that'))) or 段.lower() in ('yesterday', 'today')

def 拆(段: str) -> list:
    from 讀者寫行 import 數們
    m = _兩天.match(段)
    if not m or not _是時候(m['甲時']) or (not _是時候(m['乙時'])) or (m['甲時'].lower() == m['乙時'].lower()):
        return [段]
    兩 = [(m['甲'], m['甲時']), (m['乙'], m['乙時'])]
    if any((len(數們(x)) != 1 for x, _ in 兩)):
        return [段]
    return [f'{x[:1].upper()}{x[1:]} {t[:1].lower()}{t[1:]}.' for x, t in 兩]
_星 = '(?:mon|tues|wednes|thurs|fri|satur|sun)day'
_月 = '(?:January|February|March|April|May|June|July|August|September|October|November|December)'
_段 = '(?:morning|afternoon|evening|night|spring|summer|autumn|fall|winter)'
_表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
_長 = '(?:' + '|'.join(_表['算一次的']) + ')'
_哪天 = re.compile(f"(?:\\b(?:on|in|during|for|at) )?(?:\\b(?:the|his|her|its|their) )?(?:\\b(?P<星>(?i:{_星})(?i: {_段})?)|\\b(?P<月>{_月})|\\b(?P<前>(?i:last|this|that|first|second|1st|2nd|next|following|previous|early|late))(?: (?:(?<=first )|(?<=second )|(?<=early )|(?<=late ))(?!of |and |to )[a-z]+)?? (?P<長>(?i:{_長}|{_段}|{_星}))|\\b(?P<長二>(?i:{_長})) (?P<幾>(?i:one|two|1|2))\\b|\\b(?P<段>(?i:(?<=in the )(?:{_段})|(?<=during the )(?:{_段})|(?<=the )(?:morning|afternoon|evening)|(?<=in )(?:{_段})|(?<=at )night))|\\b(?P<飯>(?i:(?:before|after) (?:lunch|dinner|school|noon)|(?:at )?(?:dawn|dusk|noon)))|\\b(?P<昨>(?i:yesterday|today|tonight))(?: {_段})?)(?:'s\\b|\\b)")
_同號 = {'1': 'first', 'one': 'first', '1st': 'first', '2': 'second', 'two': 'second', '2nd': 'second'}

def 日子們(段: str) -> list:
    出 = []
    for m in _哪天.finditer(段):
        d = {k: (v or '').lower() for k, v in m.groupdict().items()}
        名 = d['星'] or d['月'] or d['段'] or d['飯'].removeprefix('at ') or d['昨'] or f"{_同號.get(d['前'] or d['幾'], d['前'] or d['幾'])} {d['長'] or d['長二']}"
        出.append((名, m.start(), m.end()))
    return 出

def _尾時(段: str) -> str:
    m = re.search(f'{_時}\\.$', 段, re.I)
    return m[0].rstrip('.').lower() if m else ''

def 照題(題: str) -> str:
    import 題文正規
    if not _哪天.search(題):
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    比 = re.search('\\b(?:more|fewer|less|difference|exceed|beat)\\b', 問)

    def 要拆(段們: list) -> bool:
        return len(段們) == 2 and bool(比 or any((問.lower().endswith(f' {_尾時(段)}?') for 段 in 段們)))
    新 = []
    for x in 身:
        兩 = 拆(x)
        新 += 兩 if 要拆(兩) else [x]
    return ' '.join([*新, 問]) if 新 != 身 else 題
