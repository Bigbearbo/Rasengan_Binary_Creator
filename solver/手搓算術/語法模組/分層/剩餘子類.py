# -*- coding: utf-8 -*-
import re, sys
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
G = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(G), str(G / '資訊句')]
import 解析 as J
from 分層 import 部分 as P
其餘說法 = '\\b(neither|nor|uncertain|unsure|other|others|rest|remaining|left|leftover|not|non)\\b'
再分說法 = '\\b(same|equal|equally|each|average|split|share)\\b'
空主 = {'所求', '-', '—', '', None}

def _正(名):
    return ' '.join(str(名).lower().replace('_', ' ').split())

def _說值(x, v):
    try:
        from 說式 import 數 as _N
    except ImportError:
        return v
    return _N.句數(x, v)

def 交(r, v):
    try:
        import 說式
        from 說式 import 數 as _N
    except ImportError:
        return r
    if not 說式.開 or not isinstance(v, _N.說數):
        return r
    return _N.交(r, None, v, 格式=lambda z: str(z.numerator) if z.denominator == 1 else f'{z.numerator}/{z.denominator}')

def _算(x, 表):
    if isinstance(x, str):
        s = x.strip().rstrip('%')
        if re.fullmatch('-?\\d+(\\.\\d+)?(/\\d+)?', s) or re.fullmatch('-?\\.\\d+', s):
            v = Fraction(s)
            return _說值(x, v / 100 if x.strip().endswith('%') else v)
        raise ValueError(x)
    c, a = (x.get('概念'), x.get('參數', []))
    if c == '擁有':
        k = (_正(a[0]), _正(a[1]))
        if k not in 表:
            raise ValueError(k)
        return 表[k]
    v = [_算(y, 表) for y in a]
    if c == '加':
        return sum(v)
    if c == '減':
        return v[0] - sum(v[1:])
    if c == '乘':
        r = Fraction(1)
        for y in v:
            r *= y
        return r
    if c == '除' and len(v) == 2 and (v[1] != 0):
        return v[0] / v[1]
    raise ValueError(c)

def 求全部(擁):
    序, 式 = ([], {})
    for p in 擁:
        k = (_正(p['參數'][0]), _正(p['參數'][1]))
        if k in 式:
            raise ValueError('重複', k)
        式[k] = p['參數'][2]
        序.append(k)
    表, 待 = ({}, list(序))
    while 待:
        剩 = []
        for k in 待:
            try:
                表[k] = _算(式[k], 表)
            except ValueError:
                剩.append(k)
        if len(剩) == len(待):
            raise ValueError('算不出', 剩[0])
        待 = 剩
    return (表, 序)

def 解(行們):
    try:
        ps = J.parse([l for l in 行們 if not l.lstrip().startswith('參考算法(')])
    except Exception as e:
        return {'status': '拒', 'value': None, 'reason': f'剩餘子類：讀不了（{type(e).__name__}）', '式': ''}
    擁 = [p for p in ps if p.get('概念') == '擁有']
    問 = [p for p in ps if p.get('概念') == '問題']
    if len(問) != 1 or len(擁) < 2 or len(擁) + 1 != len(ps):
        return {'status': '拒', 'value': None, 'reason': '剩餘子類：不是「只有擁有＋一個問題」的卡', '式': ''}
    q = 問[0]['參數'][0]
    句 = str(問[0].get('原文', '')).lower()
    if not isinstance(q, dict) or q.get('概念') != '擁有':
        return {'status': '拒', 'value': None, 'reason': '剩餘子類：所求不是擁有', '式': ''}
    T, 問主 = (_正(q['參數'][1]), _正(q['參數'][0]))
    try:
        表, 序 = 求全部(擁)
    except ValueError as e:
        return {'status': '拒', 'value': None, 'reason': f"剩餘子類：{e.args[0]} {(e.args[1] if len(e.args) > 1 else '')}", '式': ''}
    總 = [k for k in 序 if k[1] == T and (問主 in 空主 or k[0] == 問主)]
    if len(總) != 1:
        return {'status': '拒', 'value': None, 'reason': f'剩餘子類：所求 {T} 的總數不是剛好一筆', '式': ''}
    O = 總[0][0]
    子 = [k for k in 序 if k[0] == O and P.同字頭(k[1], T)]
    if not 子:
        return {'status': '拒', 'value': None, 'reason': f'剩餘子類：{O} 沒有 {T} 的子類', '式': ''}
    m = re.search(其餘說法, 句)
    if not m:
        return {'status': '拒', 'value': None, 'reason': '剩餘子類：問句沒有「其餘」的說法', '式': ''}
    if re.search(再分說法, 句):
        return {'status': '拒', 'value': None, 'reason': '剩餘子類：問句要再分（same／each…），不是單純其餘', '式': ''}
    for k in 子:
        修 = k[1][:-len(T)].strip()
        if 修 == 'both':
            continue
        i = 句.find(修.split()[0]) if 修 else -1
        if i >= 0 and i < m.start():
            return {'status': '拒', 'value': None, 'reason': f'剩餘子類：問句先問到子類「{修}」，不是問其餘', '式': ''}
    重 = [k for k in 子 if k[1].startswith('both ')]
    分 = [k for k in 子 if k not in 重]
    if not 分:
        return {'status': '拒', 'value': None, 'reason': '剩餘子類：只有重疊的子類', '式': ''}
    v = 表[總[0]] - sum((表[k] for k in 分)) + sum((表[k] for k in 重))
    現成 = {表[k] for k in 序}
    if v < 0 or v in 現成:
        return {'status': '拒', 'value': None, 'reason': f'剩餘子類：答案 {v} 是負的或是卡上現成的數', '式': ''}
    式 = f'{T}({O}) − ' + ' − '.join((k[1] for k in 分)) + ''.join((f' + {k[1]}' for k in 重))
    值 = str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}'
    return 交({'status': 'ok', 'value': 值, 'reason': '', '式': 式, '積木': '剩餘子類'}, v)
if __name__ == '__main__':
    例 = ['have(lillian, mushroom, 32, -). "Lillian found 32 mushrooms." #1', 'have(lillian, safe mushroom, 9, -). "9 were safe." #2', 'have(lillian, poisonous mushroom, mul(2, have(lillian, safe mushroom, ?, -)), -). "twice as many poisonous" #3', 'ask(have(所求, mushroom, ?, -)). "How many mushrooms was she uncertain were safe or poisonous?" #4']
    print(解(例))
