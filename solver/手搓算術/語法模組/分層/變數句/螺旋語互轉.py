# -*- coding: utf-8 -*-
import sys
import os
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import 卡行 as K
import 變數句 as V
_spec = importlib.util.spec_from_file_location('資訊句解析_變數句', HERE.parent.parent / '資訊句' / '解析.py')
J = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(J)
V.已知概念 = set(J.ZH)
from 分層 import 正版卡翻譯 as T

class 缺口(Exception):
    pass

def 正規尾(line):
    import re
    s = line.rstrip()
    s2 = re.sub('\\s*\\.?\\s*#?\\s*(常識|#\\d+)\\s*$', '', s)
    if s2 != s and (not re.search('[\\"」]\\s*$', s2)):
        return s2.rstrip('. ') + '. 出處（無）'
    return line

def 卡轉資訊句(卡):
    行們 = T.翻([正規尾(l) for l in 卡])
    out = []
    for l in 行們:
        o = J.parse_one(l)
        out.append((None if o['概念'] == '未讀' else o, l))
    return out

def 卡逐行轉資訊句(卡):
    out = []
    for raw in 卡:
        s = raw.strip()
        尾 = s[J._body_end(s):]
        r = T.翻一行(正規尾(raw))
        for l in [] if r is None else r if isinstance(r, list) else [r]:
            o = J.parse_one(l)
            out.append((None if o['概念'] == '未讀' else o, l, 尾))
    return out

def 物件轉變數句(o):
    return V.說行(物件轉行(o))

def 變數句轉物件(句):
    舊 = V.名值模式
    V.名值模式 = True
    try:
        d = V.補尾(V.讀句(句))
    finally:
        V.名值模式 = 舊
    o = J.parse_one(K.行字(d) + '.')
    if o['概念'] == '未讀' and d['謂'] in J.ZH:
        基 = list(d['參'])
        while 基 and 基[-1] == '-':
            基.pop()
        for n in J.ARITY.get(J.ZH[d['謂']], []):
            if n >= len(基):
                o2 = J.parse_one(K.行字({'謂': d['謂'], '參': 基 + ['-'] * (n - len(基))}) + '.')
                if o2['概念'] != '未讀':
                    o = o2
                    break
    if o['概念'] == '未讀':
        raise 缺口(f"變數句讀回後概念表接不住：{(o['參數'][1] if len(o['參數']) > 1 else '')}")
    return o

def 行轉物件(d):
    s = K.行字({'謂': d['謂'], '參': d['參']}) + '.'
    o = J.parse_one(s)
    if o['概念'] == '未讀':
        why = o['參數'][1] if len(o['參數']) > 1 else '未讀'
        raise 缺口(f"{d['謂']}/{len(d['參'])}：{why}")
    return o

def 物件轉行(o):
    t = J._one(o, True)
    d = K.剖(t + '.')
    if d is None:
        raise 缺口(f'英文式剖不回：{t[:60]}')
    return d

def 中文式(d):
    return J._one(行轉物件(d), False) + '。'

def 英文式(d):
    return J._one(行轉物件(d), True) + '.'

def 讀中文式(s):
    o = J.parse_one(s)
    if o['概念'] == '未讀':
        raise 缺口(f"資訊句讀不懂：{(o['參數'][1] if len(o['參數']) > 1 else '')}")
    return 物件轉行(o)

def 變數句轉中文式(句):
    return 中文式(V.補尾(V.讀句(句)))

def 中文式轉變數句(資訊句):
    return V.說行(讀中文式(資訊句))
預設尾 = {'-', '—', '數'}

def 同(a, b):
    na = K.正規({'謂': a['謂'], '參': a['參']})
    nb = K.正規({'謂': b['謂'], '參': b['參']})
    if na == nb:
        return True
    if na['謂'] == nb['謂'] and len(nb['參']) > len(na['參']) and (nb['參'][:len(na['參'])] == na['參']) and all((isinstance(x, str) and x in 預設尾 for x in nb['參'][len(na['參']):])):
        return True
    return False
