# -*- coding: utf-8 -*-
def 同字頭(a, b):
    x, y = (a.split(), b.split())
    return bool(x) and bool(y) and (x[-1] == y[-1]) and (len(x) > len(y)) and (y == x[-len(y):])

def 字們(名):
    return str(名).replace('_', ' ').split()

def 中心詞(名):
    w = 字們(名)
    return w[-1] if w else ''

def 其餘比(已):
    return 1 - 已
