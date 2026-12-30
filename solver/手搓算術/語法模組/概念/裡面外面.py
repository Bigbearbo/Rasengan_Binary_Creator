# -*- coding: utf-8 -*-
from __future__ import annotations
import re
_有 = '(?:holds|held|contains|contained|has|had)'
_裡 = '(?:inside|in)'
_冠 = '(?:an?|the)'
_尾 = '(?: in all| in total| altogether)?'
_式 = tuple(((re.compile(s), 記) for s, 記 in ((f'(?i)^{_冠} (?P<甲>[a-z]+) {_有} (?P<n>[\\w-]+) (?P<物>[a-z]+),? including (?:those|the [a-z]+) {_裡} {_冠} (?P<乙>[a-z]+)$', '量在'), (f'(?i)^{_冠} (?P<甲>[a-z]+) {_有} (?P<n>[\\w-]+) (?P<物>[a-z]+){_尾}(?:,? including (?:the )?(?P<m>[\\w-]+)(?: (?P<物二>[a-z]+))? {_裡} {_冠} (?P<乙>[a-z]+))?$', '量'), (f'(?i)^there (?:are|were) (?P<n>[\\w-]+) (?P<物>[a-z]+) {_裡} {_冠} (?P<甲>[a-z]+)(?:,? including (?:the )?(?P<m>[\\w-]+)(?: (?P<物二>[a-z]+))? {_裡} {_冠} (?P<乙>[a-z]+))?$', '量'), (f'(?i)^{_裡} {_冠} (?P<甲>[a-z]+),? (?:there )?(?:are|were) (?P<n>[\\w-]+) (?P<物>[a-z]+)$', '量'), (f'(?i)^{_冠} (?P<甲>[a-z]+) {_有} (?P<n>[\\w-]+) (?P<物>[a-z]+),?(?: and)? (?P<m>[\\w-]+) of (?:which|them) (?:are|were) {_裡} {_冠} (?P<乙>[a-z]+)$', '量'), (f'(?i)^there (?:are|were) (?P<n>[\\w-]+) (?P<物>[a-z]+) {_裡} {_冠} (?P<甲>[a-z]+),?(?: and)? (?P<m>[\\w-]+)(?: of them)?(?: are)? {_裡} {_冠} (?P<乙>[a-z]+)(?: and the rest outside(?: it| the [a-z]+)?)?$', '量'), (f'(?i)^the (?P<n>[\\w-]+) (?P<物>[a-z]+) {_裡} {_冠} (?P<甲>[a-z]+) include (?:the )?(?P<m>[\\w-]+) (?P<物二>[a-z]+) {_裡} {_冠} (?P<乙>[a-z]+)$', '量'), (f'(?i)^(?:(?P<m>[\\w-]+) of (?:them|these|those|the [a-z]+)|of (?:these|them|the (?P<n二>[\\w-]+) (?P<物二>[a-z]+)), (?P<m三>[\\w-]+)) (?:are|were) {_裡} {_冠} (?P<乙>[a-z]+)$', '小在'), (f'(?i)^this includes the (?P<m>[\\w-]+) (?P<物二>[a-z]+) {_裡} {_冠} (?P<乙>[a-z]+)$', '小在'), (f'(?i)^{_冠} (?P<乙>[a-z]+)(?: {_裡} {_冠} (?P<甲二>[a-z]+))? {_有} (?P<m>[\\w-]+) of (?:them|the (?P<物二>[a-z]+)(?: {_裡} the (?P<甲三>[a-z]+))?)$', '小在'), (f'(?i)^{_冠} (?P<乙>[a-z]+) {_裡} {_冠} (?P<甲二>[a-z]+) {_有} (?P<m>[\\w-]+) (?P<物二>[a-z]+)$', '小在'), (f'(?i)^{_裡} {_冠} (?P<甲二>[a-z]+) is {_冠} (?P<乙>[a-z]+) (?:containing|with|holding) (?P<m>[\\w-]+) (?P<物二>[a-z]+)$', '小在'), (f'(?i)^{_冠} (?P<乙>[a-z]+) is {_裡} {_冠} (?P<甲二>[a-z]+)$', '在'), (f'(?i)^{_冠} (?P<別>[a-z]+) is (?:not {_裡}|outside|near|beside|next to|behind|above|under) {_冠} [a-z]+$', '別處'))))
_問 = tuple((re.compile(s) for s in (f'(?i)^how many (?P<樣>[a-z]+ )??(?P<物>[a-z]+) are (?:outside|not {_裡}) the (?P<乙>[a-z]+)(?: but| and| yet)? (?:still )?{_裡} the (?P<甲>[a-z]+)\\?$', f'(?i)^how many (?P<樣>[a-z]+ )??(?P<物>[a-z]+) (?:are )?{_裡} the (?P<甲>[a-z]+)(?: but| and| yet| are)? (?:outside|not {_裡}) the (?P<乙>[a-z]+)\\?$', f'(?i)^how many (?P<樣>[a-z]+ )??(?P<物>[a-z]+) are (?:outside|not {_裡}) the (?P<乙>[a-z]+)(?P<甲>)\\?$')))

def _數(字: str):
    from 讀者寫行 import 數們
    有 = [d.值 for d in 數們(f'There are {字} things.') if d.字.lower() == 字.lower()]
    return int(有[0]) if len(有) == 1 and str(有[0]).isdigit() else None

def 換(描述們: list, 問: str) -> tuple:
    原來 = (描述們, 問, '')
    問的 = next((m for 式 in _問 if (m := 式.match(問))), None)
    if not 問的:
        return 原來
    大, 小, 物 = (問的[k].lower() for k in ('甲', '乙', '物'))
    全, 部, 在, 物們, 別處 = ({}, {}, set(), set(), set())
    for s in 描述們:
        中 = next(((m.groupdict(), 記) for 式, 記 in _式 if (m := 式.match(s.strip().rstrip('.')))), None)
        if not 中:
            return 原來
        d, 記 = ({k: v and v.lower() for k, v in 中[0].items()}, 中[1])
        for 誰, 幾, 哪 in ((d.get('甲'), d.get('n'), 全), (d.get('乙'), d.get('m') or d.get('m三'), 部)):
            if 幾 and (n := _數(幾)) is None or (幾 and 哪.get(誰, n) != n):
                return 原來
            if 幾:
                哪[誰] = n
        物們 |= {d[k] for k in ('物', '物二') if d.get(k)}
        if d.get('n二') and _數(d['n二']) not in 全.values():
            return (*原來[:2], f"前面說有 {'、'.join(map(str, 全.values()))} 個，這裡又說 {d['n二']} 個")
        if 記 == '別處':
            別處.add(d['別'])
            continue
        外 = d.get('甲') or d.get('甲二') or d.get('甲三')
        if d.get('乙') and (外 or 記 == '小在'):
            在.add((d['乙'], 外 or (next(iter(全)) if len(全) == 1 else '')))
    if 物們 != {物} or 大 == 小:
        return 原來
    if not 大 and len((外們 := {b for a, b in 在 if a == 小})) == 1:
        大 = next(iter(外們))
    if not 大:
        return 原來
    總, 裡 = (全.get(大), 部.get(小, 全.get(小)))
    名們 = {*全, *部} | {x for 對 in 在 for x in 對}
    if 總 is None or 小 not in 名們:
        return (*原來[:2], f'{(大 if 大 not in 名們 else 小)} 前面沒提過' if {大, 小} - 名們 else '')
    if (小, 大) not in 在:
        return (*原來[:2], f'{小} 在不在 {大} 裡面，題目沒說')
    if 小 in 別處 or (小 in 全 and 小 in 部 and (全[小] != 部[小])):
        return (*原來[:2], f'{小} 前後說的不一樣')
    if 問的['樣']:
        return (*原來[:2], f"{問的['樣']}{物} 有幾個，題目沒說")
    if len(名們) > 2 or 裡 is None:
        return 原來
    if 裡 > 總:
        return (*原來[:2], f'{小} 裡面有 {裡} 個，比整個 {大} 的 {總} 個還多')
    if not 裡:
        return ([f'There are {總} {物}.'], f'How many {物} are there?', '')
    return ([f'There are {總} {物}.', f'{裡} of the {物} are in the {小}.'], f'How many of the {物} are not in the {小}?', '')
