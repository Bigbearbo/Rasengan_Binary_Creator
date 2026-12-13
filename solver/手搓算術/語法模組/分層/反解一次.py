# -*- coding: utf-8 -*-
import re
from 分層 import 方程反推 as EQ
from 分層 import 帳 as 帳體
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
呼, _切, _印 = (EQ.呼, EQ._切, EQ._印)
import sys as _sys
差額左 = '--不要C反解差額左' not in _sys.argv
背景開 = '--不要C背景行' not in _sys.argv
允許 = {'have', 'count', 'rate'}
_略 = {'ask', '參考算法'}
_不合字 = re.compile('\\b(more|less|fewer|left|remain|remaining|remains|difference|differ|each|per|than|average|mean|percent|percentage|ratio|times|twice|half|cost|costs|spend|spent|pay|earn|earns)\\b', re.I)

class 拒(Exception):
    pass

def _讀(lines):
    out = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            out.append((raw, None, ''))
            continue
        out.append((raw, _標(t, raw) if isinstance(t, 呼) else None, raw[k:]))
    return out

def _標(x, raw):
    if _N is None or not _說式包.開:
        return x
    if isinstance(x, 呼):
        return 呼(x.名, [_標(a, raw) for a in x])
    if type(x) is str and Z.是數(x):
        推, 樹 = _N.推出查(raw, x)
        if 推:
            return _N.推字(x, 樹) if 樹 is not None else x
        return _N.句字(x, raw)
    return x

def _數值(a):
    return _N.數值(a) if _N is not None else Z.數值(a)
try:
    import 說式 as _說式包
    from 說式 import 數 as _N
except ImportError:
    _N = None

def 改寫(lines):
    行們 = _讀(lines)
    定義 = {}
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None or t.名 in _略:
            continue
        if t.名 == 'equation':
            raise 拒('反解一次：卡上已有 equation 行（交給方程反推）')
        if t.名 not in 允許:
            if 背景開 and (not any((Z.是數(a) or isinstance(a, 呼) for a in t))):
                continue
            raise 拒(f'反解一次：卡上有 {t.名} 行（只收擁有／計數／率）')
        位, 式 = (EQ._事實位(t), False)
        if 位 is None:
            位, 式 = (EQ._式子行位(t), True)
        if 位 is None:
            continue
        定義.setdefault(EQ._鍵(t, 位), []).append((i, 位, 式))
    多 = {kk: v for kk, v in 定義.items() if len(v) >= 2}
    if not 多:
        raise 拒('反解一次：沒有同一格寫兩次')
    if any((len(v) > 2 for v in 多.values())):
        raise 拒('反解一次：同一格寫了三次以上')
    if any((not (v[0][2] or v[1][2]) for v in 多.values())):
        raise 拒('反解一次：同一格兩筆都是常數')
    改 = {(v[0] if 差額左 and v[0][2] and (not v[1][2]) else v[1])[0]: (v[0] if 差額左 and v[0][2] and (not v[1][2]) else v[1])[1] for v in 多.values()}
    新, 記 = ([], [])
    for i, (raw, t, 尾) in enumerate(行們):
        if i not in 改:
            新.append(raw)
            continue
        位 = 改[i]
        ref = 呼(t.名, list(t))
        ref[位] = '?'
        s = f'equation({_印(ref)}, {_印(t[位])})'
        新.append(s + 尾)
        記.append({'約束': s, '從': raw[:120]})
    return (新, 記)

def _事實(t):
    if t.名 != 'have' or EQ._事實位(t) != 2 or len(t) < 3:
        return None
    return (EQ._格(t[0]), EQ._格(t[1]), EQ._格(t[3]) if len(t) > 3 else '-', _數值(t[2]))
列表開 = '--不要C並列列表' not in _sys.argv
時點開 = '--不要C時點合計' not in _sys.argv
動詞開 = '--不要C反解動詞' not in _sys.argv
_關係單位 = {'times', 'time', 'whole'}
_數字 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
_時段 = re.compile('\\b(?:in|over|for|during|across)\\s+(?:the\\s+|those\\s+|these\\s+)?(two|three|four|five|six|seven|eight|nine|ten|\\d+)\\s+(day|days|week|weeks|month|months|year|years|hour|hours|night|nights|game|games|session|sessions)\\b', re.I)
_兩段 = re.compile('\\bboth\\s+(day|days|week|weeks|month|months|year|years|night|nights|game|games)\\b', re.I)

def _列(s):
    s = str(s).strip()
    if not (s.startswith('[') and s.endswith(']')):
        return [EQ._格(s)]
    return [EQ._格(x) for x in s[1:-1].split(',') if x.strip()]

def _列表合計(Q, U, 事實):
    主們, 單位們 = (_列(Q[0]), _列(Q[1]))
    if len(主們) * len(單位們) < 2 or (len(主們) < 2 and len(單位們) < 2) or str(Q[0]).strip() == '所求':
        return None
    if len(set(主們)) != len(主們) or len(set(單位們)) != len(單位們):
        return {'status': '拒', 'reason': '反解一次：列表合計：列表有重複'}
    from 分層 import 圈
    for a in 單位們:
        for b in 單位們:
            if a != b and 圈.是子集(a, b):
                return {'status': '拒', 'reason': f'反解一次：列表合計：{a} 是 {b} 的子集（怕重算）'}
    量 = [f for f in 事實 if f[1] not in _關係單位]
    份 = []
    for o in 主們:
        for u in 單位們:
            c = [f for f in 量 if f[0] == o and f[1] == u]
            if len(c) != 1:
                return {'status': '拒', 'reason': f'反解一次：列表合計：{o}／{u} 有 {len(c)} 筆'}
            份 += c
    if len(份) != len(量):
        return {'status': '拒', 'reason': '反解一次：列表合計：有事實沒加進去'}
    return 份量.成(份量.合計((f[3] for f in 份)), 並列合計='列表')

def _時點合計(主, U, 句, 事實):
    m = _時段.search(句)
    if m:
        w = m.group(1).lower()
        N = _數字.get(w) or (int(w) if w.isdigit() else 0)
    elif _兩段.search(句):
        N = 2
    else:
        return None
    if N < 2 or any((f[1] != U for f in 事實)):
        return None
    主們 = {f[0] for f in 事實}
    if len(主們) != 1:
        return None
    o = next(iter(主們))
    if 主 == '所求':
        if not re.search('\\b' + re.escape(o) + '\\b', 句, re.I):
            return None
    elif 主 != o:
        return None
    標們 = [str(f[2]).strip().lower() for f in 事實]
    if any((t in ('-', '', '—') for t in 標們)) or len(set(標們)) != len(標們):
        return None
    if len(標們) != N:
        return {'status': '拒', 'reason': f'反解一次：時點合計：問句說 {N} 段、卡上 {len(標們)} 個時點'}
    return 份量.成(份量.合計((f[3] for f in 事實)), 並列合計='時點')

def 並列合計(lines):
    行們 = [(t, 尾) for _, t, 尾 in _讀(lines) if t is not None]
    asks = [(t, 尾) for t, 尾 in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, 尾 = (asks[0][0][0], asks[0][1])
    m = re.search('"([^"]*)"', 尾)
    句 = m.group(1) if m else ''
    if not isinstance(Q, 呼) or Q.名 != 'have' or EQ._引用位(Q) != 2 or (not 句) or _不合字.search(句):
        return None
    主, U = (EQ._格(Q[0]), EQ._格(Q[1]))
    事實 = []
    for t, _ in 行們:
        if t.名 in _略 or t.名 == 'equation':
            continue
        f = _事實(t)
        if f is None:
            if any((Z.是數(a) or isinstance(a, 呼) for a in t)):
                return None
            continue
        事實.append(f)
    if len(事實) < 2:
        return None
    if 列表開 and (r := _列表合計(Q, U, 事實)) is not None:
        return r
    if 時點開 and (r := _時點合計(主, U, 句, 事實)) is not None:
        return r
    份 = []
    主們 = sorted({f[0] for f in 事實}, key=len, reverse=True)
    字, 剩, 列 = (主.split(), 主.split(), [])
    while 剩:
        hit = next((o for o in 主們 if 剩[:len(o.split())] == o.split()), None)
        if hit is None:
            break
        列.append(hit)
        剩 = 剩[len(hit.split()):]
    if not 剩 and len(列) >= 2 and (len(set(列)) == len(列)) and (len(字) > 1):
        for o in 列:
            c = [f for f in 事實 if f[0] == o and f[1] == U]
            if len(c) != 1:
                return None
            份 += c
        種 = '並列主人'
    else:
        from 分層 import 圈
        c = [f for f in 事實 if f[0] == 主]
        if len(c) < 2 or any((f[1] == U for f in c)):
            return None
        if not all((圈.是子集(f[1], U) for f in c)):
            return None
        for a in c:
            for b in c:
                if a is not b and (a[1] == b[1] or 圈.是子集(a[1], b[1])):
                    return {'status': '拒', 'reason': '反解一次：並列合計：有兩份單位互為子集（怕重算）'}
        份 = c
        種 = '上位詞'
    if len(份) != len(事實):
        return {'status': '拒', 'reason': '反解一次：並列合計：有事實沒加進去'}
    return 份量.成(份量.合計((f[3] for f in 份)), 並列合計=種)
_多字 = re.compile('\\b(more|fewer|less)\\b', re.I)
_差禁 = re.compile('\\b(each|per|average|mean|total|altogether|combined|percent|percentage|times|twice|half)\\b', re.I)

def 差多(lines):
    行們 = [(t, 尾) for _, t, 尾 in _讀(lines) if t is not None]
    asks = [(t, 尾) for t, 尾 in 行們 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, 尾 = (asks[0][0][0], asks[0][1])
    m = re.search('"([^"]*)"', 尾)
    句 = m.group(1) if m else ''
    if not isinstance(Q, 呼) or Q.名 != 'more' or len(Q) != 4 or (str(Q[3]).strip() != '?') or (not 句):
        return None
    if not _多字.search(句) or _差禁.search(句):
        return None
    甲, 乙, U = (EQ._格(Q[0]), EQ._格(Q[1]), EQ._格(Q[2]))
    值 = {}
    for t, 尾2 in 行們:
        if t.名 in _略 or t.名 == 'equation':
            continue
        f = _事實(t)
        if f is None:
            if any((Z.是數(a) or isinstance(a, 呼) for a in t)):
                return {'status': '拒', 'reason': '反解一次：差多：還有不是單純擁有的有數行'}
            continue
        if f[1] == U and f[0] in (甲, 乙):
            if f[0] in 值:
                return {'status': '拒', 'reason': f'反解一次：差多：{f[0]} 有兩筆'}
            值[f[0]] = f[3]
        elif '"' in 尾2:
            return {'status': '拒', 'reason': f'反解一次：差多：{_印(t)} 沒用到'}
    if set(值) != {甲, 乙}:
        return None
    少 = bool(re.search('\\b(fewer|less)\\b', 句, re.I)) and (not re.search('\\bmore\\b', 句, re.I))
    a, b = (乙, 甲) if 少 else (甲, 乙)
    vs = 份量.差(值[a], 值[b])
    if vs[0] <= 0:
        return {'status': '拒', 'reason': '反解一次：差多：差不是正數'}
    return 份量.成(vs, 差多=f'{a} − {b}')
時平開 = '--不要C時點平均' not in _sys.argv
合份開 = '--不要C合併每份' not in _sys.argv
差率開 = '--不要C差多率' not in _sys.argv
標籤開 = '--不要C動詞標籤' not in _sys.argv
群開 = '--不要C群體合計' not in _sys.argv
損剩開 = '--不要C損失後剩' not in _sys.argv
_平均 = re.compile('\\b(average|mean)\\b', re.I)
_平均禁 = re.compile('\\b(more|less|fewer|left|remain|remaining|difference|than|total|altogether|percent|percentage|times|twice|half)\\b', re.I)
_合字 = re.compile('\\b(combine|combined|together|altogether|in total|in all|pool|pooled|put all)\\b', re.I)
_合禁 = re.compile('\\b(more|less|fewer|left|remain|remaining|difference|than|average|mean|percent|percentage|times|twice|half|spend|spent|cost|costs|pay|earn|earns|keep|kept|give away|gave away)\\b', re.I)

def _有數行們(lines):
    行們 = [(t, 尾) for _, t, 尾 in _讀(lines) if t is not None]
    asks = [(t, 尾) for t, 尾 in 行們 if t.名 == 'ask']
    有 = [(t, 尾) for t, 尾 in 行們 if t.名 not in _略 and t.名 != 'equation' and any((Z.是數(a) or isinstance(a, 呼) for a in t))]
    return (asks, 有)

def _問(尾):
    m = re.search('"([^"]*)"', 尾)
    return m.group(1) if m else ''

def _段(句):
    ms = list(re.finditer('\\b(what|how|which)\\b', 句, re.I))
    return 句[ms[-1].start():] if ms else 句

def 時點平均(lines):
    asks, 有 = _有數行們(lines)
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, 句 = (asks[0][0][0], _問(asks[0][1]))
    if not isinstance(Q, 呼) or Q.名 not in ('average', 'rate') or len(Q) != 4 or (str(Q[2]).strip() != '?') or (not 句):
        return None
    if not _平均.search(_段(句)) or _平均禁.search(_段(句)):
        return None
    主, U, 每 = (EQ._格(Q[0]), EQ._格(Q[1]), EQ._格(Q[3]))
    每字 = re.compile('\\b' + re.escape(每) + 's?\\b', re.I)
    個數, 份 = ([], [])
    for t, _ in 有:
        if t.名 != 'have' or EQ._事實位(t) != 2 or len(t) < 3:
            return {'status': '拒', 'reason': f'反解一次：時點平均：{_印(t)[:40]} 不是單純擁有'}
        o, u, tg = (EQ._格(t[0]), EQ._格(t[1]), EQ._格(t[3]) if len(t) > 3 else '-')
        if u == 每:
            個數.append(t)
        elif u == U and (o == 主 or 主 in ('-', '所求')) and 每字.search(tg):
            份.append((o, tg, _數值(t[2])))
        else:
            return {'status': '拒', 'reason': f'反解一次：時點平均：{_印(t)[:40]} 沒用到'}
    if len(個數) != 1 or len(份) < 2:
        return None
    N = _數值(個數[0][2])
    if len({o for o, _, _ in 份}) != 1 or len({tg for _, tg, _ in 份}) != len(份):
        return {'status': '拒', 'reason': '反解一次：時點平均：主人不只一個或時點重複'}
    if N != len(份):
        return {'status': '拒', 'reason': f'反解一次：時點平均：個數 {EQ._分(N)}、時點 {len(份)} 筆'}
    vs = 份量.平均((v for _, _, v in 份), N)
    if vs is None:
        return {'status': '拒', 'reason': '反解一次：時點平均：總量不是正數'}
    return 份量.成(vs, 時點平均=每)

def 合併每份(lines):
    asks, 有 = _有數行們(lines)
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, 句 = (asks[0][0][0], _問(asks[0][1]))
    if not isinstance(Q, 呼) or Q.名 != 'count' or len(Q) != 2 or (str(Q[1]).strip() != '?') or (not 句):
        return None
    if not _合字.search(句) or _合禁.search(_段(句)) or (not re.search('\\beach\\b', _段(句), re.I)):
        return None
    X = Z.單數(EQ._格(Q[0]))
    率, 份 = ([], [])
    for t, _ in 有:
        if t.名 == 'rate' and len(t) == 4 and (Z.單數(EQ._格(t[0])) == X) and (Z.單數(EQ._格(t[3])) == X) and Z.是數(t[2]):
            率.append(t)
        elif t.名 == 'have' and EQ._事實位(t) == 2 and (len(t) >= 3):
            份.append((EQ._格(t[0]), Z.單數(EQ._格(t[1])), _數值(t[2])))
        else:
            return None
    if len(率) != 1 or len(份) < 2:
        return None
    U, v = (Z.單數(EQ._格(率[0][1])), _數值(率[0][2]))
    if any((u != U for _, u, _ in 份)):
        return {'status': '拒', 'reason': '反解一次：合併每份：有一份單位不同'}
    主們 = [o for o, _, _ in 份]
    if len(set(主們)) != len(主們) or any((re.search('\\b(and|total|all|together|combined)\\b', o) or o in ('-', '所求') for o in 主們)):
        return {'status': '拒', 'reason': '反解一次：合併每份：主人重複或像合計（怕重算）'}
    vs = 份量.每份((n for _, _, n in 份), v, 整數=True)
    if vs is None:
        return {'status': '拒', 'reason': '反解一次：合併每份：分不完（多半讀錯份數）'}
    return 份量.成(vs, 合併每份=X)
_每說 = '\\b(?:per|each|every|a|an)\\s+{}s?\\b'

def 差多率(lines, 結):
    asks, 有 = _有數行們(lines)
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, 句 = (asks[0][0][0], _問(asks[0][1]))
    if not isinstance(Q, 呼) or Q.名 not in ('rate', 'have') or len(Q) < 3 or (str(Q[2]).strip() != '?') or (not 句):
        return None
    if EQ._格(Q[0]) not in ('-', '所求'):
        return None
    U = EQ._格(Q[1])
    每 = EQ._格(Q[3]) if Q.名 == 'rate' and len(Q) > 3 else None
    句2 = re.sub(_每說.format(re.escape(每)), ' ', _段(句), flags=re.I) if 每 else _段(句)
    if not _多字.search(句2) or _差禁.search(句2) or (not re.search('\\bthan\\b', 句2, re.I)):
        return None
    if any((t.名 != Q.名 or EQ._格(t[1]) != U or (每 and (len(t) < 4 or EQ._格(t[3]) != 每)) or (EQ._事實位(t) != 2) for t, _ in 有)):
        return None
    文 = ' ' + re.sub("[^a-z0-9' ]+", ' ', 句2.lower()) + ' '
    mt = list(re.finditer('\\bthan\\b', 文))[-1]
    位 = {}
    for t, _ in 有:
        o = EQ._格(t[0])
        ps = [m.start() for m in re.finditer('(?<![a-z])' + re.escape(o) + "(?:'s?)?(?![a-z])", 文)]
        if ps:
            位.setdefault(o, []).append((ps, t))
    後 = [(min((p for p in ps if p > mt.start())), o) for o, xs in 位.items() for ps, _ in xs[:1] if any((p > mt.start() for p in ps))]
    if not 後:
        return None
    pB, 乙 = min(後)
    if pB - mt.end() > 25:
        return None
    前 = {o for o, xs in 位.items() for ps, _ in xs[:1] if o != 乙 and any((p < mt.start() for p in ps))}
    if len(前) != 1:
        return None
    甲 = next(iter(前))
    if len(位[甲]) != 1 or len(位[乙]) != 1:
        return {'status': '拒', 'reason': '反解一次：差多率：一邊不只一筆'}
    a, b = (位[甲][0][1], 位[乙][0][1])
    用 = set(結.get('解', {})) | set(結.get('方程用到', set()))
    for t, _ in 有:
        if t is a or t is b:
            continue
        if EQ._鍵(t, 2) not in 用:
            return {'status': '拒', 'reason': f'反解一次：差多率：{_印(t)[:40]} 沒用到'}
    va, vb = (_數值(a[2]), _數值(b[2]))
    少 = bool(re.search('\\b(fewer|less)\\b', 句2, re.I)) and (not re.search('\\bmore\\b', 句2, re.I))
    vs, x, y = (份量.差(vb, va), 乙, 甲) if 少 else (份量.差(va, vb), 甲, 乙)
    if vs[0] <= 0:
        return {'status': '拒', 'reason': '反解一次：差多率：差不是正數'}
    return 份量.成(vs, 差多率=f'{x} − {y}')

def 答(lines, 試們=(), 帶式=False):
    _走動詞 = False
    try:
        try:
            新, 記 = 改寫(list(lines))
        except 拒 as e0:
            n0 = None
            if 群開 and '沒有同一格寫兩次' in str(e0):
                from 分層 import 群體合計方程 as _QG
                n0 = _QG.補行(list(lines))
            if n0 is None:
                raise
            新, 記 = 改寫(n0)
    except 拒 as e:
        if not (動詞開 and '只收擁有' in str(e)):
            return {'status': '拒', 'reason': str(e)}
        if not 標籤開:
            for _, t, _ in _讀(lines):
                if t is not None and t.名 not in 允許 | _略 | {'equation'} and (len(t) >= 4) and (str(t[3]).strip() in ('-', '', '—')):
                    return {'status': '拒', 'reason': f'{e}；{t.名} 第 4 格是 -，正規後動詞名會丟'}
        try:
            from 分層 import 動詞量 as _V
            新, 記 = 改寫(_V.正規(list(lines), 保留動詞名=標籤開)[0])
            _走動詞 = True
        except 拒 as e2:
            return {'status': '拒', 'reason': f'{e}；動詞量正規後：{e2}'}
        except Exception as e2:
            return {'status': '拒', 'reason': f'{e}；動詞量正規例外 {type(e2).__name__}'}
    左差 = [('差多', lambda ls: 差多(ls) or {'status': '拒', 'reason': '差多：不適用'}, '全')] if 差額左 else []
    九 = []
    if 時平開:
        九.append(('時點平均', lambda ls: 時點平均(ls) or {'status': '拒', 'reason': '時點平均：不適用'}, '全'))
    if 合份開:
        九.append(('合併每份', lambda ls: 合併每份(ls) or {'status': '拒', 'reason': '合併每份：不適用'}, '全'))
    if 差率開:

        def _差率(ls):
            try:
                結 = EQ.展開(list(新))
            except Exception:
                return {'status': '拒', 'reason': '差多率：展開不了'}
            return 差多率(ls, 結) or {'status': '拒', 'reason': '差多率：不適用'}
        九.append(('差多率', _差率, '全'))
    if 損剩開:
        from 分層 import 損失後剩 as _QL
        九.append(('損失後剩', lambda ls: _QL.答(ls) or {'status': '拒', 'reason': '損失後剩：不適用'}, '全'))
    if 群開:
        try:
            EQ.展開(list(新))
        except Exception as e3:
            if '解不唯一' in str(e3):
                from 分層 import 群體合計方程 as _QG
                from 分層 import 動詞量 as _V2
                基 = _V2.正規(list(lines), 保留動詞名=標籤開)[0] if _走動詞 else list(lines)
                n = _QG.補行(基)
                if n is not None:
                    try:
                        新, 記 = 改寫(n)
                    except 拒:
                        pass
    全試 = list(試們) + [('並列合計', lambda ls: 並列合計(ls) or {'status': '拒', 'reason': '並列合計：不適用'}, '全')] + 左差 + 九
    if 標籤開 and _走動詞:
        from 分層 import 問句點名標籤 as _QT
        try:
            _結 = EQ.展開(list(新))
        except Exception:
            _結 = None
        _舊擋 = any((t is not None and t.名 not in 允許 | _略 | {'equation'} and (len(t) >= 4) and (str(t[3]).strip() in ('-', '', '—')) for _, t, _ in _讀(lines)))

        def _包(f):

            def g(ls):
                n = _QT.篩(list(ls), _結) if _結 is not None else None
                if n is None and _舊擋:
                    return {'status': '拒', 'reason': '動詞標籤：第 4 格是 - 的動詞，問句沒點名哪一筆'}
                return f(n if n is not None else ls)
            return g
        全試 = [(名, _包(f), 種) for 名, f, 種 in 全試]
    r = EQ.答(新, 全試, 帶式=帶式)
    if r.get('status') != 'ok':
        return dict(r, reason='反解一次：' + str(r.get('reason', '')), 反解一次=記)
    return dict(r, 式='反解一次＋' + str(r.get('式', '')), 反解一次=記)
