# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 數
import 詞形
from 常識 import un, 兩半
from .哪一批 import _帶, _幾, _每, _物, _裝
from .那幾個拿走 import _不見了
_有盒 = re.compile(f'\\b(?P<幾>{_幾}) (?P<盒>[a-z]+) {_帶} (?P<裝>{_幾}) (?P<物>{_物})(?= (?:each|in|on|inside)\\b|[.,]|$)')
_每盒 = re.compile(f'{_每} (?P<盒>[a-z]+) {_裝} (?P<裝>{_幾}) (?P<物>{_物})\\.')
_哪幾盒 = '(?P<幾>[A-Za-z]+|\\d+)(?: of (?:the|his|her|their|its|these|those))?(?: (?:whole|entire|full))? (?P<盒>[a-z]+)(?: of (?P<裡>[a-z]+))?'
_盒怎麼了 = re.compile(f'^{_哪幾盒} (?P<謂>[a-z][^,\\d]*)\\.$')
_誰弄的 = re.compile(f'^(?:[A-Z][a-z]+|(?:The|A|An|His|Her) [a-z]+)(?: accidentally)? (?P<動>[a-z]+)(?: and (?P<動二>[a-z]+))? {_哪幾盒}(?P<謂>[^\\d]*)\\.$')
_反 = re.compile("(?i)\\b(?:not|no|none|nothing|never|without|but|almost|nearly|if|empty)\\b|n't")

def _值(w: str) -> int:
    v = 數.取值(w.lower())
    return int(v) if v is not None and v.denominator == 1 and (v > 0) else int(w.lower() in ('a', 'an', 'another'))

def _壞的樣子(w: str) -> str:
    for x in (w, 兩半.變成().get(詞形.動詞原形(w) or w, '')):
        if x and 'good' in 兩半.另一半(x):
            return x
    return ''

def _沒了(話: str) -> tuple:
    if _反.search(話):
        return (False, '')
    字們 = re.findall('[a-z]+', 話)
    壞 = next((x for w in 字們 if (x := _壞的樣子(w))), '')
    掉 = re.search('\\b(?:falls?|fell|fallen|drops?|dropped|rolls?|rolled|slips?|slipped|blows?|blew|blown|washe[sd])(?: [a-z]+)? (?:off|out|overboard|onto|into|on|over|down)\\b', 話)
    return (bool(壞 or 掉 or re.search(f'\\b(?:{_不見了})\\b', 話)), 壞)

def _哪件(句: str, 盒: str, 物: str) -> tuple:
    m = _盒怎麼了.match(句)
    if m and 詞形.單(m['盒']) == 盒 and (not m['裡'] or 詞形.單(m['裡']) == 詞形.單(物.split()[-1])):
        沒, 壞 = _沒了(m['謂'])
        return (_值(m['幾']), 壞, m['謂']) if 沒 and _值(m['幾']) else ()
    m = _誰弄的.match(句)
    if m and 詞形.單(m['盒']) == 盒 and (not m['裡'] or 詞形.單(m['裡']) == 詞形.單(物.split()[-1])) and (not _反.search(m['謂'])):
        動們 = [w for w in (m['動'], m['動二']) if w]
        壞 = next((x for w in [*動們, *re.findall('[a-z]+', m['謂'])] if (x := _壞的樣子(w))), '')
        return (_值(m['幾']), 壞, 句) if _值(m['幾']) and (壞 or any((詞形.動詞原形(w) == 'drop' for w in 動們))) else ()
    return ()

def _問什麼(問: str, 盒: str, 物: str, 壞: str, 話: str, 身: str) -> str:
    字們 = re.findall('[a-z]+', 問[len('How many'):]) if re.match('How many [a-z ]+\\?$', 問) else []
    位 = next((i for i, w in enumerate(字們[:3]) if 詞形.單(w) in (盒, 詞形.單(物.split()[-1]))), None)
    if 位 is None:
        return ''
    哪 = '盒' if 詞形.單(字們[位]) == 盒 else '物'
    前, 後 = (字們[:位], 字們[位 + 1:])
    後話 = ' ' + ' '.join(後)
    if any((w not in 物.split() and (not (w in 兩半.另一半('broken') or un.正面(w) or _壞的樣子(w))) for w in 前)):
        return ''
    地 = [x for x in re.findall(' (?:on|in|inside|at) (?:the|his|her|their) ([a-z]+)(?: ([a-z]+))?', 後話) if not any((w and (詞形.單(w) == 盒 or re.search(f'\\b{w}\\b', f'{話} {身}')) for w in x))]
    if 地:
        return ''
    全 = [*前, *後]
    好 = any((壞 and w in 兩半.另一半(壞) or (un.正面(w) and _壞的樣子(un.正面(w))) for w in 全))
    if 'not' in 後 or 好 or (re.search('\\b(?:left|remains?|remaining|remained|still)\\b', 後話) and (not any((_壞的樣子(w) for w in 全)))):
        return '剩' + 哪
    if any((_壞的樣子(w) for w in 全)) or _沒了(後話)[0]:
        return '沒' + 哪
    return ''
_在旁邊 = re.compile(f'^{_哪幾盒} (?:is|are|was|were) (?:near|by|beside|behind|under|along|next to|close to|in front of) (?:the|a|an|his|her|their) (?P<處>[a-z]+(?: [a-z]+)?)\\.$')

def _只說在哪邊(描述們: list, 問: str, i: int, m, 盒: str) -> list:
    總 = _值(m.groupdict().get('幾') or '') or next((v for s in 描述們[:i] for x in re.finditer(f'\\b({_幾}) ([a-z]+)', s) if 詞形.單(x[2]) == 盒 and (v := _值(x[1]))), 0)
    旁 = [k for k, s in enumerate(描述們) if k > i and (x := _在旁邊.match(s)) and (詞形.單(x['盒']) == 盒) and (0 < _值(x['幾']) <= 總) and (not {*x['處'].split()} & {*re.findall('[a-z]+', 問)})]
    if len(旁) != 1 or len(描述們) != 旁[0] + 1 or re.search('\\b(?:not|other|rest|left|remain\\w*|away)\\b', 問):
        return 描述們
    return 描述們[:-1]

def 換(描述們: list, 問: str) -> tuple:
    原來 = (描述們, 問)
    有 = [(i, m) for i, s in enumerate(描述們) for 式 in (_有盒, _每盒) if (m := 式.search(s)) and _值(m['裝'])]
    if len(有) != 1:
        return 原來
    i, m = 有[0]
    盒, 物 = (詞形.單(m['盒']), m['物'])
    件們 = [(k, 件) for k, s in enumerate(描述們) if k > i and (件 := _哪件(s, 盒, 物))]
    if len(件們) != 1:
        return (_只說在哪邊(描述們, 問, i, m, 盒), 問) if not 件們 else 原來
    k, (幾, 壞, 話) = 件們[0]
    if any((re.search(f'\\b(?:{盒}|{詞形.單(物.split()[-1])})', s) for s in 描述們[k + 1:])) or not (要 := _問什麼(問, 盒, 物, 壞, 話, ' '.join(描述們[:k]))):
        return 原來
    import 詞形通用
    盒們 = 盒 if 幾 == 1 else 詞形通用.生(盒, 'n', '複')
    if 要 == '沒盒':
        return ([f'There are {幾} {盒們}.'] if 幾 > 1 else [f'There is 1 {盒}.'], f"How many {詞形通用.生(盒, 'n', '複')} are there?")
    if 要 == '沒物':
        return ([f"There {('is' if 幾 == 1 else 'are')} {幾} {盒們}.", f"Each {盒} has {m['裝']} {物}."], f'How many {物} are there in all?')
    新 = f"{幾} {盒們} {('is' if 幾 == 1 else 'are')} removed."
    return ([*描述們[:k], 新, *描述們[k + 1:]], f"How many {(物 if 要 == '剩物' else 詞形通用.生(盒, 'n', '複'))} are left?")

def 只看那幾盒(題: str) -> bool:
    import 題文正規
    *身, 問 = 題文正規.切句(題) or ['']
    return 換(身, 問)[0] != 身 and 換(身, 問)[0][0] != 身[0]
