# -*- coding: utf-8 -*-
from 底層 import 概念, 式

def 組量(w, 容器, 物):
    if not hasattr(w, '每組表'):
        w.每組表 = {}
    k = (容器, 物)
    if k not in w.每組表:
        w.每組表[k] = w.未知數(f'每{容器}.{物}')
    return w.每組表[k]

@概念('每組')
def 每組(w, 容器, 物, 值):
    w.設(組量(w, 容器, 物), 值)

@概念('組成')
def 組成(w, 主體, 容器, 個數, 物, 每組值=None):
    if 每組值 is not None:
        每組(w, 容器, 物, 每組值)
    n = w.乘(個數, 組量(w, 容器, 物))
    w.帳本(主體, 物, n)
    return n

@概念('重複')
def 重複(w, 每次, *次數):
    r = 式.常(每次)
    for n in 次數:
        r = w.乘(r, n)
    return r

@概念('份')
def 份(w, 整體, 分數):
    return w.乘(整體, 分數)

@概念('其餘')
def 其餘(w, 整體, 分數):
    return w.差(整體, 份(w, 整體, 分數))

@概念('產出')
def 產出(w, 主體, 物, 速率, 時間):
    n = w.乘(速率, 時間)
    w.帳本(主體, 物, n)
    return n

@概念('裝成')
def 裝成(w, 東西, 容器, 物):
    return w.除(東西, 組量(w, 容器, 物))
