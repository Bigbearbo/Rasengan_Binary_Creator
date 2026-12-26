# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 事實_比較
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 拿, 登記, 題目沒說
from 基本.查 import 字的用處
from 讀者寫行 import 字表

def _剩下的補數(文們) -> set:
    if not any((w.lower() in ('but', 'except') for _, _, w in 文們)):
        return set()
    import 數
    return {str(1 - F(str(v[0].值))) for 格, _, w in 文們 if 格 == '值' and (v := 數.吃數(w)) and (0 < F(str(v[0].值)) < 1)}

@登記
class 取分(一種):
    名, 是事件, 搬東西 = ('取分', True, True)

    def 帳格(self, 參):
        return [(x, 參[2]) for x in 參[:2] if x != '外']

    def 少掉(self, 參):
        return [(參[0], 參[2])] if 參[0] != '外' else []

    def 可寫(self, 文們):
        return {*語.版本表()['底'], *(['1'] if any((w.lower() in 字表()['全部的字'] or {'全部', '每一個'} & {*字的用處(w)} for _, _, w in 文們)) else ()), *_剩下的補數(文們)}

    def 補(self, 空, f, 看):
        if 看.角色(f) in ('變少', '變多') and 空['缺'] in ('人', '東西'):
            格 = {x for g in 看.帳.事實 if g[1] != f[1] for x in 看.帳格(看.換(g, 看.帳.填)) if x[0] != '外' and (not x[0].startswith('空'))}
            物 = 看.換(f[5], 看.帳.填)
            if 物 in 看.提過:
                叫 = 看.叫(物).lower()
                格 = {x for x in 格 if x[1] == 物 or (x[1] in 看.提過 and 看.叫(x[1]).lower().partition(' of ')[2] == 叫)}
            if 空['代號'] not in f[3:6]:
                return None
            們 = {x[1] if 空['代號'] == f[5] else x[0] for x in 格}
            return (們.pop(), '表上只有這一堆') if len(們) == 1 else (None, '變多變少的是哪一堆，' + ('有好幾堆' if 們 else '前面沒說'))
        if 空['缺'] == '人' and 空['代號'] == f[3] and (not 空['原字']) and (f[4] == '外') and (len((主 := _誰有那堆(f, 看))) == 1):
            return (主.pop(), '只有這裡有')
        if 空['缺'] == '人':
            return 拿('移轉').補(空, ['移轉', *f[1:7]], 看)
        if 空['缺'] != '底':
            return None
        帳 = 看.帳
        f, t = (看.換(f, 帳.填), int(f[2][1:]))
        前 = next((g for g in (看.換(g, 帳.填) for g in 帳.事實) if g[0] == self.名 and int(g[2][1:]) == t - 1), None)
        隔 = _隔開(前, f, 看)
        預設 = self._them哪一批(f, t, 看, 隔)
        if 隔 or not 前 or (前[3], 前[5]) != (f[3], f[5]) or (not re.fullmatch('[\\d/]+', 前[6] + f[6])):
            return 預設
        句甲, 句乙 = (int(x[1][1:].split('.')[0]) for x in (前, f))
        一句 = 句乙 - 句甲 <= 看.同句
        if not 一句 and 看.動詞(前) != 看.動詞(f):
            return 預設
        別的 = [{x.號 for x in dict(帳.提到們)[n] if x.類 not in 語.版本表()['缺']['人'] and x.號 != f[5]} for n in (句甲, 句乙)]
        同批 = 前[4] != f[4] and _說them(前, 看) and _說them(f, 看)
        if not (同批 or 一句 or (all(別的) and 別的[0] != 別的[1])):
            return 預設
        if F(前[6]) + F(f[6]) > 1:
            return (None, f'同一份分了 {前[6]} 又分 {f[6]}，超過一整份')
        return (f't{_底時(int(前[2][1:]), 前[7])}', f'跟 {前[1]} 同一份：' + ('同一句講的' if 一句 else '兩次都說 them、給了不同的人' if 同批 else '同一個動作各分到不同地方、沒寫先後'))

    def _them哪一批(self, f, t, 看, 隔) -> tuple:
        帳, 預設 = (看.帳, ('現在', '沒寫明：這件事之前手上的'))
        帳上 = [g for g in (看.換(g, 帳.填) for g in 帳.事實) if g[1] != f[1] and int(g[2][1:]) < t and ((f[3], f[5]) in 看.帳格(g))]
        if len(帳上) < 2 or not 拿(帳上[-1][0]).是事件 or (f[3], f[5]) in 拿(帳上[-1][0]).少掉(帳上[-1][3:]) or (not _說them(f, 看)):
            return 預設
        剛才 = 帳上[-1]
        if re.fullmatch('\\d+', 剛才[6]) and re.fullmatch('[\\d/]+', f[6]) and ((int(剛才[6]) * F(f[6])).denominator != 1):
            return ('現在', f'剛才那 {剛才[6]} 個分不出整數，只能是手上全部')
        return (None, f'them 是手上全部，還是 {剛才[1]} 那幾個，分不清')

    def 變成(self, f, 看):
        super().變成(f, 看)
        if not 看.問 and _其餘沒前文(f, 看):
            raise 分不清('the rest 是哪些以外的，沒說')
        if not 看.問 and f[3] == '外' and 看.角色(f).endswith('·那堆'):
            raise 分不清(f'{f[6]} 是從哪裡拿的，沒說')
        if not 看.問 and f[4] == '外' and 看.角色(f).endswith('·那堆') and (len((主 := _誰有那堆(f, 看))) == 1) and (f[3] not in (*主, '外')):
            先 = [g for g in 看.帳.事實 if g[0] == self.名 and g[1] != f[1] and (g[5] == f[5]) and (int(g[2][1:]) < int(f[2][1:])) and (g[3] != f[3])]
            if 先 and f[6] != '1' and any((格 == '底' for 格, _, _ in 看.文們(f))):
                raise 分不清(f'{f[6]} 是原來那些的，還是剩下的，沒說')
            那種 = {o for o in 看.有.get(next(iter(主)), ()) if _就是那種(o, f[5], 看)}
            return [[*f[:3], *主, f[4], next(iter(那種)) if len(那種) == 1 else f[5], *f[6:]]]
        誰 = f[4] if f[3] == '外' and 看.角色(f) == '變多' else f[3]
        有 = 看.有.get(誰, ())
        if 看.問 or 誰 == '外' or f[5] in 有:
            return [f]
        同 = [o for o in 有 if f[5] in 看.提過 and o in 看.提過 and (看.提過[o].類 == 看.提過[f[5]].類 == '錢' or 看.提過[f[5]].字 in (看.提過[o].字.split('·')[0], 看.提過[o].字.partition(' of ')[2]))]
        if not 同 and len(有) == 1 and (f[5] in 看.提過) and (看.提過[f[5]].字.lower() in 字表()['泛稱的量']):
            同 = [*有]
        if not 同 and any(((誰, f[5]) in 看.帳格(看.換(g, 看.帳.填)) for g in 看.帳.事實 if g[0] == '量' and 'x' not in g and (看.說的時候(g) == '現在'))):
            return [f]
        if not 同 and len(有) == 1 and (f[4] == '外') and (f[5] in 看.提過) and (看.提過[f[5]].字.lower() in {*__import__('概念.比例', fromlist=['字']).字['一份']} - {'amount', 'part'}):
            同 = [*有]
        if len(同) != 1:
            if f[6] != '1' and any((格 == '底' and 字.lower() == 'them' for 格, _, 字 in 看.文們(f))) and any((g[0] == '移轉' and g[4] == '外' and (g[3] not in (f[3], '外', '那裡')) and (g[5] == f[5]) and (int(g[2][1:]) < int(f[2][1:])) for g in [看.換(x, 看.帳.填) for x in 看.帳.事實])):
                raise 分不清(題目沒說(f'{f[6]} 是原來那些的，還是剩下的，沒說'))
            raise 分不清(f'表上沒有 {看.叫(誰)} 的 {看.叫(f[5])}，不知道是哪一份的 {f[6]}')
        import 事實_移轉
        要 = 事實_移轉._問的(看)
        if 要 and 要[0] == '量' and (要[4] in 看.提過) and 看.叫(同[0]).lower().startswith(看.叫(要[4]).lower() + ' of '):
            同 = [要[4]]
        return [[*f[:5], 同[0], *f[6:]]]

    def 入簿(self, 號, t, 參, 簿):
        來, 去, 物, 值, 底 = 參
        簿.開帳(self.帳格(參))
        if 來 == '外':
            份 = 事實_比較.算(簿, '倍', f'{去}.{物}@t{_底時(t, 底)}', 值, 物, t)
            簿.記數(號, 份)
            return 簿.寫('移轉', 號, t, 來, 去, 物, 份)
        if '外' in (來, 去) and _底時(t, 底) == t - 1 and (not 簿.要數(號)):
            return 簿.寫(self.名, 號, t, 來, 去, 物, 簿.值(值))
        份 = 事實_比較.算(簿, '倍', f'{來}.{物}@t{_底時(t, 底)}', 值, 物, t)
        簿.記數(號, 份)
        簿.寫('移轉', 號, t, 來, 去, 物, 份)

def _就是那種(o, 物, 看) -> bool:
    return o == 物 or (o in 看.提過 and 物 in 看.提過 and (看.叫(o).lower().partition(' of ')[2] == 看.叫(物).lower()))

def _誰有那堆(f, 看) -> set:
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and 'x' not in g and (int(g[2][1:]) <= int(f[2][1:]))]
    return {g[3] for g in 前 if (g[0] == '量' or (g[0] == '裝載' and 看.角色(g) == '載著')) and _就是那種(g[4], f[5], 看)} | {g[4] for g in 前 if g[0] == '移轉' and _就是那種(g[5], f[5], 看)} - {'外'}
_先後子句 = re.compile('\\b(?:[Aa]fter|[Bb]efore) (?:(?:he|she|they|it|[a-z]+ing)\\b|(?!(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day|Christmas|Easter|New )[A-Z][a-z]+ [a-z]+)')

def _隔開(前, f, 看) -> bool:
    句 = 看.句
    if 前 and 看.同句 and (拆們 := [x for x in 看.前 if 語.種類(x) == '拆']):
        句 = 語.取欄(拆們[-1:], '拆')[0]['原句']
    if 前 and (看.同句 or 前[1].split('.')[0] == f[1].split('.')[0]):
        甲, 乙 = (next((字 for 格, _, 字 in 看.文們(g) if 格 == '值'), '') for g in (前, f))
        起 = 句.find(甲) if 甲 else -1
        迄 = 句.find(乙, 起 + len(甲)) if 起 >= 0 and 乙 else -1
        if _先後子句.search(句):
            return True
        句 = re.sub('\\b[Aa]fter (?!that\\b|this\\b)', '', 句[起 + len(甲):迄] if 迄 > 0 else 句)
    return bool({w.lower() for w in re.findall('[A-Za-z]+', 句)} & set(字表()['隔開先後的字']))

def _說them(f, 看) -> bool:
    return any((格 == '底' and 字.lower() in 字表()['同一批的字'] for 格, _, 字 in 看.文們(f)))

def _底時(t: int, 底: str) -> int:
    return 0 if 底 == '最初' else t - 1 if 底 == '現在' else int(底[1:])

def _其餘沒前文(f, 看) -> bool:
    from 基本.查 import 用處的字
    字們 = {格: w.lower() for 格, _, w in 看.文們(f)}
    if not {*字們.values()} & 用處的字('其餘'):
        return False
    沒名字 = 字們.get('物') in 用處的字('其餘')
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and 拿(g[0]).是事件 and (int(g[2][1:]) < int(f[2][1:]))]
    自己的 = f[3] in 看.提過 and 看.提過[f[3]].類 in ('人', '動物') and any((g[0] == '量' and (f[3], f[5]) in 看.帳格(看.換(g, 看.帳.填)) for g in 看.帳.事實))
    return not any((g[0] not in ('移轉', 取分.名) or (f[3], f[5]) in 看.帳格(g) or (not 自己的 and f[5] in (o for _, o in 看.帳格(g))) or (沒名字 and f[3] in (p for p, _ in 看.帳格(g))) for g in 前))
