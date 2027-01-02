# -*- coding: utf-8 -*-
import re
from fractions import Fraction
from functools import lru_cache
import 事實_容量
import 事實_比較
import 螺旋語 as 語
import 詞形
from 基本 import 查
from 事實種類 import 一種, 分不清, 平分剩的, 拿, 攤, 登記, 題目沒說, 性質
from 讀者寫行 import 字表

def _裝不下(處, f, 看) -> bool:
    數 = lambda x: Fraction(str(x)) if re.fullmatch('\\d+(?:/\\d+)?', str(x)) else None
    return 數(f[5]) is not None and any((g[0] == '率' and 性質(g).get('上限') is not None and (看.帳.填.get(g[3], g[3]) == 處) and (看.帳.填.get(g[5], g[5]) == 看.帳.填.get(f[4], f[4])) and (數(g[6]) is not None) and (數(g[6]) < 數(f[5])) for g in 看.帳.事實))

def _留下以外的(f, 看) -> list:
    帳 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    我 = 看.換(f, 看.帳.填)
    人, 物, 留 = 我[3:6]
    前 = [g for g in 帳[:next((i for i, g in enumerate(帳) if g[1] == f[1]))] if 物 in g]
    if not str(留).isdigit() or not 前 or any((g[0] != '移轉' for g in 前)) or any((g[0] in ('移轉', '取分', '裝載', '份') and g[3] == 人 for g in 帳 if g[1] != f[1] and 'x' not in g)):
        return []
    式 = [str(g[6]) for g in 前 if g[4] == 人]
    if not 式 or not all((x.isdigit() for x in 式)) or sum(map(int, 式)) <= int(留):
        return []
    新 = ['移轉', f[1] + '外', f[2], 人, '外', 物, str(sum(map(int, 式)) - int(留))]
    看.抄來源(f, 新, '留著以外')
    return 新

@登記
class 量(一種):
    名, 說有多少, 重播欄 = ('量', True, ('主體', '物品', '值'))

    def 沒算到(self, f, 要, 看):
        if 看.角色(f) == '最多花' and 要[0] == '移轉' and (要[3] == '外') and any((g[0] == '率' and g[5] in 看.提過 and (看.提過[g[5]].類 == '錢') and (g[4] != 要[5]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
            return '還有別種也要花錢，各買幾個沒說'
        if 要[0] == '量' and f[4] in 看.提過 and (not {*看.叫(f[4]).lower().split()} & 查.用處的字('裡面沒東西')) and any((r[0] == '率' and r[5] == 要[4] and (r[4] in 看.提過) and (r[4] != f[4]) and 看.叫(f[4]).lower().endswith(' ' + 看.叫(r[4]).lower()) and any((g[0] == '量' and g[3:5] == [f[3], r[4]] for g in 事們)) for 事們 in [[看.換(g, 看.帳.填) for g in 看.帳.事實]] for r in 事們)):
            return f'{看.叫(f[4])} 也有，沒算進去'
        return super().沒算到(f, 要, 看)

    def 帳格(self, 參):
        return [(參[0], 參[1])]

    def 補(self, 空, f, 看):
        if 空['缺'] != '人' or 空['原字']:
            return None
        帳 = 看.帳
        填 = 帳.填
        if 看.角色(f) == '剩下' and f[5] != 'x' and str(f[4]).startswith('空') and (f[4] not in 填):
            少 = [看.換(g, 填) for g in 看.帳.事實 if g[0] == '移轉' and g[1] != f[1]]
            if 少 and 少[-1][3] == '外' and (len({g[5] for g in 少}) == 1) and (少[-1][5] in 看.帳.提過):
                有的 = sorted({填.get(g[3], g[3]) for g in 看.帳.事實 if g[0] == '量' and g[1] != f[1] and (填.get(g[4], g[4]) == 少[-1][5])} - {少[-1][4]})
                if len(有的) == 1:
                    return {空['代號']: [(有的[0], '剩下的在被拿走的那裡')], f[4]: [(少[-1][5], '剛剛被拿走的那一種')]}
            少 = {(g[3], g[5]) for g in 少 if g[1].split('.')[0] == 少[-1][1].split('.')[0]}
            if len(少) == 1 and (那 := 少.pop())[0] not in ('外', '那裡') and (那[1] in 看.帳.提過):
                return {空['代號']: [(那[0], '剛剛少掉的那一堆')], f[4]: [(那[1], '剛剛少掉的那一堆')]}
        if f[5] == 'x' and str(f[4]).startswith('空') and (f[4] not in 填):
            對 = {(填.get(p, p), 填.get(o, o)) for g in 帳.事實 if g[1] != f[1] for p, o in 看.帳格(g) if (填.get(p, p) in 帳.提過 or 填.get(p, p) == '那裡') and 填.get(o, o) in 帳.提過}
            if len(對) == 1:
                主, 物 = next(iter(對))
                return {空['代號']: [(主, '整題只有這一組主體與物品')], f[4]: [(物, '整題只有這一組主體與物品')]}
            return None
        if 看.角色(f) == '定價':
            return ('那裡', '說的是定價')
        有的人 = {填.get(p, p): g[1] for g in 看.帳.事實 if g[1] != f[1] and (not __import__('事實_份').只是動手的(g, 看)) for p, o in [*看.帳格(g), *事實_容量.當作有(g, 看)] if 填.get(o, o) == 填.get(f[4], f[4]) and 填.get(p, p) in 看.帳.提過}
        if f[5] == 'x' and 看.角色(f) == '剩下' and (吃的 := self._出過(f, 看)) and (主 := self._被吃掉的那堆(f, 看, 吃的)):
            return (主, '吃的人自己沒有，剩的是說過有的那個人的')
        if f[5] == 'x' and len((一起 := [p for p in self._出過(f, 看) if '+' in p])) == 1:
            return (一起[0], '他們一起拿出去的，剩的是他們一共')
        有的人 = {p: 事 for p, 事 in 有的人.items() if not _裝不下(p, f, 看)}
        出過 = self._出過(f, 看) & {*有的人}
        if f[5] == 'x' and (那處 := self._只是那裡的人(有的人, f, 看)):
            return (那處, '做事的是那裡的人，說的都是那裡的')
        if f[5] == 'x' and 看.說的時候(f) == '現在' and (len((全 := self._自己有(f, 看, 出過))) > 1) and 全 & 出過 and (not self._加不得(f, 看)):
            return ('+'.join(sorted(全)), '沒說是誰的，算全部')
        if f[5] == 'x' and 出過 and self._別人自己也有(f, 看, 出過):
            出過 = set()
        if f[5] == 'x' and 出過 and (not self._自己有(f, 看, set()) & 出過) and (堆 := self._那一堆(f, 看)):
            return (堆, '拿的人自己沒有，剩的是這一堆')
        if f[5] == 'x' and 出過 and (看.角色(f) == '剩下') and (not self._自己有(f, 看, set()) & 出過) and (主們 := [g[3] for g in (看.換(x, 填) for x in 看.帳.事實 if x[1] != f[1]) if g[0] == '量' and g[4] == 填.get(f[4], f[4]) and ('x' not in g)]) and (len({*主們}) == 1) and (主們[0] in 看.帳.提過) and any((g[0] == '取分' and 看.角色(g).endswith('·那堆') for g in 看.帳.事實)):
            return (主們[0], '動手的人自己沒有，剩的是說過有幾個的那個人的')
        候 = [(p, f'{事} 有那樣東西') for p, 事 in 有的人.items() if not 出過 or p in 出過]
        候 = __import__('整理_介紹').剩在原來那裡(候, f, 看.角色(f), 帳)
        if not 候 and f[5] == 'x':
            近 = {填.get(p, p): g[1] for g in 看.帳.事實 if g[1] != f[1] for p, o in 看.帳格(g) if 填.get(f[4], f[4]) in 帳.提過 and 填.get(o, o) in 看.帳.提過 and (填.get(p, p) in 看.帳.提過) and (看.同類(填.get(f[4], f[4]), [填.get(o, o)]) or __import__('是誰的').算在裡面(填.get(o, o), 填.get(f[4], f[4]), 看.帳.提過))}
            近 = 近 or {填.get(p, p): g[1] for g in 看.帳.事實 if g[1] != f[1] for p, o in 看.帳格(g) if 填.get(o, o) in 看.帳.提過 and 填.get(p, p) in 看.帳.提過 and (f[4] in 看.帳.提過) and (看.叫(f[4]).lower() in 看.叫(填.get(o, o)).lower().partition(' of ')[::2])}
            if len(近) == 1:
                return (next(iter(近)), f'{next(iter(近.values()))} 只有這裡有那種東西')
        if not 候:
            return ('那裡', '沒說在哪，記在那裡')
        只說比 = len(有的人) == 1 and {g[0] for g in 看.帳.事實 if g[1] != f[1] and any((填.get(o, o) == 填.get(f[4], f[4]) for _, o in 看.帳格(g)))} <= {'比物', '加總'}
        if 看.說的時候(f) != '現在' and f[5] != 'x' and ('那裡' not in 有的人) and (not 只說比):
            候.append(('那裡', '沒說在哪'))
        return {空['代號']: 候}

    def 入簿(self, 號, t, 參, 簿):
        主, 物, 值, *餘 = 參
        值 = 事實_比較.算(簿, *值[1:], 物, t) if isinstance(值, list) else 簿.值(值)
        if 簿.要數(號) or 號 in 簿.等:
            簿.記數(號, 值)
        簿.寫(self.名, 號, t, 主, 物, 值, *map(簿.值, 餘))

    def _被吃掉的那堆(self, f, 看, 出過: set) -> str:
        import 文法部件
        import 是誰的
        填, 物 = (看.帳.填, 看.帳.填.get(f[4], f[4]))
        事們 = [看.換(g, 填) for g in 看.帳.事實 if g[1] != f[1]]
        有過 = {g[3] for g in 事們 if g[0] == '量' and g[4] == 物} | {g[4] for g in 事們 if g[0] == '移轉' and g[5] == 物} - {'外'}
        拿的 = [g for g in 事們 if g[0] == '移轉' and g[5] == 物 and (g[3] in 出過)]
        if any((是誰的.另外拿過(g[3], 事們, '', 物) for g in 拿的)) or (len(有過) == 1 and any((not 是誰的.先有才吃([*有過][0], g, 事們) for g in 拿的))):
            return ''
        if len(有過) != 1 or 有過 & 出過 or (not 拿的) or any((g[4] != '外' or not 文法部件.弄掉東西(看.動詞(g)) for g in 拿的)):
            return ''
        return 有過.pop() if 有過 <= {*看.帳.提過} else ''

    @staticmethod
    def _只是那裡的人(有的人: dict, f, 看) -> str:
        import 是誰的
        填, 提過 = (看.帳.填, 看.帳.提過)
        處們 = {填.get(g[3], g[3]) for g in 看.帳.事實 if g[0] == '量' and g[1] != f[1] and (填.get(g[4], g[4]) == 填.get(f[4], f[4]))}
        處, = 處們 if len(處們) == 1 else ('',)
        別人 = {*有的人} - {處}
        if 處 not in 提過 or 提過[處].類 == '人' or (not 別人) or (not 別人 <= 是誰的._那裡的(提過, 處)):
            return ''
        事們 = [看.換(g, 填) for g in 看.帳.事實 if g[1] != f[1]]
        動的 = [g for g in 事們 if g[0] == '移轉' and g[5] == 填.get(f[4], f[4]) and 別人 & {*g[3:5]}]
        return 處 if all((處 in 是誰的._歸那裡(g, 事們, 看, {處})[3:5] for g in 動的)) else ''

    @staticmethod
    def _那一堆(f, 看) -> str:
        填, 提過 = (看.帳.填, 看.帳.提過)
        處們 = {填.get(g[3], g[3]) for g in 看.帳.事實 if g[0] == '量' and g[1] != f[1] and (填.get(g[4], g[4]) == 填.get(f[4], f[4]))}
        叫 = lambda w: ' '.join((詞形.單(x) or x for x in w.strip('"').lower().split()))
        處們 = 處們 or {填.get(g[3], g[3]) for g in 看.帳.事實 if g[0] == '份' and 'x' not in g and (f[4] in 提過) and (叫(str(g[5])) == 叫(看.叫(f[4])))}
        處, = 處們 if len(處們) == 1 else ('',)
        return 處 if 處 == '那裡' or (處 in 提過 and 提過[處].類 in ('容器', '物品', '地方')) else ''

    @staticmethod
    def _加不得(f, 看) -> bool:
        填 = 看.帳.填
        if any((g[0] == '量' and g[1] != f[1] and (g[1] in 看.源們) and (看.說的時候(g) == '現在') for g in 看.帳.事實)):
            return True
        return any((g[0] == '移轉' and 填.get(g[5], g[5]) == 填.get(f[4], f[4]) and ('外' not in g[3:5]) for g in 看.帳.事實))

    @staticmethod
    def _自己有(f, 看, 出過) -> set:
        填, 自己有 = (看.帳.填, set())
        for g in 看.帳.事實:
            if g[1] == f[1] or g[0] not in ('移轉', '量') or (g[0] == '量' and (g[1] not in 看.源們 or not any((格 == '主' for 格, _, _ in 看.文們(g))))):
                continue
            人, 物 = (g[4], g[5]) if g[0] == '移轉' else (g[3], g[4])
            if 填.get(物, 物) == 填.get(f[4], f[4]) and 填.get(人, 人) in 看.帳.提過 and (not (g[0] == '移轉' and 填.get(g[3], g[3]) in 出過)):
                自己有.add(填.get(人, 人))
        return 自己有

    def _別人自己也有(self, f, 看, 出過) -> bool:
        自己有 = self._自己有(f, 看, 出過)
        return bool(自己有 & 出過 and 自己有 - 出過)

    @staticmethod
    def _出過(f, 看) -> set:
        填 = 看.帳.填
        return {x for g in 看.帳.事實 for p, o in 拿(g[0]).少掉(g[3:]) if 填.get(o, o) == 填.get(f[4], f[4]) for x in 看.帳.可能是(p)}

    def 挑(self, 空, f, 候, 看):
        if 空['缺'] == '東西' and f[3] == 空['代號'] and (f[4] in 看.帳.提過):
            候 = [x for x in 候 if x[0] != f[4] and (not (' of ' in 看.叫(f[4]) and 看.叫(f[4]).lower().endswith(' ' + 看.叫(x[0]).lower())))] or 候
        if 空['缺'] == '東西' and f[4] == 空['代號'] and (not 空['原字']):
            句 = f[1].split('.')[0]
            同句 = {看.帳.填.get(g[4], g[4]) for g in 看.帳.事實 if g[0] == '量' and g[1] != f[1] and (g[1].split('.')[0] == 句)}
            if len(同句) == 1 and (同 := [x for x in 候 if x[0] in 同句]):
                return 同
            在 = {*看.帳.可能是(f[3])}
            裝 = list(dict.fromkeys(((o, f'{g[1]} 說它裝的那種') for g in 看.帳.事實 if g[0] == '率' and 性質(g).get('上限') is not None and 在 & {*看.帳.可能是(g[3])} for o in 看.帳.可能是(g[5]) if o in 看.帳.提過)))
            return 裝 if len(裝) == 1 else [x for x in 候 if x[0] not in 在]
        if 空['缺'] == '人' and f[5] == 'x' and (空['原字'].split('@')[0].lower() == 'they') and (len((一起 := [p for p in self._出過(f, 看) if '+' in p])) == 1):
            return [(一起[0], '一起拿出去的那幾個')]
        if 空['缺'] != '人' or not {*re.findall('[a-z]+', 看.句.lower())} & {*字表()['問法的字']['剩下']}:
            return 候
        if f[5] == 'x' and (not 空['原字']) and self._別人自己也有(f, 看, self._出過(f, 看)):
            return 候
        return [x for x in 候 if x[0] in self._出過(f, 看)] or 候

    def 變成(self, f, 看):
        if (共 := __import__('事實_一共').改成一共(f, 看)):
            return 共
        if not 看.問 and 看.角色(f) == '留著' and any((g[0] == '裝載' and (留 := 其餘以外的(看.換(g, 看.帳.填), 看)) and (留[1] == f[1]) for g in 看.帳.事實)):
            return []
        import 事實_移轉
        if not 看.問 and 看.說的時候(f) == '現在' and (要 := 事實_移轉.問的(看)) and (要[0] == '移轉') and any((g[1] == f[1] and g[2] == f[2] for g in 看.帳.事實)) and 拿('移轉').前後都說了(要, 看.帳):
            t = f't{int(f[2][1:]) + 1}'
            出 = [[*f[:2], t, *f[3:]], ['移轉', f[1] + '差', t, *要[3:6], '未差']]
            看.抄來源(f, 出[1], 看.動詞(要))
            return 出
        if not 看.問 and 看.角色(f) == '留著' and (len((給 := [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '移轉' and [g[3], g[5]] == 看.換(f, 看.帳.填)[3:5] and (str(g[6])[:1] == 'k') and (int(g[2][1:]) > int(f[2][1:]))])) == 1):
            return [[*f[:2], 給[0][2], *f[3:]]]
        if not 看.問 and 看.角色(f) == '留著' and (走 := _留下以外的(f, 看)):
            return [走]
        if not 看.問 and (那裡 := 問的那裡(f, 看)) is not None:
            return 那裡
        if not 看.問 and (各 := 各處各有(f, 看)):
            return 各[f[1]]
        if not 看.問 and 被後來的蓋掉(f, 看):
            return []
        if not 看.問 and 看.角色(f) == '留著' and ((後 := 給完的時候(f, 看)) != f[2]):
            return [[*f[:2], 後, *f[3:]]]
        if not 看.問:
            if (那天 := 哪天的(f, 看)):
                出 = [*f[:4], 另記(f[4], 看, 那天), *f[5:]]
                看.抄來源(f, 出, 看.角色(f))
                return [出]
            if 裡面的幾個(f, 看):
                return []
            if 散的(f, 看):
                出 = [*f[:4], 另記(f[4], 看, '散'), *f[5:]]
                看.抄來源(f, 出, 看.角色(f))
                return [出]
            if 又一種盒(f, 看):
                出 = [*f[:4], 另記(f[4], 看, '又'), *f[5:]]
                看.抄來源(f, 出, 看.角色(f))
                return [出]
            if (每 := 一盒一盒說的(f, 看)):
                return 拿('率').變成(每, 看)
            from 概念 import 交棒
            if (那人 := 拿('率').每人都有的那個人(f, 看)):
                return 那人
            if (開 := 交棒.展開(f, 看)) is not None:
                return 開
        人們 = f[3].split('+')
        各 = len(人們) > 1 and any((格 == '依' and 字.lower() == 'each' for 格, _, 字 in 看.文們(f)))
        if 看.問 and len(人們) == 1 and 故事一開頭(f, 看):
            raise 分不清('問一開始：故事第一件事就是拿進來，問的是那件事以前還是以後，還不會看')
        if len(人們) == 1 or (各 and 看.問):
            self._先後說清楚了嗎(f, 看)
            return super().變成(f, 看)
        if 各:
            出 = [[f[0], f'{f[1]}.{i}', f[2], p, *f[4:]] for i, p in enumerate(人們, 1)]
            for g in 出:
                看.抄來源(f, g, 看.角色(f))
            return 出
        return [['加總', f[1], f[2], f[5], ['部', *(f'{p}.{f[4]}@{f[2]}' for p in 人們)]]]

    def _先後說清楚了嗎(self, f, 看):
        if 看.問 or 看.說的時候(f) or 看.角色(f) == '留著' or any((g[0] == '早於' and f[1] in g[3:] for g in 看.帳.事實)):
            return
        if 看.角色(f) in ('也許滿', '當作滿的') and any((g[0] == '做量' and 'x' in map(str, g) and (看.原形(g[4]) == 'fill') for g in 看.帳.事實)):
            return
        填, 單 = (看.帳.填, 看.叫(f[4]).lower().split(' of ')[0].rstrip('s'))
        主 = 看.換(f[3], 填)
        前 = [g for g in 看.出 if any((看.換(p, 填) == 主 and (o == f[4] or (單 != 看.叫(f[4]).lower().rstrip('s') and 看.叫(o).lower().rstrip('s') == 單)) for p, o in 看.帳格(g)))]
        if 前 and (not any((拿(g[0]).說有多少 for g in 前))):
            raise 分不清(f'先講了有進有出，才說 {看.叫(f[3])} 有 {f[5]} 個 {看.叫(f[4])}：是之前還是之後，沒說')

    def 整理(self, 事們, 要, 看):
        import 事實_份
        換了, 新要 = 事實_份.全部和其中一半(事們, 要, 看)
        if 新要[0] == '份':
            return 拿('份').整理(換了, 新要, 看)
        import 幾種加起來
        import 弄完的樣子
        from 概念 import 一堆裡的
        import 事實_份
        import 換成元
        事們 = _同一句說了兩堆(事們)
        事們 = __import__('事實_隔').排著的也有幾個(事們, 要, 看)
        事們 = 事實_份.那一份另外用(事們, 要, 看)
        要 = 一堆裡的.問那一堆(事們, 要, 看)
        事們, 要 = 幾種加起來.整理(事們, 要, 看)
        事們, 要 = 弄完的樣子.整理(事們, 要, 看)
        return (平分剩的(事們, 要, 看) or 換成元.換(事們, 要, 看), _就是那種堆(事們, 要, 看))

    def 找(self, 要, 事們, 看):
        if 看.角色(要) == '一起做' and (出 := __import__('事實_一起做').算(要, 事們, 看)):
            return 出
        if 看.角色(要).endswith('變動前') and len((動過 := {g[1] for g in 看.搬的們() if (要[3], 要[4]) in 看.帳格(g)})) > 1:
            return (None, f'動過 {len(動過)} 次，不知道問的是哪一次之前')
        if not _有一筆是後來的(要, 看) and (天們 := 各天各有(要[3], 要[4], 看)):
            問天 = 看.哪天(要)
            中 = [d for d in 天們 if 問天 and 問天 <= {*d.split('、')}]
            if not 問天 and '合計' in 看.問法 and (看.提過[要[4]].類 == '人'):
                中 = 天們
            elif len(中) != 1:
                return (None, 題目沒說(f'{看.叫(要[3])} 有 {看.叫(要[4])} 說了 {len(天們)} 天，不知道問的是哪一天'))
            return 看.加起來([(要[3], 另記(要[4], 看, d)) for d in 中])
        if (問天 := 看.哪天(要)) and (合 := [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and str(g[5]) != 'x' and ((要[3], 要[4]) in 看.帳格(g)) and 看.只知道一共(問天, 看.哪天(g))]):
            return (None, 題目沒說(f"{合[0][5]} 是那幾天一共，{'、'.join(sorted(問天))} 幾個沒說"))
        return 看.加起來([*self.帳格(要[3:]), *((處, 要[4]) for 處 in _他的盒子裡也有(要, 看))])

def _同一句說了兩堆(事們: list) -> list:
    出, 堆 = ([], {})
    for g in 事們:
        鑰 = (g[1].split('.')[0], g[2], g[3], g[4]) if g[0] == '量' and len(g) == 6 and re.fullmatch('\\d+', str(g[5])) and re.fullmatch('S\\d+\\.\\d+', g[1]) else None
        if 鑰 in 堆 and 鑰:
            舊 = 堆[鑰]
            出[舊] = [*出[舊][:5], str(int(出[舊][5]) + int(g[5]))]
            continue
        if 鑰:
            堆[鑰] = len(出)
        出.append(g)
    return 出

def _他的盒子裡也有(要, 看) -> list:
    import 文法部件
    import 是誰的
    人, 物 = (要[3], 要[4])
    if 人 not in 看.提過 or 物 not in 看.提過 or 看.哪天(要):
        return []
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    算 = lambda o: o == 物 or (o in 看.提過 and 是誰的.算在裡面(o, 物, 看.提過))
    有 = [g for g in 表 if g[0] == '量' and 算(g[4]) and (g[5] != 'x')]
    是人 = 看.提過[人].類 == '人'
    if '合計' not in 看.問法 and (是人 or 物 in {g[4] for g in 有} or len({g[4] for g in 有}) < 2):
        return []
    歸 = {d['代號'] for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '誰的' and d['值'].lower() == (看.叫(人).lower() if 是人 else '代詞 its')}
    if not 是人 and {g[3] for g in 有} - 歸 != {人}:
        return []
    收著 = lambda h: not 是人 or 看.提過[h].類 == '容器' or (看.提過[h].類 in ('物品', '家具') and (not {'地方', '地點', '建築', '組織', '人', '一群人', '動物'} & {*文法部件.型別(看.叫(h).split()[-1].lower())}))
    if any((g[0] == '比較' and g[3] in 歸 and (g[4] == 人) and (g[5] == 物) and 收著(g[3]) for g in 表)):
        raise 分不清(題目沒說(f'{看.叫(人)} 的盒子裡是又有幾個，還是比他多幾個'))
    自己 = [g[4] for g in 有 if g[3] == 人]
    if not 自己 or (len(自己) > 1 and (物 in 自己 or len({*自己}) != len(自己))) or any((g[0] not in ('量', '目標') and any(map(算, g[3:])) for g in 表 if all((isinstance(x, str) for x in g[3:])))):
        return []
    return list(dict.fromkeys((g[3] for g in 有 if g[3] in 歸 and g[3] in 看.提過 and 收著(g[3]))))

def _就是那種堆(事們, 要, 看) -> list:
    if 要[0] != '量' or 要[4] not in 看.提過 or any((要[4] in map(str, g) for g in 事們)):
        return 要
    import 詞形
    幹 = lambda o: 詞形.幹(看.叫(o).lower()) if o in 看.提過 else ''
    堆, _, 裡 = 看.叫(要[4]).lower().partition(' of ')
    們 = {(g[4], g[5]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if 裡 and g[0] == '率' and (幹(g[4]) == 詞形.幹(堆))}
    return [*要[:4], next(iter(們))[0], *要[5:]] if len(們) == 1 and 幹(next(iter(們))[1]) == 詞形.幹(裡) else 要

def _在哪(f, 看) -> set:
    名們 = {x.字.lower().split()[-1] for x in 看.提過.values() if x.號 not in f[3:5]}
    return {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依' and 字.lower() in 名們}

def 故事一開頭(f: list, 看) -> str:
    import 是誰的
    if f[2] != 't0' or f[-1] != 'x' or '第一次' not in 看.問法:
        return ''
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in map(str, g)]
    物們 = {f[4], *是誰的.裝它的(表, [f[4]])}
    動 = sorted((g for g in 表 if g[0] in ('移轉', '取分')), key=lambda g: int(g[2][1:]))
    if len(動) < 2 or any((g[0] in ('量', '裝載') and g[4] in 物們 for g in 表)) or any((g[0] == '做量' for g in 表)):
        return ''
    頭 = 動[0]
    return 頭[2] if 頭[0] == '移轉' and 頭[5] in 物們 and (頭[4] == 看.帳.填.get(f[3], f[3])) and (頭[1].split('.')[0] == 'S0') and (動[1][2] != 頭[2]) else ''

def 問的那裡(f, 看) -> 'list | None':
    import 事實_移轉
    from 基本.共用 import 表 as 登記表
    要 = 事實_移轉.問的(看)
    if f[0] != '量' or not 要 or 要[0] != '量' or (要[1] == f[1]) or (f[4] != 要[4]) or (f[3] not in 看.提過):
        return None
    旁 = {*登記表()['在的介詞']} - {*登記表()['裝得下的介詞']}
    哪 = lambda g: _在哪(g, 看) | ({看.叫(g[3]).lower().split()[-1]} if g[3] in 看.提過 and 看.提過[g[3]].類 != '人' else set())
    字 = lambda g: {w.lower() for 格, _, w in 看.文們(g) if 格 == '依'} & 旁
    if not 哪(f) & 哪(要) or (要[3] == '那裡' and (not _在哪(要, 看))):
        return None
    if 看.只知道一共(哪(要), 看.並著的(哪(f), f)):
        return []
    if 字(f) != 字(要):
        return []
    if 看.提過[f[3]].類 != '人' or 要[3] not in 看.提過 or 看.提過[要[3]].類 == '人' or any((拿(g[0]).是事件 and f[3] in map(str, 攤(g)) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
        return None
    return [[*f[:3], 要[3], *f[4:]]]

def 各處各有(f, 看) -> dict:
    import 事實_移轉
    if f[0] != '量' or len(f) != 6 or f[3] not in 看.提過 or (看.提過[f[3]].類 != '人'):
        return {}
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    們 = [g for g in 表 if g[0] == '量' and g[2:5] == f[2:5] and ('x' not in g)]
    處 = [_在哪(g, 看) for g in 們]
    if len(們) < 2 or not all((len(x) == 1 for x in 處)) or len(set().union(*處)) != len(們) or (not all((len(g) == 6 and str(g[5]).isdigit() for g in 們))):
        return {}
    那些 = {x.號 for x in 看.提過.values() if x.字.lower().split()[-1] in set().union(*處)}
    if any((拿(g[0]).是事件 and 那些 & {str(x) for x in g[3:5]} for g in 表)):
        return {}
    要 = 事實_移轉.問的(看)
    問處 = _在哪(要, 看) if 要 else set()
    if 問處:
        if any((拿(g[0]).是事件 and (f[3], f[4]) in 看.帳格(g) for g in 表)):
            raise 分不清(f'動的是哪裡的 {看.叫(f[4])}，沒說')
        return {g[1]: [g] if x == 問處 else [] for g, x in zip(們, 處)} if 問處 in 處 else {}
    return {g[1]: [[*g[:5], str(sum((int(y[5]) for y in 們)))]] if i == 0 else [] for i, g in enumerate(們)}

def 各天各有(人, 物, 看) -> list:
    if 物 not in 看.帳.提過:
        return []
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if not {'x', '-x'} & {str(x) for x in g}]
    天們 = ['、'.join(sorted(看.哪天(g))) for g in 表 if g[0] == '量' and (人, 物) in 看.帳格(g)] + [__import__('事實_比較').記在哪天(g, 看) for g in 表 if g[0] == '比較' and g[3] == 人 and (g[5] == 物) and 性質(g).get('哪天')]
    if len({*天們}) < 2 or len({*天們}) != len(天們) or '' in 天們 or any((拿(g[0]).是事件 and (人, 物) in 看.帳格(g) for g in 表)):
        return []
    return 天們

def _有一筆是後來的(f, 看) -> bool:
    import 事實_移轉
    要 = 事實_移轉.問的(看)
    if 要 and 要[0] == '量' and (f[4] in 看.提過) and (看.提過[f[4]].類 == '人') and (看.說的時候(要) != '現在'):
        return False
    數 = lambda x: re.fullmatch('\\d+(?:\\.\\d+)?', str(x))
    return bool(要) and '合計' not in 看.問法 and (要[0] in ('量', '移轉')) and (not 看.哪天(要)) and any((g[0] == '量' and len(g) == 6 and 數(g[5]) and (看.換(g, 看.帳.填)[3:5] == f[3:5]) and (看.說的時候(g) == '現在') for g in 看.帳.事實))

def 被後來的蓋掉(f, 看) -> bool:
    import 事實_移轉
    import 是誰的
    要 = 事實_移轉.問的(看)
    全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    if bool(要) and 要[0] == '量' and (len(f) == 6) and (看.角色(f) != '留著') and (not {'一開始', '起初'} & {看.說的時候(f), 看.說的時候(要)}) and (not any((g[0] == '移轉' for g in 全))) and any((g[0] == '量' and 看.角色(g) == '留著' and (g[3:5] == f[3:5]) and 是誰的.講在前面(f, g, 看) for g in 全)):
        return True
    return bool(要) and 要[0] == '量' and (len(f) == 6) and (看.說的時候(f) != '現在') and _有一筆是後來的(f, 看) and any((g[0] == '量' and g[1] != f[1] and (看.說的時候(g) == '現在') and (看.換(g, 看.帳.填)[2:5] == f[2:5]) for g in 看.帳.事實))

def 哪天的(f, 看) -> str:
    if f[0] == '量' and _有一筆是後來的(f, 看):
        return ''
    return '、'.join(sorted(看.哪天(f))) if f[0] == '量' and len(f) == 6 and 各天各有(f[3], f[4], 看) else ''

def 其餘以外的(f: list, 看):
    import 是誰的
    from 事實_移轉 import _同物, _是其餘
    物 = 5 if f[0] in ('移轉', '取分') else 4
    if not any((格 in ('物', '依') and _是其餘(字) for 格, _, 字 in 看.文們(f))):
        return None
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '量' and g[1] in 看.源們 and (看.源們[g[1]][4] == '留著') and 是誰的.講在前面(g, f, 看)]
    們 = [g for g in 們 if g[3] == f[3] and _同物(看.帳, f[物], g[4]) and str(g[5]).isdigit()]
    return 們[0] if len(們) == 1 else None

def 給完的時候(f: list, 看) -> str:
    import 是誰的
    import 螺旋語 as 語
    from 事實_移轉 import _同物, _是其餘
    填 = 看.帳.填
    原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
    哪句 = lambda g: 原.get(g[1][1:].split('.')[0]) or g[1].split('.')[0]
    後, 句 = (f[2], None)
    for g in (看.換(g, 填) for g in 看.帳.事實 if g[0] == '移轉' and g[1] != f[1] and 是誰的.講在前面(f, g, 看)):
        if f[3] not in g[3:5] or not _同物(看.帳, f[4], g[5]) or 'x' in map(str, g):
            continue
        其餘 = any((格 in ('值', '物') and _是其餘(字) for 格, _, 字 in 看.文們(g)))
        if 句 is None and '剩下' in getattr(看, '問法', ()) and (not 其餘) and (哪句(g) != 哪句(f)) and (not any((h[0] in ('量', '移轉') and h[1] != f[1] and 是誰的.講在前面(h, f, 看) and _同物(看.帳, f[4], h[5] if h[0] == '移轉' else h[4]) for h in 看.帳.事實))):
            break
        if g[4] == f[3] or (句 not in (None, 哪句(g)) and (not 其餘)):
            break
        後, 句 = (g[2], 哪句(g))
    return 後

def 另記(物, 看, 註: str) -> str:
    號, 們 = (f'{物}{註}'.replace(' ', ''), 看.帳.提過)
    們.setdefault(號, 們[物]._replace(號=號, 字=f'{註} {們[物].字}'))
    return 號

def 裡面的幾個(f, 看) -> bool:
    from 事實種類 import 性質
    from 概念 import 交棒
    if f[0] != '量' or '裡' in f[1] or (not str(f[5]).isdigit()):
        return False
    填 = 看.帳.填
    多的 = [g for g in 看.帳.事實 if g[0] == '量' and g[1] != f[1] and (填.get(g[3], g[3]) == f[3]) and (g[4] == f[4]) and str(g[5]).isdigit() and (int(g[5]) > int(f[5]))]
    每們 = [g for g in 看.帳.事實 if g[1] != f[1] and '每個' in 性質(g) and (交棒.原來哪句(g, 看) == 交棒.原來哪句(f, 看))]
    return bool(多的 and 每們) and any((f[4] in [填.get(x, x) for x in g[3:6]] for g in 每們))

def 散的(f, 看) -> bool:
    import 事實_率
    if f[0] != '量' or '裡' in f[1] or f[4] not in 看.提過 or (看.提過[f[4]].類 not in 事實_率._裡面) or (看.角色(f) != '持有') or (not re.fullmatch('\\d+', str(f[5]))):
        return False
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    句號 = lambda g: int(re.sub('\\D', '', g[1].split('.')[0]) or 0)
    別處 = {x.split()[-1].lower().rstrip('s') for x in 看.在哪(f)}
    盒們 = [g for g in 表 if g[0] == '量' and g[3] == f[3] and (g[4] != f[4]) and (句號(g) == 句號(f) or (別處 and 句號(g) < 句號(f) and (g[4] in 看.提過) and (看.提過[g[4]].字.split()[-1].lower().rstrip('s') not in 別處)))]
    return any((_同一種盒(b, g[4], 看) and o == f[4] for g in 盒們 for b, o in 裝什麼(表, 看)))

def 又一種盒(f, 看) -> bool:
    if f[0] != '量' or not str(f[5]).isdigit():
        return False
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    批 = 輪流說的(f[4], [g for g in 表 if g[0] == '量' and g[3:5] == f[3:5]], 表)
    if len(批) == 2 and [*批.values()][1][1] == f[1]:
        return True
    先 = [g for g in 表 if g[0] == '量' and g[3:5] == f[3:5] and (g[1] != f[1]) and str(g[5]).isdigit() and (g[1].split('.')[0] == f[1].split('.')[0]) and (int(g[1].split('.')[1]) < int(f[1].split('.')[1]))]
    return len(先) == 1 and len({(o, str(g[6])) for g in 表 if g[0] == '率' and g[4] == f[4] for o in [g[5]]}) == 2

def 輪流說的(盒, 幾盒們: list, 表: list) -> dict:
    第幾 = lambda g: tuple((int(x) for x in re.findall('\\d+', g[1])[:2]))
    有, 每 = (sorted((g for g in 幾盒們 if 'x' not in map(str, g)), key=第幾), sorted((g for g in 表 if g[0] == '率' and g[4] == 盒), key=第幾))
    if len(有) < 2 or len(有) != len(每) or len({(g[5], str(g[6])) for g in 每}) != len(每) or (not all((str(g[-1] if g[0] == '移轉' else g[5]).isdigit() for g in 有))):
        return {}
    排 = [第幾(g) for 對 in zip(有, 每) for g in 對]
    return {r[1]: g for g, r in zip(有, 每)} if all((a < b for a, b in zip(排, 排[1:]))) else {}

def 說不出哪一批(盒, 幾盒們: list, 表: list) -> bool:
    第幾 = lambda g: tuple((int(x) for x in re.findall('\\d+', g[1])[:2]))
    末 = max((第幾(g) for g in 表 if g[0] == '率' and g[4] == 盒), default=())
    前 = [g for g in 幾盒們 if 第幾(g) < 末]
    return len(前) < len(幾盒們) and bool(輪流說的(盒, 前, 表))

def _同一種盒(甲, 乙, 看) -> bool:
    import 詞形
    尾 = lambda o: 詞形.幹(看.叫(o).lower().split(' of ')[0].split()[-1]) if o in 看.提過 else ''
    return 甲 == 乙 or (bool(尾(甲)) and 尾(甲) == 尾(乙) and _是盒子(尾(乙)))

def 裝什麼(表, 看) -> list:
    return [(g[4], g[5]) for g in 表 if g[0] == '率'] + [(每[4], 每[5]) for g in 表 if g[0] == '量' and (每 := 一盒一盒說的(g, 看))]

def 盒外的也算(人, 物, 有們, 看) -> list:
    裡 = {g[1].split('.')[0] for g in 看.事們 if g[0] in ('量', '移轉') and '裡' in g[1] and ((人, 物) in 看.帳格(g))}
    名 = ' ' + 看.叫(物).lower()
    細 = [o for o in 有們 if o in 看.提過 and o != 物 and 看.叫(o).lower().endswith(名) and (' of ' not in 看.叫(o))]
    if any((f[0] == '比物' and 'x' in map(str, f) and {*map(str, f[3:7])} & {*細} for f in (看.換(g, 看.帳.填) for g in [*看.帳.事實, *看.同問]))):
        return []
    批 = lambda o: {g[1].partition('裡')[0] if g[0] in ('量', '移轉') and '裡' in g[1] else '' for g in 看.事們 if (人, o) in 看.帳格(g)}
    批們 = [批(o) for o in (物, *細)]
    if 裡 and 細 and all((len(x) == 1 and x != {''} for x in 批們)) and (len(set.union(*批們)) == len(批們)):
        return [物, *細]
    先 = lambda o: next((g[1].split('.')[0] for g in 看.事們 if (人, o) in 看.帳格(g)))
    return [物, *細] if 裡 and 細 and all((o in (f'{物}散', f'{物}另') or 先(o) in 裡 for o in 細)) else []

@lru_cache(None)
def _是盒子(字: str) -> bool:
    import 文法部件
    from 詞網帳 import wn
    類 = 文法部件.型別(字)
    return '容器' in 類 and '車' not in 類 or (not 類 and any((p.name() == 'container.n.01' for x in wn.synsets(字, 'n')[:5] for h in x.hypernym_paths() for p in h)))

def 一盒一盒說的(f, 看) -> list:
    箱, 物, 幾 = f[3:6]
    if 箱 not in 看.提過 or 物 not in 看.提過 or (not re.fullmatch('\\d+', str(幾))) or (看.角色(f) not in ('持有', '也許滿')):
        return []
    import 每塊加起來
    if 每塊加起來.是重量(看.叫(物)) and sum((g[0] == '量' and g[4] == 物 and (g[3] != 箱) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
        return []
    import 詞形
    尾 = lambda o: 詞形.幹(看.叫(o).lower().split(' of ')[0].split()[-1]) if o in 看.提過 else ''
    句號 = int(re.match('S(\\d+)', f[1])[1])
    這句 = [x for n, 們 in 看.帳.提到們 if n == 句號 for x in 們 if x.號 == 箱]
    說一個 = any((isinstance(x, list) and x[1].startswith('依@') and 查.是一個字(x[2]) for x in 看.源們.get(f[1], [])))
    問每個 = any((g[0] == '率' and g[4] == 箱 and (g[5] == 物) and ('x' in g) and ('合起來' in 看.角色(g) or g[3] == 'x') and any((h[0] == '量' and h[4] == 箱 and (h[1].split('.')[0] == g[1].split('.')[0]) and str(h[5]).isdigit() for h in 看.帳.事實)) for g in 看.帳.事實))
    if len(這句) != 1 or 這句[0].多 or (not (說一個 or 這句[0].位 == len('A ') or (問每個 and 看.提過[箱].類 == '動物'))) or (not (_是盒子(尾(箱)) or 看.提過[箱].類 == '容器' or 問每個)):
        return []
    別句 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1].split('.')[0] != f[1].split('.')[0] and (not {'x', '-x'} & {str(x) for x in g})]
    盒們 = [o for g in 別句 if g[0] in ('量', '移轉') for p, o in 看.帳格(g) if 尾(o) == 尾(箱)]
    if not 盒們 or any((g[0] == '率' and 尾(g[4]) == 尾(箱) for g in 別句)):
        return []
    問到 = any(({'x', '-x'} & {str(x) for x in g} and any((尾(看.換(g, 看.帳.填)[k]) == 尾(物) for k in (4, 5) if k < len(g))) for g in 看.帳.事實))
    別種 = next((o for o in 盒們 if o != 箱), None)
    動過 = next((g for g in 別句 if any((尾(p) == 尾(箱) and 尾(o) == 尾(物) for p, o in 看.帳格(g)))), None)
    if 別種 or 動過:
        if 問到:
            raise 分不清(f'{看.叫(別種)} 裡面有幾個 {看.叫(物)}，沒說' if 別種 else f'每一個 {看.叫(箱)} 裡面是不是都 {幾} 個，說不準')
        return []
    號 = f[1] + '每'
    出 = ['率', 號, f[2], f"裡{re.sub('[^0-9]', '', f[1])}盒", 箱, 物, 幾]
    看.抄來源(f, 出, '每一個')
    return 出
