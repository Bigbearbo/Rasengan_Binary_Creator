# -*- coding: utf-8 -*-
import re
from pathlib import Path as _語法模組路
import sys as _語法模組sys
if str(_語法模組路(__file__).resolve().parents[1]) not in _語法模組sys.path:
    _語法模組sys.path.append(str(_語法模組路(__file__).resolve().parents[1]))
import 題文正規
from fractions import Fraction as F

def _頭(o):
    return o.split()[-1]

def 轉(表文, T, 問文=''):
    import 思考迴圈 as L
    名 = {}
    for m in re.finditer('^名 (\\S+) = (.+?) ;', 表文, re.M):
        名[m.group(1)] = m.group(2).strip()

    def 主(e):
        n = 名.get(e, e)
        return '*' if n in ('那裡', '外') else n[:1].upper() + n[1:]
    b = L.帳()
    i = 0

    def 加(k, v):
        nonlocal i
        kk = (k[0], k[1], i)
        b.格[kk] = {'值': F(v), '來源': '題', '句': i, '合計': False}
        b.數.append({'句': i, '字': str(v), '格': kk, '用': set()})
        i += 1
    每 = list(getattr(T, '每', []) or [])
    單註 = re.findall('^# 單位 (\\S+) (\\S+)$', 表文, re.M)
    求註 = re.search('^# 所求單位：(.+?)\\s*$', 表文, re.M)
    面註 = re.search('^# 面 (\\S+) (\\S+) (\\S+)$', 表文, re.M)
    if 面註 and 求註:
        加(('*', 面註.group(3)), 面註.group(1))
        加(('*', 面註.group(3)), 面註.group(2))
        k1_, k2_ = list(b.格)[-2:]
        b.面.append((k1_, k2_, 面註.group(3)))
        b.目標 = ('*', 求註.group(1))
        b.問文 = 問文
        b.全文 = 問文
        return (b, '')
    if 單註 and 求註:
        for v_, u_ in 單註:
            加(('*', u_), v_)
        b.目標 = ('*', 求註.group(1))
        b.問文 = 問文
        b.全文 = 問文
        return (b, '')
    實 = [L_.split('#')[0].strip() for L_ in 表文.splitlines() if not L_.startswith(('名 ', '#')) and (not re.search(', 0\\)\\s*(?:#|$)', L_))]
    分 = getattr(T, '分', None)
    if 分 and 分.get('N') is not None and (not 分.get('後事')) and (len(實) == 4) and (實[-1] == f"問 {分['y']}") and (sum((L_.startswith('量 ') for L_ in 實)) == 2) and ('比較(' in 實[2]):
        加(('*', _頭(分['on'])), 分['N'])
        加(('*', _頭(分['份'])), 分['K'])
        b.目標 = ('*', f"{_頭(分['on'])}/{_頭(分['份'])}")
        b.問文 = 問文
        b.全文 = 問文
        return (b, '')
    率 = list(getattr(T, '率', []) or [])
    m = re.match('^t\\d+ 重複\\(x\\d+=([\\d./]+), 移轉\\(外 -> (\\S+), (\\S+), x\\d+=([\\d./]+)\\)\\)$', 實[0]) if len(實) == 2 else None
    m問 = re.match('^問 (\\S+?)\\.(\\S+) @', 實[1]) if m else None
    if m and m問 and (len(率) == 1) and (F(率[0]['值']) == F(m.group(4))) and ((m問.group(1), m問.group(2)) == (m.group(2), m.group(3))) and isinstance(率[0].get('U'), str):
        物頭 = _頭(名.get(m.group(3), m.group(3)))
        加(('*', f"{物頭}/{_頭(率[0]['U'])}"), m.group(4))
        加(('*', _頭(率[0]['U'])), m.group(1))
        b.目標 = ('*', 物頭)
        b.問文 = 問文
        b.全文 = 問文
        return (b, '')
    for L_ in 表文.splitlines():
        m = re.match('^t\\d+ 量\\((\\S+), (\\S+), x\\d+=([\\d./]+)\\)', L_)
        if m:
            加((主(m.group(1)), _頭(名.get(m.group(2), m.group(2)))), m.group(3))
            continue
        if re.match('^t\\d+ (?:移轉|移動)\\(|^t\\d+ 加總\\(|^t\\d+ 量\\(\\S+, \\S+, y', L_):
            return (None, '有事件／加總／未知量：這一版帳接不收')
        m = re.match('^t\\d+ 比較\\(([^,]+), ([^,]+), (\\S+), (差|倍) (?:x\\d+=)?(-?[\\d./]+)\\)', L_)
        if m:
            if m.group(4) == '倍' and len(每) == 1 and (F(m.group(5)) == F(每[0]['N'])) and (名.get(m.group(3)) == 'unit'):
                continue
            if not re.fullmatch('[^\\W\\d]+\\d+', m.group(1)) or not re.fullmatch('[^\\W\\d]+\\d+', m.group(2)):
                return (None, '比較的兩端不是單純的人：這一版帳接不收')
            k_ = F(m.group(5))
            b.關係.append({'種': m.group(4), 'a': 主(m.group(1)), 'b': 主(m.group(2)), '單': _頭(名.get(m.group(3), m.group(3))), '維': None, 'k': k_ if m.group(4) == '倍' else F(1), 'c': F(0) if m.group(4) == '倍' else k_, '句': i})
            b.數.append({'句': i, '字': m.group(5), '格': None, '用': set()})
            i += 1
            continue
        if re.match('^t\\d+ 比較\\(', L_):
            return (None, '比較列的形狀沒見過：這一版帳接不收')
    for e in 每:
        加(('*', f"{_頭(e['B'])}/{_頭(e['A'])}"), e['N'])
    m = re.search('^問 (\\S+?)\\.(\\S+) @', 表文, re.M)
    if m:
        b.目標 = (主(m.group(1)), _頭(名.get(m.group(2), m.group(2))))
    elif re.search('^問 y\\d+', 表文, re.M) and len(每) == 1:
        b.目標 = ('*', _頭(每[0]['A']))
    else:
        return (None, '問句的目標轉不過去')
    b.問文 = 問文
    b.全文 = 問文
    b.單人化()
    return (b, '')

def 算(q):
    import 造表2 as Z2
    import 思考迴圈 as L
    表文, 說 = Z2.造(q)
    if 表文 is None:
        return (None, {'拒': '樹沒寫出表'})
    T = getattr(Z2.造, '末T', None)
    問 = 題文正規.切句(q.strip(), '舊一格')[-1]
    b, 因 = 轉(表文, T, 問)
    if b is None:
        return (None, {'拒': 因})
    題格 = [k for k, c in b.格.items() if c['來源'] == '題']
    w = L._想(b, None, 6)
    try:
        v = w.求(b.目標)
    except Exception as e:
        return (None, {'拒': '思考迴圈例外 ' + repr(e)[:80]})
    if v is None:
        return (None, {'拒': '思考迴圈的工具接不起來', '缺': [str(x) for x in w.缺[:3]]})
    if any((k not in w.用 for k in 題格)) or any((('關', id(r_)) not in w.用 for r_ in b.關係)):
        return (None, {'拒': '資訊守恆：有格沒用到', '值': v})
    return (v, {'工具': w.工具, '步': w.步})
