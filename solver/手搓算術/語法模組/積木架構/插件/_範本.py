# -*- coding: utf-8 -*-
from ..介面 import 候選, 積木, 包裝積木, 證書, 不知道

class 我的包裝(包裝積木):
    名 = '我的包裝'
    說明 = '一句話：補什麼缺'
    擁有者 = '誰／哪條線'
    舊開關 = '某某_開'
    註記前綴 = '某某'
    需要概念 = ('成本',)

class 我的獨立(積木):
    名 = '我的獨立'
    說明 = '一句話'
    擁有者 = '誰／哪條線'

    def 適用(self, 題, 基底):
        return 基底.get('status') != 'ok'

    def 解(self, 題, 環境):
        facts = [o for o in 題.資訊句 if o.get('概念') == '擁有']
        if len(facts) != 2:
            return 不知道('不是我會的形狀')
        a, b = (o['參數'][2] for o in facts)
        return 候選(值=str(int(a) + int(b)), 證書=證書(積木=self.名, 關係='總數＝兩筆擁有相加', 用了行=[o['句號'] for o in facts], 式=f'加 {a} {b}'))
