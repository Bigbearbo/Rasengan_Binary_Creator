# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
import 詞形
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '共用線_到貨.json').read_text(encoding='utf-8'))
_或 = lambda 詞們: '(?:' + '|'.join(sorted(map(re.escape, 詞們), key=len, reverse=True)) + ')'
_箱 = '(?:' + '|'.join((re.escape(w) + ('(?:es)?' if w.endswith('x') else 's?') for w in _表['箱'])) + ')'
_十 = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve']
_數 = '(?:\\d+|' + '|'.join(_十) + ')'
_物 = '(?P<物>(?:[a-z-]+ ){0,2}?[a-z-]+)'
_訂 = re.compile(f"\\b{_或(_表['訂'])} (?P<箱數>{_數}) (?P<器>{_箱})(?:,? (?:of|with|containing|holding|each with|each containing|each holding) (?P<每>\\d+) {_物}(?: (?:each|apiece|in each|per {_箱}|in each {_箱}|inside each))?)?(?=[.,]|$| (?:on|in|at|from) )")
_內容 = re.compile(f'\\b(?:[Ee]ach|[Ee]very) (?P<器>{_箱})(?: that arrived| delivered)? (?:has|have|had|holds?|held|contains?|contained|still contained|comes with|came with) (?P<每>\\d+) {_物}(?=[.,]|$)')
_內容2 = re.compile(f'\\b(?P<每>\\d+) {_物} (?:per|in each|in every|to a) (?P<器>{_箱})\\b')
_份內容 = re.compile(f'\\b(?P<k>{_數})(?: of (?:the|his|her|their|those))?(?: {_箱})? (?:each )?(?:has|have|had|hold|holds|held|contain|contains|contained) (?P<每>\\d+) {_物} each\\b', re.I)
_除 = re.compile(f'\\b(?:all|every one)(?: of (?:the|them))?(?: {_箱})? ⊖ (?P<k>{_數})\\b(?: of (?:the|them|those))?(?: {_箱})?', re.I)
_幾 = re.compile(f'\\b(?P<k>{_數})\\b(?: (?:full|complete))?(?: of (?:the|those|these|its|them))?(?: {_箱})?', re.I)
_零 = re.compile(f'\\b(?:none(?: of (?:the|those|these|them))?|no(?= {_箱})|nothing|neither|zero|not (?:a single|even one|one|any)(?: one)?(?: of (?:the|those|these|them))?)\\b(?: {_數}\\b)?(?: {_箱})?', re.I)
_全 = re.compile(f"\\b(?:all|every|each|everything|they|(?:whole|entire|the|her|his|their|that|this) (?:order|shipment|delivery|supplier's order)|it in full)\\b", re.I)
_其餘 = re.compile(f'\\b(?:the|all the|all of the|each of the|every one of the) (?:rest|others?|remaining)\\b(?: {_箱})?', re.I)
_問 = re.compile('^How many (?P<物>(?:[a-z-]+ ){0,2}?[a-z-]+) (?P<餘>(?:did|does|do|are|were|was|actually|arrived?|came|come|reached|got|made|had|have)\\b.*)\\?$')
_說不準, _問不接 = (re.compile(_表['說不準'], re.I), re.compile(_表['問不接'], re.I))
_義 = {k: re.compile(f"\\b(?:{'|'.join(v)})\\b", re.I) for k, v in _表['字義'].items()}

def _值(w: str) -> int:
    return int(w) if w.isdigit() else _十.index(w.lower()) + 1

def _幹(物: str) -> str:
    import 共用線
    return 共用線._單數(物.split()[-1])

def _小句(段: str, 物: str, 總: int):
    誰, k = (None, 0)
    沒裝 = re.search(f'\\b(?:has|have|had|hold|holds|held|contain|contains|contained|with) (?:nothing|no(?: {re.escape(物)}[a-z]*| [a-z]+)|not a single [a-z]+)\\b', 段, re.I)
    if 沒裝:
        段 = 段[:沒裝.start()] + ' empty ' + 段[沒裝.end():]
    段 = re.sub(f'\\b(?:other|remaining) (?={_數}\\b)', '', 段, flags=re.I)
    for 名, 式 in (('除', _除), ('零', _零), ('其餘', _其餘), ('幾', _幾), ('全', _全)):
        if (m := 式.search(段)):
            誰, k = (名, _值(m['k']) if 'k' in 式.groupindex else 0)
            段 = 段[:m.start()] + ' ' + 段[m.end():]
            break
    if re.search(f'\\b{_數}\\b', 段, re.I):
        return False
    否 = bool(_義['否'].search(段))
    if _義['沒算'].search(段):
        果 = None if 否 else '沒'
    elif _義['算'].search(段):
        果 = '沒' if 否 else '算'
    elif _義['出'].search(段):
        果 = '沒' if 否 else '出'
        誰 = 誰 or ('全' if 否 and re.search('\\banything\\b', 段) else None)
    else:
        果 = None
    if 誰 is None:
        return None
    if 果 is None:
        return False if 誰 != '全' and (not (誰 == '幾' and k == 總)) or 否 else None
    if 誰 == '零':
        return ('全', 0, {'算': '沒', '出': '沒', '沒': '算'}[果])
    return (誰, k, 果)

def _又拿來空的(身: str) -> bool:
    from 基本.查 import 動作類
    return any((動作類(詞形.查動詞(m[1].lower())['原形'] if 詞形.查動詞(m[1].lower()) else m[1].lower()) in ('拿到', '用錢換進來', '放') for m in re.finditer(f'\\b([A-Za-z]+) (?:{_數}) (?:more |new |extra )?empty\\b', 身)))

def 答(句們: list[str], 解=None) -> dict | None:
    import 共用線
    問 = _問.match(句們[-1])
    if not 問 or _問不接.search(句們[-1]) or (not (_義['問'].search(問['餘']) or _義['算'].search(問['餘']))):
        return None
    身 = ' '.join(句們[:-1])
    身 = re.sub('(?:,? and )?\\b(?:there was |received )?no (?:replacement|extra|other|missing)(?: [a-z]+)?(?: (?:was|were) sent| from the [a-z]+)?', '', 身)
    身 = re.sub(f"\\b[Oo](?:f|ut of) (?:all )?the ({_數}) ({_箱})(?: that)?((?: [A-Za-z']+){{1,3}}) (ordered|bought|requested),?", '\\3 \\4 \\1 \\2,', 身)
    身 = re.sub(f'\\b(?:each|every one|all) of the (?:others?|rest|remaining {_箱}|other {_箱}) (?=(?:has|have|had|holds?|held|contains?|contained) \\d)', 'each box ', 身, flags=re.I)
    身 = re.sub(f'\\b(?:the (?:others?|rest)|the (?:other|remaining) {_箱})(?: each| all)? (?=(?:has|have|had|holds?|held|contains?|contained) \\d)', 'each box ', 身, flags=re.I)
    身 = re.sub(f'\\b(?:filled|packed|loaded) (?:only )?({_數}) ({_箱}) with (\\d+ [a-z ]+? each)\\b', '; \\1 \\2 hold \\3 ;', 身)
    身 = re.sub(',? (?:which|that) (?=(?:is|are|was|were|had|got)\\b)', ' ', 身)
    身 = re.sub('(\\b[Ee]ach box \\w+ \\d+ [a-z ]+?) each\\b', '\\1', 身)
    if _說不準.search(身):
        return None
    訂們, 內們, 份們 = (list(_訂.finditer(身)), [*_內容.finditer(身), *_內容2.finditer(身)], list(_份內容.finditer(身)))
    內們 = [m for m in 內們 if not any((d.start() <= m.start() < d.end() for d in [*訂們, *份們]))]
    if len(訂們) > 1 or len(份們) > 1:
        return None
    每們 = {(int(m['每']), _幹(m['物'])) for m in [*訂們, *內們, *份們] if m['每']}
    if len(每們) != 1:
        return None
    每, 物 = next(iter(每們))
    if _幹(問['物']) != 物:
        return None
    餘 = 身
    for m in sorted([*訂們, *內們, *份們], key=lambda m: -m.start()):
        餘 = 餘[:m.start()] + (' ; ' if m in 份們 else ' ⋯ ') + 餘[m.end():]
    總們 = {_值(m['箱數']) for m in 訂們} | {_值(x) for x in re.findall(f'\\b(?:[Aa]ll|[Nn]one of the) ({_數}) {_箱}', 餘)}
    if len(總們) != 1:
        return None
    總 = 總們.pop()
    帳 = {(誰, 果): [] for 誰 in ('全', '其餘', '幾') for 果 in ('算', '沒', '出')}
    for m in 份們:
        帳['幾', '算'].append(_值(m['k']))
    for 段 in re.split('[.;]\\s*|,? (?:and|but|while|after|because|so|although|though|except that|except for|except) |, ', re.sub(f'\\b((?:all|every one)(?: of (?:the|them))?(?: {_箱})?) (?:but|except(?: for)?) (?={_數})', '\\1 ⊖ ', 餘, flags=re.I)):
        r = _小句(段, 物, 總) if 段.strip(' ⋯') else None
        if r is False:
            return None
        if r:
            誰, k, 果 = r
            if 誰 == '幾' and k == 總:
                誰 = '全'
            elif 誰 == '除':
                帳['幾', '沒' if 果 == '算' else '算'].append(k)
                誰 = '其餘'
            帳[誰, 果].append(k)
    少, 到, 出 = (sum(帳['幾', '沒']), sum(帳['幾', '算']), sum(帳['幾', '出']))
    全算 = bool(帳['全', '算'] or 帳['其餘', '算'])
    有 = not 訂們 or re.search('\\b(?:has|had|have|owns|are|were|packed|filled)\\b', 訂們[0][0], re.I)
    if 有 and 少 and _又拿來空的(身):
        if len(帳['幾', '沒']) > 1 or 全算:
            return None
        少, 全算 = (0, True)
    if 有 and (到 and (not 份們) or 出 or 帳['全', '出']):
        return None
    if 帳['全', '沒']:
        if 少 or 到 or 出:
            return None
        箱 = 0
    elif 帳['其餘', '沒']:
        if not 到 or 少 or 出:
            return None
        箱 = 到
    elif 到 and (not 帳['其餘', '算']):
        箱 = 到
        if 到 + 少 > 總 or (少 and 到 + 少 != 總):
            return None
    elif 出:
        箱 = 出 - 少
        if not (全算 or 少):
            return None
    elif 全算 or 少:
        箱 = 總 - 少
    else:
        return None
    if not 0 <= 箱 <= 總:
        return None
    return 共用線._成({}, F(箱 * 每), '到貨', f'{總} 箱裡算數的 {箱} 箱 × 每箱 {每} {物}')
