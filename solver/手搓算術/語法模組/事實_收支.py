# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 事實種類 import 一種, 性質, 登記

@登記
class 收支(一種):
    名, 不進帳, 重播欄 = ('收支', True, ('誰', '哪種', '物品', '錢', '值'))

    def 找(self, 要, 事們, 看):
        時, 次 = ({x[2].strip('"') for x in 要 if isinstance(x, list) and x[:2] == ['性質', '時']}, 性質(要).get('次', '1'))
        那天 = lambda f: {x[2].strip('"') for x in f if isinstance(x, list) and x[:2] == ['性質', '時']}
        們 = [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == self.名 and f[7] != 'x' and (f[3:5] == 要[3:5]) and (要[5] in (f[5], '任何')) and (時 <= 那天(f))]
        if not 們 or (要[4] in ('買價', '賣價', '賺一件') and len({f[7] for f in 們}) != 1):
            return (None, f'{看.叫(要[3])} 的{要[4]}，題目沒說或不只一種')
        return (str((F(們[0][7]) if 要[4] in ('買價', '賣價', '賺一件') else sum((F(f[7]) for f in 們))) * F(次)), '')
