# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 數詞
import 螺旋語 as 語
from 事實種類 import 題目沒說
from .一格比一格 import _換數
from .試算_連乘 import 不乘

@lru_cache(None)
def _表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}

def _補幾倍(句: str):
    差 = '|'.join(_表()['差'])
    倍 = '|'.join(數詞.倍數詞)
    m = re.search(f'\\b(?:(?P<字>{倍})|(?P<數>\\d+) times) (?:(?:the|that|this|its) (?:{差})\\b|as (?:many|much)(?: [a-z]+)? as (?:was|were|is|are) (?:{差})\\b)', 句.lower())
    return None if not m else F(數詞.倍數詞[m['字']]) if m['字'] else F(m['數'])

def _兩個數(句們: list) -> tuple:
    import 基本
    全 = []
    for k, 句 in enumerate(句們):
        行 = 基本.讀(句)
        數們 = [d for d in 語.取欄(行, '數') if d['值'][:1].isdigit() and d['原字'].lower() not in 數詞.冠 and d['位']]
        差位 = [m.start() for m in re.finditer('[a-z]+', 句.lower()) if m[0] in _表()['差']]
        全 += [(k, F(d['值']), min((abs(int(d['位']) - p) - (4 if int(d['位']) > p and 句[p:int(d['位'])].split()[-1:] == ['by'] else 0) * 10 for p in 差位), default=999)) for d in 數們]
    if len(全) != 2 or 全[0][2] == 全[1][2]:
        raise 不乘('不是剛好一個目標、一個差')
    差, 目標 = sorted(全, key=lambda x: x[2])
    if 差[2] == 999 or 目標[1] <= 差[1]:
        raise 不乘('分不出哪個是差')
    if not {*re.findall('[a-z]+', ' '.join(句們).lower())} & _表()['目標'] and (not re.search('\\bmissing \\d+ of (?:its|the|her|his|their) \\d', ' '.join(句們))):
        raise 不乘('沒說目標')
    return (目標[1], 差[1])

def 自己交代完(行們: list) -> bool:
    return bool(行們)

def 答(題: str) -> tuple:
    import 接基本行
    import 題文正規
    if 接基本行.中文題(題) or not _表()['差'] & {*re.findall('[a-z]+', 題.lower())}:
        return (None, '沒說差多少', [])
    *前, 問 = [y[:1].upper() + y[1:] for x in 題文正規.切句(_換數(題)) for y in re.split(',? and (?=(?:the (?:next|second|later)|another|a (?:second|later)) )', x)]
    補們 = [(k, v) for k, s in enumerate(前) if (v := _補幾倍(s)) is not None]
    字 = {*re.findall('[a-z]+', 問.lower())}
    比別人 = any((re.search('\\bthan (?:[A-Z]|his|her|their|the)', s) for s in 前)) or len({w for s in 前 for w in re.findall('(?<!^)\\b[A-Z][a-z]+', s)}) > 1
    if not 補們 and (not 比別人) and ('plan' not in 字) and (len(前) in (1, 2)) and (not 字 & (_表()['差'] | _表()['超過'] | _表()['後來'] | _表()['目標'] | {'more', 'still'})) and re.search('\\bhow many\\b.*\\b(?:did|does|were|was|are|is|has|have)\\b', 問.lower()):
        try:
            目標, 差 = _兩個數(前)
        except 不乘 as e:
            return (None, str(e), [])
        return (str(目標 - 差), '', [語.行('幾次', '', '', 目標, '目標', '', ''), 語.行('幾次', '', '', 差, '差', '', ''), 語.行('幾次', '', '', '', '問的是', '', '先來的')])
    if len(補們) != 1:
        return (None, '沒說補了幾倍的差', [])
    try:
        倍 = 補們[0][1]
        目標, 差 = _兩個數([s for k, s in enumerate(前) if k != 補們[0][0]])
        先, 後 = (目標 - 差, 倍 * 差)
        if 字 & _表()['超過']:
            v, 什麼 = (先 + 後 - 目標, '超過多少')
            v = abs(v) if 'difference' in 字 else v
        elif 字 & _表()['後來'] and (not 字 & (_表()['全部'] | _表()['先來'])):
            v, 什麼 = (後, '後來的')
        elif 字 & _表()['先來'] and (not 字 & (_表()['全部'] | _表()['後來'])):
            v, 什麼 = (先, '先來的')
        elif 字 & _表()['全部'] and (not 字 & _表()['目標']):
            v, 什麼 = (先 + 後, '全部')
        else:
            raise 不乘('問的是哪一個不清楚')
        if v < 0:
            raise 不乘(題目沒說('補了以後還沒到目標，沒有超過'))
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    return (str(v), '', [語.行('幾次', '', '', 目標, '目標', '', ''), 語.行('幾次', '', '', 差, '差', '', ''), 語.行('幾次', '', 倍, '', '補幾倍的差', '', ''), 語.行('幾次', '', '', '', '問的是', '', 什麼)])
