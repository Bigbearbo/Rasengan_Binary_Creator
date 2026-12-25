# -*- coding: utf-8 -*-
import 事實_容量
import 事實_比較
import 換成問的單位
import 是誰的
import 詞形
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 是性質, 沒做過, 登記, 題目沒說, 拿
from 基本.查 import 動作是, 用處的字
from 讀者寫行 import 字表

def _同一種動作(f, 要, 看) -> bool:
    甲, 乙 = (看.動詞(f), 看.動詞(要))
    送 = 動作是('送人')
    if 甲 != 乙 and f[3] == '外':
        import 七格
        from 少算了一筆 import _會做出東西
        if _會做出東西(甲) and _會做出東西(乙) and 七格._也算(乙, 甲):
            return True
    return 甲 == 乙 or (甲 in 送 and (乙 in 送 or (乙 in 動作是('收到') and f[3] != '外'))) or (乙 == 'get' and f[4] != '外') or (甲 == 'sell' and 乙 == 'buy' and ('外' not in f[3:5]))

def _問的(看):
    return next((看.換(f, 看.帳.填) for f in 看.帳.事實 if {'x', '-x'} & {str(x) for x in f}), None)

def _同物(帳, 甲, 乙) -> bool:
    return 甲 not in 帳.提過 or any((h == 甲 or (h in 帳.提過 and 是誰的.小類(帳.提過[h].字, 帳.提過[甲].字)) for h in 帳.可能是(乙)))

@登記
class 移轉(一種):
    名, 是事件, 搬東西, 重播欄 = ('移轉', True, True, ('給方', '收方', '物品', '值'))
    可以只算一段 = True

    def 帳格(self, 參):
        return [(x, 參[2]) for x in 參[:2] if x != '外']

    def 少掉(self, 參):
        return [(參[0], 參[2])] if 參[0] != '外' else []

    def 補(self, 空, f, 看):
        字 = 空['原字'].rpartition('@')[0].lower()
        if 空['缺'] == '數':
            if not 字 and any((d['代號'] == f[5] and d['原字'].split('@')[0].lower() in 字表()['指整批的字'] for d in 看.空們)):
                份 = next((g for g in reversed(看.帳.事實) if g[1] != f[1] and g[0] == '份'), None)
                if 份 and len({g[5].lower() for g in 看.帳.事實 if g[0] == '份' and g[1] != f[1] and (看.帳.填.get(g[4], g[4]) == 看.帳.填.get(份[4], 份[4]))}) > 1 and _同物(看.帳, f[5], 份[4]):
                    return (None, 'them 是哪一份，沒說')
                if 份 and _同物(看.帳, f[5], 份[4]):
                    return (份[6], f'{份[1]} 說的那幾個') if str(份[6]).isdigit() else (None, 'them 是哪幾個，沒說')
                上 = next((g for g in reversed(看.帳.事實) if g[0] != '做' and 是誰的.講在前面(g, f, 看)), None)
                if 上 and 上[0] == '做量' and 是誰的.只是弄一弄(看.原形(上[4].split('·')[0]), 上[5]):
                    return (str(上[6]), f'{上[1]} 說的那幾個')
                前 = [g for g in 看.帳.事實 if g[1] != f[1] and g[0] in ('移轉', '取分')]
                if 前 and 前[-1][4] == '外' and _同物(看.帳, f[5], 前[-1][5]) and any((d['代號'] == f[3] and (not d['原字']) for d in 看.空們)):
                    return (None, 'them 是剛掉出去的那幾個，還是手上全部，沒說')
                return ('全部', '吃了 them：指整批，沒另外說幾個')
            if 字 == 'the' and 看.動詞(f) in 動作是('買', '賣') and any((格 == '物' and (詞形.幹(w.split()[-1].lower()) or w.split()[-1].lower()) == w.split()[-1].lower() for 格, _, w in 看.文們(f))):
                return ('1', 'the 就是講過的那一件')
            if 字 in 字表()['指整堆的字']:
                return ('全部', f'{字} 那一堆，沒說幾個：全部')
            名字 = any((格 == '物' and w.lower() == 字 and w[:1].isupper() for 格, _, w in 看.文們(f)))
            return ('1', f'{字} 就是一個') if 名字 or 字 in 字表()['當一個的字'] else None
        if 空['缺'] == '東西' and (not 字) and (看.角色(f) in 字表()['上下車的動作']):
            車 = {p for 格 in f[3:5] for p in 看.帳.可能是(格)}
            有 = {o: f'{g[1]} 說車上有' for g in 看.帳.事實 if g[1] != f[1] for 主, o in [*看.帳格(g), *事實_容量.當作有(g, 看)] if o in 看.帳.提過 and set(看.帳.可能是(主)) & 車 and (看.叫(o).lower().split()[-1] not in ('seat', 'chair', 'bench'))}
            return {空['代號']: list(有.items())} if 有 else None
        if 空['缺'] != '人' or 字 or self._另一頭不明(空['代號'], f, 看):
            return None
        候 = self._另一頭(空['代號'], f, 看)
        return {空['代號']: 候} if 候 else (None, '沒寫是誰的，表上也找不到')

    def _另一頭不明(self, 代, f, 看) -> bool:
        return '不明' in 看.帳.未定.get(f[4] if f[3] == 代 else f[3], ())

    def 挑(self, 空, f, 候, 看):
        return [] if 空['缺'] == '人' and (not 空['原字']) and self._另一頭不明(空['代號'], f, 看) else 候

    def _說過有的(self, 物, 前, 帳) -> dict:
        import 換成問的單位
        字 = lambda o: 帳.提過[o].字 if o in 帳.提過 else ''
        通 = lambda o: _同物(帳, 物, o) or _同物(帳, o, 物) or (' of ' not in 字(物) and 換成問的單位.倍(字(物), 字(o).partition(' of ')[0]) is not None)
        return {p: f'{g[1]} 說有的那一堆' for g in 前 if g[0] in ('量', '裝載') and 通(g[4]) for p in 帳.可能是(g[3]) if p in 帳.提過}

    def _另一頭(self, 代, f, 看) -> list:
        帳, 來空 = (看.帳, f[3] == 代)
        自己, 前 = (set(帳.可能是(f[4] if 來空 else f[3])), [g for g in 帳.事實 if g[1] != f[1]])
        if 看.角色(f) in 字表()['還的動作']:
            return list({p: f'{g[1]} 過手的' for g in 前 if g[0] == self.名 and _同物(帳, f[5], g[5]) for 對, q in [(g[4], g[3]) if 來空 else (g[3], g[4])] if set(帳.可能是(q)) & 自己 for p in 帳.可能是(對) if p in 帳.提過}.items())
        if any((g[0] == '量' and (帳.填.get(g[3], g[3]) in ('外', '那裡') or (來空 and g[3] in 帳.提過 and (帳.提過[g[3]].類 in ('容器', '物品', '地方')))) and _同物(帳, f[5], g[4]) for g in 前)):
            前 = [g for g in 前 if not 拿(g[0]).是事件]
        if not 來空 and 看.動詞(f) == 'add' and (本來 := self._說過有的(f[5], 前, 帳)):
            return [(p, 因) for p, 因 in 本來.items() if p not in 自己]
        有 = {p: f'{g[1]} 有這樣東西' for g in 前 for 主, o in [*看.帳格(g), *事實_容量.當作有(g, 看)] if _同物(帳, f[5], o) or _同物(帳, o, f[5]) or 是誰的.算在裡面(f[5], o, 帳.提過) for p in 帳.可能是(主) if p in 帳.提過}
        if 來空 and 自己 & {*有}:
            return [('外', '收的人自己也有，沒說是誰給的')]
        有 = {p: 因 for p, 因 in 有.items() if p not in 自己}
        if not 有 and 看.角色(f) in 字表()['上下車的動作']:
            有 = {x.號: '前面提過的車' for x in 帳.提過.values() if x.類 != '人' and (not x.多) and (x.號 != f[5])}
        return list(有.items()) or ([] if 自己 == {'外'} else [('外', '前面沒有人有這樣東西')])

    def 變成(self, f, 看):
        if not 看.問:
            from 概念 import 交棒
            if (開 := 交棒.展開(f, 看)) is not None:
                return 開
        if (換 := 是誰的.換地方(f, 看)) is not None:
            return 換
        if not 看.問 and (要 := _問的(看)):
            前 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1]]
            if f[5] not in {o for _, o in 看.帳格(要)} and 是誰的.原本就在裡面(f, 前, 看):
                if 是誰的.說了別的地方(f, 看):
                    raise 分不清(f'找到的 {看.叫(f[5])} 是不是本來就有的，沒說')
                return []
            if f[6] == '全部' and (壞 := [g for g in 前 if g[0] == self.名 and g[4] == f[3] and 是誰的.原本就在裡面(g, 前, 看)]):
                底, = {g[4] for g in 前 if g[0] == '量' and g[3] == f[3] and 是誰的.小類(看.叫(壞[-1][5]), 看.叫(g[4]))} or {壞[-1][5]}
                return [[*f[:5], 底, 壞[-1][6]]]
        if f[6] == '全部':
            return [['取分', *f[1:6], '1', '現在']]
        if 看.問 and '+' in f'{f[3]}{f[4]}' and ('合計' in 看.問法):
            return [f]
        if 看.問 or not (要 := _問的(看)):
            return super().變成(f, 看)
        放著 = 看.角色(f).endswith('·放著')
        if '擁有' in 看.問法 and (放著 or {看.角色(f), 看.動詞(f)} & {*字表()['借的動作']}):
            return []
        if 放著 and 是誰的.問的沒說在不在身上(看):
            raise 分不清(f'{看.動詞(f)} 在別處的 {看.叫(f[5])} 還算不算有，沒說')
        事們 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != 要[1]]
        *事們, f = 換成問的單位.先換好([*事們, f], 要, 看)
        f = 是誰的.從哪拿(f, 事們, 看, {p for p, _ in 看.帳格(要)})
        有量 = {格 for g in 事們 if not 拿(g[0]).是事件 and (not (g[0] == '量' and 看.角色(g) == '剩下')) for 格 in 看.帳格(g)}
        早 = {(g[4], g[5]) for g in 事們 if g[0] == self.名 and g[1] != f[1] and (int(g[2][1:]) < int(f[2][1:]))}
        if (f[4], f[5]) in 有量 | 早 and (f[3], f[5]) not in 有量 | 早 and {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {'them', 'these', 'those', 'the', 'his', 'her', 'their', 'its'}:
            raise 分不清(f'那 {f[6]} 個 {看.叫(f[5])} 是 {看.叫(f[4])} 本來就有的裡面的，不是又多了')
        動 = 看.動詞(f)
        if 動 in 字表()['可能拿手上的來做'] and (f[4], f[5]) in 有量 | {(g[4], g[5]) for g in 事們 if g[0] == self.名 and int(g[2][1:]) < int(f[2][1:]) and (看.動詞(g) != 動)}:
            起 = {格: 位 for 格, 位, _ in 看.文們(f)}
            if 起.get('去', 起.get('物', 0)) < 起.get('物', 0) and (not {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {*字表()['又一次的字']}):
                raise 分不清(f'{動} 的 {f[6]} 個 {看.叫(f[5])} 是 {看.叫(f[4])} 手上那些，還是另外的，沒說')
        if (小 := ('裡' not in f[1] and (是誰的.歸到(f, 看.提過, 有量) or 是誰的.歸到(f, 看.提過, 有量 | 早)))):
            return [[*f[:5], 小, *f[6:]]]
        if f[5] in 看.提過 and 換成問的單位.單和質(看.叫(f[5]))[0] and (not any(((p, f[5]) in 有量 for p in f[3:5]))):
            裝的 = sorted({o for p, o in 有量 if p in f[3:5] and o in 看.提過 and 看.提過[o].字.lower().startswith(看.提過[f[5]].字.lower() + ' of ')})
            if len(裝的) > 1:
                raise 分不清(f'{看.叫(f[5])} 是哪一種，沒說')
            if 裝的:
                return [[*f[:5], 裝的[0], *f[6:]]]
        for 人, 物 in 看.帳格(要):
            if 人 in f[3:5] and 物 != f[5] and ({物, f[5]} <= {*看.提過}):
                (甲單, 甲質), (乙單, 乙質) = (換成問的單位.單和質(看.叫(物)), 換成問的單位.單和質(看.叫(f[5])))
                if 甲單 and 乙單 and (甲質 == 乙質 or not 甲質 or (not 乙質)):
                    if 甲單 != 乙單:
                        raise 分不清(f'{看.叫(物)} 和 {看.叫(f[5])} 單位不同，還不會換')
                    if (人, 物) in 有量 and (人, f[5]) not in 有量:
                        return [[*f[:5], 物, *f[6:]]]
        for 人, 物 in 看.帳格(要):
            if 人 in f[3:5] and 物 != f[5] and (not any((g[0] == '份' for g in 看.帳.事實))) and ({物, f[5]} <= {*看.提過}) and ((人, 物) in 有量) and ((人, f[5]) not in 有量) and (' of ' not in 看.提過[f[5]].字) and 看.提過[f[5]].字.lower().endswith(' ' + 看.提過[物].字.lower()):
                return [[*f[:5], 物, *f[6:]]]
        if len((大 := [物 for 人, 物 in 看.帳格(要) if 人 in f[3:5] and 物 != f[5] and ((人, 物) in 有量) and ((人, f[5]) not in 有量) and 是誰的.算在裡面(f[5], 物, 看.提過)])) == 1 and (not any((g[0] == '份' and g[3] != 大[0] for g in 看.帳.事實))):
            return [[*f[:5], 大[0], *f[6:]]]
        if (說不準 := next((物 for 人, 物 in 看.帳格(要) if 人 in f[3:5] and 物 != f[5] and ((人, 物) in 有量) and ((人, f[5]) not in 有量) and 是誰的.說不準在不在裡面(f[5], 物, 看.提過)), None)):
            raise 分不清(f'{看.叫(f[5])} 是不是那些 {看.叫(說不準)} 裡的，沒說')
        兩頭 = (f[3], f[5]) in 有量 and {'來', '去'} <= {格 for 格, _, _ in 看.文們(f)}
        for 人, 物 in 看.帳格(要):
            因們 = [是誰的.說不清((p, 物), f, 事們, 看, 有量, 看.角色(f), 兩頭) for p in 看.帳.可能是(人)]
            if all(因們) and '裡' not in f[1]:
                raise 分不清(因們[0])

        def 同樣(甲, 乙):
            名 = [看.提過[o].字 if o in 看.提過 else '' for o in (甲, 乙)]
            return 甲 == 乙 or not all(名) or 是誰的.小類(*名) or 是誰的.小類(*名[::-1])
        if '剩下' in 看.問法 and any((p == f[4] and 同樣(o, f[5]) for p, o in 看.帳格(要))) and (not any((拿(g[0]).是事件 and g[3] == f[4] for g in 事們))):
            raise 分不清('問剩下，可是只有拿進來、沒有拿走')
        return super().變成(f, 看)

    def 整理(self, 事們, 要, 看):
        for g in [g for g in 看.帳.事實 if g[0] == self.名 and any((是性質(x) and x[1] == '每個' for x in g))]:
            尾 = lambda o: 看.叫(o).lower().split()[-1]
            if (率 := next((r for r in 看.帳.事實 if r[0] == '率' and r[4] in (g[3], g[4]) and (r[5] in 看.提過) and (g[5] in 看.提過) and (r[5] != g[5]) and (尾(r[5]) == 尾(g[5])) and any((o in 看.提過 and 尾(o) == 尾(r[5]) for _, o in 看.帳格(要)))), None)):
                raise 分不清(f'每個 {看.叫(率[4])} 本來有 {率[6]} 個 {看.叫(率[5])}，又動了 {g[6]} 個，是不是同一種，沒接上')
        import 換成元
        return (換成元.換(事們, 要, 看), 要)

    def 沒算到(self, f, 要, 看):
        if (因 := self._整盒搬(f, 要, 看)):
            return 因
        填 = 看.帳.填
        頭們 = {填.get(x, x) for x in f[3:5]}
        寫到 = {填.get(x.號, x.號) for n, 們 in 看.帳.提到們 if n == int(f[1][1:].split('.')[0]) for x in 們}
        那裡 = {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {*字表()['指前面那裡的字']}
        for 處, 物 in 看.帳格(要):
            if 處 not in 頭們 and 處 in 看.提過 and (看.提過[處].類 != '人') and (處 in 寫到 or 那裡) and 看.同類(物, [填.get(f[5], f[5])]):
                return f"這件事寫到 {('那裡' if 處 not in 寫到 else 看.叫(處))}，{看.叫(處)} 的 {看.叫(物)} 有沒有跟著變，沒說"
        原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
        句 = 原.get(f[1][1:].split('.')[0], '')
        if f[3] == '外' or any((g[0] == self.名 and g[4] != f[4] and (原.get(g[1][1:].split('.')[0]) == 句) for g in 看.帳.事實)):
            return None
        字們 = {w.lower() for w in 句.rstrip('.').split()}
        if f[4] != '外' and 字們 & {*字表()['各還是一共沒說的字']} and ('each' not in 字們) and any((p == f[4] and 看.同類(o, [f[5]]) for p, o in 看.帳格(要))):
            return f'{句} 是各 {f[6]} 還是一共 {f[6]}，沒說'
        return None

    def _整盒搬(self, f, 要, 看):
        事們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        有量 = {格 for g in 事們 if not 拿(g[0]).是事件 for 格 in 看.帳格(g)}
        問們 = 看.帳格(要)
        底們 = {g[4] for g in 事們 if g[0] == '率' and g[5] in {o for _, o in 問們} and (not (g[5] in 看.提過 and 看.提過[g[5]].類 == '錢' and ('裝' not in 看.角色(g))))} & {*看.提過}
        if f[5] not in 看.提過 or f[5] in {o for _, o in 問們}:
            return None
        f = 是誰的.從哪拿(f, 事們, 看, {p for p, _ in 看.帳格(要)})
        for 底 in 底們:
            if f[5] not in 底們 and 看.提過[f[5]].字.lower().partition(' of ')[0].endswith(' ' + 看.提過[底].字.lower()):
                return f'{看.叫(f[5])} 裡有幾個，沒說'
            if f[5] == 底 and (因 := next((因 for 人, _ in 問們 if 人 not in f[3:5] and (因 := 是誰的.說不清((人, 底), f, 事們, 看, 有量, 看.角色(f)))), None)):
                return 因
        return None

    def 找(self, 要, 事們, 看):
        來, 去, 物 = 要[3:6]
        if '+' in f'{來}{去}':
            if '+' in 來 and '+' in 去:
                return (None, '好幾個人給好幾個人，誰給誰沒說')
            各 = [self.找([*要[:3], *((p, 去) if '+' in 來 else (來, p)), *要[5:]], 事們, 看) for p in (來 if '+' in 來 else 去).split('+')]
            缺 = next((因 for 式, 因 in 各 if 式 is None), None)
            return (None, 缺) if 缺 is not None else (' + '.join((式 for 式, _ in 各)), '')
        對上 = [f for f in 看.搬的們() if all((q in ('外', v) for q, v in zip((來, 去), f[3:5]))) and ('外' not in (來, 去) or _同一種動作(f, 要, 看))]
        中 = [f for f in 對上 if 看.同類(物, [f[5]])]
        if 來 == '外' and 看.動詞(要) in 動作是('收到'):
            if (別 := next((f for f in 看.搬的們() if f[4] == 去 and f[3] != '外' and (f not in 中) and 看.同類(物, [f[5]]) and (not _同一種動作(f, 要, 看))), None)):
                return (None, f'{看.叫(別[3])} {看.動詞(別)} 給 {看.叫(去)} 的，算不算收到，沒說')
            自 = [f for f in 中 if 看.動詞(f) in 動作是('收到')]
            if (重 := next((f for f in 自 for g in 中 if g not in 自 and g[6] == f[6] and (f[3] in ('外', g[3]))), None)):
                return (None, f'{看.叫(去)} 收到的 {重[6]} 個，是不是前面給的那 {重[6]} 個，沒說')
        中 = 中 or [f for f in 看.搬的們() if 來 == '外' and 性質(f).get('動手') == 看.叫(去) and (看.動詞(f) == 看.動詞(要)) and 看.同類(物, [f[5]])]
        日們 = 看.哪天(要)
        if 中 and ' of ' not in 看.叫(物) and (裝 := [看.叫(f[5]) for f in 對上 if 看.叫(f[5]).lower().endswith(' of ' + 看.叫(物).lower()) and (not 日們 or not 看.哪天(f) or 日們 <= 看.哪天(f)) and (not any((g[0] == '率' and f[1] in g[8:] for g in 看.事們)))]):
            return (None, f"{'、'.join(裝)} 裡有幾個沒說")
        天 = [看.哪天(f) for f in 中]
        if (日 := 看.哪天(要)):
            if 中 and (not all(天)):
                return (None, f"有的沒說是哪一天，不知道算不算 {'、'.join(sorted(日))} 的")
            中, 天 = ([f for f, d in zip(中, 天) if 日 <= d], [])
        中, 因 = 看.那裡的(要, 中)
        if 因:
            return (None, 因)
        各天 = len(天) > 1 and all(天) and (len({*map(frozenset, 天)}) == len(天))
        一起 = len(中) > 1 and len({f[1].split('.')[0] for f in 中}) == 1 and any(('裡' in f[1] for f in 中))
        if not 中 or (len(中) > 1 and '合計' not in 看.問法 and (not 各天) and (not 一起)):
            頭 = f'{看.叫(來)}→{看.叫(去)} 的 {看.叫(物)}：'
            return (None, f'{頭}表上有 {len(中)} 筆，不知道問哪一次' if 中 else 沒做過(f'{頭}表上沒有這件事'))
        if (比 := self._多買幾個(要, 中, 看)):
            return 比
        return (' + '.join(map(看.那筆的數, 中)), '')

    @staticmethod
    def _多買幾個(要, 中, 看):
        依 = lambda f: {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'}
        又, 少 = (用處的字('又一份'), 用處的字('比多少') - 用處的字('又一份') - {'多'})
        問少, 問又 = (bool(依(要) & 少), bool(依(要) & 又))
        if not (問少 or 問又) or 看.帳.提過.get(要[5]) is None:
            return None
        原 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
        人們 = {p for p in 要[3:5] if p != '外'}
        再買 = any((依(f) & 又 for f in 中)) or any((not str(f[6])[:1].isdigit() and 看.角色(f).split('·')[0] and any((d['原字'].split('@')[0].lower() in 用處的字('沒說幾個') for d in 語.取欄(看.帳.行們, '空'))) for f in 中))
        有過 = any((g[0] == '量' and g[3] in 人們 and 看.同類(要[5], [g[4]]) for g in 原))
        別 = [f for f in 看.搬的們() if f not in 中 and _同一種動作(f, 要, 看) and (看.動詞(f) == 看.動詞(要)) and 看.同類(要[5], [f[5]])]
        if not 問少 and (再買 or (有過 and (not 別))):
            return None
        if len(別) != 1 or len(中) != 1 or (有過 and (not 問少)):
            return (None, 題目沒說('多幾個是跟哪一筆比，沒說清楚'))
        大, 小 = (別[0], 中[0]) if 問少 else (中[0], 別[0])
        if all((str(f[6]).isdigit() for f in (大, 小))) and int(大[6]) <= int(小[6]):
            return (None, 題目沒說('多還是少，跟題目說的反過來'))
        return (f'{看.那筆的數(大)} - {看.那筆的數(小)}', '')

    def 入簿(self, 號, t, 參, 簿):
        來, 去, 物, 值 = 參[:4]
        簿.開帳(self.帳格(參))
        值 = 事實_比較.算(簿, *值[1:], 物, t) if isinstance(值, list) else 簿.值(值)
        簿.記數(號, 值)
        簿.寫(self.名, 號, t, 來, 去, 物, 值)
