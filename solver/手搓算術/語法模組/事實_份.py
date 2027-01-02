# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
from fractions import Fraction as F
import 事實_容量
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 拿, 登記, 缺一格, 題目沒說
from 基本.換寫 import 單複同形的
from 基本.查 import 字的用處
from 常識.兩半 import 另一半, 成敗相反, 還有別種

def _非(f) -> bool:
    return ['性質', '非'] in f

def _餘(字: str) -> bool:
    return bool(re.match('(?i)the (?:rest|others?|remaining)|all (?:the )?others', 字))

def _帳格(f: list) -> list:
    return 拿(f[0]).帳格(f[3:])

def 一份幾個(份, 要這邊: bool, f, 看) -> str:
    if not str(份[6]).isdigit():
        return ''
    if 要這邊 != _非(份):
        return str(份[6])
    群 = 看.帳.填.get(份[4], 份[4])
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] != '做' and g[1] not in (f[1], 份[1]) and (群 in g[3:]) and ('x' not in g)]
    if len(前) != 1 or 前[0][0] != '量' or (not str(前[0][5]).isdigit()) or (int(前[0][5]) < int(份[6])):
        return ''
    return str(int(前[0][5]) - int(份[6]))

def 幾種合起來(量們, 物, 帳, 看):
    換 = lambda x: 帳.填.get(x, x)
    們 = [(換(g[3]), 換(g[4]), g) for g in 量們]
    if 看 is None or 物 not in 帳.提過 or len(們) < 2 or (len({x[0] for x in 們}) != 1) or (len({x[1] for x in 們}) != len(們)):
        return None
    if any((o == 物 or o not in 帳.提過 or (not re.fullmatch('\\d+', str(g[5]))) or (not 看.算是(物, o)) for _, o, g in 們)):
        return None
    return (們[0][0], str(sum((int(g[5]) for _, _, g in 們))), 們[0][2][1])

def _有些就當沒說幾個(事們: list) -> list:
    沒數 = [f for f in 事們 if f[0] == '份' and re.fullmatch('k\\d+', str(f[6]))]
    if len(沒數) != 1:
        return 事們
    有數 = any((f[0] == '份' and f[3:5] == 沒數[0][3:5] and str(f[6]).isdigit() for f in 事們)) or len([f for f in 事們 if f[0] == '量' and f[3] == 沒數[0][3] and str(f[5]).isdigit()]) > 1
    不算 = lambda f: [x for x in f if not (isinstance(x, list) and x[:2] == ['性質', '就這幾份'])]
    return [不算(f) if f[0] == '份' and f[3:5] == 沒數[0][3:5] else f for f in 事們 if f is not 沒數[0]] if 有數 else 事們

def _沒放進去的(事們: list, 要: list, 看) -> list:
    袋, 物 = 要[3:5]
    if not _非(要) or 要[6] != 'x' or 袋 not in 看.提過 or (看.提過[袋].類 not in ('容器', '地點', '物品')):
        return []
    搬 = [f for f in 事們 if f[0] == '移轉' and 看.同類(物, [f[5]])]
    來 = [f for f in 搬 if f[3] == '外']
    主們 = {f[3] for f in 事們 if f[0] == '量' and 看.同類(物, [f[4]])} | {f[4] for f in 來}
    進 = [f for f in 搬 if f not in 來]
    if len(主們) != 1 or 袋 in 主們 or (not 進) or any(([f[3], f[4]] != [*主們, 袋] for f in 進)) or (len({f[5] for f in 進}) != 1):
        return []
    物 = 進[0][5]
    return ['量', *要[1:3], *主們, 物, 'x']

def 全部和其中一半(事們: list, 要: list, 看) -> tuple:
    原來, 事們 = (事們, _有些就當沒說幾個(事們))
    if 要[0] != '量' or 要[5] != 'x' or 要[4] not in 看.提過 or any((要[4] in f or f[0] == '份' for f in 事們 if f is not 要)):
        return (原來, 要)
    from 常識.兩半 import 另一種
    名 = lambda o: _單(看.叫(o).lower())
    有 = [f for f in 事們 if f[0] == '量' and f[4] in 看.提過 and str(f[5]).isdigit()]
    對 = [(全, 半) for 半 in 有 for 全 in 有 if 全 is not 半 and {半[3], 要[3]} <= {全[3], '那裡'} and (另一種(名(半[4]), 名(全[4])) == 名(要[4]))]
    if len(對) != 1:
        return (原來, 要)
    import 詞形通用
    (全, 半), 多 = (對[0], lambda o: 詞形通用.生(看.叫(o).lower(), 'n', '多'))
    return ([['份', *半[1:3], *全[3:5], 多(半[4]), 半[5]] if f is 半 else f for f in 事們], ['份', *要[1:3], *全[3:5], 多(要[4]), 'x'])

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
            from 集合讀者 import 字表 as 兩樣表
            哪些 = 兩樣表()['兩樣裡的哪些'].get(字.lower(), '都不')
            return (哪些, f"{字}：前面講過的那兩種{('都不是' if 哪些 == '都不' else '')}")
        if 代 == f[3] and 字 and (not _餘(字)):
            return None
        from 讀者寫行 import 字表 as 取分字表
        if 代 == f[4] and 字.lower() in 取分字表()['同一批的字'] and (上 := next((g for g in reversed([g for g in 看.帳.事實 if g[1] != f[1]]) if g[0] == '份'), None)) and any((格 == '依' for 格, _, _ in 看.文們(上))) and (上[1].split('.')[0] != f[1].split('.')[0]):
            return (None, f'{字} 是全部，還是 {上[5]} 的那幾個，分不清')
        if 代 == f[3] and (not 字) and any(_料的量(f, 看)):
            return (f[4], '一塊東西裡有幾成是什麼：說的就是它自己')
        群 = self.哪一群(f, 看.帳, 看)
        同物 = [g for g in 看.帳.事實 if g[1] != f[1] and any((看.帳.填.get(o, o) == f[4] for o in g[3:] if isinstance(o, str)))]
        if not 群 and 代 == f[3] and 同物 and all((g[0] == '份' and 看.帳.填.get(g[3], g[3]) == '那裡' for g in 同物)):
            return ('那裡', '還沒說一共幾個，跟前面那一份一樣')
        if not 群 and 代 == f[3] and (f[4] in 看.帳.提過) and (not any((看.帳.填.get(o, o) == f[4] for g in 看.帳.事實 if g[1] != f[1] for o in ([x for _, x in _帳格(g)] if g[0] != '率' else [x for x in g[3:] if isinstance(x, str)])))):
            return ('那裡', '還沒說一共幾個，也沒說在哪，記在那裡')
        if not 群 and 代 == f[3] and __import__('那是多少').指前面(f):
            return ('那裡', '問的是前面說的那些，沒說誰的')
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
        if 看 is not None:
            位 = lambda g: next((p for 格, p, _ in 看.文們(g) if 格 == '值'), None)
            我 = 位(f)
            前 += [g for g in 帳.事實[len(前) + 1:] if g[0] in ('量', '移轉', '做量') and g[1].split('.')[0] == f[1].split('.')[0] and (我 is not None) and ((他 := 位(g)) is not None) and (他 < 我)]
        換 = lambda x: 帳.填.get(x, x)
        量們 = [(換(g[3]), 換(g[4]), g[1]) for g in 前 if g[0] == '量'][::-1]
        滿 = [(換(p), 換(o), g[1]) for g in 前 for p, o in 事實_容量.當作有(g, 看)] if 看 else []
        量們 = 量們 or 滿
        得 = [(換(g[4]), 換(g[5]), g[1]) for g in 前 if g[0] == '移轉' and g[3] == '外']
        得 = 得 or [(換(g[3]), 換(g[5]), g[1]) for g in 前 if g[0] == '移轉' and g[4] == '外']
        得 = 得 or [(換(g[4]), 換(g[5]), g[1]) for g in 前 if g[0] == '移轉' and 換(g[3]) == '外' and (換(g[4]) in 帳.提過)]
        放 = [] if 得 else [(換(g[4]), 換(g[5]), g[1]) for g in 前 if g[0] == '移轉' and 換(g[5]) == 換(物) and (換(g[4]) in 帳.提過) and (換(g[3]) in 帳.提過)]
        得 = 得 or (放 if len(放) == 1 else [])
        量們 = 量們 or (得 if len(得) == 1 else [])
        做 = [(換(g[3]), o, g[1]) for g in 前 if g[0] == '做量' and (o := 做的東西(g, 帳.提過))]
        量們 = 量們 or (做 if len(做) == 1 else [])
        上 = next((g for g in reversed(前) if g[0] == '份'), None)
        if 看 is not None and 物 in 帳.提過 and (not any((x[1] == 物 for x in 量們))) and (裡 := 上一份(物, [[*g[:3], 換(g[3]), 換(g[4]), *g[5:]] for g in 前 if g[0] == '份'], 帳.提過)) and (裡群 := self.哪一群(裡[0], 帳, 看)):
            return (裡群[0], 物, 裡[0][1])
        if 物 not in 線:
            同 = [x for x in 量們 if x[1] == 物]
            if not 同 and 上 and (上群 := self.哪一群(上, 帳, 看)) and (上群[1] != 物):
                return None
        elif 上 and (_餘(線[物]) or not 線[物]):
            主, 物 = (帳.填.get(上[3], 上[3]), 帳.填.get(上[4], 上[4]))
            return self.哪一群(上, 帳, 看) or ((主, 物, 上[1]) if 主 in {*帳.提過, '那裡'} and 物 in 帳.提過 else None)
        else:
            同 = [x for x in 量們 if x[1] in 帳.提過 and (帳.提過[x[1]].多 or (單複同形的(帳.提過[x[1]].字.split()[-1]) and (not any((g[1] == x[2] and g[5:6] == ['1'] for g in 前)))))]
            是 = next((o for o, d in 帳.提過.items() if _單(d.字.lower()) == _單(str(f[5]).lower())), None) if _餘(線[物]) and 看 is not None else None
            if 是 and len((大 := [x for x in 同 if x[1] != 是 and 看.算是(x[1], 是)])) == 1:
                同 = 大
            elif _餘(線[物]) and 同 and (看 is not None) and (大 := [x for x in 同[1:] if x[1] != 同[0][1] and 看.算是(x[1], 同[0][1])]):
                同 = 大[:1]
            elif _餘(線[物]) and 同:
                名 = lambda x: 帳.提過[x[1]].字.lower()
                小 = ' ' in 名(同[0])
                同 = [x for x in 同 if 名(同[0]).endswith(' ' + 名(x)) and (x[0] == 同[0][0] or '那裡' in (x[0], 同[0][0]))] if 小 else 同[:1]
        誰 = 帳.填.get(f[3], f[3])
        if 誰 in 帳.提過:
            同 = [x for x in 同 if x[0] == 誰] or (同 if 物 in 線 and 看 is not None and 同 and 只是動手的([*f[:4], 同[0][1], *f[5:]], 看) else [])
        if not 同 and 物 in {*線, *(g[5] for g in 前 if g[0] == '率')}:
            底們 = {換(g[4]): (換(g[3]), g[1]) for g in 前 if g[0] == '量'}
            同 = [(底們[換(g[4])][0], 換(g[5]), g[1]) for g in 前 if g[0] == '率' and 換(g[4]) in 底們 and (換(g[5]) in 帳.提過) and (換(g[5]) == 物 or (物 in 線 and ' ' not in 帳.提過[換(g[5])].字))][-1:]
        if not 同 and (小 := 幾種合起來([g for g in 前 if g[0] == '量'], 物, 帳, 看)):
            return (小[0], 物, 小[2])
        return 同[0] if len({x[:2] for x in 同}) == 1 else None

    def 換問句(self, 問句):
        if (m := re.fullmatch('What is the ([a-z]+) count(?: if no other (?:colou?rs|kinds) (?:occur|appear|are present))?\\?', 問句)) and 說的是樣子({m[1]}):
            return [f'x are {m[1]}.']
        m = re.fullmatch("How many ((?:of the |of them)?(?:[a-z]+(?: [a-z]+)??)?) (do not|don't|did not|didn't|do|like|play|have|live|study|are|were) (.+)\\?", 問句)
        return ['x ' + ' '.join((m[1], m[2].replace("n't", ' not'), m[3])) + '.'] if m else []

    def 變成(self, f, 看):
        import 事實_容量
        import 那是多少
        if 看.問 and 那是多少.指前面(f) and (那是多少.換過來(f, 看) is None):
            return [['量', *f[1:3], '那裡' if str(f[3]).startswith('空') else f[3], f[4], 'x']]
        return _整塊多重(f, 看) or 事實_容量.佔位的(f, 看)

    def 整理(self, 事們, 要, 看):
        if 拿('全是').接手(要, 事們, 看):
            return (事們, 要)
        要 = _說的就是那幾種(事們, 要, 看)
        if 要[0] != '份' and '份' not in {f[0] for f in 事們}:
            return (事們, 要)
        事們 = _有些就當沒說幾個(事們)
        事們 = [_全部那一份(f, 看) for f in 事們]
        import 事實_目標
        import 幾種加起來
        事們, 要 = 幾種加起來.每份裡的一種(事們, 要, 看)
        事們 = _同一堆(事們, 看)
        事們, 要 = 幾種加起來.樣子就是那種(事們, 要, 看)
        事們 = _待著就在那裡(事們, 要, 看)
        事們, 要 = _好壞的說法(事們, 要, 看)
        import 弄完的樣子
        事們, 要 = 弄完的樣子.走掉的樣子(事們, 要, 看)
        import 事實_結果
        if (要[0] == '份' or any((f[0] == '份' and str(f[6]) == '其餘' for f in 事們))) and 事實_結果.項們(要, 看):
            return ([f for f in 事們 if not (f[0] == '份' and str(f[6]) == '其餘')], 要)
        if '份' not in {要[0], *(f[0] for f in 事們)}:
            return (事們, 要)
        事們, 要 = _做完的也是一份(事們, 要, 看)
        事們 = _幾種在做就是一份(事們, 要, 看)
        事們 = _其餘都不是(事們, 看)
        if (數的 := _數出來的那群(事們, 看)):
            那一份另外用(數的, 要, 看)
        elif 要[0] == '量':
            事們 = 那一份另外用(事們, 要, 看)
        import 那是多少
        if 那是多少.指前面(要) and (多少 := 那是多少.換過來(要, 看)):
            return ([['量', f'{要[1]}那', 't0', '那裡', 要[4], 多少]], ['量', *要[1:3], '那裡', 要[4], 'x'])
        if (書 := 事實_目標.還沒讀的(要, 事們, 看)):
            return 書
        from 集合讀者 import 字表
        事們 = [_總數在後面(f, 事們, 看.提過) for f in 事們]
        if 要[0] == '份' and _非(要):
            事們 = _做了沒做的一份(事們, 要, 看)
        事們, 要 = _好幾種一起做(事們, 要, 看)
        份們 = [f for f in 事們 if f[0] == '份']
        for f in 份們:
            處 = 看.提過[f[3]].字.lower().split()[-1:] if f[3] in 看.提過 and 看.提過[f[3]].類 != '人' else []
            if 處 and (not any((h[0] == '量' and h[3:5] == f[3:5] for h in 事們))) and (上 := next((g for g in 份們 if g[1] != f[1] and g[4] == f[4] and (看.原形(處[0]) in {看.原形(w) for w in str(g[5]).lower().split()})), None)):
                raise 分不清(f'{f[5]} 說的是 {上[5]} 的那一份裡的，還不會接著分')
        事們, 走光 = _拿走的就是那一份(事們, 份們, 看)
        if '剩下' in 看.問法 and (壞 := next((f for f in 份們 if f[5].lower() in 字表()['壞了的'] and f[1] not in 走光 and ((f[3], f[4]) in _帳格(要) or (f[3] == '那裡' and f[4] in {o for _, o in _帳格(要)}))), None)):
            raise 分不清(f'{壞[5]} 的還算不算剩下的，沒說')
        事們, 份們, 要 = _走的都不在了(事們, 份們, 走光, 要, 看)
        群們 = dict.fromkeys(((f[3], f[4]) for f in 份們))
        要 = _換成同一句話(_剩的是沒做的(_另一半裡沒有的(要, 份們, 看), 份們, 看), 份們, 看)
        事們, 要 = _群在別處(*_買來的那群(事們, 群們, 要, 看), 看.提過)
        事們, 要 = _分了再分(事們, [f for f in 事們 if f[0] == '份'], 要, 看)
        份們 = [f for f in 事們 if f[0] == '份']
        群們 = dict.fromkeys(((f[3], f[4]) for f in 份們))
        事們, 份們, 要 = _兩種都不是(事們, 份們, 要, 看)
        if 要[0] == '份' and (not any((f[0] == '量' for f in 事們))):
            import 弄完的樣子
            事們, 要 = 弄完的樣子.整理(事們, 要, 看)
            if 要[0] == '量':
                return (事們, 要)
        群們 = dict.fromkeys(((f[3], f[4]) for f in 份們))
        事們 = [_也是一份(f, 份們, 群們, 看) for f in 事們]
        事們 = _盒外的也在那群(事們, 群們, 看)
        事們 = _說了兩次定全部(事們, 群們, 看)
        事們 = _其餘幾個定全部(事們, 群們, 看)
        事們 = _兩半湊全部(事們, 群們, 要, 看)
        份們 = [f for f in 事們 if f[0] == '份']
        if 要[0] == '量' and 要[3] == '那裡' and (len(群們) == 1) and ((群 := next(iter(群們)))[0] != '那裡') and ({f[3] for f in 事們 if f[0] == '量' and f[4] == 群[1]} <= {群[0]}) and (要[4] in {_認(f[5], 群[1], 看.提過) for f in 份們 if f[5] not in ('都', '都不')}) and (not any((格 == ('那裡', 要[4]) for f in 事們 for 格 in _帳格(f)))):
            看.記下(群[0], 'how many are there：只講過這一群')
            要 = [*要[:3], 群[0], *要[4:]]
        if (主們 := _每一處都說了(事們, 份們, 群們, 要, 看)):
            看.記下('、'.join((看.叫(h) for h in 主們)), 'how many are there：講過的每一處都說了這種有幾個，加起來')
            部 = []
            for 主 in 主們:
                事們, 找 = _一群([*事們], [*要[:3], 主, *要[4:]], 看, 主, next(iter(群們))[1], [f for f in 份們 if f[3] == 主])
                部.append(f'{主}.{找[4]}@{找[2]}')
            return (事們, ['加總', *要[1:3], 'x', ['部', *部]])
        if (合 := _好幾群合起來(事們, 份們, 群們, 要, 看)):
            return 合
        for 主, 物 in 群們:
            事們, 份們 = _比出來的也是一份(事們, 份們, 主, 物, 要, 看)
            if (漏 := _只在比較裡(事們, [f for f in 份們 if (f[3], f[4]) == (主, 物)], 物, 看.提過)):
                raise 分不清(f'{漏} 也是分出來的一種，只說了跟別種差多少，The rest 還不會把它扣掉')
            事們, 要 = _一群([*事們], 要, 看, 主, 物, [f for f in 份們 if (f[3], f[4]) == (主, 物)])
        if 要[0] == '份' and (手上 := _沒放進去的(事們, 要, 看)):
            return (事們, 手上)
        if 要[0] == '份':
            raise 分不清(f'前面沒說過 {要[5]} 的有幾個')
        return (事們, 要)

    def 沒算到(self, f, 要, 看):
        if f[1] in getattr(看, '弄完了', ()):
            return None
        if (剩 := next((g for g in 看.事們 if g[0] == '量' and g[1] != 要[1] and (g[1] in 看.源們) and (看.角色(g).split('·')[0] == '剩下') and (g[2] == f[2]) and (g[3:5] == f[3:5]) and ('x' not in map(str, g))), None)) and 要[0] == '量' and (要[3:5] == f[3:5]) and any((g[0] == '量' and g[1] != 剩[1] and (g[3:5] == f[3:5]) and re.fullmatch('k\\d+', str(g[5])) for g in 看.事們)):
            return f'剩 {剩[5]} 個是還沒 {f[5]} 的，倒推還不會'
        import 占位讀者
        import 集合讀者
        if 要[0] == '裝載' and 要[4] == f[4] and (f[5].lower() in 集合讀者.字表()['壞了的']) and (f[5].lower() not in 占位讀者._表['佔了']):
            return f'{f[5]} 的那幾個 {看.叫(f[4])} 算不算空的，沒說'
        import 事實_率
        if any((g[1] == f'{f[1]}裡空' for g in 看.出 or ())):
            return None
        幾個 = [int(g[5]) for g in (看.換(h, 看.帳.填) for h in 看.帳.事實) if g[0] == '量' and g[4] == f[4] and str(g[5]).isdigit()]
        其餘扣過 = str(f[6]).isdigit() and len(幾個) > 1 and (max(幾個) - int(f[6]) in 幾個)
        if not 其餘扣過 and (f[5].lower() in 占位讀者._表['空的'] or 看.原形(f[5].lower()) in 事實_率._倒空字()) and any((g[0] == '率' and f[4] in g[3:5] for g in 看.帳.事實)) and (not any((o == f[4] for _, o in 看.帳格(要)))):
            return f'{看.叫(f[4])} 有 {f[6]} 個是 {f[5]} 的，裡面的還不會扣'
        主們 = {看.換(g[3], 看.帳.填) for g in 看.帳.事實 if g[0] == '量' and g[1] != 要[1] and (g[3] != '外')}
        if 要[0] == '量' and f[5].lower() in 集合讀者.字表()['壞了的'] and any((g[0] == '率' and (f[4] == g[4] and 要[4] == g[5] or (f[4] == g[5] == 要[4] and len(主們) > 1 and (看.換(要[3], 看.帳.填) in 主們))) for g in 看.帳.事實)):
            return 題目沒說(f'{f[5]} 的那 {f[6]} 個 {看.叫(f[4])} 是哪幾個、裡面的還算不算，沒說')
        return None

def _同料(甲: str, 乙: str) -> bool:
    return [_單(w) for w in str(甲).lower().split()] == [_單(w) for w in str(乙).lower().split()]

def _料的量(f, 看) -> tuple:
    import 換成問的單位
    料們, 整們 = ([], [])
    for g in (看.換(h, 看.帳.填) for h in 看.帳.事實 if h[0] in ('量', '裝載', '量值') and h[1] != f[1]) if f[4] in 看.提過 and (not 看.問) and (str(f[6]).count('/') == 1) else ():
        if not re.fullmatch('\\d+(?:[./]\\d+)?', (幾 := str(g[7] if g[0] == '量值' else g[5]))):
            continue
        單, 質 = 換成問的單位.單和質(str(g[6]).strip('"') if g[0] == '量值' else 看.叫(g[4]))
        if 單 and (g[3] == f[4] and (not 質 or _同料(質, f[5])) or _同料(質, 看.叫(f[4]))):
            (料們 if 質 and _同料(質, f[5]) else 整們).append((F(幾), 單, g[3]))
    return (料們, 整們)

def _整塊多重(f, 看) -> list:
    import 換成問的單位
    料們, 整們 = _料的量(f, 看)
    if f[3] not in (f[4], '那裡') or len(料們) + len(整們) != 1:
        return []
    (幾, 單, 處), 質 = ((料們 or 整們)[0], '' if 料們 else str(f[5]).lower())
    值 = str(幾 / F(f[6]) if 料們 else 幾 * F(f[6]))
    問滿 = {h[4] for h in 看.帳.事實 if h[0] == '裝載' and h[-1] == 'x'}
    叫 = {o: 換成問的單位.單和質(看.叫(o)) for o in 看.提過}
    出 = [['裝載' if o in 問滿 else '量', f'{f[1]}整{i}', f[2], 處, o, 值] for i, o in enumerate((o for o, (u, c) in 叫.items() if u == 單 and (_同料(c, 質) if 質 else not c)))]
    出 += [['量', f'{f[1]}整塊{i}', f[2], '那裡', o, 值] for i, o in enumerate((o for o, (u, c) in 叫.items() if 料們 and u == 單 and _同料(c, 看.叫(f[4]))))]
    出 += [['量值', f'{f[1]}整重', f[2], f[4], '無', '重', 單, 值]] if 料們 else []
    for g in 出:
        看.抄來源(f, g, {'量': '持有', '裝載': '也許滿'}.get(g[0], '是多少'))
    return 出

def _同一堆(事們: list, 看) -> list:
    名 = lambda o: 看.提過[o].字.lower() if o in 看.提過 else ''
    句 = lambda g: int(m[1]) if (m := re.match('S(\\d+)', g[1])) else 0
    有 = [(f, p, o) for f in 事們 if f[0] in ('量', '裝載', '移轉') and 'x' not in f for p, o in ([(f[4], f[5])] if f[0] == '移轉' else [(f[3], f[4])])]
    出 = []
    for f in 事們:
        if f[0] == '份' and f[4] in 看.提過 and (not any((o == f[4] for _, _, o in 有))):
            頭 = {(p, o) for g, p, o in 有 if 名(o).endswith(' ' + _單(名(f[4]))) and 句(g) < 句(f) and (f[5].strip('"').lower() not in 名(o).split())}
            if len(頭) == 1 and len({o for _, _, o in 有 if _單(名(o).split(' ')[-1]) == _單(名(f[4]))}) == 1:
                主, 物 = 頭.pop()
                f = [*f[:3], 主 if f[3] == '那裡' else f[3], 物, *f[5:]]
        出.append(f)
    for f in [x for x in 出 if x[0] == '份']:
        群 = f[3:5]
        放 = [g for g in 出 if g[0] == '移轉' and [g[4], g[5]] == 群 and (句(g) < 句(f))]
        if len(放) == 1 and str(放[0][6]).isdigit() and (not any((g[0] in ('量', '裝載') and g[3:5] == 群 or (g[0] in ('移轉', '取分') and g is not 放[0] and (群[1] in g[3:7])) for g in 出))):
            出[出.index(放[0])] = ['量', *放[0][1:3], *群, 放[0][6]]
    return 出

def _盒外的也在那群(事們: list, 群們, 看) -> list:
    import 事實_量
    for 主, 物 in 群們:
        有 = {o for g in 事們 if g[0] == '量' and g[3] == 主 for o in [g[4]]}
        細 = [o for o in 事實_量.盒外的也算(主, 物, 有, 看) if o != 物]
        if not 細 and (not any((拿(g[0]).搬東西 for g in 事們))):
            樣們 = {str(g[5]).lower() for g in 事們 if g[0] == '份'}
            細 = [o for o in 有 if o != 物 and o in 看.提過 and (' of ' not in 看.叫(o)) and 看.叫(o).lower().endswith(' ' + 看.叫(物).lower()) and (not {*看.叫(o).lower().split()[:-1]} & 樣們)]
        合 = [g for g in 事們 if g[0] == '量' and g[3] == 主 and (g[4] in (物, *細))]
        if 細 and len(合) == len(細) + 1 and all((re.fullmatch('\\d+', str(g[5])) for g in 合)):
            全 = next((g for g in 合 if g[4] == 物))
            事們 = [[*g[:5], str(sum((int(x[5]) for x in 合))), *g[6:]] if g is 全 else g for g in 事們 if g is 全 or g not in 合]
    return 事們

def 做這條的(條: str, 人: str) -> bool:
    from 概念 import 群和份
    return 群和份.做這條的(條, 人)

def 上一份(物: str, 份們, 提過) -> tuple:
    名 = 提過[物].字.lower() if 物 in 提過 else ''
    們 = [g for g in 份們 if 名 and g[4] != 物 and (g[4] in 提過) and (not _非(g)) and (名 in (f'{str(g[5]).lower()} {提過[g[4]].字.lower()}', _單(str(g[5]).lower())) or 做這條的(str(g[5]), 名))]
    if len(們) == 1:
        return (們[0], False)
    另 = [g for g in 份們 if 名 and g[4] != 物 and (g[4] in 提過) and (not _非(g)) and (名 in {x for 半 in _另外那半(str(g[5]).lower()) for x in (半, f'{半} {提過[g[4]].字.lower()}')}) and _剛好兩種(str(g[5]).lower(), g[4], 提過)] if not 們 else []
    return (另[0], True) if len(另) == 1 else ()

def _指那一份(f, 份們, 看):
    物 = next((字.lower() for 格, _, 字 in 看.文們(f) if 格 == '物'), '') if f[1] in 看.源們 else ''
    if 物.split()[:1] not in (['these'], ['those']):
        return None
    句 = lambda g: int(re.match('S(\\d+)', g[1])[1])
    位 = lambda g: next((p for 格, p, _ in 看.文們(g) if 格 == '值'), 0) if g[1] in 看.源們 else 0
    前 = [g for g in 份們 if g is not f and g[3:5] == f[3:5] and re.match('S\\d+', g[1]) and (句(f) - 句(g) == 1 or (句(f) == 句(g) and 位(g) < 位(f)))]
    return 前[0] if len(前) == 1 and (not _非(前[0])) else None

def _另外那半(條: str) -> set:
    from 集合讀者 import 字表
    return {_單(x) for x in (*另一半(條), *(y for 對 in 字表()['反面'] if 條 in 對 for y in 對 if y != 條))}

def _分了再分(事們, 份們, 要, 看) -> tuple:
    提過 = 看.提過
    for f in 份們:
        if (指 := _指那一份(f, 份們, 看)):
            裡 = _認(指[5], 指[4], 提過)
            提過.setdefault(裡, 看.提過[f[4]]._replace(號=裡, 字=f'{指[5]} {看.叫(指[4])}'))
            問 = _換成同一句話(要, [f], 看)
            if 問[0] == '份' and 問[3:5] == f[3:5] and (_原(問[5]) == _原(f[5])):
                if _非(問):
                    raise 分不清(f'不是 {f[5]} 的，算不算 {指[5]} 以外的那些，沒說')
                要 = [*問[:4], 裡, *問[5:]]
            新 = [*f[:4], 裡, *f[5:]]
            看.抄來源(f, 新, '佔一份')
            事們, 份們 = ([新 if x is f else x for x in 們] for 們 in (事們, 份們))
            f = 新
        g, 對面 = 上一份(f[4], [x for x in 份們 if x is not f], 提過) or (None, False)
        if g is None or f[3] != g[3] or any((x is not f and x[4] == f[4] and (x[0] in ('份', '量')) for x in 事們)):
            continue
        全 = [x for x in 事們 if x[0] == '量' and x[3:5] == g[3:5] and str(x[5]).isdigit()]
        動 = [x for x in 事們 if x[0] not in ('份', '早於', '做', '量') and any((p == g[3] and o in (f[4], g[4]) for p, o in _帳格(x)))]
        問 = _換成同一句話(要, [f], 看)
        if 問[0] in ('份', '量') and 問[4] != f[4] or 問[0] not in ('份', '量'):
            事們 = [x for x in 事們 if x is not f]
            continue
        if 動:
            raise 分不清(f'{提過[f[4]].字} 中間有進出，不知道分的是哪時候的')
        n = F(g[6]) if str(g[6]).isdigit() else F(g[6]) * F(全[0][5]) if len(全) == 1 and re.fullmatch('\\d+/\\d+', str(g[6])) else None
        n = None if n is None or (對面 and len(全) != 1) else F(全[0][5]) - n if 對面 else n
        if n is None:
            raise 分不清(f'{提過[f[4]].字} 有幾個不知道')
        if n.denominator != 1:
            raise 分不清(f'{提過[f[4]].字} 湊不成整數個')
        一份 = ['量', f'{g[1]}裡', f[2], f[3], f[4], str(n)]
        看.抄來源(g, 一份, '持有')
        return ([一份, *(x for x in 事們 if x is not g and x not in 全)], 問)
    return (事們, 要)

def _做完的也是一份(事們, 要, 看) -> tuple:
    份們 = [f for f in 事們 if f[0] == '份']
    if len({(f[3], f[4]) for f in 份們}) != 1 or any((f[0] in ('量', '移轉', '取分') and 份們[0][4] in f[3:6] and ('x' not in map(str, f)) and str(f[-1]).isdigit() for f in 事們)):
        return (事們, 要)
    主, 物, 頭 = (*份們[0][3:5], lambda 條: 看.原形(str(條).strip('"').lower().split()[0]))
    同 = lambda f: next((g for g in 份們 if 頭(g[5]) == 頭(f[4])), None) if f[0] == '做量' and f[3] in ('外', '那裡') and (做的東西(f, 看.提過) == 物) else None
    新 = [['份', *f[1:3], 主, 物, g[5], f[6]] if str(f[-1]).isdigit() and (g := 同(f)) else f for f in 事們]
    開頭 = 要[0] == '做量' and 要[3] in ('外', '那裡') and (做的東西(要, 看.提過) == 物) and 頭(要[4]) or (要[0] == '移轉' and '外' in 要[3:5] and (要[5] == 物) and 看.動詞(要))
    if 開頭 in __import__('讀者寫行').字表()['一開始都做了'] and 'x' == str(要[-1]) and (not any((頭(g[5]) == 開頭 for g in 份們))):
        看.記下(主, '一開始的就是全部')
        要 = ['量', *要[1:3], 主, 物, 'x']
    if 要[0] == '份' and (g := next((g for g in 份們 if 頭(g[5]) == 頭(要[5]) and 頭(要[5]) == str(要[5]).lower()), None)):
        要 = [*要[:5], g[5], *要[6:]]
    return (新, 要)

def _幾種在做就是一份(事們, 要, 看) -> list:
    if 要[0] != '份' or 要[4] not in 看.提過 or re.fullmatch('k\\d+', str(要[6])):
        return 事們
    import 是誰的
    頭 = lambda x: 看.原形(str(x).strip('"').lower().split()[0])
    整 = [f for f in 事們 if f[0] == '量' and f[4] == 要[4] and str(f[5]).isdigit()]
    物們 = {f[1]: 做的東西(f, 看.提過) if f[0] == '做量' else f[5] if f[0] == '移轉' else f[4] for f in 事們}
    是 = lambda f: f[0] == '做量' and f[3] in ('外', '那裡') and (頭(f[4]) == 頭(要[5])) or (f[0] == '份' and (not _非(f)) and (頭(f[5]) == 頭(要[5]))) or (f[0] == '移轉' and 整 and (f[3:5] == [整[0][3], '外']) and (頭(看.動詞(f)) == 頭(要[5])))
    做 = [f for f in 事們 if 是(f)]
    if len(整) != 1 or not 做 or len(事們) != len(做) + 1 or (not all((str(f[6]).isdigit() and 物們[f[1]] in 看.提過 for f in 做))):
        return 事們
    if len({f[1] if f[0] == '移轉' else 物們[f[1]] for f in 做}) != len(做) or not all((f[0] == '移轉' if 物們[f[1]] == 要[4] else 是誰的.算在裡面(物們[f[1]], 要[4], 看.提過) for f in 做)):
        return 事們
    共 = sum((int(f[6]) for f in 做))
    if 共 > int(整[0][5]):
        return 事們
    看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in 做)}
    return [整[0], ['份', 做[0][1], 整[0][2], *整[0][3:5], 要[5], str(共)]]

def _數出來的那群(事們, 看) -> list:
    份們 = [f for f in 事們 if f[0] == '份']
    if len({(*f[3:5],) for f in 份們}) != 1:
        return []
    主, 物 = 份們[0][3:5]
    是 = lambda f: f[0] == '移轉' and [*f[3:6]] == ['外', 主, 物] and str(f[6]).isdigit() or (f[0] == '做量' and 看.帳.填.get(f[3], f[3]) == 主 and (做的東西(f, 看.提過) == 物) and str(f[6]).isdigit())
    們 = [f for f in 事們 if 是(f)]
    if len(們) != 1 or any((f is not 們[0] and f[0] not in ('份', '做') and ((主, 物) in _帳格(f)) for f in 事們)):
        return []
    return [['量', *f[1:3], 主, 物, f[6]] if f is 們[0] else f for f in 事們]

def 那一份另外用(事們, 要, 看) -> list:
    if not any((f[0] == '份' for f in 看.帳.事實)):
        return 事們
    份們 = [f for f in 事們 if f[0] == '份'] or [f for f in (看.換(g, 看.帳.填) for g in 看.帳.事實) if f[0] == '份' and f[1] != 要[1]]
    用到 = {str(o) for x in [*事們, *([要] if 要[0] == '率' else [])] if x[0] not in ('份', '早於', '做', '量') or (x[0] == '量' and (not str(x[5]).isdigit())) for o in x[3:6] if isinstance(o, str) and o in 看.提過}
    for o in sorted(用到):
        g, 對面 = 上一份(o, 份們, 看.提過) or (None, False)
        if g is None or g[4] in 用到 or g[4] in 要[3:6] or (sum((x[3:5] == g[3:5] for x in 份們)) != 1):
            continue
        全 = [x for x in 事們 if x[0] == '量' and x[3:5] == g[3:5] and str(x[5]).isdigit()]
        數過 = [] if 全 else [x for x in 事們 if x[0] == '做量' and x[3] == g[3] and (_單(str(x[5]).lower()) == _單(看.叫(g[4]).lower())) and str(x[6]).isdigit()]
        全 = 全 or 數過
        if 全 and any((x[0] == '量' and x[4] == o and str(x[5]).isdigit() for x in 事們)):
            return [x for x in 事們 if x[1] not in {y[1] for y in (g, *全)}]
        if len(全) == 1 and re.fullmatch('\\d+(?:/\\d+)?', str(g[6])):
            原 = next((字 for f in 看.帳.事實 for 格, _, 字 in (看.文們(f) if f[1] in 看.源們 else ()) if 格 == '物' and _單(字.lower()) == _單(看.叫(o).lower())), 看.叫(o))
            from 語形 import 構詞
            頭 = 原.split()[-1]
            原 = 原 if _單(頭) != 頭 else 原[:-len(頭)] + 構詞.複數(頭)
            誰 = 看.叫(g[3]) if g[3] in 看.提過 and g[3] != '那裡' and (not 數過 or any((o in x[4:6] and x[3] == g[3] for x in 事們 if x[0] in ('裝載', '移轉')))) else ''
            誰 = 誰 if 誰[:1].isupper() else 誰 and f'the {誰}'
            問, 說 = (f'How many {原} does {誰} have?', f'{誰[:1].upper()}{誰[1:]} has {{}} {原}.') if 誰 else (f'How many {原} are there?', f'There are {{}} {原}.')
            n = F(g[6]) * (1 if str(g[6]).isdigit() else int(全[0][5 if 全[0][0] == '量' else 6]))
            n = int(全[0][5 if 全[0][0] == '量' else 6]) - n if 對面 else n
            if n.denominator != 1 or n < 0:
                raise 分不清(f'{原} 湊不成整數個')
            raise 分不清(缺一格(f'{原} 有幾個沒說', 已知=str(n), 問=問, 說=說, 說完=max((int(re.match('S(\\d+)', x[1])[1]) for x in (g, *全) if re.match('S\\d+', x[1]))) + 1))
    return 事們

def _通稱() -> frozenset:
    import 份與整體
    return frozenset(份與整體._集['通稱'])

def 是通稱(字: str) -> bool:
    return _單(字.lower()) in _通稱()

def _是人群(o: str, 看) -> bool:
    import 文法部件
    return 看.提過[o].類 == '人' or 文法部件._是人(_單(看.叫(o).lower().split()[-1])) is True

def _問幾個做這件事(要, 看, 份們=()):
    if 要[0] == '份' and 要[6] == 'x':
        return (要[5], 要[4], _非(要))
    if 要[0] == '量' and 要[5] == 'x' and (要[3] in 看.提過) and (len((條們 := {str(f[5]) for f in 份們 if _說在那裡(f[5], 要[3], 看)})) == 1):
        return (條們.pop(), 要[4], False)
    代 = lambda 字: next((x.號 for x in 看.提過.values() if _單(x.字.lower()) == _單(字.lower())), '')
    if 要[0] == '做量' and 要[3] in ('外', '那裡') and (要[6] == 'x'):
        return (要[4].replace('·', ' '), 代(要[5].replace('·', ' ')), False)
    if 要[0] == '移轉' and 要[3] == '外' and (要[4] in 看.提過) and (要[6] == 'x'):
        return (f'{看.動詞(要)} the {看.叫(要[4])}', 要[5], False)
    if 要[0] == '做' and 要[3] in 看.提過 and (要[5] in 看.提過) and ('x' in str(性質(要).get('沒做的', ''))):
        return (f'{str(要[4]).strip(chr(34))} the {看.叫(要[3])}', 要[5], True)
    return None

def _說在那裡(條: str, 處: str, 看) -> bool:
    return re.fullmatch(f'(?i)(?:in|on|at|from|inside|outside) (?:the |a |an |his |her |their )?(?:[a-z-]+ )?{re.escape(看.叫(處))}s?', str(條)) is not None

def _每一處都說了(事們, 份們, 群們, 要, 看) -> list:
    物們 = {物 for _, 物 in 群們}
    if 要[0] != '量' or 要[3] != '那裡' or len(群們) < 2 or (len(物們) != 1) or any((主 == '那裡' or 主 not in 看.提過 for 主, _ in 群們)):
        return []
    物, = 物們
    處們 = {f[3] for f in 事們 if f[0] == '量' and f[4] == 物}
    說了 = {f[3] for f in 份們 if f[5] not in ('都', '都不') and _認(f[5], 物, 看.提過) == 要[4]}
    if 要[4] == 物 or 處們 != 說了 or 說了 != {主 for 主, _ in 群們} or any((f[0] == '移轉' and 物 in f[5:6] for f in 事們)):
        return []
    return list(dict.fromkeys((主 for 主, _ in 群們)))

def _好幾群合起來(事們, 份們, 群們, 要, 看):
    import 是誰的
    問 = _問幾個做這件事(要, 看, 份們)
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

def _成數和個數(事們, 份們, 主, 物, 看) -> list:
    分, 個 = ([f for f in 份們 if re.fullmatch(式, str(f[6]))] for 式 in ('\\d+/\\d+', '\\d+'))
    if len(分) != 1 or len(個) != 1 or _原(分[0][5]) != _原(個[0][5]) or (not 0 < F(分[0][6]) <= 1) or (F(分[0][6]) == 1 and _非(分[0]) != _非(個[0])):
        return 事們
    全 = F(個[0][6]) / (F(分[0][6]) if _非(分[0]) == _非(個[0]) else 1 - F(分[0][6]))
    if 全.denominator != 1:
        raise 分不清(f'{個[0][6]} 和 {分[0][6]} 湊不成整數個 {看.叫(物)}')
    return [['量', f'{分[0][1]}全', 分[0][2], 主, 物, str(全)], *事們]

def _說了兩次定全部(事們, 群們, 看) -> list:
    for 主, 物 in 群們:
        整 = [f for f in 事們 if f[0] == '量' and f[3:5] == [主, 物]]
        份們 = [f for f in 事們 if f[0] == '份' and f[3:5] == [主, 物]]
        對 = [(分, 個) for 分 in 份們 for 個 in 份們 if re.fullmatch('\\d+/\\d+', str(分[6])) and str(個[6]).isdigit() and (_原(分[5]) == _原(個[5])) and (_非(分) == _非(個)) and (0 < F(分[6]) <= 1)]
        if len(整) > 1 or (整 and (not re.fullmatch('k\\d+', str(整[0][5])))) or len(對) != 1:
            continue
        (分, 個), 全 = (對[0], F(對[0][1][6]) / F(對[0][0][6]))
        if 全.denominator != 1:
            raise 分不清(f'{個[6]} 和 {分[6]} 湊不成整數個 {看.叫(物)}')
        新 = [*整[0][:5], str(全), *整[0][6:]] if 整 else ['量', f'{個[1]}全', 個[2], 主, 物, str(全)]
        if not 整:
            看.抄來源(個, 新, '持有')
        事們 = [新, *(f for f in 事們 if f is not 分 and f not in 整)]
    return 事們

def _其餘幾個定全部(事們, 群們, 看) -> list:
    for 主, 物 in 群們:
        份們 = [f for f in 事們 if f[0] == '份' and f[3:5] == [主, 物]]
        餘 = [f for f in 份們 if '就這幾份' in 性質(f) and str(f[6]).isdigit()]
        成 = [f for f in 份們 if f not in 餘]
        整 = [f for f in 事們 if f[0] == '量' and f[3:5] == [主, 物]]
        if len(餘) != 1 or not 成 or any((_非(f) or not re.fullmatch('\\d+/\\d+', str(f[6])) for f in 份們 if f not in 餘)) or (len(整) > 1) or any((not re.fullmatch('k\\d+', str(f[5])) for f in 整)):
            continue
        條們 = [str(f[5]) for f in 份們]
        if any((not _不會重疊(甲, 乙) for i, 甲 in enumerate(條們) for 乙 in 條們[i + 1:])):
            continue
        剩 = 1 - sum((F(f[6]) for f in 成))
        if 剩 <= 0 or (全 := (F(餘[0][6]) / 剩)).denominator != 1:
            raise 分不清(f"{'、'.join((str(f[6]) for f in 成))} 和剩下的 {餘[0][6]} 湊不成整數個 {看.叫(物)}")
        if 整:
            事們 = [[*f[:5], str(全), *f[6:]] if f is 整[0] else f for f in 事們]
        else:
            新 = ['量', f'{成[0][1]}全', 成[0][2], 主, 物, str(全)]
            看.抄來源(成[0], 新, '持有')
            事們 = [新, *事們]
    return 事們

def _兩半湊全部(事們, 群們, 要, 看) -> list:
    from 集合讀者 import 字表
    份們 = [f for f in 事們 if f[0] == '份']
    別 = [f for f in 事們 if f[0] not in ('份', '早於', '做')]
    if len(群們) == 1 and len(份們) == 2 and (not 別):
        return _成數和個數(事們, 份們, *next(iter(群們)), 看)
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
    if 幾 == 1 and '/' in str(份[6]) and (not 同面):
        raise 分不清(題目沒說(f'{看.叫(物)} 全部都是 {份[5]}，又說有 {g[5]} 個 {看.叫(g[4])}，兜不攏' if F(g[5]) else f'{看.叫(物)} 一共有幾個，沒說'))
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

def _好幾種一起做(事們, 要, 看) -> tuple:
    import 是誰的
    from 大類小類 import 是一種
    名 = lambda o: _單(str(看.叫(o) if o in 看.提過 else o).replace('·', ' ').lower())
    做的 = lambda f: f[0] == '做量' and f[3] == '外'
    if not (要[0] == '份' or 做的(要)) or 'x' not in 要:
        return (事們, 要)
    條, 問 = (str(要[5]), 要[4]) if 要[0] == '份' else (str(要[4]).replace('·', ' '), 要[5])
    大 = 問 if 問 in 看.提過 else next((o for o in 看.提過 if 名(o) == 名(問)), None)
    說 = lambda f: (str(f[5]), f[4], str(f[6])) if f[0] == '份' else (str(f[4]).replace('·', ' '), f[5], str(f[6])) if 做的(f) else ('', '', '')
    們 = [f for f in 事們 if 說(f)[0] and _原(說(f)[0]) == _原(條)]
    種 = [名(說(f)[1]) for f in 們]
    if 大 is None or len(種) < 2 or len({*種}) < len(種) or any((_非(f) or not 說(f)[2].isdigit() for f in 們)) or (len({f[2] for f in 們}) > 1) or any((f[0] == '量' and f[4] in 看.提過 and (名(f[4]) in 種) for f in 事們)):
        return (事們, 要)
    在 = lambda 小, 大: 是一種(小, 大) or 是誰的.小類(小, 大)
    if not all((在(x, 名(大)) for x in 種)) or any((a != b and 在(a, b) for a in 種 for b in 種)):
        return (事們, 要)
    主們 = {f[3] for f in 事們 if f[0] == '量' and f[4] == 大}
    頭, 主 = (們[0], 主們.pop() if len(主們) == 1 else '那裡')
    合 = ['份', *頭[1:3], 主, 大, 條, str(sum((int(說(f)[2]) for f in 們)))]
    看.抄來源(頭, 合, '佔一份')
    看.弄完了 = {*getattr(看, '弄完了', ()), *(f[1] for f in 們)}
    要 = 要 if 要[0] == '份' else ['份', *要[1:3], 主, 大, 條, 'x']
    return ([合 if f is 頭 else f for f in 事們 if f is 頭 or not any((f is g for g in 們))], 要)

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

def 做的東西(g, 提過) -> str:
    字 = str(g[5]).strip('"').replace('·', ' ').lower()
    return next((o for o, x in 提過.items() if _單(x.字.lower()) == _單(字)), '')

def _買來的那群(事們, 群們, 要, 看) -> tuple:
    要 = _問那次的一份(事們, 群們, 要, 看)
    for 格 in 群們 if 要[0] not in ('移轉', '取分') else ():
        動 = [f for f in 事們 if f[0] not in ('份', '做') and 格 in _帳格(f)]
        if len(動) == 1 and 動[0][0] == '移轉' and (動[0][3] == '外' or (動[0][4] == '外' and 要[0] == '份')):
            事們 = [['量', *f[1:3], *格, f[6]] if f is 動[0] else f for f in 事們]
        做 = [f for f in 事們 if f[0] == '做量' and (看.帳.填.get(f[3], f[3]), 做的東西(f, 看.提過)) == 格 and str(f[6]).isdigit()]
        if not 動 and len(做) == 1 and (要[0] == '份'):
            事們 = [['量', *f[1:3], *格, f[6]] if f is 做[0] else f for f in 事們]
            看.當一共 = {*getattr(看, '當一共', ()), 做[0][1]}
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

def _都是待著的(份們: list) -> bool:
    from 概念 import 一進一出
    return bool(份們) and all((str(f[6]).isdigit() and 一進一出.待著的樣子(str(f[5]).strip('"')) for f in 份們)) and all((_不會重疊(x[5], y[5]) for i, x in enumerate(份們) for y in 份們[:i]))

def _待著就在那裡(事們: list, 要, 看) -> list:
    if 要[0] != '量' or not isinstance(要[3], str) or 要[3] not in 看.提過 or (看.提過[要[3]].類 == '人') or any((f[0] == '量' and f[3:5] == 要[3:5] and (f[1] != 要[1]) for f in 事們)):
        return 事們
    份們 = [f for f in 事們 if f[0] == '份' and f[3:5] == 要[3:5]]
    if not _都是待著的(份們) or any((f[0] in ('份', '裝載', '量') and f[4] != 要[4] for f in 事們)):
        return 事們
    合 = ['量', f'{份們[0][1]}在', 份們[0][2], *要[3:5], str(sum((int(f[6]) for f in 份們)))]
    看.抄來源(份們[0], 合, '持有')
    return [合, *(f for f in 事們 if f not in 份們)]

@lru_cache(None)
def 說了就不在(動: str) -> bool:
    from 詞網帳 import wn
    離 = {'leave.v.01', 'leave_office.v.01', 'drop_out.v.01', 'reject.v.01', 'remove.v.01', 'extinguish.v.04', 'exclude.v.01', 'disqualify.v.01', 'get_rid_of.v.01', 'expel.v.01', 'withdraw.v.01'}
    return any((h.name() in 離 for x in wn.synsets(動.replace(' ', '_'), 'v')[:3] for h in (x, *x.hypernyms())))

def _動了還在(原: str) -> bool:
    import 一次拿幾成
    return 原 in 一次拿幾成.做了還在()

def 只是動手的(f, 看) -> bool:
    換 = lambda x: 看.帳.填.get(x, x)
    if f[0] != '份':
        return False
    from 弄完的樣子 import 變不是
    人, 物 = (換(f[3]), 換(f[4]))
    有們 = [g for g in 看.帳.事實 if g[0] == '量' and g[1] != f[1] and (換(g[4]) == 物) and ('x' not in g)]
    樣們 = [*看.帳.提過[物].字.lower().split()[:-1], *(w for g in 有們 for w in re.findall(f'([a-z]+) {re.escape(看.帳.提過[物].字.lower().split()[-1])}', str(看.源們.get(g[1], '')).lower()))] if 物 in 看.帳.提過 else []
    動們 = [看.原形(字.split()[0].lower()) for 格, _, 字 in 看.文們(f) if 格 == '依']
    變樣 = any((變不是(樣, 動) for 樣 in 樣們 for 動 in 動們))
    return f[0] == '份' and 人 in 看.帳.提過 and (看.帳.提過[人].類 == '人') and (變樣 or any(map(_動了還在, 動們))) and (len((處們 := {換(g[3]) for g in 有們})) == 1) and all((變樣 or x == '那裡' or (x in 看.帳.提過 and 看.帳.提過[x].類 != '人') for x in 處們))

def _只被弄了一弄(看) -> bool:
    import 一次拿幾成
    import 螺旋語 as 語
    丟的 = [d['丟的'] for d in 語.取欄(看.帳.行們, '丟')]
    return bool(丟的) and all(map(一次拿幾成.都還在, 丟的))

def _走的都不在了(事們: list, 份們: list, 走光: set, 要, 看) -> tuple:
    現在 = '剩下' not in 看.問法 and any(({'now', 'still', 'currently', 'present'} & {*re.findall('[a-z]+', (d['原問句'] + ' ' + 看.句).lower())} for d in 語.取欄(看.帳.行們, '問法')))
    if 要[0] != '量' or 要[5] != 'x' or ('剩下' not in 看.問法 and (not 現在)) or (len((群 := {(f[3], f[4]) for f in 份們})) != 1):
        return (事們, 份們, 要)
    主, 物 = next(iter(群))
    if 要[4] != 物 or 要[3] not in (主, '那裡') or any((f[1] in 走光 or _非(f) or f[5] in ('都', '都不') or (str(f[6]) in ('其餘', 'x')) for f in 份們)) or any((f[0] not in ('份', '量') for f in 事們)) or (sum((f[0] == '量' and f[4] == 物 for f in 事們)) != 1):
        return (事們, 份們, 要)
    import 份與整體
    走 = [份與整體.說不在(str(f[5])) or 說了就不在(看.原形(str(f[5]).split()[0].lower())) for f in 份們]
    if 現在 and (not all(走)):
        return (事們, 份們, 要)
    if not any(走):
        if all((f[1] in 看.源們 and 看.角色(f) == '佔一份' and (not any((格 == '主' for 格, _, _ in 看.文們(f)))) for f in 份們)):
            if _只被弄了一弄(看):
                return (事們, 份們, 要)
            raise 分不清(f'{份們[0][5]} 的還算不算剩下的，沒說')
        return (事們, 份們, 要)
    if not all(走):
        raise 分不清('說的那幾份有的走了、有的不是，剩下的是哪些看不出來')
    剩 = ['份', f'{份們[-1][1]}剩', 份們[-1][2], 主, 物, 'remaining', '其餘']
    看.抄來源(份們[-1], 剩, '佔一份')
    return ([*事們, 剩], [*份們, 剩], ['份', *要[1:3], 主, 物, 'remaining', 'x'])

def _碰了還在(動: str, 物: str) -> bool:
    from 弄完的樣子 import 弄過就沒了
    from 詞網帳 import wn
    義 = wn.synsets(動, 'v')[:1]
    return bool(義) and 義[0].lexname() in ('verb.contact', 'verb.creation') and (not 弄過就沒了(動, 物))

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
    沒主人的 = [g for g in 看.帳.事實 if g[0] == '量' and 'x' not in g and (看.換(g, 看.帳.填)[3:5] == ['那裡', 份[4]])]
    if 沒主人的 and 看.提過[份[4]].類 == '物品' and _碰了還在(動, 看.叫(份[4]).lower().split()[-1]):
        raise 分不清(f'{份[5]} 的還算不算剩下的，沒說')
    return ['份', *要[1:3], *份[3:6], 'x', ['性質', '非']]

def _換成同一句話(要, 份們, 看):
    if 要[0] in ('量', '份') and 要[3] in 看.提過 and (要[-1 if 要[0] == '量' else 6] == 'x') and (要[0] == '量' or _原(要[5]) == 'be'):
        if len((同 := [f for f in 份們 if f[4] == 要[4] and _說在那裡(f[5], 要[3], 看)])) == 1:
            return ['份', *要[1:3], *同[0][3:6], 'x', *([['性質', '非']] if _非(要) else [])]
    if 要[0] == '做量':
        if (同 := next((f for f in 份們 if 要[3] in (f[3], '外') and _原(f[5]) == _原(要[4].replace('·', ' ')) and (_單(看.叫(f[4]).lower()) == _單(看.叫(要[5]).lower().replace('·', ' ')))), None)):
            return ['份', *要[1:3], *同[3:6], 要[6]]
        return 要
    if 要[0] in ('移轉', '做') and (問 := _問幾個做這件事(要, 看)) and (同 := next((f for f in 份們 if f[4] == 問[1] and _原(f[5]) == _原(問[0])), None)):
        return ['份', *要[1:3], *同[3:6], 'x', *([['性質', '非']] if 問[2] else [])]
    if 要[0] == '移轉' and 要[4] == '外' and (要[6] == 'x') and (len((同 := [f for f in 份們 if f[4] == 要[5] and 看.原形(str(f[5]).split()[0]) == 看.動詞(要) and (not _非(f))])) == 1):
        return ['份', *要[1:3], *同[0][3:6], 'x']
    if 要[0] != '份' or any((f[5].lower() == 要[5].lower() for f in 份們)):
        return 要
    同 = next((f[5] for f in 份們 if _原(f[5]) == _原(要[5])), 要[5])
    return [*要[:5], 同, *要[6:]]

def _好壞的說法(事們, 要, 看):
    from 常識 import 兩半
    東西 = lambda o: o in 看.提過 and 看.提過[o].類 not in ('人', '動物', '一群人')
    說過 = {_原(f[5]) for f in 事們 if f[0] == '份'}
    if 要[0] == '份' and 東西(要[4]) and (not _非(要)) and (_原(要[5]) not in 說過) and ((字 := 兩半.好壞說法(str(要[5]))) in 兩半.好的字()):
        要 = [*要[:5], 字, *要[6:]]
    問 = str(要[5]).lower() if 要[0] == '份' else 看.叫(要[4]).lower().split()[0] if 要[0] == '量' and 要[4] in 看.提過 else ''
    if 問 in 兩半.好的字():
        事們 = [[*f[:5], 字, *f[6:]] if f[0] == '份' and 東西(f[4]) and (not _非(f)) and ((字 := 兩半.好壞說法(str(f[5]))) in 兩半.壞的字()) else f for f in 事們]
    return (事們, 要)

def _總數在後面(f, 事們, 提過):
    if f[0] != '份' or f[3] != '那裡':
        return f
    主們 = {g[3] for g in 事們 if g[0] == '量' and g[4] == f[4]}
    return [*f[:3], next(iter(主們)), *f[4:]] if len(主們) == 1 and 提過.get(next(iter(主們))) and (提過[next(iter(主們))].類 != '人') else f

def _也是一份(f, 份們, 群們, 看):
    提過 = 看.提過
    if f[0] != '量' or len(群們) != 1 or (not any((g[6] == '其餘' for g in 份們))) or (f[4] not in 提過):
        return f
    主, 物 = next(iter(群們))
    if f[3] not in (主, '那裡') or f[4] == 物 or 物 not in 提過 or (f[2] != 份們[0][2]):
        return f
    講過 = {g[5].lower() for g in 份們 if not re.fullmatch('k\\d+', str(g[6]))}
    if (m := re.fullmatch('(.+) (\\S+)', 提過[f[4]].字.lower())) and _單(m[2]) == _單(提過[物].字.lower()):
        return f if m[1] in 講過 else ['份', *f[1:3], 主, 物, m[1], f[5]]
    from 常識 import 集合
    同刀 = 提過[物].類 == '人' and any((集合.同一刀(提過[f[4]].字.lower(), g[5].lower()) for g in 份們 if g[6] == '其餘'))
    return ['份', *f[1:3], 主, 物, 提過[f[4]].字.lower(), f[5]] if (同刀 or 看.算是(物, f[4])) and f[5] != 'x' and (提過[f[4]].字.lower() not in 講過) else f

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
    if 物 not in 提過 or (not any((g[6] == '其餘' for g in 我的)) and 要[0] != '份' and (not (我的 and 要[0] == '量' and any((f[0] == '比物' and any((x in 提過 and _認(提過[x].字.lower().rpartition(' ')[0] or '?', 物, 提過) == 要[4] for x in f[4:6])) for f in 事們))))):
        return (事們, 份們)
    末, 有 = (_單(提過[物].字.lower()).split()[-1], {_認(f[5], 物, 提過) for f in 我的 if f[6] != '其餘'})

    def 哪份(x):
        前, _, 尾 = 提過[x].字.lower().rpartition(' ')
        if x != 物 and (not 前) and 看.算是(物, x):
            return (提過[x].字.lower(), x)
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
        elif all(甲乙) and (not 缺):
            f = [*f[:3], 主, *(y[1] for y in 甲乙), *f[6:]]
        出.append(f)
    事們 = 出
    return (事們, 份們)

def _說的就是那幾種(事們: list, 要: list, 看) -> list:
    if 要[0] != '份' or 要[6] != 'x' or 要[4] not in 看.提過:
        return 要
    有 = {}
    for f in 事們:
        for 主, 物 in _帳格(f) if f[0] == '量' else ():
            有.setdefault(物, set()).add(主)
    from 讀者寫行 import 字表
    泛 = 看.叫(要[4]).lower() in 字表()['泛稱的東西'] and all((f[0] == '量' for f in 事們))
    同種 = [o for o in 有 if o in 看.提過 and o != 要[4] and (泛 and 看.提過[o].類 not in ('人', '一群人') or 看.算是(要[4], o))]
    名 = lambda o: _單(看.叫(o).lower())
    說的 = [_單(x.strip()) for x in re.split(' n?or | and |, ', str(要[5]).lower())]
    那幾種 = [o for o in 同種 if 名(o) in 說的]
    if 要[4] in 有 or not 那幾種 or len(那幾種) != len({*說的}) or (len((處 := set().union(*(有[o] for o in 同種)))) != 1):
        return 要
    們, 主 = ([o for o in 同種 if o not in 那幾種] if _非(要) else 那幾種, 處.pop())
    if not 們:
        raise 分不清(題目沒說(f"除了 {'、'.join(說的)}，別種有幾個沒說"))
    return ['量', *要[1:3], 主, 們[0], 'x'] if len(們) == 1 else ['加總', *要[1:3], 'x', ['部', *(f'{主}.{o}@{要[2]}' for o in 們)]]

def _另一半裡沒有的(要, 份們, 看):
    if 要[0] != '份' or not _非(要) or (not (m := re.fullmatch('(?i)([a-z]+) nor ([a-z]+)', str(要[5])))):
        return 要
    from 常識 import un
    from 集合讀者 import 字表
    尾 = lambda o: _單(看.叫(o).lower().split()[-1])
    for 甲, 乙 in ((m[1].lower(), m[2].lower()), (m[2].lower(), m[1].lower())):
        有乙 = [f for f in 份們 if str(f[5]).lower() == 乙]
        if len(有乙) == 1 and (f := 有乙[0])[4] != 要[4] and (f[4] in 看.提過) and (not _非(f)) and (尾(f[4]) == 尾(要[4])) and ((種 := 看.提過[f[4]].字.lower().split()[0]) in 另一半(甲) or un.正面(種) == 甲 or any(({種, 甲} == {*x} for x in 字表()['反面']))):
            return [*要[:4], f[4], f[5], *要[6:]]
    return 要

def _其餘都不是(事們: list, 看) -> list:
    for 餘 in [f for f in 事們 if f[0] == '份' and f[6] == '其餘' and _非(f)]:
        做 = [f for f in 事們 if f[0] == '份' and f is not 餘 and (not _非(f)) and (str(f[5]).lower() == str(餘[5]).lower())]
        if len(做) == 1 and str(做[0][6]).isdigit() and (做[0][4] != 餘[4]) and ({做[0][4], 餘[4]} <= {*看.提過}) and (_單(看.叫(做[0][4]).lower().split()[-1]) == _單(看.叫(餘[4]).lower().split()[-1])):
            新 = [*做[0][:3], *餘[3:5], *做[0][5:]]
            事們 = [新 if f is 做[0] else f for f in 事們 if f is not 餘 and (not (f[0] == '做' and f[1].split('.')[0] == 餘[1].split('.')[0]))]
    return 事們

def _兩種都不是(事們, 份們, 要, 看) -> tuple:
    分的 = [f for f in 份們 if f[3:5] == 要[3:5] and (not _非(f)) and (f[5] not in _兩樣的)]
    if 要[0] == '份' and 要[5] == '都不' and (len(分的) == len([f for f in 份們 if f[3:5] == 要[3:5]]) == 2) and _說是剩下的(分的[1], 看) and ('x' not in (分的[0][6], 分的[1][6])) and ('其餘' not in (分的[0][6], 分的[1][6])):
        新 = ['份', f'{要[1]}餘', 分的[0][2], *要[3:5], 'other', '其餘']
        return ([*事們, 新], [*份們, 新], ['份', *要[1:5], 'other', 要[6]])
    if 要[0] != '份' or not _非(要) or (not (m := re.fullmatch('(?i)([a-z]+) n?or ([a-z]+)', str(要[5])))):
        return (事們, 份們, 要)
    同樣 = [f for f in 份們 if f[3:5] == 要[3:5] and _非(f) and (f[6] == '其餘') and (str(f[5]).lower() == str(要[5]).lower())]
    事們, 份們 = ([f for f in 事們 if f not in 同樣], [f for f in 份們 if f not in 同樣])
    我的 = [f for f in 份們 if f[3:5] == 要[3:5]]
    比的 = {看.提過[x].字.lower().split()[0] for f in 事們 if f[0] == '比物' for x in f[4:6] if x in 看.提過}
    末 = _單(看.叫(要[4]).lower().split()[-1])
    說過 = {f[5].lower() for f in 我的 if f[6] != '其餘'} | 比的 | {字 for f in 事們 if f[0] == '量' and f[4] in 看.提過 and (f[4] != 要[4]) and (f[3] in (要[3], '那裡')) and (_單((字 := 看.提過[f[4]].字.lower()).split()[-1]) == 末)}
    問的 = {m[1].lower(), m[2].lower()}
    首 = lambda x: x.split()[0]
    if not 問的 <= {首(x) for x in 說過} or any((_非(f) for f in 我的)) or (比的 and {首(x) for x in 比的} - 問的):
        raise 分不清(f'不是 {m[1]} 也不是 {m[2]} 的有哪些，前面說的對不上')
    從剩的 = any((首(f[5].lower()) in 問的 and _說是剩下的(f, 看) for f in 我的))
    if not 從剩的 and (not _不會重疊(f'{m[1]} {看.叫(要[4])}', f'{m[2]} {看.叫(要[4])}')):
        raise 分不清(題目沒說(f'{m[1]} 和 {m[2]} 可能重疊，沒說'))
    別的 = [f for f in 我的 if 首(f[5].lower()) not in 問的]
    新 = ['份', f'{要[1]}餘', 我的[0][2] if 我的 else 要[2], *要[3:5], 'other', '其餘']
    留 = lambda 們: [*(f for f in 們 if f not in 別的), 新]
    return (留(事們), 留(份們), ['份', *要[1:5], 'other', 要[6]])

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
    名們 = [f'{物字} of {條.lower()}', f'{條.lower()} {物字.split()[-1]}', f'{條.lower()} {物字}', _單(條.lower())]
    for 名 in 名們:
        for x in 提過.values():
            if x.字.lower() == 名 and x.號 != 物:
                return x.號
    if (人 := next((x.號 for x in 提過.values() if x.號 != 物 and 做這條的(條, x.字.lower())), None)):
        return 人
    return f"{物}·{re.sub('[^a-z]+', '_', 條.lower())}"

def 那一份幾個(f, 看):
    們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '份' and g[3] == f[3] and (g[4] in 看.提過) and (_認(g[5], g[4], 看.提過) == f[5]) and (int(g[2][1:]) < int(f[2][1:]))]
    if len(們) != 1:
        return None
    g, 群 = (們[0], [x[5] for x in 看.帳.事實 if x[0] == '量' and [看.帳.填.get(y, y) for y in x[3:5]] == 們[0][3:5] and x[5].isdigit()])
    if str(g[6]).isdigit():
        return (g, F(g[6]))
    return (g, F(g[6]) * int(群[0])) if re.fullmatch('\\d+/\\d+', str(g[6])) and len(群) == 1 else None

def 其他的幾個(f, 看):
    前 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1] and int(g[2][1:]) < int(f[2][1:])]
    們 = [g for g in 前 if g[0] == '份' and g[3:5] == [f[3], f[5]]]
    群 = [g[5] for g in 前 if g[0] == '量' and g[3:5] == [f[3], f[5]]]
    if not 們:
        return None
    if len(群) != 1 or not all((str(x).isdigit() for x in [*群, *(g[6] for g in 們)])) or (not all((_不會重疊(x[5], y[5]) for i, x in enumerate(們) for y in 們[:i]))):
        if not 群 and _都是待著的(們):
            return None
        raise 分不清(f'其他的 {看.叫(f[5])} 有幾個，算不出來')
    return F(群[0]) - sum((F(g[6]) for g in 們))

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
    from 常識 import 兩半
    if any(({p, q} == 對 for p in a - b for q in b - a for 對 in 兩半.表態())):
        return True
    頭 = (re.match('(in|on|at|from) ', 甲.lower()), re.match('(in|on|at|from) ', 乙.lower()))
    if any(頭):
        return all(頭) and 頭[0][1] == 頭[1][1]
    from 詞網帳 import wn
    import 文法部件
    p, q = (份整.根(x.lower().split()[-1]) for x in (甲, 乙))
    if p == q and (甲類 := 說的是樣子(a - b)) and (乙類 := 說的是樣子(b - a)):
        return bool(甲類 & 乙類)
    if p == q:
        return len(甲.split()) == len(乙.split()) == 2 and a != b and (not any((wn.synsets(x.lower().split()[0], 'a') and (not wn.synsets(x.lower().split()[0], 'n')) for x in (甲, 乙))))
    if p != q and {*文法部件.型別(p)} & {*文法部件.型別(q)} & {'動物', '食物', '植物'}:
        return not (份整._屬(p, q) or 份整._屬(q, p))
    名 = [w for w in (p, q) if wn.synsets(w, 'n') and (not wn.synsets(w, 'a')) and (not 份整._組.get(w))]
    return len(名) == 2 and p != q and (len(甲.split()) == len(乙.split()) == 1) and (not (份整._是人(p) or 份整._是人(q) or 份整._屬(p, q) or 份整._屬(q, p)))
不會重疊 = _不會重疊

def 說的是樣子(字們) -> set:
    import 份與整體 as 份整
    from 詞網帳 import wn
    類 = set().union(*(份整.哪幾種分法(w) for w in 字們)) & {'色', '大小', '長短', '形', '材', '狀況', '新舊', '冷熱', '生熟', '好壞'}
    return 類 | {'材'} if 類 and any((n.lexname() == 'noun.substance' for w in 字們 for n in wn.synsets(w, 'n')[:2])) else 類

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
        if 物 in 提過 and ' ' in 提過[物].字 and (字.split(' ', 1)[1:] == [' '.join([*提過[物].字.lower().split()[:-1], _單(提過[物].字.lower().split()[-1])])]):
            問, 末 = (字.split(' ', 1)[0], _單(提過[物].字.lower().split()[-1]))
        if 物 not in 提過 or 末 not in (_單(提過[物].字.lower()), _單(提過[物].字.lower().split()[-1])):
            return False
    if not 問 or ((別 := (set(種們) - {條, 問})) and (還有別種(條) or (條 in 字表()['壞了的'] and 別 & {*字表()['壞了的']}))):
        return False
    return {問, 條} in 對 or 問 in 另一半(條) or 成敗相反(條, 問)

def _說是剩下的(f, 看) -> bool:
    return f[1] in 看.源們 and any((格 == '物' and re.match('(?i)(?:the )?(?:rest|remaining|remainder|others?)\\b', w) for 格, _, w in 看.文們(f)))

def _剩下的幾成(份們: list, 看, 全=None) -> list:
    出, 用掉, 用幾個 = ([], F(0), F(0))
    for f in 份們:
        值 = str(f[6])
        成 = F(值) if re.fullmatch('\\d+/\\d+', 值) else None
        if 成 is not None and _說是剩下的(f, 看):
            if 用掉 is None and 用幾個 is not None and 出 and ((幾 := (成 * (全 - 用幾個))).denominator == 1) and (幾 >= 0) and (全 >= 用幾個):
                f, 成 = ([*f[:6], str(幾), *f[7:]], None)
                值 = str(幾)
            elif 用掉 is None or not 出:
                raise 分不清(f'剩下的 {值} 是幾個的 {值}，還不會算')
            else:
                成 *= 1 - 用掉
                f = [*f[:6], f'{成.numerator}/{成.denominator}', *f[7:]]
        用幾個 = None if 全 is None or 用幾個 is None or (成 is None and (not 值.isdigit())) else 用幾個 + (F(值) if 成 is None else 成 * 全)
        用掉 = 用掉 + 成 if 用掉 is not None and 成 is not None else None
        出.append(f)
    return 出
_兩樣的 = ('都', '都不', '至少一樣', '只有一樣')

def _兩圈(份, 找, 主, 物, 整, 非):
    去只 = lambda x: ' '.join((w for w in x.lower().split() if w != 'only'))
    兩 = list(dict.fromkeys((去只(f[5]) for f in 份 if f[5] not in _兩樣的)))
    if len(兩) != 2 or 非 or any((_非(f) or not str(f[6]).isdigit() for f in 份)) or (len({f[2] for f in 份}) != 1) or (len(整) > 1) or (整 and (not str(整[0][5]).isdigit())):
        return None
    塊 = {'都': '都', '都不': '都不', '至少一樣': '甲 乙 都', '只有一樣': '甲 乙', '全': '甲 乙 都 都不', 兩[0]: '甲 都', 兩[1]: '乙 都'}
    哪幾塊 = lambda x: (塊.get(x) or 塊.get(x.lower()) or {兩[0]: '甲', 兩[1]: '乙'}.get(去只(x), '')).split()
    if 找[0] == '份' and 找[3:5] == [主, 物] and (找[6] == 'x') and 哪幾塊(找[5]):
        問 = 哪幾塊(找[5])
    elif 找[0] == '量' and 找[3:5] == [主, 物] and (找[5] == 'x'):
        問 = 哪幾塊('全')
    else:
        return None
    說 = [(哪幾塊(f[5]), int(f[6]), f) for f in 份] + [(哪幾塊('全'), int(f[5]), f) for f in 整]
    行們, 名 = ([], ('甲', '乙', '都', '都不'))
    for 們, n, _ in 說:
        行們 = _消去(行們, [F(k in 們) for k in 名] + [F(n)])
    if any((not any(行[:4]) and 行[4] for 行 in 行們)):
        raise 分不清(題目沒說('幾個數加起來兜不攏'))
    if (負 := next((k for i, k in enumerate(名) if (值 := _解出(行們, [F(i == m) for m in range(4)])) is not None and 值 < 0), None)):
        raise 分不清(題目沒說(f"{ {'甲': '只做第一樣的', '乙': '只做第二樣的', '都': '兩樣都做的', '都不': '兩樣都沒做的'}[負]}算出來是負的，題目的數兜不攏"))
    if _解出(行們, [F(k in 問) for k in 名]) is None:
        缺 = '兩樣都做的' if '都' in 問 + ['都'] and _解出(行們, [F(k == '都') for k in 名]) is None else '兩樣都沒做的，或一共的'
        raise 分不清(題目沒說(f'{缺}有幾個，沒說'))
    return (兩, 說, 問)

def _消去(行們: list, 新: list) -> list:
    for 行 in 行們:
        頭 = next((i for i in range(4) if 行[i]), None)
        if 頭 is not None and 新[頭]:
            倍 = 新[頭] / 行[頭]
            新 = [x - 倍 * y for x, y in zip(新, 行)]
    return [*行們, 新] if any(新) else 行們

def _解出(行們: list, 要: list):
    剩 = _消去(行們, [*要, F(0)])[-1] if _消去(行們, [*要, F(0)]) != 行們 else [F(0)] * 5
    return -剩[4] if not any(剩[:4]) else None

def _兩圈排好(兩圈, 留, 找, 看, 主, 物, 整):
    from 看表 import 提
    兩, 說, 問 = 兩圈
    提過, 名 = (看.提過, 看.提過[物].字 if 物 in 看.提過 else 物)
    for 塊, 字 in (('甲', f'only {兩[0]} {名}'), ('乙', f'only {兩[1]} {名}'), ('都', f'{名} both'), ('都不', f'{名} neither')):
        提過.setdefault(f'{物}·{塊}', 提(f'{物}·{塊}', 提過[物].類, 字, 0, *([True] if len(提._fields) > 4 else [])))
    寫 = lambda 們, n, 源, t: ['量', 源, t, 主, f'{物}·{們[0]}', n] if len(們) == 1 else ['加總', 源, t, n, ['部', *(f'{主}.{物}·{k}@{t}' for k in 們)]]
    新 = [寫(們, str(n), f[1], f[2]) for 們, n, f in 說]
    位 = 留.index(整[0]) if 整 else 0
    return (留[:位] + 新 + [f for f in 留[位:] if f not in 整], 寫(問, 'x', 找[1], 找[2]))

def _全部那一份(f, 看):
    return [*f[:6], f'{f[6]}/1', *f[7:]] if f[0] == '份' and str(f[6]).isdigit() and any((格 == '值' and re.search('%|percent|/', w) for 格, _, w in 看.文們(f))) else f

def _一群(事們, 找, 看, 主, 物, 份):
    from 看表 import 提
    from 集合讀者 import 字表
    提過 = 看.提過
    整數 = [f[5] for f in 事們 if f[0] == '量' and (f[3], f[4]) == (主, 物) and str(f[5]).isdigit()]
    份 = _剩下的幾成(份, 看, F(整數[0]) if len(整數) == 1 else None)
    名 = 提過[物].字 if 物 in 提過 else 物
    整 = [f for f in 事們 if f[0] == '量' and (f[3], f[4]) == (主, 物)]
    if len(整) > 1 and len({(f[2], str(f[5])) for f in 整}) == 1 and str(整[0][5]).isdigit():
        事們, 整 = ([f for f in 事們 if f is 整[0] or not any((f is g for g in 整))], 整[:1])
    if not 整 and (合 := 幾種合起來([f for f in 事們 if f[0] == '量'], 物, 看.帳, 看)) and (合[0] == 主):
        整 = [['量', 合[2] + '合', next((f[2] for f in 事們 if f[1] == 合[2])), 主, 物, 合[1]]]
        事們 = [*事們, *整]
    號 = {f[5].lower(): _認(f[5], 物, 提過) for f in 份 if f[5] not in _兩樣的}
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
    兩圈 = _兩圈(份, 找, 主, 物, 整, _非(找)) if any((f[5] in _兩樣的 for f in [*份, 找] if f[0] == '份')) else None
    if 找[0] == '份' and ' '.join((w for w in 找[5].lower().split() if w != 'only')) in 號:
        只問 = 'only' in 找[5].lower().split()
        找 = [*找[:5], ' '.join((w for w in 找[5].split() if w != 'only')), *找[6:]]
    有都 = any((f[5] in _兩樣的 for f in [*份, 找] if f[0] == '份'))
    if not 兩圈 and (找[0] == '份' and 找[3:5] == [主, 物] and (找[5].lower() not in 號) and (not (有都 and 找[5] in _兩樣的)) or (只問 and (not 有都))):
        raise 分不清(題目沒說(f'只 {找[5]} 的有幾個不知道：兩樣都做的有幾個，沒說') if 只問 and len(號) == 2 else f'前面沒說過 {找[5]} 的有幾個')
    乘好 = {f[5] for f in 事們 if f[0] == '率' and f[1] + '共' in 看.源們}
    別 = [f for f in 事們 if f[0] not in ('份', '早於') and f not in 整 and (not {*map(str, f[4:6])} & 乘好)]
    動整 = [f for f in 別 if (主, 物) in _帳格(f)]
    動份 = [f for f in 別 if any(((主, x) in _帳格(f) for x in 號.values()))]
    問份 = 找[0] == '份' and 找[3:5] == [主, 物] or any(((主, x) in _帳格(找) for x in 號.values()))
    留 = [f for f in 事們 if f not in 份]
    問全 = 找[0] == '量' and 找[3:5] == [主, 物] and (len(整) == 1) and str(整[0][5]).isdigit() and bool(別)
    if 動整 and (not 兩圈) and (len(份) == 1) and (len(整) == 1) and (找[0] == '份') and (找[3:5] == [主, 物]) and (not _非(找)) and (not _非(份[0])) and (找[5].lower() == 份[0][5].lower()) and (str(份[0][6]) == str(整[0][5])):
        return (留, ['量', 找[1], 找[2], 主, 物, 找[6]])
    if (not 兩圈 or 問全) and (not 問份) and (not 動份) and (not any((o in 號.values() for f in 別 for p, o in _帳格(f) if p not in 提過 or not _是名字(提過[p].字)))):
        return (留, 找)
    外人 = next((p for f in 別 if 主 not in [q for q, _ in _帳格(f)] for p, o in _帳格(f) if o in (物, *號.values()) and p != 主 and (p in 提過) and (not _是名字(提過[p].字))), None)
    if 外人:
        raise 分不清(f'{提過[外人].字} 的 {名} 算不算 {(提過[主].字 if 主 in 提過 else 主)} 的，沒說')
    if 動整:
        raise 分不清(題目沒說(f'拿走或加進來的 {名} 沒說是哪一種'))
    本 = [f for f in 份 if 找[0] == '份' and 找[3:5] == [主, 物] and (not _非(找)) and (f[5].lower() == 找[5].lower()) and (not _非(f)) and str(f[6]).isdigit()]
    if 兩圈:
        return _兩圈排好(兩圈, 留, 找, 看, 主, 物, 整)
    if not 整 and len(本) == 1 and (not 動份) and (找[6] == 'x'):
        from 事實_量 import 另記
        格 = 另記(物, 看, 找[5].lower())
        return ([*留, ['量', 本[0][1], 本[0][2], 主, 格, 本[0][6]]], ['量', 找[1], 找[2], 主, 格, 'x'])
    if len(整) != 1:
        raise 分不清(f'{名} 一共有幾個，沒說或說了不只一次')
    V, t = (整[0][6 - 1], 整[0][2])
    if 動份 and any((int(f[2][1:]) != int(t[1:]) for f in 份)):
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
    import 詞形
    問的那份 = [f for f in 份 if 找[0] == '份' and (not _非(找)) and (not _非(f)) and (f[5].lower() == 找[5].lower()) and re.fullmatch('\\d+(?:/\\d+)?', str(f[6]))]
    if len(問的那份) == 1 and len(份) > 1 and all((re.fullmatch('\\d+(?:/\\d+)?', str(f[6])) for f in 份)) and (sum((F(數(f[6])) for f in 份)) > F(V)):
        份 = 問的那份
    餘 = [f for f in 份 if f[6] == '其餘']
    if 餘 == 份 and any((f[0] == '做量' and str(f[6]).isdigit() and ((詞形.單(str(f[5]).lower()) or str(f[5]).lower()) == (詞形.單(名.lower()) or 名.lower())) for f in 別)):
        raise 分不清(f'其餘的 {名} 是扣掉哪些以外的，表上沒有')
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
        講 = list(dict.fromkeys((f[5].lower() for f in 份 if f not in 餘 and (not _非(f)))))
        從剩的 = {f[5].lower() for f in 份 if _說是剩下的(f, 看)}
        if 餘 and (not all(('分好的' in 性質(f) for f in 份))) and (撞 := next(((a, b) for i, a in enumerate(講) for b in 講[i + 1:] if b not in 從剩的 and (not _不會重疊(a, b))), None)):
            raise 分不清(f'{撞[0]} 和 {撞[1]} 可能重疊，沒說')
        if not 餘 and (not 除) and (not any(('就這幾份' in 性質(f) for f in 份))):
            部.append(開(f'{物}·別的', f'other {名}'))
        加('加總', V, ['部', *map(格, 部)])
        換 = {}
    全 = [x.split('.', 1)[1].split('@')[0] for x in 新[-1][4][1:]]
    if 找[0] == '份':
        x = 號.get(找[5].lower())
        if 找[5] in ('都', '都不') and (not 都):
            if 找[5] == '都' or 餘 or len({*號.values()}) != 2 or (f'{物}·別的' not in 全) or (not (all(('分好的' in 性質(f) for f in 份)) or _不會重疊(*號))):
                raise 分不清('有沒有兩樣都做的，沒說')
            共 = 無 = f'{物}·別的'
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
