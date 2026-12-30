# -*- coding: utf-8 -*-
import re
from 事實種類 import 一種, 性質, 登記

def 湊得起(要, 看):
    換 = lambda x: 看.換(x, 看.帳.填)
    if 要[0] != '量' or str(要[5]) != 'x' or '剩下' not in 看.問法:
        return None
    物 = 換(要[4])
    事們 = [f for f in 看.帳.事實 if f[1] != 要[1] and f[0] not in ('做', '早於')]
    沒數 = lambda n: not re.fullmatch('-?\\d+(?:/\\d+)?', str(看.換(n, 看.帳.填)))
    事們 = [f for f in 事們 if not (f[0] == '裝載' and 沒數(f[-1]) or (f[0] == '量' and 沒數(f[5]) and 看.帳.事實 and (getattr(看.提過.get(換(f[4])), '類', '人') not in ('人', '動物'))))]
    有 = [f for f in 事們 if f[0] == '量' and 換(f[4]) == 物]
    做好 = [f for f in 事們 if f[0] == '移轉' and '每個' not in 性質(f) and (換(f[3]) == '外') and (換(f[5]) == 物)] if not 有 else []
    有 = 有 or [['量', *f[1:3], f[4], f[5], f[6]] for f in 做好]
    放 = [(換(f[4]), str(f[6]), f) for f in 事們 if f[0] == '移轉' and '每個' in 性質(f) and (換(f[5]) == 物)] + [(換(f[4]), str(f[6]) if str(f[6]).isdigit() else str(f[3]), f) for f in 事們 if f[0] == '率' and 換(f[5]) == 物]
    if len(有) != 1 or len(放) != 1 or getattr(看.提過.get(放[0][0]), '類', '人') in ('人', '動物', '時間', '錢', '組織'):
        return None
    器, 每, 那筆 = 放[0]
    if 那筆[0] == '率' and __import__('基本.查', fromlist=['x']).動作類(看.角色(那筆).partition('·')[2]) == '做出':
        return None
    幾個 = [f for f in 事們 if f[0] == '量' and 換(f[4]) == 器]
    if 那筆[0] == '率' and str(那筆[3]).isdigit() and ([str(f[5]) for f in 幾個] != ['1']):
        return None
    if len(事們) != 2 + len(幾個) or len(幾個) > 1 or (not all((re.fullmatch('[1-9]\\d*', n) for n in (str(有[0][5]), 每, *(str(f[5]) for f in 幾個))))) or (換(有[0][3]) not in (換(要[3]), '那裡') and 換(要[3]) in 看.提過):
        return None
    if int(那筆[2][1:]) < int(有[0][2][1:]):
        return None
    return (int(有[0][5]), int(每), int(幾個[0][5]) if 幾個 else None)

@登記
class 裝剩(一種):
    名 = '裝剩'

    def 接手(self, 要, 事們, 看):
        if not (數 := 湊得起(要, 看)):
            return False
        return 數[2] is None or 數[1] * 數[2] <= 數[0]

    def 找(self, 要, 事們, 看):
        共, 每, 幾 = 湊得起(要, 看)
        if 幾 is None:
            看.記下('每一個都裝滿，剩下的不夠再裝一個', '沒說裝了幾個')
            return (str(共 % 每), '')
        return (str(共 - 每 * 幾), '')
