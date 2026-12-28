# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 詞形
from 讀者寫行 import 一句
_錢 = 'dollars?|cents?'
_找回 = f'(?:\\$ ?)?(?:x|[\\d.,]*\\d) (?:(?:{_錢}) )?(?:back )?(?:(?:in|of|as) )?(?:his |her |their )?change'
_代人 = {'he', 'she', 'they', 'it', 'him', 'her', 'them', 'his', 'their'}

def _鈔() -> str:
    import 問句讀法
    return '|'.join(map(re.escape, 問句讀法.載()['持鈔']['鈔詞']))

def _收錢人() -> str:
    from 思考迴圈_價目 import _收錢人 as 式
    return 式

def _張() -> str:
    return f'(?:(?:a|an|one) )?(?:\\$ ?[\\d.,]*\\d|[\\w.,-]+(?:[ -](?:{_錢}))?)(?: (?:{_鈔()}))?'

def _付(句: str):
    張, 收 = (_張(), _收錢人())
    物 = '(?:it|them|these|those|everything|(?:the |his |her |their )?(?:purchase|order|items?|goods|groceries))'
    付 = f'(?:pays?|paid) (?:for {物} )?(?:with|using) {張}(?: for {物})?'
    現 = f'(?:pays?|paid) {張} (?:in )?cash'
    交 = f'(?:tenders?|tendered|(?:hands?|handed) over) {張}'
    遞 = f'(?:hands?|handed|gives?|gave|pass(?:es|ed)?|pays?|paid|offers?|offered) (?:{收} (?:with )?{張}|{張} to {收})'
    return re.search(f'\\b(?:{付}|{現}|{交}|{遞})(?:,? (?:in total|altogether|at the (?:register|counter|store|shop|checkout|desk|till)))?\\.$', 句)

def _找(句: str):
    動 = '(?:(?:should|will|must) )?(?:gets?(?: back)?|got(?: back)?|receives?(?: back)?|received(?: back)?|(?:be|is|was) (?:given|handed|returned)|is owed|left with|leaves with|has|have|had)'
    return re.search(f'\\b{動} {_找回}(?: back| in dollars| from {_收錢人()}| altogether| in total)*\\.$', 句) if 'change' in 句 else None

def _收錢找(句: str):
    if 'change' not in 句:
        return None
    收 = f'(?i:{_收錢人()})'
    給 = '(?:gives?|gave|hands?|handed|returns?|returned)'
    return re.match(f'^(?:(?:Then|Finally|Later),? )?{收} {給} (?P<人>[A-Z][a-z]+|him|her|them) (?:back )?{_找回}(?: back| in dollars| altogether| in total)*\\.$', 句) or re.match(f'^(?:(?:Then|Finally|Later),? )?{收} {給} (?:back )?{_找回}(?: back| in dollars| altogether| in total)* to (?P<人>[A-Z][a-z]+|him|her|them)\\.$', 句)

def _零錢主(句: str):
    if 'change' not in 句:
        return None
    return re.match(f"^(?:(?:Then|Finally|Later),? )?(?:(?P<主>[A-Z][a-z]+)'s |(?P<代>[Hh]is|[Hh]er|[Tt]heir) |[Tt]he )change (?:is|was) (?:\\$ ?)?(?:x|[\\d.,]*\\d)(?: (?:{_錢}))?(?: in dollars)?\\.$", 句)

def _誰(筆, 字: str, 位: int):
    return 筆.空('人', 位, 字) if 字.lower() in _代人 else 筆.名(位, 位 + len(字))

def _主(句: str, 迄: int):
    m = re.fullmatch('(?:(?:Then|Finally|Later),? )?(?:[Tt]he |An? )?(?P<人>[A-Za-z]+(?: [A-Z][a-z]+)?) ', 句[:迄])
    return (m['人'], m.start('人')) if m else None

def 讀(句: str) -> list:
    筆 = 一句(句, '找錢讀者')
    數 = [d for d in 筆.數 if d.值 is not None and d.字.lower() not in ('a', 'an', 'one')]
    if len(數) != 1:
        return []
    付, 找 = (_付(句), _找(句))
    收找 = None if 付 or 找 else _收錢找(句)
    零主 = None if 付 or 找 or 收找 else _零錢主(句)
    段 = 付 or 找 or 收找 or 零主 or ('change' in 句 and re.match(f'{_找回} (?:is|was|are) (?:due|given|returned)(?: back| in dollars)*\\.$', 句))
    if 收找:
        主 = (收找['人'], 收找.start('人'))
    elif 零主:
        主 = (零主['主'], 零主.start('主')) if 零主['主'] else (零主['代'], 零主.start('代')) if 零主['代'] else None
    else:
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
    from 補省略 import 段
    m = _付(句) or _找(句)
    if m:
        前 = re.fullmatch('(?P<冠>(?:The |An? )?)(?P<人>[A-Za-z]+(?: [A-Z][a-z]+)?) .+?(?P<接>,? (?:and|then|and then) )', 句[:m.start()])
        if 前:
            尾 = 段([(('The ' if 前['冠'] else '') + 前['人'] + ' ', None), (句[m.start():], m.start())])
            return [(段([(句[:前.start('接')], 0), ('.', None)]), []), (尾, [('人', 前['人'], 前.start('人'))])]
    if (k := re.search(', (?P<進>paying|handing|tendering|giving|offering) (?P<後>.+\\.)$', 句)):
        前 = re.fullmatch('(?P<冠>(?:The |An? )?)(?P<人>[A-Za-z]+(?: [A-Z][a-z]+)?) .+', 句[:k.start()])
        if 前 and (r := 詞形.查動詞(k['進'])):
            三 = (詞形.動詞變化(r['原形']) or {}).get('三')
            if 三 and _付(f"{前['人']} {三} {k['後']}"):
                尾 = 段([(('The ' if 前['冠'] else '') + 前['人'] + f' {三} ', None), (k['後'], k.start('後'))])
                return [(段([(句[:k.start()], 0), ('.', None)]), []), (尾, [('人', 前['人'], 前.start('人'))])]
    return []
讀.__name__ = '找錢讀者'
