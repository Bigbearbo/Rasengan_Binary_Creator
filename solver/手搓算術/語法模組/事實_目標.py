# -*- coding: utf-8 -*-
from 事實種類 import 一種, 登記
_有 = '有'

@登記
class 目標(一種):
    名, 重播欄, 看同問 = ('目標', ('誰', '物', '值', '做什麼'), True)

    def 可寫(self, 文們):
        return {_有, '1', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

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
        if not 們:
            們 = [f for f in 事們 if f[0] == self.名 and f[3] in 看.提過 and (看.提過[f[3]].類 not in ('人', '組織', '動物')) and 看.同類(物, [f[4]])]
        if any((f[0] != self.名 for f in 看.同問)):
            return (None, f'問的那句還有「{看.同問[0][0]}」沒用到')
        if 看.提過[物].類 == '錢' and (not 們 or 看.同問):
            if 們:
                return (None, '要多少錢說過了，又說要買什麼，是不是同一筆沒說')
            錢, 因 = self._要付多少(誰, 物, 事們, 看)
            式, 因 = self._有幾個(誰, 物, 看) if 錢 else (None, 因)
            return (f'{錢} - ({式})', '') if 式 else (None, 因)
        if len(們) != 1:
            return (None, '目標不只一個' if 們 else f'沒說 {看.叫(誰)} 要幾個 {看.叫(物)}')
        要的 = 看.原形(們[0][6]) if 們[0][6] != _有 else _有
        if 看.原形(做) != 要的 and (要的 != _有 and 做 != _有 or (要的 == _有 and 看.角色(要) == '還差·做掉')):
            return (None, f'目標是{要的}，問的是{做}')
        式, 因 = self._有幾個(誰, 物, 看) if 要的 == _有 else self._做了幾個(誰, 物, 要的, 事們, 看)
        return (f'{們[0][5]} - ({式})', '') if 式 else (None, 因)

    def _要付多少(self, 誰, 錢, 事們, 看):
        價 = {}
        for f in 事們:
            底 = f[0] == '率' and (f[7] if len(f) > 7 and isinstance(f[7], str) and f[7] else f[4])
            if 底 in 看.提過 and 看.同類(錢, [f[5]]) and (['性質', '上限'] not in f):
                價.setdefault(底, []).append(f[6])
        買 = [f for f in 看.同問 if f[3] == 誰] or [f for f in 事們 if f[0] == self.名 and f[3] == 誰]
        if not 買 and any((f[0] == self.名 and f[4] in 看.提過 and any((看.同類(o, [f[4]]) for o in 價)) for f in 事們)):
            return (None, f'想買的不是 {看.叫(誰)}')
        if not 買 and len(價) != 1:
            return (None, '要買哪一樣沒說' if 價 else f'沒說 {看.叫(誰)} 要多少錢')
        說要的 = {f[1].split('.')[0] for f in 看.帳.事實 if f[0] == self.名}
        項, 尾 = ([], lambda o: 看.叫(o).lower().split()[-1])
        for 物, 幾 in [(f[4], f[5]) for f in 買] or [(next(iter(價)), '1')]:
            中 = [v for o, vs in 價.items() if o == 物 or 看.同類(物, [o]) for v in vs]
            if len(中) != 1:
                return (None, f'{看.叫(物)} 多少錢' + ('說了不只一次' if 中 else '沒說'))
            if not 看.同問 and any((f[1].split('.')[0] not in 說要的 and 誰 in f[3:] and any((isinstance(o, str) and o in 看.提過 and (尾(o) == 尾(物)) for o in f[3:])) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
                return (None, f'{看.叫(誰)} 已經有 {看.叫(物)} 了')
            項.append(f'{幾} * {中[0]}')
        return (f"({' + '.join(項)})", '')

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
