# -*- coding: utf-8 -*-
import re
import 螺旋語 as 語
import 詞形
from 看表 import 事實們, 指揮帳, 換空格
交接版 = 1
_我 = '整理_那堆變多'

def _同一種(甲: str, 乙: str) -> bool:
    單 = lambda w: 詞形.單(w.lower()) or w.lower()
    return 單(甲) == 單(乙)

def 補(行們: list, 回=None) -> list:
    帳 = 指揮帳(行們)
    表 = [換空格(f, 帳.填) for f in 事實們(行們)]
    有的 = [f for f in 表 if f[0] == '量' and len(f) > 5 and (f[3] in 帳.提過) and (f[4] in 帳.提過)]
    出 = []
    for f in 表:
        if f[0] != '升降' or len(f) < 9 or f[6] != '差' or (f[5] not in ('升', '降')) or (not re.fullmatch('[1-9]\\d*', str(f[8]))):
            continue
        那堆 = [g for g in 有的 if g[3] in (f[3], f[4]) and _同一種(帳.提過[g[4]].字, str(f[7]).strip('"'))]
        處們, 物們 = ({g[3] for g in 那堆}, {g[4] for g in 那堆})
        if len(處們) != 1 or len(物們) != 1:
            continue
        處, 物, 號 = (next(iter(處們)), next(iter(物們)), f'{f[1]}進出')
        來, 去 = ('外', 處) if f[5] == '升' else (處, '外')
        出 += [f'(移轉 {號} {f[2]} {來} {去} {物} {f[8]})', f'''(源 {號} {_我} 句{f[1][1:].split('.')[0]} {('gain' if f[5] == '升' else 'lose')} _ (文 依@0 "{f[1]}"))''', 語.行('衍生', 號, f'{f[1]} {那堆[0][1]}', '變多就是進來', _我), 語.行('展開', f[1], 號, '變多就是進來', _我)]
    return 出
