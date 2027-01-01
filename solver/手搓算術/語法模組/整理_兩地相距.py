# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 單位換算
import 看表
from 詞網帳 import wn

def _是長度(u: str) -> bool:
    info = 單位換算.單位(u) or 單位換算.單位(u.rstrip('s'))
    return bool(info and info.dim.startswith('長度'))

def _是時間(u: str) -> bool:
    info = 單位換算.單位(u) or 單位換算.單位(u.rstrip('s'))
    return bool(info and info.dim.endswith('時間'))

@lru_cache(None)
def _是地點名詞(原字: str) -> bool:
    w = 原字.lower().split('·')[0].strip()
    if not w or not w.isascii():
        return False
    ss = wn.synsets(w, 'n')[:3]
    if any((s.lexname() == 'noun.location' for s in ss)):
        return True
    return any((s.name().split('.')[0] in {'station', 'airport', 'island', 'harbor', 'village', 'town', 'city'} for s in ss))

def _複數名字(行們: list[str]) -> dict[str, tuple[str, bool]]:
    名 = {}
    for h in 行們:
        if not h.startswith('句｜'):
            continue
        parts = h.split('｜')
        if len(parts) < 3:
            continue
        for seg in parts[2].split('、'):
            m = re.match('([^=]+)=[^=]+=(.+?)@\\d+', seg.strip())
            if m:
                代號, 字 = (m.group(1), m.group(2))
                名[代號] = (字.split('·')[0], '·多' in 字)
    return 名

def _下一個編號(事實: list[tuple[str, ...]], 句前綴: str) -> str:
    用過 = {f[1] for f in 事實 if len(f) > 1 and f[1].startswith(句前綴 + '.')}
    k = 1
    while f'{句前綴}.{k}' in 用過:
        k += 1
    return f'{句前綴}.{k}'

def 補(行們: list[str]) -> list[str]:
    事實 = 看表.事實們(行們)
    if any((f[0] == '相隔' and len(f) >= 7 and (f[6] in ('靠近', '遠離')) for f in 事實)):
        return []
    率們 = [f for f in 事實 if f[0] == '做率' and len(f) >= 8 and _是長度(f[5]) and _是時間(f[6]) and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', f[7])]
    if len(率們) != 1 or len({f[3] for f in 率們}) != 1:
        return []
    率 = 率們[0]
    主, 動, 時點 = (率[3], 率[4], 率[2])
    if any((f[0] == '做量' and len(f) >= 7 and (f[3] == 主) and _是長度(f[5]) for f in 事實)):
        return []
    if 率[1] in (源 := 看表.源們(行們)) and '回程' in 源[率[1]][4]:
        return []
    名表 = _複數名字(行們)
    距們 = []
    for f in 事實:
        if f[0] == '尺寸' and len(f) >= 7 and (f[4] == '實長') and _是長度(f[5]) and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', f[6]):
            字, 多 = 名表.get(f[3], ('', False))
            if 多 and _是地點名詞(字):
                距們.append((f[1], f[5], f[6]))
        elif f[0] == '相隔' and len(f) >= 9 and (f[4] == '互相') and (f[5] == 'are') and _是長度(f[7]) and re.fullmatch('\\d+(?:\\.\\d+)?(?:/\\d+)?', f[8]):
            字, 多 = 名表.get(f[3], ('', False))
            if 多 and _是地點名詞(字):
                距們.append((f[1], f[7], f[8]))
    if len(距們) != 1:
        return []
    原號, 單位, 值 = 距們[0]
    句前綴 = 原號.split('.')[0]
    新號 = _下一個編號(事實, 句前綴)
    句號 = 句前綴.lstrip('S')
    新做量 = f'(做量 {新號} {時點} {主} {動} {單位} {值})'
    新源 = f'(源 {新號} 整理_兩地相距 句{句號} 兩地相距 _ (文 依@0 "{原號}"))'
    return [新做量, 新源]
