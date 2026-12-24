# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from 讀者寫行 import 一句
_錢 = 'dollars?|cents?'
_找回 = f'(?:\\$ ?)?(?:x|[\\d.,]*\\d) (?:(?:{_錢}) )?(?:back )?(?:(?:in|of|as) )?(?:his |her |their )?change'

def _鈔() -> str:
    import 問句讀法
    return '|'.join(map(re.escape, 問句讀法.載()['持鈔']['鈔詞']))

def _收錢人() -> str:
    from 思考迴圈_價目 import _收錢人 as 式
    return 式

def _付(句: str):
    張 = f'(?:(?:a|an|one) )?(?:\\$ ?[\\d.,]*\\d|[\\w.,-]+(?:[ -](?:{_錢}))?)(?: (?:{_鈔()}))?'
    付 = f'(?:pays?|paid) (?:for (?:it|them|these|those|everything) )?(?:with|using) {張}(?: for (?:it|them|everything))?'
    遞 = f'(?:hands?|handed|gives?|gave|pass(?:es|ed)?|pays?|paid) {_收錢人()} (?:with )?{張}'
    return re.search(f'\\b(?:{付}|{遞})(?:,? (?:in total|altogether|at the (?:register|counter|store|shop)))?\\.$', 句)

def _找(句: str):
    動 = '(?:(?:should|will|must) )?(?:gets?(?: back)?|got(?: back)?|receives?|received|(?:be|is|was) given|is owed|left with|leaves with|has|have|had)'
    return re.search(f'\\b{動} {_找回}(?: back| in dollars| from {_收錢人()}| altogether| in total)*\\.$', 句) if 'change' in 句 else None

def _誰(筆, 字: str, 位: int):
    return 筆.空('人', 位, 字) if 字.lower() in ('he', 'she', 'they', 'it') else 筆.名(位, 位 + len(字))

def _主(句: str, 迄: int):
    m = re.fullmatch('(?:(?:Then|Finally|Later),? )?(?:[Tt]he |An? )?(?P<人>[A-Za-z]+(?: [A-Z][a-z]+)?) ', 句[:迄])
    return (m['人'], m.start('人')) if m else None

def 讀(句: str) -> list:
    筆 = 一句(句, '找錢讀者')
    數 = [d for d in 筆.數 if d.值 is not None and d.字.lower() not in ('a', 'an', 'one')]
    if len(數) != 1:
        return []
    付, 找 = (_付(句), _找(句))
    段 = 付 or 找 or ('change' in 句 and re.match(f'{_找回} (?:is|was|are) (?:due|given|returned)(?: back| in dollars)*\\.$', 句))
    主 = _主(句, 段.start()) if 段 else None
    if not 段 or (not 主 and 段.start()):
        return []
    元 = re.search(f'\\$|\\b(?:{_錢})\\b', 段[0])
    if 付 and (not 元):
        return []
    人 = _誰(筆, *主) if 主 else 筆.空('人')
    錢 = 筆.名(段.start() + 元.start(), 段.start() + 元.end()) if 元 else 筆.空('東西')
    筆.寫('找錢', 人, 錢, *((數[0], 筆.空('數')) if 付 else (筆.空('數'), 數[0])), 角色='付' if 付 else '找')
    for w in re.finditer('[A-Za-z]+', 段[0]):
        筆.用到('付' if 付 else '找', 段.start() + w.start(), 段.start() + w.end())
    return 筆.行們

def 切(句: str) -> list:
    m = _付(句) or _找(句)
    前 = re.fullmatch('(?P<冠>(?:The |An? )?)(?P<人>[A-Za-z]+(?: [A-Z][a-z]+)?) .+?(?P<接>,? (?:and|then|and then) )', 句[:m.start()]) if m else None
    if not 前:
        return []
    from 補省略 import 段
    尾 = 段([(('The ' if 前['冠'] else '') + 前['人'] + ' ', None), (句[m.start():], m.start())])
    return [(段([(句[:前.start('接')], 0), ('.', None)]), []), (尾, [('人', 前['人'], 前.start('人'))])]
讀.__name__ = '找錢讀者'
