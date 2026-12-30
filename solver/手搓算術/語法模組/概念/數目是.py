# -*- coding: utf-8 -*-
import re
import 題文正規
from 基本 import 查
_式 = re.compile("The (?:total |whole |overall )?number of (?P<物>[a-z]+(?: [a-z]+)?)(?P<處> (?P<介>in|on|at) (?P<哪>the|an?|his|her|their|its|this|that|each|every|[A-Z][a-z]+'s) (?P<地>[a-z]+(?: [a-z]+)?))? (?P<是>is|was|are|were) (?P<數>\\d[\\d,]*)\\.")

def 換成有(題: str) -> str:
    if 'umber of' not in 題 or not 題.isascii():
        return 題
    原 = 題文正規.切句(題)
    句們 = [y for x in 原 for y in _兩個分開(x)]
    if any((re.search('\\bnumber\\b', x, re.I) for x in 句們 if not _式.fullmatch(x) and (not re.fullmatch('(?:What|Find|How many) (?:[a-z]+ ){0,3}?number of [^?]*\\?', x)))):
        return 題
    出 = []
    for 句 in 句們:
        m = _式.fullmatch(句)
        if not m:
            出.append(句)
        elif m['哪'] and m['哪'].lower() in {'a', 'an', *查.字式('每一個').split('|')}:
            出.append(f"Each {m['地']} {('has' if m['是'] in ('is', 'are') else 'had')} {m['數']} {m['物']}.")
        else:
            出.append(f"There {('are' if m['是'] in ('is', 'are') else 'were')} {m['數']} {m['物']}{m['處'] or ''}.")
    return ' '.join(出) if 出 != 句們 else 題

def 在場(題: str) -> str:
    return ' '.join((re.sub('^(There (?:is|are|was|were) \\d[^.?]*? [a-z]+) present(?= (?:in|at|on) |\\.$)', '\\1', x) for x in 題文正規.切句(題))) if ' present' in 題 and 'There' in 題 else 題

def _兩個分開(句: str) -> list:
    段 = [x[0].upper() + x[1:].rstrip('.') + '.' for x in re.split(',? and (?=the (?:total )?number of )', 句)]
    return 段 if len(段) > 1 and all((_式.fullmatch(x) for x in 段)) else [句]
