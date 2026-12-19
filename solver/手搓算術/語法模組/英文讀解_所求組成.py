# -*- coding: utf-8 -*-
import re
from 分層.底層 import 世界, 式
import 題文正規
_名詞 = '[a-z]+(?:[ -][a-z]+){0,3}?'
_列表切 = re.compile(',\\s*(?:and\\s+)?|\\s+and\\s+')
_數量名詞 = re.compile(f'(?P<n>\\d+) (?:distinct |different )?(?P<name>{_名詞})')
_兩類 = re.compile(f'there (?:are|were) (?P<total>\\d+) (?P<unit>{_名詞}) in total, all either (?P<first>{_名詞}) or (?P<second>{_名詞})')
_和差矛盾 = '總量與差額無非負整數解'
_具名部件 = re.compile(f'(?:find )?how many (?P<unit>legs|feet|wheels|tires|eyes|ears|wings|arms) (?:(?:do|does) )?(?:the )?(?P<owners>{_名詞}(?:, (?:the )?{_名詞})*(?:,? and (?:the )?{_名詞})?) have(?: altogether| together| in total)?')
_組作 = re.compile(f'(?:an?|each) (?P<whole>{_名詞}) (?:consists of|is made of|contains) (?P<parts>(?:one|1) {_名詞}(?:, (?:one|1) {_名詞})*(?:,? and (?:one|1) {_名詞}))')

def _片段(q):
    句們 = 題文正規.切句(q, '舊')
    if not 2 <= len(句們) <= 3:
        return ()
    return tuple((s.strip().rstrip('.?').lower() for s in 句們))

def _類名(名, 單):
    前, 中, 後 = 名.partition(' of ')
    詞 = 前.split()
    return ' '.join([*詞[:-1], 單(詞[-1])]) + 中 + 後

def _群組(句, 單, distinct=False):
    句 = re.sub('^there (?:are|were) ', '', 句)
    句 = re.sub(" (?:are|were) (?:playing|standing|sitting|parked|waiting|gathered)(?: (?:at|in|on) (?:the |an? )?(?:[a-z]+['’]s )?[a-z]+(?: of [a-z]+['’]s [a-z]+)?)?$", '', 句)
    份們 = _列表切.split(句)
    if not 2 <= len(份們) <= 4:
        return None
    群 = {}
    for 份 in 份們:
        m = _數量名詞.fullmatch(份)
        if not m or (distinct and (not re.match('\\d+ (?:distinct|different) ', 份))):
            return None
        名 = _類名(m['name'], 單)
        if 名 in 群:
            return None
        群[名] = int(m['n'])
    return 群

def _拆開合計(句們, 單):
    if len(句們) != 3 or not (合 := _兩類.fullmatch(句們[0])):
        return None
    首類, 次類, 物 = (合['first'], 合['second'], 合['unit'])
    if 首類 == 次類 or any((詞 in f'{首類} {次類}'.split() for 詞 in ('and', 'or', 'not'))):
        return None
    類 = '|'.join(map(re.escape, (首類, 次類)))
    比 = re.fullmatch(f'there (?:are|were) (?P<差>\\d+) (?P<向>more|fewer|less) (?P<端>{類}) (?P<物>{_名詞}) than (?P<基>{類})(?: (?P<基物>{_名詞}))?', 句們[1])
    問 = re.fullmatch(f'how many (?P<類>{類}) (?P<物>{_名詞}) (?:are|were) there', 句們[2])
    if not (比 and 問) or 比['端'] == 比['基']:
        return None
    if {單(比['物']), 單(比['基物'] or 物), 單(問['物'])} != {單(物)}:
        return None
    帳 = 世界()
    端, 基 = (帳.未知數(比['端']), 帳.未知數(比['基']))
    總, 差 = (int(合['total']), int(比['差']))
    帳.設(帳.和((端, 基)), 總)
    力 = 1 if 比['向'] == 'more' else -1
    帳.設(端 - 基, 力 * 差)
    端數, 基數 = (帳.解(端), 帳.解(基))
    if any((v is None or v < 0 or v.denominator != 1 for v in (端數, 基數))):
        return (None, [f'全體分割：兩類合計 ＝ {總}，帶方向的差 ＝ {力 * 差}', _和差矛盾])
    值 = 端數 if 問['類'] == 比['端'] else 基數
    return (值, [f"全體分割：{比['端']} {物} ＋ {比['基']} {物} ＝ {合['total']} {物}（兩類互斥且涵蓋全體）", f"比較：{比['端']} − {比['基']} ＝ {('−' if 力 < 0 else '')}{比['差']}", f"所求：{問['類']} {物} ＝ {值}"])

def _同單位部件(句們, 單, 查部件):
    if len(句們) != 2 or not (問 := _具名部件.fullmatch(句們[1])):
        return None
    群 = _群組(句們[0], 單)
    if not 群:
        return None
    所求群 = [_類名(s.removeprefix('the '), 單) for s in _列表切.split(問['owners'])]
    if len(所求群) < 2 or len(set(所求群)) != len(所求群) or (not set(所求群) <= 群.keys()):
        return None
    部 = 單(問['unit'])
    每件 = [查部件(類型, 部) for 類型 in 所求群]
    未知類 = [類型 for 類型, 依據 in zip(所求群, 每件) if 依據 is None]
    if 未知類:
        return (None, [f"所求：{'、'.join(所求群)} 的 {部}", f"缺 {'、'.join(未知類)} 的每件 {部} 數"])
    帳 = 世界()
    值 = 帳.解(帳.和((帳.乘(群[類型], 依據[0]) for 類型, 依據 in zip(所求群, 每件))))
    步 = [f'【常識】{類型}：每件 {率} {部}；{群[類型]} × {率} ＝ {群[類型] * 率}（{依據}）' for 類型, (率, 依據) in zip(所求群, 每件)]
    步.extend((f'【未用：{類型} {n} 不是問句指定的對象】' for 類型, n in 群.items() if 類型 not in 所求群))
    return (值, [*步, f'所求：指定各類的 {部} 相加 ＝ {值}'])

def _跨類配對(句們, 單):
    if len(句們) != 3 or not (組 := _組作.fullmatch(句們[1])):
        return None
    問 = re.fullmatch(f'how many (?:distinct |different )?(?P<組>{_名詞}) (?:can|could) (?:you|we|they) (?:make|form|create)', 句們[2])
    if not 問 or _類名(組['whole'], 單) != _類名(問['組'], 單):
        return None
    群 = _群組(句們[0], 單, distinct=True)
    if not 群:
        return None
    部件 = [_類名(p.split(' ', 1)[1], 單) for p in _列表切.split(組['parts'])]
    if set(部件) != 群.keys() or len(部件) != len(群):
        return None
    帳 = 世界()
    選法 = 式.常(1)
    for 類型 in 部件:
        選法 = 帳.乘(選法, 群[類型])
    值 = 帳.解(選法)
    乘項 = ' × '.join((str(群[類型]) for 類型 in 部件))
    步 = [f'組成：每種成品的 {類型} 取 1 件，有 {群[類型]} 種選法' for 類型 in 部件]
    return (值, [*步, f'所求：各類各取 1 件，獨立配對 ＝ {乘項} ＝ {值}'])

def 解(q, 單, 查部件):
    句們 = _片段(q)
    if not 句們:
        return None
    return _拆開合計(句們, 單) or _同單位部件(句們, 單, 查部件) or _跨類配對(句們, 單)
