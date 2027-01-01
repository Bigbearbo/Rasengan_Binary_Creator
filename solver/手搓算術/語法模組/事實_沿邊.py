# -*- coding: utf-8 -*-
from fractions import Fraction as F
import 尺寸句 as 法
from 基本.查 import 字的用處
from 事實種類 import 一種, 登記, 題目沒說
_無 = '沒寫'

@登記
class 沿邊(一種):
    名, 整句歸我, 重播欄 = ('沿邊', True, ('物', '地', '每邊', '幾邊', '角上'))

    def 可寫(self, 文們):
        return {*(str(i) for i in range(3, 9)), '2', '算', '有', '滿', '沒說滿', _無}

    def 旁邊的人(self, 參, 代):
        return [p for p in 參[:2] if p != 代] if 代 in 參[:2] else None

    def _頭(self, 號, 看) -> str:
        return 法.單位單數(看.叫(號).lower().split()[-1]) if 號 in 看.提過 else str(號)

    def _同一塊(self, 甲, 乙, 看) -> bool:
        if 甲 == 乙 or 甲 not in 看.提過 or 乙 not in 看.提過:
            return True
        名甲, 名乙 = ([w for w in 看.叫(x).lower().split() if '後面那個' not in 字的用處(w)] for x in (甲, 乙))
        return 名甲[-1:] == 名乙[-1:] and ({*名甲} <= {*名乙} or {*名乙} <= {*名甲})

    def _合(self, 物, 看, 地=None) -> tuple:
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        們 = [g for g in 全 if g[0] == '沿邊' and self._頭(g[3], 看) == self._頭(物, 看)]
        地們 = [g[4] for g in 們 if g[4] in 看.提過]
        if any((not self._同一塊(x, y, 看) for x in 地們 for y in 地們)) and any((g[4] not in 看.提過 for g in 們)):
            return (None, '有兩塊地，說的是哪一塊分不清', [])
        形們 = {g[3] for g in 全 if g[0] == '尺寸' and g[4].startswith('形')}
        同叫 = [x for x in 形們 if x in 看.提過 and x not in 地們 and any((看.叫(x).lower().split()[0] == self._頭(y, 看) for y in 地們))]
        if len(同叫) > 1 or (len(形們) > 1 and any((法.圖形是哪種(self._頭(x, 看)) or self._頭(x, 看) == 'rectangle' for x in 地們))):
            return (None, '有兩塊地，說的是哪一塊分不清', [])
        們 = [g for g in 們 if self._同一塊(g[4], 地, 看)]
        有數 = [g for g in 們 if g[5] != _無]
        if 有數 and any((g[0] == '移轉' and '外' in g[3:5] and str(g[-1])[:1].isdigit() and (self._頭(g[-2], 看) == self._頭(物, 看)) for g in 全)):
            return (None, '排好以後又有來的、走的，還不會接著算', 有數)
        if any((g[7] == '沒說滿' for g in 們)):
            return (None, '排成正方形，中間有沒有也排滿，沒說', 有數)
        if len((滿 := [g for g in 們 if g[7] == '滿'])) == 1 and len(有數) == 1:
            return (F(str(滿[0][5])) ** 2, '', 有數)
        if any((g[7] == '有' for g in 們)) and (not any((g[7] == '算' for g in 們))):
            return (None, '角上那一個算不算在每一邊裡，沒說', 有數)
        少 = 1 if any((g[7] == '算' for g in 們)) else 0
        if not 有數:
            return (None, '每一邊放幾個，沒讀到', 有數)
        if len(們) == 1 and 們[0][7] == '滿':
            return (F(str(們[0][5])) ** 2, '', 有數)
        邊們 = {g[6] for g in 們 if g[6] != _無} or {{'形正方': '4', '形長方': '4'}.get(g[4], _無) for g in 全 if g[0] == '尺寸' and g[4].startswith('形')}
        if [str(g[6]) for g in 有數] == ['2']:
            return (None, '另外那兩邊放幾個，沒說', 有數)
        if any((g[6] == _無 for g in 有數)) and (len(邊們) != 1 or _無 in 邊們):
            return (None, '那塊地有幾條邊，沒說', 有數)
        if len(有數) > 1 and len({g[1].split('.')[0] for g in 有數}) > 1 and ([str(g[6]) for g in 有數] != ['2', '2']):
            return (None, '每一邊放幾個說了兩次，不知道是不是同一塊地', 有數)
        return (sum((F(next(iter(邊們)) if g[6] == _無 else g[6]) * (F(str(g[5])) - 少) for g in 有數)), '', 有數)

    def 變成(self, f, 看):
        if 看.問:
            return [f]
        幾, _, 有數 = self._合(f[3], 看, f[4])
        if 幾 is None:
            return [f]
        if f[1] != 有數[0][1]:
            return []
        地 = f[4] if f[4] in 看.提過 else next((x for g in 看.帳.事實 if (h := 看.換(g, 看.帳.填))[0] == '沿邊' for x in [h[4]] if x in 看.提過), f[4])
        g = ['量', f'{f[1]}沿', f[2], 地, f[3], str(幾)]
        看.抄來源(f, g, '有')
        return [g]

    def 沒算到(self, f, 要, 看):
        物 = [x for x in 要[3:] if isinstance(x, str) and x in 看.提過]
        if not any((self._頭(x, 看) == self._頭(f[3], 看) for x in 物)):
            return None
        幾, 因, _ = self._合(f[3], 看, f[4])
        if 幾 is not None:
            return None
        return 題目沒說(因) if 因.endswith('沒說') else 因

    def _就那幾個(self, 要, 事們, 看) -> list:
        if 要[0] not in ('量', '移轉') or str(要[-1]) != 'x' or 要[-2] not in 看.提過:
            return []
        地們 = {看.換(g, 看.帳.填)[4] for g in 看.帳.事實 if g[0] == '沿邊'}
        同 = lambda x: isinstance(x, str) and x in 看.提過 and (self._頭(x, 看) == self._頭(要[-2], 看))
        if not {*map(str, 要[3:-2])} <= {'那裡', '外', *地們}:
            return []
        說到 = [f for f in 事們 if any((同(x) for x in f[3:])) and f[0] != '做']
        return 說到 if all((f[0] == '量' and f[1].endswith('沿') for f in 說到)) else []

    def 接手(self, 要, 事們, 看):
        return bool(self._就那幾個(要, 事們, 看))

    def 找(self, 要, 事們, 看):
        們 = self._就那幾個(要, 事們, 看)
        return (' + '.join((f'({f[5]})' for f in 們)), '') if 們 else (None, '問每邊放幾個還不會')

    def 入簿(self, 號, t, 參, 簿):
        return
