# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 事實種類 import 分不清, 攤, 拿
_值在 = {'量': 5, '移轉': 6}

def _除百(v):
    try:
        return str(F(str(v)) / 100)
    except ValueError:
        raise 分不清('有一筆是幾分沒說，還不會換成元')

def 換(事們, 要, 看):
    import 換成問的單位
    事們 = 換成問的單位.換(事們, 要, 看)
    分們 = {h for h, x in 看.提過.items() if x.類 == '錢' and x.字.lower() == 'cent'}
    元 = next((x for x in map(str, 攤(要[3:])) for h in [x.split('@')[0].split('.')[-1]] if h in 看.提過 and 看.提過[h].字.lower() == 'dollar'), None)
    if '多少錢' not in 看.問法 or not 分們 or (not 元):
        return 事們
    元 = 元.split('@')[0].split('.')[-1]
    算過 = {str(f[3]) for f in 事們 if f[0] == '率' and f[5] in 分們}
    出 = []
    for f in 事們:
        if not any((h in 分們 for x in map(str, 攤(f[3:])) for h in [x.split('@')[0].split('.')[-1]])) or 拿(f[0]).不進帳:
            出.append(f)
        elif f[0] in _值在:
            i = _值在[f[0]]
            出.append([*f[:3], *(元 if x in 分們 else x for x in f[3:i]), f[i] if str(f[i]) in 算過 else _除百(f[i]), *f[i + 1:]])
        elif f[0] == '率' and f[5] in 分們 and (not any((h in str(攤([f[4], *f[7:]])) for h in 分們))):
            出.append([*f[:5], 元, _除百(f[6]), *f[7:]])
        elif f[0] == '取分':
            出.append([元 if isinstance(x, str) and x in 分們 else x for x in f])
        elif f[0] == '比較' and f[6] in ('差', '倍') and (len(f) == 8):
            出.append([*f[:5], 元, f[6], _除百(f[7]) if f[6] == '差' else f[7]])
        elif f[0] == '加總' and all((格.split('@')[0].split('.')[1] in 分們 for 格 in f[4][1:])):
            出.append([*f[:3], _除百(f[3]), ['部', *(f"{格.split('.')[0]}.{元}@{格.split('@')[1]}" for 格 in f[4][1:])]])
        else:
            raise 分不清('有幾分錢，還不會換成元一起算')
    出 = _合起來(出, 元, 看)
    新 = {f[1]: f for f in 出}
    看.出 = [新.get(f[1], f) for f in 看.出]
    return 出

def _合起來(事們, 元, 看) -> list:
    出, 有 = ([], {})
    for f in 事們:
        if f[0] != '量' or f[4] != 元:
            出.append(f)
        elif f[3] not in 有:
            有[f[3]] = g = [*f]
            出.append(g)
        elif 有[f[3]][2] == f[2] and 有[f[3]][1].split('.')[0] == f[1].split('.')[0]:
            有[f[3]][5] = str(F(有[f[3]][5]) + F(f[5]))
        elif ('cent' in _物(f, 看)) != ('cent' in _物(有[f[3]], 看)):
            raise 分不清(f'{看.叫(f[3])} 前後講了幾元和幾分，是加起來還是只剩那些，說不準')
        else:
            出.append(f)
    return 出

def _物(f, 看) -> str:
    return next((字.lower() for 格, _, 字 in 看.文們(f) if 格 == '物'), '')
