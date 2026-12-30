# -*- coding: utf-8 -*-
import importlib.util
import re
from fractions import Fraction as F
import 補空格
import 螺旋語 as 語
from 事實種類 import 一種, 分不清, 性質, 拿, 登記, 題目沒說
from 讀者寫行 import 字表, 數們

@登記
class 做(一種):
    名, 不進帳, 重播欄 = ('做', True, ('誰', '動作', '物品', '對象'))

    def 可寫(self, 文們):
        return {'無', '的', *(w for 格, _, w in 文們 if 格 == '動')}

    def 補(self, 空, f, 看):
        候 = _補(看).get(空['代號'], [])
        return 候[0] if len(候) == 1 else {空['代號']: 候} if 候 else ('沒說', '前面沒有合的')

    def 變成(self, f, 看):
        return [f] if 看.問 and 'x' in str(性質(f).get('沒做的', '')) else []

    def 跟這問有關(self, 參, 問物, 填):
        import 概念詞
        from 移轉部件 import 動詞表
        原, 物 = (補空格.動詞原形(參[1]), 填.get(參[2], 參[2]))
        from 概念.升降 import 幾倍
        if 幾倍(參[1]) or 原 == 'do' or (原 in 動詞表() and 物.startswith('未分類')) or (self.會動到錢(參) and any((o.startswith('錢') for o in 問物))):
            return True
        import 是誰的
        if 問物 and 參[2].startswith('空') and 是誰的.只是弄一弄(原, ''):
            return False
        if 參[2] == '無' and 補空格.動詞原形(參[1]) in 字表()['只是走動的動作']:
            return False
        有 = {補空格.動詞原形(x) for x in 概念詞.說法('量·持有動詞')} | {'have'}
        return 填.get(參[2], 參[2]) in 問物 if 參[2] != '無' and 補空格.動詞原形(參[1]) in 有 else None

    def 會動到錢(self, 參):
        from 基本.查 import 動作是
        from 概念.升降 import 幾倍
        return 補空格.動詞原形(參[1]) in 動作是('買') | 動作是('付錢') or bool(幾倍(參[1]))

    @staticmethod
    def _同一件(f, 要, 看) -> bool:
        if 要[0] not in ('移轉', '取分') or '沒做的' not in 性質(f):
            return False
        人, 我 = (要[3] if 要[3] != '外' else 要[4], 看.換(f[3], 看.帳.填))
        同人 = 我 == 人 if 我 not in ('無', '沒說') else 要[5] == 看.換(f[5], 看.帳.填)
        同物 = f[5] == '無' or 看.換(f[5], 看.帳.填) == 看.換(要[5], 看.帳.填)
        return 同人 and 同物 and (補空格.動詞原形(f[4].split('·')[0]) == 補空格.動詞原形(看.動詞(要).split('·')[0])) and (f[6] == '無' or 要[4] == '外' or 看.換(f[6], 看.帳.填) == 要[4])

    @staticmethod
    def _沒做們(看) -> list:
        return [f for f in 看.帳.事實 if f[0] == '做' and '沒發生' in 性質(f) and (看.角色(f) == '沒做')]

    @staticmethod
    def _換掉的(要, 看):
        字們 = {字.lower() for 格, _, 字 in 看.文們(要) if 格 == '依'} & {'more', 'extra', 'additional', 'fewer', 'less'}
        if 要[0] != '移轉' or 要[6] != 'x' or (not 字們):
            return None
        原 = lambda x: 補空格.動詞原形(x.split('·')[0])
        人 = 要[3] if 要[3] != '外' else 要[4]
        做了 = [f for f in 看.搬的們() if 人 in f[3:5] and 看.同類(要[5], [f[5]]) and (原(看.動詞(f)) == 原(看.動詞(要)))]
        換 = [d.值 for f in 看.帳.事實 if f[0] == '做' and '沒發生' in 性質(f) and (看.換(f[3], 看.帳.填) == 人) and (原(f[4]) == 原(看.動詞(要))) and {字.lower() for 格, _, 字 in 看.文們(f) if 格 == '依'} & {'instead', 'rather'} for 格, _, 字 in 看.文們(f) if 格 == '依' for d in 數們(字) if d.值 not in (None, 'x')]
        少 = bool(字們 & {'fewer', 'less'})
        if len(做了) != 1 or len(換) != 1 or (not re.fullmatch('\\d+', str(做了[0][6]))):
            if 換:
                raise 分不清('問差幾個，不然會是幾個沒說清楚')
            return None
        差 = (F(換[0]) - F(做了[0][6])) * (1 if 少 else -1)
        if 差 <= 0:
            raise 分不清('多還是少，跟題目說的反過來')
        return str(差)

    @staticmethod
    def _問沒做的(要, 事們, 看):
        if 要[0] != '做' or 'x' not in str(性質(要).get('沒做的', '')):
            return None
        事們 = [f for f in 事們 if f[0] not in ('做', '早於', '去回')]
        原 = lambda x: 補空格.動詞原形(x.split('·')[0])
        做了 = [f for f in 事們 if f[0] == '移轉' and f[4] == ('外' if 要[3] == '無' else 要[3]) and (f[5] == 要[5]) and (原(看.動詞(f)) == 原(要[4]))]
        全 = [f for f in 事們 if f[0] == '量' and f[4] == 要[5]]
        if len(做了) != 1 or len(全) != 1 or len(事們) != 2 or (not all((re.fullmatch('\\d+', str(n)) for n in (做了[0][6], 全[0][5])))) or (int(做了[0][6]) > int(全[0][5])):
            return None
        return str(int(全[0][5]) - int(做了[0][6]))

    def 接手(self, 要, 事們, 看):
        return self._問沒做的(要, 事們, 看) is not None or self._換掉的(要, 看) is not None or any((self._同一件(f, 要, 看) for f in self._沒做們(看)))

    def 找(self, 要, 事們, 看):
        if (沒做 := self._問沒做的(要, 事們, 看)) is not None:
            return (沒做, '')
        if (差 := self._換掉的(要, 看)) is not None:
            return (差, '')
        人, 物 = (要[3] if 要[3] != '外' else 要[4], 要[5])
        件們 = [f for f in self._沒做們(看) if self._同一件(f, 要, 看)]
        有 = [f for f in 事們 if f[0] == '量' and f[3] in (人, '那裡') and (f[4] == 物) or (f[0] == '移轉' and f[4] == 人 and (f[5] == 物) and (f[3] == '外'))]
        if len(件們) != 1 or len(有) != 1 or len([f for f in 事們 if f[0] not in ('做', '早於')]) != 1:
            raise 分不清('沒做的有幾個說了，做了的那些是從哪一堆算，沒說清楚')
        沒 = next((d.值 for d in 數們(性質(件們[0])['沒做的'].strip('"'))))
        全 = 有[0][5] if 有[0][0] == '量' else 有[0][6]
        if not re.fullmatch('\\d+(?:/\\d+)?', str(全)) or not re.fullmatch('\\d+(?:/\\d+)?', str(沒)) or F(str(沒)) > F(str(全)):
            raise 分不清('沒做的比全部還多，或全部有幾個沒說')
        return (str(F(str(全)) - F(str(沒))), '')

    def _沒做卻有關(self, f, 要, 看):
        if 看.角色(f) != '沒做' or self._同一件(f, 要, 看):
            return None
        物 = 看.換(f[5], 看.帳.填)
        問物 = 要[4] if 要[0] == '量' else 要[5] if len(要) > 5 else ''
        if '沒做的' in 性質(f) and 物 in (問物, '無', '沒說'):
            return '有幾個沒做說了，其他的做了沒，沒說'
        return None

    def 沒算到(self, f, 要, 看):
        import 文法部件
        if 看.角色(f) == '沒做':
            return self._沒做卻有關(f, 要, 看)
        if 要[0] in ('做量', '做率'):
            import 事實_做量
            受 = 看.換(f[5], 看.帳.填) if f[5] != '無' else f[3]
            做的 = {p for g in 看.帳.事實 if g[0] in ('做量', '做率') for p in 看.換(g[3], 看.帳.填).split('+')}
            if not (事實_做量.會變快慢(看.原形(f[4])) and set(受.split('+')) & 做的):
                return None
            後來 = any((g[0] == '做率' and int(g[1][1:].split('.')[0]) > int(f[1][1:].split('.')[0]) for g in 看.帳.事實))
            return (題目沒說 if 事實_做量.變快慢(看.原形(f[4])) and (not 後來) else str)(f'{看.叫(f[3])} {f[4]}，之後多快沒說')
        問的 = 看.換(要[4], 看.帳.填) if 要[0] == '量' else ''
        if f[5] == '無' and getattr(看.提過.get(問的), '類', '') == '人' and 文法部件.走動(看.原形(f[4])):
            誰, 句 = (看.換(f[3], 看.帳.填), f[1].split('.')[0])
            裝著 = any((g[0] == '率' and 看.換(g[4], 看.帳.填) == 誰 and (看.換(g[5], 看.帳.填) == 問的) for g in 看.帳.事實))
            if 裝著 and any((g[0] == '移轉' and g[1].split('.')[0] == 句 and (看.換(g[5], 看.帳.填) == 誰) for g in 看.帳.事實)):
                return None
            if any((g[0] == '份' and g[1].split('.')[0] == 句 and (看.原形(str(g[5]).split()[0]) == 看.原形(f[4])) for g in 看.帳.事實)):
                return None
            if any((g[0] in ('取分', '移轉') and g[4] == '外' and (g[1].split('.')[0] == 句) and (看.換(g[5], 看.帳.填) == 誰) and (getattr(看.提過.get(看.換(g[3], 看.帳.填)), '類', '') != '人') for g in 看.帳.事實)):
                return None
            return f'有人 {f[4]}，問的又是幾個人，算不算沒說'
        return None

    def 只變快慢(self, 參) -> bool:
        import 事實_做量
        import 詞形
        return 事實_做量.變快慢(詞形.動詞原形(str(參[1]).strip('"').lower()) or '')

    def 不指什麼(self, 參):
        return 參[0] == '無'

def _補(看) -> dict:
    句, 帳 = (看.句, 看.帳)
    空們 = {d['代號']: d for d in 看.空們}
    件們 = [f for f in 帳.事實 if f[0] == '做' and f[1].startswith(f'S{帳.句號}.')]
    候們 = {}

    def 位(d):
        return int(d['原字'].rpartition('@')[2] or 10 ** 6) if d['原字'] else 10 ** 6
    序 = sorted({(位(空們[x]), i, x) for i, f in enumerate(件們) for x in f[3:] if isinstance(x, str) and x in 空們})
    for 次 in (1, 2):
        for p, i, 代 in 序:
            空, f = (空們[代], 件們[i])
            if 次 == 2:
                if len(候們.get(代, [])) > 1:
                    旁 = {候們[x][0][0] if x in 候們 and len(候們[x]) == 1 else x for x in f[3:] if x != 代 and isinstance(x, str)} if f[4] not in ('的',) else set()
                    候們[代] = [c for c in 候們[代] if c[0] not in 旁] or 候們[代]
                continue
            if (問 := _問文法(空, p, 句, 帳.句號, 帳)):
                候們[代] = 問
                continue
            if 空['缺'] == '做的事':
                前 = next((g for g in reversed([*帳.事實]) if g[0] == '做' and g[1] != f[1] and (g[4] not in 空們) and (not g[4].startswith('空')) and (g[4].lower() not in ('的',)) and (g[3] != '無')), None)
                候們[代] = [(前[1], f'跟 {前[1]} 做的一樣')] if 前 else []
                continue
            字, _, _ = 空['原字'].rpartition('@')
            if 字.lower() in ('others', 'other', 'another') and (同 := next((候們[x] for q, _, x in 序 if q < p and 空們[x]['原字'].split('@')[0].lower() in ('some', 'one', 'many', 'most') and (len(候們.get(x, [])) == 1)), None)):
                候們[代] = 同
                continue
            號 = 帳.句號
            補過 = [帳.提過[c[0][0]]._replace(位=q) for q, _, x in 序 if q < p and len((c := 候們.get(x, []))) == 1 and (c[0][0] in 帳.提過)]
            提到們 = [(號, sorted([x for x in 帳.提到們[0][1] if x.位 < p] + 補過, key=lambda x: x.位)), *帳.提到們[1:]]
            旁 = []
            for g in 件們:
                if 代 in g[3:]:
                    旁 += [g[5]] if g[4] == '的' else [候們[x][0][0] if x in 空們 else x for x in g[3:] if isinstance(x, str) and x not in (代, '無') and (x not in 空們 or len(候們.get(x, [])) == 1)]
            全 = 補空格.找人(提到們, 旁, 缺=空['缺'])
            if 字.lower() in ('one', 'ones', 'hers', 'theirs'):
                全 = [c for c in 全 if not 補空格.是地方(帳.提過[c[0]].字)] or 全
            if 字.lower() in ('one', 'ones') and (修 := re.search('([a-z]+) $', 句[:p])):
                全 = [c for c in 全 if 修[1] in 帳.提過[c[0]].字.lower().split()] or 全
            動 = _哪個動作(句, p if 字 else None, 空['缺'])
            有 = [(o, f'{g[1]} 碰過的') for g in reversed(帳.事實) if g[1] != f[1] for q, o in _碰過(g, 帳) if q in 旁]
            候 = []
            if 動.get('角') in ('受', '旁') and (近 := [c for c in 全 if c[0] in {o for o, _ in 有}]):
                候 = 補空格.分類別({**空, **動}, 近, 帳.提過)
            if 動.get('收'):
                全 = [c for c in 全 if 帳.提過[c[0]].類 in 語.版本表()['缺']['人']] or 全
                候 = [c for c in 候 if c[0] in {x for x, _ in 全}]
            候 = 候 or 補空格.分類別({**空, **動}, 全, 帳.提過)
            候們[代] = _湊一起(_先近(候, 帳, p, 看.同句), 帳) if 字.lower() in ('they', 'them', 'their') else _先近(候, 帳, p, 看.同句)
    return 候們

def _先近(候: list, 帳, p: int, 同句: int=0) -> list:
    近 = {x.號 for x in 帳.提到們[0][1] if x.位 < p}
    近 |= {x.號 for _, 們 in 帳.提到們[1:1 + 同句] for x in 們}
    中 = [c for c in 候 if c[0] in 近]
    return 中 if len(候) > 1 and len(中) == 1 else 候

def _湊一起(候: list, 帳) -> list:
    群們 = {}
    for g in 帳.事實:
        if g[0] == '做' and g[3] in 帳.提過:
            群們.setdefault((g[1].split('.')[0], g[4], g[5]), []).append(g[3])
    出 = {}
    for h, 因 in 候:
        群 = next((x for x in 群們.values() if h in x and len(x) > 1), None)
        出.setdefault('+'.join(sorted(群)) if 群 else h, 因)
    return list(出.items())

def _碰過(g: list, 帳) -> list:
    if g[0] == '做':
        return [(p, o) for 甲, 乙 in ((g[3], g[5]), (g[6], g[5]), (g[3], g[6])) for p in 帳.可能是(甲) for o in 帳.可能是(乙) if '無' not in (p, o) and (not (乙 == g[6] and o in 帳.提過 and 補空格.是地方(帳.提過[o].字)))]
    return [(p, o) for 甲, 乙 in 拿(g[0]).帳格(g[3:]) for p in 帳.可能是(甲) for o in 帳.可能是(乙)]

def _哪個動作(句: str, 位, 缺: str) -> dict:
    import 骨架
    文 = 骨架._剖(re.sub('\\bx\\b', '7', 句))
    字 = next((t for t in 文 if t.idx == 位), None)
    if 字 is not None and 字.dep_ == 'poss':
        return {}
    動 = next((t for t in 字.ancestors if t.pos_ in ('VERB', 'AUX')), None) if 字 is not None else next((t for t in reversed(文) if t.pos_ == 'VERB'), None)
    if 動 is None:
        return {}
    主 = 字.dep_ == 'nsubj' if 字 is not None else 缺 == '人'
    return {'動': 補空格.動詞原形(動.text), '角': '主' if 主 else '旁' if 字 is not None and 字.dep_ == 'pobj' and any((c.dep_ == 'dobj' for c in 動.children)) else '受', '收': 字 is not None and 字.dep_ == 'dative', '有受': any((c.dep_ in ('dobj', 'dative') for c in 動.children)), '形': next((c.text.lower() for c in 動.children if c.dep_ == 'acomp'), '')}

def _問文法(空: dict, p: int, 句: str, 到: int, 帳):
    字 = 空['原字'].rpartition('@')[0].lower()
    if not 字表().get('問文法') or not importlib.util.find_spec('文法部件') or (not re.search(' of (?:them|the)\\b|^the (?:others?|rest|former|latter)$', 字)):
        return None
    import 文法部件
    r = 文法部件.指哪幾個(帳.提過的群(到), 句, p)
    if r['怎麼算'] is None:
        return None
    出 = {}
    for 群 in [r['集合']] if r['集合'] else r['候選']:
        出.setdefault('+'.join(sorted(群['號'].split('+'))), f"文法：{r['怎麼算']}、{r['依據']}")
    return list(出.items())
