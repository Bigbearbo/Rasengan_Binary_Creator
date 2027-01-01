# -*- coding: utf-8 -*-
import re
import 詞形
import 題文正規
_自己搬 = re.compile('^(?P<誰>[A-Z][a-z]+) (?:has|had) (?P<有>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?) in (?:his|her) (?P<甲>[a-z]+(?: [a-z]+)?)(?:\\. (?P<再>He|She|[A-Z][a-z]+)|,? and(?: then)?|, then) (?P<動>[a-z]+) (?P<搬>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)?[- ]dollars?)(?P<從>(?: out)?(?: of| from) (?:his|her|the) (?P<丙>[a-z]+(?: [a-z]+)?)| out| from (?:it|there))??(?:,? and (?:then )?(?P<動二>[a-z]+) (?:it|them|that|the money|the cash))? (?:in|into|inside|to) (?:his|her) (?P<乙>[a-z]+(?: [a-z]+)?)\\.$')
_拿走 = re.compile('^(?P<誰>[A-Z][a-z]+) (?:has|had) (?P<有>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?) in (?P<他>his|her) (?P<甲>[a-z]+(?: [a-z]+)?)\\. (?P<人>He|She|(?:His|Her) [a-z]+|[A-Z][a-z]+) (?:takes?|took|removes?|removed) (?P<搬>\\$ ?\\d+(?:\\.\\d+)?|\\d+(?:\\.\\d+)? dollars?) (?:out of|from) (?:his|her|the) (?P<丙>[a-z]+(?: [a-z]+)?) and (?P<後>.+)\\.$')

def _別人拿走(前們: list, 問: str) -> str:
    if not (m := _拿走.match(' '.join(前們))) or m['甲'] != m['丙'] or re.search('\\d', m['後']) or (not re.match(f"(?i)^how (?:much money|many dollars) (?:does {m['誰']} have|(?:is|are) (?:left |still )?in (?:his|her|{m['誰']}'s) {re.escape(m['甲'])})(?: left| now)*\\?$", 問)):
        return ''
    自己 = m['人'] in ('He', 'She', m['誰'])
    if not (re.match('(?i)(?:gives?|gave|hands?|handed|sends?|sent|lends?|lent) (?:it|them|that|the money) to\\b', m['後']) if 自己 else re.match('(?i)(?:puts?|placed?|keeps?|kept|spends?|spent|uses?|used)\\b', m['後']) and (not re.search(f"(?i)\\b(?:in|into) {('his' if m['他'] == 'his' else '(?!x)x')} ", m['後']))):
        return ''
    有, 搬 = (re.sub('[^0-9.]', '', m[k]) for k in ('有', '搬'))
    return f"{m['誰']} has {有} dollars. {m['誰']} spends {搬} dollars. How many dollars does {m['誰']} have now?"

def _換個地方放(前們: list, 問: str) -> str:
    if not (m := _自己搬.match(' '.join(前們))) or (m['再'] and m['再'] not in ('He', 'She', m['誰'])) or (m['丙'] and m['丙'] != m['甲']) or (m['甲'] == m['乙']):
        return ''
    import 文法部件
    if '人' in 文法部件.型別(m['乙'].split()[-1]) or 詞形.動詞原形(m['動二'] or m['動']) not in ('put', 'place', 'move', 'transfer', 'deposit', 'slip', 'drop', 'tuck', 'add', 'set', 'store'):
        return ''
    有, 搬 = (re.sub('[^0-9.]', '', m[k]) for k in ('有', '搬'))
    誰 = m['誰']
    if re.search('(?i)\\b(?:in total|altogether|in all|total|both|combined)\\b', 問) and (not re.search('\\d', 問)):
        return f'{誰} has {有} dollars. How many dollars does {誰} have?'
    if re.search(f"(?i)^how (?:much|many)\\b.*\\b{re.escape(m['甲'])}\\b", 問) and (not re.search(f"(?i)\\b(?:{re.escape(m['乙'])}|before|first|originally|take|took|move|moved|put)\\b", 問)):
        return f'{誰} has {有} dollars. {誰} spends {搬} dollars. How many dollars does {誰} have now?'
    return ''

def 換個地方放(題: str) -> str:
    *前們, 問 = 題文正規.切句(題) or ['']
    return 1 <= len(前們) <= 2 and (_換個地方放(前們, 問) or _別人拿走(前們, 問)) or 題
