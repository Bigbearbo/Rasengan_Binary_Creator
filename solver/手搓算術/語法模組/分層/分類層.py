# -*- coding: utf-8 -*-
from .底層 import 概念, 式
未標 = '未標'
常見標記 = {'好壞': ['defective', 'broken', 'damaged', 'rotten', 'spoiled', 'cracked', 'expired', 'faulty'], '熟度': ['ripe', 'unripe', 'cooked', 'raw'], '新舊': ['new', 'used', 'old'], '裝著沒': ['full', 'empty'], '做完沒': ['finished', 'done', 'read', 'painted', 'sold', 'unsold']}
例子 = ['100 個引擎裡 25 個壞的 → 不是壞的 75 個（引擎一個都沒少）', '空罐＝罐子這一堆照「裝著沒」分類（容器層）', '丟掉的蘋果是去處（守恆層）；壞掉但還在籃子裡的是標記（這一層）']

def 類帳(物, 面, 類):
    return f'{物}｜{面}:{類}'

def _面(w, 主體, 物, 面):
    if not hasattr(w, '分類表'):
        w.分類表 = {}
    return w.分類表.setdefault((主體, 物, 面), [])

def _開(w, 主體, 物, 面, 類):
    k = 類帳(物, 面, 類)
    if 類 not in _面(w, 主體, 物, 面):
        _面(w, 主體, 物, 面).append(類)
        if 類 != 未標 and (主體, k) not in w.階段:
            w.設(w.起(主體, k), 0)
    return k

@概念('集合')
def 集合(w, 主體, 物, 總數=None, 面='狀態'):
    k = _開(w, 主體, 物, 面, 未標)
    if 總數 is not None:
        w.設(w.起(主體, k), 式.常(總數))
    return w.量(主體, k)

@概念('標記')
def 標記(w, 主體, 物, 類, 幾個, 面='狀態'):
    return 改標(w, 主體, 物, 未標, 類, 幾個, 面)

@概念('改標')
def 改標(w, 主體, 物, 從, 到, 幾個, 面='狀態'):
    n = 式.常(幾個)
    a, b = (_開(w, 主體, 物, 面, 從), _開(w, 主體, 物, 面, 到))
    w.帳本(主體, a, -n)
    w.帳本(主體, b, n)
    return n

@概念('幾個')
def 幾個(w, 主體, 物, 類, 面='狀態'):
    return w.量(主體, _開(w, 主體, 物, 面, 類))

@概念('總數')
def 總數(w, 主體, 物, 面='狀態'):
    _開(w, 主體, 物, 面, 未標)
    return w.和([w.量(主體, 類帳(物, 面, c)) for c in _面(w, 主體, 物, 面)])

@概念('不是')
def 不是(w, 主體, 物, 類, 面='狀態'):
    from .比例層 import 餘
    return 餘(w, 總數(w, 主體, 物, 面), 幾個(w, 主體, 物, 類, 面))
from . import 概念庫 as 庫
補詞 = set(庫.說法('其餘那一類', 'en'))
補詞_中 = tuple(庫.說法('其餘那一類', 'zh'))

def 是補類(名):
    if str(名).startswith(補詞_中):
        return True
    t = str(名).lower().replace('_', ' ').replace('-', ' ').split()
    return bool(t) and (t[0] in 補詞 or t[0].startswith('non') or (t[0].startswith('un') and len(t[0]) > 4))

@概念('同一堆')
def 同一堆(w, 主體, 物, 帶標記的物們):
    項 = [w.量(主體, k) for k in 帶標記的物們]
    if not any((是補類(k) for k in 帶標記的物們)):
        項.append(w.量(主體, 類帳(物, '狀態', '其他')))
    w.設(w.量(主體, 物), w.和(項))
    return w.量(主體, 物)
