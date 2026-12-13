# -*- coding: utf-8 -*-
import re
_U = '(?:millimeters?|centimeters?|decimeters?|meters?|kilometers?|inches|inch|feet|foot|yards?|miles?)'
_N = '(\\d+(?:\\.\\d+)?)'
_向 = '(long|wide|tall|high|deep)'
_尺 = re.compile(f'\\b{_N} ({_U}) {_向}(?:,? and|,? by| and is) {_N} ({_U}) {_向}\\b')
_尺2 = re.compile(f'\\b{_N} ({_U}) by {_N} ({_U})\\b')
_尺3 = re.compile(f'\\b(?:a |the )?(length|width) of {_N} ({_U}) and (?:a |the )?(length|width) of {_N} ({_U})\\b')
_方 = re.compile(f'\\bsquare\\b[^.?]*?\\b(?:sides? (?:of |that (?:are|is) each |measuring |that measure |length of )?|side lengths? of ){_N} ({_U})(?: long| on each side| per side)?')
_面知 = re.compile(f'\\b(?:(?:an? |the )?area of|covers|has an area that is) {_N} square ({_U})')
_周知 = re.compile(f'\\b(?:an? |the )?perimeter of {_N} ({_U})')
_邊知 = re.compile(f'\\b(?P<名>length|width) (?:is|of|measures) (?P<a>\\d+(?:\\.\\d+)?) (?P<ua>{_U})|\\bis (?P<b>\\d+(?:\\.\\d+)?) (?P<ub>{_U}) (?P<向>long|wide)\\b')

def _單(u):
    u = u.lower()
    return {'inches': 'inch', 'feet': 'foot'}.get(u, u[:-1] if u.endswith('s') else u)

def _數們(s):
    return re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?', s)

def 寫(句們):
    if len(句們) < 2 or not 句們[-1].rstrip().endswith('?'):
        return None
    身, 問 = (' '.join(句們[:-1]), 句們[-1].strip())
    全 = 身 + ' ' + 問
    if not re.search('\\b(?:rectang\\w+|square|perimeter|area)\\b', 全):
        return None
    形 = []
    用 = []
    位 = []
    for m in _尺.finditer(身):
        if _單(m.group(2)) != _單(m.group(5)) or m.group(3) == m.group(6):
            return None
        形.append((m.start(), {'L': m.group(1), 'W': m.group(4), 'U': _單(m.group(2))}))
        用 += [m.group(1), m.group(4)]
        位.append(m.span())
    for rx in (_尺2,):
        for m in rx.finditer(身):
            if any((a <= m.start() < b for a, b in 位)):
                continue
            if _單(m.group(2)) != _單(m.group(4)):
                return None
            形.append((m.start(), {'L': m.group(1), 'W': m.group(3), 'U': _單(m.group(2))}))
            用 += [m.group(1), m.group(3)]
            位.append(m.span())
    for m in _尺3.finditer(身):
        if any((a <= m.start() < b for a, b in 位)):
            continue
        if _單(m.group(3)) != _單(m.group(6)) or m.group(1) == m.group(4):
            return None
        形.append((m.start(), {'L': m.group(2), 'W': m.group(5), 'U': _單(m.group(3))}))
        用 += [m.group(2), m.group(5)]
        位.append(m.span())
    for m in _方.finditer(身):
        if any((a <= m.start() < b or a < m.end() <= b for a, b in 位)):
            continue
        形.append((m.start(), {'L': m.group(1), 'W': m.group(1), 'U': _單(m.group(2)), '方': True}))
        用 += [m.group(1)]
        位.append(m.span())
    形 = [f for _i, f in sorted(形, key=lambda x: x[0])]
    面 = _面知.search(身)
    周 = _周知.search(身) or re.search(f'\\b[Tt]he perimeter of [a-z ]+? is {_N} ({_U})', 身)
    if (面 or 周) and 形:
        return None
    邊 = None
    if (面 or 周) and (not 形):
        for m in _邊知.finditer(身):
            if 邊:
                return None
            邊 = (m.group('名') or {'long': 'length', 'wide': 'width'}[m.group('向')], m.group('a') or m.group('b'), _單(m.group('ua') or m.group('ub')))
    頭 = ['名 處1 = shape ; 位置', '名 物2 = length ; 可數 不可分', '名 物3 = width ; 可數 不可分', '名 物4 = area ; 可數 不可分', '名 物5 = perimeter ; 可數 不可分']
    行 = []
    n = [0]

    def x(v):
        n[0] += 1
        return f'x{n[0]}={v}'

    def y():
        n[0] += 1
        行.append(f'量 y{n[0]} = ?')
        return f'y{n[0]}'

    def 問單(平方):
        m = re.search(f'\\b(?:in )?(square )?({_U})\\b', 問)
        if not m:
            return (True, None)
        return (bool(m.group(1)) == 平方, _單(m.group(2)))
    if re.search('\\b(?:greater|longer|shorter|wider|narrower|more|less|fewer|twice|half|times|double|triple)\\b', 身.lower()):
        return None
    問低 = 問.lower()
    問面 = bool(re.search('\\barea\\b|\\bsquare ' + _U, 問低))
    問周 = bool(re.search('\\bperimeter\\b', 問低)) or (not 問面 and bool(re.search(f'^how many {_U} of [a-z ]+', 問低)) and bool(re.search('\\baround\\b|all four sides|\\bborder\\b|\\bedging\\b|\\bfencing\\b|\\btrim\\b|\\bframe\\b|\\bfence\\b', 全.lower())))
    問扣 = bool(re.search('\\bnot covered\\b|\\bremaining\\b|\\bremains?\\b|\\boutside\\b|\\bleft\\b|\\buncovered\\b|\\bstill (?:visible|showing|bare)\\b|\\bnot (?:taken up|occupied|used)\\b|\\bexcept\\b|\\bis painted\\b', 問低))
    if len(形) == 1 and (not 面) and (not 周):
        f = 形[0]
        if sorted(_數們(身)) != sorted(用):
            return None
        a, b = (x(f['L']), x(f['W']))
        行 += [f't0 量(處1, 物2, {a})', f't0 量(處1, 物3, {b})']
        if 問面 and (not 問周) and (not 問扣):
            對, u = 問單(True)
            if not 對 or (u and u != f['U']):
                return None
            r = y()
            行 += [f"t0 比較({r}, {a.split('=')[0]}, 物4, 倍 {b.split('=')[0]})", f'問 {r}']
            return ('\n'.join(頭 + 行 + [f"# 面 {f['L']} {f['W']} {f['U']}", f"# 所求單位：square {f['U']}"]), '面積＝長 × 寬')
        if 問周 and (not 問面) and (not 問扣):
            對, u = 問單(False)
            if not 對 or (u and u != f['U']):
                return None
            s = y()
            行.append(f"t0 比較({s}, {a.split('=')[0]}, 物2, 差 {b.split('=')[0]})")
            r = y()
            行 += [f't0 比較({r}, {s}, 物5, 倍 2)', f'問 {r}']
            return ('\n'.join(頭 + 行), '周長＝（長＋寬）× 2')
        return None
    if len(形) == 2 and (not 面) and (not 周) and 問面 and 問扣:
        if sorted(_數們(身)) != sorted(用) or 形[0]['U'] != 形[1]['U']:
            return None
        對, u = 問單(True)
        if not 對 or (u and u != 形[0]['U']):
            return None
        if not re.search('\\b(?:entirely|completely|inside|within|covers?|covered|cuts? out|cut out|cuts|removes?|lies? on|placed on|on top of|sits? on|in the middle of|in one corner|takes up part|has (?:one|a) (?:window|door|opening)|is left unpainted|except)\\b', 全.lower()):
            return None
        if float(形[0]['L']) * float(形[0]['W']) < float(形[1]['L']) * float(形[1]['W']):
            形 = [形[1], 形[0]]
        頭.append('名 處6 = inner shape ; 位置')
        a, b = (x(形[0]['L']), x(形[0]['W']))
        行 += [f't0 量(處1, 物2, {a})', f't0 量(處1, 物3, {b})']
        大 = y()
        行.append(f"t0 比較({大}, {a.split('=')[0]}, 物4, 倍 {b.split('=')[0]})")
        if 形[1].get('方'):
            c = x(形[1]['L'])
            行.append(f't0 量(處6, 物2, {c})')
            小 = y()
            行.append(f"t0 比較({小}, {c.split('=')[0]}, 物4, 倍 {c.split('=')[0]})")
        else:
            c, d = (x(形[1]['L']), x(形[1]['W']))
            行 += [f't0 量(處6, 物2, {c})', f't0 量(處6, 物3, {d})']
            小 = y()
            行.append(f"t0 比較({小}, {c.split('=')[0]}, 物4, 倍 {d.split('=')[0]})")
        r = y()
        行 += [f't0 比較({大}, {r}, 物4, 差 {小})', f'問 {r}']
        return ('\n'.join(頭 + 行), '大的面積 − 小的面積')
    if not 形 and (not 邊) and 周 and (not 面) and re.search('\\bsquare\\b', 身) and (not re.search('\\brectang', 身)):
        if _數們(身) != [周.group(1)]:
            return None
        P = x(周.group(1))
        s邊 = y()
        行 += [f't0 量(處1, 物2, {s邊})', f't0 比較({P}, {s邊}, 物5, 倍 4)']
        if 問面 and (not 問扣) and (not re.search('\\bperimeter\\b', 問低)):
            對, u = 問單(True)
            if not 對 or (u and u != _單(周.group(2))):
                return None
            r = y()
            行 += [f't0 比較({r}, {s邊}, 物4, 倍 {s邊})', f'問 {r}']
            return ('\n'.join(頭 + 行), '正方形：周長 ÷ 4 ＝ 邊長，面積＝邊長 × 邊長')
        if re.search('\\b(?:side|sides|side length|length of (?:one|each) side)\\b', 問低) and (not 問面):
            對, u = 問單(False)
            if not 對 or (u and u != _單(周.group(2))):
                return None
            行.append(f'問 {s邊}')
            return ('\n'.join(頭 + 行), '正方形：周長 ÷ 4 ＝ 邊長')
        return None
    if not 形 and 邊 and (bool(面) != bool(周)):
        知邊, 值, u邊 = 邊
        總 = 面 or 周
        if sorted(_數們(身)) != sorted([值, 總.group(1)]) or _單(總.group(2)) != u邊:
            return None
        k = x(值)
        另 = y()
        知物, 另物 = ('物2', '物3') if 知邊 == 'length' else ('物3', '物2')
        行 += [f't0 量(處1, {知物}, {k})', f't0 量(處1, {另物}, {另})']
        kv = k.split('=')[0]
        if 面:
            行.append(f't0 比較({x(總.group(1))}, {kv}, 物4, 倍 {另})')
        else:
            s = y()
            行 += [f't0 比較({s}, {kv}, 物2, 差 {另})', f't0 比較({x(總.group(1))}, {s}, 物5, 倍 2)']
        另名 = 'width' if 知邊 == 'length' else 'length'
        if re.search(f'\\b{另名}\\b', 問低) and (not 問面) and (not re.search('\\bperimeter\\b', 問低)):
            對, u = 問單(False)
            if not 對 or (u and u != u邊):
                return None
            行.append(f'問 {另}')
            return ('\n'.join(頭 + 行), '反推另一邊')
        if 面 and re.search('\\bperimeter\\b', 問低) and (not 問面):
            對, u = 問單(False)
            if not 對 or (u and u != u邊):
                return None
            s = y()
            行.append(f't0 比較({s}, {kv}, 物2, 差 {另})')
            r = y()
            行 += [f't0 比較({r}, {s}, 物5, 倍 2)', f'問 {r}']
            return ('\n'.join(頭 + 行), '面積和一邊 → 周長')
        if 周 and 問面 and (not 問扣):
            對, u = 問單(True)
            if not 對 or (u and u != u邊):
                return None
            r = y()
            行 += [f't0 比較({r}, {kv}, 物4, 倍 {另})', f'問 {r}']
            return ('\n'.join(頭 + 行), '周長和一邊 → 面積')
    return None
