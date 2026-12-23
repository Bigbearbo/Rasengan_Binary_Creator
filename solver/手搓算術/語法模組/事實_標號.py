# -*- coding: utf-8 -*-
from 事實種類 import 一種, 登記

@登記
class 標號(一種):
    名 = '標號'

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 入簿(self, 號, t, 參, 簿):
        pass
