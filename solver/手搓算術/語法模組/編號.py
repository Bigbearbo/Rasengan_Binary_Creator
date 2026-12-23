# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_詞 = json.loads((Path(__file__).resolve().parent / '編號.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(map(re.escape, dict.fromkeys(詞們)), key=len, reverse=True)) + ')'
_後面是名 = "(?=\\s*(?:[.,;?!]|$|'s\\b)|\\s+(?:has|have|had|holds?|held|contains?|contained|carries|carried|is|are|was|were|can|could|will|did|does|do|leaves|left|leaves|arrives|arrived|departs|needs|needed|sells|sold|gets|got|receives|received|made|makes|starts|started|began|begins|scored|scores|collected|collects|won|lost|and|or|but|to|at|in|on|from|for|with|there|now|than|after|before|also|only|then|when|if|while)\\b)"
_式 = re.compile(f"(?<![\\w-])(?P<冠>(?:the|a|an) )?(?P<物>{_或(_詞['東西'] + _詞['有次序'])}) ?(?:number |no\\. ?|# ?)?(?P<n>\\d{{1,5}}){_後面是名}", re.I)
_明 = re.compile(f"(?<![\\w-])(?P<冠>(?:the|a|an) )?(?P<物>{_或(_詞['東西'] + _詞['有次序'])}) (?:number |no\\. ?|# ?)(?P<n>\\d{{1,5}})\\b", re.I)

def _拼(n: int) -> str:
    import 數詞
    個 = {v: w for w, v in 數詞.個.items()}
    return ''.join((個[int(c)] for c in str(n)))
_第幾 = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5}
_序式 = re.compile(f"(?<![\\w-])(?:the )(?P<序>{_或(_第幾)}) (?P<物>{_或(_詞['東西'])})\\b(?!-)", re.I)

def _第幾個(題: str) -> str:
    中 = list(_序式.finditer(題))
    if len({m['序'].lower() for m in 中}) < 2 or len({m['物'].lower() for m in 中}) != 1 or re.search(f"(?i)\\b{中[0]['物']}(?:s|es)?\\b", _序式.sub('', 題)) or re.search(f'(?i)\\bthe {_或(_第幾)}\\b', _序式.sub('', 題)):
        return 題
    return _序式.sub(lambda m: m['物'].capitalize() + _拼(_第幾[m['序'].lower()]), 題)

def 去(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 2:
        return 題
    述, 問 = (' '.join(句們[:-1]), 句們[-1])
    新述 = _第幾個(_去號(述))
    if 新述 == 述:
        return 題 if not _去號(題) != 題 else _只換問(題, 述, 問)
    return _只換問(新述 + ' ' + 問, 新述, 問, 述)

def 問幾個對不上(題: str) -> str | None:
    import 題文正規
    句們 = 題文正規.切句(題)
    述, 問 = (' '.join(句們[:-1]), 句們[-1] if 句們 else '')
    有: dict = {}
    for m in _序式.finditer(述):
        有.setdefault(m['物'].lower(), set()).add(m['序'].lower())
    for m in [*_式.finditer(述), *_明.finditer(述)]:
        有.setdefault(m['物'].lower(), set()).add(m['n'])
    數 = {'two': 2, 'three': 3, 'four': 4, 'five': 5}
    for 物, 號 in 有.items():
        if len(號) > 1 and (m := re.search(f'(?i)\\b(?:the|these|those) (?P<n>\\d+|{_或(數)}) {物}(?:s|es)\\b', 問)) and (int(數.get(m['n'].lower(), 0) or m['n']) != len(號)):
            return f"【規則守門】說了 {len(號)} 個 {物}，問的是 {m['n']} 個，指不出是哪幾個"
    return None

def _只換問(新題: str, 新述: str, 問: str, 原述: str='') -> str:
    唯 = {}
    for m in [*_式.finditer(原述), *_明.finditer(原述)]:
        唯.setdefault(m['物'].lower(), set()).add(m['n'])
    出 = 問
    for m in sorted([*_式.finditer(問), *(x for x in _明.finditer(問) if not any((x.start() < y.end() and y.start() < x.end() for y in _式.finditer(問)))), *(x for w in 唯 for x in re.finditer(f'(?<![\\w-])(?P<冠>(?:the|a|an) )?(?P<物>{w}) (?P<n>\\d{{1,5}})\\b(?![.,]\\d)', 問, re.I) if x['物'][0].isupper())], key=lambda m: -m.start()):
        物 = m['物'].lower()
        if 物 not in 唯 or 物 in _詞['有次序'] or 出[m.start():m.end()] != m[0]:
            continue
        名 = 'the ' + 物 if len(唯[物]) == 1 and m['n'] in 唯[物] else 物.capitalize() + _拼(int(m['n']))
        出 = 出[:m.start()] + 名 + 出[m.end():]
    出 = _序式.sub(lambda m: m['物'].capitalize() + _拼(_第幾[m['序'].lower()]), 出) if re.search(f"\\b{_或([x.capitalize() for x in _詞['東西']])}{_或([_拼(n) for n in _第幾.values()])}\\b", 新述) and (not 唯) else 出
    return 新述 + ' ' + 出

def _去號(題: str) -> str:
    中 = [m for m in _式.finditer(題)]
    中 += [m for m in _明.finditer(題) if not any((m.start() < x.end() and x.start() < m.end() for x in 中))]
    if not 中:
        return 題
    對 = {(m['物'].lower(), m['n']) for m in 中}
    中 += [m for m in re.finditer(f'(?<![\\w-])(?P<冠>(?:the|a|an) )?(?P<物>{_或([x for x, _ in 對])}) (?P<n>\\d{{1,5}})\\b(?![.,]\\d)', 題, re.I) if m['物'][0].isupper() and (not any((m.start() < x.end() and x.start() < m.end() for x in 中)))]
    號: dict = {}
    for m in 中:
        物 = m['物'].lower()
        句首 = m.start('物') == 0 or re.search('[.!?]\\s+$', 題[:m.start()]) is not None
        if not m['物'][0].isupper() and (not 句首) and m['冠'] and (not re.search('(?:number|no\\.|#)', m[0], re.I)):
            return 題
        if 物 in _詞['有次序'] and len(re.findall(f'(?i)\\b{物}s?\\b', 題)) > 1:
            return 題
        if 物 in _詞['有次序'] and re.search(f"(?i)\\b{_或(_詞['是數量'])}\\b[^.?!]*\\b{物}s? {m['n']}\\b|\\b{物}s? {m['n']} {_或(_詞['是數量'])}\\b", 題):
            return 題
        號.setdefault(物, set()).add(m['n'])
    if any((物 in _詞['有次序'] and len(n) > 1 for 物, n in 號.items())):
        return 題
    出, 前 = ([], 0)
    for m in sorted(中, key=lambda m: m.start()):
        物 = m['物'].lower()
        句首 = m.start() == 0 or re.search('[.!?]\\s+$', 題[:m.start()]) is not None
        if len(號[物]) == 1:
            新 = ('The ' if 句首 else 'the ') + 物
        else:
            新 = 物.capitalize() + _拼(int(m['n']))
        出 += [題[前:m.start()], 新]
        前 = m.end()
    return ''.join(出) + 題[前:]
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(去(q))
