# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 事實_份
import 事實_比較
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 拿, 登記, 題目沒說
from 基本.查 import 動作類, 字的用處
from 常識.兩半 import 另一半
from 讀者寫行 import 字表

def 寫明另一次(句先: str, 句後: str) -> bool:
    隔 = {*字表()['隔開先後的字'], *字表()['又一次的字']}
    import 數詞
    有數 = 數詞.說到數
    if 句先 == 句後 and any((w.lower() in 隔 and 有數(句先[:p]) and 有數(句先[p:]) for p, w in ((m.start(), m[0]) for m in re.finditer('[A-Za-z]+', 句先)))):
        return True
    字先, 字後 = ({w.lower() for w in re.findall('[A-Za-z]+', x)} for x in (句先, 句後))
    if 句先 != 句後 and 字後 & 隔:
        return True
    是時候 = lambda w: w in 字表()['哪天的字'] or {'一天裡的時段', '以前的日子', '今天'} & {*字的用處(w)}
    return any((是時候(w) for w in 字後 - 字先))

def 同一次(甲, 乙, 看) -> bool:
    哪一句 = getattr(看.帳, '哪一句', None)
    if 哪一句 is None:
        return False
    先, 後 = sorted((甲, 乙), key=lambda g: [int(x) for x in re.findall('\\d+', g[1])])
    return not 寫明另一次(哪一句(先), 哪一句(後))

def 說了兩次(看) -> tuple:
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    幾成 = [g for g in 們 if g[0] == '取分' and g[7:8] == ['現在'] and (g[3] != '外') and re.fullmatch('\\d+/\\d+', str(g[6])) and (g[1] in 看.源們)]
    if len(幾成) != 1:
        return ()
    f = 幾成[0]
    if any((not part.strip('0') for part in str(f[6]).split('/'))):
        return ()
    if {字.lower() for _, _, 字 in 看.文們(f)} & __import__('基本.查', fromlist=['x']).用處的字('其餘'):
        return ()
    if 事實_份.上一份(f[5], [g for g in 們 if g[0] == '份'], 看.提過):
        return ()
    幾個 = [g for g in 們 if g[0] == '移轉' and [*g[3:6]] == [*f[3:6]] and str(g[6]).isdigit() and (g[1] in 看.源們) and (看.動詞(g) == 看.動詞(f))]
    if len(幾個) != 1:
        return ()
    句 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
    原句 = [句.get(g[1][1:].split('.')[0]) for g in (f, 幾個[0])]
    前, 後 = sorted((int(g[2][1:]) for g in (f, 幾個[0])))
    隔著 = any((前 < int(g[2][1:]) < 後 for g in 們 if g[0] in ('移轉', '取分', '升降')))
    又一次 = 隔著 or (bool(原句[0]) and re.search(' and |\\bthen ', 原句[0]) is not None and (not re.search('\\d+/\\d+[^,]*,|, [^,]*\\d+/\\d+', 原句[0])))
    if 原句[0] and 原句[0] == 原句[1] and (not 又一次) and (not 寫明另一次(*原句)) and any(((f[3], f[5]) in 看.帳格(g) for g in 們 if g[0] == '量' and 'x' not in map(str, g))):
        return (f, 幾個[0], '')
    if any(((f[3], f[5]) in 看.帳格(g) for g in 們 if g[0] not in ('份', '做', '早於') and g is not f and (g is not 幾個[0]) and ('x' not in map(str, g)) and (not (g[0] == '量' and re.fullmatch('k\\d+', str(g[5])))))):
        return ()
    if not 同一次(f, 幾個[0], 看):
        return ()
    全 = int(幾個[0][6]) / F(f[6])
    return (f, 幾個[0], str(全)) if 全.denominator == 1 else ()

def 兩次成一次(f, 兩次, 看) -> list:
    成, 個, 全 = 兩次
    if not 全:
        return [] if f[1] == 成[1] else [f]
    先 = min((成, 個), key=lambda g: [int(x) for x in re.findall('\\d+', g[1])])
    if f[1] != 先[1]:
        return []
    量 = ['量', f'{f[1]}全', f't{int(f[2][1:]) - 1}', *個[3:6:2], 全]
    看.抄來源(f, 量, '持有')
    動 = ['移轉', f'{f[1]}次', f[2], *個[3:6], str(個[6])]
    看.抄來源(f, 動, 看.角色(f))
    return [量, 動]

def _剩下的補數(文們) -> set:
    if not any((w.lower() in ('but', 'except') for _, _, w in 文們)):
        return set()
    import 數
    return {str(1 - F(str(v[0].值))) for 格, _, w in 文們 if 格 == '值' and (v := 數.吃數(w)) and (0 < F(str(v[0].值)) < 1)}

def 是裝東西的車(字: str) -> bool:
    import 文法部件
    return 文法部件.主型(字.split()[-1]) in ('車', '容器')

@登記
class 取分(一種):
    名, 是事件, 搬東西 = ('取分', True, True)

    def 帳格(self, 參):
        return [(x, 參[2]) for x in 參[:2] if x != '外']

    def 少掉(self, 參):
        return [(參[0], 參[2])] if 參[0] != '外' else []

    def 可寫(self, 文們):
        return {*語.版本表()['底'], *(['1'] if any((w.lower() in 字表()['全部的字'] or {'全部', '每一個'} & {*字的用處(w)} for _, _, w in 文們)) else ()), *_剩下的補數(文們)}

    def 其實是(self, 參, 源, 本句, 前面):
        長的 = {f[3] for f in 前面 if f[0] == '尺寸' and f[4] == '長'}
        if any((x[0] == '文' and x[1].split('@')[0] == '物' and (len(str(x[2]).split()) > 1) for x in 源[6:])):
            return None
        if 參[1] != '外' or len(長的) != 1 or (not (參[2] in 長的 or (str(參[2]).startswith('空') and (not any((f[0] == '量' for f in 前面)))))) or (not re.fullmatch('\\d+/\\d+', str(參[3]))):
            return None
        return ('升降', [next(iter(長的)), '無', '降', '成', '無', 參[3]], [*源[:4], '自己變', 源[5], *(x for x in 源[6:] if x[0] == '文' and x[1].split('@')[0] in ('值',))])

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
        if 空['原字'] == 'other' and any((g[0] == '份' and str(g[5]).strip('"') and (not 另一半(str(g[5]).strip('"'))) and (看.換(g[4], 帳.填) == 看.換(f[5], 帳.填)) for g in 帳.事實)):
            return (None, 'other 是前面那種以外的，那些有幾個還沒寫到表上')
        f, t = (看.換(f, 帳.填), int(f[2][1:]))
        前 = next((g for g in (看.換(g, 帳.填) for g in 帳.事實) if g[0] == self.名 and int(g[2][1:]) == t - 1), None)
        先拿 = next((g for g in (看.換(g, 帳.填) for g in 帳.事實) if g[0] == '移轉' and int(g[2][1:]) == t - 1), None)
        if 先拿 and 先拿[3] == f[3] and (先拿[5] == f[5]) and _各拿一份(先拿, f, 看):
            return (None, f'{f[6]} 是原來那些的，還是剩下的，沒說')
        if 前 and 前[5] == f[5] and re.fullmatch('[\\d/]+', 前[6] + f[6]) and _一整個(f, 看):
            早 = [g for g in (看.換(g, 帳.填) for g in 帳.事實) if g[0] == self.名 and g[5] == f[5] and (int(g[2][1:]) < t)]
            if sum((F(g[6]) for g in 早)) + F(f[6]) > 1:
                return (None, f"同一個分了 {'、'.join((g[6] for g in 早))} 又分 {f[6]}，超過一整個")
            return (f't{_底時(int(早[0][2][1:]), 早[0][7])}', f'跟 {早[0][1]} 同一份：一整個東西的幾分之幾')
        隔 = _隔開(前, f, 看)
        預設 = self._them哪一批(f, t, 看, 隔)
        if 隔 or not 前 or (前[3], 前[5]) != (f[3], f[5]) or (not re.fullmatch('[\\d/]+', 前[6] + f[6])):
            return 預設
        句甲, 句乙 = (int(x[1][1:].split('.')[0]) for x in (前, f))
        一句 = 句乙 - 句甲 <= 看.同句
        if not 一句 and 看.動詞(前) != 看.動詞(f):
            return 預設
        if not 一句 and F(前[6]) + F(f[6]) <= 1 and _各拿一份(前, f, 看):
            if any((g[0] == '量' and 看.角色(g).endswith('·一起分') for g in 帳.事實)):
                return (f't{_底時(int(前[2][1:]), 前[7])}', f'跟 {前[1]} 同一份：一起分的那一堆，一個人幾分之幾')
            return (None, f'{f[6]} 是原來那些的，還是剩下的，沒說')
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
        import 事實_結果
        if (次 := 事實_結果.換成幾次(f, 看)):
            return [次]
        if __import__('事實_整份').說的是整個(f, 看):
            return []
        if '+' in str(f[3]) and str(f[6]) == '1':
            拆自 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
            同句 = lambda 號: 拆自.get(號[1:].split('.')[0], 號.split('.')[0])
            主們 = {看.換(x, 看.帳.填)[3] for x in 看.帳.事實 if x[0] == '做' and 同句(x[1]) == 同句(f[1])} & {*f[3].split('+')}
            if len(主們) == 1 and f[4] not in 主們:
                return [[*f[:3], *主們, *f[4:]]]
        if '+' in str(f[3]) and str(f[6]) == '1' and ('+' not in str(f[4])):
            有的 = {g[3] for g in (看.換(x, 看.帳.填) for x in 看.帳.事實) if g[1] != f[1] and (g[0] == '量' and g[4] == f[5] or (g[0] == '移轉' and f[5] == g[5]))}
            if {*f[3].split('+')} <= 有的 | {g[4] for g in (看.換(x, 看.帳.填) for x in 看.帳.事實) if g[0] == '移轉' and g[5] == f[5]}:
                出 = [[f[0], f'{f[1]}人{k}', f[2], p, *f[4:]] for k, p in enumerate(f[3].split('+'), 1)]
                for g in 出:
                    看.源們[g[1]] = 看.源們[f[1]]
                return 出
        super().變成(f, 看)
        if not 看.問 and (兩次 := 說了兩次(看)) and (兩次[0][1] == f[1]):
            return 兩次成一次(f, 兩次, 看)
        if f[7:8] == ['最初'] and (原 := _原來是哪時候(f, 看)):
            f = [*f[:7], 原, *f[8:]]
        if not 看.問 and _其餘沒前文(f, 看) and (not (_寫明其他的(f, 看) and 事實_份.其他的幾個(f, 看) is not None)):
            壞 = [g for g in 看.帳.事實 if g[0] == '份' and 另一半(str(g[5]).strip('"'))]
            if len(壞) == 1 and (not any((拿(g[0]).是事件 for g in 看.帳.事實 if g[1] != f[1] and g[0] not in ('源', '早於')))) and (幾 := 事實_份.一份幾個(壞[0], False, f, 看)):
                出 = ['移轉', *f[1:6], 幾]
                看.抄來源(f, 出, 看.角色(f))
                return [出]
            raise 分不清('the rest 是哪些以外的，沒說')
        if not 看.問 and f[3] == '外' and 看.角色(f).endswith('·那堆'):
            raise 分不清(f'{f[6]} 是從哪裡拿的，沒說')
        if isinstance(f[3], str) and f[3] in 看.提過 and (看.提過[f[3]].類 in ('物品', '容器')) and ('/' in str(f[6])) and (動作類(看.動詞(f)) == '拿到') and (處 := [d['值'] for d in 語.取欄(看.帳.行們, '歸') if d['代號'] == f[1] and d['哪種'] == '在哪' and 是裝東西的車(d['值'])]) and (處[0] != 看.叫(f[3]).lower()):
            raise 分不清(題目沒說(f'說的是 {處[0]} 裡的 {看.叫(f[5])}，前面說的在 {看.叫(f[3])}'))
        if not 看.問 and f[4] == '外' and 看.角色(f).endswith('·那堆') and (len((主 := _誰有那堆(f, 看))) == 1) and (f[3] not in (*主, '外')):
            非人 = lambda x: x in 看.提過 and 看.提過[x].類 not in ('人', '一群人', '動物')
            if f[3] != f[5] and 非人(f[3]) and all(map(非人, 主)):
                raise 分不清(題目沒說(f'{看.叫(f[3])} 有幾個 {看.叫(f[5])}，跟前面說的是不是同一批，沒說'))
            先 = [g for g in 看.帳.事實 if (g[0] == self.名 or (g[0] == '移轉' and g[4] == '外')) and g[1] != f[1] and (g[5] == f[5]) and (int(g[2][1:]) < int(f[2][1:])) and (g[3] != f[3])]
            if 先 and f[6] != '1' and any((格 == '底' for 格, _, _ in 看.文們(f))):
                raise 分不清(f'{f[6]} 是原來那些的，還是剩下的，沒說')
            那種 = {o for o in 看.有.get(next(iter(主)), ()) if _就是那種(o, f[5], 看)}
            return [_換主(f, next(iter(主)), next(iter(那種)) if len(那種) == 1 else f[5])]
        誰 = f[4] if f[3] == '外' and 看.角色(f) == '變多' else f[3]
        有 = 看.有.get(誰, ())
        if not 看.問 and f[3] != '外' and (_寫明其他的(f, 看) or any((g[1] == f[1] and g[7:8] == ['現在'] for g in 看.帳.事實))) and (not any((g[0] in ('移轉', '取分') and g[1] != f[1] and (int(g[2][1:]) < int(f[2][1:])) and (f[3] in 看.換(g, 看.帳.填)[3:5]) for g in 看.帳.事實))) and ((幾 := 事實_份.其他的幾個(f, 看)) is not None):
            走 = 幾 * F(f[6])
            if 走.denominator != 1:
                raise 分不清(f'其他的 {看.叫(f[5])} 的 {f[6]} 不是整數')
            return 拿('移轉').變成(['移轉', *f[1:6], str(走)], 看)
        if 看.問 or 誰 == '外' or f[5] in 有:
            return [f]
        if any((g[0] == '率' and g[4] in 有 and (g[5] == f[5]) and ('x' not in g) for g in (看.換(x, 看.帳.填) for x in 看.帳.事實))):
            return [f]
        if f[7:8] == ['現在'] and (份 := 事實_份.那一份幾個(f, 看)):
            return 拿('移轉').變成(_那一份的幾成(f, *份, 看), 看)
        if (裡 := 事實_份.上一份(f[5], [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[0] == '份'], 看.提過)):
            主 = 裡[0][3]
            if any((格 == '物' and re.search('(?i)\\b(?:rest|remaining|others?|them|it)\\b', 字) or (格 == '底' and re.search('(?i)\\brest\\b', 字)) for 格, _, 字 in 看.文們(f))):
                raise 分不清(f'the rest 是剩下的全部，還是剩下的 {看.叫(f[5])}，沒說')
            if 誰 == 主:
                return [f]
            if 誰 == f[3] and (主 == '那裡' or (主 in 看.提過 and 看.提過[主].類 != '人')):
                return [_換主(f, 主, f[5])]
            raise 分不清(f'表上沒有 {看.叫(誰)} 的 {看.叫(f[5])}，不知道是哪一份的 {f[6]}')
        if f[5] in 看.提過 and 看.提過[f[5]].類 != '錢' and any((o in 看.提過 and 看.叫(f[5]).lower().endswith(' ' + 看.叫(o).lower()) and (not 看.叫(f[5]).lower().startswith('own ')) for o in 有)):
            raise 分不清(題目沒說(f'{看.叫(f[5])} 有幾個，沒說'))
        if f[3] == 誰 != f[5] and f[5] in 看.提過 and (看.提過[f[5]].類 == '容器') and (len((裝 := [o for o in 看.有.get(f[5], ()) if o in 看.提過])) == 1) and (not 有):
            return [_換主(f, f[5], 裝[0])]
        同 = [o for o in 有 if f[5] in 看.提過 and o in 看.提過 and (看.提過[o].類 == 看.提過[f[5]].類 == '錢' or 看.提過[f[5]].字 in (看.提過[o].字.split('·')[0], 看.提過[o].字.partition(' of ')[2]))]
        if not 同 and f[5] in 看.提過 and (看.提過[f[5]].字.lower() in 字表()['手上那些錢']):
            同 = [o for o in 有 if o in 看.提過 and 看.提過[o].類 == '錢']
        if not 同 and len(有) == 1 and (f[5] in 看.提過) and (看.提過[f[5]].字.lower() in 字表()['泛稱的量']):
            同 = [*有]
        if not 同 and any(((誰, f[5]) in 看.帳格(看.換(g, 看.帳.填)) for g in 看.帳.事實 if g[0] == '量' and 'x' not in g and (看.說的時候(g) == '現在'))):
            return [f]
        if not 同 and len(有) == 1 and (f[4] == '外' or _先說哪一份(f, 看)) and (f[5] in 看.提過) and (看.提過[f[5]].字.lower() in {*__import__('概念.比例', fromlist=['字']).字['一份']} - {'amount', 'part'}):
            同 = [*有]
        if not 同 and f[5] in 看.提過:
            from 常識 import 集合
            查 = {o: 集合.屬於(看.叫(o).lower().split()[-1], 看.叫(f[5]).lower().split()[-1], 用候選=False) for o in 有 if o in 看.提過}
            同 = [] if any((r['種'] == '疑' for r in 查.values())) else [o for o, r in 查.items() if r['種'] == '答' and r['值'] == 1]
        if not 同 and (裝著 := _桶裡的(f, 誰, 看)) and (not 有 or 誰 == 裝著[0]):
            return [_換主(f, *裝著)]
        if len(同) != 1:
            if f[6] != '1' and any((格 == '底' and 字.lower() == 'them' for 格, _, 字 in 看.文們(f))) and any((g[0] == '移轉' and g[4] == '外' and (g[3] not in (f[3], '外', '那裡')) and (g[5] == f[5]) and (int(g[2][1:]) < int(f[2][1:])) for g in [看.換(x, 看.帳.填) for x in 看.帳.事實])):
                raise 分不清(題目沒說(f'{f[6]} 是原來那些的，還是剩下的，沒說'))
            import 是誰的
            假 = ['移轉', *f[1:7]]
            if 誰 == f[3] and (換 := 是誰的._只有一堆(假, [看.換(g, 看.帳.填) for g in 看.帳.事實], 看, ())) != 假:
                return [_換主(f, 換[3], f[5])]
            if f[6] == '1' and 誰 == f[3] and (len((堆 := {(g[3], g[4]) for g in (看.換(x, 看.帳.填) for x in 看.帳.事實) if g[0] == '量' and 'x' not in g})) == 1) and any((格 in ('物', '值') and _是其餘的字(字) for 格, _, 字 in 看.文們(f))):
                return [_換主(f, *堆.pop())]
            raise 分不清(f'表上沒有 {看.叫(誰)} 的 {看.叫(f[5])}，不知道是哪一份的 {f[6]}')
        import 事實_移轉
        要 = 事實_移轉.問的(看)
        if 要 and 要[0] == '量' and (要[4] in 看.提過) and 看.叫(同[0]).lower().startswith(看.叫(要[4]).lower() + ' of '):
            同 = [要[4]]
        return [[*f[:5], 同[0], *f[6:]]]

    def 入簿(self, 號, t, 參, 簿):
        來, 去, 物, 值, 底, *_ = 參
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

def _原來是哪時候(f, 看) -> str:
    誰, 物 = (看.帳.填.get(f[3], f[3]), 看.帳.填.get(f[5], f[5]))
    事 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('量', '移轉', '取分') and 'x' not in g and ((誰, 物) in 看.帳格(g))]
    if any((g[0] == '量' and g[2] == 't0' for g in 事)):
        return ''
    來的 = []
    for g in sorted(事, key=lambda g: int(g[2][1:])):
        if g[0] != '移轉' or g[4] != 誰:
            break
        來的.append(g[2])
    return 來的[-1] if 來的 else ''

def _桶裡的(f, 誰: str, 看) -> tuple:
    叫 = lambda x: 看.叫(x).lower() if x in 看.提過 else ''
    裝們 = {(p, o) for p, 們 in 看.有.items() if p in 看.提過 and (看.提過[p].類 == '容器' or any((g[0] == '裝載' and g[3] == p for g in 看.帳.事實))) for o in 們 if o in 看.提過 and 看.提過[o].類 == '單位'}
    if len(裝們) != 1 or f[5] not in 看.提過 or any((f[5] in map(str, g[3:6]) for g in 看.帳.事實 if g[1] != f[1] and g[0] in ('量', '移轉'))):
        return ()
    (桶, 單), = 裝們
    詞 = (叫(f[5]).split() or [''])[-1]
    像 = 詞.rstrip('s') == 叫(單).split(' of ')[0].rstrip('s') or (not 看.提過[f[5]].多 and 看.提過[f[5]].類 not in ('人', '容器', '地方'))
    return (桶, 單) if 像 and (誰 in ('外', '那裡', 桶) or (看.提過.get(誰) and 看.提過[誰].類 == '人')) else ()

def _換主(f, 主: str, 物: str) -> list:
    return [*f[:3], 主, f[4], 物, *f[6:], *([] if 性質(f).get('動手') else [['性質', '動手', f[3]]])]

def _是其餘的字(字: str) -> bool:
    from 基本.查 import 用處的字
    return bool({*字.lower().split()} & 用處的字('其餘'))

def _先說哪一份(f, 看) -> bool:
    import 補空格
    位 = {格: p for 格, p, _ in 看.文們(f)}
    if 看.角色(f) == '變多' or '來' not in 位 or '去' not in 位:
        return False
    if 位['來'] < 位.get('物', -1) < 位['去']:
        return True
    性 = next((字表()['代名詞'].get(字.lower(), {}).get('性別') for 格, _, 字 in 看.文們(f) if 格 == '依' and 字.lower() in 字表()['代名詞']), None)
    來性, 去性 = (補空格.性別(看.叫(x) or '') if 看.叫(x) else None for x in f[3:5])
    return 性 is not None and 來性 == 性 and (去性 not in (性, None))

def _那一份的幾成(f, 份, 幾, 看) -> list:
    早 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('移轉', '取分') and g[1] != f[1] and (int(g[2][1:]) < int(f[2][1:])) and (f[3] in g[3:5])]
    if any((g[5] == 份[4] or (g[5] == f[5] and (not re.fullmatch('\\d+', g[6]))) for g in 早)):
        raise 分不清(題目沒說(f'{看.叫(份[4])} 進出過，{看.叫(f[5])} 那時候有幾個，沒說'))
    走 = (幾 + sum((int(g[6]) * (1 if g[4] == f[3] else -1) for g in 早 if g[5] == f[5]))) * F(f[6])
    if 走.denominator != 1 or 走 < 0:
        raise 分不清(f'{看.叫(f[5])} 的 {f[6]} 不是整數')
    return ['移轉', *f[1:6], str(走)]

def _就是那種(o, 物, 看) -> bool:
    return o == 物 or (o in 看.提過 and 物 in 看.提過 and (看.叫(o).lower().partition(' of ')[2] == 看.叫(物).lower()))

def _誰有那堆(f, 看) -> set:
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and 'x' not in g and (int(g[2][1:]) <= int(f[2][1:]))]
    裝 = {g[4] for g in 前 if g[0] == '率' and g[5] in 看.提過 and _就是那種(g[5], f[5], 看)}
    return {g[3] for g in 前 if (g[0] == '量' or (g[0] == '裝載' and 看.角色(g) == '載著')) and (_就是那種(g[4], f[5], 看) or g[4] in 裝)} | {g[4] for g in 前 if g[0] == '移轉' and g[5] in 裝} - {'外'} | {g[4] for g in 前 if g[0] == '移轉' and _就是那種(g[5], f[5], 看)} - {'外'}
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

def _一整個(f, 看) -> bool:
    import 文法部件
    from 基本.查 import 用處的字
    if f[5] not in 看.提過 or 看.提過[f[5]].多 or 看.提過[f[5]].類 in ('人', '錢', '時間', '動物'):
        return False
    寫 = {w.lower() for 格, _, 字 in 看.文們(f) if 格 in ('物', '底', '值') for w in 字.split()}
    return 看.叫(f[5]).lower().split()[-1] not in 文法部件.字表()['不可數名詞'] and any((格 == '物' for 格, _, _ in 看.文們(f))) and (not 寫 & {*用處的字('其餘'), *字表()['同一批的字']})

def _各拿一份(前, f, 看) -> bool:
    from 基本.查 import 用處的字
    人 = lambda x: x in 看.提過 and 看.提過[x].類 == '人'
    return f[3] != '外' and (not 人(f[3])) and 人(前[4]) and 人(f[4]) and (前[4] != f[4]) and (not any((w.lower() in 用處的字('其餘') for 格, _, 字 in 看.文們(f) if 格 in ('物', '底', '值') for w in 字.split())))

def _底時(t: int, 底: str) -> int:
    return 0 if 底 == '最初' else t - 1 if 底 == '現在' else int(底[1:])

def _寫明其他的(f, 看) -> bool:
    return any((格 == '底' and 字.lower() == 'other' for 格, _, 字 in 看.文們(f)))

def _其餘沒前文(f, 看) -> bool:
    from 基本.查 import 用處的字
    字們 = {格: w.lower() for 格, _, w in 看.文們(f)}
    if not {*字們.values()} & 用處的字('其餘'):
        return False
    沒名字 = 字們.get('物') in 用處的字('其餘')
    前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and 拿(g[0]).是事件 and (int(g[2][1:]) < int(f[2][1:]))]
    前 = [[*g[:3], 拿('移轉').後面說其餘(g, 看) or g[3], *g[4:]] if g[0] == '移轉' else g for g in 前]
    自己的 = f[3] in 看.提過 and 看.提過[f[3]].類 in ('人', '動物') and any((g[0] == '量' and (f[3], f[5]) in 看.帳格(看.換(g, 看.帳.填)) for g in 看.帳.事實))
    return not any((g[0] not in ('移轉', 取分.名) or (f[3], f[5]) in 看.帳格(g) or (not 自己的 and f[5] in (o for _, o in 看.帳格(g))) or (沒名字 and f[3] in (p for p, _ in 看.帳格(g))) for g in 前))
