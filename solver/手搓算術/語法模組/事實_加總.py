# -*- coding: utf-8 -*-
from 事實種類 import 一種, 分不清, 登記

@登記
class 加總(一種):
    名, 說有多少 = ('加總', True)

    def 帳格(self, 參):
        return [tuple(x.split('@')[0].split('.', 1)) for x in 參[1][1:]]

    def 定時刻(self, 參, t):
        return [參[0], ['部', *(f'{p}.{o}@t{t}' for p, o in 參[1][1:])], *參[2:]]

    def 旁邊的人(self, 參, 代):
        return next(([] if 代 == p else [p] for p, o in self.帳格(參) if 代 in (p, o)), None)

    def 變成(self, f, 看):
        if not 看.同一種([o for _, o in self.帳格(f[3:])]):
            raise 分不清('單位不同，不能直接加：' + '、'.join(dict.fromkeys((看.叫(o) for _, o in self.帳格(f[3:])))))
        return super().變成(f, 看)

    def 找(self, 要, 事們, 看):
        return 看.加起來(self.帳格(要[3:]))

    def 入簿(self, 號, t, 參, 簿):
        簿.開帳(self.帳格(參), 可補0=False)
        簿.寫(self.名, 號, t, 簿.值(參[0]), 參[1][1:])
