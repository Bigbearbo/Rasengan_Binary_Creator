# -*- coding: utf-8 -*-
import re
import 數詞
import 螺旋語 as 語
import 詞形
from 看表 import 指揮帳, 換空格
我 = '整理_一群裡的一個'
_數 = re.compile('\\d+(?:\\.\\d+|/\\d+)?')

def _修(名: str) -> set:
    return {w for w in 名.lower().split()[:-1] if w not in 數詞.第幾}

def _是其中一個(個, 群) -> bool:
    return not 個.多 and 群.多 and (個.類 == 群.類 or ('未定' in (個.類, 群.類) and '人' not in (個.類, 群.類))) and (詞形.單(個.字.split()[-1]) == 詞形.單(群.字.split()[-1])) and (_修(個.字) <= _修(群.字))

def 收(行們: list) -> list:
    帳 = 指揮帳(行們)
    說過 = 帳.說過好幾個()
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    率們 = {g[4]: g for g in 表 if g[0] == '率' and g[4] in 說過 and 說過[g[4]].多 and (not _數.fullmatch(str(g[6]))) and _數.fullmatch(str(g[3])) and (['性質', '一樣多'] not in g)}
    出 = []
    for 個, x in 說過.items():
        群們 = [h for h, y in 說過.items() if h != 個 and _是其中一個(x, y)]
        中們 = [率們[h] for h in 群們 if h in 率們]
        if not 中們 or len(中們) != len(群們) or len({g[5] for g in 中們}) != 1:
            continue
        群 = '+'.join(群們)
        搬 = [g for g in 表 if g[0] == '移轉' and g[5] == 中們[0][5] and ((g[3] == 個) != (g[4] == 個)) and (not {*群們} & {*g[3:5]})]
        if 搬:
            出.append(語.行('歸', 個, '裡的一個', 群, ' '.join([*(g[1] for g in 中們), *(g[1] for g in 搬)]), 我))
    return [*行們, *出]
