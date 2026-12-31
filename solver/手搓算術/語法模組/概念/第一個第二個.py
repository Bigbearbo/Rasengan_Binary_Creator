# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_後 = re.compile('(?:(?<=^)|(?<=[.!?] ))(?P<後>A second|Another|A different) (?P<物>[a-z]+(?: [a-z]+)?) (?=[a-z])')

def _在做出(後面: str) -> bool:
    import 文法部件
    import 詞形
    m = re.match(' ([a-z]+)\\b', 後面)
    return bool(m) and 文法部件.動型(詞形.動詞原形(m[1]) or m[1])[0] == '做出'

def _問那兩個(題: str, 物: str) -> str:
    import 詞形
    身, 隔, 問 = 題.rpartition('. ')
    多 = 詞形.多(物) if hasattr(詞形, '多') else 物 + 's'
    新 = re.sub(f'(?i)\\b(do|did|will|can|have) (?:both(?: of the)?|the two|the 2) {多}\\b', '\\1 they', 問)
    if 新 == 問 or not 新.endswith('?'):
        return 題
    if not re.search('(?i)\\b(?:in all|in total|altogether|together|combined|total|each|per)\\b', 新):
        新 = 新[:-1] + ' in all?'
    return 身 + 隔 + 新

def 照題(題: str) -> str:
    if not 題.isascii() or not (們 := list(_後.finditer(題))):
        return 題
    後 = 們[0]
    for 物 in dict.fromkeys((後['物'], 後['物'].split()[0])):
        前 = [m for m in re.finditer(f'(?:(?<=^)|(?<=[.!?] ))(?:A|An|One|The first) {物}(?= )', 題) if m.start() < 後.start()]
        if len(前) != 1:
            continue
        if len(re.findall('(?i)\\bfirst\\b', 題)) > 1 and 'first' not in 前[0][0] or re.search(f'(?i)\\b(?:the|this|that|each|every|per) {物}\\b', 題) or len(re.findall(f'(?i)\\b(?:another|a second|a different) {物}\\b', 題)) != 1:
            return 題
        頭, 尾 = 前[0].span()
        if not _在做出(題[尾:]) or not _在做出(題[後.start('物') + len(物):]) or re.search('(?i)\\bother\\b', 題):
            return 題
        起, 迄 = 後.span('後')
        return _問那兩個(f'{題[:頭]}The first {物}{題[尾:起]}The second{題[迄:]}', 物)
    return 題
