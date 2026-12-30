# -*- coding: utf-8 -*-
from 事實種類 import 一種, 分不清, 攤, 登記, 題目沒說

@登記
class 相似(一種):
    名, 整句歸我, 看同問, 說每一個 = ('相似', True, True, True)
    也問 = ('尺寸',)

    def 可寫(self, 文們):
        return {'兩個', '另一個', '形', '邊', '周長', '面積', '體積', '寬', '長', '高', '1', *map(str, range(1, 101)), *self.比寫的(文們), *(x for 格, _, 字 in 文們 if 格 == '依' and ':' in 字 for x in 字.split(':'))}

    def 入簿(self, 號, t, 參, 簿):
        pass

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 攤(參) else None

    def 補(self, 空, f, 看):
        import 事實種類
        return 事實種類.拿('尺寸').補(空, f, 看)

    def 沒算到(self, f, 要, 看):
        return None

    def 找(self, 要, 事們, 看):
        from 概念 import 相似形
        try:
            return (相似形.差幾倍(要, 事們, 看), '')
        except 分不清 as e:
            因 = e.args[0]
            return (None, 題目沒說(f'相似：{因}') if isinstance(因, 題目沒說) else f'相似：{因}')

    def 換問句(self, 問句):
        from 概念 import 相似形
        return 相似形.換問句(問句)

    def 有得問(self, 行們):
        return any((x.startswith(('(相似 ', '(尺寸 ')) for x in 行們))
