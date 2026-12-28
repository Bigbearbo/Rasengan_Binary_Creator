# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt
from pathlib import Path
import 螺旋語 as 語
from 拔問 import 命令詞
from .傳行 import 清憑
from .排著 import _單位
from .數之間 import 片們
我 = '湊邊長'

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

@lru_cache(1)
def _全部的字() -> frozenset:
    return frozenset().union(*字表().values()) | {'no'}

class _句:

    def __init__(self, 底: list):
        self.片 = [p for p in 片們(底) if p.字 != '-']
        self.原 = {x for p in self.片 for x in (p.原, p.字)}

    def 有(self, 類: str) -> set:
        return self.原 & 字表()[類]

    def 是(self, k: int, 類: str) -> bool:
        return 0 <= k < len(self.片) and bool({self.片[k].原, self.片[k].字} & 字表()[類])

    def 生字(self) -> list:
        return [p.字 for p in self.片 if p.種 != '數' and (not {p.原, p.字} & _全部的字()) and (not _單位(p.原)[0])]

def 讀(句: str, 底: list) -> list:
    這 = _句(底)
    if 句.endswith('?') or (這.片 and 這.片[0].原 in 命令詞()):
        return _讀問(這)
    片, 行們 = (這.片, [])
    寫 = lambda 項, 比='', 值='', 單='', 位='': 行們.append(語.行('邊況', 項, 比, 值, 單, 值, 位))
    有邊 = bool(這.有('邊'))
    三邊 = 有邊 and bool({'three', '3'} & {p.字 for p in 片}) and bool(這.有('籬笆'))
    for k, p in enumerate(片):
        if p.種 != '數' or p.值 == 'x':
            continue
        if p.值 == 3 and any((這.是(j, '邊') for j in (k + 1, k + 2))):
            寫('說三邊', '', p.值, '', p.位)
            continue
        後 = k + 1
        方 = 後 < len(片) and 片[後].原 == 'square'
        類, 單 = _單位(片[後 + 方].原) if 後 + 方 < len(片) else ('', '')
        if 類 != '長度':
            return []
        if 方:
            if not 這.有('面積'):
                return []
            寫('面積', '=', p.值, 單, p.位)
            continue
        前 = next((j for j in range(k - 1, -1, -1) if 這.是(j, '周長') or 這.是(j, '邊') or 片[j].種 == '數'), None)
        比 = '<' if any((這.是(j, '小於') for j in range(max(0, k - 2), k))) else '>' if any((這.是(j, '大於') for j in range(max(0, k - 2), k))) and (not 這.是(k - 1, '邊')) else '='
        if any((這.是(j, '籬笆') for j in (後 + 1, 後 + 2))) or (前 is None and 這.有('籬笆')):
            寫('三邊圍' if 三邊 else '周長', '=', p.值, 單, p.位)
        elif 前 is not None and 這.是(前, '周長'):
            寫('周長', 比, p.值, 單, p.位)
        elif 前 is not None and 這.是(前, '邊'):
            長 = 這.是(前, '長邊') or 這.是(前 - 1, '長邊')
            短 = 這.是(前, '短邊') or 這.是(前 - 1, '短邊')
            if 長 == 短:
                return []
            寫('長邊' if 長 else '短邊', 比, p.值, 單, p.位)
        else:
            return []
    if 這.有('整數') and (有邊 or 行們):
        寫('整數')
    if 這.有('牆') and (有邊 or 行們):
        寫('牆')
    if not 行們:
        return []
    if (生 := 這.生字()):
        return [語.行('不懂', 我, f'{生[0]} 還不會', '')]
    if any((p.原 == 'square' and (not (k + 1 < len(片) and _單位(片[k + 1].原)[0])) for k, p in enumerate(片))):
        寫('正方')
    return [*行們, *(x for d in 語.取欄(底, '疑') for x in 清憑(底, d, 我))]

def _讀問(這: _句) -> list:
    if any((p.種 == '數' and p.值 != 'x' for p in 這.片)) or 這.生字():
        return []
    面, 周 = (這.有('面積'), 這.有('周長'))
    if bool(面) + bool(周) > 1:
        return []
    詞 = {p.字 for p in 這.片} | {p.原 for p in 這.片}
    長 = {'longer', 'longest', 'length'} & 詞
    短 = {'shorter', 'width', 'narrower'} & 詞
    if not (面 or 周):
        if {'longer', 'longest'} & 詞:
            短 = set()
        elif 'shorter' in 詞 or ('shortest' in 詞 and 'side' in 詞):
            長, 短 = (set(), {'shorter'})
        if bool(長) == bool(短):
            return []
    極 = '最大' if 這.有('最大') else '最小' if 這.有('最小') - ({'shortest'} if not (面 or 周) else set()) else ''
    return [語.行('求邊況', '面積' if 面 else '周長' if 周 else '長邊' if 長 else '短邊', 極, '', '', '')]

def _根(n: F):
    if n < 0:
        return None
    a, b = (isqrt(n.numerator), isqrt(n.denominator))
    return F(a, b) if a * a == n.numerator and b * b == n.denominator else None

def _幾組(有: dict, 整: bool, 極: str, 何: str) -> tuple:
    面, 周, 三 = (有.get(x) for x in ('面積', '周長', '三邊圍'))
    if 三 is not None:
        if 整:
            return ([(三 - 2 * w, F(w)) for w in range(1, int(三 / 2) + 1) if 三 - 2 * w > 0 and (三 - 2 * w).denominator == 1], f'三邊合起來 {三}，一種一種試')
        return ([(三 / 2, 三 / 4)], '靠牆那邊是另外兩邊的兩倍，面積最大') if (極, 何) == ('最大', '面積') else ([], '')
    if 面 is not None and 周 is not None:
        差 = _根(周 * 周 / 4 - 4 * 面)
        return ([((周 / 2 + 差) / 2, (周 / 2 - 差) / 2)] if 差 is not None else [], f'相加 {周 / 2}、相乘 {面}')
    if 整 and 面 is not None:
        return ([(面 / b, F(b)) for b in range(1, isqrt(int(面)) + 1) if (面 / b).denominator == 1], f'相乘 {面} 的整數，一對一對列')
    if 整 and 周 is not None:
        return ([(周 / 2 - b, F(b)) for b in range(1, int(周 / 4) + 1) if (周 / 2 - b).denominator == 1], f'相加 {周 / 2} 的整數，一對一對列')
    if 周 is not None and (極, 何) == ('最大', '面積'):
        return ([(周 / 4, 周 / 4)], '四邊一樣長，面積最大')
    if 面 is not None and (極, 何) == ('最小', '周長') and (r := _根(面)):
        return ([(r, r)], '四邊一樣長，一圈最短')
    return ([], '')

def 補(行們: list, 回條們=()) -> list:
    from 事實種類 import 題目沒說
    不會 = lambda 因: [語.行('不懂', 我, 因, '')]
    求, 況 = (語.取欄(行們, '求邊況')[0], 語.取欄(行們, '邊況'))
    有, 限, 單們, 說 = ({}, [], set(), {d['項'] for d in 況})
    for d in 況:
        if d['比'] == '=':
            if 有.setdefault(d['項'], F(d['值'])) != F(d['值']):
                return 不會('同一樣說了兩個數')
        elif d['比']:
            限.append((d['項'], d['比'], F(d['值'])))
        單們 |= {d['單']} - {''}
    整, 極, 何 = ('整數' in 說, 求['極'], 求['何'])
    if len(單們) != 1:
        return 不會('單位不一樣')
    if '正方' in 說 or ('三邊圍' in 有) != ('牆' in 說):
        return 不會('正方形、或哪幾邊要圍，還不會')
    if {'長邊', '短邊'} & 有.keys() and (not 整) and (not 極) or not {'面積', '周長', '三邊圍'} & 有.keys():
        return 不會('直接說了邊長，不用湊')
    組, 怎 = _幾組(有, 整, 極, 何)
    if 整 and any((v.denominator != 1 for x in 組 for v in x)):
        return 不會('說是整數，湊出來不是')
    行 = {'<': lambda a, b: a < b, '>': lambda a, b: a > b}
    量 = {'長邊': lambda a, b: max(a, b), '短邊': lambda a, b: min(a, b), '面積': lambda a, b: a * b, '周長': lambda a, b: 2 * (a + b)}
    if any((項 not in 量 for 項, _, _ in 限)):
        return 不會('限制的是什麼，不會')
    組 = [x for x in 組 if all((行[比](量[項](*x), 值) for 項, 比, 值 in 限)) and all((量[k](*x) == v for k, v in 有.items() if k in 量))]
    if not 組:
        return 不會('湊不出這樣的長方形')
    值們 = {量[何](*x) for x in 組}
    if not 極 and len(值們) > 1:
        return [語.行('不懂', 我, 題目沒說(f'有 {len(值們)} 種可能，題目沒說是哪一種'), '')]
    if not 極 and 何 in 有:
        return 不會('問的題目自己說了')
    值 = max(值們) if 極 == '最大' else min(值們)
    例 = next((x for x in 組 if 量[何](*x) == 值))
    return [語.行('補好', '求邊況', str(值), f'{怎}：{例[0]} 和 {例[1]}', 我)]
