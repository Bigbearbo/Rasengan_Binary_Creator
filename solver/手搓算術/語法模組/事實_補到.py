# -*- coding: utf-8 -*-
from fractions import Fraction as F
import 尺寸句 as 法
from 事實種類 import 一種, 登記, 題目沒說

@登記
class 補到(一種):
    名, 整句歸我, 重播欄 = ('補到', True, ('動的', '向', '看的', '幾成', '整個', '幾個'))

    def 可寫(self, 文們):
        return {'加', '減'}

    def 入簿(self, 號, t, 參, 簿):
        return

    def 沒算到(self, f, 要, 看):
        return None

    def _字(self, x, 看) -> frozenset:
        return frozenset((法.單位單數(w) for w in (看.叫(x) if x in 看.提過 else str(x)).lower().split()))

    def _哪種(self, x, 有: dict, 看):
        字 = self._字(x, 看)
        們 = [o for o in 有 if self._字(o, 看) == 字] or [o for o in 有 if 字 <= self._字(o, 看) or self._字(o, 看) <= 字]
        return 們[0] if len(們) == 1 else None

    def 找(self, 要, 事們, 看):
        動的, 向, 看的, 幾成, 整個, 幾個 = 要[3:9]
        全 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in g and g[0] not in ('補到', '做')]
        量們 = [g for g in 全 if g[0] == '量']
        if not 量們 or len(量們) != len(全) or len({g[3] for g in 量們}) != 1:
            return (None, '要補到幾成：現在一共有哪幾種、各幾個，表上看不出來')
        有 = {g[4]: F(str(g[5])) for g in 量們}
        甲, 乙 = (self._哪種(動的, 有, 看), self._哪種(看的, 有, 看))
        if len(有) < 2 or len(有) != len(量們):
            return (None, 題目沒說('別種有幾個沒說') if len(有) == 1 else '要補到幾成：同一種說了兩次')
        if not 甲 and 向 == '加' and (not any((self._字(動的, 看) == self._字(o, 看) for o in 有))) and 乙:
            甲 = 動的 if all((self._字(動的, 看) - self._字(o, 看) and self._字(o, 看) - self._字(動的, 看) for o in 有)) else None
        if not 甲 or not 乙 or self._哪種(整個, 有, 看):
            return (None, '要補到幾成：說的是哪一種對不上')
        成, 號, 共 = (F(str(幾成)), 1 if 向 == '加' else -1, sum(有.values()))
        if not 0 < 成 < 1:
            return (None, '要補到幾成：不是一部分')
        得 = 號 * (成 * 共 - 有[乙]) / (1 - 成) if 甲 == 乙 else 號 * (有[乙] / 成 - 共)
        if 得 < 0 or 得.denominator != 1 or (向 == '減' and 得 > 有[甲]):
            return (None, 題目沒說('這樣加（拿）湊不到那麼多成'))
        return (str(得), '')
