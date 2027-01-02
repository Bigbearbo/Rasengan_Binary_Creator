# -*- coding: utf-8 -*-
from fractions import Fraction as F
from 事實種類 import 一種, 分不清, 登記

def 誰有(看, 物='', 誰='', 除='') -> list:
    換 = 看.帳.填.get
    格們 = [(換(p, p), 換(o, o)) for g in 看.帳.事實 if (g[0] in ('量', '移轉') or (g[0] == '裝載' and 看.角色(g) == '也許滿')) and g[1] != 除 and ('x' not in g) for p, o in 看.帳格(g) or [(g[3], g[4])]]
    return list(dict.fromkeys((x for x in 格們 if x[0] != '外' and x[1] in 看.提過 and (not 物 or x[1] == 物) and (not 誰 or x[0] == 誰))))

@登記
class 變倍(一種):
    名, 是事件, 搬東西, 重播欄 = ('變倍', True, True, ('誰', '物品', '值'))

    def 帳格(self, 參):
        return [(參[0], 參[1])]

    def 補(self, 空, f, 看):
        from 概念 import 升降
        字 = 空['原字'].rpartition('@')[0]
        if 空['缺'] == '數':
            return (值, f'{字} 就是 {值} 倍') if (值 := 升降.幾倍(字)) else None
        if 空['缺'] == '東西' and (字.lower() in 升降.總稱() or 字.lower() == 'what'):
            們 = [o for _, o in 誰有(看, 誰=看.帳.填.get(f[3], f[3]), 除=f[1])]
            return (們[0], f'{字}：他有的只有這一種') if len(們) == 1 else (None, f'{字} 是哪一種東西，沒說清楚')
        return None

    def 變成(self, f, 看):
        誰, 物, 倍 = f[3:6]
        問 = next((看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' in g), None)
        if 問 and 物 in 看.提過 and (問物們 := [o for _, o in 看.帳格(問) if o in 看.提過]) and (not any((看.同類(o, [物]) or 看.同類(物, [o]) or 看.提過[o].類 == 看.提過[物].類 == '錢' for o in 問物們))):
            return []
        有 = [o for o in 看.有.get(誰, ()) if o in 看.提過]
        if 物 not in 有 and 物 in 看.提過 and (看.提過[物].類 == '錢'):
            有 = [o for o in 有 if 看.提過[o].類 == '錢']
            物 = 有[0] if len(有) == 1 else 物
        if 物 not in 有 and (誰, 物) not in 誰有(看, 除=f[1]):
            if 問 and (人們 := {p for p, _ in 看.帳格(問)}) and (誰 in 看.提過) and (誰 not in 人們) and all((p in 看.提過 for p in 人們)):
                return []
            raise 分不清(f'{看.叫(誰)} 原來有沒有 {看.叫(物)}，整題都沒說，不知道是什麼的 {倍} 倍')
        倍 = F(倍)
        return [['取分', *f[1:3], '外', 誰, 物, str(倍 - 1), '現在'] if 倍 > 1 else ['取分', *f[1:3], 誰, '外', 物, str(1 - 倍), '現在']]
