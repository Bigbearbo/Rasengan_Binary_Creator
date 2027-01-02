# -*- coding: utf-8 -*-
from __future__ import annotations
from fractions import Fraction as F
from functools import lru_cache

@lru_cache(None)
def 是容量(字: str) -> bool:
    import 詞形
    from 詞網帳 import wn
    w = 詞形.幹(str(字).lower()) or str(字).lower()
    return any((x.name() == 'volume_unit.n.01' for s in wn.synsets(w, 'n')[:3] for p in s.hypernym_paths() for x in p))

def _哪邊(要, 看) -> str:
    from 基本.查 import 字的用處
    from 概念 import 動作
    角 = 看.角色(要).split('·')
    if (x := next((x for x in ('流進', '流出') if x in 角), '')):
        return x
    原 = 看.原形(str(要[4]).strip('"'))
    if '淨多出來' in 字的用處(原):
        return '淨'
    return '流出' if 動作.看(原).手上 == '失' else ''

def 問多了多少(問句: str) -> str:
    import 詞形
    from 基本.查 import 字的用處
    字 = 問句.rstrip('?').split()
    if [w.lower() for w in 字[:2]] != ['by', 'how'] or len(字) < 6 or (not 是容量(字[3])):
        return ''
    動 = [i for i, w in enumerate(字[4:], 4) if '淨多出來' in 字的用處(詞形.動詞原形(w) or w)]
    if len(動) != 1:
        return ''
    久 = ' '.join(字[動[0] + 1:]).replace('after ', 'in ', 1)
    return f"x {字[3]} are added{(' ' + 久 if 久 else '')}."

def 開到關(事們: list) -> list:
    import 事實_時間點 as 鐘
    刻們 = [鐘.照寫的(f) for f in 事們 if f[0] == '事刻']
    if len(刻們) != 2 or 刻們[0][5] not in ('起', '刻') or 刻們[1][5] not in ('止', '刻'):
        return []
    return 刻們 if (刻們[0][5], 刻們[1][5]) == ('起', '止') or 刻們[0][1].split('.')[0] == 刻們[1][1].split('.')[0] or 刻們[0][4] == 刻們[1][4] else []

def _多久(要, 事們, 看, 誰們: set):
    from 事實_做量 import 單位 as _單位
    import 事實_時間點 as 鐘
    們 = {F(str(f[6])) * _單位(f[5])[1] for f in (*看.同問, *事們) if f[0] == '做量' and _單位(f[5])[0] == '時' and _是數(f[6]) and (看.角色(f).split('·')[0] not in ('停', '其中停'))}
    if (刻們 := 開到關(事們)):
        單, 久 = 鐘.相減(*刻們, 鐘.隔幾天(*刻們))
        們.add(F(str(久)) * _單位(單)[1])
    照 = [f for f in 事們 if f[0] == '做量' and '照平均' in 看.角色(f).split('·') and (f[3] in 誰們) and (_單位(f[5])[0] == '時') and _是數(f[6])]
    if 照 and len((別 := [f for f in 事們 if f[0] == '做量' and f not in 照 and (_單位(f[5])[0] == '時') and _是數(f[6]) and (看.角色(f).split('·')[0] not in ('停', '其中停'))])) == 1 and (not 刻們) and (not any((f[0] == '做量' for f in 看.同問))):
        return sum((F(str(f[6])) * _單位(f[5])[1] for f in (*別, *照)))
    return 們.pop() if len(們) == 1 else None

def _是數(v) -> bool:
    try:
        F(str(v))
        return True
    except ValueError:
        return False

def 歸到桶(事們: list, 看) -> list:
    from 事實_做量 import 單位 as _單位
    from 概念.多久到幾公升 import 量水的
    流們 = [g for g in 事們 if g[0] == '做流' and any((f[0] == '做率' and f[3:5] == g[3:5] and (f[1].split('.')[0] == g[1].split('.')[0]) and 量水的(_單位(f[5])[0].split('·of·')[0]) for f in 事們))]
    借過 = lambda g: g[3] in g[6:8] and g[3] in 看.提過 and (看.提過[g[3]].類 != '人') and ('外' not in g[6:8])
    if any((借過(g) for g in 流們)):
        事們 = [[*g[:6], *('外' if x == g[3] else x for x in g[6:8]), *g[8:]] if g in 流們 and 借過(g) else g for g in 事們]
        return 歸到桶(事們, 看)
    沒寫 = lambda x: str(x).startswith('空')
    自己 = {x for g in 流們 for x in g[6:8] if x == g[3] or 沒寫(x)}
    別的 = {x for g in 流們 for x in g[6:8] if x not in ('外', g[3]) and (not 沒寫(x))} | {f[3] for f in 事們 if f[0] == '量' or (f[0] == '裝載' and f[4] == '外')} | {f[3] for f in 看.帳.事實 if f[0] == '率' and ['性質', '上限'] in f}
    別的 = 別的 or {x for x in 自己 if 沒寫(x)}
    if not 自己 - 別的 or len(別的) != 1:
        return 事們
    桶 = next(iter(別的))
    return [[*g[:6], *(桶 if (x == g[3] or 沒寫(x)) and x not in 別的 else x for x in g[6:8]), *g[8:]] if g in 流們 else g for g in 事們]

def 問流了多少(要: list, 事們: list, 看) -> list:
    if 要[0] != '移轉' or '外' not in 要[3:5] or 要[-1] != 'x' or (not 是容量(看.叫(要[5]).split(' of ')[0])):
        return 要
    有率 = lambda g: any((f[0] == '做率' and f[3:5] == g[3:5] and (f[1].split('.')[0] == g[1].split('.')[0]) for f in 事們))
    流們 = [g for g in 事們 if g[0] == '做流' and 有率(g)]
    進, 出 = (any((g[6] == '外' for g in 流們)), any((g[7] == '外' for g in 流們)))
    單 = 看.叫(要[5]).split(' of ')[0]
    if 進 and 出 and (要[3] == '外') and (_哪邊([*要[:4], 看.動詞(要)], 看) == '淨'):
        return ['做量', *要[1:3], '無', 'added', 單, 'x']
    邊 = ['流出'] * (出 and 要[4] == '外') or ['流進'] * (進 and 要[3] == '外')
    去處 = {x for g in 流們 for x in g[6:8] if x != '外'}
    if not 邊 and 流們 and (len({(g[3], g[6] == '外') for g in 流們}) == 1) and all((x == 流們[0][3] or x not in 看.提過 or 看.提過[x].類 in ('單位', '時間') for x in 去處)):
        邊 = ['流進' if 流們[0][6] == '外' else '流出']
    if not 邊:
        return 要
    新 = ['做量', *要[1:3], '無', 看.動詞(要), 單, 'x']
    看.抄來源(要, 新, '做' if len(流們) > 1 and (not 進 * (要[3] == '外') + 出 * (要[4] == '外')) else f'做·{邊[0]}')
    return 新

def 滿出來(事們: list, 桶: str, 看) -> bool:
    from 事實_做量 import 單位 as _單位, 每幾 as _每幾
    限 = [F(str(f[6])) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '率' and f[3] == 桶 and (['性質', '上限'] in f) and _是數(f[6])]
    有 = [F(str(f[5])) for f in 事們 if f[0] == '量' and f[3] == 桶 and _是數(f[5]) and (not f[1].endswith('滿'))]
    有 = 有 or [限[0] * F(str(f[5])) for f in 看.帳.事實 if len(限) == 1 and f[0] == '裝載' and (f[3] == 桶) and (f[4] == '外') and _是數(f[5])]
    if len(限) != 1 or len(有) != 1:
        return False
    多 = 有[0]
    for g in 事們:
        if g[0] != '做流' or 桶 not in g[6:8]:
            continue
        率 = [f for f in 事們 if f[0] == '做率' and f[3:5] == g[3:5] and (f[1].split('.')[0] == g[1].split('.')[0]) and _是數(f[7])]
        久 = [f for f in 事們 if f[0] == '做量' and f[3:5] == g[3:5] and (_單位(f[5])[0] == '時') and _是數(f[6])]
        if len(率) != 1 or len(久) != 1:
            return False
        多 += (1 if g[7] == 桶 else -1) * F(str(率[0][7])) / (_單位(率[0][6])[1] * _每幾(率[0])) * F(str(久[0][6])) * _單位(久[0][5])[1]
    return 多 > 限[0]

def 算(要, 事們, 看) -> tuple | None:
    import 單位換算
    from 事實_做量 import 單位 as _單位, 每幾 as _每幾
    if 要[0] != '做量' or str(要[6]) != 'x' or _單位(要[5])[0] in ('時', '長') or (not (哪邊 := _哪邊(要, 看))):
        return None
    事們 = 歸到桶([看.換(f, 看.帳.填) for f in 看.帳.事實 if 'x' not in map(str, f)], 看)
    流們 = [(f, g) for f in 事們 if f[0] == '做率' and _是數(f[7]) for g in 事們 if g[0] == '做流' and g[1].split('.')[0] == f[1].split('.')[0] and (g[3:5] == f[3:5])]
    進, 出 = ([f for f, g in 流們 if g[6] == '外' and g[7] != '外'], [f for f, g in 流們 if g[7] == '外' and g[6] != '外'])
    桶 = {x for _, g in 流們 for x in g[6:8] if x != '外'}
    只一條 = [f for f in 事們 if f[0] == '做率' and _是數(f[7]) and 是容量(_單位(f[5])[0])]
    if 哪邊 != '淨' and len(只一條) == 1 and (not any((f is 只一條[0] for f in (出 if 哪邊 == '流進' else 進)))):
        流們, 桶 = ([(只一條[0], None)], {''})
        進 = 出 = 只一條
    if len(桶) != 1 or not (進 and 出 or (哪邊 != '淨' and '·' in 看.角色(要))) or len(流們) != sum((f[0] == '做率' for f in 事們)):
        return None
    if 哪邊 == '淨' and any((f[3] == 要[3] and f[3] not in 桶 and (看.原形(str(f[4])) == 看.原形(str(要[4]))) for f, _ in 流們)):
        return None
    from 事實_做量 import 不知進出 as _不知進出
    if (沒 := _不知進出(事們, 看)):
        return (None, 沒)
    算的 = {'流進': 進, '流出': 出, '淨': [*進, *出]}[哪邊]
    if not 算的:
        return None
    久 = _多久(要, 事們, 看, {f[3] for f, _ in 流們})
    if 久 is None:
        return (None, '進出了多久，沒說清楚')
    裡面 = {x.partition('·of·')[2] for x in (*(str(f[5]) for f in 算的), str(要[5]))} - {''}
    只看單位 = lambda x: str(x)
    if len(裡面) == 1:
        只看單位 = lambda x: str(x).partition('·of·')[0]
    倍們 = [F(1) if _單位(只看單位(f[5])) == _單位(只看單位(要[5])) else 單位換算.倍(_單位(只看單位(f[5]))[0], _單位(只看單位(要[5]))[0]) for f in 算的]
    if None in 倍們:
        return (None, '進出的單位跟問的對不起來')
    每分 = [(1 if f in 進 or 哪邊 == '流出' else -1, F(str(f[7])) * 倍 / (_單位(f[6])[1] * _每幾(f))) for f, 倍 in zip(算的, 倍們)]
    if sum((正 * v for 正, v in 每分)) < 0:
        from 事實種類 import 題目沒說
        return (None, 題目沒說('出去的比進來的多，是變少，不是變多'))
    return ('(' + ' + '.join((f'({正 * v})' for 正, v in 每分)) + f') * ({久})', '')
