# -*- coding: utf-8 -*-
import re
import 題文正規
_快: dict = {}

def _表() -> dict:
    return 題文正規.載().get('並列集合') or {}

def _式(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) or '(?!)'
_數 = '\\d+(?:\\.\\d+)?'
_名 = '(?!and\\b)[a-z][a-z-]*'

def 段們(句: str) -> list:
    if 句 in _快:
        return _快[句]
    out = []
    停 = set(_表().get('非名詞') or [])
    for m in re.finditer(f'\\b{_數} (?:{_名} )?{_名}(?:, {_數} (?:{_名} )?{_名})*,? and {_數} (?:{_名} )?{_名}\\b', 句):
        項 = re.findall(f'({_數}) ((?:{_名} )?{_名})', m.group(0))
        if any((w.split()[-1] in 停 for _, w in 項)):
            continue
        out.append({'種': '數物', '成員': [w for _, w in 項], '數': [n for n, _ in 項], '起': m.start(), '訖': m.end()})
    m = re.match(f'^How many ((?:{_名} )?{_名}(?:, (?:{_名} )?{_名})*,? and (?:{_名} )?{_名}) (?=do|does|did|are|were|will|can)', 句)
    if m and (not re.match('(?:more|fewer|less)\\b', m.group(1))):
        項 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m.group(1)) if x.strip()]
        if len(項[-1].split()) == 2 and all((len(x.split()) == 1 for x in 項[:-1])):
            頭 = 項[-1].split()[1]
            項 = [f'{x} {頭}' for x in 項[:-1]] + 項[-1:]
        if len(項) >= 2 and (not any((x.split()[-1] in 停 for x in 項))):
            out.append({'種': '物', '成員': 項, '起': m.start(1), '訖': m.end(1)})
    for m in re.finditer('\\b[A-Z][a-z]+(?:, [A-Z][a-z]+)*,? and [A-Z][a-z]+\\b', 句):
        項 = re.findall('[A-Z][a-z]+', m.group(0))
        if 項[0] in set(_表().get('非人首字') or []):
            continue
        out.append({'種': '人', '成員': 項, '起': m.start(), '訖': m.end()})
    _快[句] = out
    return out

def 合計(句: str) -> bool:
    return bool(re.search('(?i)\\b(?:' + _式(_表().get('合計詞') or []) + ')\\b', 句))

def 共頭(問句: str) -> bool:
    集 = 物集合(問句) or []
    return len(集) >= 2 and all((len(x.split()) == 2 for x in 集)) and (len({x.split()[1] for x in 集}) == 1)

def 標記(q: str) -> None:
    for s in 題文正規.切句(q):
        段們(s.strip())

def 物集合(問句: str) -> list | None:
    for d in 段們(問句.strip()):
        if d['種'] == '物':
            return d['成員']
    return None
