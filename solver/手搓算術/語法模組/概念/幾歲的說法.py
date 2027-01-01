# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 拆兩句
_是幾 = re.compile('^(?P<甲>(?:An?|The|His|Her|Their) (?P<人>[a-z]+) is (?P<幾>\\d{1,3}))(?:(?:,| and|, and) (?P<乙>(?:his|her|the|their) (?P<人二>[a-z]+) is (?P<幾二>\\d{1,3})))?\\.$')

def _家人(字: str) -> bool:
    from 常識 import 集合
    return 集合.屬於(字, 'relative', 用候選=False).get('值') == 1

def 拆(句: str) -> list:
    m = _是幾.match(句)
    if not m or not _家人(m['人']) or (m['人二'] and (not _家人(m['人二']))) or any((int(n) > 120 for n in (m['幾'], m['幾二'] or '0'))):
        return []
    們 = [[(m.start('甲'), m.end('甲')), ' years old.']]
    if m['乙']:
        們.append([(m.start('乙'), m.end('乙')), ' years old.'])
    return 拆兩句.寫(句, *們)
