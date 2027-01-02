# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 事實種類 import 一種, 分不清, 只算到一份, 性質, 拿, 登記, 題目沒說
_無 = '無'

def _路(看) -> list:
    return [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '離' and 'x' not in g]

def _是他家(看, 路, 主) -> bool:
    家 = 性質(路).get('家', '')
    人們 = [h for h, x in 看.提過.items() if x.類 == '人']
    if any((看.叫(x).lower() == 'home' for x in 路[3:5] if x in 看.提過)) and 人們 == [主]:
        return True
    return bool(家) and (看.叫(主) == 家 or (家.lower() in ('his', 'her', 'their') and 人們 == [主]))

def _接得上(看, f) -> list:
    _, _, _, 主, _, 從, 去 = f[:7]
    出 = []
    if 去 == _無 and 從 == _無 and (f[7] != '1/2'):
        路們 = _路(看)
        return 路們 if len(路們) == 1 and _是他家(看, 路們[0], 主) else []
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
    if not 們 and f[7] == '1/2' and (f[5] == f[6] == _無):
        去的 = [h for h in (看.換(h, 看.帳.填) for h in 看.帳.事實) if h[0] == '去回' and h[3] == f[3] and (h[1] != f[1]) and (h[6] != _無)]
        們 = [(2 * F(str(g[6])), g[5]) for g in (*_走過(看, f), *(g for h in 去的 for g in _接得上(看, h)))]
    return 們[0] if len(們) == 1 else None

def _多遠(g):
    return g[7 if g[0] == '做率' else 6]

def _走過(看, f, 每天的=False) -> list:
    return [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if (g[0] == '做量' or (每天的 and g[0] == '做率')) and g[3] == f[3] and ('x' not in g) and _是數(_多遠(g)) and (_是長度(g[5]) or (看.角色(g).startswith('走') and _是幾個路口(看, g[5])))]

def _去的那段(看, f):
    們 = [g for g in _走過(看, f, True) if g[0] == '做量' or g[6] == f[8]]
    if f[7] not in (_無, '1') or f[5] != _無 or len(們) != 1 or (_第幾句(們[0]) >= _第幾句(f)):
        return None
    地 = re.search('·地([^·]+)', 看.角色(們[0]))
    return 們[0] if 地 and (f[6] == _無 or 看.叫(f[6]).lower() == 地[1].strip('_').replace('_', ' ').lower()) else None

def 不重算那段路(事們, 看) -> list:
    說路的 = [g[1] for f in (看.換(f, 看.帳.填) for f in 看.帳.事實) if f[0] == '去回' and f[8] != _無 and (not _一趟多遠(看, f)) and (g := _去的那段(看, f))]
    return [g for g in 事們 if g[1] not in 說路的]

def _第幾句(f) -> int:
    return int(f[1][1:].split('.')[0])

def _是幾個路口(看, 單) -> bool:
    from 基本.查 import 字的用處
    return '街上量路的' in 字的用處(看.原形(看.叫(單)))

def _是長度(單: str) -> bool:
    from 事實_做量 import _單位
    return _單位(單)[0] == '長'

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
        import 看表
        self.說的單位 = {f[5] for f in 看表.事實們(行們) if f[0] == '離'}
        return len(self.說的單位) == 1

    def 換問句(self, 問句):
        單 = ''.join(self.說的單位)
        if (m := re.fullmatch("How far (is|was) (the [a-z]+|[A-Z][a-z]+'s [a-z]+|(?:his|her|their) [a-z]+) (?:away )?from ([^,?]+)\\?", 問句.strip())):
            return [f'{m[2][0].upper()}{m[2][1:]} {m[1]} x {單} from {m[3]}.']
        return []

    def 沒算到(self, f, 要, 看):
        if 要[0] in ('做量', '做率') and (not 拿('做量').扣過路長(看)) and (not getattr(看, '整件用了', ())) and (not any((g[1] == f[1] for h in 看.帳.事實 if h[0] == '去回' for g in _接得上(看, 看.換(h, 看.帳.填))))):
            return '說了離多遠，走的是不是這段路沒說'
        return None

    def 入簿(self, 號, t, 參, 簿):
        return

@登記
class 去回(一種):
    退回不能少 = True
    名, 重播欄 = ('去回', ('主', '動', '從', '去', '趟', '每'))

    def 可寫(self, 文們):
        return _自成一格(文們) | {'1/2'}

    def 旁邊的人(self, 參, 代):
        return [p for p in (參[0], *參[2:4]) if p != 代] if 代 in 參 else None

    def 補(self, 空, f, 看):
        if 空['缺'] == '數' and 空['代號'] == f[7] and (空['原字'].rpartition('@')[0].lower() in ('a', 'an', 'the', 'one')):
            return ('1', f"{空['原字'].rpartition('@')[0]}＝1")
        return super().補(空, f, 看)

    def 變成(self, f, 看):
        if '+' in f[3] or 看.問:
            return [f]
        if (趟 := _一趟多遠(看, f)):
            pass
        elif (去的 := _去的那段(看, f)):
            趟 = (2 * F(str(_多遠(去的))), 去的[5])
            if f[8] == _無:
                f = [*f[:7], '1/2', f[8]]
        else:
            return [f]
        多, 單 = (趟[0] * (1 if f[7] == _無 else F(str(f[7]))), 趟[1])
        from 基本.查 import 動作類
        動 = f[4] if 動作類(看.原形(f[4])) == '移動' else 'travel'
        g = ['做量', f'{f[1]}路', f[2], f[3], 動, 單, str(多)] if f[8] == _無 else ['做率', f'{f[1]}路', f[2], f[3], 動, 單, f[8], str(多)]
        看.抄來源(f, g, '走')
        if 看.角色(f).endswith('一樣快') and len((快 := [r for r in (看.換(r, 看.帳.填) for r in 看.帳.事實) if r[0] == '做率' and r[3] == f[3] and ('x' not in r)])) == 1:
            r = ['做率', f'{f[1]}快', f[2], f[3], 動, *快[0][5:]]
            看.抄來源(f, r, '走')
            return [g, r]
        return [g]

    def 沒算到(self, f, 要, 看):
        if 要[0] in ('做量', '做率') and 要[3] != f[3] and ('人' == getattr(看.提過.get(要[3]), '類', '')):
            return None
        if 要[0] == '做量' and 要[3] == '外' and (__import__('單位換算').單位(要[5]) is None):
            return None
        if 要[0] not in ('做量', '做率') or _一趟多遠(看, f) or _去的那段(看, f) or (f[7] == '1/2' and f[6] != _無 and (not _路(看)) and (not [g for g in _走過(看, f) if _第幾句(g) < _第幾句(f)])):
            return None
        前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[3:4] == [f[3]] and 'x' not in g and (_第幾句(g) < _第幾句(f))]
        if f[7] == '1/2' and (快 := [g for g in 前 if g[0] == '做率']):
            return 只算到一份('回來那一段要再算一次：去的只說了多快、走多久', [str(F(str(q[7])) * F(str(g[6]))) for q in 快 for g in 前 if g[0] == '做量' and g[5].rstrip('s') == q[6].rstrip('s') and _是數(q[7]) and _是數(g[6])])
        return 題目沒說('回來那一段多遠，沒說') if f[7] == '1/2' and _走過(看, f) else 題目沒說('有一趟多遠對不出來')

    def 找(self, 要, 事們, 看):
        return (None, '問去了幾趟還不會')

    def 入簿(self, 號, t, 參, 簿):
        return

@登記
class 繞(一種):
    名, 重播欄 = ('繞', ('主', '動', '什麼', '圈'))

    def 可寫(self, 文們):
        return _自成一格(文們) | {'1'}

    def 旁邊的人(self, 參, 代):
        return [p for p in (參[0], 參[2]) if p != 代] if 代 in 參 else None

    def 補(self, 空, f, 看):
        們 = {看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '尺寸' and 'x' not in g and (g[3] != '圓周率')}
        if 空['代號'] == f[5] and len(們) == 1:
            return (next(iter(們)), '只有這一樣說了多大')
        return super().補(空, f, 看)

    def 變成(self, f, 看):
        if 看.問 or not (圈 := _一圈多長(看, f)):
            return [f]
        g = ['做量', f'{f[1]}圈', *f[2:5], 圈[1], str(圈[0] * F(str(f[6])))]
        看.抄來源(f, g, '走')
        return [g]

    def 沒算到(self, f, 要, 看):
        if 要[0] in ('做量', '做率') and 要[3] == f[3] and (not _一圈多長(看, f)):
            return '繞的那一圈多長，還不會算或沒說'
        return None

    def 找(self, 要, 事們, 看):
        return (None, '問繞了幾圈還不會')

    def 入簿(self, 號, t, 參, 簿):
        return

def _一圈多長(看, f):
    import 事實_尺寸 as 尺
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '尺寸' and 'x' not in g]
    什麼 = 看.換(f[5], 看.帳.填)
    們 = {g[3] for g in 全}
    if 什麼 not in 們:
        像 = {x for x in 們 if 看.叫(什麼).lower() == 看.叫(x).lower().split()[-1]}
        什麼 = next(iter(像)) if len(像) == 1 else 什麼
    大小 = [g for g in 全 if g[3] == 什麼]
    if not 大小 or not _是數(f[6]):
        return None
    單 = re.sub('^(?:square|cubic)_', '', 大小[0][5])
    try:
        return (F(str(尺._算(['尺寸', *大小[0][1:4], '周長', 單, 'x'], 全, 看))), 單)
    except (尺.不接, 尺.排表.接不上, 尺.法.不懂, 尺.法.條件不夠, ValueError):
        return None
