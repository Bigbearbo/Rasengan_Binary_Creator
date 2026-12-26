# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 接基本行
import 螺旋語 as 語
from 事實種類 import 分不清, 題目沒說

def _做了幾個(行, 要合: bool, 有的=False) -> set:
    類 = {d['號']: d['類'] for d in 語.取欄(行, '類')}
    數 = {d['跟']: d['值'] for d in 語.取欄(行, '數')}
    角 = 語.取欄(行, '角')
    return {(d['原形'], 數[r['誰']]) for d in 語.取欄(行, '動') if (類.get(d['號']) in ('有', '是')) == 有的 for r in 角 if r['號'] == d['號'] and r['角色'] not in ('主', '時', '處', '共', '價') and (r['誰'] in 數) and (not 要合 or any((x['號'] == d['號'] and x['角色'] == '共' for x in 角)))}

def 哪一句又說(底: list) -> int:
    for k, 行 in enumerate(底):
        前 = {動 for 早 in 底[:k] for 動, n in _做了幾個(早, False) if n != 'x'}
        if any((動 in 前 for 動, _ in _做了幾個(行, True))):
            return k + 1
    return 0

def _有的又說(合的: set, 事們: list, 要: list, 看) -> list:
    import 是誰的
    from 事實種類 import 攤
    那裡 = '那裡'
    有們 = [g for g in 事們 if g[0] == '量' and g[4] in 看.提過 and re.fullmatch('\\d+', str(g[5]))]
    人 = lambda x: 看.提過[x].類 == '人'
    是那種 = lambda x, 大: 是誰的.小類(看.叫(x), 看.叫(大)) or 是誰的.算在裡面(x, 大, 看.提過)
    for f in 有們:
        if str(f[5]) not in {n for _, n in 合的}:
            continue
        細 = [g for g in 有們 if g[4] != f[4] and g[3] in (f[3], *({h[3] for h in 有們 if h is not f} if f[3] == 那裡 else ())) and (是那種(g[4], f[4]) or (人(g[4]) and 人(f[4])))]
        和, 哪色, 主們 = (sum((int(g[5]) for g in 細)), {g[4] for g in 細}, {g[3] for g in 細})
        if len(細) < 2 or len(主們) > 1 or 和 > int(f[5]) or (和 < int(f[5]) and (not all((是那種(x, f[4]) for x in 哪色)))):
            continue
        換 = {那裡: 主們.pop()} if f[3] == 那裡 else {}
        搬 = lambda gs: [[*g[:3], *(換.get(x, x) if isinstance(x, str) else x for x in g[3:])] for g in gs] if 換 else list(gs)
        後來, 問 = ({str(x) for g in 事們 if g is not f and (not any((g is x for x in 細))) for x in 攤(g)}, {str(x) for x in 攤(要)})
        別色 = {x for x in 後來 | 問 if x in 看.提過 and x != f[4] and 是那種(x, f[4])} - 哪色
        if not (後來 | 問) & 哪色 and (not 別色):
            return 搬([g for g in 事們 if not any((g is x for x in 細))])
        if 和 == int(f[5]) and f[4] not in 後來:
            return 搬([g for g in 事們 if g is not f])
    return 事們

def 只留一次(描述: list, 丟了: list, 事們: list, 要: list, 看) -> list:
    幾個 = lambda 句, 要合: _做了幾個(接基本行.基本行(句), 要合)
    if 接基本行.部件們() and (有合 := {x for 句 in 描述 for x in _做了幾個(接基本行.基本行(句), True, True)}):
        事們 = _有的又說(有合, 事們, 要, 看)
    if not 接基本行.部件們() or not (合的 := {x for 句 in 描述 for x in 幾個(句, True)}):
        return 事們
    做 = lambda f: 看.原形(看.動詞(f)) if f[0] == '移轉' else 看.原形(f[4])
    人 = lambda f: f[3:5] if f[0] == '移轉' else f[3:4]
    算進去 = lambda g, f: all(({*str(x).split('+')} <= {*str(y).split('+')} for x, y in zip(人(g), 人(f))))
    for k, f in enumerate(事們):
        if f[0] not in ('做量', '移轉') or (做(f), str(f[6])) not in 合的:
            continue
        同 = [g for g in 事們 if g is not f and g[0] == f[0] and 算進去(g, f) and (做(g) == 做(f)) and (g[5] == f[5] or (f[0] == '移轉' and 看.同類(f[5], [g[5]])))]
        沒讀 = [F(n) for 句 in 丟了 for 動, n in 幾個(句, False) if 動 == 做(f) and n != 'x']
        if not 同 and (not 沒讀):
            continue
        if any((not re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) for g in (f, *同))):
            return 事們
        if sum((F(str(g[6])) for g in 同)) + sum(沒讀) != F(str(f[6])):
            raise 分不清(題目沒說(f'說一共 {f[6]}，跟前面說過的對不上'))
        if 要[0] == f[0] and 人(要) == 人(f) and (做(要) == 做(f)) and (not 看.哪天(要)) and (not 看.在哪(要)):
            return [g for g in 事們 if not any((g is x for x in 同))]
        if 沒讀:
            raise 分不清('前面有一次沒讀進來，只知道一共幾個')
        return [g for g in 事們 if g is not f]
    return 事們
