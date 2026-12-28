# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
_真的 = '(?:actually|really|truly|in fact|in reality|in truth|instead)'
_去真 = re.compile(f',? ?\\b{_真的}\\b,?', re.I)
_時候 = '(?:at|before|when|in|on|originally|initially|(?:(?:he|she|it|they|[A-Z][a-z]+) (?:had|started|began|was|were|did)\\b(?! left)))'
_問比 = re.compile(f'^How (?:many|much) (?P<向>more|fewer|less)\\b.*?(?:\\bthan|\\bcompared (?:to|with)) (?P<跟>.+)\\?$', re.I)
_問變 = re.compile('^By how (?:many|much)\\b.*?\\b(?P<向>increased?|decreased?|grow|grew|go up|go down|rise|fall|drop|shrink|change)\\b[^?]*\\?$', re.I)

@lru_cache(1)
def _想() -> frozenset:
    import 載入
    登 = json.loads(載入.檔('基本/登記.json').read_text(encoding='utf-8'))
    return frozenset({*登['只是想的動作'], *登['只是覺得的動詞'], *json.loads(載入.檔('移轉字.json').read_text(encoding='utf-8'))['不一定是真的'], 'estimate'})

def _原(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w.lower()) or w.lower()

def _想的(s: str) -> bool:
    return any((_原(w) in _想() for w in re.findall('[a-z]+', s)))

def _數物(s: str):
    import 比例的說法 as 舊
    m = re.findall('(\\$?)(\\d+(?:\\.\\d+)?)((?: [a-z]+){0,4})', s)
    if len(m) != 1:
        return None
    錢, n, 後 = m[0]
    return (n, 'dollars' if 錢 else next((w for w in 後.split() if 舊._單(w) != w and w not in ('his', 'was', 'is', 'has', 'does')), ''))

def _人(s: str) -> str:
    import 句子成分
    m = re.match("^(?:Coach |Mr\\. |Mrs\\. |Ms\\. |Aunt |Uncle )?([A-Z][a-z]+)\\b(?!')", s)
    return m[1] if m and 句子成分.是人名(m[1]) else ''

def _現在(句們: list, 誰: str, 物: str, 問一題):
    for 問 in ([f'How many {物} does {誰} have now?'] if 誰 else []) + [f'How many {物} are there now?']:
        果 = 問一題(' '.join([*句們, 問]))
        if 果['判'] == '答':
            return F(str(果['答']))
    return None

def _比(現, 原, 物: str, 向: str) -> str:
    多 = 向.lower() in ('more', 'increase', 'increased', 'grow', 'grew', 'go up', 'rise')
    if 現 is None or 現 == 原 or (向 not in ('change', '差') and (現 > 原) != 多):
        return ''
    大, 小 = (max(現, 原), min(現, 原))
    return f'Ann has {float(大):g} {物}. Ben has {float(小):g} {物}. How many more {物} does Ann have than Ben?'

def _先有(句: str, n: str, 物: str) -> tuple:
    誰 = _人(句)
    return (誰, f'{誰} had {n} {物}.' if 誰 else f'There were {n} {物}.')

def _跟原來比(句們: list, 問一題) -> str:
    import 文法部件
    問 = 句們[-1]
    if (m := _問比.match(問)):
        if not re.match(_時候, m['跟'], re.I) or _想的(m['跟']) or (not re.search('\\b(?:now|end|afterwards?|compared)\\b', 問)):
            return ''
    elif not (m := _問變.match(問)):
        return ''
    if len(句們) < 3 and ' and ' not in 句們[0] and (len(句們) < 2) or not (起 := _數物(句們[0])) or (not 起[1]) or _想的(句們[0]):
        return ''
    動 = [_原(w) for w in re.findall('[a-z]+', 句們[0].split(起[0])[0])]
    if any((文法部件.動型(w)[0] in 文法部件._失的 for w in 動 if w not in ('have', 'be', 'keep', 'hold', 'store'))):
        return ''
    誰, 首 = _先有(句們[0], *起)
    return _比(_現在([首, *句們[1:-1]], 誰, 起[1], 問一題), F(起[0]), 起[1], m['向'])

def _其實(句們: list) -> list:
    import 詞形
    首 = 句們[0]
    if (m := re.match('^(.*?\\d.*?), (?:but|yet) (.*\\d.*)$', 首)):
        首, 句們 = (m[1] + '.', [m[1] + '.', m[2][:1].upper() + m[2][1:], *句們[1:]])
    前 = 首.split(next(iter(re.findall('\\d+', 首)), '\x00'))[0]
    if len(句們) < 3 or not _想的(前) or (not (以 := _數物(首))) or (not (誰 := (_人(首) or (re.match('^(He|She|They)\\b', 首) or [''])[0]))):
        return []
    後 = [y[:1].upper() + y[1:] for x in 句們[1:-1] for y in re.split('(?<=[a-z\\d]), (?:so|though|and then|and) (?:also )?(?=(?:he|she|they|it)\\b[^,]*\\d)', re.sub(' inside(?=[,.])', '', x.rstrip('.')))]
    後 = [x + '.' for x in 後]
    真 = ' '.join(後)
    if not re.search(f'\\b(?:{_真的}|only|counted|saw|checked)\\b', 真, re.I) and m is None:
        return []
    if re.search('\\b(?:more|fewer|less) than\\b|\\bthan (?:planned|expected)\\b|\\b(?:fewer|less)\\b|\\bas many\\b', 後[0]):
        return []
    s = _去真.sub('', 後[0]).strip()
    s = re.sub('\\b(?:only|just) (?=\\d|[a-z]+ed\\b|had\\b|read\\b)', '', s)
    s = re.sub('^(?:When|Once) [^,]*, ', '', s).strip()
    s = re.sub('^(?:[Hh]e|[Ss]he|[Tt]hey) (?:counted(?: carefully)?|saw|found)(?: and saw)?(?: that)? (?=there )', '', s)
    if re.match('^(?:he|she|they)\\b', s, re.I):
        s = 誰 + s[s.index(' '):]
    elif 詞形.動詞原形(s.split()[0].lower()) and (not s[:1].isdigit()) and (s.split()[0].lower() not in ('there', 'it', 'the')) and (not _人(s)):
        s = f'{誰} {s[:1].lower()}{s[1:]}'
    s = s[:1].upper() + s[1:]
    return [以[0], 以[1], 誰, s, *(_去真.sub('', x).strip() for x in 後[1:])]

def _以為(句們: list, 問一題=None) -> str:
    問 = 句們[-1]
    if re.search('\\b(?:need|short|goal)\\b', 問) or not (拆 := _其實(句們)):
        return ''
    以, 物, 誰, *真 = 拆
    淨問 = re.sub('  +', ' ', _去真.sub('', 問))
    if not 問一題 and _想的(問):
        return ''
    if (m := _問比.match(問)) and _想的(m['跟']) or (re.search('\\bdifference between\\b', 問) and _想的(問)):
        if 誰 not in ('He', 'She', 'They') and (有 := re.match('^There (?:were|was) (\\d+) ', 真[0])):
            真 = [f'{誰} had {有[1]} {物}.', *真[1:]]
        return _比(_現在(真, 誰 if 誰 not in ('He', 'She', 'They') else '', 物, 問一題), F(以), 物, m['向'].lower() if m else '差') if 物 else ''
    return '' if _想的(淨問) else ' '.join([*真, 淨問])

def _句們(題: str) -> list:
    import 題文正規
    from 比例的說法 import _寫成數字
    if not re.search('\\b(?:than|compared|[Bb]y how|but|actually|really|truly|instead|fact|reality|truth|counted|only)\\b', 題):
        return []
    句們 = [_寫成數字(x.strip()) for x in 題文正規.切句(題) if x.strip()]
    return 句們 if 2 <= len(句們) <= 6 and 句們[-1].endswith('?') else []

def 照題(題: str) -> str:
    句們 = _句們(題)
    for i in range(len(句們) - 1):
        if (新 := _以為(句們[i:])):
            return ' '.join([*句們[:i], 新])
    return 題

def 先比(題: str, 問一題) -> str:
    if not (句們 := _句們(題)) or not (_問比.match(句們[-1]) or _問變.match(句們[-1]) or 'difference between' in 句們[-1]):
        return ''
    return (_以為(句們, 問一題) if _想的(句們[-1]) else '') or _跟原來比(句們, 問一題)

def _打算說得出(題: str, 句: str) -> str:
    import 題文正規
    *_, 問 = 題文正規.切句(題) or ['']
    return '打算的沒做成' if re.search('(?i)\\b(?:hoped|planned|wanted|meant|intended|expected|hoping|planning)\\b.*\\bbut\\b', 句) and (not re.search('(?i)\\b(?:than|plan\\w*|hop\\w+|want\\w*|expect\\w*|mean\\w*|goal|short)\\b', 問)) else ''
照題.說得出 = _打算說得出
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
