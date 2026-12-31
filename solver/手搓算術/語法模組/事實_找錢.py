# -*- coding: utf-8 -*-
from fractions import Fraction
from 事實種類 import 一種, 分不清, 拿, 登記

def _是數(x) -> bool:
    try:
        Fraction(str(x))
        return True
    except ValueError:
        return False

@登記
class 找錢(一種):
    名, 整句歸我, 重播欄 = ('找錢', True, ('人', '錢', '付', '找'))

    def 補(self, 空, f, 看):
        付們 = [g for g in 看.帳.事實 if g[0] == self.名 and g[1] != f[1] and _是數(g[5])]
        if 空['代號'] in (f[5], f[6]):
            return ('沒說', '這一句沒講')
        if 空['代號'] == f[4]:
            錢 = {看.帳.填.get(g[4], g[4]) for g in 付們} or {o.號 for o in 看.帳.提過.values() if o.類 == '錢'}
            return (錢.pop(), '付的錢、價錢用的單位') if len(錢) == 1 else (None, '找回來的是哪一種錢，沒說')
        if 空['代號'] == f[3] and (not 空['原字']):
            人 = {看.帳.填.get(g[3], g[3]) for g in 付們}
            return (人.pop(), '付錢的那個人') if len(人) == 1 else (None, '找錢給誰沒說')
        return None

    def _換成錢(self, f, 看):
        價 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '率' and g[4] == f[4] and ('裝' in 看.角色(g))]
        if f[4] not in 看.提過 or 看.提過[f[4]].類 == '錢' or (not 價):
            return f
        if len(價) > 1 or not _是數(價[0][6]):
            raise 分不清(f'{看.叫(f[4])} 一張多少，說了好幾種')
        return [*f[:4], 價[0][5], *(str(Fraction(str(x)) * Fraction(str(價[0][6]))) if _是數(x) else x for x in f[5:7]), *f[7:]]

    def 變成(self, f, 看):
        return [self._換成錢(f, 看)]

    def _付找(self, 事們, 人, 看, 要=None):
        們 = [self._換成錢(看.換(g, 看.帳.填), 看) for g in 看.帳.事實 if g[0] == self.名]
        們 = [g for g in 們 if g[3] == 人 and 'x' not in g]
        付們 = [g for g in 們 if _是數(g[5])]
        找們 = [g for g in 們 if _是數(g[6])]
        if len(付們) == len(找們) == 1 and 付們[0][1] != 找們[0][1]:
            self._同一筆(付們[0], 找們[0], 看)
        錢 = 要[5] if 要 and 要[0] == '移轉' else 要[4] if 要 else None
        if not 錢 and len({g[4] for g in 付們 + 找們}) > 1:
            raise 分不清('付和找用的錢不同')

        def 金額(g, 格):
            if not 錢 or g[4] == 錢:
                return g[格]
            from 換成元 import 值多少
            原, 問 = (值多少(看.提過[o].字) if o in 看.提過 else None for o in (g[4], 錢))
            if not 原 or not 問:
                raise 分不清('付和找的單位沒法換算')
            return str(Fraction(str(g[格])) * 原 / 問)
        return ([金額(g, 5) for g in 付們], [金額(g, 6) for g in 找們])

    @staticmethod
    def _同一筆(付, 找, 看):
        前, 後 = (看.哪天(付), 看.哪天(找))
        if 前 and 後 and (前 != 後):
            raise 分不清('付和找的時候不同，沒說是同一筆')

    def _花(self, 人, 錢, 要, 事們, 看):
        花 = ['移轉', 要[1] + '花', 要[2], 人, '外', 錢, 'x']
        看.抄來源(要, 花, '付')
        率 = 拿('率')
        得 = 率.代答(花, [], [], 事們, 看)
        if 得 is not None and 得[0]:
            return 得
        付們 = [f'({g[6]})' for g in 事們 if g[0] == '移轉' and g[3] == 人 and (g[4] == '外') and (g[5] == 錢)]
        if 付們 and 得 is None:
            return (' + '.join(付們), '')
        買家 = {g[4] for g in 事們 if g[0] == '移轉' and g[3] == '外' and (g[5] != 錢)}
        if not 買家:
            花[4], 花[5] = ('外', 錢)
            看.源們[花[1]] = [*看.源們[花[1]][:4], '整筆·花', *看.源們[花[1]][5:]]
            return 率.代答(花, [], [], 事們, 看) or (None, '花多少沒說')
        return 得 or (None, '花多少沒說')

    def 接手(self, 要, 事們, 看):
        if 要[0] != '移轉' or 要[4] != '外' or 看.提過.get(要[5]) is None or (看.提過[要[5]].類 != '錢'):
            return False
        付, 找 = self._付找(事們, 要[3], 看, 要)
        if not 付 and len(找) == 1 and self._付出那筆(要, 事們, 看):
            return True
        return len(付) == len(找) == 1 and (not any((g[0] == '移轉' and g[3] == 要[3] and (g[5] == 要[5]) for g in 事們)))

    @staticmethod
    def _付出那筆(要, 事們, 看):
        們 = [g for g in 事們 if g[0] == '移轉' and g[3] == 要[3] and (g[5] == 要[5])]
        if len(們) == 1 and 看.動詞(們[0]) in ('pay', '付'):
            for g in 看.帳.事實:
                if g[0] == '找錢' and 看.帳.填.get(g[3], g[3]) == 要[3] and _是數(g[6]):
                    找錢._同一筆(們[0], g, 看)
        return 們[0] if len(們) == 1 and _是數(們[0][6]) and (看.動詞(們[0]) in ('pay', '付')) and (看.動詞(要) not in ('pay', '付')) else None

    def 找(self, 要, 事們, 看):
        if 要[0] == '移轉':
            付, 找 = self._付找(事們, 要[3], 看, 要)
            if not 付:
                筆 = self._付出那筆(要, 事們, 看)
                if not 筆:
                    raise 分不清('沒說是哪筆付款')
                付 = [筆[6]]
            return (f'{付[0]} - {找[0]}', '')
        付, _ = self._付找(事們, 要[3], 看, 要)
        if 要[6] == 'x' and (not 付) and (not any((g[0] == '移轉' and g[5] == 要[4] and (g[3] == 要[3] or g[4] == 要[3]) and (not g[1].endswith('錢')) for g in 事們))):
            現 = [str(g[5]) for g in 事們 if g[0] == '量' and g[3] == 要[3] and (g[4] == 要[4]) and _是數(g[5])]
            if len(現) == 1:
                付 = 現
        if 要[6] == 'x' and (not 付) and (給 := self._交給店(要, 事們, 看)):
            付, 事們 = ([給[6]], [g for g in 事們 if g is not 給])
        if 要[6] == 'x' and (not 付) and (len((拿出 := [g for g in 事們 if g[0] == '移轉' and g[3] == 要[3] and (g[4] == '外') and (g[5] == 要[4]) and _是數(g[6]) and (看.動詞(g) in ('pay', '付'))])) == 1):
            付, 事們 = ([拿出[0][6]], [g for g in 事們 if g is not 拿出[0]])
        if 要[6] != 'x' or len(付) != 1:
            return (None, f"{看.叫(要[3])} 付出去多少，{('說了好幾次' if 付 else '沒說')}")
        花, 因 = self._花(要[3], 要[4], 要, 事們, 看)
        return (f'{付[0]} - ({花})', '') if 花 else (None, 因)

    @staticmethod
    def _交給店(要, 事們, 看):
        from 大類小類 import _是一種
        們 = [g for g in 事們 if g[0] == '移轉' and g[3] == 要[3] and (g[5] == 要[4]) and _是數(g[6]) and (g[4] in 看.提過) and _是一種(看.叫(g[4]).lower().split()[-1], 'mercantile establishment')]
        return 們[0] if len(們) == 1 else None

    def 沒算到(self, f, 要, 看):
        if 要[0] == '移轉' and 要[4] == '外' and (看.動詞(要) in ('pay', '付')) and _是數(f[6]) and (not _是數(f[5])) and (看.帳.填.get(f[3], f[3]) == 要[3]):
            return '付了多少，是拿出去的，還是扣掉找回來的，沒說'
        if 要[0] == '量' and 要[4] in 看.提過 and (看.提過[要[4]].類 == '錢') and (看.帳.填.get(f[3], f[3]) == 要[3]) and (not any((g[0] == '移轉' and g[5] == 要[4] and (g[3] == 要[3]) for g in 看.事們))):
            return f'{看.叫(要[3])} 付了錢，花多少沒說'
        return None

    def 入簿(self, 號, t, 參, 簿):
        花們 = [g for g in 簿.事們 if g[0] == '移轉' and g[3] == 參[0] and (g[4] == '外') and (g[5] == 參[1])]
        if _是數(參[2]) and 花們 and (sum((g[0] == self.名 and g[3] == 參[0] and _是數(g[5]) for g in 簿.事們)) == 1):
            找們 = [g[6] for g in 簿.事們 if g[0] == self.名 and g[3] == 參[0] and _是數(g[6])]
            簿.寫('加總', 號, t, 參[2], [*(簿.值(g[6]) for g in 花們), *(找們[:1] or [簿.未知('找')])])
