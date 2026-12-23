# -*- coding: utf-8 -*-
from 事實種類 import 一種, 攤, 登記

@登記
class 同一(一種):
    名 = '同一'

    def 變成(self, f, 看):
        return []

    def 沒算到(self, f, 要, 看):
        return '共用同一條邊，還不會算進去' if {*攤(f[3:5])} & {*攤(要[3:])} else None
