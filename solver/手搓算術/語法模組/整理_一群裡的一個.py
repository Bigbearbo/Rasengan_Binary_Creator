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

def _在誰那裡(號: str, 表: list, 在哪: dict, 說過: dict) -> dict:
    字們 = [(說過[g[3]].類 == '人', 說過[g[3]].字) for g in 表 if g[0] == '量' and g[4] == 號 and (g[3] in 說過) and (g[3] != '那裡')]
    字們 += [(False, x) for 源 in [號, *(g[1] for g in 表 if g[0] == '移轉' and 號 in g[3:5])] for x in 在哪.get(源, ()) if x.split()[-1] != 說過[號].字.split()[-1]]
    return {人: {frozenset(x.lower().split()) for 種, x in 字們 if 種 == 人} for 人 in {種 for 種, _ in 字們}}

def _明說的(個: str, 群們: list, 在: dict) -> list:
    像 = lambda 群, 比: any((比(a, b) for 人 in 在[個].keys() & 在[群].keys() for a in 在[個][人] for b in 在[群][人]))
    同 = [h for h in 群們 if 像(h, lambda a, b: a == b)]
    return 同 or [h for h in 群們 if not 像(h, lambda a, b: not (a <= b or b <= a))]

def _照成員(個: str, 群們: list, 員們: dict) -> list:
    是 = [h for h in 群們 if 個 in 員們.get(h, ((), ''))[0]]
    return 是 or [h for h in 群們 if h not in 員們 or str(len(員們[h][0])) != 員們[h][1]]

def _哪幾群(個: str, 群們: list, 員們: dict, 在: dict) -> list:
    照 = _照成員(個, 群們, 員們)
    return 照 if any((個 in 員們.get(h, ((), ''))[0] for h in 照)) else _明說的(個, 照, 在)

def 收(行們: list) -> list:
    帳 = 指揮帳(行們)
    說過 = 帳.說過好幾個()
    表 = [換空格(g, 帳.填) for g in 帳.事實]
    率們 = {g[4]: g for g in 表 if g[0] == '率' and g[4] in 說過 and 說過[g[4]].多 and (not _數.fullmatch(str(g[6]))) and _數.fullmatch(str(g[3])) and (['性質', '一樣多'] not in g)}
    歸們, 在哪, 出 = ([d for d in 語.取欄(行們, '歸')], {}, [])
    for d in 歸們:
        if d['哪種'] == '在哪':
            在哪.setdefault(d['代號'], []).append(d['值'])
    說好的 = {d['代號'] for d in 歸們 if d['哪種'] in ('裡的一個', '哪一群沒說')}
    員們 = {d['代號']: ({*d['成員'].split()}, d['個數']) for d in 語.取欄(行們, '集')}
    在 = {h: _在誰那裡(h, 表, 在哪, 說過) for h in 說過}
    for 個, x in 說過.items():
        群們 = [] if 個 in 說好的 else _哪幾群(個, [h for h, y in 說過.items() if h != 個 and _是其中一個(x, y)], 員們, 在)
        中們 = [率們[h] for h in 群們 if h in 率們]
        if not 中們 or len(中們) != len(群們) or len({g[5] for g in 中們}) != 1:
            continue
        群 = '+'.join(群們)
        搬 = [g for g in 表 if g[0] == '移轉' and g[5] == 中們[0][5] and ((g[3] == 個) != (g[4] == 個)) and (not {*群們} & {*g[3:5]})]
        if 搬:
            出.append(語.行('歸', 個, '裡的一個' if len(群們) == 1 else '哪一群沒說', 群, ' '.join([*(g[1] for g in 中們), *(g[1] for g in 搬)]), 我))
    return [*行們, *出]
