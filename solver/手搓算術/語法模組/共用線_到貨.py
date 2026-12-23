# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '共用線_到貨.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(map(re.escape, 詞們), key=len, reverse=True)) + ')'
_箱 = '(?:' + '|'.join((re.escape(w) + ('(?:es)?' if w.endswith('x') else 's?') for w in _表['箱'])) + ')'
_十 = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_數 = '(?:\\d+|' + '|'.join(_十) + ')'
_物 = '(?P<物>(?:[a-z-]+ ){0,2}?[a-z-]+)'
_訂 = re.compile(f"\\b{_或(_表['訂'])} (?P<箱數>{_數}) (?P<器>{_箱})(?:,? (?:of|with|containing|holding|each with|each containing|each holding) (?P<每>\\d+) {_物}(?: (?:each|apiece|in each|per {_箱}|in each {_箱}|inside each))?)?(?=[.,]|$)")
_內容 = re.compile(f'\\b(?:[Ee]ach|[Ee]very) (?P<器>{_箱})(?: that arrived| delivered)? (?:has|had|holds|held|contains|contained|still contained|comes with|came with) (?P<每>\\d+) {_物}(?=[.,]|$)')
_內容2 = re.compile(f'\\b(?P<每>\\d+) {_物} (?:per|in each|in every|to a) (?P<器>{_箱})\\b')
_全 = '(?:all(?: of)?(?: the| its| those)?(?: \\w+)?|every|each|everything|the (?:whole |entire )?(?:order|shipment|delivery))'
_沒 = f'(?:none(?: of (?:the|those|these|them))?|no)(?: {_數})?'
_幾 = f'(?P<k>{_數})(?: (?:more|full|complete|of (?:the|those|these|its)))?'
_沒到 = re.compile(f"\\b(?:the (?:other|last|final|remaining) )?{_幾}(?: {_箱})?(?: from (?:that|the) order)? {_或(_表['沒到'])}", re.I)
_取消幾 = re.compile(f"\\b{_或(_表['取消'])} (?:only )?(?:the (?:other|last|final) )?{_幾}(?: {_箱})?(?=\\b)", re.I)
_取消全 = re.compile(f"\\b{_或(_表['取消'])} (?:the|that|this|its|her|his)(?: whole| entire)? (?:order|request)\\b|\\b{_或(_表['取消'])} (?:all (?:{_數} )?{_箱}|every {_箱}|them all|all of them)|\\border (?:was|had been) (?:canceled|cancelled|withdrawn)\\b", re.I)
_一個沒到 = re.compile(f"\\b{_沒}(?: {_箱})? (?:{_或(_表['到'] + _表['出貨'])})", re.I)
_到幾 = re.compile(f"\\b(?:only )?(?:the (?:first|other|final|last|remaining) )?{_幾}(?: (?:full |complete )?{_箱})?(?: from (?:that|the)(?: same)? order)? (?:{_或(_表['到'])})", re.I)
_送到幾 = re.compile(f"\\b{_或(_表['送到'])} (?:only )?(?:all )?(?:the (?:first|other|final|last) )?{_幾} (?:full |complete )?{_箱}", re.I)
_全到 = re.compile(f"\\b(?:{_全})(?: (?:{_數} )?(?:the )?(?:other |remaining )?{_箱}| of them| others?)?(?: from (?:that|the) order)?(?: that was shipped| (?:it|she|he|they) kept on the order)? (?:\\w+ )?(?:{_或(_表['到'])})|\\b{_或(_表['送到'])} (?:every {_箱}|all (?:{_數} )?{_箱}|it in full|them full)", re.I)
_其餘到 = re.compile(f"\\bthe (?:rest|others?) (?:{_或(_表['到'])})|\\bthe other {_箱} (?:{_或(_表['到'])})", re.I)
_只出 = re.compile(f"\\b(?:only )?{_幾}(?: {_箱})? {_或(_表['出貨'])}", re.I)
_問 = re.compile(f"^How many (?P<物>(?:[a-z-]+ ){{0,2}}?[a-z-]+) (?:(?:actually )?(?:arrived|came|were (?:actually )?(?:delivered|received))|(?:did|does|do) (?P<主>[A-Za-z' ]+?) (?:actually )?(?P<動>receive|get|have)|are there)(?: (?:from|in) (?:the|that|its|her|his)(?: original| whole)? (?:order|supplier|boxes))?(?: in all| in total| altogether| total| now| across all the delivered [a-z]+)?\\?$")
_說不準, _問不接 = (re.compile(_表['說不準'], re.I), re.compile(_表['問不接'], re.I))

def _值(w: str) -> int:
    return int(w) if w.isdigit() else _十.index(w.lower()) + 1

def _幹(物: str) -> str:
    import 共用線
    return 共用線._單數(物.split()[-1])

def 答(句們: list[str], 解=None) -> dict | None:
    import 共用線
    問 = _問.match(句們[-1])
    if not 問 or _問不接.search(句們[-1]) or len(句們) < 3:
        return None
    身 = ' '.join(句們[:-1])
    身 = re.sub('(?:,? and )?\\b(?:there was |received )?no (?:replacement|extra|other|missing)(?: [a-z]+)?(?: (?:was|were) sent| from the [a-z]+)?', '', 身)
    if _說不準.search(身):
        return None
    訂們, 內們 = (list(_訂.finditer(身)), [*_內容.finditer(身), *_內容2.finditer(身)])
    內們 = [m for m in 內們 if not any((d.start() <= m.start() < d.end() for d in 訂們))]
    if len(訂們) > 1:
        return None
    每們 = {(int(m['每']), _幹(m['物'])) for m in [*訂們, *內們] if m['每']}
    if len(每們) != 1:
        return None
    每, 物 = next(iter(每們))
    if _幹(問['物']) != 物:
        return None
    餘 = 身
    for m in sorted([*訂們, *內們], key=lambda m: -m.start()):
        餘 = 餘[:m.start()] + ' ⋯ ' + 餘[m.end():]
    總們 = {_值(m['箱數']) for m in 訂們} | {_值(x) for x in re.findall(f'\\b(?:[Aa]ll|[Nn]one of the) ({_數}) {_箱}', 餘)}
    if len(總們) != 1:
        return None
    總 = 總們.pop()

    def 吃(式):
        nonlocal 餘
        中 = list(式.finditer(餘))
        餘 = 式.sub(' ⋯ ', 餘)
        return 中
    取全, 零 = (吃(_取消全), 吃(_一個沒到))
    少 = sum((_值(m['k']) for m in [*吃(_取消幾), *吃(_沒到)]))
    全到 = 吃(_全到)
    其餘 = 吃(_其餘到)
    送 = [_值(m['k']) for m in 吃(_送到幾)]
    到 = [_值(m['k']) for m in 吃(_到幾)]
    出 = [_值(m['k']) for m in 吃(_只出)]
    餘 = re.sub(f'\\b(?:[Aa]ll|[Ee]very|[Nn]one of the) {_數} {_箱}|\\bAll {_數}\\b', ' ', 餘)
    if re.search(f"\\d|\\b(?:{'|'.join(_十)})\\b", 餘, re.I):
        return None
    問有 = 問['動'] == 'have' or (問['動'] is None and 'are there' in 句們[-1])
    if 取全 or 零:
        if 少 or 送 or 到 or (全到 and (not 取全)) or 出:
            return None
        箱 = 0
    elif 送 or 到:
        箱 = sum(送) + sum(到)
        if 其餘:
            箱 = 總 - 少
        elif 箱 + 少 > 總 or (少 and 箱 + 少 != 總):
            return None
    elif 出:
        箱 = sum(出) - 少
        if not (全到 or 少) or 箱 < 0 or 箱 > 總:
            return None
    elif 全到 or 其餘 or (少 and (問有 or re.search('\\barrived?\\b', 句們[-1]))):
        箱 = 總 - 少
    else:
        return None
    if not 0 <= 箱 <= 總 or not (少 or 取全 or 零 or 全到 or 其餘 or 送 or 到):
        return None
    return 共用線._成({}, F(箱 * 每), '到貨', f'{總} 箱裡算數的 {箱} 箱 × 每箱 {每} {物}')
