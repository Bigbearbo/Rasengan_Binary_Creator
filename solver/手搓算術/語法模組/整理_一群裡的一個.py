# -*- coding: utf-8 -*-
import re
import 詞形
from 看表 import 指揮帳, 換空格
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _換字(行: str, 舊: str, 新: str) -> str:
    return re.sub(f'(?<!\\S){re.escape(舊)}(?=[\\s)])', lambda _: 新, 行)

def _是其中一個(個, 群) -> bool:
    return not 個.多 and 群.多 and (個.類 == 群.類) and (詞形.單(個.字.split()[-1]) == 詞形.單(群.字.split()[-1]))

def 收(行們: list) -> list:
    帳 = 指揮帳(行們)
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    for 率 in (g for g in 表 if g[0] == '率' and g[4] in 帳.提過 and 帳.提過[g[4]].多 and (not _數.fullmatch(str(g[6])))):
        群, 物 = (率[4], 率[5])
        個們 = [h for h, x in 帳.提過.items() if h != 群 and _是其中一個(x, 帳.提過[群])]
        if _數.fullmatch(str(率[3])) and ['性質', '一樣多'] not in 率:
            號們 = {g[1]: h for g in 表 if g[0] == '移轉' and g[5] == 物 for h in 個們 if (g[3] == h) != (g[4] == h) and 群 not in g[3:5]}
            行們 = [_換字(x, 號們[k], 群) if (k := (x[1:-1].split(' ')[1] if x.startswith('(移轉 ') else '')) in 號們 else x for x in 行們]
    return 行們
