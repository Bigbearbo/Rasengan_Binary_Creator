# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 攤, 登記

def _先後(f):
    return tuple((int(x) for x in re.findall('\\d+', f[1])))

def _字面(x) -> bool:
    return bool(re.fullmatch('-?\\d+(?:\\.\\d+)?(?:/\\d+)?', str(x)))

def _都(看):
    return [看.換(f, 看.帳.填) for f in 看.帳.事實]

def _問的(看):
    return next((f for f in _都(看) if 'x' in 攤(f)), None)

def _是錢(o, 看) -> bool:
    return 看.叫(o).lower().rstrip('·多') in ('dollar', 'dollars', '$', 'cent', 'cents')

def _標價(f, 看):
    if f[0] == '價':
        return (f[3], f[4], 性質(f).get('那時', ''))
    if f[0] == '率' and _是錢(f[5], 看):
        return (f[4], f[6], '')
    return None

class _價類(一種):

    def 變成(self, f, 看):
        return [f] if 看.問 else []

    def 補(self, 空, f, 看):
        if 空['缺'] != '東西' or 空['代號'] != f[3]:
            return None
        們 = []
        for g in _都(看):
            o = g[3] if g[0] == '變價' else (_標價(g, 看) or [None])[0]
            if o and (not str(o).startswith('空')) and (o not in 們):
                們.append(o)
        if len(們) == 1:
            if 'x' in 攤(f) and any((g[0] == '移轉' and g[5] == 們[0] and (g[4] != '外') and (g[6] != '1') and (看.動詞(g) in ('buy', 'purchase', 'order')) for g in _都(看))):
                return (None, '問的是一個的價錢，還是買的全部，沒說')
            return (們[0], '講過價錢的只有這一樣')
        return (None, '誰的價錢沒說清楚' if 們 else '沒說是什麼的價錢')

    def 沒算到(self, f, 要, 看):
        return None if self.接手(要, [], 看) else '價錢漲跌、打折讀懂了，這樣問還不會算'

    def 接手(self, 要, 事們, 看):
        問 = _問的(看)
        if not 問 or not (問[0] == '價' or any((f[0] in ('變價', '價') for f in _都(看)))):
            return False
        return bool((標 := _標價(問, 看)) and 標[1] == 'x' or self._問付(問, 看))

    @staticmethod
    def _問付(問, 看) -> bool:
        return 問[0] == '移轉' and 問[4] == '外' and (問[6] == 'x') and _是錢(問[5], 看) and (看.動詞(問) in ('pay', 'spend'))

    def 找(self, 要, 事們, 看):
        問 = _問的(看)
        們 = [f for f in _都(看) if f is not 問 and 'x' not in 攤(f)]
        if (標 := _標價(問, 看)):
            if str(標[0]).startswith('空'):
                有 = {x[0] for f in 們 if (x := _標價(f, 看))}
                if len(有) != 1:
                    raise 分不清('問的是哪一樣的價錢，沒說')
                標 = (*有, *標[1:])
            原句 = next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')
            變們, 知 = _價表(標[0], 們, 看)
            if (標[2] == '過' or (not 標[2] and re.search('(?i)\\b(?:was|did)\\b', 原句))) and (變們 or len(知) > 1):
                raise 分不清('問的是漲跌之前還是之後的價錢，沒說')
            if not 變們 and 標[2] and (標[2] != '過') and (標[2] in ('原', '現')) and (not any((f[0] == '價' and f[3] == 標[0] and (性質(f).get('那時') == 標[2]) for f in 們))):
                raise 分不清('只說過一個價錢，沒說有沒有變')
            return (str(_算到(標[0], _第幾(標[2], 變們, len(變們)), 變們, 知, 看)), '')
        人, 共 = (問[3], F(0))
        動錢 = [f for f in 們 if f[0] in ('移轉', '取分') and 人 in f[3:5]]
        買們 = [f for f in 動錢 if f[0] == '移轉' and f[4] == 人 and (f[3] == '外') and (看.動詞(f) in ('buy', 'purchase', 'order'))]
        if not 買們 or len(買們) != len(動錢):
            raise 分不清('還買了什麼、付了什麼，沒有全部算得到')
        for f in 買們:
            變們, 知 = _價表(f[5], 們, 看)
            if any(('打折' not in 性質(g) and _先後(g) > _先後(f) for g in 變們)):
                raise 分不清('買了以後才漲跌，還是買的時候就變了，沒說')
            if not _字面(f[6]):
                raise 分不清('買幾個沒說')
            共 += F(f[6]) * _算到(f[5], len(變們), 變們, 知, 看)
        return (str(共), '')

def _第幾(那時: str, 變們: list, 預設):
    if 那時 in ('原', '現'):
        return 0 if 那時 == '原' else len(變們)
    if 那時[1:] not in ('前', '後'):
        return 預設

    def 向(f):
        return '跌' if f[4] == '少成' or (f[4] == '差' and str(f[5]).startswith('-')) else '漲'
    合 = [i for i, f in enumerate(變們) if 那時[0] in ('變', 向(f))]
    if len(合) != 1:
        raise 分不清('問的是哪一次漲跌的前後，沒說清楚' if 合 else '沒說過有這樣漲跌')
    return 合[0] + (那時[1] == '後')

def _價表(物, 們, 看) -> tuple:
    變們 = sorted((f for f in 們 if f[0] == '變價' and f[3] == 物), key=_先後)
    知 = {}
    for f in 們:
        if (標 := _標價(f, 看)) and 標[0] == 物:
            if not _字面(標[1]):
                raise 分不清(f'{看.叫(物)} 的價錢不是一個數')
            if not 標[2] and any(('打折' in 性質(g) and _先後(g) < _先後(f) for g in 變們)):
                raise 分不清('打折寫在前、價錢寫在後，那是打折前還是打折後的價錢，沒說')
            k = _第幾(標[2], 變們, None) if 標[2] else sum((_先後(g) < _先後(f) for g in 變們))
            if 知.setdefault(k, F(標[1])) != F(標[1]):
                raise 分不清(f'{看.叫(物)} 同一個時候說了兩個價錢')
    if not 知:
        raise 分不清(f'沒說 {看.叫(物)} 多少錢')
    return (變們, 知)

def _算到(物, 終, 變們, 知, 看) -> F:

    def 走(k, v):
        while k != 終:
            前進 = k < 終
            型, 值 = 變們[k if 前進 else k - 1][4:6]
            if not _字面(值):
                raise 分不清('漲跌多少不是一個數')
            if 型 == '差':
                v += F(值) * (1 if 前進 else -1)
            else:
                倍 = 1 + F(值) * (1 if 型 == '多成' else -1)
                if 倍 <= 0:
                    raise 分不清('打折打到沒有了')
                v = v * 倍 if 前進 else v / 倍
            k += 1 if 前進 else -1
        return v
    算 = {走(k, v) for k, v in 知.items()}
    if len(算) > 1:
        raise 分不清(f'{看.叫(物)} 的幾個價錢對不起來')
    if min(算) < 0:
        raise 分不清('價錢變成負的')
    return 算.pop()

@登記
class 變價(_價類):
    名, 是事件, 整句歸我 = ('變價', True, True)

    def 可寫(self, 文們):
        return {'多成', '少成', '差'}

@登記
class 價(_價類):
    名, 整句歸我 = ('價', True)
