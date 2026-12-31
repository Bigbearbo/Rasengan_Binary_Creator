# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
from functools import lru_cache
from typing import NamedTuple
import 數詞 as _詞
import 規則語言 as _R

class 數(NamedTuple):
    值: F
    字: str
    起: int
    迄: int
    種類: str
    單位: str = ''
    角色: str = ''

def _alt(ws) -> str:
    return _串(tuple(ws))

@lru_cache(maxsize=1024)
def _串(ws) -> str:
    return '(?:' + '|'.join(sorted((re.escape(w) for w in ws), key=len, reverse=True)) + ')'

@lru_cache(maxsize=1)
def _表():
    個十 = {**_詞.個, **_詞.十}
    大 = {'hundred': _詞.倍['hundred'], 'thousand': _詞.倍['thousand']}
    分母 = dict(_詞.分母值)
    分母複 = {}
    for w, d in 分母.items():
        分母複[w] = d
        分母複['halves' if w == 'half' else w + 's'] = d
    倍 = {w: v for w, v in _詞.倍數詞.items() if v != F(1, 2)}
    return {'個十': 個十, '大': 大, '數詞': {**個十, **大}, '分母': 分母複, '倍': 倍, '打': _詞.倍['dozen'], '成組': dict(_詞.成組詞), '冠': dict(_詞.冠), '編號': set(_R.說法('量·數·編號名詞')), '百分': _R.編譯('量·數·百分比', 不分大小寫=True), '錢': _R.值('量·數·錢', '元'), '比': _R.編譯('量·數·比', 不分大小寫=True), '非one': re.compile('(?<![a-z]-)\\b' + _R.編譯('量·數·非數one', 不分大小寫=True) + '\\b')}

def _單(s: str, e: int) -> str:
    u = re.match('[- ]([a-z]+)', s[e:e + 16].lower())
    return u.group(1) if u else ''

def _名字前(s: str, i: int) -> bool:
    m = re.search('(?:^|[^\\w])([A-Z][a-z]+)\\s+$', s[:i])
    return bool(m) and m.group(1).lower() in _表()['編號']

def _數字值(t: str) -> F:
    return F(t.replace(',', ''))

def _詞值(ws: list[str]) -> F | None:
    T = _表()
    總 = 0
    cur = 0
    for w in ws:
        if w in T['個十']:
            cur += T['個十'][w]
        elif w == 'hundred':
            cur = (cur or 1) * 100
        elif w == 'thousand':
            總 += (cur or 1) * 1000
            cur = 0
        else:
            return None
    return F(總 + cur)

def _可接(前: str, 後: str) -> bool:
    T = _表()
    if 後 in ('hundred', 'thousand'):
        return 前 in T['個十'] or 前 == 'hundred'
    if 前 in _詞.十:
        return 後 in _詞.個 and 1 <= _詞.個[後] <= 9
    return 前 in ('hundred', 'thousand') and 後 in T['個十']

def 吃數(s: str) -> list[數]:
    return list(_吃數(str(s)))

@lru_cache(20000)
def _吃數(s: str) -> list[數]:
    T = _表()
    佔: list[tuple[int, int]] = []
    out: list[數] = []

    def 空(a, b):
        return all((b <= x or a >= y for x, y in 佔))

    def 收(a, b, v, 種, 單='', 角=''):
        if v is None or not 空(a, b):
            return False
        佔.append((a, b))
        out.append(數(F(v), s[a:b], a, b, 種, 單, 角))
        return True
    低 = s.lower()
    for m in re.finditer('\\$\\s?(\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)', s):
        t = m.group(1).rstrip(',')
        收(m.start(), m.start(1) + len(t), _數字值(t), '錢', 'dollar')
    詞們 = _alt(T['數詞'])
    for m in re.finditer('(?<![\\d./])\\b(half (?:of )?an?|an?|\\d+ \\d+/\\d+|\\d{1,3}(?:,\\d{3})+|\\d+(?:\\.\\d+|/\\d+)?|' + 詞們 + '|(?<=another )(?=dozen))\\s*\\bdozens?\\b(?!-[a-z])(?:\\s+and\\s+(\\d+|' + 詞們 + ')\\b(?![./,]\\d|\\s+dozens?\\b|\\s+\\d+/\\d+\\s+dozens?\\b))?', s, re.I):
        k = m.group(1).lower()
        if '/' in k:
            left, _, frac = k.rpartition(' ')
            top, bottom = map(int, frac.split('/'))
            if not bottom or (left and top >= bottom):
                佔.append(m.span())
                continue
            倍 = int(left or 0) + F(top, bottom)
        elif k.startswith('half'):
            倍 = F(1, 2)
        elif not k or k in T['冠']:
            倍 = F(1)
        else:
            倍 = _數字值(k) if k[0].isdigit() else _詞值([k])
        加 = m.group(2)
        v = 倍 * T['打'] + ((_數字值(加) if 加[0].isdigit() else _詞值([加.lower()])) if 加 else 0)
        收(m.start(), m.end(), v, '打', _單(s, m.end()))
    for m in re.finditer('(?<![\\w./])(\\d+)\\s+(\\d+)/(\\d+)(?![\\w/])', s):
        a, b, c = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
        if c and b < c:
            收(m.start(), m.end(), a + F(b, c), '帶分數', _單(s, m.end()))
    for m in re.finditer('(?<![\\w./])(\\d+)/(\\d+)(?![\\w/])', s):
        if int(m.group(2)):
            收(m.start(), m.end(), F(int(m.group(1)), int(m.group(2))), '分數', _單(s, m.end()))
    for m in re.finditer('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?)\\s*(?:%|' + T['百分'] + '\\b)', s, re.I):
        收(m.start(), m.end(), _數字值(m.group(1)) / 100, '百分比')
    for m in re.finditer('\\b(' + _alt(T['數詞']) + '(?:(?:[- ]| and )' + _alt(T['數詞']) + ')*) ' + T['百分'] + '\\b', s, re.I):
        收(m.start(), m.end(), None if (v := _詞值([w for w in re.findall('[a-z]+', m.group(1).lower()) if w != 'and'])) is None else v / 100, '百分比')
    有比 = re.search('\\b' + T['比'] + '\\b', 低)
    for m in re.finditer('(?<![\\w.:])(\\d+):(\\d+)(?![\\w:])', s):
        a, b = (int(m.group(1)), int(m.group(2)))
        if 有比 and b:
            收(m.start(), m.end(), F(a, b), '比')
        elif b < 60:
            收(m.start(), m.end(), a + F(b, 60), '時刻', 'hour')
    for m in re.finditer('\\b(?:an?|another)\\s+(' + _alt(T['成組']) + ')\\s+of\\b', s, re.I):
        收(m.start(), m.end(), T['成組'][m.group(1).lower()], '成組')
    分母們 = _alt(T['分母'])
    for m in re.finditer('\\b(an?|\\d+|' + 詞們 + ')[- ](' + 分母們 + ')\\b', s, re.I):
        k = m.group(1).lower()
        子 = F(1) if k in T['冠'] else _數字值(k) if k[0].isdigit() else _詞值([k])
        if 子 is not None and 子 >= T['分母'][m.group(2).lower()] and (not m.group(2).lower().endswith('s')) and (not re.match(' of\\b', s[m.end():])) or re.match('[- ]grade', s[m.end():], re.I):
            continue
        if 子 is not None:
            收(m.start(), m.end(), 子 / T['分母'][m.group(2).lower()], '分數詞')
    for m in re.finditer('\\bhalf\\b', s, re.I):
        收(m.start(), m.end(), F(1, 2), '分數詞')
    for m in re.finditer('(?<=\\banother )(' + 分母們 + ')\\b', s, re.I):
        if not m.group(1).lower().endswith('s') and (re.match(' of\\b', s[m.end():]) or ((單 := _單(s, m.end())) and __import__('文法部件').主型(單) in ('時間', '度量', '容器'))):
            收(m.start(), m.end(), F(1, T['分母'][m.group(1).lower()]), '分數詞')
    for m in re.finditer('(?<![\\w.])(\\d+)(?:st|nd|rd|th)\\b', s):
        收(m.start(), m.end(), int(m.group(1)), '序數', _單(s, m.end()), '名字')
    for m in re.finditer('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?)(?!\\d|(?:st|nd|rd|th)\\b)', s):
        t = m.group(1).rstrip(',')
        a, b = (m.start(1), m.start(1) + len(t))
        單 = _單(s, b)
        種 = '錢' if 單 in T['錢'] else '小數' if '.' in t else '整數'
        收(a, b, _數字值(t), 種, 單, '名字' if _名字前(s, a) else '')
    遮 = T['非one'].sub(lambda m: '#' * len(m.group(0)), s)
    詞m = list(re.finditer('\\b' + 詞們 + '\\b', 遮, re.I))
    i = 0
    while i < len(詞m):
        j = i
        while j + 1 < len(詞m):
            間 = 遮[詞m[j].end():詞m[j + 1].start()].lower()
            前, 後 = (詞m[j].group(0).lower(), 詞m[j + 1].group(0).lower())
            if (間 in ('-', ' ') or (間 == ' and ' and 前 in ('hundred', 'thousand'))) and _可接(前, 後):
                j += 1
            else:
                break
        a, b = (詞m[i].start(), 詞m[j].end())
        v = _詞值([x.group(0).lower() for x in 詞m[i:j + 1]])
        單 = _單(s, b)
        收(a, b, v, '錢' if 單 in T['錢'] else '英文數詞', 單, '名字' if _名字前(s, a) else '')
        i = j + 1
    for m in re.finditer('\\b' + _alt(T['倍']) + '\\b', s, re.I):
        收(m.start(), m.end(), T['倍'][m.group(0).lower()], '倍數詞')
    return sorted(out, key=lambda n: n.起)
看別的集合的 = ('倍數詞', '百分比')

def 取值(詞元: str, 種類: tuple | set | None=None, 冠詞: bool=False, 相對: bool=False) -> F | None:
    t = 詞元.strip().rstrip(',')
    if 冠詞 and t.lower() in {**_詞.冠, **_詞.合稱}:
        return F({**_詞.冠, **_詞.合稱}[t.lower()])
    ns = 吃數(t)
    if len(ns) != 1:
        return None
    n = ns[0]
    if n.起 != 0 or n.迄 != len(t) or n.角色 or (n.種類 not in 種類 if 種類 is not None else n.種類 in 看別的集合的 and (not 相對)):
        return None
    return n.值

def 吸附範圍(s: str) -> list[tuple[int, int]]:
    return [(n.起, n.迄) for n in 吃數(s)]

def 被吃(s: str, i: int) -> 數 | None:
    return next((n for n in 吃數(s) if n.起 <= i < n.迄), None)

def 空白正規(原: str) -> tuple[str, list[int]]:
    新, 映 = ([], [])
    前空 = False
    for i, c in enumerate(原):
        if c.isspace():
            if 前空:
                continue
            新.append(' ')
            映.append(i)
            前空 = True
        else:
            新.append(c)
            映.append(i)
            前空 = False
    映.append(len(原))
    return (''.join(新), 映)

def 吃數_原位(片段: str, 偏: int=0, 映: list[int] | None=None) -> list[數]:
    out = []
    for n in 吃數(片段):
        a, b = (n.起 + 偏, n.迄 + 偏)
        if 映 is not None:
            a, b = (映[a], 映[b - 1] + 1)
        out.append(n._replace(起=a, 迄=b))
    return out

def 相容(s: str, 詞: dict) -> list[tuple]:
    T = _表()
    rich = 吃數(s)
    合 = [n for n in rich if n.種類 in ('分數', '帶分數')]
    名 = [n for n in rich if n.角色 == '名字' and n.種類 != '序數']
    擋 = [(n.起, n.迄) for n in 合 + 名]
    元字 = [w for w, v in T['錢'].items() if v == 1]
    out = []
    for m in re.finditer('(?<![\\w.])(\\$?)(\\d[\\d,]*(?:\\.\\d+)?)(?!\\d|(?:st|nd|rd|th)\\b)', s):
        t = m.group(2).rstrip(',')
        e = m.start(2) + len(t)
        if any((x <= m.start(2) < y for x, y in 擋)):
            continue
        錢 = bool(m.group(1)) or bool(re.match('[- ]' + _alt(元字) + '\\b', s[e:e + 16].lower()))
        out.append((m.start(), e, _數字值(t), m.group(0), 錢, _單(s, e)))
    for n in 合:
        out.append((n.起, n.迄, n.值, n.字, False, n.單位))
    if 詞:
        遮 = T['非one'].sub(lambda m: '#' * len(m.group(0)), s)
        for m in re.finditer('\\b(' + '|'.join(sorted(詞, key=len, reverse=True)) + ')\\b', 遮, re.I):
            if any((x <= m.start() < y for x, y in 擋)):
                continue
            後 = s[m.end():m.end() + 16].lower()
            out.append((m.start(), m.end(), F(詞[m.group(1).lower()]), m.group(1), bool(re.match('[- ]' + _alt(元字) + '\\b', 後)), _單(s, m.end())))
    return sorted(out)
