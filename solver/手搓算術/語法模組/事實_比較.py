# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
import 詞形
from 基本.查 import 動作類
from 事實種類 import 一種, 分不清, 分著有, 動手的, 性質, 拿, 沒做過, 登記, 題目沒說

def _動了沒說幾個(f, 看) -> bool:
    動們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '移轉' and g[5] == f[5] and {*g[3:5]} & {*f[3:5]}]
    return sum((re.fullmatch('k\\d+', str(g[6])) is not None for g in 動們)) == 1

def _前面裝著的(f, 看) -> list:
    事們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1]]
    是地方 = lambda p: p in 看.帳.提過 and p != f[3] and (看.帳.提過[p].類 not in ('人', '動物'))
    裝什麼 = {}
    for g in 事們:
        if g[0] == '裝載':
            裝什麼.setdefault(g[3], set()).add(g[4])
        elif g[0] == '量':
            for p, o in 看.帳格(g):
                裝什麼.setdefault(p, set()).add(o)
    每裡 = {(g[4], g[5]) for g in 事們 if g[0] == '率'}
    return [p for p, 物們 in 裝什麼.items() if 是地方(p) and p not in {底 for 底, _ in 每裡} and (f[5] in 物們 or any(((o, f[5]) in 每裡 for o in 物們)))]

def 第幾個(空, f, 看) -> tuple | None:
    字, _, 位 = 空['原字'].rpartition('@')
    序 = __import__('概念.比較', fromlist=['字表']).字表()['第幾個']
    頭字 = 字.lower().split()[:1]
    if 空['缺'] != '人' or not 頭字 or 頭字[0] not in 序 or (f[3] not in 看.帳.提過):
        return None
    本, 甲 = (int(f[1][1:].split('.')[0]) if f[1][1:].split('.')[0].isdigit() else 10 ** 9, 看.帳.提過[f[3]])
    頭 = lambda x: x.字.lower().split()[-1]
    前 = [x.號 for k, 們 in sorted(看.帳.提到們, key=lambda y: y[0]) if k < 本 for x in 們 if x.號 != f[3] and x.類 == 甲.類]
    if (叫 := [h for h in dict.fromkeys(前) if not 看.帳.提過[h].多 and 看.帳.提過[h].字.lower() == 字.lower()]):
        return (叫[0], '前面就叫這個名字')
    們 = [h for h in dict.fromkeys(前) if not 看.帳.提過[h].多 or 甲.多] or list(dict.fromkeys(前))
    同 = [h for h in 們 if 頭(看.帳.提過[h]) == 頭(甲)] or 們
    k = [*序].index(頭字[0])
    return (同[k], f'說到的第 {k + 1} 個') if k < len(同) and (k or len(同) == 1 or 頭(看.帳.提過[同[0]]) == 頭(甲)) else None

def _同樣的那個(f, 看) -> tuple:
    頭 = lambda h: 詞形.單((w := 看.叫(h).lower().split()[-1])) or w
    有們 = {(g[3], g[4]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and g[0] in ('量', '裝載') and (g[3] != f[3]) and ({g[3], g[4]} <= {*看.帳.提過}) and (頭(g[3]) == 頭(f[3]))}
    return 有們.pop() if len(有們) == 1 else ()

@登記
class 比較(一種):
    名, 說有多少 = ('比較', True)
    兩邊比 = True

    def 哪個動作(self, 參, 角色: str) -> str:
        return 性質(參).get('事') or super().哪個動作(參, 角色)

    def 發生(self, 參):
        return '事' in 性質(參)

    def 帳格(self, 參):
        return [(p, 參[2]) for x in 參[:2] if x != '外' for p in str(x).split('+')]

    def 旁邊的人(self, 參, 代):
        們 = super().旁邊的人(參, 代)
        return 們[::-1] if 們 else 們

    def 可寫(self, 文們):
        return {'多成', '少成', *self.比寫的(文們), *(['1'] if any((格 == '值' and re.match('(?i)(?:as |(?:the )?same\\b)', 字) for 格, _, 字 in 文們)) else ())}

    def 補(self, 空, f, 看):
        if (誰 := 第幾個(空, f, 看)):
            return 誰
        動 = 性質(f).get('事')
        if not 動 and (not 看.問) and (空['缺'] == '東西') and (not 空['原字']) and (空['代號'] == f[5]) and (同 := _同樣的那個(看.換(f, 看.帳.填), 看)) and (看.換(f, 看.帳.填)[4] == 同[0]):
            return (同[1], '跟它比的那個，前面只說過這一樣')
        if 'x' in f and 空['缺'] == '人' and (not 空['原字']) and (空['代號'] == f[4]) and [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '目標' and g[3] == f[3] and (g[6] == '有') and 看.同類(f[5], [g[4]])]:
            return (f[3], '跟自己要的那麼多比')
        if not 動 and (not 看.問) and ('那堆' not in 性質(f)) and (空['缺'] == '人') and (not 空['原字']) and (空['代號'] == f[4]) and (f[3] in 看.帳.提過) and (看.帳.提過[f[3]].類 != '人'):
            有 = {p for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] for p, o in 看.帳格(g) if o == f[5] and p not in ('外', f[3])}
            if not 有 and f[5] not in 看.帳.提過 and (同 := _同樣的那個(f, 看)):
                return (同[0], '前面同一種的只有它說過有幾個')
            裝著的 = _前面裝著的(f, 看)
            if len({*有, *裝著的}) == 1 and 有:
                return (*有, '前面只有這裡說過有幾個')
            if len({*有, *裝著的}) == 1:
                return (裝著的[0], '前面裝著這樣東西的只有它')
            裝得下 = {g[3] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '率' and g[1] != f[1] and (性質(g).get('上限') is not None) and (g[3] in 看.帳.提過) and (g[3] != f[3]) and (str(f[5]).startswith('空') or f[5] == g[5])}
            if not 有 and (not 裝著的) and (len(裝得下) == 1) and (not any((g[0] == '量' for g in 看.帳.事實 if g[1] != f[1]))):
                return (*裝得下, '前面說過裝得下多少的只有它')
            if len({*有, *裝著的}) > 1 or not any((g[0] == '量' for g in 看.帳.事實 if g[1] != f[1])):
                return (None, 題目沒說('跟哪裡比'))
        if 動 and '給' in 性質(f) and (not 看.問) and (空['缺'] == '人') and (空['代號'] == f[3]) and (空['原字'].split('@')[0].lower() in ('he', 'she')):
            import 補空格
            性, 收 = ({'he': 'm', 'she': 'f'}[空['原字'].split('@')[0].lower()], 性質(f)['給'].strip('"'))
            候 = [h for h, x in 看.帳.提過.items() if x.類 == '人' and x.字[0].isupper() and (x.字 != 收) and (補空格._性別(x.字) in (性, None, ''))]
            if len(候) == 1:
                return (候[0], '不是收的那個人')
        if 動 and 空['缺'] == '人' and (not 空['原字']) and (f[3] == f[4] == 空['代號']):
            前 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != f[1]]
            們 = {p for g in 前 if 拿(g[0]).是事件 and 看.動詞(g) == 看.原形(動) for p, o in 看.帳格(g) if p != '外' and 看.同類(看.換(f, 看.帳.填)[5], [o])}
            if len(們) == 1:
                return (們.pop(), '前面同一種事記在那裡')
            return None if 們 or any((x.類 in ('人', '動物') for x in 看.帳.提過.values() if x.號 != f[5])) else ('那裡', '整題沒說是誰的，記在那裡')
        if 動 and (not 看.問) and (空['缺'] == '人') and (空['代號'] == f[4]) and (not 空['原字']):
            他 = 看.換(f[3], 看.帳.填)
            前 = _比哪筆(看.換(f, 看.帳.填), 動, 看)
            if len(前) == 1:
                return (他, '他自己前面那一次')
            return (None, 題目沒說('跟自己哪一次比')) if 前 else None
        if not 動 or 空['缺'] != '人' or 空['代號'] != f[4] or (f[3] == f[4]) or (not _說是哪天(空['原字'].rpartition('@')[0])):
            return None
        帳 = 看.帳
        f = 看.換(f, 帳.填)
        前 = _比哪筆(f, 動, 看)
        if len(前) != 1:
            return (None, f"跟{('哪一次' if 前 else '什麼')}比沒說清楚：{空['原字'].rpartition('@')[0]}")
        return (f[3], f'寫了另一天、沒說跟誰比：跟自己 {前[0][1]} 那次比')

    def 後面才說(self, f, 代, 帳) -> set:
        if f[5] != 代 or '事' in 性質(f):
            return set()
        return {o for 誰 in 帳.可能是(f[4]) for o, _ in 帳.有的(誰, f[1])}

    def 變成(self, f, 看):
        動 = 性質(f).get('事')
        super().變成(f if 動 or 看.問 else [*f[:4], '', *f[5:]], 看)
        if not 動 and (not 看.問) and (看.說的時候(f) == '現在') and any((g[0] == '量' and g[3] == f[3] and (g[5 if len(g) > 6 else 4] == f[5]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and 'x' not in g)) and (not _動了沒說幾個(f, 看)):
            raise 分不清(f'{看.叫(f[3])} 以前有幾個說過了，現在又用比較講，中間變了多少還不會算')
        動, 甲, 乙, 物, 型, 值 = (性質(f).get('事'), *f[3:8])
        if (底數 := 性質(f).get('底數')) and (not 動) and (not 看.問):
            出 = ['量', *f[1:3], 甲, 物, 從數算(底數, 型, 值)]
            看.抄來源(f, 出, '持有')
            return [出]
        if 性質(f).get('哪天') and (not 看.問):
            return [self._那天有(f, 看)]
        if not 動 or 看.問:
            return [f]
        型, 值 = 化(型, 值)
        if '給' in 性質(f):
            return [self._給誰的(f, 看, 甲, 乙, 物, 動, 型, 值)]
        if (質 := {k: v for k, v in 性質(f).items() if k in ('底時', '底事', '底數')}):
            if 看.原形(質.get('底事', '')) == 'plan':
                return []
            return [self.照底算(f, 看, 甲, 乙, 物, 型, 值, 質)]
        if (兩格 := self._合起來說過(f, 看, 甲, 乙, 物, 動)):
            return [['比較', *f[1:3], *兩格, 物, 型, 值]]
        try:
            g = _那次(乙, 物, 動, 看, _哪天(f, 看))
        except 分不清:
            if (g := _後面那次(乙, 物, 動, 看, {f[1]})) is None:
                if (反 := self._倒著算(f, 看, 甲, 乙, 物, 動, 型, 值)) is None:
                    raise
                return [反]
        新 = ['移轉', *f[1:3], *(甲 if x == 乙 else x for x in g[3:5]), g[5], ['算', 型, 看.那筆的數(g), 值]]
        看.抄來源(f, 新, 看.角色(g) if 看.動詞(g) == 看.原形(動) else 看.原形(動))
        return [新]

    @staticmethod
    def _合起來說過(f, 看, 甲, 乙, 物, 動) -> tuple:
        各 = {x: [g for g in 看.搬的們() if g[1] != f[1] and x in g[3:5] and 看.同類(物, [g[5]]) and (看.動詞(g) == 看.原形(動))] for x in (甲, 乙)}
        if all((len(們) == 1 and re.fullmatch('k\\d+', str(們[0][6])) for 們 in 各.values())) and len({們[0][1].rpartition('.')[0] for 們 in 各.values()}) == 1:
            return tuple((們[0][6] for 們 in 各.values()))
        return (甲, 乙) if 甲 != 乙 and (not any(各.values())) and 分著有(看, 看.原形(動), 物, 甲, 乙) else ()

    def _給誰的(self, f, 看, 甲, 乙, 物, 動, 型, 值):
        位 = {p for 格, p, 字 in 看.文們(f) if 格 == '依' and 字 == 性質(f)['給'].strip('"')}
        收 = next((x.號 for k, 們 in 看.帳.提到們 if k == int(f[1][1:].split('.')[0]) for x in 們 if x.位 in 位 or any((x.位 <= p < x.位 + len(x.字) + 4 for p in 位))), None)
        if 收 is None or 收 == 甲:
            raise 分不清('給誰，沒說清楚')
        們 = [g for g in 看.搬的們() if g[1] != f[1] and 看.同類(物, [g[5]]) and (看.動詞(g) == 看.原形(動))]
        從 = lambda g: 動手的(g, 看) or g[3] if g[3] == '外' else g[3]
        中 = [g for g in 們 if 從(g) == 甲 and g[4] not in (收, '外')] if 甲 == 乙 else [g for g in 們 if 從(g) == 甲 and g[4] == 乙] + [g for g in 們 if 從(g) == 乙]
        中 = 中 or 們 if 甲 == 乙 else 中
        if not 中 and (為 := self._買給動物(f, 看, 甲, 乙, 們)):
            新 = ['移轉', *f[1:3], '外', 甲, 為[5], ['算', 型, 看.那筆的數(為), 值]]
            看.抄來源(f, 新, 看.原形(動))
            return 新
        if len(中) != 1:
            raise 分不清(f'{動} 了 {len(中)} 次，不知道跟哪一次比' if 中 else 沒做過(f'{看.叫(乙)} 那次 {動} 多少，沒說'))
        外來 = 中[0][3] == '外'
        新 = ['移轉', *f[1:3], '外' if 外來 else 甲, 收, 中[0][5], ['算', 型, 看.那筆的數(中[0]), 值], *(x for x in 中[0][7:] if 外來 and 甲 == 從(中[0]))]
        看.抄來源(f, 新, 看.原形(動))
        return 新

    @staticmethod
    def _給過(甲, 誰: str, 物, 動, 看):
        import 螺旋語 as 語
        們 = [g for g in 看.搬的們() if 看.同類(物, [g[5]]) and 看.動詞(g) == 看.原形(動)]
        為 = {d['代號'] for d in 語.取欄(看.帳.行們, '歸') if d['哪種'] == '為了' and d['值'] == 誰.lower()}
        中 = [g for g in 們 if (g[3] == 甲 or (g[3] == '外' and 動手的(g, 看) == 甲)) and g[4] != '外' and (看.叫(g[4]).lower() == 誰.lower()) or (g[4] == 甲 and g[1] in 為)]
        if len(中) != 1:
            raise 分不清(f'{看.叫(甲)} {動} {誰}：表上有 {len(中)} 次，不知道比哪一次' if 中 else 沒做過(f'{看.叫(甲)} {動} {誰} 幾個，沒說'))
        if any((g[3] != '外' and 看.叫(g[3]).lower() == 誰.lower() for g in 們)):
            raise 分不清(f'跟 {誰} 給的比，還是跟給 {誰} 的比，說不準')
        return 中[0]

    @staticmethod
    def _買給動物(f, 看, 甲, 乙, 們):
        import 螺旋語 as 語
        為 = lambda g: {d['值'] for d in 語.取欄(看.帳.行們, '歸') if d['代號'] == g[1] and d['哪種'] == '為了'}
        中 = [g for g in 們 if g[4] == 甲 and 看.叫(乙).lower() in 為(g)]
        if len(中) != 1:
            return None
        給 = 性質(f)['給'].strip('"').lower()
        if 給 not in 為(f):
            看.帳.行們.append(語.行('歸', f[1], '為了', 給, 性質(f)['給'].strip('"'), '讀者指揮'))
        return 中[0]

    def _倒著算(self, f, 看, 甲, 乙, 物, 動, 型, 值):
        日 = _哪天(f, 看)
        if (甲 == 乙) != bool(日) or '外' in (甲, 乙) or '+' in f'{甲}{乙}' or (not re.fullmatch('-?[\\d./]+', str(值))) or (not F(值)):
            return None
        們 = [g for g in 看.搬的們() if g[1] != f[1] and 甲 in g[3:5] and 看.同類(物, [g[5]]) and (看.動詞(g) == 看.原形(動))]
        if 日:
            天們 = lambda g: {x.字.lower() for x in dict(看.帳.提到們).get(int(g[1][1:].split('.')[0]), ()) if _說是哪天(x.字)}
            if len(們) != 1 or 日 in 天們(們[0]) or (not 天們(們[0]) & 天們(f) - {日}):
                return None
        if len(們) != 1 or (not 日 and any((乙 in g[3:5] and 看.同類(物, [g[5]]) and (看.動詞(g) == 看.原形(動)) for g in 看.搬的們()))):
            return None
        g = 們[0]
        新 = ['移轉', *f[1:3], *(乙 if x == 甲 else x for x in g[3:5]), g[5], ['算', 型, 看.那筆的數(g), str(-F(值) if 型 == '差' else 1 / F(值))]]
        看.抄來源(f, 新, 看.角色(g))
        return 新

    def 照底算(self, f, 看, 甲, 乙, 物, 型, 值, 質) -> list:
        動 = 性質(f)['事']
        向 = __import__('每句出事實')._方向().get(動.lower())
        if 向 not in ('得', '失'):
            raise 分不清(f'{動} 是多出來還是少掉，不知道')
        if '底數' in 質:
            數 = str(寫的數(性質(f)['底數']))
        elif '底事' in 質:
            數 = 看.那筆的數(_那次(乙, 物, 質['底事'], 看))
        else:
            if not any(((乙, 物) in 看.帳格(看.換(g, 看.帳.填)) for g in 看.帳.事實 if g[1] != f[1])):
                raise 分不清(f'{看.叫(乙)} 那時候有幾個 {看.叫(物)}，沒說')
            數 = f"{乙}.{物}@t{(0 if 質['底時'] == '最初' else int(f[2][1:]) - 1)}"
        收 = 乙 if 質.get('底時') == '手上' and 乙 != 甲 and (動作類(看.原形(動)) == '交出去') and (not {字.lower() for _, _, 字 in 看.文們(f)} & {'away', 'out'}) else '外'
        新 = ['移轉', *f[1:3], *(('外', 甲) if 向 == '得' else (甲, 收)), 物, ['算', 型, 數, 值]]
        看.抄來源(f, 新, 看.原形(動))
        return 新

    def _那天有(self, f, 看) -> list:
        from 事實_量 import 另記
        甲, _, 物, 型, 值 = f[3:8]
        日 = _哪天(f, 看)
        中 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[1] != f[1] and (str(g[5]) != 'x') and ((甲, 物) in 看.帳格(g)) and (日 in 看.哪天(g) if 日 else int(g[2][1:]) <= int(f[2][1:]))]
        if not 中 and 日 and (記在哪天(f, 看) == 日):
            那邊, (型二, 值二) = ([g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[1] != f[1] and ((甲, 物) in 看.帳格(g)) and re.fullmatch('\\d+', str(g[5]))], 化(型, 值))
            if len(那邊) == 1:
                原 = F(那邊[0][5]) - F(值二) if 型二 == '差' else F(那邊[0][5]) / F(值二)
                if 原.denominator != 1 or 原 < 0:
                    raise 分不清(f'倒著算回去，{日} 的 {看.叫(物)} 不是整個的')
                出 = ['量', *f[1:3], 甲, 另記(物, 看, 日), str(原)]
                看.抄來源(f, 出, '持有')
                return 出
        if not 中 and 日:
            前 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '比較' and int(g[1][1:].split('.')[0]) < int(f[1][1:].split('.')[0]) and ((g[3], g[5]) == (甲, 物)) and 性質(g).get('哪天') and (記在哪天(g, 看) == 日)]
            中 = [self._那天有(前[0], 看)] if len(前) == 1 else []
        if len(中) != 1 or not re.fullmatch('\\d+', str(中[0][5])):
            raise 分不清(f"{看.叫(甲)} 別天有幾個 {看.叫(物)}，{('說了好幾天' if len(中) > 1 else '沒說')}，不知道跟哪一天比")
        出 = ['量', *f[1:3], 甲, 另記(物, 看, 記在哪天(f, 看)), 從數算(str(中[0][5]), 型, 值)]
        看.抄來源(f, 出, '持有')
        return 出

    def 找(self, 要, 事們, 看):
        甲, 乙, 物, 型, 值 = 要[3:8]
        if (這天 := 性質(要).get('哪天')):
            from 事實_量 import 另記, 各天各有
            天們 = 各天各有(甲, 物, 看)
            天 = _哪天(要, 看) or (next((d for d in 天們 if d != 這天.strip('"').lower()), '') if len(天們) == 2 else '')
            兩格 = [next((d for d in 天們 if w in d.split('、')), '') if w else '' for w in (這天.strip('"').lower(), 天)]
            if '' in 兩格:
                raise 分不清(f'{看.叫(甲)} 那兩天各有幾個 {看.叫(物)}，沒說清楚')
            a, b = (看.加起來([(甲, 另記(物, 看, d))])[0] for d in 兩格)
            return (f'({a}) / ({b})' if 型 == '倍' else f'({a}) - ({b})' if 值 == 'x' else f'({b}) - ({a})', '')
        if 型 not in ('差', '倍') or 值 not in ('x', '-x'):
            return super().找(要, 事們, 看)
        if (動 := 性質(要).get('事')) and (給 := 性質(要).get('給')):
            a, b = (看.那筆的數(self._給過(甲, 誰, 物, 動, 看)) for 誰 in (給.strip('"'), 看.叫(乙)))
            return (f'{a} / {b}' if 型 == '倍' else f'{a} - {b}' if 值 == 'x' else f'{b} - {a}', '')
        動 = 性質(要).get('事')
        if 動 and 分著有(看, 看.原形(動), 物, 甲, 乙) and (not any(({甲, 乙} & {*g[3:5]} and 看.同類(物, [g[5]]) and (看.動詞(g) == 看.原形(動)) for g in 看.搬的們()))):
            動 = ''
        if 動:
            日 = _哪天(要, 看)
            別 = 看.哪天(要) - {日} if 日 else set()
            if 日 and len(別) != 1:
                raise 分不清('兩邊各是哪一天，沒說清楚')
            a, b = (str(g[6]) if (g := _那次(x, 物, 哪件, 看, d))[0] == '做量' else 看.那筆的數(g) for x, 哪件, d in ((甲, 動, next(iter(別), '')), (乙, 性質(要).get('乙事') or 性質(要).get('底事') or 動, 日)))
        elif 甲 == 乙 and 性質(要).get('底時') == '最初':
            if not (格 := 看.格們(甲, 物)):
                return (None, f'表上沒有 {看.叫(甲)} 的 {看.叫(物)}')
            if not any((g[0] in ('移轉', '取分', '變倍', '升降') and 甲 in g[3:5] and 看.同類(物, [g[5]] if len(g) > 5 else [g[4]]) for g in 事們)):
                raise 分不清(f'{看.叫(甲)} 的 {看.叫(物)} 有沒有變過，沒說')
            a, b = (f"({' + '.join(格)})", f"({' + '.join((re.sub('@t[0-9]+$', '@t0', g) for g in 格))})")
        else:
            格甲, 格乙 = (看.格們(x, 物) or [y for y in 看.加起來([(x, 物)])[:1] if y] for x in (甲, 乙))
            if not 格甲 or not 格乙:
                return (None, f'表上沒有 {看.叫(乙 if 格甲 else 甲)} 的 {看.叫(物)}')
            a, b = (f"({' + '.join(g)})" for g in (格甲, 格乙))
        if 型 == '倍':
            return (f'{a} / {b}', '')
        return (f'{a} - {b}' if 值 == 'x' else f'{b} - {a}', '')

    def 入簿(self, 號, t, 參, 簿):
        甲, 乙, 物, 型, 值 = 參[:5]
        if '+' in 乙:
            合 = 簿.未知('合')
            簿.寫('加總', f'{號}合', t, 合, [f'{p}.{物}@t{t}' for p in 乙.split('+')])
            return 簿.寫('量', 號, t, 甲, 物, 算(簿, 型, 合, 簿.值(值), 物, t))
        簿.寫(self.名, 號, t, 簿.值(甲), 簿.值(乙), 物, *(x if x in ('差', '倍') else 簿.值(x) for x in 化(型, 值)))

def 化(型, 值) -> tuple:
    return ('倍', str(1 + F(值) * (1 if 型 == '多成' else -1))) if 型 in ('多成', '少成') and re.fullmatch('[\\d./]+', 值) else (型, 值)

def 寫的數(字: str) -> F:
    from 數詞 import 整數詞
    詞們 = 整數詞(打=False)
    值 = 字.strip('"').removeprefix('$').replace(',', '').lower()
    負 = 值.startswith('-')
    塊們 = 值.removeprefix('-').removeprefix('$').split('-')
    try:
        數 = sum((F(詞們.get(x, x)) for x in 塊們))
        return -數 if 負 else 數
    except (ValueError, ZeroDivisionError):
        raise 分不清(f'{字} 是多少，還不會讀') from None

def 從數算(底數: str, 型: str, 值: str) -> str:
    (型, 值), 底 = (化(型, 值), 寫的數(底數))
    return str(底 + F(值) if 型 == '差' else 底 * F(值))

def 算(簿, 型, 底, 值, 物, t) -> str:
    型, 值 = 化(型, 值)
    名 = 簿.未知('份')
    底 = 算(簿, *底[1:], 物, t) if isinstance(底, list) else 底
    簿.寫('比較', None, t, 名, 簿.值(底), 物, 型, 簿.值(值))
    return 名

def _後面那次(人, 物, 動, 看, 過):
    if any((人 in g[3:5] and 看.動詞(g) == 看.原形(動) for g in 看.搬的們())):
        return None
    全 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if not {'x', '-x'} & {str(x) for x in g} and g[1] not in 過]
    中 = [g for g in 全 if g[0] == '移轉' and 人 in g[3:5] and (看.動詞(g) == 看.原形(動))] + [g for g in 全 if g[0] == '比較' and g[3] == 人 and (看.原形(性質(g).get('事', '')) == 看.原形(動))]
    if len(中) != 1 or not 看.同類(物, [中[0][5]]):
        return None
    if 中[0][0] == '移轉':
        return 中[0]
    底 = next((h for h in 看.搬的們() if 中[0][4] in h[3:5] and 看.動詞(h) == 看.原形(動)), None) or _後面那次(中[0][4], 中[0][5], 動, 看, 過 | {中[0][1]})
    return 底 and [*底[:1], *中[0][1:3], *(人 if x == 中[0][4] else x for x in 底[3:5]), *底[5:]]

def 一樣(簿, 甲, 乙) -> None:
    簿.寫('比較', None, 0, 甲, 乙, '公尺', '差', F(0))

def _比哪筆(f, 動, 看) -> list:
    日 = _哪天(f, 看)
    出 = []
    for g in 看.帳.事實:
        if g[0] != '移轉' or g[1] == f[1]:
            continue
        g = 看.換(g, 看.帳.填)
        if f[3] in g[3:5] and 看.動詞(g) == 看.原形(動) and (f[5] not in 看.提過 or 看.同類(f[5], [g[5]])) and (not 日 or 日 in 看.哪天(g)):
            出.append(g)
    return 出

def _說是哪天(字: str) -> bool:
    from 讀者寫行 import 字表
    from 概念.比較 import 哪一次
    return bool({*字表()['哪天的字']} & {*字.lower().split()}) or 哪一次(字) or re.search('(?i)day|week|month|year|morning|afternoon|evening|night', 字) is not None

def 記在哪天(f, 看) -> str:
    位, 日 = (next((p for 格, p, _ in 看.文們(f) if 格 == '哪天'), None), _哪天(f, 看))
    這天 = next((x.字.lower() for k, 們 in 看.帳.提到們 if k == int(f[1][1:].split('.')[0]) for x in 們 if x.類 == '時間' and 位 is not None and (x.位 <= 位 < x.位 + len(x.字))), 性質(f)['哪天'].strip('"').lower())
    說過 = {d for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and str(g[5]) != 'x' and ((f[3], f[5]) in 看.帳格(g)) for d in 看.哪天(g)} if 日 else set()
    return 日 if 日 and 日 not in 說過 and any((這天 in (d, *d.split()) for d in 說過)) else 這天

def _哪天(f, 看):
    from 讀者寫行 import 字表
    from 概念.比較 import 哪一次
    日們 = {*字表()['哪天的字']}
    return next((字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依' and (字.lower() in 日們 or 哪一次(字))), '')

def _那次(人, 物, 動, 看, 日=''):
    中 = [g for g in 看.搬的們() if 人 in g[3:5] and 看.同類(物, [g[5]]) and (看.動詞(g) == 看.原形(動))]
    if not 中 and __import__('文法部件').動型(看.原形(動))[0] == '拿到':
        中 = [g for g in 看.搬的們() if g[4] == 人 and g[3] != '外' and 看.同類(物, [g[5]]) and (__import__('文法部件').動型(看.原形(看.動詞(g)))[0] == '交出去')]
    if not 中:
        import 詞形
        名 = 詞形.單(看.叫(物))
        中 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '做量' and g[3] == 人 and (看.原形(g[4].split('·')[0]) == 看.原形(動)) and (詞形.單(str(g[5]).split('·')[-1]) == 名.split()[-1])]
    if 日:
        句們 = dict(看.帳.提到們)
        中 = [g for g in 中 if any((f' {日} ' in f' {x.字.lower()} ' for x in 句們.get(int(g[1][1:].split('.')[0]), ())))]
    if len(中) != 1:
        頭 = f'{看.叫(人)} {動} {看.叫(物)}：'
        raise 分不清(f'{頭}表上有 {len(中)} 次，不知道比哪一次' if 中 else 沒做過(f'{頭}表上沒有這件事'))
    return 中[0]
