# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_分價 = re.compile('(?i)\\badults?\\b[^.?!]*\\b(?:child(?:ren)?|kids?)\\b|\\b(?:child(?:ren)?|kids?)\\b[^.?!]*\\badults?\\b')
_幾個大人 = re.compile('(?i)\\b(?:\\d+|an?|one|two|three|four|five|six|seven|eight|nine|ten|some|several) (?:other )?(?:adults?|grown-ups?)\\b(?! tickets?)')
_伴 = '(?:wife|husband|sister|brother|friend|mother|father|mom|dad)'
_一家 = re.compile(f'\\b(?P<一>[A-Z][a-z]+|(?:Mr|Mrs|Ms)\\.? [A-Z][a-z]+)(?:,? and (?P<二>[A-Z][a-z]+|(?:his|her) (?:wife|husband))| (?P<帶>took|takes|brought|brings|goes with|went with))?,?(?(帶)| and) (?:his|her|their) (?P<幾>\\d+|two|three|four|five|six|seven|eight|nine|ten) (?P<小>children|kids)\\b(?! of\\b)')

def 照題(題: str) -> str:
    if not _分價.search(題) or _幾個大人.search(題) or len((中 := list(_一家.finditer(題)))) != 1:
        return 題
    import 題文正規
    m, 問 = (中[0], 題文正規.切句(題)[-1])
    if m.end() > 題.rfind(問) or (re.search(f"\\b{m['一'].split()[-1]}\\b|\\b(?:he|she|his|her)\\b", 問) and (not re.search('(?i)\\b(?:total|in all|altogether|spend|pay)\\b', 問))):
        return 題
    if len(re.findall(f"\\b{m['一'].split()[-1]}\\b", 題)) > 1 or re.search(f'\\b(?:his|her|their) {_伴}\\b', 題[:m.start()] + 題[m.end():]):
        return 題
    幾 = 2 if m['二'] else 1
    小 = f"{m['幾']} {m['小']}"
    頭 = f"{幾} adult{'s' * (幾 > 1)} and {小}"
    if m['帶']:
        頭 += ' went'
    return 題[:m.start()] + 頭 + 題[m.end():]
