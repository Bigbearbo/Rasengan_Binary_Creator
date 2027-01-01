# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 題文正規
_一把 = re.compile('\\b(?:a (?:small |large |big |whole )?(?:handful|number|bunch|batch|portion)|part|several|a few) (?:more )?of (?:the|his|her|their|its|these|those) (?P<物>(?:[a-z]+ )?[a-z]+s)\\b|\\b(?:a (?:small |large )?(?:handful|number|bunch|batch) of|several|a few) (?P<物二>(?:[a-z]+ )?[a-z]+s)\\b', re.I)
_不動 = re.compile('\\d|\\b(?:only|quite|just|each|every|per|than|some)\\b', re.I)
_裝 = re.compile('\\b(?P<盒>(?:the|a|an) (?:[a-z]+ )?[a-z]+) (?:holds|contains|held|contained) (?=\\d+ [a-z]+)', re.I)
_到總數 = re.compile(',? (?:bringing|which (?:brings|brought)|raising|increasing) (?P<誰>her|his|their) (?:new |grand )?total (?:number )?(?:up )?to (?P<幾>\\d+ [a-z ]+)\\.$')
_代 = {'her': 'she has', 'his': 'he has', 'their': 'they have'}

def _叫some(句: str) -> str:
    if _不動.search(句):
        return 句
    return _一把.sub(lambda m: f"{('Some' if m.start() == 0 else 'some')} {m['物'] or m['物二']}", 句, count=1) if len(_一把.findall(句)) == 1 else 句

def _總數另說(句: str) -> list:
    m = _到總數.search(句)
    return [句[:m.start()] + '.', f"Now {_代[m['誰']]} {m['幾']}."] if m else [句]

def 照題(題: str) -> str:
    if not 題.isascii():
        return 題
    *身, 問 = 題文正規.切句(題) or ['']
    新 = [_叫some(x) if i and re.search('\\d', ' '.join(身[:i])) else x for i, x in enumerate(身)]
    新 = [y for x in 新 for y in _總數另說(x)]
    動過 = ' '.join((x.lower() for x in 新 if re.search('\\b(?:moves?|moved|takes?|took|shift\\w*|transfer\\w*|carr\\w+|puts?)\\b', x)))
    新 = [_裝.sub(lambda m: f"{m['盒']} has " if re.search(f"\\b(?:from|to|into|onto|off|out of) {re.escape('the ' + m['盒'].split(None, 1)[1].lower())}\\b", 動過) else m[0], x) for x in 新]
    return ' '.join([*新, 問]) if 新 != 身 else 題
