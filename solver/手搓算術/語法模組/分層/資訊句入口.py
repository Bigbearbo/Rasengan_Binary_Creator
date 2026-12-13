# -*- coding: utf-8 -*-
import importlib.util
import re
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
G = HERE.parent
sys.path.insert(0, str(HERE / '變數句'))
import 卡行 as K
_spec = importlib.util.spec_from_file_location('資訊句解析_入口', G / '資訊句' / '解析.py')
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
原卡行 = '原卡行：'
原尾字 = '原尾：'
計 = {'概念句': 0, '未讀帶原卡行': 0, '說回會變樣': 0}

def 正規尾(line):
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line

def _本體(raw):
    s = raw.strip()
    return s[:J._body_end(s)].strip()

def _同(a, b):
    da, db = (K.剖(a + '.'), K.剖(b + '.'))
    return bool(da and db and (K.行字(da) == K.行字(db)))

def 行轉資訊句(raw):
    s = 正規尾(raw)
    o = J.parse_one(s)
    本 = _本體(s)
    原尾 = None
    _r = raw.strip()
    _t = _r[J._body_end(_r):].strip().lstrip('.').strip()
    if s != raw or (o.get('出處') == '無' and _t not in ('出處（無）', 'source(none)')):
        r = raw.strip()
        原尾 = r[J._body_end(r):].strip().lstrip('.').strip()
    if o['概念'] != '未讀':
        英 = J._one(o, True)
        if _同(本, 英):
            計['概念句'] += 1
            if 原尾 is not None:
                o = dict(o, 原文=原尾字 + 原尾, 句號=None, 出處='文字')
            return J.render([o], '中')[0]
        計['說回會變樣'] += 1
    計['未讀帶原卡行'] += 1
    q = J.parse_one(s)
    u = {'概念': '未讀', '參數': [q.get('原文') or '', 原卡行 + 本], '原文': q.get('原文'), '句號': q.get('句號'), '出處': q.get('出處', '無')}
    if 原尾 is not None:
        u.update(原文=原尾字 + 原尾, 句號=None, 出處='文字')
    return J.render([u], '中')[0]

def 卡轉資訊句(卡):
    return [行轉資訊句(l) for l in 卡 if l.strip()]

def _尾(o):
    src = o.get('出處')
    if src == '文字' and str(o.get('原文') or '').startswith(原尾字):
        return ' ' + o['原文'][len(原尾字):]
    if src == '逐字':
        return f" {J._quote(o['原文'], True)} #{o['句號']}"
    if src == '文字':
        return f" {J._quote(o['原文'], True)}"
    return ' 出處（無）'

def 句轉卡行(句):
    o = J.parse_one(句)
    if o['概念'] == '未讀':
        理 = str(o['參數'][1]) if len(o['參數']) > 1 else ''
        if 理.startswith(原卡行):
            return 理[len(原卡行):] + '.' + _尾(o)
        raise ValueError(f'未讀句沒有原卡行，主鏈吃不了：{句[:80]}')
    return J._one(o, True) + '.' + _尾(o)

def 資訊句轉卡(句們):
    return [句轉卡行(s) for s in 句們]

def 往返(卡):
    return 資訊句轉卡(卡轉資訊句(卡))
if __name__ == '__main__':
    例 = ['have(betty, usd, 5, -). "Betty has $5." #1', 'buy(betty, pack of nuts, 20). "She buys 20 packs of nuts." #2']
    句 = 卡轉資訊句(例)
    for s in 句:
        print(s)
    回 = 資訊句轉卡(句)
    for a, b in zip(例, 回):
        print(b, '｜同' if _同(_本體(a), _本體(b)) else '｜不同')
