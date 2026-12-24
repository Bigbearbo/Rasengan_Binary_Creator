# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 事實種類 import 一種, 分不清, 性質, 登記
_無 = '無'

def _路(看) -> list:
    return [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '離' and 'x' not in g]

def _是他家(看, 路, 主) -> bool:
    家 = 性質(路).get('家', '')
    人們 = [h for h, x in 看.提過.items() if x.類 == '人']
    return bool(家) and (看.叫(主) == 家 or (家.lower() in ('his', 'her', 'their') and 人們 == [主]))

def _接得上(看, f) -> list:
    _, _, _, 主, _, 從, 去 = f[:7]
    出 = []
    for g in _路(看):
        甲, 乙 = (g[3], g[4])
        if 去 in (甲, 乙) and 甲 != 乙:
            另 = 乙 if 去 == 甲 else 甲
            if 從 == 另 or (從 == _無 and (另 == _無 or (另 == 乙 and _是他家(看, g, 主)))):
                出.append(g)
    return 出

def _一趟多遠(看, f):
    們 = [(2 * F(str(g[6])), g[5]) for g in _接得上(看, f)]
    們 += [(F(str(g[6])), 看.叫(g[5])) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '率' and 'x' not in g and ('來回' in _用處(看.叫(g[4]))) and _是數(g[6])]
    return 們[0] if len(們) == 1 else None

def _用處(名: str) -> set:
    from 基本.查 import 字的用處
    字們 = 名.lower().split()
    return set().union(*map(字的用處, 字們)) if len(字們) > 1 else set()

def _是數(x) -> bool:
    try:
        return F(str(x)) >= 0
    except (ValueError, ZeroDivisionError):
        return False

def _自成一格(文們):
    return {_無, *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

@登記
class 離(一種):
    名, 重播欄 = ('離', ('甲', '乙', '單位', '值'))

    def 可寫(self, 文們):
        return _自成一格(文們)

    def 旁邊的人(self, 參, 代):
        return [p for p in 參[:2] if p != 代] if 代 in 參 else None

    def 找(self, 要, 事們, 看):
        中 = [g for g in _路(看) if {g[3], g[4]} == {要[3], 要[4]}]
        if len(中) != 1:
            return (None, '這兩個地方離多遠，' + ('說了好幾次' if 中 else '沒說'))
        if 中[0][5].rstrip('s') != 要[5].rstrip('s'):
            return (None, '問的單位跟題目說的不一樣，還不會換')
        return (str(中[0][6]), '')

    def 有得問(self, 行們):
        import 描述入口
        self.說的單位 = {f[5] for f in 描述入口.事實們(行們) if f[0] == '離'}
        return len(self.說的單位) == 1

    def 換問句(self, 問句):
        單 = ''.join(self.說的單位)
        if (m := re.fullmatch("How far (is|was) (the [a-z]+|[A-Z][a-z]+'s [a-z]+|(?:his|her|their) [a-z]+) (?:away )?from ([^,?]+)\\?", 問句.strip())):
            return [f'{m[2][0].upper()}{m[2][1:]} {m[1]} x {單} from {m[3]}.']
        return []

    def 沒算到(self, f, 要, 看):
        if 要[0] in ('做量', '做率') and (not any((g[1] == f[1] for h in 看.帳.事實 if h[0] == '去回' for g in _接得上(看, 看.換(h, 看.帳.填))))):
            return '說了離多遠，走的是不是這段路沒說'
        return None

    def 入簿(self, 號, t, 參, 簿):
        return

@登記
class 去回(一種):
    名, 重播欄 = ('去回', ('主', '動', '從', '去', '趟', '每'))

    def 可寫(self, 文們):
        return _自成一格(文們)

    def 旁邊的人(self, 參, 代):
        return [p for p in (參[0], *參[2:4]) if p != 代] if 代 in 參 else None

    def 變成(self, f, 看):
        if '+' in f[3] or 看.問 or (not (趟 := _一趟多遠(看, f))):
            return [f]
        多, 單 = (趟[0] * (1 if f[7] == _無 else F(str(f[7]))), 趟[1])
        g = ['做量', f'{f[1]}路', f[2], f[3], f[4], 單, str(多)] if f[8] == _無 else ['做率', f'{f[1]}路', f[2], f[3], f[4], 單, f[8], str(多)]
        看.抄來源(f, g, '走')
        return [g]

    def 沒算到(self, f, 要, 看):
        return '有一趟多遠對不出來' if 要[0] in ('做量', '做率') and (not _一趟多遠(看, f)) else None

    def 找(self, 要, 事們, 看):
        return (None, '問去了幾趟還不會')

    def 入簿(self, 號, t, 參, 簿):
        return
