# -*- coding: utf-8 -*-
import itertools
import 補空格
from 事實種類 import 一種, 登記
from 讀者寫行 import 字表

@登記
class 省略(一種):
    名, 是事件 = ('省略', True)

    def 帳格(self, 參):
        return [(參[0], 參[1])]

    def 補(self, 空, f, 看):
        if 空['缺'] != '後面省了什麼':
            return None
        帳, 字 = (看.帳, 空['原字'].rpartition('@')[0])
        試們 = [(組, 補空格.找省了什麼(字, 看.句, f[5], *看.還有幾個(*組))) for 組 in itertools.product(*map(帳.可能是, f[3:5]))]
        對上 = [x for x in 試們 if [h for h, _ in x[1]] == ['剩']]
        if len(對上) != 1:
            return {空['代號']: list(dict((y for x in 試們 for y in x[1])).items())}
        組, 候 = 對上[0]
        return {空['代號']: 候, **{x: [(h, 候[0][1])] for x, h in zip(f[3:5], 組) if x in 帳.未定}}

    def 變成(self, f, 看):
        if 看.問:
            return super().變成(f, 看)
        格 = {'主': f[3], '物': f[4], '值': f[5], '外': '外', '?': 'k' + f[1][1:].replace('.', '0')}
        等於 = next((d[f[6]] for d in 字表()['省了什麼'].values() if isinstance(d, dict) and f[6] in d))
        出 = [[種, f'{f[1]}之{i}', f[2], *(格[x] for x in 格們)] for i, (種, _, *格們) in enumerate(等於, 1)]
        for g, (_, 角, *_其餘) in zip(出, 等於):
            看.抄來源(f, g, 角, '現在')
        return 出
