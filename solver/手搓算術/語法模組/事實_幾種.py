# -*- coding: utf-8 -*-
import math
import 詞形
from 事實種類 import 一種, 分不清, 登記, 題目沒說
_是哪種 = {'kind', 'type', 'sort', 'variety', 'pair', 'style'}
_選項 = {'choice', 'option'}

def _尾(字: str) -> str:
    頭, _, 裡 = str(字).lower().partition(' of ')
    if 頭.split()[-1:] and 詞形.單(頭.split()[-1]) in _選項 and (len(頭.split()) > 1):
        頭 = ' '.join(頭.split()[:-1])
    w = (裡 if 裡 and 詞形.幹(頭.split()[-1]) in _是哪種 else 頭).split()[-1]
    return 詞形.幹(w) or w

def _說過(看, 要) -> list:
    return [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[1] != 要[1]]

@登記
class 幾種(一種):
    名, 倒著補 = ('幾種', False)

    def 補(self, 空, f, 看):
        if 空['代號'] == f[5] and 空['原字'].lower().startswith('pair'):
            return ('2', '一對就是兩個')
        if 空['代號'] == f[6] or 空['代號'] == f[5]:
            return ('1', '「最…」的只有一個')
        return None

    def 可寫(self, 文們):
        return {'搭', '挑', '排', '黏', '兩端', '不配', '各一', '不限', '無'}

    def 不受影響(self, 要, 做們):
        return False

    def 沒算到(self, f, 要, 看):
        return None if 要[0] == '幾種' or self.接手(要, [], 看) else 題目沒說('說的是怎麼挑、怎麼排，問的不是有幾種')

    def 跟這問有關(self, 參, 問物, 填):
        return True

    def 接手(self, 要, 事們, 看):
        from 概念.兩兩一次 import 字
        return 要[0] in ('量', '份') and 要[4] in 看.提過 and (_尾(看.叫(要[4])) in 字()) and any((f[0] == '幾種' and 看.源們[f[1]][4] == '每兩個一次' for f in 看.帳.事實))

    def 找(self, 要, 事們, 看):
        原 = _說過(看, 要)
        別 = self._一份配什麼(原, 看)
        限 = [f for f in 別 if f[0] == '幾種' and f[3] in ('黏', '兩端', '不配')]
        挑 = [f for f in 別 if f[0] == '幾種' and f[3] == '挑']
        各一 = [f for f in 別 if f[0] == '幾種' and f[3] == '各一']
        有 = [f for f in 別 if f[0] == '量']
        from 概念.行成事實_幾種 import 字
        有 += [['量', *f[1:3], '那裡', f[5], f[6]] for f in 別 if f[0] == '做量' and 看.原形(f[4]) in 字()['排']]
        別 = [f for f in 別 if f[0] != '做量' or 看.原形(f[4]) not in 字()['排']]
        其他 = [f for f in 別 if f[0] not in ('幾種', '量', '做', '早於')]
        if 其他 or any((not str(f[5]).isdigit() for f in 有)) or len({f[3] for f in 有}) > 1 or (len(挑) + len(限) > 1):
            raise 分不清(題目沒說('除了有幾樣、怎麼挑，還說了別的事' + str([f[:6] for f in 別])))
        怎 = 要[3] if 要[0] == '幾種' else '搭'
        if 要[0] != '幾種':
            要 = ['幾種', *要[1:3], '搭', 要[4], '無', '無', 'x']
        if 怎 == '搭' and 挑:
            要, 怎 = ([*要[:3], *挑[0][3:7], 要[7]], '挑')
        if 怎 == '搭' and len(有) == 1 and (not 限) and (_尾(看.叫(要[4]) if 要[4] in 看.提過 else 要[4]) == 'pair'):
            return (str(math.comb(int(有[0][5]), 2)), '')
        if 怎 == '搭':
            return (str(self._搭(要, 有, 限, 看, 各一, len(別) < len(原))), '')
        全 = 要[6]
        if 怎 == '挑':
            if 限 or len(有) > (全 == '無') or (全 == '無' and (not 有)):
                raise 分不清(題目沒說('從幾個裡面挑，沒說'))
            n, k = (int(全 if 全 != '無' else 有[0][5]), int(要[5]))
            if 全 == '無' and (not self._同一種(要[4], 有[0][4], 看)):
                raise 分不清(題目沒說('挑的是不是那些，沒說'))
            看.記下('挑出來的誰先誰後不管', '題目沒說要分先後')
            return (str(math.comb(n, k)), '')
        if len(有) > 1 or (not 有 and 要[5] == '無'):
            raise 分不清(題目沒說('有幾個在排，沒說'))
        位 = int(有[0][5]) if 有 else int(要[5])
        人 = int(要[5]) if 要[5] != '無' else 位
        if 人 > 位:
            raise 分不清(題目沒說('位子不夠'))
        if not 限:
            return (str(math.perm(位, 人)), '')
        式, k = (限[0][3], int(限[0][5]))
        if 人 != 位 or k > 人 or 式 == '不配' or (式 == '兩端' and k != 2):
            raise 分不清('這種限制還不會算')
        return (str(math.factorial(k) * math.factorial(人 - k + 1) if 式 == '黏' else 2 * math.factorial(人 - 2)), '')

    @staticmethod
    def _一份配什麼(別: list, 看) -> list:
        樣 = {_尾(看.叫(f[4])): f[3] for f in 別 if f[0] == '量' and f[4] in 看.提過 and str(f[5]).isdigit() and (int(f[5]) > 1)}
        配 = [f for f in 別 if f[0] in ('裝載', '率', '量') and f[3] in 看.提過 and (f[3] not in 樣.values()) and (str(f[6 if f[0] == '率' else 5]) == '1')]
        份們, 挑的 = ({f[3] for f in 配}, {_尾(看.叫(o)) for f in 配 for o in [f[5 if f[0] == '率' else 4]] if o in 看.提過})
        if len(份們) != 1 or 挑的 != {*樣} or len(樣) < 2 or any((f not in 配 and 份們 & {*map(str, f[3:])} and (f[0] != '做') for f in 別)):
            return 別
        return [f for f in 別 if f not in 配 and (not 份們 & {*map(str, f[3:])})]

    @staticmethod
    def _同一種(甲, 乙, 看) -> bool:
        叫 = lambda o: 看.叫(o) if o in 看.提過 else o
        return 甲 == 乙 or _尾(叫(甲)) == _尾(叫(乙)) or (甲 in 看.提過 and 乙 in 看.提過 and (看.算是(甲, 乙) or 看.算是(乙, 甲)))

    @staticmethod
    def _搭(要, 有, 限, 看, 各一=(), 各挑一個=False) -> int:
        from 概念.行成事實_幾種 import 字
        叫 = [_尾(看.叫(f[4])) if f[4] in 看.提過 else _尾(f[4]) for f in 有]
        各 = [_尾(字) for 格, _, 字 in 看.文們(要) if 格 == '依' and 字.lower() not in ('one', '1', 'a')]
        if not 各 and 各一:
            各 = [_尾(字) for 格, _, 字 in 看.文們(各一[0]) if 格 == '依' and 字.lower() not in ('one', '1', 'a')]
        if not 有 or (len(有) == 1 and (not 各) and ((_尾(看.叫(要[4])) if 要[4] in 看.提過 else 要[4]) not in 字()['搭成的'])):
            raise 分不清('前面沒說有哪幾樣')
        if 各挑一個 or (not 各 and any((格 == '依' for 格, _, _字 in 看.文們(要)))):
            各 = 叫
        名 = next((字 for 格, _, 字 in 看.文們(要) if 格 == '物'), 看.叫(要[4]) if 要[4] in 看.提過 else str(要[4])).lower().split()
        if len(有) < 2 or len({*叫}) != len(叫) or (各 and sorted(各) != sorted(叫)) or (_尾(名[-1]) in 叫):
            raise 分不清(題目沒說('各從哪幾樣裡面挑一個，對不上'))
        連 = [_尾(x) for w in 名 if w.count('-') == len(有) - 1 for x in w.split('-')]
        if not 各 and 連:
            們 = [{詞形.幹(w) or w for w in 看.叫(f[4]).lower().split()} if f[4] in 看.提過 else set() for f in 有]
            if any((sum((x in 個 for 個 in 們)) != 1 for x in 連)):
                raise 分不清(題目沒說('各從哪幾樣裡面挑一個，對不上'))
        elif not 各 and _尾(名[-1]) == 'outfit':
            import 文法部件
            if not all(('穿戴' in 文法部件.型別(w) for w in 叫)):
                raise 分不清(題目沒說('不是每一樣都穿得上'))
        elif not 各 and len(有) > 2:
            raise 分不清(題目沒說('各從哪幾樣裡面挑一個，沒說'))
        幾 = [int(f[5]) for f in 有]
        少 = 0
        if 限:
            名們 = [字 for 格, _, 字 in 看.文們(限[0]) if 格 in ('物', '依')]
            位們 = [next((i for i, f in enumerate(有) if {_尾(n)} & {詞形.幹(w) or w for w in 看.叫(f[4]).lower().split()}), None) for n in 名們]
            if 限[0][3] != '不配' or 限[0][5] == '無' or 限[0][6] == '無' or (len(幾) != 2) or (sorted((x for x in 位們 if x is not None)) != [0, 1]):
                raise 分不清(題目沒說('哪一樣不能跟哪一樣一起，對不上'))
            甲, 乙 = (int(限[0][5]), int(限[0][6]))
            if 甲 > 幾[位們[0]] or 乙 > 幾[位們[1]]:
                raise 分不清(題目沒說('不能一起的比有的還多'))
            少 = 甲 * 乙
        return math.prod(幾) - 少
