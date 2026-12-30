# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
import 螺旋語 as 語
_元 = '(?:\\$ ?(?:\\d+(?:\\.\\d+)?)|(?:\\d+(?:\\.\\d+)?)[- ](?:dollars?|cents?)\\b)'
_多 = '(?:an (?:extra|additional) |another |only )?'
_物 = '(?P<物>[a-z]+(?:-[a-z]+)?(?: [a-z]+)?)'
_它 = '(?:it|them|one|1|each(?: one| 1)?)'

@lru_cache(None)
def 字表() -> dict:
    import 載入
    from .附加費 import 費的字
    return {**{k: v for k, v in 載入.表('概念/加工.json').items() if k != '說明'}, '每個都要': 費的字('收', '每個')}

def _幹(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) if w.lower().endswith(('ing', 'ed')) and 詞形.動詞原形(w.lower()) else 詞形.幹(w.lower()) or w.lower()

def _錢(字: str) -> str:
    v = F(re.search('\\d+(?:\\.\\d+)?', 字)[0])
    return str(v / 100 if 'cent' in 字.lower() else v)

def _字們(事: str, 物: str='') -> str:
    return ' '.join(dict.fromkeys((_幹(w) for w in re.findall('[a-z]+', 事.lower()) if w not in 字表()['不算字'] and _幹(w) != _幹(物.split()[-1] if 物 else ''))))

def _行(物: str, 錢: str, 事: str) -> list:
    import 單位換算
    if 物 != '它' and (單位換算.單位(_幹(物.split()[-1])) or _幹(物.split()[-1]) in ('time', 'person', 'order', 'ride')):
        return []
    字 = _字們(事, '' if 物 == '它' else 物)
    if not 字:
        return []
    return [語.行('加工', ' '.join((_幹(w) for w in 物.split())) if 物 != '它' else 物, _錢(錢), '' if 字.split()[0] in map(_幹, 字表()['每個都要']) else 字)]

def 讀加(文: str) -> list:
    上 = '(?:' + '|'.join(字表()['加上去']) + ')'
    式們 = (f'(?P<事>[a-z]+(?: [a-z]+)??) (?:costs?|is|adds?) {_多}(?P<錢>{_元}) (?:more|extra) (?:per|for each|for every|on each) (?P<每>[a-z]+(?: [a-z]+)?)(?P<它>)?(?P<物>)?(?P<各>)?', f'(?P<事>(?:[a-z]+ )?[a-z]+ing\\b(?: [a-z ]+?)??(?: (?:on|onto|to|in|for) (?:(?P<它>{_它})|(?:an?|each|every|the) {_物}))?) (?:costs?|is|adds?) {_多}(?P<錢>{_元})(?: more| extra)?(?: (?:per|for each|for every|on each|each|an?) (?P<每>[a-z-]+(?: [a-z]+)?)| (?P<各>each|apiece))?', f'(?P<事>an? [a-z ]+?) on (?:(?P<它>{_它})|(?:an?|each|every|the) {_物}) (?:costs?|is|adds?) {_多}(?P<錢>{_元})(?: more| extra)?(?P<每>)?(?P<各>)?', f'there is (?:an? )?(?P<事>[a-z]+(?: [a-z]+)?) (?:fee|charge|cost) of (?P<錢>{_元}) (?:per|for each|for every|on each) (?P<每>[a-z]+(?: [a-z]+)?)(?P<它>)?(?P<物>)?(?P<各>)?', f"[a-z' ]+? {上} {_多}(?P<錢>{_元})(?: more| extra)? (?:to|for) (?P<事>[a-z ]+?) (?:on|onto|to|in|for) (?:(?P<它>{_它})|(?:an?|each|every|the) {_物})(?P<每>)?(?P<各>)?", f"[a-z' ]+? {上} {_多}(?P<錢>{_元})(?: more| extra)? to (?P<事>[a-z]+) (?:(?P<它>{_它})|(?:an?|each|every|the) {_物})(?P<每>)?(?P<各>)?", f"[a-z' ]+? {上} {_多}(?P<錢>{_元})(?: more| extra)? (?:per|for each|for every) (?P<每>[a-z]+(?: [a-z]+)?) (?:to|for) (?P<事>[a-z ]+)(?P<它>)?(?P<物>)?(?P<各>)?")
    for 式 in 式們:
        if (m := re.fullmatch(式, 文.strip(), re.I)):
            物 = m['每'] or m['物'] or ('它' if m['它'] or m['各'] or re.search('(?i) (?:more|extra)$', 文) else '')
            物 = re.sub('(?i)^single ', '', 物)
            行 = _行(物, m['錢'], m['事']) if 物 else []
            return [語.改(x, 字='') for x in 行] if re.search('(?i)\\b(?:charged|added)\\b', 文) else 行
    return []
_尾巴 = '(?=$|,| (?:cost|costs|at|for|in|and|if|altogether|come|total)\\b)'

def 讀要(文: str) -> tuple:
    出 = []
    要 = '(?:' + '|'.join(字表()['要']) + ')'

    def 帶(m):
        出.append(語.行('要加', _幹(m['物']), _字們(m['字'])))
        return m['頭']
    文 = re.sub('(?i)\\b(an?|one|\\d+) ([a-z]+)( costs?)? without (?:an? |the |any )?[a-z]+$', '\\1 plain \\2\\3', 文)
    文 = re.sub(f'(?i)(?P<頭>(?<![\\w.$])(?:\\d+|an?|one) (?:[a-z]+ ){{0,2}}?(?P<物>[a-z]+)),? (?:each )?with (?:an? |the |his |her |their |custom )?(?P<字>[a-z]+(?: [a-z]+)?? ?(?:on (?:it|them|each))?){_尾巴}', 帶, 文)
    if (m := re.search(f'(?i),? and {要} (?:each(?: one| 1)?(?: of them)?|all(?: of them)?|them(?: all)?|both|every (?:one|1)) (?P<字>[a-z]+(?:ed|en|t))$', 文)):
        出.append(語.行('要加', '它', _字們(m['字'])))
        文 = 文[:m.start()]
    elif (m := re.search(f'(?i),? (?:and|with)(?: {要}| adds?| added)? (?P<字>(?:an? |the )?[a-z ]+?) (?:on|for|to) (?:only |just )?(?P<幾>\\d+)(?: of (?:them|(?:the|his|her|their) (?P<物>[a-z]+)))$', 文)):
        出.append(語.行('只加', _幹(m['物']) if m['物'] else '它', _字們(m['字']), m['幾']))
        文 = 文[:m.start()]
    elif (m := re.search(f'(?i),? and {要} (?P<幾>\\d+) of them (?P<字>[a-z]+(?:ed|en|t))$|(?:^|,? and )(?:he|she|they|[a-z]+) {要} to (?P<字二>[a-z]+) (?P<幾二>\\d+) of (?:them|(?:the|those) [a-z ]+)$', 文)):
        出.append(語.行('只加', '它', _字們(m['字'] or m['字二']), m['幾'] or m['幾二']))
        文 = 文[:m.start()]
    elif (m := re.search(f'(?i),? and {要} (?P<字>(?:an? |the )?[a-z ]+?) on (?:each|every|all)(?: one| 1| of them| (?P<物>[a-z]+))?$', 文)):
        出.append(語.行('要加', _幹(m['物']) if m['物'] else '它', _字們(m['字'])))
        文 = 文[:m.start()]
    return (文, 出)

def 只加幾個(加們: list, 只們: list) -> tuple:
    錢 = F(0)
    for 只 in 只們:
        對 = [d for d in 加們 if any((_同字(a, b) for a in d['字'].split() for b in 只['字'].split()))]
        if len(對) != 1:
            return None
        錢 += F(只['幾個']) * F(對[0]['多少'])
        加們 = [d for d in 加們 if d is not 對[0]]
    return (加們, 錢)

def _同字(甲: str, 乙: str) -> bool:
    return 甲 == 乙 or (len(甲) > 3 and len(乙) > 3 and (甲.startswith(乙) or 乙.startswith(甲)))

def 是素的(字: str) -> bool:
    return 字 in 字表()['素的']

def 加多少(名: str, 論: str, 加們: list, 要們: list, 只一樣: bool):
    頭 = 名.split()[-1] if 名 else ''
    這 = [d for d in 加們 if d['物'].split()[-1] in (頭, 論) or (d['物'] == '它' and 只一樣)]
    說 = {w for w in 名.split()[:-1]} | {w for d in 要們 if d['物'] in (頭, 論) or (d['物'] == '它' and 只一樣) for w in d['字'].split()}
    用, 共 = ([], F(0))
    for d in 這:
        if d['字'] and (not any((_同字(a, b) for a in d['字'].split() for b in 說))):
            if any((是素的(w) for w in 說)):
                用.append(d)
                continue
            return (None, f"題目沒說：{名} 要不要另外加（{d['字']}）")
        共 += F(d['多少'])
        用.append(d)
    return (共, 用)
