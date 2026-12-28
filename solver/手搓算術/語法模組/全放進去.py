# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_放 = re.compile('(?i)(?:then |next, |later, |after that, )?(?P<誰>[A-Z][a-z]+|he|she|they) (?:[a-z]+ly )?(?:puts?|places?|placed|pours?|poured|mix(?:es|ed)?|combines?|combined|dumps?|dumped|drops?|dropped) (?:all (?:of )?(?:the |these |those |their )?|every )(?P<物>[a-z]+)(?: together)? (?:into|in|inside) (?:an?|the|one|his|her|their) (?P<器>[a-z ]+?)\\.?')
_拿 = re.compile('(?P<誰>[A-Z][a-z]+)(?:, (?:his|her|their|a) [a-z]+,)? (?:also |then )?(?P<動>[a-z]+) (?:a (?:full |total of )?)?(?P<數>\\d+(?:\\.\\d+)?) (?:(?P<單>[a-z]+) of )?(?P<物>[a-z]+)(?: by (?:him|her)self)?(?: (?:in|from|at) (?:his|her|the|an?|their) [a-z ]+?)?\\.?')

def 照題(題: str) -> str:
    if re.search('[\\u4e00-\\u9fff%$:]', 題) or not re.search('(?i)\\b(?:all|every) ', 題):
        return 題
    import 詞形
    import 題文正規
    *句, 問 = 題文正規.切句(re.sub('\\s+', ' ', 題.strip()))
    句 = [y for x in 句 for y in re.split('; (?=[A-Z])', x)]
    句 = [re.sub('^((?:In|At|From) (?:his|her|the|an?|their) [a-z ]+), ([A-Z].*?)\\.?$', '\\2 \\1.', x) for x in 句]
    句 = [re.sub(' (In|At|From) (?=(?:his|her|the|an?|their) [a-z ]+\\.$)', lambda m: f' {m[1].lower()} ', x) for x in 句]
    放 = _放.fullmatch(句[-1]) if len(句) > 2 else None
    拿 = [_拿.fullmatch(x) for x in 句[:-1]]
    if not 放 or not all(拿):
        return 題
    幹 = lambda w: 詞形.幹(w.lower()) or w.lower()
    中 = [m for m in 拿 if 幹(m['物']) == 幹(放['物'])]
    器 = 放['器'].split()[-1]
    if not 中 or len({m['單'] for m in 中}) != 1 or (not re.search(f'(?i)\\bin the (?:[a-z]+ )*{器}\\b', 問)) or re.search('(?i)\\b(?:left|more|than|each|did|does)\\b', 問) or (not re.search(f"(?i)\\b{幹(放['物'])}", 問)):
        return 題
    單 = 中[0]['單']
    if 單 and (not re.search(f'(?i)\\b{單}\\b', 問)) or len({幹(m['動']) for m in 中}) != 1:
        return 題
    物 = f"{單} of {中[0]['物']}" if 單 else 中[0]['物']
    原 = 詞形.動詞原形(中[0]['動']) or 中[0]['動']
    人 = list(dict.fromkeys((m['誰'] for m in 中)))
    if len(人) != len(中):
        return 題
    前 = ' '.join((f"{m['誰']} {m['動']} {m['數']} {物}." for m in 中))
    return f"{前} How many {物} did {('they' if len(人) > 1 else 人[0])} {原}{(' in all' if len(人) > 1 else '')}?"
