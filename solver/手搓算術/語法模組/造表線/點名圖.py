# -*- coding: utf-8 -*-
import re

def 格們(L):
    c, v = (set(), set(re.findall('\\b[xy]\\d+\\b', L)))
    m = re.search('量\\((\\S+?), (\\S+?),', L)
    if m and (not L.startswith('量 ')):
        c.add(f'{m.group(1)}.{m.group(2)}')
    for a, b, o in re.findall('移[轉動]\\((\\S+?) -> (\\S+?), (\\S+?),', L):
        for e in (a, b):
            if e != '外':
                c.add(f'{e}.{o}')
    m = re.search('比較\\((\\S+?), (\\S+?), (\\S+?),', L)
    if m:
        for side in (m.group(1), m.group(2)):
            side = side.split('@')[0]
            if re.fullmatch('[xy]\\d+(?:=.*)?', side):
                continue
            c.add(side if '.' in side else f'{side}.{m.group(3)}')
    for cell in re.findall('\\b((?:人|處)\\d+\\.物\\d+)', L):
        c.add(cell)
    return (c, v)

def 判(表文, 鏈行):
    列 = 表文.splitlines()
    資 = [格們(L) for L in 列]
    父 = {}

    def 找(x):
        父.setdefault(x, x)
        while 父[x] != x:
            父[x] = 父[父[x]]
            x = 父[x]
        return x
    for c, v in 資:
        點 = list(c | v)
        for p in 點[1:]:
            父[找(p)] = 找(點[0])
    問點 = set()
    for (c, v), L in zip(資, 列):
        if L.startswith('問') or '=?' in L:
            問點 |= c | v
    問根 = {找(p) for p in 問點}
    次 = {}
    for c, v in 資:
        for p in c:
            次[p] = 次.get(p, 0) + 1
    out = []
    for i, (L, (c, v)) in enumerate(zip(列, 資), 1):
        if not re.search('\\bx\\d+=', L) or L.startswith('問') or i in 鏈行:
            continue
        if not any((找(p) in 問根 for p in c | v)):
            out.append((i, L, '塊外'))
        elif any((次.get(p, 0) == 1 and p not in 問點 for p in c)):
            out.append((i, L, '葉'))
        else:
            out.append((i, L, '漏接'))
    return out
