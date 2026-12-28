# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
from pathlib import Path
_錢 = '\\$ ?(?P<錢>\\d+(?:\\.\\d+)?)|(?P<錢二>\\d+(?:\\.\\d+)?) dollars?\\b'

@lru_cache(1)
def 字表() -> dict:
    表 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))
    return {k: re.compile(f"(?i)\\b(?:{'|'.join(v)})\\b") for k, v in 表.items() if k != '說明'}

def _幹(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

def 先算(題: str, 問一題) -> str:
    import 先算再問 as 先
    表 = 字表()
    if not re.search(_錢, 題) or not 表['裝'].search(題):
        return ''
    *前們, 問 = 先.句們(題) or ['']
    if not 前們 or not 表['問錢'].search(問) or 表['不碰'].search(題) or re.search('(?i)\\b(?:each|per|share[sd]?|split|one)\\b', 問) or re.search('\\d', 問):
        return ''
    文 = ' '.join(前們)
    錢們 = list(re.finditer(_錢, 文))
    if len(錢們) != 1:
        return ''
    元 = 錢們[0]['錢'] or 錢們[0]['錢二']
    甲 = re.search(f"(?i)\\b(?:each|every|a|an|one|1) (?P<容>[a-z]+) (?:can |will )?(?:{表['裝'].pattern[4:]}) (?:up to |exactly )?(?P<n>\\d+)(?: (?P<物>[a-z]+))?", 文)
    乙 = re.search('(?i)\\b(?:in|into|in to) (?:[a-z]+ )?(?P<容>[a-z]+) of (?P<n>\\d+)(?: each)?\\b(?: (?P<物>[a-z]+))?', 文)
    if bool(甲) == bool(乙):
        return ''
    m = 甲 or 乙
    容 = _幹(m['容'])
    句 = next((s for s in 前們 if 錢們[0][0] in s))
    後 = 句[句.index(錢們[0][0]) + len(錢們[0][0]):]
    是它 = 甲 is not None and m[0] in 句 and re.search('(?i)\\band (?:it )?(?:costs?|rents?|is rented|can be rented|hires?|is hired)\\b', 句[句.index(m[0]) + len(m[0]):]) or any((_幹(w) == 容 for w in re.findall('(?i)\\b(?:each|every|an?|one|1|per) ([a-z]+)', 句.replace(m[0], '') if 乙 else 句)))
    if not 是它 or re.search('(?i)^ (?:per|an?|each|every) (?!' + re.escape(m['容'][:-1]) + ')[a-z]+', 後):
        return ''
    賣 = bool(表['賣'].search(句))
    if 賣 == bool(表['租'].search(句)):
        return ''
    餘 = 先.數們(文.replace(m[0], ' ', 1).replace(錢們[0][0], ' ', 1))
    if not 1 <= len(餘) <= 2 or any(('.' in x for x in 餘)) or (len(餘) == 2 and (not re.search('(?i)\\b(?:the )?(?:rest|others|remaining)\\b', 文))):
        return ''
    if m['物'] and 甲:
        有 = {_幹(w) for x in re.finditer(f'\\b{餘[0]}((?: [a-z]+){{1,2}})', 文) for w in x[1].split()}
        if _幹(m['物']) not in 有 | {'people', 'person'}:
            return ''
    共 = 餘[0]
    if len(餘) == 2:
        if int(餘[1]) >= int(共) or not (剩 := 先.答(問一題, f'Tom has {共} pens. Tom gives away {餘[1]} pens. How many pens does Tom have left?')):
            return ''
        共 = str(int(剩))
    if int(共) < int(m['n']):
        幾 = 0 if 賣 else 1
    else:
        幾 = 先.答(問一題, f"There are {共} pens. Each box holds {m['n']} pens. " + ('How many full boxes can be made?' if 賣 else 'How many boxes are needed?'))
    if not 幾 or 幾 != int(幾):
        return ''
    return 先.買(((str(int(幾)), 元),))
if __name__ == '__main__':
    import sys
    import 描述入口
    for x in sys.argv[1:]:
        print(先算(x, 描述入口.解) or '（不換）')
