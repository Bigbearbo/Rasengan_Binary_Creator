# -*- coding: utf-8 -*-
from 事實種類 import 一種, 分不清, 登記

@登記
class 加總(一種):
    名, 說有多少 = ('加總', True)

    def 帳格(self, 參):
        return [tuple(x.split('@')[0].split('.', 1)) for x in 參[1][1:] if '.' in x]

    def 定時刻(self, 參, t):
        return [參[0], ['部', *(x if isinstance(x, str) else f'{x[0]}.{x[1]}@t{t}' for x in 參[1][1:])], *參[2:]]

    def 旁邊的人(self, 參, 代):
        return next(([] if 代 == p else [p] for p, o in self.帳格(參) if 代 in (p, o)), None)

    def 補(self, 空, f, 看):
        if 空['缺'] != '人' or 空['原字']:
            return None
        填 = 看.帳.填
        物們 = {填.get(o, o) for _, o in self.帳格(f[3:])}
        有主 = any((填.get(o, o) in 物們 and 填.get(p, p) not in ('外', '那裡', 空['代號']) for g in 看.帳.事實 if g[1] != f[1] for p, o in 看.帳格(g)))
        return None if 有主 else ('那裡', '沒說在哪，記在那裡')

    def 變成(self, f, 看):
        if not 看.同一種([o for _, o in self.帳格(f[3:])]):
            raise 分不清('單位不同，不能直接加：' + '、'.join(dict.fromkeys((看.叫(o) for _, o in self.帳格(f[3:])))))
        return super().變成(f, 看)

    def 找(self, 要, 事們, 看):
        對 = []
        for 人, 物 in self.帳格(要[3:]):
            處們 = dict.fromkeys((p for f in 事們 for p, o in 看.帳格(f) if 人 == '外' and p != '外' and 看.同類(物, [o])))
            對 += [(p, 物) for p in 處們] or [(人, 物)]
        return 看.加起來(對)

    def 入簿(self, 號, t, 參, 簿):
        簿.開帳(self.帳格(參), 可補0=False)
        簿.寫(self.名, 號, t, 簿.值(參[0]), 參[1][1:])
