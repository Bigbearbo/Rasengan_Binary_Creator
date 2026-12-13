# -*- coding: utf-8 -*-
import os as _os
import re
import sys as _sys
import importlib.util as _iu
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
from 分層 import 兩層組式 as Z
from 分層 import 份量算 as 份量
開 = '--不要聯立基底' not in _sys.argv

def _載基底():
    p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '聯立基底', '基底.py')
    spec = _iu.spec_from_file_location('分層_聯立基底_基底', p)
    m = _iu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
基底 = _載基底()
_比例詞 = {'subset', 'percent', 'percentage', 'fraction', 'scale', 'part', 'share', 'inverse', 'constant'}
_倍少 = re.compile('\\btimes\\s+(less|fewer|smaller|cheaper|lower|shorter|slower|lighter|younger)\\b', re.I)
_運算 = EQ._運算

class _非(Exception):
    pass

def _句(尾):
    m = re.search('"([^"]*)"', 尾 or '')
    return m.group(1) if m else ''

def _式(x):
    if not isinstance(x, EQ.呼):
        if Z.是數(x):
            return {None: Z.數值(x)}
        raise _非(f'不是數也不是引用（{str(x)[:30]}）')
    位 = EQ._引用位(x)
    if 位 is not None:
        return {None: F(0), EQ._鍵(x, 位): F(1)}
    if x.名 not in _運算 or not len(x):
        raise _非(f'不認得的函數 {x.名}')
    vs = [_式(a) for a in x]
    if x.名 == 'neg':
        return EQ._倍(vs[0], F(-1))
    if x.名 == 'add':
        r = {None: F(0)}
        for v in vs:
            r = EQ._加(r, v)
        return r
    if x.名 == 'sub':
        r = vs[0]
        for v in vs[1:]:
            r = EQ._加(r, v, -1)
        return r
    if x.名 == 'mul':
        r = {None: F(1)}
        for v in vs:
            if not EQ._常(r) and (not EQ._常(v)):
                raise _非('未知乘未知')
            r = EQ._倍(r, v[None]) if EQ._常(v) else EQ._倍(v, r[None])
        return r
    r = vs[0]
    for v in vs[1:]:
        if not EQ._常(v) or v[None] == 0:
            raise _非('除以未知或 0')
        r = EQ._倍(r, 1 / v[None])
    return r

def _值(x, 解):
    if not isinstance(x, EQ.呼):
        return Z.數值(x) if Z.是數(x) else None
    位 = EQ._引用位(x)
    if 位 is not None:
        return 解.get(EQ._鍵(x, 位))
    if x.名 not in _運算 or not len(x):
        return None
    vs = [_值(a, 解) for a in x]
    if any((v is None for v in vs)):
        return None
    if x.名 == 'neg':
        return -vs[0]
    if x.名 == 'add':
        return sum(vs, F(0))
    if x.名 == 'sub':
        return vs[0] - sum(vs[1:], F(0))
    if x.名 == 'mul':
        p = F(1)
        for v in vs:
            p *= v
        return p
    r = vs[0]
    for v in vs[1:]:
        if v == 0:
            return None
        r /= v
    return r

def _清單(s):
    s = str(s).strip()
    if not (s.startswith('[') and s.endswith(']')):
        return None
    return [a.strip() for a in s[1:-1].split(',') if a.strip()]

def _列(行們):
    rows, 資, 已知, 略 = ({}, {}, {}, [])
    有比例 = False
    n = 0

    def 收(係數式, i, 種):
        nonlocal n
        a = {k: v for k, v in 係數式.items() if k is not None and v != 0}
        b = -係數式.get(None, F(0))
        if not a:
            if b != 0:
                rows[f'r{n:03d}'] = ({}, b)
                資[f'r{n:03d}'] = (i, 種)
                n += 1
            return
        rows[f'r{n:03d}'] = (a, b)
        資[f'r{n:03d}'] = (i, 種)
        n += 1
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None or t.名 in EQ._略 or t.名 in _比例詞 or (t.名 in ('equation', 'ratio')):
            continue
        位 = EQ._事實位(t)
        if 位 is None:
            continue
        kk = EQ._鍵(t, 位)
        v = Z.數值(t[位])
        已知.setdefault(kk, v)
        收({None: -v, kk: F(1)}, i, '事實')
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None or t.名 in EQ._略 or t.名 in _比例詞:
            continue
        try:
            if t.名 == 'equation':
                if len(t) != 2:
                    raise _非('equation 不是兩邊')
                收(EQ._加(_式(t[0]), _式(t[1]), -1), i, '方程')
                continue
            if t.名 == 'ratio':
                名們, 份們 = (_清單(t[0]), _清單(t[1]) if len(t) > 1 else None)
                if not 名們 or not 份們 or len(名們) != len(份們) or (len(t) < 3) or (len(名們) < 2):
                    raise _非('ratio 讀不了')
                物 = EQ._格(t[2])
                份們 = [Z.數值(p) for p in 份們]
                if any((p <= 0 for p in 份們)):
                    raise _非('ratio 份數不是正數')
                鍵們 = []
                for 名 in 名們:
                    主 = EQ._格(名)
                    候 = {kk for kk in 已知 if kk[0] in ('have', 'count') and len(kk) >= 4 and (kk[2] == 主) and (kk[3] == 物)}
                    for _, t2, _ in 行們:
                        for kk in _引用鍵們(t2):
                            if kk[0] in ('have', 'count') and len(kk) >= 4 and (kk[2] == 主) and (kk[3] == 物):
                                候.add(kk)
                    if len(候) > 1:
                        raise _非('ratio 對到兩格')
                    鍵們.append(next(iter(候)) if 候 else ('have', 2, 主, 物, '?', '-'))
                for j in range(len(鍵們) - 1):
                    收({None: F(0), 鍵們[j]: 份們[j + 1], 鍵們[j + 1]: -份們[j]}, i, '比例')
                有比例 = True
                continue
            位 = EQ._式子行位(t)
            if 位 is not None:
                kk = EQ._鍵(t, 位)
                收(EQ._加({None: F(0), kk: F(1)}, _式(t[位]), -1), i, '式子行')
        except _非 as e:
            略.append((i, t, str(e)))
    return (rows, 資, 已知, 略, 有比例)

def _引用鍵們(x):
    out = []
    if isinstance(x, EQ.呼):
        位 = EQ._引用位(x)
        if 位 is not None and x.名 not in ('ask',):
            out.append(EQ._鍵(x, 位))
        for a in x:
            out.extend(_引用鍵們(a))
    return out

def _有限小數(v):
    d = F(v).denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1

def _讀(lines):
    out = []
    for l in lines:
        raw = str(l).strip()
        try:
            k = Z.T.J._body_end(raw)
            t = EQ._切(raw[:k])
        except Exception:
            out.append((raw, None, ''))
            continue
        out.append((raw, t if isinstance(t, EQ.呼) else None, raw[k:]))
    return out

def 解(lines):
    行們 = _讀(lines)
    rows, 資, 已知, 略, 有比例 = _列(行們)
    用的行 = {i for i, _ in 資.values()} | {i for i, _, _ in 略}
    for i in sorted(用的行):
        raw, t, 尾 = 行們[i]
        if t is not None and t.名 != 'ask' and _倍少.search(_句(尾)):
            return {'拒': f'聯立基底：「{_倍少.search(_句(尾)).group(0)}」有兩種讀法（寫卡 (1−N)×、GSM 常是 ×(1+N)）'}
    if not any((種 in ('方程', '比例', '式子行') for _, 種 in 資.values())):
        return {'拒': '聯立基底：卡上沒有 equation／ratio／式子行'}
    B = 基底.Basis(rows)
    if B.conflict:
        return {'拒': '聯立基底：方程互相矛盾'}
    引用 = []
    for i, (raw, t, 尾) in enumerate(行們):
        if t is None or t.名 in EQ._略:
            continue
        for kk in _引用鍵們(t):
            if kk not in 引用:
                引用.append(kk)
    變們 = []
    for a, _ in rows.values():
        for kk in a:
            if kk not in 變們:
                變們.append(kk)
    解們, 未定 = ({}, [])
    for kk in 變們 + [k for k in 引用 if k not in 變們]:
        p, _ = B.prove({kk: F(1)})
        if p is None:
            未定.append(kk)
        else:
            解們[kk] = F(p['value'])
    for i, t, why in 略:
        if t.名 == 'equation' and len(t) == 2:
            l, r = (_值(t[0], 解們), _值(t[1], 解們))
            if l is not None and r is not None and (l != r):
                return {'拒': f'聯立基底：不收的那條（{why}）代回對不上'}
    return {'行們': 行們, 'rows': rows, '資': 資, '已知': 已知, '略': 略, '有比例': 有比例, 'B': B, '解': 解們, '未定': 未定, '引用': 引用}

def _證式(結, kk):
    p, _ = 結['B'].prove({kk: F(1)})
    項, 種們 = ([], set())
    for 名, w in p['weights'].items():
        a, b = 結['rows'][名]
        種們.add(結['資'][名][1])
        if b != 0:
            項.append(份量.積([F(w), b]))
    if not 項:
        return (F(0), '0', 種們)
    if len(項) == 1:
        v, s = 項[0]
        return (v, s, 種們)
    v, s = 份量.合計([x for x, _ in 項])
    return (v, 'add(' + ', '.join((x for _, x in 項)) + ')', 種們)

def 所求量(結):
    asks = [t for _, t, _ in 結['行們'] if t is not None and t.名 == 'ask']
    if len(asks) != 1 or len(asks[0]) != 1:
        return None
    位 = EQ._引用位(asks[0][0])
    if 位 is None:
        return None
    kk = EQ._鍵(asks[0][0], 位)
    if kk in 結['已知'] or kk not in 結['解']:
        return None
    v, s, 種們 = _證式(結, kk)
    if not 種們 & {'方程', '比例', '式子行'}:
        return None
    return (v, s, kk)

def 全行(結):
    if any((kk in 結['未定'] for kk in 結['引用'])) or 結['略']:
        return None
    行們 = 結['行們']
    拿 = {i for i, 種 in 結['資'].values() if 種 in ('方程', '比例', '式子行')}
    原引用 = {}
    for _, t, _ in 行們:
        if t is None or t.名 == 'ask':
            continue
        for x in _子們(t):
            位 = EQ._引用位(x)
            if 位 is not None:
                原引用.setdefault(EQ._鍵(x, 位), x)
    for i, (raw, t, 尾) in enumerate(行們):
        if t is not None and t.名 not in EQ._略 and (EQ._式子行位(t) is not None):
            位 = EQ._式子行位(t)
            ref = EQ.呼(t.名, list(t))
            ref[位] = '?'
            原引用.setdefault(EQ._鍵(t, 位), ref)
    全 = [raw for i, (raw, t, 尾) in enumerate(行們) if i not in 拿]
    補 = []
    for kk, v in 結['解'].items():
        if kk in 結['已知']:
            continue
        ref = 原引用.get(kk)
        if ref is None:
            if kk[0] == 'have' and len(kk) == 6:
                ref = EQ.呼('have', [kk[2], kk[3], '?', kk[5]])
            else:
                continue
        t2 = EQ.呼(ref.名, list(ref))
        t2[EQ._引用位(t2)] = EQ._分(v)
        補.append(EQ._印(t2) + '.')
    k = len(全) - (1 if 全 and str(全[-1]).lstrip().startswith('ask(') else 0)
    return 全[:k] + 補 + 全[k:]

def _子們(x):
    yield x
    if isinstance(x, EQ.呼):
        for a in x:
            yield from _子們(a)

def 答(lines, 試們=(), 走乙=None):
    if not 開:
        return {'status': '拒', 'reason': '聯立基底：開關關'}
    try:
        結 = 解(list(lines))
    except Exception as e:
        return {'status': '拒', 'reason': f'聯立基底：例外 {type(e).__name__}: {str(e)[:60]}'}
    if '拒' in 結:
        return {'status': '拒', 'reason': 結['拒']}
    出, 因 = ([], [])
    甲 = 所求量(結)
    if 甲 is not None:
        v, s, kk = 甲
        出.append(('所求就是證出的量', {'status': 'ok', 'value': EQ._分(v), '式': s, '所求量': '/'.join((str(x) for x in kk[2:] if x != '?'))}))
    if 試們 and (結['有比例'] or 走乙):
        全 = 全行(結)
        if 全 is None:
            因.append('有量定不出來（不交試們）')
        else:
            已知 = {kk: v for kk, v in 結['已知'].items()}
            用到 = {kk for 名r, (a, _) in 結['rows'].items() if 結['資'][名r][1] != '事實' for kk in a if kk in 已知}
            for 名, f, 種 in list(試們) + [('具名合計', None, '全')]:
                try:
                    if f is None:
                        r = EQ.具名合計(全, {'已知': 已知, '方程用到': 用到}) or {'status': '拒', 'reason': '具名合計：不適用'}
                    else:
                        r = f(list(全))
                except Exception:
                    因.append(f'{名}例外')
                    continue
                if r.get('status') == 'ok':
                    出.append((名, r))
                else:
                    因.append(str(r.get('reason', ''))[:40])
    if not 出:
        return {'status': '拒', 'reason': '聯立基底：所求定不出來' + ('：' + '｜'.join(因[:3]) if 因 else '')}
    值們 = set()
    for _, r in 出:
        try:
            值們.add(F(str(r['value'])))
        except Exception:
            return {'status': '拒', 'reason': '聯立基底：答出的值不是數'}
    if len(值們) > 1:
        return {'status': '拒', 'reason': '聯立基底：兩路答出不同值（' + '、'.join((f"{n}={r['value']}" for n, r in 出[:3])) + '）'}
    v = 值們.pop()
    if v <= 0 or not _有限小數(v):
        return {'status': '拒', 'reason': f'聯立基底：答案 {EQ._分(v)} 不是正的有限小數'}
    名, r = 出[0]
    解字 = '；'.join((f"{'/'.join((str(x) for x in kk[2:] if x != '?'))}={EQ._分(x)}" for kk, x in list(結['解'].items())[:4] if kk not in 結['已知']))
    return dict(r, 式=f"聯立基底（{解字}）＋{名}：{r.get('式', '')}", 聯立基底=名)
