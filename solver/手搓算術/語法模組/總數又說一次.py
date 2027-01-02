# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 接基本行
import 螺旋語 as 語
import 詞形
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

def _只差那一天(f, 事們: list, 要: list, 看, 做, 人) -> list:
    句 = lambda g: g[1].split('.')[0]
    幾 = [int(g[6]) for g in 事們 if g is not f and g[0] == '做量' and (句(g) == 句(f)) and (g[5].lower().rstrip('s') == 'day') and str(g[6]).isdigit()]
    同 = [g for g in 事們 if g is not f and g[0] == '做量' and (句(g) != 句(f)) and (做(g) == 做(f)) and (人(g) == 人(f) == 人(要)) and (g[5] == f[5])]
    天 = [看.哪天(g) for g in 同]
    if len(幾) != 1 or len(同) != 幾[0] - 1 or any((len(x) != 1 for x in (*天, 看.哪天(要)))) or (len(set().union(*天, 看.哪天(要))) != 幾[0]) or (not all((str(g[6]).isdigit() for g in (f, *同)))):
        return []
    剩 = int(f[6]) - sum((int(g[6]) for g in 同))
    if 剩 < 0:
        return []
    新 = [*要[:1], 要[1] + '剩', *要[2:6], str(剩), *要[7:]]
    看.抄來源(要, 新, 看.角色(要))
    return 新

def _不在那群(g, 幾: int, 看) -> bool:
    import 數詞
    from 基本 import 查
    字們 = {w for 格, _, 字 in 看.文們(g) if 格 in ('依', '主', '來') for w in str(字).lower().split()}
    return bool(字們 & 查.用處的字('又一份')) or any((數詞.第幾.get(w, 0) > 幾 for w in 字們))

def _只差問的那個(f, 事們: list, 要: list, 看, 做, 人) -> list:
    import 同名
    import 數詞
    if 要[0] != f[0] or 做(要) != 做(f) or (要[-1 if f[0] == '移轉' else 6] != 'x' and 要[6] != 'x') or (f[0] == '移轉' and 要[5] != f[5]):
        return []
    誰 = lambda g: next((x for x in 人(g) if x in 看.提過), '')
    底 = lambda x: 同名.底名(看.叫(x))
    群, 問 = (誰(f), 誰(要))
    if f[0] == '做量' and 看.哪天(要):
        return _只差那一天(f, 事們, 要, 看, 做, 人)
    if not 群 or not 問:
        return []
    同 = [g for g in 事們 if g is not f and g[0] == f[0] and (做(g) == 做(f)) and (g[5] == f[5]) and 誰(g) and (底(誰(g)) == 底(群))]
    們 = {誰(g) for g in 同}
    幾 = [int(w) if w.isdigit() else 數詞.個[w.lower()] for 格, _, w in 看.文們(f) if 格 == '依' and (w.isdigit() or w.lower() in 數詞.個)]
    if len(幾) != 1 or 幾[0] < 2 or 問 in 們 or (len(們) != len(同)) or (len(們) != 幾[0] - 1) or (底(問) != 底(群)) or (not all((re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) for g in (f, *同)))):
        return []
    if any((_不在那群(g, 幾[0], 看) for g in 同)):
        return []
    剩 = F(str(f[6])) - sum((F(str(g[6])) for g in 同))
    if 剩 < 0:
        return []
    新 = [*要[:1], f[1], f[2], *要[3:6], str(剩), *f[7:]]
    return 新

def _還有人沒說(f, 同, 要, 人, 做, 看):
    格 = next((i for i, x in enumerate(f) if i in (3, 4) and '+' in str(x)), 0)
    if not 格:
        return None
    全, 說過 = (str(f[格]).split('+'), [str(g[格]) for g in 同])
    沒說 = [p for p in 全 if p not in 說過]
    if not 沒說 or not {*說過} <= {*全} or any((看.哪天(g) != 看.哪天(f) for g in 同)):
        return None
    if 要[0] == f[0] and 人(要) == 人(f) and (做(要) == 做(f)):
        return f
    剩 = F(str(f[6])) - sum((F(str(g[6])) for g in 同))
    if 剩 < 0:
        return None
    if len(沒說) == 1 or (要[0] == f[0] and {*str(要[格]).split('+')} == {*沒說}):
        return [*f[:格], 沒說[0] if len(沒說) == 1 else 要[格], *f[格 + 1:6], str(剩), *f[7:]]
    if {*沒說} & {p for x in 要[3:5] for p in str(x).split('+')}:
        raise 分不清(題目沒說(f"只說了 {'、'.join((看.叫(p) for p in 全))} 一共 {f[6]}，{'、'.join((看.叫(p) for p in 沒說))} 各多少沒說"))
    return []

def _問另外那個(要, 看) -> bool:
    from 基本 import 查
    return any((格 in ('主', '來') and str(字).lower().split()[:1] and (str(字).lower().split()[0] in 查.用處的字('其餘')) and (not str(字).lower().endswith('s')) for 格, _, 字 in 看.文們(要)))

def _問的已經說了(合的: set, 事們: list, 要: list, 看, 做, 人) -> list:
    import 是誰的
    from 基本 import 查
    if 要[0] != '移轉' or 看.哪天(要) or 看.在哪(要):
        return []
    句 = lambda g: int(re.sub('\\D.*', '', g[1][1:]) or 0)
    錢 = lambda x: x in 看.提過 and 看.提過[x].類 == '錢'
    f = next((f for f in 事們 if f[0] == '移轉' and (做(f), str(f[6])) in 合的 and (人(f) == 人(要)) and (f[5] == 要[5]) and (not 看.哪天(f)) and re.fullmatch('\\d+(?:\\.\\d+)?', str(f[6]))), None)
    花 = 查.動作是('付錢')
    if f is None or (做(f) != 做(要) and (not (錢(f[5]) and 做(f) in 花 and (做(要) in 花)))):
        return []
    前 = [g for g in 事們 if 句(g) < 句(f)]
    if 錢(f[5]):
        買的 = [g for g in 前 if g[0] == '移轉' and g[3:5] == f[3:5][::-1] and (做(g) in 查.動作是('買'))]
        價 = [g for g in 前 if g[0] == '率' and 錢(g[5]) and (g[4] in {x[5] for x in 買的})]
        裡 = 買的 + 價 + [g for g in 前 if g[0] == '移轉' and 人(g) == 人(f) and (g[5] == f[5]) and (做(g) in 花)]
        return [g for g in 事們 if not any((g is x for x in 裡))] if 價 else []
    同 = [g for g in 前 if g[0] == '移轉' and 人(g) == 人(f) and (做(g) == 做(f)) and (g[5] == f[5] or 看.同類(f[5], [g[5]]) or 看.算是(f[5], g[5]) or 是誰的.小類(看.叫(g[5]), 看.叫(f[5])))]
    if not 同 or any((not re.fullmatch('\\d+', str(g[6])) for g in 同)) or (和 := sum((int(g[6]) for g in 同))) > F(str(f[6])) or (len(同) > 1 and 和 != F(str(f[6]))):
        return []
    return [g for g in 事們 if not any((g is x for x in 同))]

def _手上的就是拿到的(合的: set, 事們: list, 看, 做) -> list:
    import 是誰的
    for f in 事們:
        if f[0] != '移轉' or f[4] not in 看.提過 or (做(f), str(f[6])) not in 合的 or 看.哪天(f):
            continue
        有 = [g for g in 事們 if g[0] == '量' and g[3] == f[4] and g[5:] and re.fullmatch('\\d+', str(g[5])) and (g[4] in 看.提過) and (是誰的.算在裡面(g[4], f[5], 看.提過) | 是誰的.小類(看.叫(g[4]), 看.叫(f[5])))]
        if len(有) > 1 and sum((int(g[5]) for g in 有)) == F(str(f[6])) and (not any((g is not f and g[0] == '移轉' and (f[4] in g[3:5]) and (int(g[2][1:]) < int(f[2][1:])) for g in 事們))):
            return [g for g in 事們 if g is not f]
    return 事們

def _第幾段(g, 看) -> tuple:
    import 數詞
    名們 = [x.字.lower().split() for n, 們 in 看.帳.提到們 if n == int(g[1][1:].split('.')[0]) for x in 們]
    們 = {(數詞.第幾[w[0]], 詞形.單(w[-1])) for w in 名們 if len(w) > 1 and w[0] in 數詞.第幾}
    return 們.pop() if len(們) == 1 else ()

def _只剩那一段(f, 同: list, 要, 看):
    import 數詞
    段們, 問的 = ([_第幾段(g, 看) for g in 同], _第幾段(要, 看))
    幾段 = 數詞.分母值.get({'game': 'half'}.get(問的[1], 問的[1]), 0) if 問的 else 0
    if not 問的 or not all(段們) or _第幾段(f, 看) or ({*段們, 問的} != {(k, 問的[1]) for k in range(1, 幾段 + 1)}) or (len(段們) != 幾段 - 1):
        return None
    剩 = F(str(f[6])) - sum((F(str(g[6])) for g in 同))
    return [*f[:6], str(剩), *f[7:]] if 剩 >= 0 else None

def 只留一次(描述: list, 丟了: list, 事們: list, 要: list, 看) -> list:
    幾個 = lambda 句, 要合: _做了幾個(接基本行.基本行(句), 要合)
    if 要[0] == '量' and 要[5] == 'x' and any((f[0] in ('取分', '比較') and 要[4] in f for f in 事們)):
        事們 = [f for f in 事們 if not (f[0] == '量' and f[2:5] == 要[2:5] and re.fullmatch('k\\d+', str(f[5])))]
    if 接基本行.部件們() and (有合 := {x for 句 in 描述 for x in _做了幾個(接基本行.基本行(句), True, True)}):
        事們 = _有的又說(有合, 事們, 要, 看)
    if not 接基本行.部件們() or not (合的 := {x for 句 in 描述 for x in 幾個(句, True)}):
        return 事們
    import 事實_做量
    做 = lambda f: 看.原形(看.動詞(f)) if f[0] == '移轉' else 看.原形(f[4])
    人 = lambda f: f[3:5] if f[0] == '移轉' else f[3:4]
    算進去 = lambda g, f: all(({*str(x).split('+')} <= {*str(y).split('+')} for x, y in zip(人(g), 人(f))))
    事們 = _手上的就是拿到的(合的, 事們, 看, 做)
    if (說了 := _問的已經說了(合的, 事們, 要, 看, 做, 人)):
        return 說了
    for k, f in enumerate(事們):
        if f[0] not in ('做量', '移轉') or (做(f), str(f[6])) not in 合的:
            continue
        同 = [g for g in 事們 if g is not f and g[0] == f[0] and 算進去(g, f) and (做(g) == 做(f)) and (g[5] == f[5] or (f[0] == '移轉' and 看.同類(f[5], [g[5]]))) and (not (看.哪天(f) and 看.哪天(g) and (看.哪天(f) != 看.哪天(g))))]
        知 = [F(str(g[6])) for g in 同 if re.fullmatch('\\d+', str(g[6]))]
        if 要[0] == f[0] and 看.哪天(要) and (not 看.哪天(f)) and 同 and all((看.哪天(g) for g in 同)) and ([str(g[6]).isdigit() for g in 同 if 看.哪天(g) == 看.哪天(要)] == [True]) and (sum(知) <= F(str(f[6]))):
            return [g for g in 事們 if g is not f]
        細 = [g for g in 事們 if g is not f and 看.哪天(f) and (看.哪天(f) < 看.哪天(g)) and (g[0] == f[0]) and (做(g) == 做(f)) and 算進去(g, f) and (g[5] == f[5]) and re.fullmatch('\\d+', str(g[6])) and (int(g[6]) <= F(str(f[6])))]
        if 細 and 要[0] == f[0] and (看.哪天(要) == 看.哪天(f)):
            return [g for g in 事們 if not any((g is x for x in 細))]
        if 細 and 要[0] == f[0] and any((看.哪天(要) == 看.哪天(g) for g in 細)):
            return [g for g in 事們 if g is not f]
        沒讀 = [F(n) for 句 in 丟了 for 動, n in 幾個(句, False) if 動 == 做(f) and n != 'x']
        if not 同 and (not 沒讀) and 看.哪天(f) and (要[0] == f[0]) and all((g[0] in ('做量', '移轉') for g in 事們)) and (群 := next((str(x).split('+') for x in 人(f) if '+' in str(x)), [])):
            誰 = next((x for x in 人(要) if x in 群), '')
            if 誰 and (not any((誰 in 人(g) for g in 事們))) and any((set(人(g)) & {*群} for g in 事們)):
                raise 分不清(題目沒說(f"只說了 {'、'.join((看.叫(p) for p in 群))} 一共 {f[6]}，{看.叫(誰)} 自己多少沒說"))
        if not 沒讀 and (剩 := _只差問的那個(f, 事們, 要, 看, 做, 人)):
            return [剩 if g is f else g for g in 事們 if not (剩[1].endswith('剩') and g is not f and (g[1].split('.')[0] == f[1].split('.')[0]))]
        if not 同 and (not 沒讀):
            if 要[0] == f[0] and 人(要) == 人(f) and (做(要) == 做(f)) and _問另外那個(要, 看):
                raise 分不清(題目沒說('另外那一個有幾個'))
            continue
        if f[0] == '做量' and 事實_做量.合起來和比(f, 看):
            continue
        是數 = lambda g: re.fullmatch('\\d+(?:/\\d+)?', str(g[6]))
        只說一些 = [g for g in 同 if not 是數(g) and (not any((是數(h) and 人(h) == 人(g) for h in 同)))]
        if 只說一些 and 是數(f) and (not 沒讀) and all((是數(g) for g in 同 if g not in 只說一些)) and (各 := _還有人沒說(f, [g for g in 同 if g not in 只說一些], 要, 人, 做, 看)):
            return [各 if g is f else g for g in 事們 if not any((g is x for x in 只說一些)) and (not (各 is f and any((g is x for x in 同))))]
        if any((not re.fullmatch('\\d+(?:/\\d+)?', str(g[6])) for g in (f, *同))):
            return 事們
        有半 = lambda g: any(('half' in str(w).lower().split() for _, _, w in 看.文們(g)))
        if len(同) == 1 and (not 沒讀) and (F(str(同[0][6])) < F(str(f[6]))) and 有半(同[0]) and 有半(要) and (not 有半(f)):
            return 事們
        if not 沒讀 and (各 := _還有人沒說(f, 同, 要, 人, 做, 看)) is not None:
            return [各 if g is f else g for g in 事們 if not (g is f and (not 各)) and (not (各 is f and any((g is x for x in 同))))]
        if not 沒讀 and 要[0] == f[0] and (做(要) == 做(f)) and (剩 := _只剩那一段(f, 同, 要, 看)):
            return [剩 if g is f else g for g in 事們 if not any((g is x for x in 同))]
        if sum((F(str(g[6])) for g in 同)) + sum(沒讀) != F(str(f[6])):
            raise 分不清(題目沒說(f'說一共 {f[6]}，跟前面說過的對不上'))
        if 要[0] == f[0] and 人(要) == 人(f) and (做(要) == 做(f)) and (not 看.哪天(要)) and (not 看.在哪(要)):
            return [g for g in 事們 if not any((g is x for x in 同))]
        if 沒讀:
            raise 分不清('前面有一次沒讀進來，只知道一共幾個')
        return [g for g in 事們 if g is not f]
    return 事們
