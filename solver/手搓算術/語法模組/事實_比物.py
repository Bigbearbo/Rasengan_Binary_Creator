# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 事實種類 import 一種, 分不清, 拿, 性質, 登記, 題目沒說
from 事實_比較 import _那次, 化, 算

def _換個字說(甲: str, 乙: str) -> bool:
    from 基本.查 import 動作類
    return 動作類(甲) == 動作類(乙) == '做出'

@登記
class 比物(一種):
    名, 說有多少 = ('比物', True)

    def 比兩樣東西(self, f, 甲, 乙) -> bool:
        return {甲, 乙} == {*f[4:6]}

    def 帳格(self, 參):
        return [(參[0], 參[1]), (參[0], 參[2])]

    @staticmethod
    def _跟哪種(f, 看) -> tuple:
        前 = tuple(map(int, re.findall('\\d+', f[1])))
        甲 = 看.換(f[4], 看.帳.填)
        最近, 們 = (-1, set())
        for h in 看.帳.事實:
            if 'x' in h:
                continue
            序 = tuple(map(int, re.findall('\\d+', h[1])))
            if not 序 or 序 >= 前 or 序[0] < 最近:
                continue
            物們 = {o for _, o in 看.帳格(看.換(h, 看.帳.填)) if o in 看.提過 and o != 甲}
            if 物們:
                if 序[0] > 最近:
                    最近, 們 = (序[0], set())
                們.update(物們)
        return (們.pop(), '前面剛數過的那種') if len(們) == 1 else (None, 題目沒說('跟哪一種比，沒說'))

    def 補(self, 空, f, 看):
        if 空['代號'] == f[5] and (not 空['原字']):
            return self._跟哪種(f, 看)
        if 空['缺'] == '人' and 空['原字'].lower().startswith('it@') and 性質(f).get('事'):
            import 事實_一共
            if (誰 := 事實_一共.做那件事的(看, 性質(f)['事'])):
                return 誰
        if 空['代號'] == f[5] and (not 空['原字']):
            return self._跟哪種(f, 看)
        if 空['缺'] != '人' or 空['原字']:
            return None
        帳, 有 = (看.帳, {})
        f = 看.換(f, 帳.填)
        f = [*f[:5], self._跟哪種(f, 看)[0], *f[6:]] if str(f[5]).startswith('空') else f
        for g in (看.換(g, 帳.填) for g in 帳.事實 if g[1] != f[1]):
            for p, o in 看.帳格(g):
                if p != '外' and (not str(p).startswith('空')) and (o in f[4:6]):
                    有.setdefault(p, {}).setdefault(o, g[1])
        全 = {p: o for p, o in 有.items() if len(o) == 2} or 有
        if not 全:
            return ('那裡', '沒說在哪，表上也沒有誰有')
        if [*全] == ['那裡'] and (動過 := {g[1]: p for g in (看.換(g, 帳.填) for g in 帳.事實) if 拿(g[0]).是事件 for p, o in 看.帳格(g) if p != '那裡' and o in f[4:6]}):
            return (None, f"{'、'.join(動過)} 搬的是不是那裡的，沒說")
        return {空['代號']: [(p, f"{'、'.join(o.values())} 有這樣東西") for p, o in 全.items()]}

    def 旁邊的人(self, 參, 代):
        return None if 代 not in 參 else [] if 代 == 參[0] else [參[0]]

    def 變成(self, f, 看):
        super().變成(f, 看)
        if not 看.問 and (分 := _跟別的比(f, 看)) is not None:
            return 分
        動 = 性質(f).get('事')
        if f[6] == '倍' and (not 動) and (同單位 := _量的同一種單位(*f[4:6], 看)):
            f = [*f[:4], *同單位, *f[6:]]
        主, 甲, 乙, 型, 值 = f[3:8]
        import 事實_一共
        if 看.問 or (not 動 and (not (事實_一共.說的那些(看) or [None] * 5)[4])):
            return [f]
        if 動 and 事實_一共.是做的(看, f) and (not self._做過(f, 動, 看)):
            return 事實_一共.各做幾個(看, f, 事實_一共.說的那些(看))
        if (們 := 事實_一共.說的那些(看)) and 們[4]:
            型, 值 = 化(型, 值)
            頭 = ['移轉', *事實_一共.從誰到誰(主, 看.原形(動))] if 動 else ['量', 主]
            出 = [[頭[0], f'{f[1]}.乙', f[2], *頭[1:], 乙, 事實_一共.新未知(f[1])], [頭[0], f'{f[1]}.甲', f[2], *頭[1:], 甲, ['算', 型, f'⟨{f[1]}.乙⟩', 值]]]
            for g in 出:
                看.抄來源(f, g, 看.原形(動 or 'have'))
                if g[0] == '移轉':
                    格 = '來' if g[4] == '外' else '去'
                    看.源們[g[1]] = [[x[0], x[1].replace('主@', 格 + '@'), *x[2:]] if isinstance(x, list) and x[0] == '文' else x for x in 看.源們[g[1]]]
            return 出
        if not self._做過(f, 動, 看):
            return []
        型, 值 = 化(型, 值)
        g, 倒 = self._說過的那樣(f, 動, 看) or (_那次(主, 乙, 動, 看), False)
        再, 幾 = (再差(f), 看.那筆的數(g))
        if 倒:
            甲, 值 = (乙, str(-F(值) if 型 == '差' else 1 / F(值)))
            幾 = ['算', '差', 幾, str(-F(再))] if 再 else 幾
        新 = ['移轉', *f[1:3], *g[3:5], 甲, ['算', '差', ['算', 型, 幾, 值], 再] if 再 and (not 倒) else ['算', 型, 幾, 值]]
        看.抄來源(f, 新, 看.角色(g))
        return [新]

    def 交代了(self, f, 做們) -> bool:
        import 詞形
        原 = lambda w: 詞形.動詞原形(str(w).strip('"')) or str(w)
        動 = 性質(f).get('事') or 'have'
        return all((g[0] == '做' and g[3] == f[3] and (g[5] in f[4:6]) and (原(g[4]) == 原(動)) for g in 做們))

    @staticmethod
    def _做過(f, 動, 看) -> list:
        return [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('移轉', '比較') and g[1] != f[1] and (f[3] in g[3:5]) and (看.原形(性質(g).get('事', '')) in ('', 看.原形(動))) and (g[0] == '比較' or 看.動詞(g) == 看.原形(動) or (_換個字說(看.動詞(g), 看.原形(動)) and g[5] in f[4:6])) and (not {'x', '-x'} & {str(x) for x in g})]

    def 沒算到(self, f, 要, 看):
        動 = 性質(f).get('事')
        if (們 := __import__('事實_一共').說的那些(看)) and 們[4]:
            return None
        if 動 and 要[0] != '比物' and (not self._做過(f, 動, 看)) and any((isinstance(x, str) and x in 看.提過 and any((看.算是(x, o) for o in f[4:6])) for x in 要[3:])):
            return 題目沒說(f'{看.叫(f[3])} {動} 幾個 {看.叫(f[4])}、{看.叫(f[5])}，只說差多少')
        return super().沒算到(f, 要, 看)

    @staticmethod
    def _說過的那樣(f, 動, 看):
        主, 甲, 乙, 型, 值 = f[3:8]
        全 = [g for g in 比物._做過(f, 動, 看) if g[0] == '移轉']
        有甲, 有乙 = ([g for g in 全 if 看.同類(物, [g[5]])] for 物 in (甲, 乙))
        if len(有甲) + len(有乙) != 1:
            return None
        return ((有甲 or 有乙)[0], True) if 有甲 and re.fullmatch('-?[\\d./]+', str(值)) and F(值) else ((有甲 or 有乙)[0], False) if 有乙 else None

    def 可寫(self, 文們):
        from 概念 import 行成事實_加總
        import 詞形
        return {'多成', '少成', *self.比寫的(文們), *(['1'] if any((格 == '值' and (re.match('(?i)as ', 字) or (字.isalpha() and 行成事實_加總.一樣多(詞形.動詞原形(字.lower()) or ''))) for 格, _, 字 in 文們)) else ())}

    def 找(self, 要, 事們, 看):
        主, 甲, 乙, 型, 值 = 要[3:8]
        if 型 not in ('差', '倍') or 值 not in ('x', '-x'):
            return super().找(要, 事們, 看)
        if len((說過 := {(g[6], str(g[7])) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '比物' and g[1] != 要[1] and (g[3:6] == 要[3:6]) and (看.原形(性質(g).get('事', '')) == 看.原形(性質(要).get('事', '')))})) == 1 and (直 := 說過.pop())[0] == 型 and re.fullmatch('[\\d./]+', 直[1]):
            return (直[1] if 值 == 'x' else f'0 - {直[1]}', '')
        if (動 := 性質(要).get('事')):
            a, b = (看.那筆的數(_那次(主, x, 動, 看)) for x in (甲, 乙))
            return (f'{a} / {b}' if 型 == '倍' else f'{a} - {b}' if 值 == 'x' else f'{b} - {a}', '')
        格甲, 格乙 = (看.格們(主, 甲), 看.格們(主, 乙))
        if not 格甲 and (not 格乙):
            兩邊 = [拿('率')._答(['量', 要[1], 要[2], 主, 物, 'x'], 事們, 看) for 物 in (甲, 乙)]
            if all((x and x[0] for x in 兩邊)):
                格甲, 格乙 = ([f'({x[0]})'] for x in 兩邊)
        if not 格甲 or not 格乙:
            return (None, f'表上沒有 {看.叫(主)} 的 {看.叫(乙 if 格甲 else 甲)}')
        a, b = (f"({' + '.join(g)})" for g in (格甲, 格乙))
        return (f'{a} / {b}' if 型 == '倍' else f'{a} - {b}' if 值 == 'x' else f'{b} - {a}', '')

    def 入簿(self, 號, t, 參, 簿):
        主, 甲, 乙, 型, 值 = 參[:5]
        if any((isinstance(x, list) and x[:2] == ['性質', '事'] for x in 參[5:])):
            return
        底 = f'{主}.{乙}@t{t}'
        if (再 := 再差(參)):
            底, 型, 值 = (['算', 型, 底, 值], '差', 再)
        簿.寫('量', 號, t, 主, 甲, 算(簿, 型, 底, 值, 乙, t))

def 再差(參) -> str:
    from 事實_比較 import 寫的數
    質 = 性質(參)
    return str(寫的數(質['再多'])) if '再多' in 質 else str(-寫的數(質['再少'])) if '再少' in 質 else ''

def _量的同一種單位(甲: str, 乙: str, 看) -> tuple:

    def 幾種(o):
        尾 = f' of {看.叫(o)}'.lower()
        return {x.字.lower()[:-len(尾)]: 號 for 號, x in 看.提過.items() if x.字.lower().endswith(尾)}
    if 甲 not in 看.提過 or 乙 not in 看.提過:
        return ()
    a, b = (幾種(甲), 幾種(乙))
    return (*a.values(), *b.values()) if len(a) == len(b) == 1 and {*a} == {*b} else ()

def _跟別的比(f, 看) -> list | None:
    if not any((格 == '乙物' and 字.lower().startswith('other ') for 格, _, 字 in 看.文們(f))) or f[5] not in 看.提過:
        return None
    import 事實_移轉
    import 是誰的
    主, 甲, 乙, 型, 值 = f[3:8]
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[4] == 乙 and re.fullmatch('\\d+', str(g[5]))]
    甲們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[4] == 甲 and (g[3] in (主, '那裡')) and re.fullmatch('\\d+', str(g[5]))]
    if not 全 and len(甲們) == 1 and (是誰的.算在裡面(甲, 乙, 看.提過) or 是誰的.小類(看.叫(甲), 看.叫(乙))):
        型, 值 = 化(型, 值)
        別 = F(甲們[0][5]) - F(str(值)) if 型 == '差' else F(甲們[0][5]) / F(str(值))
        if 別.denominator != 1 or 別 < 0:
            raise 分不清(題目沒說(f'別的 {看.叫(乙)} 算出來不是整數'))
        新 = ['量', *f[1:3], 甲們[0][3], 乙, str(F(甲們[0][5]) + 別)]
        看.抄來源(f, 新, '持有')
        return [新]
    if len(全) != 1 or not (是誰的.算在裡面(甲, 乙, 看.提過) or 是誰的.小類(看.叫(甲), 看.叫(乙))) or 主 not in (全[0][3], '那裡'):
        raise 分不清(題目沒說(f'{看.叫(乙)} 一共有幾個，沒說'))
    型, 值 = 化(型, 值)
    n, 值 = (F(全[0][5]), F(str(值)))
    幾 = (n + 值) / 2 if 型 == '差' else n * 值 / (值 + 1)
    if 幾.denominator != 1 or not 0 <= 幾 <= n:
        raise 分不清(題目沒說(f'{看.叫(甲)} 和別的 {看.叫(乙)} 分不成整數'))
    要 = 事實_移轉.問的(看)
    新 = ['量', *f[1:3], 全[0][3] if 要 and 全[0][3] in 要 else 主, 甲, str(幾)]
    看.抄來源(f, 新, '持有')
    return [新]
