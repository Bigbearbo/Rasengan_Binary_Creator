# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 事實種類 import 一種, 登記

@登記
class 標號(一種):
    名, 分單複 = ('標號', False)

    def 可寫(self, 文們):
        return {'之間'}

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 入簿(self, 號, t, 參, 簿):
        pass

    def 找(self, 要, 事們, 看):
        import 詞形
        名 = lambda h: 詞形.幹((w := str(看.叫(h)).lower().rstrip(' 0123456789'))) or w
        號們 = {str(f[5]) for f in 看.帳.事實 if f[0] == '標號' and f[3] != '之間' and (名(f[4]) == 名(要[4]))}
        if 要[3] != '之間' or 要[5] != 'x' or len(號們) != 2:
            return (None, '是哪兩個號碼中間，沒說')
        甲, 乙 = map(F, 號們)
        return (str(abs(甲 - 乙) - 1), '')
