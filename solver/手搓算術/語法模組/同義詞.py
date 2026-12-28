# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_檔 = json.loads((Path(__file__).resolve().parent / '同義詞.json').read_text(encoding='utf-8'))
_數 = '(?:\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?)'
_形 = f"(?:[Ss]olid )?(?:(?:{_檔['形容']}) (?![a-z]+(?:s|ed)\\b|is\\b|has\\b)[a-z]+|(?:{_檔['圖形']}|{_檔['圖形'].title()})(?: [A-Z])?)\\b"
_名列 = '(?!(?:Together|Altogether|Combined|Currently|Today|Now|Overall|Initially|Originally|Meanwhile|First|Next|Then|Finally|Here|There), )[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+'
_編 = lambda s: re.compile(s.replace('{名列}', _名列).replace('{數}', _數).replace('{量}', _數 + ' [a-z]+').replace('{形}', _形))
_表 = [(_編(x['式']), x['換'], re.compile(x['題要'], re.I | re.S) if x.get('題要') else None, re.compile(x['題不要'], re.I) if x.get('題不要') else None, x.get('代名對')) for x in _檔['表']]

def _填(換: str, m) -> str:
    import 詞形
    換 = re.sub('\\{小(\\d)\\}', lambda k: m[int(k[1])][:1].lower() + m[int(k[1])][1:], 換)
    換 = re.sub('\\{列(\\d)\\}', lambda k: re.sub(',? and |, ', ' and ', m[int(k[1])]), 換)
    換 = re.sub('\\{單(\\d)\\\\(\\d)\\}', lambda k: 詞形.幹(m[int(k[1])] + m[int(k[2])]) or m[int(k[1])], 換)
    return re.sub('\\\\(\\d)', lambda k: m[int(k[1])] or '', 換)

def _代名對(m, 對) -> bool:
    if not 對:
        return True
    import 每句出事實
    要 = 'm' if m[對[1]] == 'his' else 'f'
    別 = [w for w in re.findall('\\b[A-Z][a-z]+\\b', m[0]) if w != m[對[0]]]
    return 每句出事實._人性別(m[對[0]]) == 要 and all((每句出事實._人性別(w) not in (要, None, '') for w in 別))
_個數 = re.compile('\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?')
_單位句 = re.compile(f'\\b(?:(?P<冠>[Aa]n?|[Tt]he) )?(?P<形>{_形})(?P<中>(?: [a-z]+){{1,6}}?) (?P<量>{_數} (?P<次>square|cubic) [a-z]+)(?: of (?:space|land|ground|area|floor|volume))?\\.$')
_單位倒 = re.compile(f'^The (?:space|volume|area|ground|land|floor)(?: space)? (?:occupied|covered|taken up|enclosed|filled) by (?P<冠>an?|the) (?P<形>{_形}) (?:is|equals|totals|measures) (?P<量>{_數} (?P<次>square|cubic) [a-z]+)\\.$')
_不看, _合計字 = (re.compile(_檔['單位句不看'], re.I), re.compile(_檔['合計字'], re.I))
_時 = re.compile('\\b(?:in|after|ago|will|was|were|when|years? from|last|next)\\b', re.I)
_比 = re.compile('\\bratio(?: of)? (\\d+(?: ?: ?\\d+| to \\d+)+)')

def 字義句(s: str) -> str:
    if s.endswith('?'):
        return s
    數們 = _個數.findall(s)
    if len(數們) == 1 and re.search('\\b(?:square|cubic) [a-z]', s) and (not re.search('\\b(?:has|have|had) an? (?:[a-z]+ )?(?:area|volume) of\\b', s)):
        m = _單位倒.match(s) or _單位句.search(s)
        if m and re.search('(?i)\\b(?:of|in|on|around|than|by) $', s[:m.start()]):
            return s
        if m and (not (m.start() == 0 and '中' not in m.groupdict())) and (_不看.search(m['中']) is None) and (not re.search('\\d', s[:m.start()])) or (m and '中' not in m.groupdict()):
            稱 = 'volume' if m['次'] == 'cubic' else 'area'
            冠 = m['冠'] or ''
            頭 = s[:m.start()]
            return f"{頭}{((冠[:1].upper() + 冠[1:] if not 頭 else 冠) + ' ' if 冠 else '')}{m['形']} has a{('n' if 稱 == 'area' else '')} {稱} of {m['量']}."
    名 = re.search(_名列, s)
    if 名 and len(數們) == 1 and re.search('\\bages?\\b|\\byears old\\b', s) and _合計字.search(s) and (not _時.search(s)) and (not re.search('\\b(?:product|difference|average|twice|half|times|older|younger)\\b', s)) and (not (',' not in 名[0] and re.search('\\b(?:today|now|currently|current|present)\\b', s))):
        return f"The sum of the ages of {re.sub(',? and |, ', ' and ', 名[0])} is {數們[0]}."
    比 = _比.search(s)
    錢 = re.findall('\\$\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)? dollars', s)
    if 名 and 比 and (not re.search('\\bdivided? (?:between|among)\\b', s)) and (len(錢) == 1) and (len(數們) == 1 + len(re.findall('\\d+', 比[1]))):
        return f"Divide {錢[0]} between {名[0]} in the ratio {re.sub(' to | ?: ?', ':', 比[1])}."
    return s

def 換(題: str) -> str:
    題 = ''.join((x if i % 2 else 字義句(x) for i, x in enumerate(re.split('((?<=[.!?])\\s+)', 題))))
    for 式, 成, 要, 不要, 對 in _表:
        if 要 and (not 要.search(題)) or (不要 and 不要.search(題)):
            continue
        題 = 式.sub(lambda m, 成=成, 對=對: _填(成, m) if _代名對(m, 對) else m[0], 題)
    return 題
