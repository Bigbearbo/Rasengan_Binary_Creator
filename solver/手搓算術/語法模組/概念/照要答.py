# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 基本
import 數詞
import 螺旋語 as 語
from . import 取整
_切得開 = frozenset({'度量', '時間', '錢'})

def _問們(問句: str) -> list:
    行們 = 基本.讀(問句)
    段們 = [[tuple(map(int, x.split('-'))) for x in d['字在哪'].split('、')] for d in 語.取欄(行們, '段')]
    要們, 型 = ({d['位']: d for d in 語.取欄(行們, '要')}, {d['號']: d['型別'] for d in 語.取欄(行們, '詞')})
    出 = []
    for d in 語.取欄(行們, '數'):
        if d['值'] != 'x':
            continue
        段 = next((們 for 們 in 段們 if any((a <= int(d['位']) < b for a, b in 們))), None)
        要 = 要們.get(d['位'], {})
        文 = ' '.join((問句[a:b] for a, b in 段)) if 段 else 問句[int(d['位']):]
        多少 = d['原字'].lower().startswith('how much')
        出.append({'要': 要.get('要', ''), '每': 要.get('每', ''), '寫': 要.get('原字', ''), '文': re.split('(?i),? \\b(?:if|when|after|before)\\b', 文)[0], '切得開': 多少 or 型.get(d['跟']) in _切得開})
    return 出

def _一個(q: dict, x, 每) -> tuple:
    x, 怎 = (F(x), 取整.看(q['文'], q['切得開']))
    if x < 0:
        return (None, '算出來少於 0')
    if not q['要'] or (not q['每'] and 每 == '沒有'):
        if x.denominator == 1 or q['切得開']:
            return (x, 'x')
        v = 取整.取(x, 怎)
        return (F(v), f'x {怎}取') if v is not None else (None, '切不開的東西，除不盡，往上往下沒說')
    組 = q['每'] or 每
    if not 組:
        return (None, '一組幾個，問句沒寫，請指揮補')
    組 = F(組)
    if 組 <= 0:
        return (None, '一組 0 個')
    if q['要'] == '剩幾個':
        return (x % 組, f'x 除以 {組} 的零頭')
    v = x / 組
    if v.denominator == 1:
        return (v, f'x/{組}')
    if q['要'] == '裝滿幾組':
        if 取整.看(q['文'].replace(q['寫'], '', 1)) == '往上':
            return (None, '又要裝滿又要夠，往哪邊取分不出')
        return (F(取整.取(v, '往下')), f'x/{組} 只數滿的')
    if 怎 in ('往上', '往下'):
        return (F(取整.取(v, 怎)), f'x/{組} {怎}取')
    if {*q['寫'].lower().split()} & {*數詞.成組詞}:
        return (None, '成雙成組的，除不盡，往上往下沒說')
    return (v, f'x/{組}，沒說要取整')

def 答(問句: str, x們, 每=None) -> list:
    問們, x們 = (_問們(問句), list(x們) if isinstance(x們, (list, tuple)) else [x們])
    if len(x們) == 1:
        x們 *= max(1, len(問們))
    if not 問們 or len(x們) != len(問們):
        return [(None, f'問句讀到 {len(問們)} 件要問的，模擬給了 {len(x們)} 個值')]
    return [_一個(q, x, 每) if x is not None else (None, '模擬沒算出來') for q, x in zip(問們, x們)]
