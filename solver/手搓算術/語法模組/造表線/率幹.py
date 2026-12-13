# -*- coding: utf-8 -*-
import re
_時 = '(?:seconds?|minutes?|hours?|days?|weeks?)'
_N = '(\\d+(?:\\.\\d+)?)'

def _單(u):
    return u[:-1] if u.endswith('s') else u

def _數們(s):
    return re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?', s)

def 寫(句們):
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return None
    身, 問 = (' '.join(句們[:-1]), 句們[-1].strip())
    if not re.search('\\b(?:steady|constant|same (?:speed|rate|pace)|per (?:second|minute|hour|day)|each (?:second|minute|hour)|every (?:second|minute|hour)|that rate|that speed)\\b', 身 + ' ' + 問):
        return None
    if re.search('\\$|\\b(?:percent|twice|half|times|more than|fewer than|less than|then|after that|stops?|rests?|break|faster|slower)\\b|%', 身 + ' ' + 問):
        return None
    問低 = 問.lower()
    身數, 問數 = (_數們(身), _數們(問))
    頭 = ['名 處1 = mover ; 位置', '名 物2 = amount ; 可數 不可分', '名 物3 = time ; 可數 不可分', '名 物4 = rate ; 可數 不可分']
    行 = []
    n = [0]
    註 = []

    def x(v, u=None):
        n[0] += 1
        if u:
            註.append(f'# 單位 {v} {u}')
        return f'x{n[0]}={v}'

    def 出(行們, 所求, 說):
        return ('\n'.join(頭 + 行們 + 註 + [f'# 所求單位：{所求}']), 說)

    def y():
        n[0] += 1
        行.append(f'量 y{n[0]} = ?')
        return f'y{n[0]}'
    甲 = re.search(f'\\b{_N} ([a-z]+)(?: of [a-z]+(?: [a-z]+)?)?(?: [a-z]+){{0,4}}? in {_N} ({_時})\\b', 身)
    乙 = re.search(f'\\b{_N} ([a-z]+)(?: of [a-z]+(?: [a-z]+)?)?(?: [a-z]+){{0,5}}? (?:per|each|every|an|a) (second|minute|hour|day|week)\\b', 身)
    if 甲 and 乙:
        return None
    if 甲:
        D, U1, T, U2 = (甲.group(1), _單(甲.group(2)), 甲.group(3), _單(甲.group(4)))
        if 身數 != [D, T] and sorted(身數) != sorted([D, T]):
            return None
        xD, xT = (x(D, U1), x(T, U2))
        r = y()
        行.append(f't0 比較({xD}, {r}, 物2, 倍 {xT})')
        m = re.match(f'^(?:At (?:that|the same) (?:rate|speed|pace), )?[Hh]ow (?:many|much|far)(?: ([a-z]+))?\\b.*?\\bin {_N} ({_時})\\b.*\\?$', 問)
        if m and 問數 == [m.group(2)] and (_單(m.group(3)) == U2) and (not m.group(1) or _單(m.group(1)) == U1 or m.group(1) in ('does', 'did', 'will', 'would', 'can')):
            r2 = y()
            行 += [f't0 比較({r2}, {r}, 物2, 倍 {x(m.group(2), U2)})', f'問 {r2}']
            return 出(行, U1, '等速：先算每單位時間多少，再乘新的時間')
        m = re.match(f'^[Hh]ow (?:many|much|far)(?: ([a-z]+))?\\b.*?\\b(?:per|each|every|in one|in 1|in a) (second|minute|hour|day|week)\\??$', 問)
        if m and (not 問數) or (m and 問數 == ['1']):
            if _單(m.group(2)) != U2 or (m.group(1) and _單(m.group(1)) != U1 and (m.group(1) not in ('does', 'did', 'will', 'would', 'can'))):
                return None
            行.append(f'問 {r}')
            return 出(行, f'{U1}/{U2}', '等速：每單位時間多少')
        m = re.match(f'^(?:At (?:that|the same) (?:rate|speed|pace), )?[Hh]ow (?:many ({_時})|long)\\b.*?\\b{_N} ([a-z]+)\\b.*\\?$', 問)
        if m and 問數 == [m.group(2)] and (_單(m.group(3)) == U1) and m.group(1) and (_單(m.group(1)) == U2):
            t2 = y()
            行 += [f't0 比較({x(m.group(2), U1)}, {r}, 物2, 倍 {t2})', f'問 {t2}']
            return 出(行, U2, '等速：先算每單位時間多少，再問新的量要多久')
        return None
    if 乙:
        R, U1, U2 = (乙.group(1), _單(乙.group(2)), _單(乙.group(3)))
        其他 = list(身數)
        if R not in 其他:
            return None
        其他.remove(R)
        xR = x(R, f'{U1}/{U2}')
        D身 = None
        if 其他:
            if len(其他) != 1 or not re.search(f'(?<![\\w.]){re.escape(其他[0])} {U1}s?\\b', 身):
                return None
            D身 = 其他[0]
        m = re.match(f'^(?:At (?:that|the same) (?:rate|speed|pace), )?(?:[Hh]ow many ({_時})|[Hh]ow long|What is the (?:travel )?time,? in ({_時}))\\b.*\\?$', 問)
        if m:
            問單 = _單(m.group(1) or m.group(2) or U2)
            D = D身
            if 問數:
                if D身 or len(問數) != 1 or (not re.search(f'(?<![\\w.]){re.escape(問數[0])} {U1}s?\\b', 問)):
                    return None
                D = 問數[0]
            if not D:
                return None
            t = y()
            行.append(f"t0 比較({x(D, U1)}, {xR.split('=')[0]}, 物2, 倍 {t})")
            行.insert(0, f"量 {xR.split('=')[0]} = {R}")
            if 問單 == U2:
                行.append(f'問 {t}')
                return 出(行, U2, '等速：量 ÷ 率 ＝ 時間')
            倍 = {('hour', 'minute'): 60, ('minute', 'second'): 60, ('day', 'hour'): 24, ('week', 'day'): 7}.get((U2, 問單))
            if not 倍:
                return None
            t2 = y()
            行 += [f't0 比較({t2}, {t}, 物3, 倍 {倍})', f'問 {t2}']
            return 出(行, 問單, '等速：量 ÷ 率 ＝ 時間，再換小一級的單位')
        m = re.match(f'^(?:At (?:that|the same) (?:rate|speed|pace), )?[Hh]ow (?:many|much|far)(?: ([a-z]+))?\\b.*?\\bin {_N} ({_時})\\b.*\\?$', 問)
        if m and (not D身) and (問數 == [m.group(2)]) and (_單(m.group(3)) == U2) and (not m.group(1) or _單(m.group(1)) == U1 or m.group(1) in ('does', 'did', 'will', 'would', 'can')):
            行.insert(0, f"量 {xR.split('=')[0]} = {R}")
            r2 = y()
            行 += [f"t0 比較({r2}, {xR.split('=')[0]}, 物2, 倍 {x(m.group(2), U2)})", f'問 {r2}']
            return 出(行, U1, '等速：率 × 時間')
    return None
