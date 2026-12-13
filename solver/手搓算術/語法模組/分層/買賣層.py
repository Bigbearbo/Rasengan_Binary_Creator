# -*- coding: utf-8 -*-
from .底層 import 概念, 式
錢 = '錢'

def _帳(w):
    if not hasattr(w, '買賣'):
        w.買賣 = {'價': {}, '買': [], '賣': []}
    return w.買賣

def 價(w, 物, 角色=None):
    b = _帳(w)['價']
    if (物, 角色) in b:
        return b[物, 角色]
    有 = [k for k in b if k[0] == 物]
    if 角色 is None and len(有) == 1:
        return b[有[0]]
    if 角色 is not None and (物, None) in b:
        return b[物, None]
    b[物, 角色] = w.未知數(f"單價.{物}.{角色 or '通用'}")
    return b[物, 角色]

@概念('單價')
def 單價(w, 物, 值, 角色=None):
    b = _帳(w)['價']
    if (物, 角色) not in b:
        b[物, 角色] = w.未知數(f"單價.{物}.{角色 or '通用'}")
    w.設(b[物, 角色], 值)

@概念('花費')
def 花費(w, 主體, 物, 金額=None):
    金額 = w.未知數(f'花費.{主體}.{物}') if 金額 is None else 式.常(金額)
    w.帳本(主體, 錢, -金額)
    _帳(w)['買'].append((主體, 物, None, 金額))
    return 金額

@概念('購買')
def 購買(w, 買方, 物, 數量, 單價值=None):
    if 單價值 is not None:
        單價(w, 物, 單價值, '買')
    金額 = w.乘(數量, 價(w, 物, '買'))
    花費(w, 買方, 物, 金額)
    w.帳本(買方, 物, 式.常(數量))
    return 金額

@概念('賣出')
def 賣出(w, 賣方, 物, 數量=None, 單價值=None):
    數量 = w.未知數(f'賣出量.{賣方}.{物}') if 數量 is None else 式.常(數量)
    if 單價值 is not None:
        單價(w, 物, 單價值, '賣')
    金額 = w.乘(數量, 價(w, 物, '賣'))
    w.帳本(賣方, 錢, 金額)
    w.帳本(賣方, 物, -數量)
    _帳(w)['賣'].append((賣方, 物, 數量, 金額))
    return 金額

@概念('成本')
def 成本(w, 主體):
    return w.和([m for a, _, _, m in _帳(w)['買'] if a == 主體])

@概念('營收')
def 營收(w, 主體):
    return w.和([m for a, _, _, m in _帳(w)['賣'] if a == 主體])

@概念('利潤')
def 利潤(w, 主體):
    return w.差(營收(w, 主體), 成本(w, 主體))

@概念('找零')
def 找零(w, 買方, 付出):
    return w.差(付出, 成本(w, 買方))

@概念('賣出總量')
def 賣出總量(w, 賣方, 物):
    return w.和([q for a, x, q, _ in _帳(w)['賣'] if a == 賣方 and x == 物])
