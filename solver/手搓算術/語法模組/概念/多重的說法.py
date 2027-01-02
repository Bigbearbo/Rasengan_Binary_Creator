# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 拆兩句
import 每塊加起來
import 詞形
import 詞形通用
from 基本.查 import 字式
from .重 import 字 as 重的字
_重名 = '|'.join((w for w in 重的字('名') if w.isascii()))
_滿 = '|'.join(重的字('裝滿的'))
_空 = '|'.join(重的字('空的'))
_每 = 字式('每一個')
_一個字 = re.compile('\\bone\\b', re.I)
_賣的 = 'comes?|is packed|is sold'
_寫滿 = 'filled'
_寫每 = 'Each '
_數單 = '(?P<數>\\d[\\d.,/]*) (?P<單>[a-z]+)'
_滿的重 = re.compile(f'^(?P<前>The|An?) (?:{_滿}) (?P<後>[a-z]+ weighs? \\d.*)$')
_收在袋裡 = re.compile(f'^(?P<前>.+ in an? )(?P<箱>[a-z]+) weighing {_數單} when (?P<空>{_空})(?:[.;]?|; the (?P<後>contents .+))$')
_裡面各重 = re.compile(f'^The contents weigh {_數單} (?:{_每}) for (?P<幾>\\d+|[a-z]+) (?P<物>[a-z]+s)\\.$')
_空的時候 = re.compile(f"^(?:An?|The) (?P<箱>[a-z]+(?: [a-z]+)?) (?P<動>weighs|weighed) {_數單} when (?:it is |it's )?(?P<空>{_空}|{_滿})\\.$")
_一個重 = re.compile(f'^(?:(?:One|A single) (?=[a-z])|An? (?=[a-z]+ of ))(?P<物>[a-z]+(?: of [a-z]+)?) (?:weighs|has a (?:{_重名}) of) {_數單}\\.$')
_重量是 = re.compile(f'^The (?:{_重名}) of (?:one|an?|{_每}) (?P<物>[a-z]+(?: of [a-z]+)?) is {_數單}\\.$')
_有重量 = re.compile(f'^(?:{_每}) (?P<物>[a-z]+(?: of [a-z]+)?) has an? (?:{_重名}) of {_數單}\\.$', re.I)
_幾個各重 = re.compile(f'^(?P<幾>(?i:\\d+|[a-z]+)) (?P<物>[a-z]+s) (?:(?P<每>{_每}) )?(?:have|had) an? (?:{_重名}) of {_數單}(?: (?P<每二>{_每}))?\\.$')
_一共重 = re.compile(f"^(?P<幾>(?i:\\d+|[a-z]+)) (?P<物>[a-z]+s(?: of [a-z]+)?) (?:have|had) an? (?:{'|'.join(重的字('合'))}) (?:{_重名}) of {_數單}\\.$")
_不一樣重 = re.compile(f'^(?P<前>(?:\\d+|[A-Z][a-z]+) [a-z]+s) (?:with|of) (?P<異>different (?:(?:{_重名})|size)(?:e?s)?)(?P<後> weigh .*\\d.*)$')
_一袋袋來 = re.compile(f'^(?:[A-Z][a-z]+) (?:{_賣的}) in (?P<箱>[a-z]+s) (?:weighing|that weigh) {_數單}(?: (?:{_每}))?\\.$')
_載了各重 = re.compile(f'^(?P<車>(?:An?|The) [a-z]+) (?:is|was) (?:{_滿}) with (?P<幾>\\d+) (?P<物>[a-z]+s) of {_數單} (?:{_每})\\.$')
_幾公斤的 = re.compile('^(?P<冠>An?) (?P<數>\\d[\\d.]*)-(?P<單>[a-z]+) (?P<物>[a-z]+) is (?:on|in|placed|put|sitting)\\b[^\\d]*\\.$')
_有幾個每個 = re.compile(f'^(?P<前>[A-Z][^,.]* (?:\\d+|[a-z]+) (?P<物>[a-z]+s)),? (?:and )?(?:{_每})(?: of (?:them|these|those|which))? (?:weighs|weighing) {_數單}\\.$')

def 拆(句: str) -> list:
    if not 句.isascii() or 句.rstrip().endswith('?'):
        return []
    塊 = lambda m, 名: (m.start(名), m.end(名))
    if (m := _空的時候.match(句)):
        return 拆兩句.寫(句, ['an ' if m['空'][0] in 'aeiou' else 'a ', 塊(m, '空') if m['空'] in _空.split('|') else _寫滿, ' ', 塊(m, '箱'), ' ', 塊(m, '動'), ' ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
    if (m := _滿的重.match(句)) and (not 句.startswith(f"{m['前']} {_寫滿}")):
        return 拆兩句.寫(句, [塊(m, '前'), f' {_寫滿} ', 塊(m, '後')])
    if (m := _收在袋裡.match(句)):
        return 拆兩句.寫(句, ['an ' if m['空'][0] in 'aeiou' else 'a ', 塊(m, '空'), ' ', 塊(m, '箱'), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'], *([['The ', 塊(m, '後')]] if m['後'] else []))
    if (m := _裡面各重.match(句)):
        return 拆兩句.寫(句, ['It contains ', 塊(m, '幾'), ' ', 塊(m, '物'), '.'], [_寫每, 詞形.單(m['物']), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
    if (m := _有幾個每個.match(句)):
        return 拆兩句.寫(句, [塊(m, '前'), '.'], [_寫每, 詞形.單(m['物']), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
    if (m := _幾公斤的.match(句)) and 每塊加起來.是重量(m['單']):
        return 拆兩句.寫(句, [塊(m, '冠'), ' ', 塊(m, '物'), ' weighs ', 塊(m, '數'), ' ', 詞形通用.生(m['單'], 'n', '複'), '.'])
    if (m := _載了各重.match(句)) and 每塊加起來.是重量(m['單']):
        return 拆兩句.寫(句, [塊(m, '車'), ' carries ', 塊(m, '幾'), ' ', 塊(m, '物'), '.'], [_寫每, 詞形.單(m['物']), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
    if (m := _幾個各重.match(句)) and (m['每'] or m['每二']) and 每塊加起來.是重量(m['單']):
        return 拆兩句.寫(句, ['There are ', 塊(m, '幾'), ' ', 塊(m, '物'), '.'], [_寫每, 詞形.單(m['物']), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
    if (m := _一共重.match(句)):
        return 拆兩句.寫(句, [塊(m, '幾'), ' ', 塊(m, '物'), ' weigh ', 塊(m, '數'), ' ', 塊(m, '單'), ' in total.'])
    if (m := _不一樣重.match(句)):
        return 拆兩句.寫(句, [塊(m, '前'), 塊(m, '後')], ['The ', (m.end('前') - len(m['前'].split()[-1]), m.end('前')), ' have ', 塊(m, '異')])
    if (m := _一袋袋來.match(句)):
        return 拆兩句.寫(句, [_寫每, 詞形.單(m['箱']), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
    if (m := (_一個重.match(句) or _重量是.match(句) or _有重量.match(句))):
        (段, _), = 拆兩句.寫(句, [_寫每, 塊(m, '物'), ' weighs ', 塊(m, '數'), ' ', 塊(m, '單'), '.'])
        一 = _一個字.search(句, 0, m.start('物'))
        return [(段, [('每一個', '1', 一.start())] if 一 else [])]
    return []
