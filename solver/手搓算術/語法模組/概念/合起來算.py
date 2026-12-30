# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _倍(甲: str, 乙: str):
    import 換成問的單位
    return F(1) if 甲.rstrip('s') == 乙.rstrip('s') else 換成問的單位.倍(甲, 乙)

def _是時間(名: str) -> bool:
    import 換成問的單位
    return bool(名 and (u := 換成問的單位._單位(名)) and (u.dim == '時間'))

def _末(名: str) -> str:
    from .每份連著乘 import _原形
    return _原形(名.lower().split()[-1]) if 名 else ''

def _合起來多快(句們: list, 們: list) -> tuple:
    from .每份連著乘 import _原形
    全 = ' '.join(句們)
    if _有('不碰快', 全):
        return (None, '')
    快們 = []
    for i, 句 in enumerate(句們):
        for m in re.finditer(f"(?i){字()['每段時間']}", 句):
            這 = [x for x in 們 if x.句 == i and x.名 and (not _是時間(x.名))]
            前 = [x for x in 這 if x.起 < m.start()]
            快們.append(((前 or 這 or [None])[-1], m['時'].lower(), i))
    if len(快們) != 1 or 快們[0][0] is None:
        return (None, '')
    x, 時, 句號 = 快們[0]
    別 = [y for y in 們 if y is not x]
    久 = {(y.值, _原形(y.名)) for y in 別 if _是時間(y.名)}
    量 = {y.值 for y in 別 if _末(y.名) == _末(x.名)}
    台 = {y.值 for y in 別 if (y.句, y.起) < (x.句, x.起) and (not _是時間(y.名)) and (_末(y.名) != _末(x.名))}
    if any((y.值 not in 台 and (not _是時間(y.名)) and (_末(y.名) != _末(x.名)) for y in 別)):
        return (None, '')
    if len(台) != 1 or len(量) + len(久) != 1 or any((y.型 == '錢' for y in 們)) or (x.值 <= 0):
        return (None, '')
    做的 = {_末(y.名) for y in 別 if y.值 in 台 and (not _是時間(y.名))}
    if any((做的 & {*map(_原形, m['誰'].lower().split())} for m in re.finditer(f"(?i){字()['只問一個']}", 句們[-1]))):
        return (None, '')
    台 = 台.pop()
    if _有('一個一個', 句們[句號]):
        率 = x.值 * 台
    elif _有('合起來', 全):
        率 = x.值
    else:
        return (None, '')
    怎麼, 問 = (f'合起來每 {時} {率}', 句們[-1])
    if 量:
        if not (m := _有('問多久', 問)):
            return (None, '')
        倍 = _倍(時, _原形(m['時'].lower())) if m['時'] else F(1)
        多 = 量.pop()
        return (None, '') if 倍 is None else (str(多 / 率 * 倍), 怎麼 + f'，{多} ÷ {率}')
    值, 單 = 久.pop()
    倍 = _倍(單, 時)
    問物 = {_原形(w) for w in re.findall('[a-z]+', m[1].lower())} if (m := re.search('(?i)\\bhow (?:many|much) ((?:[a-z]+ ){1,4})', 問)) else set()
    if 倍 is None or (_末(x.名) not in 問物 and (not {_原形(w) for w in x.串} & 問物)):
        return (None, '')
    return (str(率 * 值 * 倍), 怎麼 + f'，× {值}')

def _合起來平均(句們: list, 們: list) -> tuple:
    from .每份連著乘 import _原形, _是人
    問句 = 句們[-1]
    if not _有('平均', 問句) or _有('給了平均', ' '.join(句們[:-1])):
        return (None, '')
    每 = _原形(m['每'].lower()) if (m := _有('問每', 問句)) else ''
    速 = bool(_有('平均速度', 問句))
    if any((_有('單價', 句們[x.句][x.迄:]) for x in 們)):
        return (None, '')
    們 = [x for x in 們 if x.名]
    正好 = {每} if any((_末(x.名) == 每 for x in 們)) else set()
    是份 = lambda x: _末(x.名) in 正好 or (速 and _是時間(x.名)) or (not 正好 and bool(每) and _是人(每) and (x.型 in ('人', '一群人')))
    份們 = [x for x in 們 if 是份(x)]
    又說 = [x for x in 份們 if 2 * x.值 == sum((y.值 for y in 份們)) and re.search('(?i)\\b(?:all|all the|these|those) $', 句們[x.句][:x.起])]
    身份 = [x for x in 份們 if x not in 又說]
    物們 = [x for x in 們 if not 是份(x)]
    常 = max((_末(x.名) for x in 物們), key=[_末(x.名) for x in 物們].count, default='')
    物們 = [x for x in 物們 if _末(x.名) == 常 or x.值 != len(身份)]
    if len(身份) < 2 or len(物們) != len(身份) or len({_末(x.名) for x in 物們}) != 1 or any((x.值 <= 0 for x in 身份)):
        return (None, '')
    照 = sorted([*身份, *物們], key=lambda x: (x.句, x.起))
    if any(((a in 身份) == (b in 身份) or a.句 != b.句 for a, b in zip(照[::2], 照[1::2]))):
        return (None, '')
    總, 幾 = (sum((x.值 for x in 物們)), sum((x.值 for x in 身份)))
    return (str(總 / 幾), f'合起來 {總}，{幾} 份')

def 答(題: str) -> tuple:
    題 = 題.replace('—', ', ')
    if not 題.isascii() or not re.search('\\?\\s*$', 題) or _有('不碰', 題):
        return (None, '')
    from .認角色 import 讀數
    句們, 們, _ = 讀數(題)
    if len(們) < 3:
        return (None, '')
    得, 怎麼 = _合起來平均(句們, 們)
    return (得, 怎麼) if 得 is not None else _合起來多快(句們, 們)
