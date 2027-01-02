# -*- coding: utf-8 -*-
import 螺旋語 as 語
import 移轉字
from 看表 import 指揮帳, 換空格, 源們
我 = '整理_接人'
交接版 = 1

def 補(行們: list, 回=None) -> list:
    import 大類小類
    帳, 源, 出 = (指揮帳(行們), 源們(行們), [])
    換過 = {d['原號'] for d in 語.取欄(行們, '展開')}
    for f in 帳.事實:
        if f[0] != '移轉' or f[1] in 換過 or f[1] not in 源 or (源[f[1]][4].replace('·', ' ') not in 移轉字.字['接上車的動作']):
            continue
        來, 去 = f[3:5]
        處 = 去 if 來 == '外' else 來 if 去 == '外' else ''
        if not 處.startswith('空') or (在 := 換空格(f, 帳.填)[3 if 處 == 來 else 4]) not in 帳.提過 or 帳.提過[在].類 == '人':
            continue
        上車 = 大類小類.是一種(帳.提過[在].字.split()[-1].lower(), 'vehicle')
        if 上車 == (去 == 處):
            continue
        號 = f'{f[1]}接'
        出 += [f"(移轉 {號} {f[2]} {('外' if 上車 else 在)} {(在 if 上車 else '外')} {f[5]} {f[6]})", f'(源 {號} {我} {源[f[1]][3]} pick·up _ (文 依@0 "{f[1]}"))', 語.行('衍生', 號, f[1], '在車上就是上車', 我), 語.行('展開', f[1], 號, '在車上就是上車', 我)]
    return 出
