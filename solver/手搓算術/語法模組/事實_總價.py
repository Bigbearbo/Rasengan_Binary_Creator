# -*- coding: utf-8 -*-
import re
from 事實種類 import 一種, 登記

@登記
class 總價(一種):
    名, 重播欄 = ('總價', ('件們', '錢', '值'))

    def 可寫(self, 文們):
        return {'1'}

    def 變成(self, f, 看):
        出 = [f]
        if 看.問 or f[1].endswith('單') or f[1] in _記(看):
            return 出
        _記(看).add(f[1])
        for i, (_, o) in enumerate(f[3][1:]):
            for j, g in enumerate(_單價們(看.帳.事實, o, f[4])):
                號 = f'{i}.{j}' if j else str(i)
                出.append([f[0], f'{f[1]}.{號}單', f[2], ['部', ['1', o]], f[4], g[6]])
                看.抄來源(g, 出[-1], '單價')
        return 出

    def 接手(self, 要, 事們, 看):
        return 要[0] == '率' and 'x' in (要[3], 要[6]) and any((o == 要[4] and f[4] == 要[5] for f in 事們 if f[0] == self.名 for _, o in f[3][1:]))

    def 找(self, 要, 事們, 看):
        if 要[0] == '率':
            幾 = next((g[5] for g in 看.同問 if g[0] == '量' and g[4] == 要[4]), '1')
            return (f'({幾} * {_價(要[4])})', '')
        有 = {(o, f[4]) for f in 事們 if f[0] == self.名 for _, o in f[3][1:]}
        出 = []
        for n, o in 要[3][1:]:
            單 = [f[6] for f in 看.帳.事實 if f in _單價們(看.帳.事實, o, 要[4])]
            if (o, 要[4]) not in 有 and len(單) != 1:
                return (None, f'沒說 {看.叫(o)} 的價錢' if not 單 else f'{看.叫(o)} 說了兩種價錢')
            出.append(f'({n} * {(_價(o) if (o, 要[4]) in 有 else 單[0])})')
        return (' + '.join(出), '')

    def 入簿(self, 號, t, 參, 簿):
        for _, o in 參[0][1:]:
            簿.簿.量名.setdefault(_價(o), None)
        簿.寫('加總', 號, t, 簿.值(參[2]), [f'{n} * {_價(o)}' for n, o in 參[0][1:]])

def _記(看) -> set:
    if not hasattr(看, '總價記'):
        看.總價記 = set()
    return 看.總價記

def _單價們(事們, 物, 錢) -> list:
    return [g for g in 事們 if g[0] == '率' and g[4] == 物 and (g[5] == 錢) and re.fullmatch('\\d+(?:[./]\\d+)?', str(g[6]))]

def _價(物: str) -> str:
    return f'價{物}'
