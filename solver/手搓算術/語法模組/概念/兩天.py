# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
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
