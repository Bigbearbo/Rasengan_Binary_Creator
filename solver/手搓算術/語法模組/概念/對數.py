# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from collections import Counter, namedtuple
from fractions import Fraction
import 螺旋語 as 語
漏 = namedtuple('漏', '句 原字 值 東西 倍')
_位置 = re.compile('\\d+(?:\\.\\d+)?@\\d+')
_格裡的數 = re.compile('\\d+(?:\\.\\d+)?(?:/\\d+)?')
_不是量的格 = ('句', '號', '位', '數位', '原句', '寫的', '動號')

def _數值(字: str):
    try:
        return Fraction(字.rstrip('*').replace(',', ''))
    except (ValueError, ZeroDivisionError):
        return None

def _用到的(行們: list) -> Counter:
    出 = Counter()
    for r in 行們:
        種, 格們 = 語.拆(r)
        for 欄, 格 in 格們.items():
            if 欄 not in _不是量的格 or (種 == '幾次' and 欄 == '寫的'):
                出.update({v for x in _格裡的數.findall(_位置.sub(' ', str(格).replace(',', ''))) if (v := _數值(x)) is not None})
    return 出

def _開頭的數(原字: str):
    m = _格裡的數.match(原字.lstrip('$'))
    return _數值(m[0]) if m and ' ' in 原字 else None

def _列了幾個(行們: list) -> set:
    行 = [語.拆(r) for r in 行們]
    return {len(_格裡的數.findall(_位置.sub(' ', str(格)))) for _, 格們 in 行 for 欄, 格 in 格們.items() if 欄 not in _不是量的格} | set(Counter((種 for 種, _ in 行 if 種 != '幾次')).values()) - {1}

def 漏了(底: list, 行們: list) -> list:
    用, 列了 = (_用到的(行們), _列了幾個(行們) - {0, 1})
    漏的 = []
    有的 = [v for 行 in 底[:-1] for d in 語.取欄(行, '數') if not d['乘'] and (v := _數值(d['值'])) is not None]
    for k, 行 in enumerate(底[:-1]):
        名 = {d['號']: d['原形'] for d in 語.取欄(行, '詞')}
        for d in 語.取欄(行, '數'):
            v = _數值(d['值'])
            if d['怎麼跟'] == '編號' or d['原字'].lower() in ('a', 'an') or v is None or (_開頭的數(d['原字']) in 用) or (v < 0 and -v in 用) or (v in 用 and (not (d['乘'] and 用[v] <= 有的.count(v)))):
                continue
            if not d['乘'] and v in 列了 or (d['怎麼跟'] == '次數' and v == 1) or (d['乘'] and (v == 1 or (v and {1 / v, 100 * v, *([1 - v] if v < 1 else [])} & 用.keys()))):
                continue
            漏的.append((漏(k, d['原字'], d['值'], 名.get(d['跟'], ''), bool(d['乘'])), v))

    def 合進去了(v) -> bool:
        return any((u + v in 用 or u * v in 用 for u in 有的 if u not in (0, 1, v)))
    return [x for x, v in 漏的 if x.倍 or not 合進去了(v)]

def 沒連上(底: list, 行們: list) -> str:
    return next((f'第 {x.句 + 1} 句的 {x.原字} 沒有去處' for x in 漏了(底, 行們)), '')
