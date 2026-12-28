# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 基本.查 import 字式
_日 = '(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day'
_時段 = f"(?:{字式('一天裡的時段')}|{_日}|midnight|lunch ?time|dinner ?time|bedtime|the end of the {字式('一段時間')}|the start of the {字式('一段時間')}|the beginning of the {字式('一段時間')})"
_時 = f"(?:(?:on|by|in|at|before|until) (?:the |that |this )?(?:next |following |same )?{_時段}(?: {_時段})?|(?:this|that|last|the next|yesterday|tomorrow) (?:{_時段}|{字式('一段時間')})|yesterday|today|tonight|later(?: that {_時段})?|(?:at|by) the end|in the end|at first|now|then|afterwards?|after that)"
_數 = '(?P<錢>\\$)?(?P<n>\\d[\\d,]*(?:\\.\\d+)?)'
_有 = '(?:has|had|have)'

def _拿掉時候(句: str) -> str:
    句 = re.sub(f'(?i)^{_時},? ', '', 句.strip().rstrip('.,'))
    句 = re.sub(f'(?i),? {_時}(?=$|,| {_時})', '', 句)
    return re.sub(f'(?i),? {_時}$', '', 句)

def _同(甲: str, 乙: str) -> bool:
    return 乙.lower() == 甲.lower() or bool(re.fullmatch(字式('做事的代名詞'), 乙, re.I))

def 照題(題: str) -> str:
    句 = re.split('(?<=[A-Za-z\\d][.?!]) (?=[A-Z])', re.sub('\\s+', ' ', 題.strip()))
    if len(句) == 2:
        句 = [*re.split(',? (?:and|but) (?=(?:only |just )?\\$?\\d|(?:[a-z]+ )?(?:only |just )?had\\b|by\\b)', 句[0], maxsplit=1), 句[1]]
    if len(句) != 3 or not re.search(f'(?i)\\b{_時}\\b', ' '.join(句[:2])) or re.search('\\d', 句[2]) or re.search(f'(?i)\\b{_時}\\b', 句[2]):
        return 題
    甲, 乙 = map(_拿掉時候, 句[:2])
    先 = re.fullmatch(f'(?i:there (?:is|are|was|were)|(?P<誰>(?:the )?[a-z]+) {_有}) {_數}(?: (?P<物>[a-z]+(?: [a-z]+)?))?(?P<地> (?:in|on|at) (?:the|his|her|a) [a-z]+)?', 甲, re.I)
    後 = re.fullmatch(f'(?:(?i:there (?:is|are|was|were))|(?P<誰>(?i:the )?[A-Za-z]+) (?:only |just )?{_有}|) ?(?:only |just )?{_數}(?: (?P<物>(?!left|were|are|remain)[a-z]+(?: (?!left|were|are|remain)[a-z]+)?))?(?: (?:were |are |was )?(?P<剩>left|remaining|remained))?(?: (?:in|on|at) (?:the|his|her|a|it) ?[a-z]*)?', 乙)
    if not 先 or not 後 or bool(先['錢']) != bool(後['錢']) or (後['誰'] and (not (先['誰'] and _同(先['誰'], 後['誰'])))):
        return 題
    物 = 'dollars' if 先['錢'] else 先['物']
    if not 物 or (後['物'] and 後['物'] not in (物, 物.split()[-1])):
        return 題
    問 = re.fullmatch(f'(?i:how (?:many|much))(?: (?P<物>[a-z]+(?: [a-z]+)?))? (?:(?P<助>did|has|have) (?P<誰>(?:the )?[A-Za-z]+) (?P<動>(?!{_有}\\b)[a-z]+(?: (?:away|up|out))?)|(?P<被>were|was|got) (?P<過>[a-z]+(?: (?:away|up|out))?))\\?', 句[2])
    if not 問 or (問['物'] and 問['物'] not in (物, 物.split()[-1], 'money')) or (問['誰'] and (not (先['誰'] and _同(先['誰'], 問['誰'])))) or (問['物'] == 'money' and 'dollar' not in 物):
        return 題
    if 問['過'] in ('left', 'there', 'remaining'):
        return 題
    少 = float(後['n'].replace(',', '')) < float(先['n'].replace(',', ''))
    if 後['剩'] and (not 少):
        return 題
    有 = lambda n, 尾: f"{先['誰'][0].upper()}{先['誰'][1:]} {('has' if 尾 == ' now' else 'had')} {n} {物}{尾}." if 先['誰'] else f"There were {n} {物}{尾}{先['地'] or ''}."
    尾問 = f"did {(先['誰'] if 先['誰'][0].isupper() and ' ' not in 先['誰'] else 先['誰'].lower())} {問['動']}" if 問['誰'] else f"were {問['過']}"
    if 問['助'] and 問['助'] != 'did':
        return 題
    return f"{有(先['n'], '')} {有(後['n'], ' left' if 少 else ' now')} How many {物} {尾問}?"
_每段 = f"(?:{字式('每一個')}|an?|per) {字式('一段時間')}"

def 現在的放前面(題: str) -> str:
    import 題文正規
    句 = 題文正規.切句(題)
    if len(句) != 3 or not re.search(f"(?i)\\b(?:in|after) \\S+ {字式('一段時間')}s?\\b", 句[2]):
        return 題
    率 = re.fullmatch(f'(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<身>[a-z]+ .*\\d.* {_每段})\\.', 句[0])
    有 = re.fullmatch(f'(?P<誰>[A-Z][a-z]+|The [a-z]+) (?P<身>{_有} \\$?\\d[^,]*?),? (?:right )?now\\.', 句[1])
    if not 率 or not 有 or (not _同(率['誰'], 有['誰'])) or (len(re.findall('\\d+', 句[1])) != 1):
        return 題
    return f"{率['誰']} {有['身']}. {率['誰']} {率['身']}. {句[2]}"
