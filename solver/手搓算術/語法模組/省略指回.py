# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from pathlib import Path
_表檔 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '省略指回.jsonl'
_率檔 = Path(__file__).resolve().parent / '英文階梯' / '概念表_分' / '省略指回_命中率.json'
_快: dict | None = None

def 載() -> dict:
    global _快
    if _快 is None:
        _快 = {'代名': {}, '物指': set(), '句型': {}, '不規則複數': set(), '生成動詞': set()}
        for l in open(_表檔, encoding='utf-8'):
            l = l.strip()
            if not l:
                continue
            d = json.loads(l)
            if d['表'] == '代名':
                _快['代名'][d['詞']] = d
            elif d['表'] == '物指':
                _快['物指'].add(d['詞'])
            elif d['表'] == '不規則複數':
                _快['不規則複數'] |= set(d['詞們'])
            elif d['表'] == '省略生成動詞':
                _快['生成動詞'] |= set(d['詞們'])
            elif d['表'] == '指回句型':
                _快['句型'][d['名']] = d
    return _快

def _幹(w: str) -> str:
    import 每句出事實 as M
    return M._幹(w.lower())

def 候選表(句們: list[str], q: str) -> list[dict]:
    from 句子成分 import 是人名
    表 = []
    for i, s in enumerate(句們):
        m主 = re.match('^([A-Z][a-z]+)\\b', s)
        主 = m主.group(1) if m主 and 是人名(m主.group(1), q) else None
        if 主 is None and re.match('^(?:(?:Then|Later|Next|Finally),? )?(?:He|She|he|she)\\b', s):
            前主 = {d['帳主'] for d in 表} | _前文人名(句們[:i], q)
            前主.discard(None)
            if len(前主) == 1:
                主 = 前主.pop()
        for m in re.finditer('\\b\\d+(?:\\.\\d+)? (?:(?P<a>[a-z]+) )?(?P<x>[a-z]+)\\b', s):
            x = m['x']
            if not (x.endswith('s') or x in 載()['不規則複數']):
                if m['a'] and (m['a'].endswith('s') or m['a'] in 載()['不規則複數']):
                    x = m['a']
                else:
                    continue
            表.append({'句': i, '帳主': 主, '物': _幹(x), '詞': x})
    return 表

def _性別(p: str):
    try:
        import 吸附
        return 吸附._性別(p.lower())
    except Exception:
        return None

def _前文人名(句們: list[str], q: str) -> set:
    from 句子成分 import 是人名
    return {w for s in 句們 for w in re.findall('\\b[A-Z][a-z]+\\b', s) if w not in ('Then', 'Later', 'Next', 'Finally', 'After', 'He', 'She', 'They', 'It', 'How', 'What') and 是人名(w, q)}

def 填(q: str) -> tuple[str, list[dict]]:
    import 題文正規
    句們 = 題文正規.切句(q)
    if len(句們) < 2:
        return (q, [])
    註們, 新句們 = ([], list(句們))
    for i, s in enumerate(句們[:-1]):
        前 = 候選表(句們[:i], q)
        m = re.search('\\b(?P<n>\\d+/\\d+|\\d+(?:\\.\\d+)?) of (?:them\\b|(?P<代>his|her|their) (?P<名>[a-z]+)\\b)', s)
        if not m:
            continue
        型 = 'of them→物種' if not m['代'] else 'of 所有格 X→帳主'
        物們 = {d['物'] for d in 前} if not m['代'] else {d['物'] for d in 前 if d['物'] == _幹(m['名'])}
        if len(物們) != 1:
            註們.append({'句型': 型, '句': i, '詞': m.group(0), '填': None, '判': '猜' if 物們 else '無候選'})
            continue
        X = 物們.pop()
        主們 = {d['帳主'] for d in 前 if d['物'] == X}
        if len(主們) != 1 or None in 主們:
            註們.append({'句型': 型, '句': i, '詞': m.group(0), '填': None, '判': '猜'})
            continue
        P = 主們.pop()
        代 = 載()['代名'].get((m['代'] or '').lower())
        if m['代'] and (m['代'].lower() == 'their' or (代 and _性別(P) not in (代.get('性'), None))):
            continue
        主0 = re.match('^([A-Z][a-z]+)\\b', s)
        if m['代'] and 主0 and (主0.group(1) not in ('His', 'Her', 'Their', 'The')) and (_性別(主0.group(1)) in (代.get('性') if 代 else None, None)):
            continue
        前段 = s[:m.start()]
        if not m['代'] and '/' not in m['n'] and 前 and ({d['帳主'] for d in 前} == {P}) and (_前文人名(句們[:i], q) == {P}) and re.match(f'^(?:(?:Then|Later|Next|Finally|After that),? )?(?:{re.escape(P)}|[Hh]e|[Ss]he) (?:[a-z]+ ){{1,2}}$', 前段) and (not re.match('^(?:\\S+ ){0,2}(?:is|are|was|were|has|have|had)\\b', 前段.split(' ', 1)[-1])):
            詞 = next((d['詞'] for d in reversed(前) if d['物'] == X))
            新句們[i] = s[:m.start()] + f"{m['n']} {詞}" + s[m.end():]
            自 = max((d['句'] for d in 前 if d['物'] == X and d['帳主'] == P))
            註們.append({'句型': 'of them→物種（主詞＝帳主）', '句': i, '詞': m.group(0), '填': 詞, '自句': 自, '帳主': P, '判': '確定'})
            continue
        if not re.search('[A-Za-z]', 前段) or re.search(f'(?i)\\b(?:he|she|they|it|we|i|{re.escape(P)})\\b', 前段):
            continue
        詞 = next((d['詞'] for d in reversed(前) if d['物'] == X))
        新句們[i] = s[:m.start()] + f"{m['n']} of {P}'s {詞}" + s[m.end():]
        自 = max((d['句'] for d in 前 if d['物'] == X and d['帳主'] == P))
        註們.append({'句型': 型, '句': i, '詞': m.group(0), '填': f"{P}'s {詞}", '自句': 自, '帳主': P, '判': '確定'})
    if 新句們 == 句們:
        return (q, 註們)
    return (' '.join(新句們), 註們)
