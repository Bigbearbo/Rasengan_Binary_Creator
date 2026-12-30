# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction
_均 = '(?:average|mean)'
_數 = '(?P<錢>\\$?)(?P<均>\\d+(?:\\.\\d+)?)'
_量 = '(?:weight|height|age|price|cost|length|score|number)'
_誰 = '(?P<誰>[^.,]+(?:, [^.,]+)*?,? and [^.,]+?)'
_式 = ((re.compile(f'^The {_均} (?:of the )?(?P<量>{_量}) of {_誰} (?P<是>is|was) {_數}(?P<單>(?: [a-z]+)?)\\.$'), 'The total {量} of {誰} {是} {數}{單}.'), (re.compile(f'^The {_均} (?:number|amount) of (?P<物>[a-z]+(?: (?!that\\b)[a-z]+)?) (?:that )?{_誰} (?P<做>[a-z]+) (?:is|was) {_數}\\.$'), '{誰} {做} {數} {物} in all.'), (re.compile(f'^{_誰} (?P<做>[a-z]+) an {_均} of {_數}(?P<單>(?: [a-z]+){{0,2}}?)(?: each)?\\.$'), '{誰} {做} {數}{單} in all.'), (re.compile(f'^{_誰} (?P<做>[a-z]+) {_數}(?P<單>(?: [a-z]+){{0,2}}?)(?: each)? on average\\.$'), '{誰} {做} {數}{單} in all.'), (re.compile(f'^On average, {_誰} (?P<做>[a-z]+) {_數}(?P<單>(?: [a-z]+){{0,2}}?)(?: each)?\\.$'), '{誰} {做} {數}{單} in all.'), (re.compile(f"^The {_均} of (?P<甲>[A-Z][a-z]+)'s (?P<物>[a-z]+) and (?P<乙>[A-Z][a-z]+)'s (?:(?P=物) )?(?:is|was) {_數}\\.$"), '{甲} and {乙} have {數} {物} in all.'))

def _有幾個(句: str, 誰: str, 量: str) -> int:
    import 接基本行
    import 螺旋語 as 語
    段 = re.split(',? and |, ', 誰)
    if all((re.fullmatch('[A-Z][a-z]+', w) for w in 段)) and 量 != 'number':
        return len(段)
    起 = 句.index(誰)
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞')}
    數過 = {n['跟'] for n in 語.取欄(行, '數') if n['值'] != '1' and n['值'] != 'number'}
    們 = [w for w in 詞.values() if 起 <= int(w['位']) < 起 + len(誰)]
    幾 = len(段)
    if len(們) != 幾 or any((w['號'] in 數過 for w in 們)):
        return 0
    要 = '多' if 量 == 'number' else '單'
    import 一共讀者
    return 幾 if all((w['單複'] == 要 or (要 == '單' and w['原字'][:1].isupper()) or (要 == '多' and 一共讀者.是多個(w)) for w in 們)) else 0

def _一句(句: str) -> str:
    for 式, 寫 in _式:
        if not (m := 式.match(句)):
            continue
        格 = {k: v or '' for k, v in m.groupdict().items()}
        誰 = 格.get('誰') or ''
        幾 = 2 if 格.get('甲') else _有幾個(句, 誰, 格.get('量', ''))
        if 幾 < 2:
            continue
        總 = Fraction(格['均']) * 幾
        if 總.denominator != 1:
            return 句
        return 寫.format(**{**格, '數': f"{格['錢']}{總}"}) if 格.get('量') != 'number' else f'There are {總} {誰} in all.'
    return 句

def 照題(題: str) -> str:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not re.search(f'(?i)\\b{_均}\\b', 題):
        return 題
    *身, 問 = 題文正規.切句(題)
    if not 身 or re.search(f'(?i)\\b(?:{_均}|per|each|every)\\b', 問):
        return 題
    新 = [_一句(句) for 句 in 身]
    return ' '.join([*新, 問]) if 新 != 身 else 題
照題.說得出 = lambda 題, 句: '平均 × 幾個＝一共' if _一句(句) != 句 else ''
