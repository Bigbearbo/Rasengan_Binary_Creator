# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from fractions import Fraction as F
import 事實_容量
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 拿, 登記, 題目沒說
from 基本.查 import 字的用處
from 常識.兩半 import 另一半, 還有別種

def _非(f) -> bool:
    return ['性質', '非'] in f

def _餘(字: str) -> bool:
    return bool(re.match('(?i)the (?:rest|others?|remaining)|all (?:the )?others', 字))

def _帳格(f: list) -> list:
    return 拿(f[0]).帳格(f[3:])

@登記
class 份(一種):
    名, 說有多少 = ('份', True)

    def 帳格(self, 參):
        return [(參[0], 參[1])]

    def 補(self, 空, f, 看):
        代, 字 = (空['代號'], 空['原字'].rpartition('@')[0])
        if 代 == f[6]:
            句 = lambda g: int(g[1][1:].split('.')[0])
            from 讀者寫行 import 字表
            if 字.lower() in 字表()['當一個的字']:
                return ('1', f'{字} 就是一個')
            if 字.split()[-1:] and '全部' in 字的用處(字.split()[-1]):
                return ('1/1', f'{字}：整群都是')
            if _餘(字) and (not any((g[0] == '份' and g[1] != f[1] and (句(g) <= 句(f)) for g in 看.帳.事實))) and (sum((g[0] not in ('源', '早於', '做') and g[1] != f[1] and (句(g) <= 句(f)) for g in 看.帳.事實)) < 2):
                return (None, '前面沒說過別的份，不知道是哪些以外的')
            if 字.split()[-1:] and '沒說幾個' in 字的用處(字.split()[-1]):
                return None
            return ('其餘', 'The rest：整群扣掉講過的')
        if 代 == f[5]:
            return ('都', 'both：前面講過的那兩種') if 字.lower() == 'both' else ('都不', 'neither：前面講過的那兩種都不是')
        if 代 == f[3] and 字 and (not _餘(字)):
            return None
        from 讀者寫行 import 字表 as 取分字表
        if 代 == f[4] and 字.lower() in 取分字表()['同一批的字'] and (上 := next((g for g in reversed([g for g in 看.帳.事實 if g[1] != f[1]]) if g[0] == '份'), None)) and any((格 == '依' for 格, _, _ in 看.文們(上))) and (上[1].split('.')[0] != f[1].split('.')[0]):
            return (None, f'{字} 是全部，還是 {上[5]} 的那幾個，分不清')
        群 = self.哪一群(f, 看.帳, 看)
        if not 群 and 代 == f[3] and (f[4] in 看.帳.提過) and (not any((看.帳.填.get(o, o) == f[4] for g in 看.帳.事實 if g[1] != f[1] for o in ([x for _, x in _帳格(g)] if g[0] != '率' else [x for x in g[3:] if isinstance(x, str)])))):
            return ('那裡', '還沒說一共幾個，也沒說在哪，記在那裡')
        if not 群:
            return (None, f"{代} 補不上：{空['原字'] or '沒寫'}（{空['缺']}）")
        return (群[0 if 代 == f[3] else 1], f'{群[2]} 講的那一群')

    def 哪一群(self, f, 帳, 看=None):
        線 = {d['代號']: d['原字'].rpartition('@')[0] for d in 語.取欄(帳.行們, '空')}
        前, 主, 物 = ([], None, f[4])
        for g in 帳.事實:
            if g[1] == f[1]:
                break
            前.append(g)
        換 = lambda x: 帳.填.get(x, x)
        量們 = [(換(g[3]), 換(g[4]), g[1]) for g in 前 if g[0] == '量'][::-1]
        滿 = [(換(p), 換(o), g[1]) for g in 前 for p, o in 事實_容量.當作有(g, 看)] if 看 else []
        量們 = 量們 or 滿
        得 = [(換(g[4]), 換(g[5]), g[1]) for g in 前 if g[0] == '移轉' and g[3] == '外']
        得 = 得 or [(換(g[3]), 換(g[5]), g[1]) for g in 前 if g[0] == '移轉' and g[4] == '外']
        量們 = 量們 or (得 if len(得) == 1 else [])
        上 = next((g for g in reversed(前) if g[0] == '份'), None)
        if 物 not in 線:
            同 = [x for x in 量們 if x[1] == 物]
            if not 同 and 上 and (上群 := self.哪一群(上, 帳, 看)):
                return None
        elif 上 and (_餘(線[物]) or not 線[物]):
            主, 物 = (帳.填.get(上[3], 上[3]), 帳.填.get(上[4], 上[4]))
            return self.哪一群(上, 帳, 看) or ((主, 物, 上[1]) if 主 in {*帳.提過, '那裡'} and 物 in 帳.提過 else None)
        else:
            同 = [x for x in 量們 if x[1] in 帳.提過 and 帳.提過[x[1]].多]
            if _餘(線[物]) and 同:
                名 = lambda x: 帳.提過[x[1]].字.lower()
                小 = ' ' in 名(同[0])
                同 = [x for x in 同 if 名(同[0]).endswith(' ' + 名(x)) and (x[0] == 同[0][0] or '那裡' in (x[0], 同[0][0]))] if 小 else 同[:1]
        誰 = 帳.填.get(f[3], f[3])
        if 誰 in 帳.提過:
            同 = [x for x in 同 if x[0] == 誰]
        return 同[0] if len({x[:2] for x in 同}) == 1 else None

    def 換問句(self, 問句):
        m = re.fullmatch("How many ((?:of the |of them)?(?:[a-z]+(?: [a-z]+)??)?) (do not|don't|did not|didn't|do|like|play|have|live|study|are|were) (.+)\\?", 問句)
        return ['x ' + ' '.join((m[1], m[2].replace("n't", ' not'), m[3])) + '.'] if m else []

    def 變成(self, f, 看):
        import 事實_容量
        return 事實_容量.佔位的(f, 看)

    def 整理(self, 事們, 要, 看):
        from 集合讀者 import 字表
        事們 = [_總數在後面(f, 事們, 看.提過) for f in 事們]
        if 要[0] == '份' and _非(要):
            事們 = _做了沒做的一份(事們, 要, 看)
        份們 = [f for f in 事們 if f[0] == '份']
        for f in 份們:
            處 = 看.提過[f[3]].字.lower().split()[-1:] if f[3] in 看.提過 and 看.提過[f[3]].類 != '人' else []
            if 處 and (上 := next((g for g in 份們 if g[1] != f[1] and g[4] == f[4] and (看.原形(處[0]) in {看.原形(w) for w in str(g[5]).lower().split()})), None)):
                raise 分不清(f'{f[5]} 說的是 {上[5]} 的那一份裡的，還不會接著分')
        事們, 走光 = _拿走的就是那一份(事們, 份們, 看)
        if '剩下' in 看.問法 and (壞 := next((f for f in 份們 if f[5].lower() in 字表()['壞了的'] and f[1] not in 走光 and ((f[3], f[4]) in _帳格(要))), None)):
            raise 分不清(f'{壞[5]} 的還算不算剩下的，沒說')
        群們 = dict.fromkeys(((f[3], f[4]) for f in 份們))
        要 = _換成同一句話(_剩的是沒做的(要, 份們, 看), 份們, 看)
        事們, 要 = _群在別處(*_買來的那群(事們, 群們, 要, 看), 看.提過)
        份們 = [f for f in 事們 if f[0] == '份']
        群們 = dict.fromkeys(((f[3], f[4]) for f in 份們))
        事們 = [_也是一份(f, 份們, 群們, 看.提過) for f in 事們]
        事們 = _兩半湊全部(事們, 群們, 要, 看)
        份們 = [f for f in 事們 if f[0] == '份']
        if 要[0] == '量' and 要[3] == '那裡' and (len(群們) == 1) and ((群 := next(iter(群們)))[0] != '那裡') and (要[4] in {_認(f[5], 群[1], 看.提過) for f in 份們 if f[5] not in ('都', '都不')}) and (not any((格 == ('那裡', 要[4]) for f in 事們 for 格 in _帳格(f)))):
            看.記下(群[0], 'how many are there：只講過這一群')
            要 = [*要[:3], 群[0], *要[4:]]
        if (合 := _好幾群合起來(事們, 份們, 群們, 要, 看)):
            return 合
        for 主, 物 in 群們:
            事們, 份們 = _比出來的也是一份(事們, 份們, 主, 物, 要, 看)
            if (漏 := _只在比較裡(事們, [f for f in 份們 if (f[3], f[4]) == (主, 物)], 物, 看.提過)):
                raise 分不清(f'{漏} 也是分出來的一種，只說了跟別種差多少，The rest 還不會把它扣掉')
            事們, 要 = _一群([*事們], 要, 看, 主, 物, [f for f in 份們 if (f[3], f[4]) == (主, 物)])
        if 要[0] == '份':
            raise 分不清(f'前面沒說過 {要[5]} 的有幾個')
        return (事們, 要)

    def 沒算到(self, f, 要, 看):
        import 占位讀者
        import 集合讀者
        if 要[0] == '裝載' and 要[4] == f[4] and (f[5].lower() in 集合讀者.字表()['壞了的']) and (f[5].lower() not in 占位讀者._表['佔了']):
            return f'{f[5]} 的那幾個 {看.叫(f[4])} 算不算空的，沒說'
        import 事實_率
        if any((g[1] == f'{f[1]}裡空' for g in 看.出 or ())):
            return None
        if (f[5].lower() in 占位讀者._表['空的'] or 看.原形(f[5].lower()) in 事實_率._倒空字()) and any((g[0] == '率' and f[4] in g[3:5] for g in 看.帳.事實)) and (not any((o == f[4] for _, o in 看.帳格(要)))):
            return f'{看.叫(f[4])} 有 {f[6]} 個是 {f[5]} 的，裡面的還不會扣'
        return None

def _通稱() -> frozenset:
    import 份與整體
    return frozenset(份與整體._集['通稱'])

def _是人群(o: str, 看) -> bool:
    import 文法部件
    return 看.提過[o].類 == '人' or 文法部件._是人(_單(看.叫(o).lower().split()[-1])) is True

def _問幾個做這件事(要, 看):
    if 要[0] == '份' and 要[6] == 'x':
        return (要[5], 要[4], _非(要))
    代 = lambda 字: next((x.號 for x in 看.提過.values() if _單(x.字.lower()) == _單(字.lower())), '')
    if 要[0] == '做量' and 要[3] in ('外', '那裡') and (要[6] == 'x'):
        return (要[4].replace('·', ' '), 代(要[5].replace('·', ' ')), False)
    if 要[0] == '移轉' and 要[3] == '外' and (要[4] in 看.提過) and (要[6] == 'x'):
        return (f'{看.動詞(要)} the {看.叫(要[4])}', 要[5], False)
    if 要[0] == '做' and 要[3] in 看.提過 and (要[5] in 看.提過) and ('x' in str(性質(要).get('沒做的', ''))):
        return (f'{str(要[4]).strip(chr(34))} the {看.叫(要[3])}', 要[5], True)
    return None

def _好幾群合起來(事們, 份們, 群們, 要, 看):
    import 是誰的
    問 = _問幾個做這件事(要, 看)
    if not 問:
        return None
    條, 問物, 非 = 問
    if not any((_原(g[5]) == _原(條) for g in 份們)):
        反 = {_原(g[5]) for g in 份們} & {*另一半(條.lower())}
        if len(反) == 1 and (not 還有別種(條.lower())):
            條, 非 = (next(iter(反)), not 非)
    if 問物 not in 看.提過 or any((o == 問物 for _, o in 群們)):
        return None
    主們 = {主 for 主, _ in 群們}
    同處 = [f for f in 事們 if f[0] == '量' and f[3] in 主們 and (f[4] in 看.提過) and (f[4] != 問物)]
    各群 = [f for f in 同處 if 看.同類(問物, [f[4]]) or 是誰的.算在裡面(f[4], 問物, 看.提過)]
    if len(各群) < 2 and _單(看.叫(問物).lower()) in _通稱() and all((_是人群(f[4], 看) for f in 同處)):
        總 = [f[5] for f in 事們 if f[0] == '量' and f[4] == 問物]
        if all((str(x).isdigit() for x in (*總, *(f[5] for f in 同處)))) and all((int(x) == sum((int(f[5]) for f in 同處)) for x in 總)):
            各群 = 同處
    說 = {f[4]: [g for g in 份們 if g[3:5] == f[3:5] and _原(g[5]) == _原(條)] for f in 各群}
    if len(主們) != 1 or len(各群) < 2 or len(說) != len(各群) or (not any(說.values())):
        return None
    if (沒說 := next((o for o, gs in 說.items() if len(gs) != 1), None)):
        raise 分不清(題目沒說(f'{看.叫(沒說)} 有幾個 {條}，沒說' if not 說[沒說] else f'{看.叫(沒說)} 說了兩次'))
    部 = []
    for f in 各群:
        份, = 說[f[4]]
        字 = f'{條} {看.叫(f[4])}'
        事們, 找 = _一群([*事們], ['份', *要[1:3], *f[3:5], 字, 'x', *([['性質', '非']] if 非 else [])], 看, *f[3:5], [[*份[:5], 字, *份[6:]]] + [g for g in 份們 if g[3:5] == f[3:5] and g is not 份])
        事們 = [g for g in 事們 if g is not 份]
        部 += 找[4][1:] if 找[0] == '加總' else [f'{找[3]}.{找[4]}@{找[2]}']
    return (事們, ['加總', *要[1:3], 'x', ['部', *部]])

def _兩半湊全部(事們, 群們, 要, 看) -> list:
    from 集合讀者 import 字表
    份們 = [f for f in 事們 if f[0] == '份']
    別 = [f for f in 事們 if f[0] not in ('份', '早於', '做')]
    if len(群們) != 1 or len(份們) != 1 or _非(份們[0]) or (not 別) or any((f[0] != '量' or f[4] not in 看.提過 for f in 別)):
        return 事們
    (主, 物), 份 = (next(iter(群們)), 份們[0])
    if 物 not in 看.提過 or any((f[4] == 物 for f in 別)) or (not re.fullmatch('\\d+(?:/\\d+)?', str(份[6]))):
        return 事們
    對 = [set(x) for x in 字表()['反面'] if _剛好兩種(x[0], 物, 看.提過)]
    半 = lambda 甲, 乙: {甲, 乙} in 對 or 甲 in 另一半(乙)
    說法 = lambda o: {*(w for x in 字表()['反面'] for w in (*x, 份[5].lower()) if _單(w) == _單(看.叫(o).lower())), 看.叫(o).lower(), 看.叫(o).lower().removesuffix(' ' + 看.叫(物).lower())}
    同面 = [f for f in 別 if 份[5].lower() in 說法(f[4])]
    對面 = 同面 or [f for f in 別 if any((半(份[5].lower(), x) for x in 說法(f[4])))]
    if len(別) != 1 or len(對面) != 1 or (not str(對面[0][5]).isdigit()) or (not {主, 對面[0][3]} & {'那裡'} and 主 != 對面[0][3]):
        if 要[0] == '量' and 要[4] == 物 and (len(別) == 1) and (看.提過[別[0][4]].類 == 看.提過[物].類):
            raise 分不清(題目沒說(f'{看.叫(物)} 一共有幾個，沒說'))
        return 事們
    g, 幾 = (對面[0], F(str(份[6])))
    if 同面 and ('/' not in str(份[6]) or not 幾):
        return 事們
    全 = F(g[5]) / 幾 if 同面 else F(g[5]) / (1 - 幾) if 幾 < 1 and '/' in str(份[6]) else F(g[5]) + 幾
    if 全.denominator != 1:
        raise 分不清(f'{看.叫(g[4])} 和 {份[5]} 湊不成整數個 {看.叫(物)}')
    處 = 主 if 主 != '那裡' else g[3]
    if not 同面:
        看.記下(處, f'{看.叫(g[4])} 就是不是 {份[5]} 的那些')
    新 = ['量', f'{g[1]}全', 份[2], 處, 物, str(全)]
    看.抄來源(g, 新, '持有')
    return [新, *([*f[:3], 處, *f[4:]] if f is 份 else ['份', g[1], 份[2], 處, 物, next((x for x in sorted(說法(g[4])) if 半(份[5].lower(), x))), g[5]] if f is g else f for f in 事們 if not (同面 and f is g))]

def _做了沒做的一份(事們, 要, 看) -> list:
    from 事實種類 import 性質
    from 讀者寫行 import 數們
    同 = lambda 誰, 動, 物: (誰, 物) == (要[3], 要[4]) and _原(str(動).strip('"').replace('·', ' ')) == _原(要[5])
    沒 = [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '做' and '沒做的' in 性質(f) and 同(f[3], f[4], f[5])]
    做 = [f for f in 事們 if f[0] == '移轉' and 同(f[3], 看.動詞(f), f[5]) or (f[0] == '做量' and 同(f[3], f[4], 要[4]) and (_單(看.叫(要[4]).lower()) == _單(看.叫(f[5]).lower().replace('·', ' '))))]
    整 = [f for f in 事們 if f[0] == '量' and f[3:5] == [要[3], 要[4]]]
    if len(沒) + len(做) != 1 or len(整) != 1:
        return 事們
    頭 = lambda f: ['份', f[1], 整[0][2], *要[3:6]]
    if 沒:
        return [*事們, [*頭(沒[0]), str(next((d.值 for d in 數們(性質(沒[0])['沒做的'].strip('"'))))), ['性質', '非']]]
    return [[*頭(f), f[6]] if f is 做[0] else f for f in 事們]

def _問那次的一份(事們, 群們, 要, 看):
    if 要[0] != '移轉' or 要[6] != 'x' or 要[5] not in 看.提過:
        return 要
    for 主, 物 in 群們:
        動 = [f for f in 事們 if f[0] not in ('份', '做') and (主, 物) in _帳格(f)]
        份們 = [f for f in 事們 if f[0] == '份' and f[3:5] == [主, 物] and (物 in 看.提過) and (_認(f[5], 物, 看.提過) == 要[5])]
        if len(動) == 1 and 動[0][0] == '移轉' and (動[0][3:5] == 要[3:5]) and (要[5] != 物) and (len(份們) == 1) and (看.動詞(動[0]) == 看.動詞(要)):
            return ['份', *要[1:3], 主, 物, 份們[0][5], 'x']
    return 要

def _買來的那群(事們, 群們, 要, 看) -> tuple:
    要 = _問那次的一份(事們, 群們, 要, 看)
    for 格 in 群們 if 要[0] not in ('移轉', '取分') else ():
        動 = [f for f in 事們 if f[0] not in ('份', '做') and 格 in _帳格(f)]
        if len(動) == 1 and 動[0][0] == '移轉' and (動[0][3] == '外' or (動[0][4] == '外' and 要[0] == '份')):
            事們 = [['量', *f[1:3], *格, f[6]] if f is 動[0] else f for f in 事們]
    return (事們, 要)

def _群在別處(事們, 要, 提過) -> tuple:
    份們 = [f for f in 事們 if f[0] == '份']
    for 主, 物 in dict.fromkeys(((f[3], f[4]) for f in 份們)):
        有 = {f[3] for f in 事們 if f[0] == '量' and f[4] == 物}
        if 主 in 提過 and 提過[主].類 == '人' and (主 not in 有) and (len(有) == 1) and (len({f[3] for f in 份們 if f[4] == 物}) == 1):
            處 = 有.pop()
            換 = lambda f: [*f[:3], 處, *f[4:]] if f[0] == '份' and f[3:5] == [主, 物] else f
            事們, 要 = ([換(f) for f in 事們], 換(要))
    return (事們, 要)

def _原(條: str) -> str:
    import 補空格
    頭, 空, 尾 = 條.lower().partition(' ')
    return 補空格.動詞原形(頭) + 空 + 尾

def _剩的是沒做的(要, 份們, 看):
    from 基本.共用 import 表 as 登記表
    from 基本.查 import 動作類
    if 要[0] != '量' or 要[5] != 'x' or '剩下' not in 看.問法 or (len(份們) != 1) or (份們[0][4] != 要[4] and (not 看.同類(要[4], [份們[0][4]]))) or (要[3] not in (份們[0][3], '那裡')):
        return 要
    份, = 份們
    動 = 看.原形(str(份[5]).split()[0])
    做的人 = any((格 == '主' for 格, _, _ in 看.文們(份))) and any((格 == '依' and 看.原形(字.split()[0]) == 動 for 格, _, 字 in 看.文們(份)))
    if not 做的人 or 動作類(動) != '做' or 動 in {*登記表()['喜歡的動作'], *登記表()['只是想的動作']}:
        return 要
    return ['份', *要[1:3], *份[3:6], 'x', ['性質', '非']]

def _換成同一句話(要, 份們, 看):
    if 要[0] == '做量':
        if (同 := next((f for f in 份們 if 要[3] in (f[3], '外') and _原(f[5]) == _原(要[4].replace('·', ' ')) and (_單(看.叫(f[4]).lower()) == _單(看.叫(要[5]).lower().replace('·', ' ')))), None)):
            return ['份', *要[1:3], *同[3:6], 要[6]]
        return 要
    if 要[0] in ('移轉', '做') and (問 := _問幾個做這件事(要, 看)) and (同 := next((f for f in 份們 if f[4] == 問[1] and _原(f[5]) == _原(問[0])), None)):
        return ['份', *要[1:3], *同[3:6], 'x', *([['性質', '非']] if 問[2] else [])]
    if 要[0] != '份' or any((f[5].lower() == 要[5].lower() for f in 份們)):
        return 要
    同 = next((f[5] for f in 份們 if _原(f[5]) == _原(要[5])), 要[5])
    return [*要[:5], 同, *要[6:]]

def _總數在後面(f, 事們, 提過):
    if f[0] != '份' or f[3] != '那裡':
        return f
    主們 = {g[3] for g in 事們 if g[0] == '量' and g[4] == f[4]}
    return [*f[:3], next(iter(主們)), *f[4:]] if len(主們) == 1 and 提過.get(next(iter(主們))) and (提過[next(iter(主們))].類 != '人') else f

def _也是一份(f, 份們, 群們, 提過):
    if f[0] != '量' or len(群們) != 1 or (not any((g[6] == '其餘' for g in 份們))) or (f[4] not in 提過):
        return f
    主, 物 = next(iter(群們))
    if f[3] not in (主, '那裡') or f[4] == 物 or 物 not in 提過 or (f[2] != 份們[0][2]) or (not (m := re.fullmatch('(.+) (\\S+)', 提過[f[4]].字.lower()))) or (_單(m[2]) != _單(提過[物].字.lower())) or (m[1] in {g[5].lower() for g in 份們}):
        return f
    return ['份', *f[1:3], 主, 物, m[1], f[5]]

def _拿走的就是那一份(事們, 份們, 看) -> tuple:
    from 集合讀者 import 字表
    填 = {d['代號']: d for d in 語.取欄(看.帳.行們, '填')}
    空字 = {d['代號']: d['原字'].rpartition('@')[0].lower() for d in 語.取欄(看.帳.行們, '空')}
    句 = lambda g: int(g[1][1:].split('.')[0])
    原, 出, 走光 = ({g[1]: g for g in 看.帳.事實}, [], set())
    for f in 事們:
        if f[0] == '移轉' and f[1] in 原 and (f[5] in 看.提過):
            依 = 填.get(str(原[f[1]][6]), {}).get('依據', '').split(' ')
            for g in 份們:
                份物 = _認(g[5], g[4], 看.提過) if g[4] in 看.提過 else ''
                if str(g[6]).isdigit() and (依 == [g[1], '說的那幾個'] and f[5] in (g[4], 份物) or (f[5] == 份物 and f[6] == '全部')):
                    自己有 = any((h[0] == '量' and (h[3], h[4]) == (f[3], g[4]) for h in 事們))
                    f = [*f[:3], f[3] if 自己有 or f[3] == '外' else g[3], f[4], 份物, g[6], *f[7:]]
                    走光.add(g[1])
                    break
                字 = 空字.get(str(原[f[1]][5]), '')
                if g[5].lower() in 字表()['壞了的'] and f[5] == g[4] and (字 in ('them', 'these', 'those')) and (句(f) == 句(g) + 1) and f[6].isdigit() and str(g[6]).isdigit() and (int(f[6]) <= int(g[6])):
                    f = [*f[:3], f[3] if f[3] == '外' or any((h[0] == '量' and (h[3], h[4]) == (f[3], g[4]) for h in 事們)) else g[3], f[4], 份物, *f[6:]]
                    走光.add(g[1])
                    break
        出.append(f)
    return (出, 走光)

def _比出來的也是一份(事們, 份們, 主, 物, 要, 看) -> tuple:
    提過, 我的 = (看.提過, [f for f in 份們 if (f[3], f[4]) == (主, 物)])
    if 物 not in 提過 or (not any((g[6] == '其餘' for g in 我的)) and 要[0] != '份'):
        return (事們, 份們)
    末, 有 = (_單(提過[物].字.lower()).split()[-1], {_認(f[5], 物, 提過) for f in 我的 if f[6] != '其餘'})

    def 哪份(x):
        前, _, 尾 = 提過[x].字.lower().rpartition(' ')
        return (前, x if x in 有 else _認(前, 物, 提過)) if 前 and (尾 in ('one', 'ones') or _單(尾) == 末) else ()
    出 = []
    for f in 事們:
        甲乙 = [哪份(x) for x in f[4:6]] if f[0] == '比物' and f[3] in (主, '那裡') and ({*f[4:6]} <= {*提過}) else [()]
        缺 = [y for y in 甲乙 if y and y[1] not in 有]
        if all(甲乙) and len(缺) == 1 and (缺[0][0] not in {g[5].lower() for g in 我的}):
            f = [*f[:3], 主, *(y[1] for y in 甲乙), *f[6:]]
            新 = ['份', f'{f[1]}.比{len(有)}', 我的[0][2], 主, 物, 缺[0][0], f'k{90 + len(有)}']
            出.append(新)
            份們 = [*份們, 新]
            有.add(缺[0][1])
        出.append(f)
    事們 = 出
    return (事們, 份們)

def _只在比較裡(事們, 份們, 物, 提過) -> str:
    if 物 not in 提過 or not any((g[6] == '其餘' for g in 份們)):
        return ''
    講過, 群 = ({g[5].lower() for g in 份們 if g[6] != '其餘'}, _單(提過[物].字.lower()))
    for x in (x for f in 事們 if f[0].startswith('比') for x in f[3:] if isinstance(x, str) and x in 提過 and (x != 物)):
        字 = 提過[x].字.lower()
        前, _, 尾 = 字.rpartition(' ')
        if 前 and _單(尾) in (群.split()[-1], 'one', 'ones') and (前 not in 講過) or (not 前 and 提過[x].類 == '未定' and (字 not in 講過)):
            return 字
    return ''

def _單(字: str) -> str:
    import 詞形
    return ' '.join([*字.split()[:-1], 詞形.幹(字.split()[-1]) or 字.split()[-1]])

def _是名字(字: str) -> bool:
    import 句子成分
    from 詞網帳 import wn
    return 字[:1].isupper() or (句子成分.是人名(字.capitalize()) and (not wn.synsets(字, 'n')))

def _認(條: str, 物: str, 提過: dict):
    物字 = 提過[物].字
    名們 = [f'{條.lower()} {物字.split()[-1]}', f'{條.lower()} {物字}', _單(條.lower()), f'{物字} {條.lower()}']
    for 名 in 名們[:3]:
        for x in 提過.values():
            if x.字.lower() == 名 and x.號 != 物:
                return x.號
    return f"{物}·{re.sub('[^a-z]+', '_', 條.lower())}"

def _剛好兩種(哪對: str, 物: str, 提過: dict) -> bool:
    from 集合讀者 import 字表
    import 文法部件
    群 = _單(提過[物].字.lower().split()[-1]) if 物 in 提過 else ''
    小孩 = 字表()['小孩的字']
    if 哪對 == 'boys':
        return 群 in 小孩
    if 哪對 == 'men':
        return 群 not in (*小孩, 'person', 'people') and 文法部件._是人(群) is not False and (not any((_單(x.字.lower().split()[-1]) in _小孩們() for x in 提過.values())))
    return True

def _不會重疊(甲: str, 乙: str) -> bool:
    import 份與整體 as 份整
    a, b = ({份整.根(w) for w in re.findall('[a-z]+', x.lower())} for x in (甲, 乙))
    if any((份整._組.get(p, set()) & 份整._組.get(q, set()) for p in a - b for q in b - a)):
        return True
    頭 = (re.match('(in|on|at|from) ', 甲.lower()), re.match('(in|on|at|from) ', 乙.lower()))
    if any(頭):
        return all(頭) and 頭[0][1] == 頭[1][1]
    from 詞網帳 import wn
    import 文法部件
    p, q = (份整.根(x.lower().split()[-1]) for x in (甲, 乙))
    if p == q:
        return len(甲.split()) == len(乙.split()) == 2 and a != b and (not any((wn.synsets(x.lower().split()[0], 'a') and (not wn.synsets(x.lower().split()[0], 'n')) for x in (甲, 乙))))
    if '動物' in 文法部件.型別(p) and '動物' in 文法部件.型別(q):
        return not (份整._屬(p, q) or 份整._屬(q, p))
    名 = [w for w in (p, q) if wn.synsets(w, 'n') and (not wn.synsets(w, 'a')) and (not 份整._組.get(w))]
    return len(名) == 2 and p != q and (len(甲.split()) == len(乙.split()) == 1) and (not (份整._是人(p) or 份整._是人(q) or 份整._屬(p, q) or 份整._屬(q, p)))

def _小孩們() -> tuple:
    from 集合讀者 import 字表
    return (*字表()['小孩的字'], 'boy', 'girl', 'baby')

def _反面(找, 條: str, 主: str, 物: str, 提過: dict, 種們=()) -> bool:
    from 集合讀者 import 字表
    對 = [set(x) for x in 字表()['反面'] if _剛好兩種(x[0], 物, 提過)]
    問 = 找[5].lower() if 找[0] == '份' and 找[3:5] == [主, 物] else ''
    if 找[0] == '量' and 找[3] in (主, '那裡') and (找[4] in 提過):
        字 = 提過[找[4]].字.lower()
        if any((條 in x and _單(next(iter(x - {條}))) == 字 for x in 對)):
            return True
        問, _, 末 = 字.rpartition(' ')
        if 物 not in 提過 or 末 != _單(提過[物].字.lower()):
            return False
    if not 問 or ((別 := (set(種們) - {條, 問})) and (還有別種(條) or (條 in 字表()['壞了的'] and 別 & {*字表()['壞了的']}))):
        return False
    return {問, 條} in 對 or 問 in 另一半(條)

def _一群(事們, 找, 看, 主, 物, 份):
    from 看表 import 提
    from 集合讀者 import 字表
    提過 = 看.提過
    份 = [[*f[:6], f'{f[6]}/1', *f[7:]] if str(f[6]).isdigit() and any((格 == '值' and re.search('%|percent', w) for 格, _, w in 看.文們(f))) else f for f in 份]
    名 = 提過[物].字 if 物 in 提過 else 物
    整 = [f for f in 事們 if f[0] == '量' and (f[3], f[4]) == (主, 物)]
    號 = {f[5].lower(): _認(f[5], 物, 提過) for f in 份 if f[5] not in ('都', '都不')}
    只問 = False
    種們 = {f[5].lower() for f in 份}
    問條 = 找[5].lower() if 找[0] == '份' else ''
    反 = [] if 問條 in 種們 or (找[3] == '那裡' and any((f[0] == '份' and f[3:5] != [主, 物] for f in 事們))) else [x for x in sorted(種們) if _反面(找, x, 主, 物, 提過, 種們)]
    if 找[0] == '量' and 找[4] in 號.values():
        反 = []
    if 反 and 找[0] == '量' and any((o == 找[4] for f in 事們 for _, o in _帳格(f))):
        raise 分不清(f'{提過[找[4]].字} 有進出，可是沒說原本幾個')
    if 反 and (not (反[0] in 字表()['反面當作'] and any((_單(x.split()[-1]) in _小孩們() for x in 種們)))):
        if (當作 := 字表()['反面當作'].get(反[0])):
            看.記下(當作, f'{名} 只說了 {反[0]} 有幾個，沒提到小孩')
        份 = [f for f in 份 if f[5].lower() == 反[0]]
        號 = {反[0]: 號[反[0]]}
        找 = ['份', 找[1], 找[2], 主, 物, 反[0], 找[-1] if 找[0] == '量' else 找[6], *([] if _非(找) else [['性質', '非']])]
    if 找[0] == '份' and ' '.join((w for w in 找[5].lower().split() if w != 'only')) in 號:
        只問 = 'only' in 找[5].lower().split()
        找 = [*找[:5], ' '.join((w for w in 找[5].split() if w != 'only')), *找[6:]]
    有都 = any((f[5] in ('都', '都不') for f in 份))
    if 找[0] == '份' and 找[3:5] == [主, 物] and (找[5].lower() not in 號) and (not (有都 and 找[5] in ('都', '都不'))) or (只問 and (not 有都)):
        raise 分不清(f'前面沒說過 {找[5]} 的有幾個')
    別 = [f for f in 事們 if f[0] not in ('份', '早於') and f not in 整]
    動整 = [f for f in 別 if (主, 物) in _帳格(f)]
    動份 = [f for f in 別 if any(((主, x) in _帳格(f) for x in 號.values()))]
    問份 = 找[0] == '份' and 找[3:5] == [主, 物] or any(((主, x) in _帳格(找) for x in 號.values()))
    留 = [f for f in 事們 if f not in 份]
    if not 問份 and (not 動份) and (not any((o in 號.values() for f in 別 for _, o in _帳格(f)))):
        return (留, 找)
    外人 = next((p for f in 別 if 主 not in [q for q, _ in _帳格(f)] for p, o in _帳格(f) if o in (物, *號.values()) and p != 主 and (p in 提過) and (not _是名字(提過[p].字))), None)
    if 外人:
        raise 分不清(f'{提過[外人].字} 的 {名} 算不算 {(提過[主].字 if 主 in 提過 else 主)} 的，沒說')
    if 動整:
        raise 分不清(題目沒說(f'拿走或加進來的 {名} 沒說是哪一種'))
    if len(整) != 1:
        raise 分不清(f'{名} 一共有幾個，沒說或說了不只一次')
    V, t = (整[0][6 - 1], 整[0][2])
    if any((int(f[2][1:]) != int(t[1:]) for f in 份)):
        raise 分不清(f'分成幾種是後來才說的，不知道從哪時候的 {名} 算')
    if not re.fullmatch('\\d+(?:/\\d+)?', str(V)):
        raise 分不清(f'{名} 一共有幾個沒說')
    新, n = ([], 0)

    def 加(種, *格):
        nonlocal n
        n += 1
        新.append([種, f'{整[0][1]}.份{n}', t, *格])

    def 開(x, 字):
        提過.setdefault(x, 提(x, 提過[物].類, 字, 0, *([True] if len(提._fields) > 4 else [])))
        return x
    格 = lambda x: f'{主}.{x}@{t}'
    數 = lambda v: str(F(v) * F(V)) if '/' in v else v
    for 條, x in 號.items():
        開(x, f'{條} {名}')
    都 = [f for f in 份 if f[5] in ('都', '都不')]
    餘 = [f for f in 份 if f[6] == '其餘']
    除 = [f for f in 份 if _非(f)]
    if 都:
        兩 = [f for f in 份 if f not in 都]
        if len({f[5] for f in 都}) != len(都) or len(兩) != 2 or 餘 or 除:
            raise 分不清('both 前面要剛好兩種')
        只 = [開(f'{號[f[5].lower()]}·只', f'only {f[5]} {名}') for f in 兩]
        共, 無 = (開(f'{物}·都', f'{名} both'), 開(f'{物}·都不', f'{名} neither'))
        for f in 都:
            加('量', 主, 共 if f[5] == '都' else 無, 數(f[6]))
        for f, x in zip(兩, 只):
            加('加總', 數(f[6]), ['部', 格(x), 格(共)])
        加('加總', V, ['部', *map(格, 只), 格(共), 格(無)])
        換 = {號[f[5].lower()]: [x, 共] for f, x in zip(兩, 只)}
        if any((x in 換 for f in 動份 for _, x in _帳格(f))):
            raise 分不清('兩樣都做的有沒有走，沒說')
    else:
        if len([f for f in 份 if f not in 餘]) > 1 and (not 餘) and (sum((F(數(f[6])) for f in 份 if not f[6].startswith('k'))) > F(V)):
            raise 分不清('加起來超過全部，有重疊沒說')
        部 = list(dict.fromkeys(號.values()))
        for f in 份:
            x = 號[f[5].lower()]
            if f in 餘:
                continue
            if _非(f):
                if len(份) == 2 and len(餘) == 1:
                    加('量', 主, 號[餘[0][5].lower()], 數(f[6]))
                    continue
                if len(份) != 1:
                    raise 分不清('除了幾個以外，又另外分')
                加('量', 主, 開(f'{x}·非', f'{名} not {f[5]}'), 數(f[6]))
                部.append(f'{x}·非')
            else:
                加('量', 主, x, 數(f[6]))
        if len(餘) > 1:
            raise 分不清('The rest 說了兩次')
        講 = [f[5] for f in 份 if f not in 餘 and (not _非(f))]
        if 餘 and (撞 := next(((a, b) for i, a in enumerate(講) for b in 講[i + 1:] if not _不會重疊(a, b)), None)):
            raise 分不清(f'{撞[0]} 和 {撞[1]} 可能重疊，沒說')
        if not 餘 and (not 除) and (not any(('就這幾份' in 性質(f) for f in 份))):
            部.append(開(f'{物}·別的', f'other {名}'))
        加('加總', V, ['部', *map(格, 部)])
        換 = {}
    全 = [x.split('.', 1)[1].split('@')[0] for x in 新[-1][4][1:]]
    if 找[0] == '份':
        x = 號.get(找[5].lower())
        要 = [共] if 找[5] == '都' else [無] if 找[5] == '都不' else 換.get(x, [x])[:1 if 只問 else None]
        if _非(找):
            要 = [y for y in 全 if y not in 要]
        if len(份) > 1 and _非(找) and (not 換) and (len({f[5] for f in 份}) < 2):
            raise 分不清('不知道剩下的是不是都算')
        找 = ['加總', 找[1], 找[2], 找[6], ['部', *(f'{主}.{y}@{找[2]}' for y in 要)]] if len(要) > 1 else ['量', 找[1], 找[2], 主, 要[0], 找[6]]
    elif 找[0] == '量' and 找[3:5] == [主, 物]:
        找 = ['加總', 找[1], 找[2], 找[5], ['部', *(f'{主}.{y}@{找[2]}' for y in 全)]]
    elif 找[0] == '加總' and (主, 物) in _帳格(找):
        格們 = [[z] if z.split('@')[0] != f'{主}.{物}' else [f"{主}.{y}@{z.split('@')[1]}" for y in 全] for z in 找[4][1:]]
        找 = [*找[:4], ['部', *sum(格們, [])]]
    elif (主, 物) in _帳格(找):
        raise 分不清(f'問的是整群 {名}，又跟別人比')
    位 = 留.index(整[0])
    return (留[:位] + 新 + 留[位 + 1:], 找)
