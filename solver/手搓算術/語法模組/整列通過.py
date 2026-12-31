# -*- coding: utf-8 -*-
from fractions import Fraction as F

def _長(x) -> F:
    from 事實_做量 import 單位長時
    類, 倍 = 單位長時(x[0])
    return F(str(x[1])) * 倍 if 類 == '長' else None

def _寫(基本) -> str:
    from 事實_做量 import 單位長時
    return str(基本 / 單位長時('meters')[1])

def 照題(題: str) -> str:
    import re
    from 基本.查 import 字式
    if not re.search('\\btrain\\b', 題):
        return 題
    全 = '(?:completely|entirely|fully)'
    題 = re.sub(f'\\bto pass (?:{全} )?through ', 'to cross ', 題)
    return re.sub(f"\\b{全} (?={字式('通過')}\\b)", '', 題)

def _缺長度(長們, 事們, 要, 看):
    import 螺旋語 as 語
    from 基本.查 import 字的用處
    from 事實_做量 import 單位長時
    from 事實種類 import 分不清, 題目沒說
    if len(長們) != 1 or 要[0] != '做量' or 單位長時(要[5])[0] != '時':
        return
    車 = 要[3]
    if 看.叫(車).lower().split()[-1:] != ['train']:
        return
    路 = [f for f in 事們 if f[0] in ('做率', '做量') and f[3] == 車 and (單位長時(f[5])[0] == '長')]
    if not 路 or any((f[0] == '做量' for f in 路)):
        return
    物 = next(iter(長們))
    句號 = {f[1].split('.')[0][1:] for f in 事們 if f in 路 or (f[0] == '尺寸' and f[3] == 物)}
    字們 = [看.原形(w.strip('.,?')) for 拆 in 語.取欄(看.帳.行們, '拆') if 拆['號'] in 句號 for w in 拆['原句'].lower().split()]
    if any(('沒有長度' in 字的用處(w) for w in 字們)):
        return
    if any(('通過' in 字的用處(w) for w in [*字們, 看.原形(str(要[4]))])):
        raise 分不清(題目沒說('整列通過，缺了車長' if 物 != 車 else '整列通過，缺了要過的那段長度'))

def 補路(事們: list, 要, 看) -> list:
    import 詞形
    from 基本.查 import 字的用處
    from 事實_做量 import 單位長時
    長們 = {f[3]: (f[5], f[6]) for f in 事們 if f[0] == '尺寸' and f[4] == '長' and str(f[6]).replace('.', '', 1).isdigit()}
    _缺長度(長們, 事們, 要, 看)
    車們 = {f[3] for f in 事們 if f[0] in ('做量', '做率') and f[3] in 長們}
    if len(車們) != 1:
        return 事們
    車 = next(iter(車們))
    自己 = _長(長們[車])

    def 過什麼(f) -> tuple:
        if '通過' not in 字的用處(看.原形(str(f[4]))):
            return ('', None)
        名 = next((x[1:].lower() for x in 看.角色(f).split('·') if x[:1] == '事'), '') or next((w.lower() for 格, _, w in reversed(看.文們(f)) if 格 == '依' and 單位長時(w)[0] not in ('長', '時') and (看.原形(w) != 看.原形(str(f[4]))) and w.isalpha() and (len(w) > 1)), '')
        中 = [k for k in 長們 if k != 車 and 詞形.幹(看.叫(k).lower().split()[-1]) == 詞形.幹(名.split()[-1])] if 名 else []
        return (名, _長(長們[中[0]]) if len(中) == 1 else F(0) if 名 and '沒有長度' in 字的用處(名.split()[-1]) else None)
    出, 用了 = ([], False)
    for f in 事們:
        出.append(f)
        if f[0] == '做量' and f[3] == 車 and (單位長時(f[5])[0] == '時') and (not any((g[0] == '做量' and g[3] == 車 and (g[1].split('.')[0] == f[1].split('.')[0]) and (單位長時(g[5])[0] == '長') for g in 事們))):
            名, 多長 = 過什麼(f)
            if 多長 is not None:
                新 = ['做量', f[1] + '路', f[2], 車, f[4], 'meters', _寫(自己 + 多長)]
                看.抄來源(f, 新, 看.角色(f).split('·')[0])
                出.append(新)
                用了 = True
    if 單位長時(str(要[5]))[0] == '時' and (not 過什麼(要)[0]) and any((f[0] == '做量' and 單位長時(f[5])[0] == '長' for f in 看.同問)):
        用了 = True
    if getattr(看, '整列加過', False):
        用了, 同問 = (True, [])
    else:
        同問 = 看.同問
    for f in 同問:
        if f[0] == '做量' and 單位長時(f[5])[0] == '長' and str(f[6]).replace('.', '', 1).isdigit() and 過什麼(f)[0]:
            f[5:7] = ['meters', _寫(自己 + _長((f[5], f[6])))]
            看.整列加過 = 用了 = True
        elif f[0] == '做量' and 過什麼(要)[1] is not None and ('沒有長度' in 字的用處(str(f[5]))):
            f[5:7] = ['meters', _寫(自己)]
            看.整列加過 = 用了 = True
    return [f for f in 出 if not (f[0] == '尺寸' and f[4] == '長')] if 用了 else 事們
