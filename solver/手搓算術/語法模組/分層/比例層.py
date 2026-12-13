# -*- coding: utf-8 -*-
from .底層 import 概念, 式

@概念('部分整體')
def 部分整體(w, 整體, 部分們):
    w.設(整體, w.和(list(部分們)))

@概念('比例')
def 比例(w, 量們, 比數們):
    k = w.未知數('比例單位')
    for q, r in zip(量們, 比數們):
        w.設(q, w.乘(式.常(r), k))
    return k

@概念('份')
def 份(w, 整體, 分數):
    return w.乘(整體, 分數)

def 餘(w, 整體, 部分):
    return w.差(整體, 部分)

@概念('其餘')
def 其餘(w, 整體, 分數):
    return 餘(w, 整體, 份(w, 整體, 分數))
from . import 概念庫 as 庫
共用詞, 共用詞_中 = (庫.說法('共用', 'en'), 庫.說法('共用', 'zh'))

def 群名(成員們):
    return '＋'.join(sorted(map(str, 成員們)))

@概念('共有')
def 共有(w, 成員們, 物, 量):
    g = 群名(成員們)
    w.設(w.起(g, 物), 式.常(量))
    return w.量(g, 物)

@概念('各分')
def 各分(w, 成員們, 物):
    return w.除(w.量(群名(成員們), 物), 式.常(len(成員們)))
增減概念 = ('佔比', '加成', '打折', '剩下')

def 增減展開(概念名, 參數):
    N = lambda c, *p: {'概念': c, '參數': list(p)}
    if 概念名 == '佔比':
        if len(參數) == 1:
            return N('乘', 參數[0], '100')
        if len(參數) == 2:
            return N('乘', N('除', 參數[0], 參數[1]), '100')
    elif 概念名 in ('加成', '打折', '剩下'):
        率 = N('加' if 概念名 == '加成' else '減', '1', 參數[-1])
        if len(參數) == 1:
            return 率
        if len(參數) == 2:
            return N('乘', 參數[0], 率)
    raise ValueError(f'{概念名} 的參數個數不對：{len(參數)}')
