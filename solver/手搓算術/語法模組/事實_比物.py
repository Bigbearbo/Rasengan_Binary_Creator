# -*- coding: utf-8 -*-
import re
from 事實種類 import 一種, 分不清, 拿, 性質, 登記
from 事實_比較 import _那次, 化, 算

@登記
class 比物(一種):
    名, 說有多少 = ('比物', True)

    def 帳格(self, 參):
        return [(參[0], 參[1]), (參[0], 參[2])]

    def 補(self, 空, f, 看):
        if 空['缺'] != '人' or 空['原字']:
            return None
        帳, 有 = (看.帳, {})
        f = 看.換(f, 帳.填)
        for g in (看.換(g, 帳.填) for g in 帳.事實 if g[1] != f[1]):
            for p, o in 看.帳格(g):
                if p != '外' and o in f[4:6]:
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
        動 = 性質(f).get('事')
        if not 動 or 看.問:
            return [f]
        主, 甲, 乙, 型, 值 = f[3:8]
        g = _那次(主, 乙, 動, 看)
        新 = ['移轉', *f[1:3], *g[3:5], 甲, ['算', 化(型, 值)[0], 看.那筆的數(g), 化(型, 值)[1]]]
        看.抄來源(f, 新, 看.角色(g))
        return [新]

    def 可寫(self, 文們):
        return {'多成', '少成', *(['1'] if any((格 == '值' and re.match('(?i)as ', 字) for 格, _, 字 in 文們)) else ())}

    def 找(self, 要, 事們, 看):
        主, 甲, 乙, 型, 值 = 要[3:8]
        if 型 not in ('差', '倍') or 值 not in ('x', '-x'):
            return super().找(要, 事們, 看)
        if (動 := 性質(要).get('事')):
            a, b = (看.那筆的數(_那次(主, x, 動, 看)) for x in (甲, 乙))
            return (f'{a} / {b}' if 型 == '倍' else f'{a} - {b}' if 值 == 'x' else f'{b} - {a}', '')
        格甲, 格乙 = (看.格們(主, 甲), 看.格們(主, 乙))
        if not 格甲 or not 格乙:
            return (None, f'表上沒有 {看.叫(主)} 的 {看.叫(乙 if 格甲 else 甲)}')
        a, b = (f"({' + '.join(g)})" for g in (格甲, 格乙))
        return (f'{a} / {b}' if 型 == '倍' else f'{a} - {b}' if 值 == 'x' else f'{b} - {a}', '')

    def 入簿(self, 號, t, 參, 簿):
        主, 甲, 乙, 型, 值 = 參
        簿.寫('量', 號, t, 主, 甲, 算(簿, 型, f'{主}.{乙}@t{t}', 值, 乙, t))
