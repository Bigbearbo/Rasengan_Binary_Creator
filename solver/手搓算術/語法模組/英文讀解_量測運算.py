# -*- coding: utf-8 -*-
import re
from collections import defaultdict
from 分層.底層 import 世界
from 分層.轉換層 import 拒, 換算率
from 英文樣板_A1二九 import _F, _NUM, _邊數
import 題文正規
_量 = 'circumference|diameter|radius|length|width|height|perimeter'
_單位 = 'millimeters?|centimeters?|meters?|kilometers?|mm|cm|m|km|inches|inch|feet|foot|ft|yards?|yd|miles?|mi'
_值 = f'(?P<值>[+-]?{_NUM})\\s*(?P<單位>{_單位})'
_物 = '[a-z]+(?:[ -][a-z]+){0,2}?'
_屬性 = re.compile(f'(?:an? |the )?(?P<屬性>{_量}) of {_值}')
_名稱句 = re.compile(f'(?P<限定>an?|the) (?P<物>{_物}) (?:has|had) (?P<量們>.+)')
_屬性句 = re.compile(f'the (?P<屬性>{_量}) of (?P<限定>an?|the) (?P<物>{_物}) (?:is|was) {_值}')
_商問 = re.compile(f'(?:using (?:these|the) (?:given )?measurements, )?(?:what is|find|compute) (?P<比>the ratio of )?(?:the |its )?(?P<分子>{_量}) (?(比)to|(?:divided by|over)) (?:the |its )?(?P<分母>{_量})')
_柱體 = re.compile(f'(?:an?|the) (?:(?P<直斜>right|oblique) )?prism has (?:regular )?(?P<底形>[a-z]+) bases with (?:a )?side length (?:of )?{_值} and (?:a )?(?P<側類>(?:perpendicular )?height|lateral edges? measuring|lateral edge length) (?:of )?(?P<側值>[+-]?{_NUM})\\s*(?P<側單位>{_單位})')
_稜長問 = re.compile(f'(?:what is|find|compute) the (?:sum of the lengths of|total length of) (?:all (?:its|the) edges|(?:its|the) (?P<單組>lateral edges)(?: only)?)(?:,? in (?P<單位>{_單位}))?')

def _量測(句):
    if (m := _屬性句.fullmatch(句)):
        return (m['物'], m['限定'], ((m['屬性'], _F(m['值']), m['單位']),))
    if not (m := _名稱句.fullmatch(句)):
        return None
    屬性們 = [_屬性.fullmatch(s) for s in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m['量們'])]
    if not all(屬性們):
        return None
    return (m['物'], m['限定'], tuple(((s['屬性'], _F(s['值']), s['單位']) for s in 屬性們)))

def _換(w, 值, 原, 目):
    return w.乘(值, 換算率(原, 目)).值()

def _量測商(事實, 問):
    收 = [_量測(s) for s in 事實]
    if not all(收):
        return None
    主體 = {物 for 物, _, _ in 收}
    if len(主體) != 1 or any((限定 != 'the' for _, 限定, _ in 收[1:])):
        return (None, ['商的操作數無法綁到唯一的量測對象'])
    物, = 主體
    量們 = defaultdict(list)
    for _, _, 屬性們 in 收:
        for 屬性, 值, 單位 in 屬性們:
            量們[屬性].append((值, 單位))
    分子, 分母 = (問['分子'], 問['分母'])
    w = 世界()
    量測步 = []
    for 名 in (分子, 分母):
        if not 量們[名]:
            return (None, [f'缺少 {物} 的明示量測：{名}'])
    目 = 量們[分母][0][1]
    數們 = []
    try:
        for 名 in (分子, 分母):
            同單位 = {_換(w, v, u, 目) for v, u in 量們[名]}
            if len(同單位) != 1:
                return (None, [f'{物} 的 {名} 有不同量測值，未指定採哪一個'])
            v, = 同單位
            if v < 0 or (名 == 分母 and v == 0):
                return (None, [f'{物} 的 {名} 無法用於本次長度商'])
            數們.append(v)
            原量 = '、'.join((f'{原值} {原單位}' for 原值, 原單位 in 量們[名]))
            量測步.append(f'{物} 的 {名}：{原量}，統一為 {v} {目}')
    except 拒:
        return (None, ['所求的兩個量測無法統一長度單位'])
    a, b = 數們
    return (w.除(a, b).值(), [*量測步, f'所求為 {分子} ÷ {分母}：{a} ÷ {b}（長度單位相消）'])

def _稜長(事實, 問):
    if len(事實) != 1 or not (m := _柱體.fullmatch(事實[0])):
        return None
    形 = m['底形'].removesuffix('al') if m['底形'].endswith('agonal') else m['底形']
    形 = 'triangle' if 形 == 'triangular' else 形
    n = _邊數.get(形)
    if n is None or (形 != 'square' and ' regular ' not in 事實[0]):
        return None
    高是側稜 = m['側類'].endswith('height')
    if 高是側稜 and m['直斜'] != 'right':
        return (None, ['所求需要側稜長。題文只給高度且未指定直稜柱'])
    邊, 側 = (_F(m['值']), _F(m['側值']))
    if min(邊, 側) <= 0:
        return (None, ['稜長必須大於零'])
    w = 世界()
    目 = 問['單位'] or m['單位']
    try:
        s, l = (_換(w, 邊, m['單位'], 目), _換(w, 側, m['側單位'], 目))
    except 拒:
        return (None, ['底稜長與側稜長無法統一為所求長度單位'])
    側前提 = '直稜柱的高度等於側稜長' if 高是側稜 else '題文已給側稜長'
    側稜 = w.乘(n, l)
    側步 = f'連接兩個底面的對應頂點，共有 {n} 條側稜。{側前提}：{n} × {l} {目}'
    if 問['單組']:
        return (側稜.值(), [側步])
    底稜數 = w.乘(2, n).值()
    底稜 = w.乘(底稜數, s)
    return (w.和((底稜, 側稜)).值(), [f'兩個 {n} 邊形底面，各有 {n} 條底稜：{底稜數} × {s} {目}', 側步, f'全稜長等於底稜與側稜的長度和：{底稜.值()} + {側稜.值()} {目}'])

def 解(q):
    if not re.search('\\b(?:divided by|over|ratio of|edges)\\b', q, re.I):
        return None
    句們 = tuple((s.strip().rstrip('.?').lower() for s in 題文正規.切句(q, '舊')))
    if not 2 <= len(句們) <= 5:
        return None
    *事實, 所求 = 句們
    if (問 := _商問.fullmatch(所求)):
        return _量測商(事實, 問)
    if (問 := _稜長問.fullmatch(所求)):
        return _稜長(事實, 問)
    return None
