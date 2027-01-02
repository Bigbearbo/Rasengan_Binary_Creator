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
_倍尺 = {'long': 'length', 'wide': 'width', 'high': 'height', 'tall': 'height', 'deep': 'height'}

def _幾倍的說法(句: str) -> list:
    句 = re.sub('\\b(length|width|height|dimensions) (?:becomes? |(?:is|are) (?:now )?(?:made |increased to )?)(?:to )?(\\d+) times (?:as (?:long|wide|high|tall|large|big|great|much)|its original (?:length|width|height|size)|the original|longer|larger)(?: as before)?(?=[ ,.]|$)', '\\1 is multiplied by \\2', 句)
    句 = re.sub('\\b(length|width|height) (?:is|are) (?:cut|reduced|divided) (?:in|by|to) half\\b', '\\1 is halved', 句)
    if (m := re.fullmatch('(An?|The) ((?:[a-z]+ )*?[a-z]+) (?:is|was) (?:made|stretched|enlarged) ((?:to be )?\\d+ times as (?:long|wide|high|tall|deep)(?:,? (?:and )?\\d+ times as (?:long|wide|high|tall|deep))*)\\.', 句)):
        們 = re.findall('(\\d+) times as (long|wide|high|tall|deep)', m[3])
        return [f"The {_倍尺[w]} of {('the' if i or m[1] == 'The' else m[1].lower())} {m[2]} is multiplied by {n}." for i, (n, w) in enumerate(們)]
    if (m := re.fullmatch('(An?|The) ((?:[a-z]+ )*?[a-z]+) (?:has|had) (its (?:length|width|height) [a-z]+(?:,? (?:and )?its (?:length|width|height) [a-z]+)*)\\.', 句)):
        們 = re.findall('its (length|width|height) ([a-z]+)', m[3])
        return [f"The {w} of {('the' if i or m[1] == 'The' else m[1].lower())} {m[2]} is {v}." for i, (w, v) in enumerate(們)]
    return [句]

def _變幾倍(句們: list) -> list:
    import 接基本行
    from 概念 import 邊變幾倍
    是 = lambda s: bool(邊變幾倍.看(接基本行.基本行(s)))
    拆 = lambda s: [x[0].upper() + x[1:].rstrip('.') + '.' for x in re.split(',? (?:and|but|while) (?=(?:the|its|their|both|all) )', s)]
    身, 問 = ([], 句們[-1])
    for s in 句們[:-1]:
        if len((說 := _幾倍的說法(s))) > 1 or 說[0] != s:
            if len(說) > 1 and all((是(x) for x in 說)):
                身 += 說
                continue
            s = 說[0] if len(說) == 1 else s
        段 = 拆(s)
        身 += 段 if len(段) > 1 and all((是(x) for x in 段)) else [s]
    if re.search('\\boriginal (?:area|perimeter|volume)\\b', 問) and any((是(s) for s in 身)) and any((re.search('\\d', s) and (not 是(s)) for s in 身)):
        return [*(s for s in 身 if not 是(s)), re.sub('\\boriginal (?=area|perimeter|volume)', '', 問)]
    if (m := re.fullmatch('(?i)(?:if|when|suppose|after) (.+?), ((?:what|how|by (?:what|how)) .+)', 問)):
        段們 = 拆(_幾倍的說法(m[1])[0])
        if not all((是(s) for s in 段們)):
            return []
        身, 問 = ([*身, *段們], m[2][0].upper() + m[2][1:])
    elif not (re.search('\\bnew\\b|\\bnow\\b|\\bfactor\\b', 問) and re.search('(?i)\\b(?:length|width|height|dimensions)\\b', ' '.join(身)) and any((是(s) for s in 身))):
        return []
    新問 = re.sub('\\bnow(?=\\?)| (?=now\\?)', '', re.sub('\\b(the|its|their) new (?=(?:total )?(?:area|perimeter|volume|length|width|height|surface area)\\b)', '\\1 ', 問))
    return [*身, 新問] if [*身, 新問] != 句們 else []

def 照題(句們: list) -> list:
    import 詞形
    from 一塊地的幾格 import _字, _形, _長度, _哪格, _問哪格
    import 數詞
    數 = 數詞.一到(20)
    句們 = [re.sub(f"\\bby ({'|'.join(數)}) (?={_長度}\\b)", lambda m: f'by {數[m[1]]} ', s) for s in 句們]
    if (換 := _變幾倍(句們)):
        return 換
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
    名 = {w.lower() for x in re.findall(f'(?i)\\b(?:rectangular|square) (?!{_長度})([a-z]+)', 文) for w in [x]}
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
    if len({詞形.單(改[0][1])} | {詞形.單(u.removeprefix('square ')) for d in (舊, 新) for _, u in d.values()}) != 1 or (not 舊 and (not 新)):
        return 句們
    if 形 == 'square' and 舊 and (not 新) and 整句.lower().startswith(('each', 'every')):
        return 句們
    出 = [f'The {_說[哪邊]} of the new {形} is {改[0][0]} {改[0][1]} {向} than the {_說[哪邊]} of the old {形}.']
    if 兩邊:
        出.append(f'The width of the new {形} is {改[0][0]} {改[0][1]} {向} than the width of the old {形}.')
    for 哪塊, d in (('new', 新), ('old', 舊)):
        出 += [f'The {_說[k]} of the {哪塊} {形} is {v} {u}.' for k, (v, u) in d.items()]
    return [*出, f"What is the {_說[要]} of the {('old' if 問舊 else 'new')} {形}?"]
