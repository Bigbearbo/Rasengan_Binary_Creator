# -*- coding: utf-8 -*-
import 事實_容量
from 事實種類 import 一種, 拿, 登記
_有 = '有'

def _型別(字: str) -> tuple:
    import 文法部件
    return 文法部件.型別(字.lower().split()[-1])

def _第幾句(f) -> int:
    return int(f[1][1:].split('.')[0])

def _單數(字: str) -> str:
    import 詞形
    return 詞形.幹(字.lower()) or 字.lower()

@登記
class 目標(一種):
    有人在做 = True
    名, 重播欄, 看同問 = ('目標', ('誰', '物', '值', '做什麼'), True)

    def 可寫(self, 文們):
        return {_有, '1', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}
    只說要的 = True
    算成負的 = '要做的早就做完了，還剩幾個說不出來'

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 挑(self, 空, f, 候, 看):
        if 空['缺'] != '人' or f[5] != 'x':
            return 候
        要的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == self.名 and g[5] != 'x'}
        return [x for x in 候 if x[0] in 要的] or 候

    def 補(self, 空, f, 看):
        要的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == self.名 and g[5] != 'x' and (看.原形(str(g[6])) == 看.原形(str(f[6])))}
        if f[5] == 'x' and (not 空['原字']) and (空['代號'] == f[3]) and (len(要的) == 1) and (要的 <= {*看.提過}):
            return (要的.pop(), '說過要做這件事的那個')
        return super().補(空, f, 看)

    def 用得到同問(self, 要, 同問, 看):
        if self._問剩下(要, [看.換(g, 看.帳.填) for g in 看.帳.事實], 看):
            return True
        if 要[0] == self.名 and 看.提過.get(要[4]) and (看.提過[要[4]].類 == '錢') and all((看.角色(f) == '過了' for f in 同問 if f[0] == '做量')):
            return True
        return 要[0] == '份' and any((isinstance(x, list) and x[:2] == ['性質', '非'] for x in 要)) and any((g[0] == self.名 and 看.原形(str(g[6])) == 看.原形(str(要[5]).strip('"')) for g in 看.帳.事實))

    def _問做完要多久(self, 要, 事們, 看):
        from 事實_做量 import _單位
        們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x']
        if 要[0] != '做量' or 要[6] != 'x' or 看.同問 or (_單位(要[5])[0] != '時') or (len(們) != 1) or (要[3] != 們[0][3]) or (看.原形(str(要[4])) not in {'take', 'need', 'spend', 看.原形(str(們[0][6]))}):
            return None
        率 = self._照快慢(要[3], 們[0][6], 事們, 看)
        別 = [f for f in 事們 if f[0] in ('做量', '做率', '取分', '移轉') and f is not 率 and ('x' not in f) and (not f[1].endswith('.流'))]
        if not 率 or 別 or _單數(str(率[5])) != _單數(看.叫(們[0][4]).split()[-1]):
            return None
        全 = ['做量', f'{們[0][1]}全', 們[0][2], 要[3], 率[4], 率[5], 們[0][5]]
        看.抄來源(們[0], 全, '做')
        return 全

    def _問剩下(self, 要, 事們, 看):
        if 要[0] != '量' or 看.角色(要) != '剩下':
            return None
        們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (f[6] != _有) and 看.同類(要[4], [f[4]])]
        有 = [f for f in 事們 if f[0] in ('量', '裝載') and f[1] != 要[1] and 看.同類(f[4], [要[4]])]
        return 們[0] if len(們) == 1 and (not 有) else None

    def 整理(self, 事們, 要, 看):
        if 要[0] == '份' and any((isinstance(x, list) and x[:2] == ['性質', '非'] for x in 要)):
            做 = 看.原形(str(要[5]).strip('"'))
            們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (看.原形(str(f[6])) == 做) and (要[3] in (f[3], '那裡') or 要[3] not in 看.提過) and 看.同類(要[4], [f[4]])]
            if len(們) == 1 and (not any((f[0] == '量' and f[4] == 要[4] for f in 事們))):
                return (事們, [self.名, 要[1], 要[2], 們[0][3], 們[0][4], 要[6], 們[0][6]])
        if (全 := self._問做完要多久(要, 事們, 看)):
            return ([*(f for f in 事們 if f[0] != self.名), 全], 要)
        if (剩 := self._問剩下(要, 事們, 看)):
            return (事們, [self.名, 要[1], 要[2], 剩[3], 剩[4], 要[5], 剩[6]])
        return (事們, 要)

    def 變成(self, f, 看):
        return [f]

    def 沒算到(self, f, 要, 看):
        if self._問做完要多久(要, [看.換(g, 看.帳.填) for g in 看.帳.事實], 看):
            return None
        if 要[0] == '做量' and 要[3] == f[3] and (看.原形(str(要[4])) == 看.原形(str(f[6]))) and any((g[0] == '做量' and g[3] == f[3] and str(g[6]).isdigit() for g in 看.同問)):
            return None
        import 事實_配
        if 事實_配.是做法(f, 要, 看):
            return None
        if 要[0] == '率' and ' of ' in 看.叫(f[4]) and 拿('率').問那一批(要, 看.叫(f[4]), 看):
            return None
        return None if 要[0] == self.名 or (要[0] == '裝載' and 看.角色(要).startswith('要用') and (事實_容量._容量(看.事們, 看).要裝的(要, f[4], 要[4]) == [str(f[5])])) else '說的是要幾個，還沒做；問的不是還差幾個'

    def 找(self, 要, 事們, 看):
        _, _, _, 誰, 物, _, 做 = 要[:7]
        們 = [f for f in 事們 if f[0] == self.名 and f[3] == 誰 and 看.同類(物, [f[4]])]
        if not 們:
            們 = [f for f in 事們 if f[0] == self.名 and f[3] in 看.提過 and (看.提過[f[3]].類 not in ('人', '組織', '動物')) and 看.同類(物, [f[4]])]
        if not 們 and 看.角色(要) == '還差' and (做 != _有):
            們 = [[self.名, f[1], f[2], 誰, f[4], f[5], 做] for f in 事們 if f[0] == '量' and f[3] == 誰 and 看.同類(物, [f[4]])]
        if not 們 and 看.角色(要) == '還差':
            們 = [[self.名, f[1], f[2], 誰, 物, f[-1], 做] for f in self._那段路(物, 做, 看)]
        if not 們 and 看.角色(要) == '還差' and (看.原形(str(做)) == 'read'):
            們 = [[self.名, f[1], f[2], 誰, f[4], f[5], 做] for f in 事們 if f[0] == '量' and f[3] in 看.提過 and (看.提過[f[3]].類 not in ('人', '組織', '動物')) and ('讀物' in _型別(看.叫(f[3]))) and 看.同類(物, [f[4]])]
        if any((f[0] != self.名 and (not (f[0] == '做量' and (做 == _有 and 看.角色(f) == '過了' or self._照快慢(誰, 做, 事們, 看)))) for f in 看.同問)):
            return (None, f'問的那句還有「{看.同問[0][0]}」沒用到')
        if 看.提過[物].類 == '錢' and (not 們 or any((f[0] == self.名 for f in 看.同問))):
            if 們:
                return (None, '要多少錢說過了，又說要買什麼，是不是同一筆沒說')
            錢, 因 = self._要付多少(誰, 物, 事們, 看)
            式, 因 = self._有幾個(誰, 物, 看) if 錢 else (None, 因)
            return (f'{錢} - ({式})', '') if 式 else (None, 因)
        if not 們 and 事實_容量._容量(事們, 看).每個裝(物):
            裝 = ['裝載', f'{要[1]}要用', 要[2], 誰, 物, 要[5]]
            看.抄來源(要, 裝, '要用·多')
            return 拿('裝載').找(裝, 事們, 看)
        if len(們) != 1:
            return (None, '目標不只一個' if 們 else f'沒說 {看.叫(誰)} 要幾個 {看.叫(物)}')
        要的 = 看.原形(們[0][6]) if 們[0][6] != _有 else _有
        if 看.原形(做) != 要的 and (要的 != _有 and 做 != _有 or (要的 == _有 and 看.角色(要) == '還差·做掉')):
            return (None, f'目標是{要的}，問的是{做}')
        式, 因 = self._有幾個(誰, 物, 看) if 要的 == _有 else self._做了幾個(誰, 物, 要的, 事們, 看, 要)
        if 式 and 要的 != _有:
            看.各份 = [*getattr(看, '各份', []), f'{們[0][5]} + ({式})']
        return (f'{們[0][5]} - ({式})', '') if 式 else (None, 因)

    @staticmethod
    def _那段路(物, 做, 看) -> list:
        import 文法部件
        from 事實_做量 import _單位
        if _單位(看.叫(物))[0] != '長' or not 文法部件.走動(看.原形(str(做))):
            return []
        多遠 = {'離': 6, '尺寸': 6, '量值': 7}
        全 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
        們 = [f for f in 全 if f[0] == '離' or (f[0] == '尺寸' and f[4] == '長') or (f[0] == '量值' and f[5] == '自己')]
        單 = next((i for i, c in enumerate(們[0]) if i > 2 and str(c).lower().rstrip('s') == 看.叫(物).lower().rstrip('s')), 0) if len(們) == 1 else 1
        return [[*f[:3], str(f[多遠[f[0]]])] for f in 們] if 單 else []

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
    def _照快慢(誰, 做, 事們, 看):
        原 = 看.原形(str(做))
        率 = [f for f in 事們 if f[0] == '做率' and f[3] == 誰 and (看.原形(str(f[4])) == 原)]
        另 = [f for f in 事們 if f[0] == '移轉' and (not f[1].endswith('.流')) and (誰 in f[3:5]) and (看.動詞(f) == 原)]
        return 率[0] if len(率) == 1 and (not 另 or (看.同問 and all((_第幾句(f) < _第幾句(率[0]) for f in 另)))) else None

    @staticmethod
    def _做了幾個(誰, 物, 做, 事們, 看, 要):
        搬 = [f for f in 看.搬的們() if 誰 in f[3:5] and 看.同類(物, [f[5]])]
        同 = [f for f in 搬 if 看.動詞(f) == 做]
        單 = [f for f in 事們 if f[0] in ('做量', '做率', '去回', '比做量') and f[3] == 誰]
        if (率 := 目標._照快慢(誰, 做, 事們, 看)):
            式, 因 = 拿('做量').找(['做量', 率[1], 要[2], 誰, 率[4], 率[5], 'x'], 事們, 看)
            return (' + '.join([*map(看.那筆的數, [f for f in 同 if not f[1].endswith('.流')]), 式]), '') if 式 else (None, 因)
        做的 = [f for f in 單 if f[0] == '做量' and 看.原形(str(f[4])) == 做 and str(f[6]).replace('/', '').isdigit() and (_單數(str(f[5])) == _單數(看.叫(物).split()[-1]))]
        if len(做的) != len([f for f in 單 if 看.原形(str(f[4])) == 做]):
            return (None, f'{做} 了幾個，有的還不會算')
        if not 同 and (not 做的):
            return (None, f'沒說 {看.叫(誰)} 已經 {做} 了幾個')
        if 同 and 同[0][4] == 誰 and any((f[0] == '量' and f[3] == 誰 and 看.同類(物, [f[4]]) for f in 事們)):
            return (None, '手上本來就有的，算不算進目標沒說')
        return (' + '.join([*map(看.那筆的數, 同), *(str(f[6]) for f in 做的)]), '')

    def 入簿(self, 號, t, 參, 簿):
        return
