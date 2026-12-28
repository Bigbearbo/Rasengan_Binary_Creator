# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
import 數詞
import 螺旋語 as 語
import 載入
_均分 = tuple(json.loads(載入.檔('概念/每一個裡面.json').read_text(encoding='utf-8'))['均分'])

def 餘行(總, 份數) -> str:
    總, 份數 = (F(總), F(份數))
    return 語.行('餘', 總, 份數, 總 // 份數, 總 % 份數)

def 是餘行(寫的) -> bool:
    return bool(語.取欄([寫的], '餘')) if isinstance(寫的, str) and 寫的.startswith('餘｜') else False

def 怎麼答(題: str, 行: str) -> tuple:
    from .裝滿幾份 import 說全給完
    d = 語.取欄([行], '餘')[0]
    每, 剩 = (F(d['每份']), F(d['剩']))
    if 說全給完(題):
        return (None, 0, f"題目說全部分完，可是 {d['總']} 分成 {d['份數']} 份分不盡，還剩 {剩}")
    if 每 < 1:
        return (None, 0, f"{d['總']} 個分給 {d['份數']} 份，一份不到一個")
    return (每, int(剩), '')

def _商餘(果: dict) -> tuple:
    return tuple((語.取欄([果['餘行']], '餘')[0][k] for k in ('每份', '剩'))) if 果.get('餘行') else (str(果.get('答')), '0')

def 沒算進去(題: str, 果: dict, 算) -> str:
    字 = {w: v for w, v in 數詞.整數詞().items() if v > 1}
    這次 = _商餘(果)
    for m in re.finditer(f'(?<![\\w.,/$])(?:\\d+(?![\\w/%]|[.,]\\d)|(?i:{數詞.串(字)})\\b(?!-))', 題):
        n = int(m[0]) if m[0].isdigit() else 字[m[0].lower()]
        if all((_商餘(新) == 這次 for x in (n + 1, 2 * n + 3) for 新 in [算(題[:m.start()] + str(x) + 題[m.end():])])):
            return m[0]
    return ''

def 看表(表: str, 為什麼: str, 行們: list) -> str:
    if not (m := re.search('量 (\\S+) 解出 (\\d+/\\d+) 不是整數（\\S+ 可數不可分', 為什麼)):
        return ''
    格 = m[1]
    率 = re.search(f'率\\([^,]+, (\\d+), [^,]+, {re.escape(格)}\\)', 表)
    平分 = any((w.lower() in _均分 for x in 行們 if x.startswith('(源') and ' 每一個 ' in x for w in re.findall('文 依@\\d+ "([^"]+)"', x)))
    if not 率 or not 平分 or (not re.search(f'(?m)^問 \\(?{re.escape(格)}\\)?$', 表)):
        return ''
    總 = F(m[2]) * int(率[1])
    return 餘行(總, int(率[1])) if 總.denominator == 1 else ''
