# -*- coding: utf-8 -*-
from 事實種類 import 一種, 登記
_有 = '有'

@登記
class 目標(一種):
    名, 重播欄 = ('目標', ('誰', '物', '值', '做什麼'))

    def 可寫(self, 文們):
        return {_有, *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 挑(self, 空, f, 候, 看):
        if 空['缺'] != '人' or f[5] != 'x':
            return 候
        要的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == self.名 and g[5] != 'x'}
        return [x for x in 候 if x[0] in 要的] or 候

    def 變成(self, f, 看):
        return [f]

    def 沒算到(self, f, 要, 看):
        return None if 要[0] == self.名 else '說的是要幾個，還沒做；問的不是還差幾個'

    def 找(self, 要, 事們, 看):
        _, _, _, 誰, 物, _, 做 = 要[:7]
        們 = [f for f in 事們 if f[0] == self.名 and f[3] == 誰 and 看.同類(物, [f[4]])]
        if len(們) != 1:
            return (None, '目標不只一個' if 們 else f'沒說 {看.叫(誰)} 要幾個 {看.叫(物)}')
        要的 = 看.原形(們[0][6]) if 們[0][6] != _有 else _有
        if 看.原形(做) != 要的 and (要的 != _有 and 做 != _有 or (要的 == _有 and 看.角色(要) == '還差·做掉')):
            return (None, f'目標是{要的}，問的是{做}')
        式, 因 = self._有幾個(誰, 物, 看) if 要的 == _有 else self._做了幾個(誰, 物, 要的, 事們, 看)
        return (f'{們[0][5]} - ({式})', '') if 式 else (None, 因)

    @staticmethod
    def _有幾個(誰, 物, 看):
        return 看.加起來([(誰, 物)])

    @staticmethod
    def _做了幾個(誰, 物, 做, 事們, 看):
        搬 = [f for f in 看.搬的們() if 誰 in f[3:5] and 看.同類(物, [f[5]])]
        同 = [f for f in 搬 if 看.動詞(f) == 做]
        單 = [f for f in 事們 if f[0] in ('做量', '做率', '去回', '比做量') and f[3] == 誰]
        做的 = [f for f in 單 if f[0] == '做量' and 看.原形(str(f[4])) == 做 and str(f[6]).replace('/', '').isdigit() and (看.原形(str(f[5]).rstrip('s')) == 看.原形(看.叫(物).split()[-1]))]
        if len(做的) != len([f for f in 單 if 看.原形(str(f[4])) == 做]):
            return (None, f'{做} 了幾個，有的還不會算')
        if not 同 and (not 做的):
            return (None, f'沒說 {看.叫(誰)} 已經 {做} 了幾個')
        if 同 and 同[0][4] == 誰 and any((f[0] == '量' and f[3] == 誰 and 看.同類(物, [f[4]]) for f in 事們)):
            return (None, '手上本來就有的，算不算進目標沒說')
        return (' + '.join([*map(看.那筆的數, 同), *(str(f[6]) for f in 做的)]), '')

    def 入簿(self, 號, t, 參, 簿):
        return
