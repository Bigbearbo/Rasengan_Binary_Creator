# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 分層 import 兩層組式 as Z
from 分層 import 帳 as 帳體
呼, _切, _印 = (Z.呼, Z._切, Z._印)
_運算 = {'add', 'sub', 'mul', 'div', 'neg'}
_略 = {'ask', '參考算法'}
_未知字 = {'?', '？', 'x'}

class 拒(Exception):
    pass

def _平(a):
    return isinstance(a, 呼) is False and isinstance(a, list) is False

def _格(a):
    s = str(a).strip().lower()
    return Z.單數(s) if re.search('[a-z]', s) else s

def _引用位(x):
    if not isinstance(x, 呼) or x.名 in _運算 or x.名 in ('equation', 'ask') or (len(x) < 2):
        return None
    if not all((_平(a) for a in x)):
        return None
    位 = [i for i, a in enumerate(x) if str(a).strip().lower() in _未知字]
    return 位[0] if len(位) == 1 else None

def _鍵(t, 位):
    return (t.名, 位) + tuple(('?' if i == 位 else _格(a) for i, a in enumerate(t)))

def _事實位(t):
    if not isinstance(t, 呼) or t.名 in _略 or t.名 in _運算 or (t.名 == 'equation') or (not all((_平(a) for a in t))):
        return None
    位 = [i for i, a in enumerate(t) if Z.是數(a)]
    return 位[0] if len(位) == 1 else None

def _式子行位(t):
    if not isinstance(t, 呼) or t.名 in _略 or t.名 in _運算 or (t.名 == 'equation'):
        return None
    位 = [i for i, a in enumerate(t) if isinstance(a, 呼)]
    if len(位) != 1 or not all((_平(a) for i, a in enumerate(t) if i != 位[0])):
        return None
    a = t[位[0]]
    return 位[0] if a.名 in _運算 or _引用位(a) is not None else None
_式, _加, _倍, _常 = (帳體.一次式, 帳體.加, 帳體.倍, 帳體.是常數)

def _式帶(c=F(0), 變=None):
    d = {None: c if isinstance(c, F) else F(c)}
    d.update({k: x if isinstance(x, F) else F(x) for k, x in (變 or {}).items()})
    return d

def 展開(lines, 帶式=False):
    if 帶式:
        from 分層.底層 import 字面, 字面式

        def 數值(a):
            v = Z.數值(a)
            return 字面(v, 字面式(v))
        式造 = _式帶
    else:
        數值, 式造 = (Z.數值, _式)
        if _說開():
            from 說式 import 數 as _N
            _N.推出新卡(lines)

            def 數值(a):
                return _N.數值(_N.句字(str(a).strip(), 當前行[0]))
    當前行 = ['']

    def 一係數():
        if _說開() and (not 帶式) and ('--不要S十二係數常' not in __import__('sys').argv):
            from 說式 import 數 as _N
            return _N.常數(1, '一')
        return F(1)
    行們 = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            行們.append((raw, None, ''))
            continue
        行們.append((raw, t if isinstance(t, 呼) else None, raw[k:]))
    if not any((t is not None and t.名 == 'equation' for _, t, _ in 行們)):
        raise 拒('方程反推：卡上沒有 equation 行')
    已知 = {}
    for raw, t, 尾 in 行們:
        位 = _事實位(t)
        if 位 is None:
            continue
        當前行[0] = raw
        kk = _鍵(t, 位)
        v = 數值(t[位])
        if kk in 已知 and 已知[kk] != v:
            raise 拒(f'方程反推：{t.名} 同一個量寫了兩個值')
        已知[kk] = v
    未知序 = []
    原引用 = {}
    方程用到 = set()

    def 量(x):
        if not isinstance(x, 呼):
            if Z.是數(x):
                return 式造(數值(x))
            raise 拒(f'方程反推：不是數也不是引用（{str(x)[:30]}）')
        位 = _引用位(x)
        if 位 is not None:
            kk = _鍵(x, 位)
            if kk in 已知:
                方程用到.add(kk)
                return 式造(已知[kk])
            if kk not in 未知序:
                未知序.append(kk)
            原引用.setdefault(kk, x)
            return 式造(0, {kk: 一係數()})
        if x.名 not in _運算 or not len(x):
            raise 拒(f'方程反推：不認得的函數 {x.名}')
        vs = [量(a) for a in x]
        if x.名 == 'neg':
            return _倍(vs[0], F(-1))
        if x.名 == 'add':
            r = 式造()
            for v in vs:
                r = _加(r, v)
            return r
        if x.名 == 'sub':
            r = vs[0]
            for v in vs[1:]:
                r = _加(r, v, -1)
            return r
        if x.名 == 'mul':
            r = 式造(1)
            for v in vs:
                if not _常(r) and (not _常(v)):
                    raise 拒('方程反推：未知乘未知（不是一次式）')
                r = _倍(r, v[None]) if _常(v) else _倍(v, r[None])
            return r
        r = vs[0]
        for v in vs[1:]:
            if not _常(v) or v[None] == 0:
                raise 拒('方程反推：除以未知或 0')
            r = _倍(r, 1 / v[None])
        return r
    方程 = []
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None:
            continue
        當前行[0] = raw
        if t.名 == 'equation':
            if len(t) != 2:
                raise 拒('方程反推：equation 不是兩邊')
            左, 右 = (t[0], t[1])
            位 = _引用位(左)
            方程.append((i, 量(左), 量(右), _鍵(左, 位) if 位 is not None else None, 左 if 位 is not None else None))
            continue
        位 = _式子行位(t)
        if 位 is not None:
            kk = _鍵(t, 位)
            ref = 呼(t.名, list(t))
            ref[位] = '?'
            l式 = 式造(已知[kk]) if kk in 已知 else 式造(0, {kk: 一係數()})
            if kk not in 已知 and kk not in 未知序:
                未知序.append(kk)
            方程.append((i, l式, 量(t[位]), kk, ref))
    if not 未知序:
        raise 拒('方程反推：沒有未知')
    列 = []
    for _, 左, 右, _, _ in 方程:
        d = _加(左, 右, -1)
        列.append(([d.get(k, F(0)) for k in 未知序], -d[None]))
    n = len(未知序)
    A = [list(r) + [b] for r, b in 列]
    主元 = 帳體.消去(A, n)
    piv, r = (list(主元), len(主元))
    for i in range(r, len(A)):
        if A[i][n] != 0:
            raise 拒('方程反推：方程互相矛盾')
    if len(piv) < n:
        缺 = [未知序[c] for c in range(n) if c not in piv]
        raise 拒(f"方程反推：解不唯一（{'/'.join((str(x) for x in 缺[0][2:4]))} 定不出來）")
    解 = {未知序[c]: A[i][n] for i, c in enumerate(piv)}

    def 行字(ref, v, 尾):
        t2 = 呼(ref.名, list(ref))
        位 = _引用位(t2)
        t2[位] = _分(v)
        if _說開():
            from 說式 import 數 as _N
            _N.登記推出(_印(t2), _分(v), v)
        return _印(t2) + 尾
    左寫 = set()
    全, 左行, 紀錄 = ([], [], [])
    方程行 = {i: (kk, ref) for i, _, _, kk, ref in 方程}
    for i, (raw, t, 尾) in enumerate(行們):
        if i not in 方程行:
            全.append(raw)
            左行.append(raw)
            continue
        kk, ref = 方程行[i]
        if kk is None or kk in 已知 or kk in 左寫:
            continue
        v = 解[kk]
        s = 行字(ref, v, 尾)
        全.append(s)
        左行.append(s)
        左寫.add(kk)
        紀錄.append({'量': '/'.join((str(x) for x in kk[2:] if x != '?')), '值': _分(v), '從': raw[:120]})
    for kk, v in 解.items():
        if kk in 左寫:
            continue
        ref = 原引用.get(kk)
        if ref is None:
            raise 拒('方程反推：中間人找不到原引用')
        全.insert(len(全) - (1 if 全 and str(全[-1]).lstrip().startswith('ask(') else 0), 行字(ref, v, '.'))
        紀錄.append({'量': '/'.join((str(x) for x in kk[2:] if x != '?')), '值': _分(v), '從': '（中間人，只在右邊出現）'})
    結 = {'全': 全, '左': 左行, '紀錄': 紀錄, '解': 解, '已知': 已知, '方程用到': 方程用到}
    if 帶式:
        結['解式'] = {kk: getattr(v, 's', None) or 字面式(v) for kk, v in 解.items()}
    return 結
_合計字 = re.compile('\\b(total|totals|altogether|combined|in all|all together|together|sum)\\b', re.I)
_平均字 = re.compile('\\baverage\\b', re.I)
_不合字 = re.compile('\\b(more|less|fewer|left|remain|remaining|remains|difference|differ|each|per|than|change|spend|spent|cost|costs|earn|earns|profit|save|need|needs|percent|percentage|ratio|times)\\b', re.I)
_群主 = {'-', '所求', '—', 'all', 'they', 'them', 'total'}

def 具名合計(lines, 結):
    行 = []
    原行 = {}
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            return None
        if isinstance(t, 呼):
            行.append((t, raw[k:]))
            原行[id(t)] = raw
    asks = [(t, 尾) for t, 尾 in 行 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1:
        return None
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    m = re.search('"([^"]*)"', Q尾)
    句 = m.group(1) if m else ''
    位 = _引用位(Q)
    if 位 is None or not 句:
        return None
    平均 = bool(_平均字.search(句))
    if 平均:
        if Q.名 != 'rate' or len(Q) < 4 or 位 != 2:
            return None
        群, U, 每 = (_格(Q[0]), _格(Q[1]), _格(Q[3]))
        N = [Z.數值(t[2]) for t, _ in 行 if t.名 == 'have' and len(t) >= 3 and (_格(t[0]) == 群) and (_格(t[1]) == 每) and Z.是數(t[2])]
        if len(N) != 1:
            return None
        謂, 標 = ('have', None)
    else:
        if not _合計字.search(句) or _不合字.search(句) or 位 != 2 or (len(Q) < 3):
            return None
        if _格(Q[0]) not in _群主:
            return None
        謂, U = (Q.名, _格(Q[1]))
        標 = _格(Q[3]) if len(Q) > 3 else '-'
        if 標 in ('現在', '起', '末'):
            標 = None
    份, 計數, 其他 = ([], [], [])
    for t, 尾 in 行:
        if t.名 in ('ask', 'equation') or '常識' in 尾:
            continue
        fp = _事實位(t)
        有數 = fp is not None or any((isinstance(a, 呼) for a in t))
        if not 有數:
            continue
        if fp is None:
            return {'status': '拒', 'reason': '方程反推：具名合計：還有沒解開的式子行'}
        if t.名 not in ('have', 'count'):
            return {'status': '拒', 'reason': f'方程反推：具名合計：卡上有 {t.名} 行（不是單純的各份）'}
        if t.名 == 'have' and fp == 2 and (len(t) >= 3) and (_格(t[1]) == U) and (標 is None or _格(t[3] if len(t) > 3 else '-') == 標):
            份.append(t)
        else:
            其他.append(t)
    if len(份) < 2:
        return None
    for t in 份:
        主, tg = (str(t[0]).lower(), str(t[3]).lower() if len(t) > 3 else '')
        if ' and ' in 主 or re.search('\\b(combined|together|total|altogether|all)\\b', 主 + ' ' + tg):
            return {'status': '拒', 'reason': '方程反推：具名合計：有一份像是合計（怕重算）'}
    值 = [Z.數值(t[2]) for t in 份]
    s = sum(值, F(0))
    if any((v == s - v for v in 值)):
        return {'status': '拒', 'reason': '方程反推：具名合計：有一份等於其他份的和（怕重算）'}
    用到 = set()
    for kk in 結['已知']:
        用到.add(kk)
    for t in 其他:
        fp = _事實位(t)
        kk = _鍵(t, fp)
        if Z.數值(t[fp]) == len(份):
            continue
        if 平均 and t.名 == 'have' and (_格(t[0]) == 群) and (_格(t[1]) == 每):
            continue
        if kk not in 結.get('方程用到', set()):
            return {'status': '拒', 'reason': f'方程反推：具名合計：{_印(t)} 沒用到'}
    if 平均:
        if N[0] != len(份):
            return {'status': '拒', 'reason': '方程反推：平均：份數和人數對不上'}
        v = s / N[0]
        r = {'status': 'ok', 'value': _分(v), '式': f"div(add({', '.join((_分(x) for x in 值))}), {_分(N[0])})", '具名合計': '平均'}
        if _說開():
            from 說式 import 數 as _N
            人 = next((t for t, _ in 行 if t.名 == 'have' and len(t) >= 3 and (_格(t[0]) == 群) and (_格(t[1]) == 每) and Z.是數(t[2])))
            v說 = sum((_說值(t[2], 原行[id(t)]) for t in 份), F(0)) / _說值(人[2], 原行[id(人)])
            return _N.交(r, list(lines), v說)
        return r
    r = {'status': 'ok', 'value': _分(s), '式': f"add({', '.join((_分(x) for x in 值))})", '具名合計': '合計'}
    if _說開():
        from 說式 import 數 as _N
        return _N.交(r, list(lines), sum((_說值(t[2], 原行[id(t)]) for t in 份), F(0)))
    return r

def _說值(字, 行):
    from 說式 import 數 as _N
    return _N.數值(_N.句字(str(字).strip(), 行))

def 答(lines, 試們, 帶式=False):
    if not _說開():
        return _答(lines, 試們, 帶式)
    from 說式 import 數 as _N
    _N.推出行開始(lines)
    try:
        return _答(lines, 試們, 帶式)
    finally:
        _N.推出行結束()

def _說開():
    try:
        import 說式
        return 說式.開
    except ImportError:
        return False

def _答(lines, 試們, 帶式):
    try:
        結 = 展開(list(lines), 帶式=帶式)
    except 拒 as e:
        return _聯立(lines, 試們, {'status': '拒', 'reason': str(e)}, True, 帶式)
    出 = []
    本 = 所求解(結['全'], 結)
    if 本 is not None:
        r0 = {'status': 'ok', 'value': _分(本[0]), '式': f'解方程得 {本[1]}', **({'前序': 結['解式'][本[2]]} if 帶式 else {})}
        if _說開():
            from 說式 import 數 as _N
            if isinstance(本[0], _N.說數):
                r0 = _N.交(r0, [str(l) for l in list(lines) + list(結['全'])], 本[0], 格式=_分)
        出.append(('所求就是解出的量', r0))
    因 = []
    合 = 具名合計(結['全'], 結)
    if 合 is not None:
        if 合.get('status') == 'ok':
            出.append(('具名合計', 合))
        else:
            因.append(合['reason'][:40])
    for 名, f, 種 in 試們:
        try:
            r = f(list(結[種]))
        except Exception as e:
            因.append(f'{名}例外')
            continue
        if r.get('status') == 'ok':
            出.append((名 + ('（左）' if 種 == '左' else ''), r))
        else:
            因.append(str(r.get('reason', ''))[:40])
    if any((not n.endswith('（左）') for n, _ in 出)):
        出 = [(n, r) for n, r in 出 if not n.endswith('（左）')]
    if not 出:
        return _聯立(lines, 試們, {'status': '拒', 'reason': '方程反推後仍拒：' + '｜'.join(因[:3]), '反推': 結['紀錄']}, False, 帶式)
    值們 = set()
    for _, r in 出:
        try:
            值們.add(F(str(r['value'])))
        except Exception:
            return {'status': '拒', 'reason': '方程反推：答出的值不是數'}
    if len(值們) > 1:
        return {'status': '拒', 'reason': '方程反推：兩路答出不同值（' + '、'.join((f"{n}={r['value']}" for n, r in 出[:3])) + '）'}
    名, r = 出[0]
    帶 = {}
    if 帶式:
        帶 = {'內式': r.get('式', ''), '解式值': [[_分(結['解'][kk]), s] for kk, s in 結['解式'].items()], '已知值': [_分(v) for v in 結['已知'].values()]}
    return dict(r, 式=f"方程反推（{'；'.join((x['量'] + '=' + x['值'] for x in 結['紀錄'][:4]))}）＋{名}：{r.get('式', '')}", 反推=結['紀錄'], 展開後積木=名, **帶)

def _聯立(lines, 試們, 拒果, 展開失敗, 帶式):
    if 帶式:
        return 拒果
    from 分層 import 聯立基底 as _U
    if not _U.開:
        return 拒果
    r = _U.答(list(lines), 試們, 走乙=展開失敗)
    if r.get('status') == 'ok':
        return r
    return dict(拒果, 聯立基底=str(r.get('reason', ''))[:80])
_分 = Z._分

def 所求解(lines, 結):
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = _切(raw[:k])
        except Exception:
            continue
        if isinstance(t, 呼) and t.名 == 'ask' and (len(t) == 1):
            位 = _引用位(t[0])
            if 位 is None:
                return None
            kk = _鍵(t[0], 位)
            if kk in 結['解']:
                return (結['解'][kk], '/'.join((str(x) for x in kk[2:] if x != '?')), kk)
    return None
