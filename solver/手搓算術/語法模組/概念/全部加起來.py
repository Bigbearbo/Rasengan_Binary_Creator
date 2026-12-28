# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from .只有一堆 import 往哪, 同一種, 整個名字

def 照中文(題: str) -> str:
    from 基本.中文 import 斷, 詞庫
    字 = 斷.表['全部加起來']
    段們 = [x.strip() for x in re.split('[，。；！？、]', 題) if x.strip()]
    *身, 問 = 段們
    量 = f"({'|'.join(斷.表['兩邊比多少']['單位'])}|[^\\d\\s，。])"
    問的 = re.search(f'(?:幾|多少) ?{量}([^\\d]*)$', 問)
    if not 問的 or not any((w in 問 for w in 字['一共'])) or any((w in 題 for w in 字['不算'])) or re.search('\\d[./%:]\\d', 題):
        return 題
    單 = lambda u: '個' if u in 字['數人'] else u
    事 = lambda 塊們: {t.字 for t in 塊們 if any((t.字 in 斷.表['動作'][k].split() for k in 斷.表['動作'] if k not in ('有', '是', '說明')))}
    問事 = 事(斷.切(問)) - {*字['不是做什麼']}
    if re.search('\\d ?[點時月日]|[前後頭] ?[兩二三四五\\d] ?(?:天|個|位|次)', 題):
        return 題
    數, 往們, 人們, 物們, 事們 = ([], set(), set(), [], set())
    for x in 身:
        位 = list(re.finditer(f'(\\d+) ?{量}(?:的)?([^\\d，。和]{{0,8}})', x))
        塊們 = 斷.切(x)
        人 = {t.字 for t in 塊們 if t.是('人名') or (t.是('名') and 詞庫.查(t.字)['型別'][:1] == ['人'])}
        if not 位:
            if 往哪(塊們) in ('加', '減', '?') or any((w in x for w in 斷.表['先放一邊']['不能丟的字'])):
                return 題
            continue
        往們.add(往哪(塊們))
        事們.add(frozenset(事(塊們)))
        人們 |= 人
        for m in 位:
            if 單(m[2]) != 單(問的[1]):
                return 題
            數.append(m[1])
            物們.append(整個名字(斷.切(m[3].strip())) if m[3].strip() else '')
    往們 -= {'', '?'}
    問塊 = 斷.切(問)
    問人 = {t.字 for t in 問塊 if t.是('人名') or (t.是('名') and 詞庫.查(t.字)['型別'][:1] == ['人'])} & 人們
    尾 = 整個名字(斷.切(問的[2].strip())) if 問的[2].strip() else ''
    if not all((同一種(尾, w) for w in 物們)):
        return 題
    if re.search('[兩二三四五六七\\d] ?天', 問) and len({w for w in 字['哪天'] if w in 題}) < 2:
        return 題
    if not 2 <= len(數) <= 5 or len(數) != len(re.findall('\\d+', 題)) or len(往們) > 1 or (問人 and 問人 != 人們) or (問事 and any((x and (not x & 問事) for x in 事們))) or (not 問事 and len(事們 - {frozenset()}) > 1):
        return 題
    if 尾 and any(物們) and any((w and 尾 in w or (w and w in 尾) for w in 物們)) and any((w and (not (尾 in w or w in 尾)) for w in 物們)):
        return 題
    return f'小明有 {數[0]} 顆糖，' + '，'.join((f'又買了 {v} 顆' for v in 數[1:])) + '，小明現在有幾顆糖？'
