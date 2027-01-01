# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 事實種類 import 分不清, 攤, 拿
_值在 = {'量': 5, '移轉': 6}

def _乘(v, 倍):
    try:
        return str(F(str(v)) * 倍)
    except ValueError:
        raise 分不清('有一筆是幾分沒說，還不會換成元')

def _值多少(字: str):
    import 單位換算
    u = 單位換算.單位(字.lower())
    if u:
        return F(u.factor) if u.dim == 單位換算.單位('cent').dim else None
    from 英文讀解_七六錢幣 import _面額表
    return F(_面額表()[字.lower()]) if 字.lower() in _面額表() else None
值多少 = _值多少

def _全是硬幣(事們, 要, 問: str, 看) -> bool:
    if 要[0] != '量' or 要[4] != 問:
        return False
    他有 = [f[4] for f in 事們 if f[0] == '量' and f[3] == 要[3] and (f[4] in 看.提過)]
    import 換成問的單位
    return bool(他有) and all((換成問的單位.是硬幣(看.提過[o].字) for o in 他有)) and (not any((f[0] == '移轉' and 問 in f for f in 事們)))

def 本來就值(題: str) -> str:
    import re
    import 換成問的單位
    import 數詞
    import 詞形
    if 'each' not in 題 and 'is worth' not in 題:
        return 題

    def 看看(m):
        v, 單 = (m['元'], 100) if m['元'] else (m['幾'], _值多少(m['單']) or 0)
        return m['幣'] if 換成問的單位.是硬幣(m['幣']) and F(v) * 單 == _值多少(m['幣']) else m[0]
    值 = '(?:\\$(?P<元>\\d*\\.?\\d+)|(?P<幾>\\d+) (?P<單>cents?|dollars?))'
    題 = re.sub(f'\\b(?P<幣>[a-z]+) \\({值} each\\)', 看看, 題)
    題 = re.sub(f'(?<=[.] )(?:Each|Every|One|A) (?P<幣>[a-z]+) (?:is|was) worth {值}\\. ', lambda m: '' if 看看(m) == m['幣'] and re.search(f"(?i)\\b(?:\\d+|{'|'.join(數詞.一到(20))}) {詞形.單(m['幣']) or m['幣']}s\\b", 題) else m[0], 題)
    return re.sub(f'\\b(?P<幣>[a-z]+),? (?:each )?worth {值}(?: each)?(?:,(?= and\\b)|(?=[.,]))', lambda m: 看看(m), 題)

def 換(事們, 要, 看):
    import 換成問的單位
    事們 = 換成問的單位.換(事們, 要, 看)
    問 = next((h for x in map(str, 攤(要[3:])) for h in [x.split('@')[0].split('.')[-1]] if h in 看.提過 and 看.提過[h].字.lower() in ('dollar', 'cent')), None)
    if not 問 or (看.提過[問].字.lower() == 'dollar' and '多少錢' not in 看.問法 and (not _全是硬幣(事們, 要, 問, 看))):
        return 事們
    說過值 = {f[4] for f in 事們 if f[0] == '率'}
    分們 = {h: 值 / _值多少(看.提過[問].字) for h, x in 看.提過.items() if h != 問 and h not in 說過值 and (x.類 != '人') and (值 := _值多少(x.字))}
    if not 分們:
        return 事們
    if 看.提過[問].字.lower() == 'cent' and 要[0] == '量' and ('合計' not in 看.問法) and any((f[0] == '量' and f[3:5] == 要[3:5] for f in 事們)) and (not any((拿(f[0]).是事件 for f in 事們))):
        raise 分不清('只問零錢，還是全部的錢換成幾分，沒說')
    算過 = {str(f[3]) for f in 事們 if f[0] == '率' and f[5] in 分們}
    出 = []
    for f in 事們:
        if not any((h in 分們 for x in map(str, 攤(f[3:])) for h in [x.split('@')[0].split('.')[-1]])) or 拿(f[0]).不進帳:
            出.append(f)
        elif f[0] in _值在:
            i = _值在[f[0]]
            出.append([*f[:3], *(問 if x in 分們 else x for x in f[3:i]), f[i] if str(f[i]) in 算過 else _乘(f[i], next((分們[x] for x in f[3:i] if x in 分們))), *f[i + 1:]])
        elif f[0] == '率' and f[5] in 分們 and (not any((h in str(攤([f[4], *f[7:]])) for h in 分們))):
            出.append([*f[:5], 問, _乘(f[6], 分們[f[5]]), *f[7:]])
        elif f[0] == '取分':
            出.append([問 if isinstance(x, str) and x in 分們 else x for x in f])
        elif f[0] == '比較' and f[6] in ('差', '倍') and (len(f) == 8):
            出.append([*f[:5], 問, f[6], _乘(f[7], 分們[f[5]]) if f[6] == '差' else f[7]])
        elif f[0] == '加總' and len((們 := {格.split('@')[0].split('.')[1] for 格 in f[4][1:]})) == 1 and (們 <= {*分們}):
            出.append([*f[:3], _乘(f[3], 分們[們.pop()]), ['部', *(f"{格.split('.')[0]}.{問}@{格.split('@')[1]}" for 格 in f[4][1:])]])
        else:
            raise 分不清('有幾分錢，還不會換成元一起算')
    出 = _合起來(出, 問, 看)
    新 = {f[1]: f for f in 出}
    併了 = {f[1] for f in 事們} - {*新}
    看.出 = [新.get(f[1], f) for f in 看.出 if f[1] not in 併了]
    return 出

def _合起來(事們, 元, 看) -> list:
    出, 有, 搬 = ([], {}, {})
    for f in 事們:
        if f[0] == '移轉' and f[5] == 元:
            單, 前 = (_值多少(_物(f, 看)), 搬.get((*f[3:5], f[1].split('.')[0])))
            if 前 and 單 not in 前[1]:
                前[0][6] = str(F(前[0][6]) + F(f[6]))
                前[1].add(單)
            else:
                出.append([*f])
                搬[*f[3:5], f[1].split('.')[0]] = (出[-1], {單})
        elif f[0] != '量' or f[4] != 元:
            出.append(f)
        elif f[3] not in 有:
            有[f[3]] = g = [*f]
            出.append(g)
        elif 有[f[3]][2] == f[2] and 有[f[3]][1].split('.')[0] == f[1].split('.')[0]:
            有[f[3]][5] = str(F(有[f[3]][5]) + F(f[5]))
        elif _值多少(_物(f, 看)) != _值多少(_物(有[f[3]], 看)):
            raise 分不清(f'{看.叫(f[3])} 前後講了幾元和幾分，是加起來還是只剩那些，說不準')
        else:
            出.append(f)
    return 出

def _物(f, 看) -> str:
    return next((字.lower() for 格, _, 字 in 看.文們(f) if 格 == '物'), '')
