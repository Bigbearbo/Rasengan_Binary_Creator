# -*- coding: utf-8 -*-
import re
from 事實種類 import 一種, 登記

def _拆(名: str) -> tuple:
    import 詞形
    頭, _, 裡 = 名.lower().replace('·', ' ').partition(' of ')
    幹 = lambda s: ' '.join([*s.split()[:-1], 詞形.幹(s.split()[-1]) or s.split()[-1]]) if s else ''
    return (幹(頭), 幹(裡))

def _差幾倍(甲: str, 乙: str):
    import 單位換算
    (a, x), (b, y) = (_拆(甲), _拆(乙))
    if x and y and (x != y):
        return None
    return 1 if a == b else 單位換算.倍(a.split()[-1], b.split()[-1])

@登記
class 配(一種):
    名, 分單複, 看同問, 重播欄 = ('配', False, True, ('誰', '動作', '用的', '用幾個', '做的', '做幾個'))

    def 哪個動作(self, 參, 角色):
        return str(參[1]).strip('"')

    def 可寫(self, 文們):
        return {'無', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 補(self, 空, f, 看):
        return ('1', f"{空['原字'].split('@')[0]}＝1") if 空['缺'] == '數' else None

    def 變成(self, f, 看):
        return [f]

    def 沒算到(self, f, 要, 看):
        if 看.角色(f).endswith('·記了'):
            return None
        問 = [看.叫(x) if x in 看.提過 else x for x in 要[3:] if isinstance(x, str)]
        return '說的是用多少做多少，這樣問還不會算' if 要[0] != '配' and any((re.search('[a-z]', str(x)) and _差幾倍(str(x), y) for x in 問 for y in (f[5], f[7]))) else None

    def 找(self, 要, 事們, 看):
        if (要[6] == 'x') == (要[8] == 'x'):
            return (None, '兩邊都沒寫，或都寫了')
        問做 = 要[8] == 'x'
        中 = []
        for f in 事們:
            if f[0] != '配' or 'x' in (f[6], f[8]):
                continue
            用, 做 = (_差幾倍(f[5], 要[5]), _差幾倍(f[7], 要[7]))
            if 用 and 做:
                中.append((f, 用, 做))
        for f in 事們 if not 中 else ():
            if f[0] == '率' and f[4] in 看.提過 and (f[5] in 看.提過) and str(f[6]).replace('/', '').isdigit():
                g = ['配', f[1], f[2], '無', '', 看.叫(f[5]), str(f[6]), 看.叫(f[4]), '1']
                用, 做 = (_差幾倍(g[5], 要[5]), _差幾倍(g[7], 要[7]))
                if 用 and 做:
                    中.append((g, 用, 做))
        他的 = [x for x in 中 if 要[3] in 看.提過 and x[0][3] == 要[3]]
        中 = 他的 or 中
        if len({(f[5], f[6], f[7], f[8]) for f, _, _ in 中}) != 1:
            return (None, '用多少做多少，' + ('好幾種配法，不知道照哪一種' if 中 else '沒說過'))
        f, 用, 做 = 中[0]
        if f[3] in 看.提過 and 要[3] in 看.提過 and (f[3] != 要[3]):
            return (None, f'{看.叫(要[3])} 是不是也照這樣，沒說')
        if 問做:
            return (f'({f[8]}) * ({做}) * ({要[6]}) / (({f[6]}) * ({用}))', '')
        return (f'({f[6]}) * ({用}) * ({要[8]}) / (({f[8]}) * ({做}))', '')

    def 入簿(self, 號, t, 參, 簿):
        return
