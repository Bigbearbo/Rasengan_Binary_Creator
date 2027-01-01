# -*- coding: utf-8 -*-
import 螺旋語 as 語
import 詞形
from 看表 import 指揮帳

def 補(行們: list) -> list:
    帳 = 指揮帳(行們)
    原句 = {d['號']: d['原句'] for d in 語.取欄(行們, '拆')}
    句號 = lambda f: f[1][1:].split('.')[0]
    換 = {}
    for g in 帳.事實:
        if g[0] != '量' or 帳.填.get(g[3]) != '那裡' or g[4] not in 帳.提過 or (句號(g) not in 原句):
            continue
        名 = 詞形.單(帳.提過[g[4]].字.lower())
        做的 = [f for f in 帳.事實 if f[0] == '做量' and 原句.get(句號(f)) == 原句[句號(g)] and (str(f[6]) == str(g[5])) and (詞形.單(f[5].replace('·', ' ').lower()) == 名) and (f[3] in 帳.提過) and (帳.提過[f[3]].類 == '人')]
        別處 = any((f is not g and f[0] in ('量', '移轉') and (g[4] in f[3:6]) and (句號(f) < 句號(g)) for f in 帳.事實))
        if len(做的) == 1 and (not 別處):
            換[g[3]] = (做的[0][3], 做的[0][1])
    if not 換:
        return 行們
    主 = {g[1]: 換[g[3]] for g in 帳.事實 if g[3] in 換}
    出 = []
    for x in 行們:
        d = 語.取欄([x], '填')[0] if 語.種類(x) == '填' else {}
        新 = 換.get(d.get('代號')) or (d.get('填了') == '那裡' and next((v for k, v in 主.items() if d['依據'].startswith(f'{k} ')), None))
        出.append(語.行('填', d['代號'], 新[0], f'{新[1]} 就是他做好的那幾個', '', '整理_做好的') if 新 else x)
    return 出
