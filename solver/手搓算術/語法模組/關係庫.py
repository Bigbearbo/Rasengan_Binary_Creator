# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import os
import re
from fractions import Fraction as F
from pathlib import Path
_MOD = Path(__file__).resolve().parent
_表檔 = _MOD / '英文階梯' / '概念表_分' / '關係庫.jsonl'
_快 = {}

def 開():
    return os.environ.get('關係庫', '1') not in ('0', 'false', 'False')

def _詞(細類):
    if '列' not in _快:
        列 = []
        for l in _表檔.read_text(encoding='utf-8').splitlines():
            if l.strip():
                try:
                    列.append(json.loads(l))
                except ValueError:
                    pass
        _快['列'] = 列
    return [d for d in _快['列'] if d.get('細類') == 細類]

def _單位(字):
    import 單位換算 as U
    字 = 字.lower().strip()
    u = U.單位(U.數後單位(字))
    if u is not None:
        return (u.dim, F(u.factor), u.english[0])
    名 = re.sub('(?:ies)$', 'y', 字)
    名 = re.sub('(?<=[^s])s$', '', 名) if not 名.endswith('ss') else 名
    return (名, F(1), 名)
_NUM = '\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?'
_縮 = None

def _縮寫():
    global _縮
    if _縮 is None:
        _縮 = {d['詞']: (d['X'], d['Y']) for d in _詞('關係庫·率縮寫')}
    return _縮

class _項:

    def __init__(self, 鍵, d, 句文):
        self.句, self.起 = 鍵
        self.d = d
        self.格, self.值, self.文 = (d.get('格'), d.get('值'), d.get('文') or '')
        self.種 = '量'
        self.X = self.Y = self.U = None
        self.用 = False
        後 = 句文[self.起:]
        m數 = re.match(_NUM, 後)
        前 = 句文[:self.起]
        金 = 前.endswith('$') or (m數 and m數.group(0).startswith('$'))
        尾 = 後[m數.end():] if m數 else 後
        if d.get('物') == '時刻分':
            self.種 = '時刻'
            return
        m = re.match('\\s*(?P<x>[a-z]+(?:\\s[a-z]+)?)?\\s*(?P<p>/|\\bper\\b|\\ban?\\b)\\s*(?P<y>[a-z]+)', 尾, re.I)
        m縮 = re.match('\\s*(?P<a>[a-z]+/[a-z]+|mph)\\b', 尾, re.I)
        if m縮 and m縮.group('a').lower() in _縮寫():
            self.種, (self.X, self.Y) = ('率', _縮寫()[m縮.group('a').lower()])
            return
        if m:
            x = 'dollar' if 金 and (not m.group('x')) else m.group('x') or ''
            x = x.split()[-1] if x and _單位(x.split()[-1])[0] != x.split()[-1] else x
            y = m.group('y')
            if m.group('p').lower() in ('a', 'an') and _單位(y)[0] == _單位(y)[2]:
                y = None
            if x and y and (not re.match('(?:of|in|on|at|for|to|and)$', x)):
                self.種, self.X, self.Y = ('率', x, y)
                return
        if 金:
            self.U = 'dollar'
            return
        尾 = re.sub('^(?:\\s*,\\s*\\$?\\d+(?:\\.\\d+)?|\\s*,?\\s+(?:and|or)\\s+\\$?\\d+(?:\\.\\d+)?)+', '', 尾)
        mu = re.match('[\\s-]*(?P<u>(?:square|cubic)\\s[a-z]+|[a-z]+)', 尾, re.I)
        self.U = mu.group('u') if mu and mu.group('u').lower() not in ('and', 'or', 'of', 'to', 'in', 'on', 'at', 'for') else None

def _角(簿, 名, 角色, 句=None, 文='', 由=()):
    if not hasattr(簿, '量角色'):
        簿.量角色 = {}
    簿.量角色[名] = {'句': 句, '文': 文, '角色': 角色, '由': [x for x in 由 if isinstance(x, str)]}

def _題給角(項, 角色):
    項.d.setdefault('角色', 角色)

def _同綱(a, b):
    return a is not None and b is not None and (_單位(a)[0] == _單位(b)[0])

def _換(簿, 項格, 從, 到, 物):
    import 單位換算 as U
    if _單位(從)[2] == _單位(到)[2]:
        return 項格
    k = U.倍(_單位(從)[2], _單位(到)[2])
    if k is None:
        return None
    g = 簿.新量名('換')
    簿.量名[g] = None
    簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, g, 項格, 物, '倍', F(k)))
    return g

def 補(簿, 句們):
    if not 開():
        return []
    原問 = getattr(簿, '問', None)
    數格 = getattr(簿, '數格', None) or {}
    問號 = [i for i, s in enumerate(句們) if s.rstrip().endswith('?')]
    if 問號 and 問號[-1] != len(句們) - 1:
        i問 = 問號[-1]
        序 = [i for i in range(len(句們)) if i != i問] + [i問]
        新 = {舊: n for n, 舊 in enumerate(序)}
        句們 = [句們[i] for i in 序]
        數格 = {(新[k[0]], k[1]): d for k, d in 數格.items() if k[0] in 新}
    缺 = _補(簿, 句們, 數格)
    項們 = getattr(簿, '_關係項', [])
    if getattr(簿, '問', None) and 簿.問 != 原問:
        問時 = bool(re.search('\\bwhat time\\b', 句們[-1].lower()))
        停字 = {d['詞'] for d in _詞('關係庫·停留')}

        def 停留(x):
            前 = re.findall('[a-z]+', 句們[x.句].lower()[:x.起])[-3:]
            後 = re.findall('[a-z]+', 句們[x.句].lower()[x.起:])[:2]
            return bool(set(前 + 後) & 停字)
        沒用 = [x for x in 項們 if not x.用 and (not (not 問時 and (x.種 == '時刻' or 停留(x))))]
        if 沒用:
            缺 = 缺 + [f"關係庫·資訊守恆：{'、'.join((str(x.文 or x.值)[:24] for x in 沒用))} 沒進任何關係"]
    return 缺

def _補(簿, 句們, 數格):
    缺 = []
    if not 數格 or not 句們:
        return ['關係庫：簿.數格 是空的（每句出事實還沒登記題給數）']
    問 = 句們[-1]
    項們 = [_項(k, d, 句們[k[0]]) for k, d in sorted(數格.items()) if 0 <= k[0] < len(句們)]
    簿._關係項 = 項們
    衍 = []
    停字 = {d['詞'] for d in _詞('關係庫·停留')}
    物 = lambda u: 簿.物號(_單位(u)[2])
    if getattr(簿, '問', None):
        return 缺
    問小 = 問.lower()
    if re.search('\\bwhat time\\b|\\bat what time\\b', 問小):
        出 = [x for x in 項們 if x.種 == '時刻']
        if len(出) != 1:
            return 缺 + [f'關係庫·時刻：出發時刻 {len(出)} 個']
        段 = []
        for 句, u, g in 衍:
            if _單位(u)[0] == '時間':
                段.append(_換(簿, g, u, 'minute', 簿.物號('時刻分')))
        停字 = {d['詞'] for d in _詞('關係庫·停留')}
        for x in 項們:
            if x.種 == '量' and (not x.用) and x.U and (_單位(x.U)[0] == '時間'):
                if not set(re.findall('[a-z]+', 句們[x.句].lower())) & 停字:
                    return 缺 + [f'關係庫·時刻：時長 {x.文 or x.值} 不是停留（沒有停留詞），不知道算不算']
                x.用 = True
                段.append(_換(簿, x.格, x.U, 'minute', 簿.物號('時刻分')))
        if not 段:
            return 缺 + ['關係庫·時刻：沒有行程或停留時長']
        到 = 簿.新量名('到')
        簿.量名[到] = None
        簿.事實.append(('加總', f'R{len(簿.事實) + 1}', 0, 到, [出[0].格] + 段))
        出[0].用 = True
        簿.問, 簿.問時刻 = (到, True)
        return 缺
    if re.search('\\barea\\b', 問小):
        return 缺 + _面積(簿, 句們, 項們)
    if re.search('\\b(?:average|mean)\\b', 問小) and (not re.search('\\b(?:above|below|than the|over|under) (?:the )?average\\b', 問小)):
        return 缺 + _平均(簿, 句們, 項們, 衍)
    mq = re.search('\\bhow (?:long|many (?P<u>[a-z]+)|much (?P<m>money|time))\\b', 問小)
    if mq and re.search('\\b(?:are|is|were|was|be) (?:there )?(?:in|inside|on|at)\\b|\\b(?:left|remain\\w*|now)\\b|\\bmeet\\b', 問小):
        return 缺
    if mq:
        要 = mq.group('u') or ('dollar' if mq.group('m') == 'money' else 'hour')
        同 = [(u, g) for _, u, g in 衍 if _同綱(u, 要)]
        if len(同) == 1:
            簿.問 = _換(簿, 同[0][1], 同[0][0], 要, 物(要)) if mq.group('u') else 同[0][1]
        elif 同 and re.search('\\b(?:in total|altogether|in all|total|combined)\\b', 問小) and mq.group('u'):
            整 = 簿.新量名('合')
            簿.量名[整] = None
            簿.事實.append(('加總', f'R{len(簿.事實) + 1}', 0, 整, [_換(簿, g, u, 要, 物(要)) for u, g in 同]))
            簿.問 = 整
        elif 同:
            缺.append(f'關係庫·所求：{要} 的衍生量有 {len(同)} 個')
    return 缺

def _π(句們):
    全 = ' '.join(句們)
    m = re.search('(?:π|\\bpi\\b)\\s*(?:=|≈|as|is)\\s*(\\d+/\\d+|\\d+(?:\\.\\d+)?)', 全, re.I) or re.search('\\buse\\s+(\\d+/\\d+|3\\.14\\d*)\\b', 全, re.I)
    return F(m.group(1)) if m else None

def _面積(簿, 句們, 項們):
    形們 = []
    π0 = _π(句們)
    for x in 項們:
        if π0 is not None and x.種 == '量' and (F(x.值) == π0) and re.search('π|\\bpi\\b|\\buse\\b', 句們[x.句], re.I):
            x.用 = True
    for i, t in enumerate(句們[:-1]):
        tl = t.lower()
        if re.search('\\b(?:triangle|triangular|trapezoid|parallelogram|rhombus|hexagon|pentagon|semicircle|semi-circular|path|border|frame|ring)\\b', tl):
            return [f'關係庫·面積：第 {i + 1} 句有本庫沒有的形狀或內縮（{t[:50]}）']
        本句 = sorted([x for x in 項們 if x.句 == i and x.種 == '量' and (not x.用)], key=lambda x: x.起)
        if re.search('\\b(?:circle|circular)\\b|\\bradius\\b|\\bdiameter\\b', tl):
            r = next((x for x in 本句 if re.search('\\b(?:radius|diameter)\\b', tl)), None)
            π = _π(句們)
            if r is None:
                continue
            if π is None:
                return ['關係庫·面積：圓要 π，題目沒寫 π 的值（不自己代值）']
            r.用 = True
            半 = r.格
            if re.search('\\bdiameter\\b', tl) and (not re.search('\\bradius\\b', tl)):
                半 = 簿.新量名('半')
                簿.量名[半] = None
                簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, r.格, 半, 簿.物號('長'), '倍', F(2)))
            平 = 簿.新量名('平方')
            簿.量名[平] = None
            簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, 平, 半, 簿.物號('面積'), '倍', 半))
            πg = 簿.新量名('π')
            簿.量名[πg] = π
            A = 簿.新量名('面積')
            簿.量名[A] = None
            簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, A, 平, 簿.物號('面積'), '倍', πg))
            形們.append((A, π * F(r.值) ** 2 / (4 if 半 != r.格 else 1)))
        if re.search('\\bsquare\\b', tl) and re.search('\\b(?:side|sides|each side|on each side)\\b', tl):
            s = next((x for x in 本句 if not x.用 and (re.search('\\bsides? (?:of|is|are|measures?|measuring)\\s*$', t[:x.起], re.I) or re.match('\\S+\\s+[a-z]+\\s+(?:on\\s+)?each\\s+side|\\S+\\s+[a-z]+\\s+(?:per|a)\\s+side', t[x.起:], re.I))), None)
            if s is not None:
                s.用 = True
                A = 簿.新量名('面積')
                簿.量名[A] = None
                簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, A, s.格, 簿.物號('面積'), '倍', s.格))
                形們.append((A, F(s.值) ** 2))
        elif (re.search('\\b(?:long|length)\\b', tl) and re.search('\\b(?:wide|width)\\b', tl) or re.search('\\d+(?:\\.\\d+)? ?[a-z]* by \\d', tl)) and len([x for x in 本句 if not x.用]) == 2:
            a, b = [x for x in 本句 if not x.用]
            a.用 = b.用 = True
            A = 簿.新量名('面積')
            簿.量名[A] = None
            簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, A, a.格, 簿.物號('面積'), '倍', b.格))
            形們.append((A, F(a.值) * F(b.值)))
    for x in 項們:
        if x.句 == len(句們) - 1 and x.種 == '量' and (not x.用) and re.search('\\bsquare\\b.*\\b(?:each side|side)\\b', 句們[-1].lower()):
            x.用 = True
            A = 簿.新量名('面積')
            簿.量名[A] = None
            簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, A, x.格, 簿.物號('面積'), '倍', x.格))
            形們.append((A, F(x.值) ** 2))
    問 = 句們[-1].lower()
    if re.search('\\bdifference\\b', 問):
        if len(形們) != 2:
            return [f'關係庫·面積：difference 要兩個形狀，讀到 {len(形們)} 個']
        (A, va), (B, vb) = 形們
        大, 小 = (A, B) if va >= vb else (B, A)
        差 = 簿.新量名('差')
        簿.量名[差] = None
        簿.事實.append(('加總', f'R{len(簿.事實) + 1}', 0, 大, [小, 差]))
        簿.問 = 差
        return []
    if len(形們) == 1:
        簿.問 = 形們[0][0]
        return []
    return [f'關係庫·面積：讀到 {len(形們)} 個形狀，所求不定']

def _平均(簿, 句們, 項們, 衍):
    問 = 句們[-1].lower()
    m = re.search('\\baverage\\b.*?\\b(?:(?P<x>[a-z]+) )?per (?P<y>[a-z]+)', 問)
    速 = re.search('\\baverage speed\\b', 問) and (not m)
    if m or 速:
        y = m.group('y') if m else 'hour'
        x0 = (m.group('x') if m and m.group('x') and (_單位(m.group('x'))[0] != m.group('x')) else None) if m else 'kilometer'
        X們 = [g for _, u, g in 衍 if not _同綱(u, y) and (x0 is None or _同綱(u, x0))] + [x.格 for x in 項們 if x.種 == '量' and x.U and (not _同綱(x.U, y)) and (x0 is None or _同綱(x.U, x0))]
        Y們 = [x.格 for x in 項們 if x.種 == '量' and _同綱(x.U, y)] + [g for _, u, g in 衍 if _同綱(u, y)]
        Y單 = {_單位(x.U)[2] for x in 項們 if x.種 == '量' and _同綱(x.U, y)}
        if Y單 - {_單位(y)[2]}:
            return [f"關係庫·平均：{y} 的量單位不一（{'、'.join(sorted(Y單))}），先不加"]
        for x in 項們:
            if x.種 == '量' and (x.格 in X們 or x.格 in Y們):
                x.用 = True
        if len(X們) < 2 or len(Y們) < 2:
            return [f'關係庫·平均：總 X {len(X們)} 筆、總 {y} {len(Y們)} 筆，不夠']
        S, K, avg = (簿.新量名('總'), 簿.新量名('總'), 簿.新量名('平均'))
        for g in (S, K, avg):
            簿.量名[g] = None
        簿.事實.append(('加總', f'R{len(簿.事實) + 1}', 0, S, X們))
        簿.事實.append(('加總', f'R{len(簿.事實) + 1}', 0, K, Y們))
        簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, S, K, 簿.物號('平均'), '倍', avg))
        簿.問 = avg
        return []
    量們 = [x for x in 項們 if x.種 == '量' and (not x.用) and (x.句 < len(句們) - 1)]
    單 = {_單位(x.U)[0] if x.U else None for x in 量們}
    if 衍 or any((x.種 == '率' for x in 項們)):
        return ['關係庫·平均：題目有率，問的不是「X per Y」的平均，本庫不判']
    if len(量們) < 2 or len(單) != 1:
        return ['關係庫·平均：一串數要同單位、至少兩個']
    S, avg = (簿.新量名('和'), 簿.新量名('平均'))
    簿.量名[S] = 簿.量名[avg] = None
    簿.事實.append(('加總', f'R{len(簿.事實) + 1}', 0, S, [x.格 for x in 量們]))
    簿.事實.append(('比較', f'R{len(簿.事實) + 1}', 0, S, avg, 簿.物號('平均'), '倍', F(len(量們))))
    for x in 量們:
        x.用 = True
    簿.問 = avg
    return []
