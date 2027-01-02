# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F

def _向(看, f) -> str:
    return next((x for x in 看.角色(f).split('·') if x in ('順流', '逆流')), '')

def _哪種快(看, f) -> str:
    return '靜水' if '靜水' in 看.角色(f).split('·') else _向(看, f) or '靜水'

def _是水(號: str, 看) -> bool:
    from 基本.查 import 用處的字
    字 = 看.叫(號).lower().split()
    return bool(字) and any((w in 用處的字('會流的東西') for w in (字[-1], *(字[-2:-1] if 字[-1] in 用處的字('快慢的名字') else ()))))

def 在走的(號們: list, f, 看) -> list:
    水 = [x for x in 號們 if _是水(x, 看)]
    if not 水 or len(水) == len(號們) or any((g[3] in 水 and 看.原形(str(g[4])) == 看.原形(str(f[4])) for g in 看.帳.事實 if g[0] in ('做量', '做率') and g[1].split('.')[0] != f[1].split('.')[0])):
        return 號們
    return [x for x in 號們 if x not in 水]

def _多快(f):
    from 事實_做量 import _單位, _每幾
    try:
        return F(str(f[7])) * _單位(f[5])[1] / (_單位(f[6])[1] * _每幾(f))
    except ValueError:
        return None

def _都知道(知: dict) -> dict:
    靜, 流, 順, 逆 = (知.get(k) for k in ('靜水', '流', '順流', '逆流'))
    if 靜 is None:
        靜 = (順 + 逆) / 2 if None not in (順, 逆) else 順 - 流 if None not in (順, 流) else 逆 + 流 if None not in (逆, 流) else None
    if 流 is None and 靜 is not None:
        流 = 順 - 靜 if 順 is not None else 靜 - 逆 if 逆 is not None else None
    return {k: v for k, v in {**知, '靜水': 靜, '流': 流, '順流': 順 if None in (靜, 流) else 靜 + 流, '逆流': 逆 if None in (靜, 流) else 靜 - 流}.items() if v is not None}

def 換(事們: list, 要, 看) -> tuple:
    from 事實_做量 import _單位, _英制公制
    from 基本.查 import 用處的字
    from 事實種類 import 分不清, 題目沒說
    全 = [f for f in [*事們, 要, *看.同問] if f[0] in ('做量', '做率')]
    if 要[0] not in ('做量', '做率') or any((f[0] == '做率' and 看.角色(f).startswith('真的走') for f in 事們)) or (not any((_向(看, f) or '靜水' in 看.角色(f).split('·') or _是水(f[3], 看) for f in 全))):
        return (事們, 要)
    率 = [f for f in 事們 if f[0] == '做率' and _單位(f[5])[0] == '長' and (_單位(f[6])[0] == '時') and (_多快(f) is not None)]
    水率, 走率 = ([f for f in 率 if _是水(f[3], 看)], [f for f in 率 if not _是水(f[3], 看)])
    if 要[0] == '做率' and (not 水率) and (not _向(看, 要)) and (not any(('靜水' in 看.角色(f).split('·') for f in [*事們, 要, *看.同問]))):
        from 事實_做量 import 問平均多快
        if 問平均多快(看) or '·第' in 看.角色(要):
            return (事們, 要)
    走的 = {f[3] for f in 全 if not _是水(f[3], 看) and f[3] != '無'}
    問的 = (要, *看.同問)
    if not 率 and 要[0] == '做量' and (not any((_向(看, f) for f in 問的))):
        return (事們, 要)
    問回 = '回程' in 看.角色(要).split('·') or any((s.startswith('問法｜') and 'return' in s.lower() for s in getattr(看.帳, '行們', ())))
    if 要[0] == '做量' and (not 水率) and 問回 and (not _向(看, 要)) and any(('回程' in 看.角色(f).split('·') and (not _向(看, f)) for f in 走率)):
        return (事們, 要)
    if len(水率) > 1 or len(走的) > 1:
        raise 分不清('在水裡走的不只一個，還不會看')
    知, 段 = ({'流': _多快(水率[0])} if 水率 else {}, {})
    for f in 走率:
        知.setdefault(_哪種快(看, f), _多快(f))
    for f in 事們:
        if f[0] == '做量' and f[3] in 走的 and (_向(看, f) in ('順流', '逆流')) and (str(f[6]) != 'x'):
            種, 倍 = _單位(f[5])
            段.setdefault(_向(看, f), {}).setdefault(種, []).append(F(str(f[6])) * 倍)
    for 向, 量 in 段.items():
        if len(量.get('長', [])) == len(量.get('時', [])) == 1 and 量['時'][0]:
            知.setdefault(向, 量['長'][0] / 量['時'][0])
    if len({_哪種快(看, f) for f in 走率}) != len(走率):
        raise 分不清('同一種走法說了兩種快慢')
    全知 = _都知道(知)
    問水 = _是水(要[3], 看)
    向們 = {x for f in 問的 if (x := _向(看, f))} or {'靜水' for f in 問的 if '靜水' in 看.角色(f).split('·')} or {x for f in 事們 if (f[0] == '做量' or (f in 走率 and _哪種快(看, f) == '靜水')) and (x := _向(看, f))}
    向們 = 向們 or {x for f in 看.帳.事實 if f[0] == '做' and (x := _向(看, f))}
    if not 向們 and 水率:
        名 = 看.叫(水率[0][3]).lower().split()[-1]
        向們 = {'順流'} if 名 in 用處的字('順著流') else {'逆流'} if 名 in 用處的字('逆著流') else set()
    向 = '流' if 問水 else next(iter(向們)) if len(向們) == 1 else ''
    if not 向:
        raise 分不清(題目沒說('順著還是逆著水（風）走，沒說'))
    if 向 not in 全知 or 全知[向] < 0 or (全知[向] == 0 and (not 問水)):
        raise 分不清(題目沒說('自己多快、水（風）多快，知道的不夠'))
    if (因 := (_英制公制(要[5], 事們) if _單位(要[5])[0] == '長' else '')):
        raise 分不清(因)
    頭 = next(iter(走率 or 水率 or [要]))
    if 頭[0] != '做率':
        return (事們, 要)
    單倍 = _單位(頭[5])[1] / _單位(頭[6])[1]
    誰 = 要[3]
    新 = [頭[0], f'{頭[1]}流', 頭[2], 誰, 要[4], 頭[5], 頭[6], str(全知[向] / 單倍), *頭[8:]]
    看.抄來源(頭, 新, '真的走')
    return ([新, *(f for f in 事們 if f not in 率 and (not (要[0] == '做率' and f[0] == '做量')))], 要)

def 待問流速(看, 行程, 問表, 問的):
    from 基本.查 import 用處的字
    if len(問的) != 1:
        return False
    事 = 問的[0]
    if 事[0] == '量值':
        名, 主 = 事[3:5]
        if not _是水(主, 問表):
            return False
    elif 事[0] == '量':
        名 = 事[4]
    else:
        return False
    if 問表.叫(名).lower() not in 用處的字('快慢的名字'):
        return False
    速率 = [f for f in 行程 if f[0] == '做率']
    if len(速率) != 2 or {_向(看, f) for f in 速率} != {'順流', '逆流'}:
        return False
    return len({(f[3], f[5], f[6]) for f in 速率}) == 1

def 問流速(看, 問的):
    return any((f[0] == '做率' and _是水(f[3], 看) for f in 問的))
