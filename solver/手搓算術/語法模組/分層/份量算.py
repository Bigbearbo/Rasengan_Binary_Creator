# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 分層 import 方程反推 as EQ
螺旋宣告 = {'名': '份量算', '檔': '分層\\份量算.py', '階': 2, '吃': ['擁有'], '禁': [], '寫': ['交卷'], '來源洞': ['train-347', 'train-2272', 'train-2255', 'train-1997'], '前綴': '算·份量算', '開關': '（無；純算術，呼叫端各自有開關）', '算': [{'合計': 'Σ'}, {'平均': 'Σ÷N'}, {'每份': 'Σ÷份（可要整數）'}, {'差': '甲−乙'}, {'除': '甲÷乙'}, {'積': 'Π'}], '守': ['平均 Σ>0、N>0', '每份 份>0、Σ>0、要整數就要整除'], '入口': '反解一次（並列合計／列表合計／時點合計／時點平均／合併每份／差多／差多率）', '註': 'C 第十一任；小積木，不讀卡'}

def _列(值們):
    return ', '.join((EQ._分(v) for v in 值們))

def 合計(值們):
    值們 = list(值們)
    return (sum(值們, F(0)), f'add({_列(值們)})')

def 平均(值們, N):
    值們 = list(值們)
    s = sum(值們, F(0))
    if s <= 0 or N <= 0:
        return None
    return (s / N, f'div(add({_列(值們)}), {EQ._分(N)})')

def 每份(值們, 份, 整數=True):
    值們 = list(值們)
    s = sum(值們, F(0))
    if 份 <= 0 or s <= 0 or (整數 and (s / 份).denominator != 1):
        return None
    return (s / 份, f'div(add({_列(值們)}), {EQ._分(份)})')

def 差(甲, 乙):
    return (甲 - 乙, f'sub({EQ._分(甲)}, {EQ._分(乙)})')

def 除(甲, 乙):
    return (_F(甲) / _F(乙), f'div({EQ._分(甲)}, {EQ._分(乙)})')

def _F(x):
    return x if isinstance(x, F) else F(x)

def 積(值們):
    值們 = list(值們)
    p = F(1)
    for v in 值們:
        p *= _F(v)
    return (p, f'mul({_列(值們)})')

def 成(值式, **標):
    v, 式 = 值式
    r = {'status': 'ok', 'value': EQ._分(v), '式': 式, **標}
    try:
        import 說式
        from 說式 import 數 as _N
    except ImportError:
        return r
    if 說式.開 and isinstance(v, _N.說數):
        return _N.交(r, None, v, 格式=EQ._分)
    return r
