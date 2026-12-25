# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=1)
def _換算() -> list:
    return json.loads((Path(__file__).resolve().parents[1] / '知識庫' / '換算.json').read_text(encoding='utf-8'))['換算']

def _幾個(字, _):
    import 數
    return 數.取值(字, {'整數', '英文數詞', '打'}) if re.search('\\w', 字) else None

def _第幾(字, _):
    import 分數字
    import 數
    import 數詞
    if (有 := next((n.值 for n in 數.吃數(f'the {字} pen') if n.種類 == '序數'), None)):
        return 有
    return next((F(n) for w, n in 數詞.整數詞(百=False, 打=False).items() if 分數字._序(w) == 字), None)

def 第幾的字(n: int) -> str:
    import 分數字
    import 數詞
    return 分數字._序(next((w for w, v in 數詞.整數詞(百=False, 打=False).items() if v == n)))

def _幾分之幾(字, _):
    import 數
    return next((n.值 for n in 數.吃數(f'a {字} of the pens') if n.值 is not None and n.值 < 1), None)

def _倍(字, _):
    import 數
    return 數.取值(字, {'倍數詞'})

def _一組幾個(字, 物):
    import 數詞
    import 詞形
    根 = 字[:-1] if 字[:-1] in {*數詞.成組詞, *數詞.倍} else 詞形.幹(字) or 字
    if 根 == 'score' and (not 物):
        return None
    if 根 in 數詞.倍 and 根 != 'dozen' or 根 not in {*數詞.成組詞, *數詞.倍}:
        return None
    for d in _換算():
        if 根 in d['詞'] and d['換算'].get('單位') == '個':
            return F(1) if 物 and any((re.search(式, f'{根} of {物}') for 式 in d.get('反線索式', ()))) else F(d['換算']['值'])
    return F(數詞.成組詞.get(根) or 數詞.倍[根])

def _換成(字, 到):
    import 單位換算
    v = 單位換算.倍(字, 到) if 到 else None
    if v is None and 到:
        有 = {d['換算']['值'] for d in _換算() if 字 in d['詞'] and d['換算'].get('單位') == 到}
        v = 有.pop() if len(有) == 1 else None
    return None if v is None else F(str(v))
_意思 = {'幾個': _幾個, '第幾': _第幾, '幾分之幾': _幾分之幾, '倍': _倍, '一組幾個': _一組幾個, '換成': _換成}

@lru_cache(maxsize=4096)
def 問(字: str, 意思: str, 物: str=''):
    if 意思 in _意思:
        return _意思[意思](字.lower().strip(), 物.lower().strip())
    from 常識 import 集合
    return 集合.屬性(字, 意思).get('值')

def 意思們(字: str) -> list:
    return [k for k in _意思 if k != '換成' and 問(字, k) is not None]
if __name__ == '__main__':
    例 = [(('third', '第幾'), 3), (('third', '幾分之幾'), F(1, 3)), (('dozen', '一組幾個'), 12), (('pair', '一組幾個', 'shoes'), 2), (('pairs', '一組幾個', 'scissors'), 1), (('twice', '倍'), 2), (('twelve', '幾個'), 12), (('hour', '換成', 'minute'), 60), (('hundred', '一組幾個'), None), (('pen', '一組幾個'), None), (('score', '一組幾個'), None), (('score', '一組幾個', 'soldiers'), 20), (('quarter', '幾分之幾'), F(1, 4)), (('quarter', '第幾'), None)]
    壞 = [(參, 問(*參), 要) for 參, 要 in 例 if 問(*參) != 要]
    print(f'問值 {len(例) - len(壞)}/{len(例)}', *壞, 意思們('third'), 意思們('dozen'), 意思們('score'))
    raise SystemExit(1 if 壞 else 0)
