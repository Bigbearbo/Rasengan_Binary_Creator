# -*- coding: utf-8 -*-
from __future__ import annotations
import calendar
import re
import 數詞
from 事實種類 import 題目沒說
日 = [x for x in calendar.day_name]
月 = [x for x in calendar.month_name if x]
_尾 = {'last', 'final'}

def _格名(文: str, 幾個: int) -> tuple:
    for 們, 叫 in ((日, 'day'), (月, 'month')):
        式 = '|'.join(們)
        if (m := re.search(f'\\b(?:from )?({式}) (?:to|through) ({式})\\b', 文, re.I)):
            甲, 乙 = (們.index(m[1].capitalize()), 們.index(m[2].capitalize()))
            名 = [們[(甲 + i) % len(們)] for i in range((乙 - 甲) % len(們) + 1)]
            return (名, 叫) if len(名) == 幾個 else ([], '')
        if (m := re.search(f'\\b(?:{式})(?:, (?:{式}))+,? and (?:{式})\\b', 文)):
            名 = re.findall(式, m[0])
            return (名, 叫) if len(名) == 幾個 else ([], '')
    整 = {k: v for k, v in 數詞.整數詞(百=False, 打=False).items()}
    for m in re.finditer('\\b(?:in|on|over|for|during|of|at) (?:the |these |those )?(?:first |past |last )?([a-z]+|\\d+) ([a-z]+s)\\b', 文.lower()):
        if (int(m[1]) if m[1].isdigit() else 整.get(m[1])) == 幾個:
            return ([''] * 幾個, m[2].removesuffix('s'))
    return ([], '')

def 問(問句: str, 文: str, 列: list, 名詞: set):
    from . import 一列數 as 列數
    from .一列數的動作 import _認得
    名們, 叫 = _格名(文, len(列))
    if not 名們:
        return None
    整 = 數詞.整數詞(百=False, 打=False)
    序 = '|'.join(數詞.第幾)
    問句 = re.sub(f'(?i)\\b((?:{序})) and (?:the )?((?:{序}|last)) {叫}s\\b', f'\\1 {叫} and the \\2 {叫}', 問句)
    詞 = [w.strip('.,?').removesuffix("'s") for w in 問句.split()]
    指, 用過 = ([], set())
    i = 0
    while i < len(詞):
        w = 詞[i].lower()
        後 = [x.lower() for x in 詞[i + 1:i + 3]]
        if 詞[i] in 日 + 月:
            if 詞[i] not in 名們:
                raise 列數.不乘(題目沒說(f'{詞[i]} 有多少沒說'))
            指.append([名們.index(詞[i])])
            用過.add(i)
        elif (w in 數詞.第幾 or w in _尾) and 後 and (後[0].removesuffix('s') == 叫):
            k = len(列) if w in _尾 else 數詞.第幾[w]
            if k > len(列):
                raise 列數.不乘(題目沒說(f'只有 {len(列)} 個，沒有第 {k} 個'))
            指.append([k - 1])
            用過 |= {i, i + 1}
        elif w in ('first', 'last') and len(後) == 2 and (後[1] == 叫 + 's') and (幾 := (int(後[0]) if 後[0].isdigit() else 整.get(後[0]))):
            if 幾 >= len(列):
                return None
            指.append(list(range(幾)) if w == 'first' else list(range(len(列) - 幾, len(列))))
            用過 |= {i, i + 1, i + 2}
        i += 1
    餘 = [w.lower() for i, w in enumerate(詞) if i not in 用過]
    if not 指 or any((re.search('\\d', w) or w in 整 for w in 餘)):
        return None
    比 = {*餘} & {'more', 'fewer', 'less', 'difference', 'greater', 'higher', 'lower'}
    合 = {*餘} & {'altogether', 'total', 'combined', 'together'} or 'in all' in ' '.join(餘)
    平 = {*餘} & 列數._表()['平均']
    小 = {'how', 'many', 'much', 'what', 'was', 'than', 'far', 'long', 'between', 'in', 'all', 'number', 'per', *列數._命令()}
    if not _認得([w for w in 餘 if w and w not in 小 | {*比} | {'altogether', 'total', 'combined', 'together'} | {*平}], 名詞):
        return None
    和 = [sum((列[k] for k in ks)) for ks in 指]
    if len(指) == 1 and (not 比) and (len(指[0]) > 1 or not 平):
        return (和[0] / len(指[0]) if 平 else 和[0], f"第 {'、'.join((str(k + 1) for k in 指[0]))} 個")
    if len(指) == 2 and 比 and (not 合) and (not 平):
        差 = 和[0] - 和[1]
        if 'difference' in 比:
            return (abs(差), '兩格差多少')
        if 'than' not in 餘:
            return None
        差 = -差 if 比 & {'fewer', 'less', 'lower'} else 差
        if 差 < 0:
            raise 列數.不乘('問的方向跟大小相反')
        return (差, '兩格差多少')
    if len(指) >= 2 and (not 比) and ('and' in 餘) and (not 平) and (not {k for k in 指[0]} & {k for ks in 指[1:] for k in ks}):
        return (sum(和), '那幾格合起來')
    return None

def 說得出那格(題: str) -> str:
    from . import 一列數 as 列數
    v, _, 行 = 列數.答(題)
    if v is not None and 列數.挑了格(行):
        return v
    from . import 照規律
    return 照規律.答(題)[0] or ''
