# -*- coding: utf-8 -*-
from __future__ import annotations
import re
import 事實_率
import 率讀者
from 讀者寫行 import 一句
價 = '價'

def 拆(句: str) -> list:
    import 描述入口 as 入
    源們 = 入._源們(率讀者.讀(句))
    if not 源們:
        return [句]
    數位 = {d.位 for d in 入.數們(句)}
    for 讀 in 入.讀者們():
        行們 = [] if 讀 is 率讀者.讀 else 讀(句)
        if 行們 and (not any((x.startswith('不懂') for x in 行們))) and (數位 <= 入._用到(行們)):
            return [句]
    物們, 文 = 率讀者._物們(句, 一句(句, '拆價'))
    剪, 價句 = ([], [])
    for 源 in 源們.values():
        格 = {k: (p, w) for k, p, w in 入._文們(源)}
        if '底' not in 格 or not ('每' in 格 or '總' in 格) or 源[4].split('·')[0] not in ('每一個', '整筆'):
            continue
        (底起, 底字), (值起, 值字) = (格['底'], 格.get('每') or 格['總'])
        底迄, 值迄 = (底起 + len(底字), 值起 + len(值字))
        if '物' in 格:
            值起, 值迄 = (min(值起, 格['物'][0]), max(值迄, 格['物'][0] + len(格['物'][1])))
        錢 = '物' in 格 and (not 源[4].endswith('·裝')) and any((x.起 == 格['物'][0] and 率讀者._錢的(x) for x in 物們))
        底物 = next((x for x in 物們 if x.起 == 底起), None)
        if 底物 is None or not any((t.pos_ == 'VERB' and t.idx < min(底起, 值起) for t in 文)):
            continue
        if 底迄 <= 值起:
            if re.match(' (?:costs?|is|are|was|were|sells?)\\b', 句[底迄:值起]):
                continue
            if re.search('\\band\\b|,', 句[底迄:值起]) or len(句[底迄:值起].split()) > 3:
                continue
            頭, 尾 = (底迄, re.match(' (?:each|apiece)\\b(?: ' + re.escape(底字.split()[0]) + ')?', 句[值迄:]))
        else:
            if not any((x.頭 == 底物.頭 and x.數 is not None and (x.起 < 值起) for x in 物們)):
                continue
            頭, 尾 = (值起 - len(re.search('(?: (?:for|at|with))? $', 句[:值起])[0]), re.match('.{0,12}?' + re.escape(底字), 句[值迄:]))
        剪.append((頭, 值迄 + (尾.end() if 尾 else 0)))
        值 = 句[值起:值迄]
        if 源[4] == '整筆':
            價句.append(f"The {底字} {('are' if 錢 else 'have')} {值}.")
        elif 底物.複 or (底物.數 is not None and 底物.數.值 != '1'):
            價句.append(f"The {底字} {('are' if 錢 else 'have')} {值} each.")
        else:
            價句.append(f"Each {底字} {('costs' if 錢 else 'has')} {值}.")
        if 底字.lower() in 率讀者._指物:
            去 = 價句[-1].partition(' ')[2]
            價句[-1] = 去[0].upper() + 去[1:]
    if 剪 and (動 := next((t.lemma_.lower() for t in 文 if t.pos_ == 'VERB'), '')) and (動 not in 率讀者._狀態動 | 事實_率._買 | 事實_率._賣) and (not 事實_率._方向(動)):
        return [句]
    for a, b in sorted(剪, reverse=True):
        句 = 句[:a] + 句[b:]
    return [句, *價句]

def 切(句: str) -> list:
    段們 = 拆(句)
    if len(段們) < 2:
        return []
    from 讀者寫行 import 數們
    出, 從 = ([(段們[0], [])], 0)
    for 段 in 段們[1:]:
        值 = next((d.字 for d in 數們(段) if d.值 is not None))
        從 = 句.find(值, 從)
        出.append((段, [(價, 值, 從)]))
        從 += len(值)
    return 出
