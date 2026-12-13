# -*- coding: utf-8 -*-
import re
import 英文拆接
import 規則語言
from 分層.詞形 import 詞組單數
_詞 = '(?!(?:and|or|not|never|only|every|no)\\b)[a-z][a-z-]*'
_名 = f'{_詞}(?: {_詞}){{0,3}}?'

def 事件屬性(q):
    片 = re.fullmatch('([^.!?]+)\\. ([^.!?]+)\\. ([^.!?]+)\\?', q.strip())
    if not 片:
        return None
    事, 屬, 問 = (s.strip().lower() for s in 片.groups())
    動 = 規則語言.編譯('組成·子集·處理批')
    整 = re.fullmatch(f'(?:a|an|the) (?P<主>{_名}) (?P<動>{動})(?P<態>s|ed) (?P<總>[0-9]+) (?P<物>{_名})', 事)
    if not 整:
        return None
    態 = 規則語言.編譯('時刻·抵達·已發生')
    餘 = 規則語言.編譯('組成·子集·補集')
    連 = 規則語言.編譯('運算·並列')
    時 = 規則語言.編譯('時點·日期分組')
    分 = re.fullmatch(f'(?P<部分>[0-9]+) {態} (?P<甲>{時}),? {連} {餘} {態} (?P<乙>{時})', 英文拆接.數字詞(屬))
    if not 分 or not 0 < int(分['部分']) < int(整['總']):
        return None
    天 = 規則語言.值('時點·日期分組', '相對日')
    標 = 規則語言.值('時點·日期分組', '分組名稱')
    a, b = (分['甲'], 分['乙'])
    if a not in 天 or b not in 天 or 天[a] == 天[b] or (a not in 標) or (b not in 標):
        return None
    助 = 'did' if 整['態'] == 'ed' else 'does'
    q總 = re.fullmatch(f"how many (?P<物>{_名}) {助} the {re.escape(整['主'])} {整['動']} (?:in all|in total|altogether)", 問)
    q補 = re.fullmatch(f"how many of the {整['動']}ed (?P<物>{_名}) {態} {re.escape(b)}", 問)
    選 = q總 or q補
    if not 選 or 詞組單數(選['物']) != 詞組單數(整['物']):
        return None
    改句 = f"{分['部分']} of those {整['物']} are {標[a]}, and the rest are {標[b]}."
    改問 = 片[3] + '?' if q總 else f"How many of the {整['動']}ed {整['物']} are {標[b]}?"
    return (f'{片[1]}. {改句} {改問}', f'同批到貨時點分組（{a}／{b}）→ 已知部分與其餘')
