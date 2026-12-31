# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 詞形
from 基本.查 import 字式
_主 = '(?:[A-Z][a-z]+(?: [A-Z]\\b)?|(?:[Tt]he|[Hh]is|[Hh]er|[Aa]n?) (?:[a-z]+ )??[a-z]+)'
_段 = f"(?:{字式('一段時間')})"
_每段 = f"(?:an?|per|{字式('每一個')}) (?P<段>{_段})"
_數 = '\\$?\\d+(?:\\.\\d+)?'
_物 = '[a-z]+(?: (?!more|less|fewer|than|an?\\b|per|each|every)[a-z]+)?'
_本來 = re.compile(f'^(?P<主>{_主}) (?P<動>[a-z]+) (?P<幾>{_數})(?: (?P<物>{_物}))? {_每段}\\.$')
_多 = '(?P<多>more|less|fewer|extra)'
_比們 = [re.compile(f'^(?P<主>That is|This is|It is|{_主})(?: (?P<動>[a-z]+))? {中} than (?P<誰>{_主})(?: (?:does|did|earns?|makes?|is|do))?{尾}\\.$') for 中, 尾 in ((f'(?P<幾>{_數})(?: (?P<物>{_物}))? {_多} {_每段}', ''), (f'(?P<幾>{_數})(?: (?P<物>{_物}))? {_每段} {_多}', ''), (f'(?P<幾>{_數}) {_多} (?P<物>{_物}) {_每段}', ''), (f'(?P<幾>{_數}) {_多} (?P<物>{_物})', f' {_每段}'), (f'(?P<幾>{_數})(?: (?P<物>{_物}))? {_多}', f' {_每段}'))]
_倍 = '(?P<倍>twice|half|(?P<倍數>\\d+|three|four|five) times) as (?:much|many|fast)'
_倍們 = [re.compile(f'^(?P<主>{_主}) (?P<動>[a-z]+) {_倍}(?: (?P<物>{_物}))?{中} as (?P<誰>{_主})(?: (?:does|did|do))?{尾}\\.$') for 中, 尾 in ((f' {_每段}', ''), ('', f' {_每段}'))]

def _人(w: str) -> str:
    return re.sub('^(?:the|an?|his|her) ', '', w.lower())

def _寫(v: F, 錢: bool) -> str:
    if v.denominator == 1:
        return str(v)
    return f'{float(v):.2f}'.rstrip('0') if 錢 and (v * 100).denominator == 1 else ''

def _拆(句們: list) -> list:
    出 = []
    for s in 句們:
        m = re.match('^(?P<前>.+?),? (?:and|while|but) (?P<後>.+)$', s)
        後 = m and m['後'][0].upper() + m['後'][1:]
        出 += [m['前'] + '.', 後] if m and (_哪種比(後) or _本來.match(後)) and _本來.match(m['前'][0].upper() + m['前'][1:] + '.') else [s]
    return 出

def _哪種比(s: str):
    return next((m for 式 in (*_比們, *_倍們) if (m := 式.match(s))), None)

def 換(描述們: list, 問: str) -> tuple:
    if not any((_哪種比(s) or re.search(' (?:than|as) [A-Zth]', s) for s in 描述們)):
        return _做的快慢(描述們, 問)
    句們 = _拆(描述們)
    比 = [(i, m) for i, s in enumerate(句們) if (m := _哪種比(s))]
    if len(比) != 1:
        return (描述們, 問)
    i, m = 比[0]
    欄 = m.groupdict()
    本 = [(k, b) for k, s in enumerate(句們) if k != i and (b := _本來.match(s)) and (b['段'] == m['段'])]
    指前 = m['主'] in ('That is', 'This is', 'It is')
    if 指前 and (not (本 and 本[-1][0] == i - 1)):
        return (描述們, 問)
    乙 = 本[-1][1]['主'] if 指前 else m['主']
    甲本 = [b for _, b in 本 if _人(b['主']) == _人(m['誰'])]
    乙本 = [b for _, b in 本 if _人(b['主']) == _人(乙)]
    if len(甲本) + len(乙本) != 1 or _人(乙) == _人(m['誰']):
        return (描述們, 問)
    b, 倒 = ((甲本 or 乙本)[0], not 甲本)
    錢 = b['幾'].startswith('$') or (b['物'] or '').startswith('dollar')
    物 = 欄.get('物') or ''
    if 物 and 物 not in ('money', 'as') and (not (錢 and 物.startswith('dollar'))) and (詞形.單(物.split()[-1]) != 詞形.單((b['物'] or '').split()[-1] if b['物'] else '')):
        return (描述們, 問)
    原 = F(b['幾'].lstrip('$'))
    if 欄.get('倍'):
        k = {'twice': F(2), 'half': F(1, 2)}.get(m['倍']) or F({'three': 3, 'four': 4, 'five': 5}.get(m['倍數'], m['倍數']))
        v = 原 / k if 倒 else 原 * k
    else:
        差 = F(m['幾'].lstrip('$')) * (1 if m['多'] in ('more', 'extra') else -1)
        v = 原 - 差 if 倒 else 原 + 差
    if v <= 0 or not (寫 := _寫(v, 錢)):
        return (描述們, 問)
    誰 = m['誰'] if 倒 else 乙
    新 = f"{誰[0].upper()}{誰[1:]} {b['動']} {('$' if b['幾'].startswith('$') else '')}{寫}{(' ' + b['物'] if b['物'] else '')} {('an' if m['段'] == 'hour' else 'a')} {m['段']}."
    return _做的快慢([*句們[:i], 新, *句們[i + 1:]], 問)
_裝得快 = re.compile(f'\\b(fills?|filled)(?= {_數} [a-z]+(?: [a-z]+)? (?:an?|per|each|every) {_段}\\b)')

def _做的快慢(描述們: list, 問: str) -> tuple:
    新 = [_裝得快.sub(lambda m: {'fill': 'make', 'fills': 'makes', 'filled': 'made'}[m[1]], s) for s in 描述們]
    if 新 == 描述們 or any((re.search('\\bfill(?:s|ed)?\\b', s) for s in 新)) or (not re.search('^How many .*\\bfill(?:ed)?\\b', 問)):
        return (描述們, 問)
    return (新, re.sub('\\b(?:(are|were|be) )?fill(?:ed)?\\b', lambda m: f'{m[1]} made' if m[1] else 'make', 問))
