# -*- coding: utf-8 -*-
import re
_數 = '(?<![\\d./$])\\d+(?:\\.\\d+)?'
_完 = '(?=(?:,? and\\b|,|\\.(?!\\d)|\\?|;|$))'
_線 = '(?:side length|length|width|height|base|bases|side|sides|radius|diameter|perimeter|edges?|edge length|legs?|hypotenuse|diagonals?)'
_冪 = {'area': 'square ', 'volume': 'cubic '}
_式 = [(re.compile(f'(?i)\\b(?:is|are|was|measures?|measuring) {_數}(?: (?:by|x) {_數}){{1,2}}{_完}'), ''), (re.compile(f'(?i)\\b{_線}(?: of (?:a|an|the|each|one|its) [a-z]+(?: [a-z]+)?)? (?:of|is|are|was|measures?|equals) {_數}(?:(?:, {_數})*,? and {_數})?{_完}'), ''), (re.compile(f'(?i)\\b(?:is|are|was) {_數}(?= (?:more|less|longer|shorter|wider|taller|higher|greater) than (?:its|the|twice|half|three) )'), ''), (re.compile(f'(?i)\\barea(?: of (?:a|an|the|each|one|its) [a-z]+(?: [a-z]+)?)? (?:of|is|was|equals) {_數}{_完}'), 'square '), (re.compile(f'(?i)\\bvolume(?: of (?:a|an|the|each|one|its) [a-z]+(?: [a-z]+)?)? (?:of|is|was|equals) {_數}{_完}'), 'cubic ')]
_蓋 = re.compile(f'(?i)\\b(?:covers|takes up|occupies) {_數}{_完}')
_問大小 = re.compile(f'(?i)\\b(?:area|volume|{_線}|long|wide|tall|high)\\b')

def _有單位(題: str) -> bool:
    from 尺寸句 import _單位
    return any((_單位(w.lower()) for w in re.findall('[A-Za-z]+', 題) if w.lower() not in ('in', 'yard', 'yards', 'unit', 'units'))) or bool(re.search('(?i)\\d[\'\\"″′]|\\bunits?\\b', 題))

def 補(題: str) -> str:
    import 題文正規
    問 = (題文正規.切句(題) or [''])[-1]
    if not _問大小.search(問) or _有單位(題):
        return 題
    出 = 題
    for 式, 冪 in _式:
        出 = 式.sub(lambda m: re.sub(f'{_數}(?! ?units)', lambda n: f'{n[0]} {冪}units', m[0]), 出)
    if 出 != 題 and 'square units' in 出:
        出 = _蓋.sub(lambda m: f'{m[0]} square units', 出)
    return 出
