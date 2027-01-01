# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 事實種類 import 分不清, 題目沒說
from 基本 import 查
_整數 = re.compile('\\d+(?:/\\d+)?')

def _數(x):
    return F(str(x)) if _整數.fullmatch(str(x)) else None

def _單(字: str) -> str:
    import 詞形
    字 = 字.lower().split(' of ')[0].split()[-1]
    return 詞形.幹(字) or 字

def _同單位(甲: str, 乙: str, 看):
    import 換成問的單位
    a, b = (_單(看.叫(甲)), _單(看.叫(乙)))
    if 'seat' in (a, b) and '人' in {看.提過[x].類[:1] for x in (甲, 乙) if x in 看.提過}:
        return F(1)
    return F(1) if a == b else 換成問的單位.倍(b, a)

def _換成(甲: str, 字: str, 看):
    import 換成問的單位
    a, b = (_單(看.叫(甲)), _單(看.叫(字) if 字 in 看.提過 else 字))
    return F(1) if a == b else 換成問的單位.倍(b, a)

def _問哪種(要, 看) -> str:
    if 要[0] == '份':
        名 = f'{str(要[5]).strip(chr(34))} {_單(看.叫(要[4]))}'.lower() if 要[4] in 看.提過 else ''
        return next((h for h, x in 看.提過.items() if x.字.lower() == 名), '') if 要[6:7] == ['x'] else ''
    return {'量': lambda: 要[4], '移轉': lambda: 要[5], '目標': lambda: 要[4], '裝載': lambda: 要[4]}.get(要[0], lambda: '')() if 'x' in 要[5:7] else ''

def 用得到(同問) -> bool:
    return all((f[0] == '率' for f in 同問))

def _說每個的(事們, 看) -> list:
    出 = []
    for g in 事們:
        if g[0] == '率' and g[4] in 看.提過 and (g[5] in 看.提過) and ((每 := _數(g[6])) is not None) and (str(g[3])[:1] in 'k空' or str(g[3]) == '1'):
            出.append((g[4], g[5], 每, g))
        elif g[0] == '率' and g[4] in 看.提過 and (g[5] in 看.提過) and ('type' in 看.叫(g[4]).lower().split()) and ((每 := _數(g[3])) is not None):
            出.append((g[4], g[5], 每, g))
        elif g[0] == '裝載' and g[3] in 看.提過 and (g[4] in 看.提過) and ((每 := _數(g[5])) is not None) and 看.提過[g[3]].多:
            出.append((g[3], g[4], 每, g))
        elif g[0] == '量' and g[3] in 看.提過 and (g[4] in 看.提過) and ((每 := _數(g[5])) is not None) and any((isinstance(x, list) and x[:2] == ['性質', '每個'] for x in g[6:])):
            出.append((g[3], g[4], 每, g))
    return 出

def _各裝幾個(事們, 看) -> list:
    們 = [(g[3], g[4], 每, g) for g in 事們 if g[0] == '量' and g[3] in 看.提過 and (g[4] in 看.提過) and 看.提過[g[3]].多 and (看.提過[g[3]].類[:1] != '人') and ((每 := _數(g[5])) is not None)]
    if len(們) != 2 or 們[0][0] == 們[1][0] or 們[0][1] != 們[1][1]:
        return []
    種們 = [x[0] for x in 們]
    return 們 if any((g[0] in ('量', '移轉') and (g[4] if g[0] == '量' else g[5]) in 看.提過 and _是總稱(g[4] if g[0] == '量' else g[5], 種們, 看) for g in 事們)) else []

def _常識(種: str, 單位: str, 看):
    from . import 每個帶幾
    return 每個帶幾._每件(_單(看.叫(種)), _單(看.叫(單位))) if 種 in 看.提過 else None

def _是總稱(總: str, 種們, 看) -> bool:
    from . import 每個帶幾
    if 總 in 種們:
        return False
    名 = _單(看.叫(總))
    if 名 == 'head' or (名 in ('question', 'problem') and all((_單(看.叫(k)) == 'answer' for k in 種們))):
        return True
    return all((看.算是(總, k) or (_單(看.叫(k)) == 名 and ' ' in 看.叫(k)) for k in 種們)) or 每個帶幾._總稱(名, tuple((_單(看.叫(k)) for k in 種們)))

def _做的那些(字: str, 種們, 看) -> bool:
    from . import 每個帶幾
    詞 = _單(字.replace('·', ' ').split(' of ')[0])
    return all((_單(看.叫(k)) == 詞 for k in 種們)) or 每個帶幾._總稱(詞, tuple((_單(看.叫(k)) for k in 種們)))

def _湊(事們, 要, 看):
    問 = _問哪種(要, 看)
    if 問 not in 看.提過:
        return None
    每們 = _說每個的(事們, 看)
    if not any((x[0] == 問 for x in 每們)) and (各 := _各裝幾個(事們, 看)):
        每們 = 各
    問價 = [x for x in _說每個的([[*g[:5], next(iter({x[1] for x in 每們}), ''), *g[6:]] if g[0] == '率' and g[5] not in 看.提過 else g for g in (看.換(g, 看.帳.填) for g in getattr(看, '同問', ()))], 看) if x[0] == 問]
    同名 = 問價 and [x for x in 每們 if (x[0] == 問 or _單(看.叫(問)) in 看.叫(x[0]).lower().split()) and _同單位(問價[0][1], x[1], 看)]
    if 問價 and len(同名) == 2:
        換成 = [x[2] * _同單位(問價[0][1], x[1], 看) for x in 同名]
        if 問價[0][2] not in 換成 or 換成[0] == 換成[1]:
            return None
        種們, 單位, 用了 = ([問, 同名[0][0]], 問價[0][1], [x[3] for x in 同名])
        甲, 乙 = (問價[0][2], 換成[1 - 換成.index(問價[0][2])])
        總名 = {問, 同名[0][0]}
        事們 = [g for g in 事們 if not (g[0] == '量' and g[4] == 同名[0][0] and (str(g[5]) == '2') and (同名[0][0] != 問))]
    elif not any((x[0] == 問 for x in 每們)) and len((同頭 := [x for x in 每們 if _單(看.叫(x[0])) == _單(看.叫(問))])) == 2 and (' ' in 看.叫(問)) and (len((光 := [x for x in 同頭 if ' ' not in 看.叫(x[0])])) == 1):
        別 = next((x for x in 同頭 if x is not 光[0]))
        if not (倍 := _同單位(光[0][1], 別[1], 看)):
            return None
        種們, 單位, 用了, 總名 = ([問, 別[0]], 光[0][1], [光[0][3], 別[3]], {光[0][0]})
        甲, 乙 = (光[0][2], 別[2] * 倍)
    elif (自己 := [x for x in 每們 if x[0] == 問]):
        別 = [x for x in 每們 if x[0] != 問 and _同單位(自己[0][1], x[1], 看)]
        if len(別) > 1:
            別 = [x for x in 別 if _單(看.叫(x[0])) == _單(看.叫(問))]
        if len(自己) != 1 or len(別) != 1:
            return None
        種們, 單位, 用了, 總名 = ([問, 別[0][0]], 自己[0][1], [自己[0][3], 別[0][3]], set())
        甲, 乙 = (自己[0][2], 別[0][2] * _同單位(單位, 別[0][1], 看))
    else:
        候 = []
        for 單位 in {o for g in 事們 for o in g[3:6] if isinstance(o, str) and o in 看.提過 and _常識(問, o, 看)}:
            別 = [h for h in 看.提過 if h != 問 and h != 單位 and _常識(h, 單位, 看) and (not _是總稱(h, [問], 看))]
            if len(別) == 1:
                候.append(([問, 別[0]], 單位, _常識(問, 單位, 看), _常識(別[0], 單位, 看)))
        if len(候) != 1:
            return None
        (種們, 單位, 甲, 乙), 用了, 總名 = (候[0], [], set())
    是全部 = lambda o: o in 總名 or _是總稱(o, 種們, 看)
    幾個, 多少 = ([], [])
    for g in 事們:
        if g in 用了:
            continue
        if g[0] in ('量', '移轉') and (值 := _數(g[5 if g[0] == '量' else 6])) is not None:
            物 = g[4 if g[0] == '量' else 5]
            if 物 not in 看.提過:
                return None
            倍 = _同單位(單位, 物, 看)
            if 倍 and 物 not in 種們:
                多少.append((值 * 倍, g))
            elif 是全部(物):
                幾個.append((值, g))
            else:
                return None
        elif g[0] == '加總' and (值 := _數(g[3])) is not None and ({re.sub('@.*', '', x).split('.')[-1] for x in g[4][1:]} == {*種們}):
            幾個.append((值, g))
        elif g[0] == '一共' and (值 := _數(g[4])) is not None and (g[3] in 種們):
            幾個.append((值, g))
        elif g[0] == '做量' and (值 := _數(g[6])) is not None and _做的那些(str(g[5]), 種們, 看):
            幾個.append((值, g))
        elif g[0] == '裝載' and (值 := _數(g[5])) is not None and 是全部(g[3]) and (倍 := _同單位(單位, g[4], 看)):
            多少.append((值 * 倍, g))
        elif g[0] == '量值' and (值 := _數(g[7])) is not None and ((看.叫(g[3]) if g[3] in 看.提過 else str(g[3])).split()[0].lower() in 查.用處的字('全部', '量和價錢的名字', '長度的名字')) and (倍 := _換成(單位, str(g[6]), 看)):
            多少.append((值 * 倍, g))
        elif g[0] == '率' and (值 := _數(g[3])) is not None and (str(g[6])[:1] == 'k') and 是全部(g[4]) and (倍 := _同單位(單位, g[5], 看)):
            多少.append((值 * 倍, g))
        elif g[0] == '率' and (值 := _數(g[6])) is not None and (str(g[3])[:1] == 'k') and (g[5] in 看.提過) and 是全部(g[5]) and any((h[0] == '量' and h[3] == g[4] for h in 事們)):
            幾個.append((值, g))
        elif g[0] == '率' and (值 := _數(g[6])) is not None and (str(g[3])[:1] == 'k') and (g[4] in 看.提過) and (not 看.提過[g[4]].多) and (not 是全部(g[4])) and (倍 := _同單位(單位, g[5], 看)):
            多少.append((值 * 倍, g))
        elif any((_數(x) is not None for x in g[3:] if isinstance(x, str))):
            return None
    if len({v for v, _ in 幾個}) != 1 or len({v for v, _ in 多少}) != 1 or 甲 == 乙:
        return None
    n, t = (幾個[0][0], 多少[0][0])
    得 = (t - n * 乙) / (甲 - 乙)
    if 得.denominator != 1 or not 0 <= 得 <= n:
        raise 分不清(題目沒說(f'{看.叫(種們[0])} 和 {看.叫(種們[1])} 一共 {n} 個，怎麼配都湊不出 {t} {看.叫(單位)}'))
    return (得, f'{n} 個全是 {看.叫(種們[1])} 就是 {n * 乙}，差 {t - n * 乙}；一個差 {甲 - 乙}')

def _各幾個沒說(要, 看) -> str:
    import 單位換算
    事們 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1].split('.')[0] != 要[1].split('.')[0]]
    每們 = _說每個的(事們, 看)
    for i, a in enumerate(每們):
        for b in 每們[:i]:
            if a[0] in 看.提過 and 單位換算.單位(看.提過[a[0]].字):
                句 = a[3][1].split('.')[0]
                if a[0] == b[0] and a[1] == b[1] and (a[2] != b[2]) and (b[3][1].split('.')[0] == 句 or sum((g[0] == '移轉' and g[5] == a[0] and (_數(g[6]) is not None) for g in 事們)) == 1) and (a[1] in 要[3:6]) and 看.提過.get(a[1]) and (看.提過[a[1]].類 == '錢') and any((g[0] == '移轉' and g[1].split('.')[0] != 句 and (g[5] == a[0]) and (_數(g[6]) is not None) for g in 事們)):
                    return f'{看.叫(a[0])} 有的 {b[2]}、有的 {a[2]}，買的是哪一種沒說'
                continue
            同一個 = {p for 格, p, _ in 看.文們(a[3]) if 格 == '底'} & {p for 格, p, _ in 看.文們(b[3]) if 格 == '底'}
            每字 = lambda g: {w.lower() for 格, _, w in 看.文們(g) if 格 == '依'} & {*查.用處的字('每一個')}
            if not (同一個 and 每字(a[3]) and 每字(b[3])) and a[0] == b[0] and (a[1] == b[1]) and (a[2] != b[2]) and (a[3][1].split('.')[0] == b[3][1].split('.')[0]) and (a[1] in 要[3:6]) and (sum((g[0] in ('量', '移轉') and a[0] in g[3:6] and any((_數(x) is not None for x in g[5:7] if isinstance(x, str))) for g in 事們)) < 2):
                return f'{看.叫(a[0])} 有的 {b[2]}、有的 {a[2]}，各有幾個沒說'
    return ''

def 整理(要, 看):
    if not (湊 := _湊([g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1].split('.')[0] != 要[1].split('.')[0] and g[1] not in {f[1] for f in getattr(看, '同問', ())}], 要, 看)):
        if (差 := _各幾個沒說(要, 看)):
            錢的 = any((看.提過.get(x) and 看.提過[x].類 == '錢' for x in 要[3:6] if isinstance(x, str)))
            raise 分不清(差 if 錢的 and '各有幾個' in 差 else 題目沒說(差))
        return None
    得, 說 = 湊
    物 = _問哪種(要, 看)
    誰 = next((x for x in [*要[3:5], *(p for g in 看.帳.事實 for p in g[3:5]), 物] if isinstance(x, str) and x in 看.提過))
    筆 = ['量', f'{要[1]}湊', 't0', 誰, 物, str(得)]
    看.抄來源(要, 筆, '持有')
    看.湊完了 = {g[1] for g in 看.帳.事實}
    看.當作.append((f'{看.叫(物)} {得} 個', 說))
    return ([筆], ['量', 要[1], 't0', 誰, 物, 'x'])
