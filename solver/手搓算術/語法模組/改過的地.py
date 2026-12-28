# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from functools import lru_cache
import 尺寸句 as 法
import 拔問
import 載入
_說 = {'長': 'length', '寬': 'width', '周長': 'perimeter', '面積': 'area', '邊': 'side'}
_小 = {'when', 'if', 'after', 'by', 'both', 'leaving', 'making', 'giving', 'becomes', 'became', 'now', 'new', 'original', 'old', 'originally', 'before', 'larger', 'smaller', 'bigger', 'resulting', 'then', 'same', 'stays', 'without', 'changing', 'remains'}

@lru_cache(None)
def _向() -> dict:
    d = json.loads(載入.檔('漲跌讀者.json').read_text(encoding='utf-8'))
    return {**{w: 'more' for w in [*d['漲'], 'extend', 'lengthen', 'widen']}, **{w: 'less' for w in [*d['跌'], 'shorten', 'narrow']}}

def 照題(句們: list) -> list:
    import 詞形
    from 一塊地的幾格 import _字, _形, _長度, _哪格, _問哪格
    if (m := re.fullmatch('(?i)(?:if|when|after|suppose) (.+?), ((?:what|how) .+)', 句們[-1])):
        句們 = [*(原句們 := 句們)[:-1], m[1][0].upper() + m[1][1:] + '.', m[2][0].upper() + m[2][1:]]
        return 換 if (換 := 照題(句們)) != 句們 else 原句們
    文 = re.sub('(?<=\\d)-(?=[a-z])', ' ', ' '.join(句們))
    if len(句們) < 2 or not (改 := re.findall(f'\\bby (\\d[\\d.]*) ({_長度})', 文)) or len(改) != 1:
        return 句們
    原 = lambda w: 詞形.動詞原形(w) or w
    字們 = re.findall('[a-z]+', 文.lower())
    動們 = [w for w in 字們 if 原(w) in _向()]
    形 = _形([w for w in 字們])
    表 = _字()
    if len(動們) != 1 or 形 not in ('square', 'rectangle'):
        return 句們
    名 = {w.lower() for x in re.findall('(?i)\\b(?:rectangular|square) (?!feet|meters|inches|yards|centimeters|miles)([a-z]+)', 文) for w in [x]}
    格字 = {w for k in ('長', '寬', '周長', '面積', '邊') for w in 表[k]}
    if [w for w in 字們 if w not in 表['小字'] | _小 | {*表['形']} | 格字 | 名 | {動們[0], 'were', 'had'} | {*拔問._字()['命令']}]:
        return 句們
    述, 問 = (句們[:-1], 句們[-1])
    if re.search('\\d', 問):
        return 句們
    段們 = [x for s in 述 for x in re.split(', (?:and |but )?|\\band\\b|, leaving | leaving | without ', s.rstrip('.')) if x.strip()]
    動段 = [x for x in 段們 if re.search('\\bby \\d', x)]
    if len(動段) != 1:
        return 句們
    向 = _向()[原(動們[0])]
    整句 = next((s for s in 述 if re.search('\\bby \\d', s)))
    動字 = {*re.findall('[a-z]+', 整句.lower() if re.search('(?i)\\blength and (?:the |its )?width\\b|\\bwidth and (?:the |its )?length\\b', 整句) else 動段[0].lower())}
    兩邊 = 形 == 'rectangle' and {'length', 'width'} <= 動字
    哪邊 = '長' if 兩邊 else '邊' if 形 == 'square' and 動字 & 表['邊'] else '長' if 動字 & {'length'} and (not 動字 & 表['寬']) else '寬' if 動字 & {'width'} and (not 動字 & {'length'}) else ''
    if not 哪邊:
        return 句們
    舊, 新, 已改 = ({}, {}, False)
    try:
        for 段 in 段們:
            if 段 is 動段[0]:
                已改 = True
                continue
            for x in _哪格(re.sub('\\b(?:larger|smaller|bigger|original|old)\\b', '', 段), 形):
                if x[0] not in _說 or x[0] in 新 or x[0] in 舊:
                    return 句們
                (新 if 已改 and (not {'original', 'old', 'originally'} & {*段.lower().split()}) else 舊)[x[0]] = (x[1], x[2])
    except ValueError:
        return 句們
    問字 = {*re.findall('[a-z]+', 問.lower())}
    問舊 = bool(問字 & {'original', 'originally', 'old', 'before'})
    if not 問舊 and (not 問字 & {'new', 'now', 'larger', 'smaller', 'bigger', 'resulting'}):
        return 句們
    要 = '邊' if 形 == 'square' and 問字 & (表['邊'] | {'length', 'long'}) and (not 問字 & (表['周長'] | {'area'})) else _問哪格(re.sub('\\b(?:larger|smaller|bigger|original|old|new)\\b', '', 問), 形)
    if 要 not in _說 or 要 in (舊 if 問舊 else 新):
        return 句們
    if 形 == 'rectangle':
        不改 = '寬' if 哪邊 == '長' else '長'
        if 兩邊:
            pass
        elif 不改 in 舊:
            新[不改] = 舊[不改]
        elif 不改 in 新:
            舊[不改] = 新[不改]
        elif 要 != 哪邊 or not (舊 and 新):
            return 句們
    if len({法._單數(改[0][1])} | {法._單數(u.removeprefix('square ')) for d in (舊, 新) for _, u in d.values()}) != 1 or (not 舊 and (not 新)):
        return 句們
    出 = [f'The {_說[哪邊]} of the new {形} is {改[0][0]} {改[0][1]} {向} than the {_說[哪邊]} of the old {形}.']
    if 兩邊:
        出.append(f'The width of the new {形} is {改[0][0]} {改[0][1]} {向} than the width of the old {形}.')
    for 哪塊, d in (('new', 新), ('old', 舊)):
        出 += [f'The {_說[k]} of the {哪塊} {形} is {v} {u}.' for k, (v, u) in d.items()]
    return [*出, f"What is the {_說[要]} of the {('old' if 問舊 else 'new')} {形}?"]
