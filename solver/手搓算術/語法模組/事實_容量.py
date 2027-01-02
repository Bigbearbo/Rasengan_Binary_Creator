# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 占位讀者
import 換成問的單位
from 讀者寫行 import 字表
import 詞形
from 事實種類 import 一種, 分不清, 拿, 攤, 登記, 題目沒說
_字 = json.loads(Path(__file__).with_name('占位讀者.json').read_text(encoding='utf-8'))
_情形 = {*_字['佔了'], *_字['空的']}

def _是位子(o, 看) -> bool:
    return o in 看.提過 and 看.叫(o).lower().split()[-1] in _字['位子']

def 坐著人的地方(物, 看) -> str:
    from 文法部件 import 型別
    if 物 not in 看.提過 or (看.提過[物].類 != '人' and (not {'人', '一群人'} & {*型別(看.叫(物).split()[-1])})):
        return ''
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    處 = {g[3] for g in 表 if g[0] == '量' and g[4] in 看.提過 and _是位子(g[4], 看) and ((詞形.幹(看.叫(g[4]).lower().split()[-1]) or '') in {*_字['坐一個的'], 'desk'})}
    佔 = any((g[0] == '裝載' and 看.角色(g).split('·')[0] in ('佔了', '坐著', '幾成佔') or (g[0] == '份' and str(g[5]).strip('"').lower() in _字['佔了']) for g in 表))
    return 處.pop() if len(處) == 1 and 佔 else ''

def _問剩幾位(f, 看) -> bool:
    if f[0] != '量' or not _是位子(f[4], 看) or 看.源們[f[1]][4] != '剩下':
        return False
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    有人 = any((x in 看.提過 and 看.提過[x].類 in ('人', '一群人') for g in 表 if g[0] in ('裝載', '量', '份', '移轉') for x in [g[5 if g[0] == '移轉' else 4]] if isinstance(x, str)))
    return 有人 or not any((g[0] == '移轉' and _是位子(g[5], 看) for g in 表))

def 佔位的(f, 看) -> list:
    樣, 換過 = (str(f[5]).lower(), lambda g: 看.換(g, 看.帳.填))
    別句 = [換過(g) for g in 看.帳.事實 if g[1].split('.')[0] != f[1].split('.')[0] and 'x' not in 攤(g)]
    if _是位子(f[4], 看):
        況 = next((k for k in ('佔了', '空的') if 樣 in _字[k]), '')
        if not 況:
            return [f]
        if 看.問 and any((g[0] == '移轉' and g[5] in 看.提過 and (看.提過[g[5]].類 == '人') for g in 別句)):
            raise 分不清('有人上下，坐著還是站著沒說')
        接 = any(('x' in 攤(g) and _問剩幾位(g, 看) for g in 看.帳.事實)) or any((g[0] == '裝載' and 看.源們[g[1]][4].split('·')[0] in ('佔了', '空的', '坐下', '起來') or _姿勢的(g, 看) for g in 別句))
    else:
        況 = _姿勢的(f, 看)
        接 = 況 and 'x' not in 攤(f) and any(('x' in 攤(g) and g[0] in ('份', '裝載', '量') and _是位子(g[4], 看) for g in 看.帳.事實))
    if not 接:
        return [f]
    g = ['裝載', f[1] + '佔', f[2], '外' if f[3] == '那裡' else f[3], f[4], f[6]]
    看.抄來源(f, g, 況 + (f'·{樣}' if 況 == '佔了' else ''))
    return [g]

def _姿勢的(f, 看) -> str:
    from 常識 import 兩半
    if f[0] != '份' or ['性質', '非'] in f or f[4] not in 看.提過 or (看.提過[f[4]].類 != '人') or ((樣 := str(f[5]).lower()) not in 兩半.姿勢()):
        return ''
    return '坐著' if 樣 in _字['坐著'] else '沒坐'

def _是幾分之幾(v) -> bool:
    try:
        return 0 < F(str(v)) < 1
    except ValueError:
        return False

def _說(因):
    return (None, 因)

def 撐得住幾個(要, 看) -> str | None:
    import 單位換算
    if 要[0] != '率' or 要[6] != 'x' or ['性質', '上限'] not in 要:
        return None
    是單位 = lambda o: o in 看.提過 and bool((u := 單位換算.單位(看.叫(o)))) and u.dim.startswith(('重量', '容量', '長度'))
    限 = [f for f in 看.旁 if f[0] == '率' and ['性質', '上限'] in f and (f[3] == 要[3]) and 是單位(f[5])]
    表 = [f for f in 看.帳.事實 if f not in 限 and 'x' not in map(str, f) and (['性質', '上限'] not in f)]
    每 = [f for f in 表 if f[0] == '率' and f[4] == 要[5] and 是單位(f[5])] + [[*f[:3], '', *f[3:6]] for f in 表 if f[0] == '量' and f[3] == 要[5] and 是單位(f[4]) and any((isinstance(x, list) and x[1:2] == ['每個'] for x in f))]
    if len(限) != 1 or len(每) != 1 or len(表) != 1:
        return None
    倍 = '1' if 限[0][5] == 每[0][5] else _換算(看.叫(每[0][5]), 看.叫(限[0][5]))
    return f'下整 ({限[0][6]} * {倍}) ÷ {每[0][6]}' if 倍 else None

def _單位(看, f) -> str:
    字 = next((字 for 格, _, 字 in 看.文們(f) if 格 == '物'), '').lower().partition(' of ')[0]
    return 詞形.幹(字) or 字

def _幹(w: str) -> str:
    return 詞形.幹(w) or w

def _換算(要: str, 有: str) -> str:
    return str(n) if (n := 換成問的單位.倍(有, 要)) is not None else ''

def _裝滿了幾箱(箱, 看):
    if 箱 not in 看.提過:
        return None
    頭 = lambda s: 詞形.幹(s.lower().replace('·', ' ').split()[-1]) or s.lower().replace('·', ' ').split()[-1]
    幾 = [str(f[6]) for f in 看.帳.事實 if f[0] == '做量' and 'x' not in map(str, f) and (看.原形(str(f[4]).split('·')[0]) in 字表()['裝成幾份的動作']) and (頭(str(f[5])) == 頭(看.叫(箱)))]
    return 幾[0] if len(幾) == 1 and 幾[0].isdigit() else None

def _用了幾排(箱, 看):
    import 螺旋語 as 語
    原 = {d['號']: d['原句'] for d in 語.取欄(看.帳.行們, '拆')}
    哪句 = lambda f: 原.get(f[1][1:].split('.')[0]) or f[1].split('.')[0]
    們 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
    排們 = [f for f in 們 if f[0] == '移轉' and f[5] == 箱 and str(f[6]).isdigit()]
    if len(排們) != 1 or not any((f[0] == '率' and f[4] == 箱 and (哪句(f) == 哪句(排們[0])) for f in 們)):
        return None
    from 基本.查 import 動作類
    來, 去, 物 = (*排們[0][3:5], next((f[5] for f in 們 if f[0] == '率' and f[4] == 箱)))
    誰 = 來 if 去 == '外' else 去
    if (誰, 物) not in {格 for f in 們 if f[0] == '量' and 'x' not in map(str, f) for 格 in 看.帳格(f)}:
        return ('0', int(排們[0][2][1:]) - 1)
    if 來 == '外' and 動作類(看.動詞(排們[0])) != '做出':
        raise 分不清('買來、拿到的那幾盒算不算剩下的，沒說')
    return (str(排們[0][6]), int(排們[0][2][1:]) - 1)

class _容量:

    def __init__(self, 事們, 看):
        self.事們, self.看 = (事們, 看)
        self.裝 = [f for f in 事們 if f[0] == '裝載']
        self.限 = [f for f in 看.旁 if ['性質', '上限'] in f]

    def 同類(self, 要, 有):
        提 = self.看.提過
        if 要 not in 提 or 有 not in 提:
            return False
        if 要 != 有 and 提[要].類 == 提[有].類 == '單位':
            短, 長 = sorted((提[要].字.lower(), 提[有].字.lower()), key=len)
            if 長.startswith(短 + ' of ') and len({x.字.lower() for x in 提.values() if x.字.lower().startswith(短 + ' of ')}) == 1:
                return True
        return bool(self.看.同類(要, [有]))

    def 況(self, f):
        return self.看.角色(f).split('·')

    def 說法(self, f):
        return self.看.角色(f) + ''.join(sorted(self.給誰(f)))

    def 給誰(self, f) -> set:
        return {w.lower() for 格, _, w in self.看.文們(f) if 格 == '依' and (not w[:1].isdigit())} if self.況(f)[0] == '佔了' else set()

    def 人做了別的(self) -> str:
        from 基本.查 import 動作類, 用處的字
        from 文法部件 import 型別
        不動 = 用處的字('人在那裡沒動')
        動的 = [str(f[4]).split('·')[0] for f in self.看.帳.事實 if f[0] == '做量' and f[3] == '外' and ('x' not in map(str, f)) and ('人' in 型別((str(f[5]).split() or [''])[-1]))]
        動的 += [str(f[5]).strip('"') for f in self.看.帳.事實 if f[0] == '份' and f[4] in self.看.提過 and (self.看.提過[f[4]].類 in ('人', '一群人', '人集合')) and (動作類(str(f[5]).strip('"')) != '不明')]
        做 = next((w for w in 動的 if (self.看.原形(w) or w) not in 不動), '')
        return f'{做} 以後位子多了還是少了，還不會' if 做 else ''

    def 只看訂的(self) -> None:
        原 = next((d['原問句'].lower() for d in __import__('螺旋語').取欄(self.看.帳.行們, '問法')), '')
        m = re.search('\\bare (?:not |un)?(reserved|booked)\\b', 原)
        if m and any((self.況(f)[0] == '佔了' and m[1] in self.況(f) for f in self.裝)):
            self.裝 = [f for f in self.裝 if 'x' in map(str, f) or self.況(f)[0] not in ('坐下', '坐著')]

    def 只看那時候(self) -> str:
        from 基本.查 import 用處的字
        時字 = {'today', 'tonight', 'now', *_字['別的時候'], *(w.lower() for w in 用處的字('一天裡的時段') if w.isascii())} - {'will', 'would', 'might', 'could', 'may', 'should', 'if'}
        何時 = {f[1]: {w for 句 in self.給誰(f) if 句.split()[-1] in 時字 | {'ago'} for w in 句.split() if w in 時字} for f in self.裝 if self.況(f)[0] == '佔了' and self.況(f)[-1] in ('taken', 'occupied', 'filled', 'full', 'used')}
        if not any(何時.values()):
            return ''
        原 = next((d['原問句'].lower() for d in __import__('螺旋語').取欄(self.看.帳.行們, '問法')), '')
        問 = {*re.findall('[a-z]+', 原)}
        if 問 & 時字 - {'now', 'today'}:
            留 = {k for k, v in 何時.items() if v & 問}
            缺 = '問的那時候佔了幾個，沒說'
        elif 問 & {'are', 'is', 'now', 'today'}:
            留 = {k for k, v in 何時.items() if not v or v & {'now', 'today', 'tonight'}}
            缺 = '現在佔了幾個，沒說'
        else:
            留 = {*何時} if len({frozenset(v) for v in 何時.values()}) == 1 else set()
            缺 = '問的是哪時候，沒說'
        self.裝 = [f for f in self.裝 if f[1] not in 何時 or f[1] in 留]
        return '' if 留 else 題目沒說(缺)

    def 是主(self, o):
        return o in self.看.提過 and self.看.提過[o].類 in ('人', '組織')

    def 是人(self, o):
        return o in self.看.提過 and self.看.提過[o].類 == '人'

    def _開車的(self, o) -> bool:
        from 概念.最多坐幾個 import 是開車的
        return self.是人(o) and 是開車的(詞形.單(self.看.叫(o).lower().split()[-1]))

    def 同樣(self, 要, 有):
        甲, 乙 = (' '.join((w for w in self.看.叫(x).lower().split() if w not in _情形)) for x in (要, 有))
        return 甲 == 乙 or self.同類(要, 有)

    def 情形(self, o):
        return bool({*self.看.叫(o).lower().split()} & _情形)

    def 有幾個(self, 物, 除了=()):
        出 = {}
        for f in self.事們:
            for p, o in 拿(f[0]).帳格(f[3:]):
                if p not in 除了 and o in self.看.提過 and self.同樣(物, o):
                    出.setdefault((p, o), self.格(p, o))
        return list(出.items())

    def 格(self, p, o):
        if p != '外':
            return f'{p}.{o}@t{self.看.現}'
        數 = [str(f[5]) for f in self.事們 if f[0] == '量' and f[3:5] == ['外', o]]
        return ' + '.join(數) if len(數) == 1 else '說不清'

    def 進出(self, 處, 只有一處=False):
        沒寫 = {g[1] for g in self.看.帳.事實 if g[0] == '移轉' and g[5] not in self.看.提過}
        出, 這裡 = ([], (處, '那裡') if 只有一處 else (處,))
        for f in self.看.搬的們():
            if f[1] in 沒寫 and _是位子(f[5], self.看):
                raise 分不清('上下的是人還是位子，沒說')
            if self.是人(f[5]) and {*f[3:5]} & {*這裡}:
                出.append(f"{('+' if f[4] in 這裡 else '-')} {self.看.那筆的數(f)}")
        return 出

    def 佔(self, 處, 只有一處, 位=None):
        這 = [f for f in self.裝 if f[3] == 處 or (f[3] == '外' and 只有一處)]
        if any((_是幾分之幾(f[5]) for f in 這)):
            總 = [g for (p, o), g in self.有幾個(位) if p == 處 and (not self.情形(o))] if 位 else []
            if len(總) != 1:
                return _說('佔了幾分之幾，一共幾個位子沒說')
            這 = [[*f[:5], f'({總[0]} * {f[5]})', *f[6:]] if _是幾分之幾(f[5]) else f for f in 這]
        分 = {}
        for f in 這:
            況, *多 = self.況(f)
            分.setdefault(況, []).append((f, bool({'多', '退'} & {*多})))
        站 = '沒坐' in 分 or any((f[0] == '份' and str(f[5]).strip('"').lower() in _字['沒坐'] for f in self.看.帳.事實))
        if 位 and self.看.叫(位).lower().split()[-1] in _字['人坐的'] and (錯 := [f for k in ('坐著', '坐下', '起來') for f, _ in 分.get(k, []) if not self.是人(f[4])]):
            return _說(f'{self.看.叫(錯[0][4])} 不會坐在 {self.看.叫(位)} 上')
        動 = [f'+ {f[5]}' for f, _ in 分.get('坐下', [])] + [f'- {f[5]}' for f, _ in 分.get('起來', [])]
        進出 = self.進出(處, 只有一處)
        if '坐下' in 分:
            進出 = [x for x in 進出 if x[0] == '-']
        if '佔了' in 分 and '坐著' in 分:
            return _說('佔了幾個位子、幾個人坐著都說了，是不是同一批分不清')
        if '空的' in 分 and 位:
            全 = [g for (p, o), g in self.有幾個(位) if p == 處 and (not self.情形(o))]
            if len(分['空的']) > 1 or len(全) != 1 or {*分} - {'空的', '坐下', '起來'} or 進出:
                return _說('空幾個說過了，後來又有變動')
            return (' '.join([f"({全[0]} - {分['空的'][0][0][5]})", *動]), '')
        底 = 分.get('佔了') or 分.get('坐著') or []
        if len([1 for _, 多 in 底 if not 多]) > 1 and len({self.說法(f) for f, 多 in 底 if not 多}) < len([1 for _, 多 in 底 if not 多]):
            return _說('佔了幾個講了兩次，是同一批還是另外的分不清')
        if 進出 and 站:
            return _說('有人站著又有人上下，不知道動的是坐著的還是站著的')
        if 底:
            if '退' in self.況(底[0][0]):
                return _說(題目沒說('退了幾個說了，原來訂了幾個沒說'))
            return (' '.join([str(底[0][0][5]), *(f"{('-' if '退' in self.況(f) else '+')} {f[5]}" for f, _ in 底[1:]), *動, *進出]), '')
        全 = [g for (p, o), g in self.有幾個(位) if p == 處 and (not self.情形(o))] if 位 else []
        if [*分] == ['空的'] and len(分['空的']) == len(全) == 1 and (not 進出):
            return (f"{全[0]} - ({分['空的'][0][0][5]})", '')
        if 動:
            if 站 or any((self.是人(o) for (p, o), _ in self.全部() if p == 處)):
                return _說('本來就在那裡的人有沒有坐，沒說')
            return ('0 ' + ' '.join(動), '')
        人 = [g for (p, o), g in self.全部() if p == 處 and self.是人(o)]
        if not 人:
            return _說(f'沒說 {self.看.叫(處)} 佔了幾個位子')
        if 站:
            站的 = [f for f, _ in 分.get('沒坐', [])]
            在這 = [o for (p, o), _ in self.全部() if p == 處 and self.是人(o)]
            別的 = [o for (p, o), _ in self.全部() if p == 處 and (not self.是人(o)) and (not _是位子(o, self.看))]
            if not 別的 and len(人) == len(站的) == 1 and (站的[0][4] == 在這[0]) and str(站的[0][5]).isdigit() and (not 進出):
                return (f'{人[0]} - {站的[0][5]}', '')
            return _說('有人站著，在那裡的人不一定都坐著')
        return (' + '.join(人), '')

    def 全部(self):
        出 = {}
        for f in self.事們:
            for p, o in 拿(f[0]).帳格(f[3:]):
                出.setdefault((p, o), self.格(p, o))
        return list(出.items())

    def 上限(self, 處, 物, 單位=''):
        中 = [f for f in self.限 if (處 == '外' or f[3] == 處) and (物 is None or self.同類(物, f[5]) or (單位 and 單位 == _單位(self.看, f)))]
        return 中[0] if len(中) == 1 else None

    def 空幾個(self, 要):
        處, 位 = (要[3], 要[4])
        寫明 = [g for (p, o), g in self.全部() if o == 位 and self.情形(o) and (p != '外') and (處 in ('外', p))]
        if 寫明:
            return (寫明[0], '') if len(寫明) == 1 and (not self.裝) else _說('空幾個說過了，後來又有變動')
        有 = [(p, g) for (p, o), g in self.有幾個(位) if not self.情形(o)]
        if 處 != '外':
            有 = [x for x in 有 if x[0] == 處]
        直 = [f for f in self.裝 if self.況(f)[0] == '空的' and (處 == '外' or f[3] in (處, '外'))]
        動 = [(f, self.況(f)) for f in self.裝 if f not in 直]
        if len(直) == 1 and 動 and (len(有) <= 1) and all((k[0] in ('坐下', '起來') or (k[0] == '佔了' and '多' in k[1:]) for _, k in 動)) and (not self.進出(處 if 處 != '外' else 有[0][0] if 有 else 處)) and all((f[3] in (處, '外', 直[0][3]) for f, _ in 動)):
            return (' '.join([str(直[0][5]), *(f"{('+' if k[0] == '起來' else '-')} {f[5]}" for f, k in 動)]), '')
        在 = 處 if 處 != '外' else 有[0][0] if 有 else 處
        if len(直) == 1 and len(self.裝) == 1 and (len(有) <= 1) and (進出 := self.進出(在, True)):
            return (' '.join([str(直[0][5]), *(('- ' if x[0] == '+' else '+ ') + x[2:] for x in 進出)]), '')
        if 直:
            return (str(直[0][5]), '') if len(直) == 1 and len(self.裝) == 1 and (len(有) <= 1) else _說('空幾個說過了，後來又有變動')
        if not 有 and (限 := self.上限(處, None)) and (not self.是人(限[5])) and all((f[3] in ('外', 限[3]) and self.況(f)[0] == '佔了' for f in self.裝)):
            佔, 因 = self.佔('外', True, 位)
            return (f'{限[6]} - ({佔})', '') if 佔 else _說(因)
        if not 有 and 限 and self.是人(限[5]):
            return self.還能裝([*要[:3], 限[3], 限[5], *要[5:]])
        if len(有) != 1:
            return _說('不知道是哪裡的位子' if 有 else '沒說一共有幾個位子')
        佔, 因 = self.佔(有[0][0], len({p for (p, o), _ in self.有幾個(位) if not self.情形(o)}) == 1, 位)
        return (f'{有[0][1]} - ({佔})', '') if 佔 else _說(因)

    def _從幾成推(self, 處, 物) -> str:
        幾成 = [f for f in self.裝 if f[4] == '外' and 處 in ('外', f[3]) and re.fullmatch('\\d+/\\d+', str(f[5]))]
        if len(幾成) != 1 or not 0 < F(幾成[0][5]) < 1:
            return ''
        桶 = 幾成[0][3]
        有 = [(o, g) for (p, o), g in self.全部() if p == 桶]
        if len(有) != 1 or len(self.裝) != 1 or (not self.同類(物, 有[0][0])):
            return ''
        種, 現量 = 有[0]
        當時 = f'{桶}.{種}@{幾成[0][2]}'
        return f'{當時} * {1 / F(幾成[0][5])} - {現量}'

    def 還能裝(self, 要):
        處, 物 = (要[3], 要[4])
        限 = self.上限(處, 物, _單位(self.看, 要))
        if not 限 and self.是人(物):
            from 占位讀者 import 是位子的字
            位們 = [(p, o) for (p, o), _ in self.全部() if 處 in ('外', p) and 詞形.幹(self.看.叫(o).lower()) in {詞形.幹(w) for w in 是位子的字()}]
            return self.空幾個([*要[:3], *位們[0], *要[5:]]) if len(位們) == 1 else _說('不知道是哪個容器的上限')
        if not 限 and (推 := self._從幾成推(處, 物)):
            return (推, '')
        if not 限:
            return _說('不知道是哪個容器的上限')
        箱們 = [(p, g) for (p, o), g in self.有幾個(限[3])]
        if len(箱們) > 1:
            return _說('那種容器有幾個分不清')
        總 = f'{箱們[0][1]} * {限[6]}' if 箱們 else str(限[6])
        裡 = [g for (p, o), g in self.全部() if p == 限[3] and self.同類(物, o)]
        if any((self.同類(f[4], 限[3]) or self.同類(限[3], f[4]) for f in self.裝)):
            return _說('佔了幾個容器，裡面有幾個沒說')
        if self.裝:
            佔, 因 = self.佔(限[3], True)
            if not 佔:
                return _說(因)
        elif 裡:
            佔 = ' + '.join(裡)
        else:
            return _說('沒說現在裝了幾個')
        return (f'{總} - ({佔})', '')

    def 要用幾個(self, 要):
        箱, 多 = (要[4], '多' in self.況(要))
        if 多 and (另 := self._已經有別台(箱)):
            return (另, '')
        每 = self.每個裝(箱)
        坐 = self._一人一位(箱, 每)
        每 = [(坐[0], 箱)] if 坐 else 每
        每 = [x for x in 每 if not self._開車的(x[1])] or 每
        車上 = self._分趟載(箱)
        每 = [車上[0]] if 車上 else 每
        if not 每 and (別 := self.只說了別的箱(箱)):
            return _說(題目沒說(f'沒說 {self.看.叫(箱)} 最多裝幾個，題目說的是 {別}'))
        if len(每) != 1:
            return _說(f'沒說 {self.看.叫(箱)} 最多裝幾個' if not 每 else '上限有兩種')
        if any((self.況(f)[-1] == '剛好' for f in self.限)):
            return _說('每個要剛好裝滿，要幾個才夠說不準')
        (幾, 物), = 每
        裝 = [f for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '要裝']
        總 = [坐[1]] if 坐 else [車上[1]] if 車上 else self.要裝的(要, 物, 箱)
        if not 總 and (別 := self.要裝別的(裝, 箱, 物)):
            return _說(題目沒說(f'要裝的是 {別}，題目只說每個 {self.看.叫(箱)} 裝幾個 {self.看.叫(物)}'))
        if len(總) != 1:
            return _說('要裝幾個分不清' if 總 else '沒說要裝幾個')
        沒說幾個 = {(f[3], f[4]) for f in self.事們 if f[0] == '量' and re.fullmatch('k\\d+', str(f[5]))}
        誰有 = [(p, g) for (p, o), g in self.有幾個(箱) if (p, o) not in 沒說幾個]
        手 = [g for p, g in 誰有 if p == 要[3]] if 多 and any((p == 要[3] for p, _ in 誰有)) and all((self.是主(p) for p, _ in 誰有)) else [g for _, g in 誰有]
        if 多 and len(手) == 1 and ((有幾 := self.寫死的(總[0])) is not None) and ((袋 := self.寫死的(手[0])) is not None) and str(幾).isdigit() and (有幾 <= 袋 * int(幾)):
            return ('0', '')
        if 多:
            return (f'上整 ({總[0]} - {手[0]} * {幾}) ÷ {幾}', '') if len(手) == 1 else _說('手上有幾個分不清' if 手 else 題目沒說(f'手上已經有幾個 {self.看.叫(箱)}，沒說'))
        if 手 and (not 裝):
            有幾, 袋 = (self.寫死的(總[0]), self.寫死的(手[0]) if len(手) == 1 else None)
            if None in (有幾, 袋) or not str(幾).isdigit() or 有幾 > 袋 * int(幾):
                return _說('已經有幾個了，問的是全部要幾個還是另外要幾個分不清')
        self.不用剛好(箱)
        return (f'上整 {總[0]} ÷ {幾}', '')

    def _已經有別台(self, 箱) -> str:
        from 基本.查 import 字的用處
        名 = lambda o: [詞形.幹(w) or w for w in self.看.叫(o).lower().split()] if o in self.看.提過 else []
        問名, 全 = (名(箱), self._說過的())
        多派 = lambda m: len(m) > 1 and bool({'又一份', '後面那個'} & 字的用處(m[0]))
        每 = [(名(f[4]), f[6]) for f in 全 if f[0] == '率' and 名(f[4])[-1:] == 問名[-1:] and str(f[6]).isdigit() and (_是位子(f[5], self.看) or self.是人(f[5]))]
        有 = [(名(f[4]), f[5]) for f in 全 if f[0] == '量' and 名(f[4])[-1:] == 問名[-1:]]
        人 = [f[5] for f in 全 if f[0] == '量' and self.是人(f[4])]
        這 = [n for m, n in 每 if 多派(m)]
        那 = [n for m, n in 每 if 有 and m == 有[0][0] and (not 多派(m))]
        if not len(這) == len(那) == len(有) == len(人) == 1 or len(每) != 2 or len(全) != 4 or (not all((str(n).isdigit() for n in (人[0], 有[0][1])))) or (int(人[0]) < int(有[0][1]) * int(那[0])):
            return ''
        return f'上整 ({人[0]} - {有[0][1]} * {那[0]}) ÷ {這[0]}'

    def _大桶裡的(self, 物, 箱) -> str:
        桶 = self._說滿的那個(箱)
        全 = self._說過的()
        if not 桶 or not self.同類(物, 桶[4]) or any((f[0] in ('量', '目標', '取分', '份', '做量') and any((self.同類(物, x) for x in f[3:] if x in self.看.提過)) for f in 全)):
            return ''
        動 = [f for f in 全 if f[0] == '移轉' and self.同類(物, f[5])]
        if any((桶[3] not in f[3:5] or not str(f[6]).replace('.', '', 1).isdigit() for f in 動)) or any((f[0] == '裝載' and f[1] != 桶[1] for f in 全)):
            return ''
        return '(' + ' '.join([str(桶[5]), *(f"{('+' if f[4] == 桶[3] else '-')} {f[6]}" for f in 動)]) + ')'

    def _說過的(self) -> list:
        return [g for g in (self.看.換(f, self.看.帳.填) for f in self.看.帳.事實) if 'x' not in map(str, g) and (not any((g[1] == q[1] for q in self.看.同問)))]

    def _說滿的那個(self, 箱):
        們 = [f for f in self._說過的() if f[0] == '裝載' and self.況(f)[0] == '也許滿' and str(f[5]).isdigit() and (self.看.叫(f[3]).lower() != self.看.叫(箱).lower())]
        return 們[0] if len(們) == 1 and self.看.提過.get(們[0][4]) and (self.看.提過[們[0][4]].類 == '單位') else None

    def _分趟載(self, 箱) -> tuple:
        趟們 = [f for f in self.限 if self.同箱(箱, f[3])]
        滿 = [f for f in self.看.帳.事實 if f[0] == '裝載' and self.況(f)[0] == '也許滿' and (not self.同箱(箱, f[3]))]
        if len(趟們) != 1 or len(滿) != 1 or (not self.趟(箱, [*趟們[0][:4], '外'])) or (not self.同類(趟們[0][5], 滿[0][4])) or (not all((str(n).isdigit() for n in (趟們[0][6], 滿[0][5])))) or (int(滿[0][5]) <= int(趟們[0][6])):
            return ()
        return ((趟們[0][6], 趟們[0][5]), str(滿[0][5]))

    def _一人一位(self, 箱, 每: list) -> tuple:
        司機 = {o for _, o in 每 if self._開車的(o)}
        每 = [x for x in 每 if x[1] not in 司機]
        位 = [x for x in 每 if _是位子(x[1], self.看) or x[1] not in self.看.提過 or x[1] == 箱]
        if any((f[0] not in ('量', '率') for f in self.看.帳.事實 if 'x' not in map(str, f) and f not in self.看.同問)):
            return ()
        if len(位) != 1 or not all((self.是人(o) for _, o in 每 if o != 位[0][1])):
            return ()
        問的 = {str(f[5]) for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '要裝' and self.是人(f[4]) and (f[4] not in 司機)}
        人們 = 問的 or {str(f[5]) for f in self.事們 if f[0] == '量' and self.是人(f[4]) and (f[4] not in 司機)} | {str(n) for n, o in 每 if self.是人(o)}
        人句 = [f for f in self.事們 if f[0] == '量' and self.是人(f[4]) and (f[4] not in 司機)]
        if not 問的 and len(人們) > 1 and all((f[1].split('.')[0] == 人句[0][1].split('.')[0] for f in 人句)) and all((str(f[5]).isdigit() for f in 人句)):
            return (位[0][0], f"({' + '.join((str(f[5]) for f in 人句))})")
        群 = {f[4] for f in self.事們 if f[0] == '量' and self.是人(f[4]) and (f[4] not in 司機)} | {o for _, o in 每 if self.是人(o)}
        別的 = [f for f in self.事們 if f[0] == '量' and (not self.是人(f[4])) and (f[4] not in 司機) and (not _是位子(f[4], self.看)) and (not self.同箱(箱, f[4])) and (not self.同箱(箱, f[3]))]
        return (位[0][0], 人們.pop()) if len(人們) == 1 and (問的 or len(群) == 1) and (not 別的) else ()

    def 只說了別的箱(self, 箱) -> str:
        import 大類小類
        if any((箱 in map(str, f) for f in self.看.帳.事實 if 'x' not in f)):
            return ''
        甲 = 詞形.單(self.看.叫(箱).lower().split()[-1])
        有量 = [f[4] for f in self.看.帳.事實 if f[0] == '量' and 'x' not in f]
        箱們 = [f[3] if ['性質', '上限'] in f else self.底(f) for f in [*self.限, *self.看.帳.事實] if f[0] == '率' and f[5] in 有量]
        有 = {詞形.單(self.看.叫(b).lower().split()[-1]) for b in 箱們 if isinstance(b, str) and b in self.看.提過}
        return '、'.join(sorted(有)) if 有 and (not any((甲 == x or 大類小類.屬於(甲, x) or 大類小類.屬於(x, 甲) for x in 有))) else ''

    def 要裝別的(self, 裝, 箱, 物) -> str:
        import 大類小類
        if self.看.叫(物) == self.看.叫(箱):
            return ''
        裡面 = {tuple((詞形.單(w.split()[-1]) for w in 字.lower().split(' of '))) for f in self.看.帳.事實 if f[1] in self.看.源們 for 格, _, 字 in self.看.文們(f) if 格 == '物' and 字.lower().count(' of ') == 1 and all(字.lower().split(' of '))}
        for f in 裝:
            for x in f[3:]:
                if isinstance(x, str) and x in self.看.提過 and (x not in (箱, 物)) and (not self.同類(x, 物)) and (not self.同箱(箱, x)) and (self.看.提過[x].類 in ('物品', '容器')):
                    甲, 乙 = (詞形.單(self.看.叫(k).lower().split()[-1]) for k in (物, x))
                    if (甲, 乙) in 裡面:
                        continue
                    if not 大類小類.同一樣(甲, 乙):
                        return 乙
        return ''

    def 不用剛好(self, 箱) -> None:
        沒說 = {f[1].split('.')[0] for f in self.事們 if f[0] == '量' and self.同箱(箱, f[4]) and (not str(f[5])[:1].isdigit())}
        self.事們[:] = [f for f in self.事們 if not (f[0] == '率' and f[1].split('.')[0] in 沒說 and self.同箱(箱, self.底(f), f))]

    def 同箱(self, 要, 有, f=None):
        if 有 not in self.看.提過:
            return False
        名 = ' '.join((w for w in self.看.叫(要).lower().split() if w not in ('full', 'complete', 'fewest')))
        寫的 = [x[2].lower() for x in (self.看.源們.get(f[1], []) if f else []) if isinstance(x, list) and x[1].startswith('總@')]
        return self.同類(要, 有) or 名 in (self.看.叫(有).lower(), *寫的)

    @staticmethod
    def 底(f):
        return f[7] if len(f) > 7 and isinstance(f[7], str) and f[7] else f[4]

    def 每個裝(self, 箱):
        大 = self._說滿的那個(箱)
        大 = 大[3] if 大 else ''
        出 = [(f[6], f[5]) for f in self.限 if f[3] != 大 and self.同箱(箱, f[3], f) or self.趟(箱, f)]
        出 += [(f[6], f[5]) for f in self.事們 if f[0] == '率' and ['性質', '上限'] not in f and self.同箱(箱, self.底(f), f) and (not (f[5] in self.看.提過 and self.看.提過[f[5]].類 == '錢'))]
        出 += [(f[5], f[4]) for f in self.裝 if self.況(f)[0] == '載著' and self.同箱(箱, f[3], f)]
        共 = self.箱裡一共(箱) + [f for f in self.事們 if f[0] == '量' and any((f[4] == g[5] and self.同箱(箱, g[3], g) for g in self.限))]
        return 出 + [(f[5], f[4]) for f in self.事們 if f[0] == '量' and f not in 共 and self.同箱(箱, f[3], f)]

    def 箱裡一共(self, 箱) -> list:
        每 = [f for f in self.事們 if f[0] == '率' and ['性質', '上限'] not in f and self.同箱(箱, self.底(f), f)]
        好幾個 = lambda f: any((x.號 == f[3] and x.多 for n, 們 in self.看.帳.提到們 if n == int(re.match('S(\\d+)', f[1])[1]) for x in 們))
        return [f for f in self.事們 if f[0] == '量' and f[1].startswith('S') and re.fullmatch('\\d+', str(f[5])) and self.同箱(箱, f[3], f) and any((self.同類(g[5], f[4]) for g in 每)) and 好幾個(f)]

    def 總容量(self, 要):
        _, *說 = self.況(要)
        問幾 = next((f[5] for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '問幾個箱'), '2' if '兩個' in 說 else None)
        行 = [(f[3], f[5], f[6], f) for f in self.限] + [(self.底(f), f[5], f[6], f) for f in self.事們 if f[0] == '率' and ['性質', '上限'] not in f]
        行 += [(f[3], f[4], f[5], f) for f in self.裝 if self.況(f)[0] == '載著']
        行 = [x for x in 行 if x[0] in self.看.提過 and x[1] in self.看.提過 and (self.看.提過[x[1]].類 != '錢' or (要[4] in self.看.提過 and self.看.提過[要[4]].類 == '錢'))]
        if '誰' in 說:
            主們 = {p for (p, o), _ in self.全部() if any((self.同箱(o, x[0], x[3]) for x in 行))}
            if 要[3] == '外' and len(主們) == 1 and ('那裡' not in 主們):
                要 = [*要[:3], *主們, *要[4:]]
            行 = [x for x in 行 if any((p == 要[3] and self.同箱(o, x[0], x[3]) for (p, o), _ in self.全部()))]
            有 = [g for (p, o), g in self.全部() if p == 要[3] and any((self.同箱(o, x[0], x[3]) for x in 行))]
        else:
            行 = [x for x in 行 if self.同種箱(要[3], x[0], x[3])]
            有 = [str(f[5]) if f[3] == '外' else self.格(f[3], f[4]) for f in self.事們 if f[0] == '量' and any((self.同箱(要[3], f[4]) or f[4] == x[0] for x in 行))]
            有 = list(dict.fromkeys(有))
        if not 行:
            return _說('沒說這種容器最多裝幾個')
        項 = []
        for _, 物, 每, f in 行:
            倍 = '1' if 要[4] == '外' or self.同類(要[4], 物) or self.同類(物, 要[4]) else _換算(_單位(self.看, 要), _單位(self.看, f))
            if not 倍:
                return _說(f'容器裝的是 {self.看.叫(物)}，問的是 {self.看.叫(要[4])}')
            項.append(f'{每} * {倍}' if 倍 != '1' else str(每))
        if len(行) == 1:
            if len(有) > 1:
                return _說('容器有幾個講了不只一次')
            if 有 and 問幾 and (有[0] != 問幾) and (not re.fullmatch('\\S+\\.\\S+', 有[0])):
                return _說('容器有幾個，前面說的跟問的不一樣')
            if not 有 and (not 問幾 or ('指前面的' in 說 and 行[0][3][0] == '率' and ('兩個' in 說))):
                return _說('沒說有幾個容器')
            if not 有 and '指前面的' in 說 and self.一個一個說的(行[0][3]):
                return _說('問的那幾個，前面只說了一個')
            return (f'{項[0]} * {問幾 or 有[0]}', '')
        if 有 or (問幾 and int(問幾) != len(行)):
            return _說('容器有好幾種，各有幾個分不清')
        return (' + '.join(項), '')

    def 同種箱(self, 要, 有, f):
        甲, 乙 = ({_幹(w) for w in self.看.叫(x).lower().split()} - {'full', 'complete'} for x in (要, 有))
        return self.同箱(要, 有, f) or 甲 <= 乙

    def 一個一個說的(self, f) -> bool:
        return any((self.況(g)[0] == '也許滿' for g in self.看.帳.事實 if g[0] == '裝載' and g[1].split('.')[0] == f[1].split('.')[0]))

    def 別人的(self, f, 誰) -> bool:
        n = int(f[1][1:].split('.')[0])
        人們 = {x.號 for k, 們 in self.看.帳.提到們 if k == n for x in 們 if x.類 == '人' and (not self.同類(x.號, f[4]))}
        return bool(人們) and 誰 not in 人們

    def 寫死的(self, 式):
        if str(式).isdigit():
            return int(式)
        if (m := re.fullmatch('\\((\\S+) \\* (\\d+/\\d+)\\)', str(式))):
            return None if (全 := self.寫死的(m[1])) is None else 全 * F(m[2])
        m = re.fullmatch('([^.@()\\s]+)\\.([^.@()\\s]+)@t(\\d+)', str(式))
        關 = [f for f in self.事們 if m and (m[1], m[2]) in 拿(f[0]).帳格(f[3:]) and (int(f[2][1:]) <= int(m[3]))]
        量的, 動的 = ([f for f in 關 if f[0] == '量'], [f for f in 關 if f[0] == '移轉'])
        if len(量的) != 1 or len(量的) + len(動的) != len(關) or (not all((str(x).isdigit() for x in (量的[0][5], *(f[6] for f in 動的))))):
            return None
        return int(量的[0][5]) + sum((int(f[6]) * (1 if f[4] == m[1] else -1) for f in 動的))

    def 只說過一批(self, 物, 誰) -> str:
        自己 = self.看.叫(物).lower()

        def 是它(o):
            return self.同類(物, o) or (o in self.看.提過 and 物 in self.看.提過 and (self.看.提過[物].類 == self.看.提過[o].類 == '單位') and (詞形.幹(self.看.叫(o).lower().split(' of ')[0]) == 詞形.幹(自己)))
        說過 = [f for f in self.事們 if f[0] in ('量', '移轉', '取分') and any((是它(o) for _, o in self.看.帳格(f))) and (not (f[0] == '量' and str(f[5]) == '0' and ('起' in f[1])))]
        說過 += [f for f in self.事們 if f[0] == '做量' and [詞形.幹(w) for w in f[5].lower().split('·')] == [詞形.幹(w) for w in 自己.split()]]
        if not 說過 or any((f[0] not in ('移轉', '做量') or not re.fullmatch('\\d+(?:\\.\\d+)?', str(f[6])) or (誰 and 誰 not in (f[3:5] if f[0] == '移轉' else f[3:4])) for f in 說過)) or len({(f[0], *f[3:5], self.看.動詞(f)) for f in 說過}) > 1:
            return ''
        from 基本.查 import 動作類
        if (說過[0][0] == '做量' or 說過[0][4] == '外') and 動作類(self.看.動詞(說過[0]) or str(說過[0][4])) == '用掉':
            raise 分不清(題目沒說(f'那些 {self.看.叫(物)} 已經用掉了，還要裝幾個沒說'))
        return str(說過[0][6]) if len(說過) == 1 else f"({' + '.join((str(f[6]) for f in 說過))})"

    def 要裝的(self, 要, 物, 箱) -> list:
        if (倒 := self._大桶裡的(物, 箱)):
            return [倒]
        if (裝 := [f for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '要裝']):
            if not self.同類(物, 裝[0][4]) and self.看.叫(物).lower() != _單位(self.看, 裝[0]) and (not (self.是人(物) and self.是人(裝[0][4]))):
                return []
            裝 = [f for f in 裝 if '全部' not in self.況(f)]
        if 裝:
            有 = [f[5] for f in self.事們 if f[0] == '量' and f[3] != '外' and self.同類(物, f[4]) and (not self.同箱(箱, f[3]))]
            return [str(裝[0][5]), *(str(n) for n in 有 if str(n) != str(裝[0][5]))]
        誰 = 要[3] if self.是主(要[3]) else None
        import 事實_移轉
        全裝們 = [f for f in self.裝 if self.況(f)[0] == '全裝' and self.同類(物, f[4])]
        if len(全裝們) == 1 and (扣 := 事實_移轉.挑剩的(全裝們[0], self.看)):
            們 = [f'{p}.{o}@{全裝們[0][2]}' for (p, o), _ in self.有幾個(物)] or [x for x in [self.只說過一批(物, 誰)] if x]
            全部 = self.寫死的(們[0]) if len(們) == 1 else None
            if 全部 is None:
                return []
            留 = 全部 - int(扣) if str(扣).isdigit() else 全部 * F(str(扣)[2:])
            return [str(留)] if 留 >= 0 and F(留).denominator == 1 else []
        import 事實_量
        有留 = any((self.況(f)[0] == '全裝' and 事實_量.其餘以外的(f, self.看) for f in self.裝))
        if not 有留 and (只有 := self.只說過一批(物, 誰)):
            return [只有]
        if (全 := [f for f in self.裝 if self.況(f)[0] == '全裝' and self.同類(物, f[4]) and (self.是主(f[3]) or f[3] in self.看.提過)]):
            if len(全) > 1 or (誰 and 誰 != 全[0][3]):
                return []
            們 = [f'{p}.{o}@{全[0][2]}' for (p, o), _ in self.有幾個(物) if p == 全[0][3]]
            if 們 and (留 := 事實_量.其餘以外的(全[0], self.看)):
                return [f"({' + '.join(們)} - {留[5]})"]
            return [f"({' + '.join(們)})" if len(們) > 1 else 們[0]] if 們 else []
        if (放 := [f for f in self.事們 if f[0] in ('取分', '移轉') and f[3] in self.看.提過 and self.同類(物, f[5]) and self.同箱(箱, f[4])]):
            if len(放) > 1 or (誰 and 誰 != 放[0][3]) or (not (前 := re.fullmatch('t(\\d+)', str(放[0][2])))):
                return []
            if 放[0][0] == '移轉':
                return [str(放[0][6])]
            if not int(前[1]):
                return []
            誰的, 放前 = (放[0][3], [f for f in self.事們 if f[0] == '移轉' and 放[0][3] in f[3:5] and self.同類(物, f[5]) and re.fullmatch('t\\d+', str(f[2])) and (int(f[2][1:]) < int(前[1]))])
            if 放前 and (not any((f[0] == '量' and f[3] == 誰的 and self.同類(物, f[4]) for f in self.事們))) and all((re.fullmatch('\\d+', str(f[6])) for f in 放前)):
                手上 = str(sum((int(f[6]) * (1 if f[4] == 誰的 else -1) for f in 放前)))
            else:
                手上 = f'{誰的}.{放[0][5]}@t{int(前[1]) - 1}'
            return [手上 if str(放[0][6]) == '1' else f'({手上} * {放[0][6]})']
        if (共 := self.箱裡一共(箱)) and (not 誰):
            return [str(f[5]) for f in 共 if self.同類(物, f[4])]
        等們 = [f for f in self.裝 if self.況(f)[0] in ('在等', '坐著') and self.同類(物, f[4])]
        if 誰 and any((self.別人的(f, 誰) for f in 等們)):
            return []
        等 = [str(f[5]) for f in 等們]
        if len(等) == 1 and any((f[0] == '率' and self.同箱(箱, self.底(f), f) and (f[1].split('.')[0] == 等們[0][1].split('.')[0]) for f in self.事們)):
            return 等
        有 = [(p, g) for (p, o), g in self.有幾個(物) if not self.同箱(箱, p)]
        if not 有 and (物 == 箱 or self.是位子(物) or (self.是人(物) and {self.看.叫(物).lower(), 詞形.幹(self.看.叫(物).lower())} & {*字表()['泛稱的人']})):
            人們 = {o for (p, o), _ in self.全部() if self.是人(o) and self.看.提過[o].多 and (not self.同箱(箱, p))}
            有 = [(p, g) for (p, o), g in self.全部() if o in 人們 and (not self.同箱(箱, p))] if len(人們) == 1 else []
            if 有 and any((f[0] == '份' and f[4] in 人們 and ('x' not in map(str, f)) for f in (self.看.換(g, self.看.帳.填) for g in self.看.帳.事實))):
                有 = []
            if 有 and any((f[0] == '做量' and {詞形.幹(str(f[5]).lower())} & {詞形.幹(self.看.叫(o).lower()) for o in 人們} for f in self.事們)):
                有 = []
        if 誰 and any((self.是主(p) for p, _ in 有)):
            實有主 = {f[3] for f in self.事們 if f[0] == '量' and self.是主(f[3]) and self.同類(物, f[4])} | {f[4] for f in self.事們 if f[0] == '移轉' and self.是主(f[4]) and self.同類(物, f[5])}
            無主 = [x for x in 有 if x[0] == '那裡' or (not self.是主(x[0]) and x[0] != '外')]
            if not 實有主 and len(無主) == 1:
                有 = 無主
            else:
                有 = [x for x in 有 if x[0] == 誰]
        人們 = [p for p, _ in 有]
        if len(有) > 1 and len({*人們}) == len(有) and all((self.是人(p) for p in 人們)) and ({*人們} == {*str(要[3]).split('+')} or (要[3] == '外' and any((self.況(f)[0] == '全裝' for f in self.裝)))) and ((共 := self.大家一共(人們, 物)) is not None):
            return [str(共)]
        if len(有) != 1 and (另 := self.另外說的(物, 箱)):
            有 = [('', 另)]
        要的 = [str(f[5]) for f in self.事們 if f[0] == '目標' and str(f[5]).isdigit() and self.同類(物, f[4]) and (not 誰 or f[3] == 誰)]
        return 等 + 要的 + [g for _, g in 有]

    def 大家一共(self, 人們, 物):
        有, 比, 去, 號 = ({}, [], [], {})
        整 = lambda t: int(str(t)[1:])
        for f in self.事們:
            if f[0] == '率' or not any((self.同樣(物, o) for _, o in self.看.帳格(f))):
                continue
            人, 值 = (f[3], f[5]) if f[0] == '量' else (f[4], f[6]) if f[0] == '移轉' and f[3] == '外' else ('', '')
            if f[0] == '比較' and {f[3], f[4]} <= {*人們} and (f[6] in ('差', '倍')):
                比.append((f[3], f[4], f[6], f[7], f[2]))
            elif 人 in 人們 and 人 not in 有 and str(值).isdigit():
                有[人], 號[f'⟨{f[1]}⟩'] = (F(str(值)), 人)
            elif 人 in 人們 and 人 not in 有 and isinstance(值, list) and (值[0] == '算') and (值[1] in ('差', '倍')):
                比.append((人, 值[2], 值[1], 值[3], f[2]))
            elif f[0] == '移轉' and f[3] in 人們 and (f[4] == '外') and str(f[6]).isdigit():
                去.append(f)
            elif f[0] != '裝載':
                return None
        for _ in 人們:
            for 甲, 乙, 型, 幾, _ in 比:
                乙 = 號.get(乙, 乙)
                if 乙 in 有 and 甲 not in 有:
                    有[甲] = 有[乙] + F(str(幾)) if 型 == '差' else 有[乙] * F(str(幾))
        if {*有} != {*人們} or len(比) >= len(人們) or any((整(g[2]) <= 整(t) for g in 去 for *_, t in 比)) or (min(有.values()) < 0):
            return None
        共 = sum(有.values()) - sum((int(f[6]) for f in 去))
        return 共 if 共 >= 0 and F(共).denominator == 1 else None

    def 是位子(self, 物) -> bool:
        from 占位讀者 import 是位子的字
        return 物 in self.看.提過 and 詞形.幹(self.看.叫(物).lower()) in {詞形.幹(w) for w in 是位子的字()}

    def 另外說的(self, 物, 箱) -> str:
        叫 = lambda o: self.看.叫(o).lower() if o in self.看.提過 else ''
        名 = 叫(物)
        說 = [f for f in self.看.帳.事實 if f[0] not in ('率', '目標', '早於') and 'x' not in map(str, f) and (not self.同箱(箱, f[4]))]
        if not 名 or not 說 or len({f[1].split('.')[0] for f in 說}) != 1 or (not all((re.fullmatch('\\d+', str(f[-1] if f[0] != '做量' else f[6])) for f in 說))):
            return ''
        if all((f[0] == '量' for f in 說)) and len({self.看.帳.填.get(f[3], f[3]) for f in 說}) == 1:
            泛 = ({名, 詞形.幹(名)} & {*字表()['泛稱的人'], 'passenger'} or 物 == 箱 or self.是位子(物)) and all((self.是人(f[4]) for f in 說))
            少說 = len(說) == 1 and (名.endswith(' ' + 叫(說[0][4])) or 叫(說[0][4]).endswith(' ' + 名)) and bool(叫(說[0][4]))
            if 少說 or (len(說) == 1 and 叫(說[0][4]).startswith(名 + ' of ')) or 泛 or (len(說) > 1 and all((叫(f[4]).endswith(' ' + 名) for f in 說))):
                return ' + '.join((str(f[5]) for f in 說))
        if len(說) == 1 and 說[0][0] == '做量' and (做的 := 詞形.幹(str(說[0][5]).lower())) and (做的 == 名 or 名.endswith(' ' + 做的)):
            from 基本.查 import 動作類
            return str(說[0][6]) if 動作類(詞形.幹(str(說[0][4]).lower()) or str(說[0][4])) in ('拿到', '做出', '用錢換進來', '放', '做', '移動') else ''
        return ''

    def 平分的(self, 箱, 物):
        們 = [f for f in self.事們 if f[0] == '率' and self.同箱(箱, self.底(f), f) and self.同類(物, f[5])]
        前面的 = [g for g in self.看.帳.事實 if len(們) == 1 and isinstance(們[0][-1], list) and (們[0][-1][:1] == ['總份']) and (g[0] == '量') and ([self.看.帳.填.get(g[3], g[3]), g[4]] == 們[0][-1][1:3]) and re.fullmatch('\\d+', str(g[5]))]
        if len(前面的) == 1 and (not re.fullmatch('\\d+', str(們[0][3]))):
            們 = [[*們[0][:3], str(前面的[0][5]), *們[0][4:]]]
        if len(們) != 1 or not re.fullmatch('\\d+', str(們[0][3])) or (not re.fullmatch('\\d+', str(們[0][4]))) or str(們[0][6])[:1].isdigit():
            return None
        別 = [g for g in self.看.帳.事實 if g[0] in ('量', '移轉', '取分', '裝載') and 'x' not in map(str, g) and (g[1].split('.')[0] != 們[0][1].split('.')[0]) and (g not in 前面的)]
        from 概念.每一個裡面 import 字表 as 每份的字
        return 們[0] if not 別 and any((格 == '依' and w.lower() in 每份的字['均分'] for 格, _, w in self.看.文們(們[0]))) else None

    def 裝起來(self, 要, 況):
        if 況 in ('裝滿', '剛好'):
            每 = self.每個裝(要[4])
        else:
            每 = [(f[6], f[5]) for f in [*self.事們, *self.限] if f[0] == '率' and self.同類(要[4], f[5])]
        if len(每) != 1:
            return _說('沒說一個裝幾個' if not 每 else '一個裝幾個有兩種說法')
        (幾, 物), = 每
        箱 = 要[4] if 況 in ('裝滿', '剛好') else next((f[3] if f[3] in self.看.提過 and ['性質', '上限'] in f else self.底(f) for f in [*self.事們, *self.限] if f[0] == '率' and self.同類(要[4], f[5])))
        if 況 == '裝剩' and (用了 := _用了幾排(箱, self.看)) and (len((總 := self.要裝的(要, 物, 箱))) == 1):
            return (f"{re.sub('@t[0-9]+', f'@t{用了[1]}', 總[0])} - {用了[0]} * {幾}", '')
        裝滿了 = _裝滿了幾箱(箱, self.看) if 況 == '裝剩' else None
        if 裝滿了 is not None:
            if any((f[0] == '移轉' and self.同箱(箱, f[5]) for f in self.看.帳.事實)):
                return _說('裝好的又搬走幾盒，剩下的算不算盒子裡的，沒說')
            總 = self.要裝的(要, 物, 箱)
            return (f'{總[0]} - {裝滿了} * {幾}', '') if len(總) == 1 else _說('要裝幾個分不清' if 總 else '沒說要裝幾個')
        if 況 == '裝剩' and (平 := self.平分的(箱, 物)):
            self.事們[:] = [f for f in self.事們 if f[1] != 平[1]]
            self.事們.append(['整除', f'{要[1]}整', f't{self.看.現}', str(平[3]), str(平[4]), 'k9801', 'k9802', 'k9803', None])
            return (f'{平[3]} - {平[4]} * k9801', '')
        if [f for f in self.事們 if f[0] == '量' and self.同箱(箱, f[4]) and str(f[5])[:1].isdigit()]:
            return _說('容器有幾個說過了，不一定都裝得完')
        總 = self.要裝的(要, 物, 箱)
        if len(總) != 1:
            return _說('要裝幾個分不清' if 總 else '沒說要裝幾個')
        if 況 == '剛好' and (共 := self.寫死的(總[0])) is not None and str(幾).isdigit() and 共 % int(幾):
            return _說(題目沒說('裝不滿的那一包算不算，沒說'))
        if 況 != '剛好':
            self.不用剛好(箱)
        if '/' in 總[0]:
            return (f'下整 {共} ÷ {幾}', '') if 況 == '剛好' and 共 is not None and (共 == int(共)) else _說('裝進去的是一共的幾分之幾，算不出是幾個')
        if 況 in ('裝滿', '剛好'):
            return (f'下整 {總[0]} ÷ {幾}', '')
        self.事們.append(['整除', f'{要[1]}整', f't{self.看.現}', 總[0], str(幾), 'k9801', 'k9802', 'k9803', None])
        return (f'{總[0]} - {幾} * k9801', '')

    def 趟(self, 箱, f):
        return self.看.叫(箱).lower().split()[-1] in ('trip', 'load', 'ride') and (f[4] == 箱 or f[4] == '外')

def 當作有(g, 看) -> list:
    return [(g[3], g[4])] if g[0] == '裝載' and 看.角色(g) in ('也許滿', '載著') else []

def 要買幾包(事們, 要, 看) -> list:
    if 要[0] != '移轉' or 要[3] != '外' or 要[6] != 'x' or (要[5] not in 看.提過) or (看.提過[要[5]].類 in ('人', '錢')):
        return 要
    每 = _容量(事們, 看).每個裝(要[5])
    目 = [f for f in 事們 if f[0] == '目標' and f[3] == 要[4] and (f[6] == '有') and str(f[5]).isdigit()]
    if len(每) != 1 or len(目) != 1 or (not 看.同類(每[0][1], [目[0][4]])):
        return 要
    新 = ['裝載', 要[1] + '包', 要[2], 要[4], 要[5], 'x']
    看.抄來源(要, 新, '要用')
    return 新

def _問裝滿(要, 事們, 看) -> bool:
    問 = 要[0] == '率' and ['性質', '上限'] in 要 and (str(要[6]) == 'x') or (要[0] == '尺寸' and 要[4] == '體積')
    滿 = {f[3] for f in 事們 if f[0] == '裝載' and 看.角色(f) == '幾成滿'}
    同一個 = lambda p: p == 要[3] or (p in 看.提過 and 要[3] in 看.提過 and 看.叫(p).lower().endswith(' ' + 看.叫(要[3]).lower()))
    return 問 and len(滿) == 1 and 同一個(*滿) and (not any((f[0] == '尺寸' or (f[0] == '率' and ['性質', '上限'] in f) for f in 事們)))

def _裝滿是多少(要, 事們, 看) -> tuple:
    成 = 多 = None
    要 = [*要[:3], next((f[3] for f in 事們 if f[0] == '裝載' and 看.角色(f) == '幾成滿')), *要[4:]]
    出, 單們, 質們 = ([], set(), {看.叫(要[5]).lower().partition(' of ')[2]} - {''} if 要[0] == '率' else set())
    自己有 = {f[3] for f in 事們 if f[0] == '量'} | {f[4] for f in 事們 if f[0] == '移轉'}
    第幾 = lambda f: (int(f[2][1:]), int(f[1][1:].split('.')[0]))
    for f in sorted(事們, key=第幾):
        if f[0] == '裝載' and 看.角色(f) == '幾成滿':
            新 = F(str(f[5]))
            if not 0 <= 新 <= 1:
                return _說(f'最多只能裝滿，題目說裝了 {f[5]}')
            if 成 is not None:
                if 成 == 新:
                    return _說('前後一樣滿，推不出裝滿是多少')
                出.append((f'{多} / ({新 - 成})', 多 / (新 - 成)))
            成, 多 = (新, F(0))
        elif f[0] in ('量', '移轉'):
            物, 數 = (f[4], f[5]) if f[0] == '量' else (f[5], f[6])
            if f[0] == '移轉' and f[4] == '外' and (f[3] in 看.提過) and (看.提過[f[3]].類 == '人') and (f[3] not in 自己有):
                f = [*f[:3], '那裡', *f[4:]]
            if 物 not in 看.提過 or (看.提過[物].類 != '單位' and (not (要[0] == '率' and 要[5] == 物))) or (f[0] == '量' and f[3] not in (要[3], '那裡')) or (f[0] == '移轉' and (not {f[3], f[4]} & {要[3], '那裡'})):
                return _說(f'有一件事不知道有沒有動到 {看.叫(要[3])}')
            if not re.fullmatch('\\d+(?:/\\d+)?', str(數)) or 成 is None:
                return _說(f'{看.叫(要[3])} 動了多少，還不會算')
            單們.add(看.叫(物).lower().partition(' of ')[0])
            質們 |= {看.叫(物).lower().partition(' of ')[2]} - {''}
            if f[0] == '量':
                if not 成:
                    return _說('空的，推不出裝滿是多少')
                出.append((f'{F(數) - 多} / ({成})', (F(數) - 多) / 成))
            else:
                多 += F(數) if f[4] in (要[3], '那裡') else -F(數)
        else:
            return _說(f'有一件事不知道有沒有動到 {看.叫(要[3])}')
    if len(質們) > 1:
        return _說('動的是另一種東西')
    if 要[0] == '率' and 單們 != {看.叫(要[5]).lower().partition(' of ')[0]}:
        return _說('問的單位和說的單位不同，還不會換')
    if not 出:
        return _說(題目沒說(f'只說了幾成滿，沒說裡面有多少，{看.叫(要[3])} 裝滿是多少推不出來'))
    if len({v for _, v in 出}) > 1 or 出[0][1] <= 0:
        return _說(題目沒說(f'說的對不起來，{看.叫(要[3])} 裝滿不會是這樣'))
    return (出[0][0], '')

def _差幾成(要, 事們, 看) -> str:
    滿 = [f for f in 事們 if f[0] == '裝載' and 看.角色(f) == '幾成滿']
    上限 = [f for f in 事們 if f[0] == '率' and ['性質', '上限'] in f] or getattr(看, '滿是', [])
    看.滿是 = 上限
    if 要[0] != '移轉' or str(要[6]) != 'x' or len(滿) != 2 or (len(上限) != 1) or (len({*(f[3] for f in 滿), 上限[0][3]}) != 1) or (滿[0][3] not in 要[3:5]) or (要[5] != 上限[0][5]) or any((f not in 滿 and f[0] not in ('裝載', '率') for f in 事們)):
        return ''
    前, 後 = (F(str(f[5])) for f in 滿)
    差 = 後 - 前 if 要[4] == 滿[0][3] else 前 - 後
    return f'{上限[0][6]} * ({差})' if 0 < 差 <= 1 and max(前, 後) <= 1 else ''

def 問用上幾個(箱, 看) -> bool:
    from 基本.查 import 用處的字
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    問 = [g for g in 們 if 'x' in g and (g[0] == '裝載' and 看.角色(g).split('·')[0] == '要用' and ('多' not in 看.角色(g)) and (g[4] == 箱) or (g[0] == '移轉' and g[4] == '外' and (g[5] == 箱) and (g[6] == 'x') and (看.原形(看.動詞(g)) in {'use', *用處的字('要用上幾個')})))]
    每 = [g for g in 們 if g[0] == '率' and 箱 in (g[3], g[4])]
    有 = [g for g in 們 if g[0] == '量' and re.fullmatch('\\d+', str(g[5]))]
    return len(問) == 1 and len(每) == 1 and (len([g for g in 有 if g[4] == 箱]) == 1) and (len([g for g in 有 if g[4] == 每[0][5] and g[3] != 箱]) == 1) and (not any((g[0] in ('移轉', '取分') and 'x' not in g and (箱 in (g[5],)) for g in 們)))

def _會超過(有: F, 全: F, 桶: str, 起: int, 表: list) -> bool:
    for g in sorted((g for g in 表 if g[0] in ('移轉', '取分') and 桶 in g[3:5] and ('x' not in 攤(g)) and (int(g[2][1:]) >= 起)), key=lambda g: int(g[2][1:])):
        多少 = F(g[6]) * (有 if g[0] == '取分' else 1)
        有 += 多少 if g[4] == 桶 else -多少
        if 有 > 全:
            return True
    return False

def _說了現在有(載, 表) -> bool:
    return any((f[0] == '加總' and any((str(格).startswith(f'{載[3]}.{載[4]}@') for x in f if isinstance(x, list) for 格 in x)) or (f[0] == '率' and f[5] == 載[4] and str(f[3])[:1].isdigit() and (['性質', '上限'] not in f)) for f in 表))

@登記
class 裝載(一種):
    名, 看同問, 重播欄 = ('裝載', True, ('處', '物', '值'))
    分單複 = False

    def 接手(self, 要, 事們, 看):
        return 要[0] == '移轉' and 要[5] in 看.提過 and 問用上幾個(要[5], 看) or _問裝滿(要, 事們, 看) or bool(_差幾成(要, 事們, 看)) or bool(self._載的(要, 看)) or (_問剩幾位(要, 看) and self.說了誰佔(要, 事們, 看)) or bool(self.分裝(要, 事們, 看))

    def 挑問的(self, 找們, 表上):
        率 = [f for f in 找們 if f[0] == '率' and ['性質', '上限'] in f]
        載 = [f for f in 找們 if f[0] == '裝載']
        if len(找們) == 2 and len(率) == len(載) == 1 and _說了現在有(載[0], 表上):
            return [['量', *載[0][1:5], 'x']]
        if len(找們) == 2 and len(率) == len(載) == 1 and any((f[0] == '率' and ['性質', '上限'] in f and (f[3:6] == 率[0][3:6]) and (f[1].partition('.')[0] in {g[1].partition('.')[0] for g in 表上 if g[0] == '裝載' and g[3] == 載[0][3]}) for f in 表上)) and (sum((g[0] == '裝載' and g[3] == 載[0][3] for g in 表上)) == 1):
            return 率
        if len(找們) != 2 or len(率) != 1 or len(載) != 1 or (not any((f[0] == '裝載' and f[3] == 率[0][3] and (f[4] == '外') for f in 表上))) or any((f[0] == '率' and ['性質', '上限'] in f for f in 表上)):
            return None
        return 率

    @staticmethod
    def 分裝(要, 事們, 看) -> str:
        if 要[0] == '量' and 要[5] == 'x' and ('剩下' in 看.問法) and (要[4] in 看.提過):
            裝 = [f for f in 看.帳.事實 if f[0] == '裝載' and 看.角色(f) in ('在等', '全裝')]
            第幾句 = lambda f: int(f[1][1:].split('.')[0])
            率 = [f for f in 看.帳.事實 if len(裝) == 1 and f[0] == '率' and (第幾句(f) == 第幾句(裝[0]))]
            裝的率 = [f for f in 看.帳.事實 if f[0] == '率' and 看.換(f, 看.帳.填)[5] == 要[4] and str(f[6]).isdigit()]
            前後 = {第幾句(f) < 第幾句(裝的率[0]) for f in 看.帳.事實 if f[0] in ('量', '移轉', '取分') and 'x' not in f and (要[4] in f[3:6] if 第幾句(f) < 第幾句(裝的率[0]) else f[0] != '量')} if len(裝的率) == 1 else set()
            if 前後 == {False}:
                return ''
            if len(裝的率) == 1 and _裝滿了幾箱(看.換(裝的率[0], 看.帳.填)[4], 看) is not None:
                return '裝剩'
            if len(率) == 1 and str(率[0][6]).isdigit() and (率[0][5] == 要[4]) and (not any((f[0] != '量' and 第幾句(f) > 第幾句(裝[0]) and ('x' not in f) for f in 看.帳.事實))):
                return '裝剩'
        原, 滿 = (要[0], '裝滿' if any((格 == '物' and w.lower().startswith(('full ', 'complete ', 'whole ')) for 格, _, w in (看.文們(要) if 要[1] in 看.源們 else ()))) else '剛好')
        if 要[0] == '移轉' and 'x' in 攤(要[6:]) and (看.動詞(要) in 字表()['裝成幾份的動作']):
            要 = ['量', *要[1:3], '外', 要[5], 'x']
        if 要[0] != '量' or 要[4] not in 看.提過 or 看.提過[要[4]].類 in ('人', '錢'):
            return ''
        算 = _容量(事們, 看)
        箱的 = [f for f in [*事們, *算.限] if f[0] == '率' and 算.同箱(要[4], f[3] if ['性質', '上限'] in f else 算.底(f), f)]
        裝了 = any((看.角色(f).split('·')[0] in ('在等', '要裝', '全裝') for f in 事們 if f[0] == '裝載')) or any((f[0] in ('移轉', '取分') and 算.同箱(要[4], f[4]) for f in 事們)) or bool(算.箱裡一共(要[4]))
        有幾包 = any((f[0] in ('量', '移轉', '裝載') and 算.同箱(要[4], f[5] if f[0] == '移轉' else f[4]) for f in 事們 if 'x' not in 攤(f) and (not (原 == '移轉' and f[0] == '量' and (not str(f[5])[:1].isdigit())))))
        return 滿 if len(箱的) == 1 and 裝了 and (not 有幾包) else ''

    @staticmethod
    def _載的(要, 看) -> list:
        字 = lambda x: 詞形.幹(str(x).replace('·', ' ').lower().split()[-1]) or str(x).lower().split()[-1]
        if 要[0] == '裝載' and '合計' in 看.問法 and (看.角色(要) == '載著') and (要[3] in 看.提過) and 看.提過[要[3]].多:
            載 = [g for g in 看.帳.事實 if g[0] == '裝載' and 'x' not in g and (看.角色(g) == '載著') and (字(看.叫(g[4])) == 字(看.叫(要[4])))]
            車們 = [看.叫(g[3]).split() for g in 載]
            return 載 if len(載) > 1 and len({g[3] for g in 載}) == len(載) and all((len(c) == 2 and 字(c[0]) == 字(看.叫(要[3])) for c in 車們)) else []
        if 要[0] != '做量' or 看.原形(str(要[4]).split('·')[0]) != 'carry' or '合計' not in 看.問法:
            return []
        別的 = [g for g in 看.帳.事實 if g[0] == '做量' and 'x' not in g and (看.原形(str(g[4]).split('·')[0]) == 'carry')]
        載 = [g for g in 看.帳.事實 if g[0] == '裝載' and 看.角色(g) == '載著' and (字(看.叫(g[4])) == 字(要[5]))]
        return 載 if len({g[3] for g in 載}) > 1 and (not 別的) else []

    @staticmethod
    def 說了誰佔(要, 事們, 看) -> bool:
        if any((f[0] == '裝載' and 看.角色(f).split('·')[0] in ('佔了', '空的', '坐著', '坐下', '起來', '沒坐') for f in 事們)):
            return True
        處 = {f[3] for f in 事們 if f[0] == '量' and f[4] == 要[4]}
        別的 = [f for f in 事們 if not (f[0] == '量' and f[4] == 要[4])]
        坐的 = 看.叫(要[4]).lower().split()[-1] in _字['人坐的']
        return bool(處) and (not 別的 or (坐的 and all((f[0] in ('量', '移轉') and any((o in 看.提過 and 看.提過[o].類 == '人' and (p in 處) for p, o in 拿(f[0]).帳格(f[3:]))) for f in 別的))))

    def 變成(self, f, 看):
        if (份 := self._說成份(f, 看)):
            return [份]
        if 看.源們[f[1]][4] in ('在等', '全裝') and (包 := self._裝好幾包(f, 看)):
            好 = [f[0], f'{f[1]}好', *f[2:]]
            看.抄來源(f, 好, f'{看.源們[f[1]][4]}·裝好')
            return [好, 包]
        if 看.問 or 看.源們[f[1]][4] not in ('幾成滿', '也許滿', '幾成佔', '幾成空', '載著'):
            return [f]
        if str(f[5])[:1].isdigit() and 看.源們[f[1]][4].startswith('幾成') and (F(f[5]) > 1):
            raise 分不清(f'最多只能裝滿，題目說裝了 {f[5]}')
        事實 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        if 看.角色(f) == '幾成滿' and (問的 := [g for g in 事實 if g[0] == '移轉' and 'x' in 攤(g)]) and (len([g for g in 事實 if g[0] == '移轉']) == 1) and _差幾成(問的[0], [g for g in 事實 if g not in 問的 and 'x' not in 攤(g)], 看):
            return [f]
        if 看.源們[f[1]][4] == '載著':
            import 事實_移轉
            要 = 事實_移轉.問的(看)
            問車上 = 要 and 要[0] in ('量', '加總', '比較') and (f[4] in 攤(看.換(要, 看.帳.填))) and (not (要[0] == '量' and (not {f[3], '外', '那裡'} & {*str(看.換(要, 看.帳.填)[3]).split('+')}) and (not str(要[3]).startswith('空'))))
            if not 問車上 and (not any((g[0] == '量' and g[3] == f[3] and (看.叫(g[4]).lower().split()[-1] in _字['位子']) for g in 事實))):
                return [f]
            g = ['量', f'{f[1]}載', *f[2:6]]
            看.抄來源(f, g, '持有')
            return [g]
        import 事實_量
        if 看.源們[f[1]][4] == '也許滿' and (每 := 事實_量.一盒一盒說的(f, 看)):
            return 拿('率').變成(每, 看)
        if 看.源們[f[1]][4] == '也許滿':
            一起說 = any((g[0] == '裝載' and g[3] == f[3] and (g[4] != f[4]) and (g[1].split('.')[0] == f[1].split('.')[0]) and ('x' not in 攤(g)) for g in 事實))
            if (_說了現在有(f, 事實) or 一起說) and str(f[5])[:1].isdigit() and (not any((g[0] == '量' and g[3:5] == f[3:5] and ('x' not in 攤(g)) for g in 事實))):
                出 = [['量', f'{f[1]}現', *f[2:6]]]
                看.抄來源(f, 出[0], '持有')
                return 出
            if any((g[0] == '量' and g[3] == f[3] and ('x' not in 攤(g)) or (g[0] == '移轉' and g[4] == f[3] and ('x' not in 攤(g)) and (not (self._本來就有(g, 看) or self._裝不下(f, g)) or self._會滿出來(f, 看, 事實))) or (g[0] == '裝載' and ('x' in 攤(g) or (g[3] == f[3] and g[1] != f[1] and (not (看.角色(g) == '也許滿' and g[4] != f[4]))))) or (g[0] == '混' and 看.源們[g[1]][4].startswith('加')) for g in 事實)):
                return []
            出 = [['量', f'{f[1]}滿', f[2], *f[3:6]]]
            for g in 出:
                看.抄來源(f, g, '當作滿的')
            return 出
        中 = [g for g in 事實 if g[0] == '率' and ['性質', '上限'] in g and (g[3] == f[3]) and ('x' not in g)]
        位 = [g for g in 事實 if g[0] == '量' and g[3] == f[3] and (看.叫(g[4]).lower().split()[-1] in _字['位子'])]
        空 = 看.源們[f[1]][4] == '幾成空'
        if 看.源們[f[1]][4] in ('幾成佔', '幾成空'):
            中, 位 = ([], [g for g in 事實 if g[0] == '量' and 'x' not in 攤(g) and (f[3] in ('外', g[3])) and (看.叫(g[4]).lower().split()[-1] == 看.叫(f[4]).lower().split()[-1])])
            if len(位) != 1:
                raise 分不清('不知道是哪裡的位子' if 位 else '沒說一共有幾個位子')
            f = [*f[:3], 位[0][3], *f[4:]]
        if not 中 and (not 位) and any((g[0] == '尺寸' and g[3] == f[3] and ('x' not in g) for g in 事實)):
            g = ['尺寸', f'{f[1]}滿', f[2], f[3], '幾分滿', '沒寫', f[5]]
            看.抄來源(f, g, '尺寸')
            return [g]
        if len(中) + len(位) != 1:
            return [f]
        全, k = (str(中[0][6] if 中 else 位[0][5]), 'k97' + ''.join((c for c in f[1] if c.isdigit())))
        出 = [['比較', f'{f[1]}成', f[2], k, 全, '滿份', '倍', f[5]]]
        看.提過.setdefault('滿份', next(iter(看.提過.values()))._replace(號='滿份', 類='物品', 字='滿/份', 位=0))
        if 位:
            出.append(['裝載', f'{f[1]}佔', f[2], f[3], 位[0][4], k])
        else:
            if [g for g in 事實 if g[0] == '移轉' and g[4] == f[3]]:
                try:
                    滿 = _會超過(F(f[5]) * F(全), F(全), f[3], int(f[2][1:]), 事實)
                except ValueError:
                    滿 = True
                if 滿:
                    raise 分不清('又倒進去一些，會不會滿出來分不清')
            單, 料 = (_單位(看, 中[0]), 看.叫(f[4]).lower() if f[4] != '外' else '')
            問 = [g for g in 事實 if g[0] in ('量', '裝載') and 'x' in 攤(g) and (g[4] in 看.提過) and (g[3] in (f[3], '外'))]
            物們 = {中[0][5]}
            for g in 問:
                尾 = next((字 for 格, _, 字 in 看.文們(g) if 格 == '物'), '').lower().partition(' of ')[2]
                if _單位(看, g) == 單 and (not 料 or 尾 in ('', 料)):
                    物們.add(g[4])
            出 += [['量', f'{f[1]}有{i}', f[2], f[3], o, k] for i, o in enumerate(sorted(物們))]
        for g in 出:
            看.抄來源(f, g, ('空的' if 空 else '佔了') if g[0] == '裝載' else '幾成滿的')
        return 出

    @staticmethod
    def _裝好幾包(f, 看):
        事實 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if 'x' not in 攤(g)]
        率們 = [g for g in 事實 if g[0] == '率' and ['性質', '上限'] not in g and (g[5] == f[4]) and (g[1].split('.')[0] == f[1].split('.')[0])]
        if 看.源們[f[1]][4] == '全裝':
            有 = [g[5] for g in 事實 if g[0] == '量' and g[3:5] == f[3:5]]
            動 = [g for g in 事實 if g[0] == '移轉' and g[5] == f[4]]
            if len(有) > 1 or (not 有 and (not 動)) or any((f[3] not in g[3:5] or not str(g[6]).isdigit() for g in 動)) or any((int(g[1][1:].split('.')[0]) >= int(f[1][1:].split('.')[0]) for g in 動)):
                return None
            f = [*f[:5], str(int(有[0] if 有 and str(有[0]).isdigit() else 0) + sum((int(g[6]) if g[4] == f[3] else -int(g[6]) for g in 動)))]
        if len(率們) != 1 or not (str(f[5]).isdigit() and str(率們[0][6]).isdigit()) or int(f[5]) % int(率們[0][6]):
            return None
        箱, 句 = (_容量.底(率們[0]), int(f[1][1:].split('.')[0]))
        if 箱 not in 看.提過 or any((g[0] == '量' and 看.同類(g[4], [箱]) for g in 事實)) or (not any((g[0] == '移轉' and g[5] in 看.提過 and 看.同類(g[5], [箱]) for g in 事實))):
            return None
        人們 = {x.號 for k, 們 in 看.帳.提到們 if k == 句 for x in 們 if x.類 == '人'}
        人們 = {f[3]} if f[3] in 看.提過 else 人們
        人們 = 人們 or {g[3] for g in 事實 if g[0] == '移轉' and g[5] in 看.提過 and 看.同類(g[5], [箱]) and any((k == 句 and x.號 == g[3] for k, 們 in 看.帳.提到們 for x in 們))}
        g = ['量', f'{f[1]}裝', f[2], next(iter(人們)) if len(人們) == 1 else '外', 箱, str(int(f[5]) // int(率們[0][6]))]
        看.抄來源(率們[0], g, '持有')
        return g

    @staticmethod
    def _說成份(f, 看):
        if f[1].endswith('佔'):
            return None
        況 = lambda g: 看.角色(g).split('·')[0]
        if 況(f) not in ('佔了', '空的'):
            return None
        表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        裝 = {況(g) for g in 表 if g[0] == '裝載'} | {況(f)}
        總 = [g for g in 表 if g[0] == '量' and g[4] == f[4] and ('x' not in 攤(g))]
        說過 = any((g[0] == '份' and str(g[5]).lower() in _情形 for g in 表))
        if len(總) != 1 or not 裝 <= {'佔了', '空的'} or (not 說過):
            return None
        g = ['份', *f[1:3], 總[0][3], f[4], 'empty' if 況(f) == '空的' else 'occupied', f[5]]
        看.抄來源(f, g, '佔一份')
        return g

    @staticmethod
    def _會滿出來(f, 看, 事實) -> bool:
        from 基本 import 查
        少, 進 = (F(0), F(0))
        for g in 事實:
            數 = g[6] if len(g) > 6 else ''
            if not re.fullmatch('\\d+(?:/\\d+)?', str(數)) or not (g[0] == '升降' and g[3] == f[3] or (g[0] == '移轉' and f[3] in g[3:5])):
                continue
            if g[0] == '移轉' and g[4] == f[3]:
                if {w.lower() for 格, _, w in 看.文們(g) if 格 == '依'} & {*查.用處的字('又一份')}:
                    return False
                進 += F(數)
            elif g[0] == '移轉' or g[5] == '降':
                少 += F(數)
        return 進 > 少 > 0

    @staticmethod
    def _裝不下(f, g) -> bool:
        return all((re.fullmatch('\\d+', str(n)) for n in (f[5], g[6]))) and int(g[6]) > int(f[5])

    @staticmethod
    def _本來就有(g, 看) -> bool:
        from 基本 import 查
        先少過 = any((int(h[2][1:]) < int(g[2][1:]) and (h[0] == '升降' and h[3] == g[4] and (h[5] == '降') or (h[0] == '移轉' and h[3] == g[4])) for h in (看.換(x, 看.帳.填) for x in 看.帳.事實)))
        from 概念 import 容量
        加上 = 容量.加在原來上(看.動詞(g))
        return 先少過 or 加上 or bool({w.lower() for 格, _, w in 看.文們(g) if 格 == '依'} & {*查.用處的字('又一份')})

    def 補(self, 空, f, 看):
        大家的 = bool(空['原字']) and 空['缺'] == '人' and (空['代號'] == f[3]) and (看.角色(f) == '全裝') and (not 空['原字'].isascii()) and (空['原字'].split('@')[0] in __import__('基本.中文.斷', fromlist=['表']).表['大家的都算'].split())
        if (not 空['原字'] or 大家的) and 空['代號'] in f[3:5] and (看.角色(f) == '全裝'):
            填, 句 = (看.帳.填, f[1].split('.')[0])
            格們 = {(填.get(p, p), 填.get(o, o)) for g in 看.帳.事實 if g[1].split('.')[0] != 句 and (not 拿(g[0]).不進帳) for p, o in 看.帳格(g)}
            他的 = {o for p, o in 格們 if p == 填.get(f[3], f[3])} if 空['代號'] == f[4] else {p for p, o in 格們 if o == 填.get(f[4], f[4]) and p != '外'}
            if 大家的:
                有的 = {填.get(g[3] if g[0] == '量' else g[4], g[3] if g[0] == '量' else g[4]) for g in 看.帳.事實 if g[0] in ('量', '移轉') and g[1].split('.')[0] != 句 and (填.get(g[4] if g[0] == '量' else g[5], g[4] if g[0] == '量' else g[5]) == 填.get(f[4], f[4]))} - {'外'}
                點名 = {w for 格, _, w in 看.文們(f) if 格 == '依'}
                有的 = {p for p in 有的 if not 點名 or (p in 看.提過 and 看.提過[p].字 in 點名)}
                return ('+'.join(sorted(有的)), '手上有的都合起來') if 有的 and len(有的) >= len(點名) else None
            if len(他的) == 1:
                return (他的.pop(), '他手上只有這一種' if 空['代號'] == f[4] else '只有這裡有那種東西')
        if 空['缺'] == '東西' and 空['代號'] == f[4] and (看.角色(f) == '全裝') and (空['原字'].split('@')[0].lower() in __import__('基本.查', fromlist=['用處的字']).用處的字('其餘')):
            群 = {看.帳.填.get(g[4], g[4]) for g in 看.帳.事實 if g[0] == '份' and g[1].split('.')[0] != f[1].split('.')[0]}
            if len(群) == 1:
                return (群.pop(), '說過其中幾個的那一群')
        if 空['缺'] == '人' and 空['代號'] == f[3] and (空['原字'].split('@')[0].lower() == 'it') and (not any((x.類 == '人' for x in 看.提過.values()))):
            填 = 看.帳.填
            家 = {填.get(p, p) for g in 看.帳.事實 if g[1].split('.')[0] != f[1].split('.')[0] and g[0] in ('量', '移轉') for p in [g[4] if g[0] == '移轉' and g[3] == '外' else g[3]]} - {'外'}
            if len(家) == 1 and next(iter(家)) in 看.提過:
                return (家.pop(), '前面有東西的只有它')
        if 空['缺'] == '東西' and 空['代號'] == f[4] and 看.角色(f).startswith('佔了·'):
            們 = {看.換(g, 看.帳.填)[4] for g in 看.帳.事實 if g[0] == '裝載' and g[1] != f[1] and (看.角色(g).split('·')[0] == '佔了') and (g[4] in 看.提過)}
            return (們.pop(), '前面說佔了幾個的那一種') if len(們) == 1 else (None, '後來又訂的是哪一種，沒說')
        if 空['缺'] == '人' and (not any((x.類 == '人' for x in 看.提過.values()))):
            return ('外', '前面沒有認得的人，不管是誰裝的')
        if 空['缺'] == '誰或什麼' and 空['代號'] == f[4] and (看.角色(f) == '全裝'):
            數過 = {o: g[1] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[1].split('.')[0] != f[1].split('.')[0] and str(g[5]).isdigit() for o in [g[4]] if o in 看.提過 and 看.提過[o].多}
            if len(數過) == 1 and 看.提過[next(iter(數過))].類 in ('人', '動物'):
                return {空['代號']: [(o, f'{號} 數過的那一群') for o, 號 in 數過.items()]}
        return None

    def 挑(self, 空, f, 候, 看):
        if 空['代號'] == f[4] and 看.角色(f) == '全裝':
            候 = [x for x in 候 if x[0] != 看.帳.填.get(f[3], f[3])] or 候
            數過 = {看.帳.填.get(o, o) for g in 看.帳.事實 if g[0] in ('量', '移轉') and g[1].split('.')[0] != f[1].split('.')[0] for _, o in 看.帳格(g)}
            return [x for x in 候 if x[0] in 數過] or 候
        if 空['缺'] != '人' or 'x' not in 攤(f):
            return 候
        裝的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == '裝載' and 看.源們[g[1]][4] == '全裝'}
        return [x for x in 候 if x[0] in 裝的] or 候

    def 換問句(self, 問句):
        return [x for x in [占位讀者.換總容(問句)] if x]

    def 可寫(self, 文們):
        return {值 for 值, 說 in (('0', 'empty'), ('1', 'full')) if any((字.lower() == 說 for _, _, 字 in 文們))}

    def 找(self, 要, 事們, 看):
        if 要[2] == 't0' and any((拿(f[0]).是事件 for f in 事們)):
            return _說('問的是一開始，還沒做')
        if _問裝滿(要, 事們, 看):
            return _裝滿是多少(要, 事們, 看)
        if (式 := _差幾成(要, 事們, 看)):
            return (式, '')
        if (載 := self._載的(要, 看)):
            return (' + '.join((str(g[5]) for g in 載)), '')
        算 = _容量(事們, 看)
        if 要[0] == '裝載' and 算.況(要)[0] in ('空的', '佔了'):
            算.只看訂的()
        if 要[0] == '移轉' and 問用上幾個(要[5], 看):
            return 算.要用幾個(['裝載', *要[1:3], '外', 要[5], 'x'])
        if (種 := self.分裝(要, 事們, 看)) == '裝剩':
            return 算.裝起來(要, 種)
        if (_問剩幾位(要, 看) or (要[0] == '裝載' and 算.況(要)[0] in ('空的', '佔了', '還能裝'))) and (因 := (算.只看那時候() or 算.人做了別的())):
            return _說(因)
        if _問剩幾位(要, 看):
            處們 = {f[3] for f in 事們 if f[0] == '量' and f[4] == 要[4]}
            return 算.空幾個([*要[:3], 要[3] if 要[3] in 處們 else '外', *要[4:]])
        if 種 or 要[0] in ('移轉', '量'):
            return 算.裝起來(['量', *要[1:3], '外', 要[5], 'x'] if 要[0] == '移轉' else 要, 種 or '剛好')
        況 = 算.況(要)[0]
        if 況 in ('裝滿', '剛好') and 看.同問 and all((f[0] == '裝載' and 看.角色(f) == '在等' for f in 看.同問)):
            算.裝 = [*算.裝, *看.同問]
        elif 況 not in ('要用', '總容量') and 看.同問:
            return _說('問的那句還說了別的')
        if 況 == '空的':
            return 算.空幾個(要)
        if 況 == '還能裝':
            return 算.還能裝(要)
        if 況 == '要用':
            return 算.要用幾個(要)
        if 況 in ('裝滿', '裝剩'):
            return 算.裝起來(要, 況)
        if 況 == '總容量':
            return 算.總容量(要)
        if 況 == '佔了':
            if (哪批 := 算.給誰(要)):
                算.裝 = [f for f in 算.裝 if 算.給誰(f) == 哪批]
                if not 算.裝:
                    return _說(題目沒說('沒說那一批佔了幾個'))
            有 = {p for (p, _), _ in 算.有幾個(要[4])}
            處 = 要[3] if 要[3] != '外' else next(iter(有)) if len(有) == 1 else None
            if not 處 and (not 有) and 算.裝 and all((f[3] == '外' and 算.況(f)[0] == '佔了' for f in 算.裝)):
                處 = '外'
            return 算.佔(處, len(有) == 1, 要[4]) if 處 else _說('不知道是哪裡的位子')
        同 = [f for f in 算.裝 if 算.況(f)[0] == 況 and 算.同類(要[4], f[4]) and (要[3] == '外' or f[3] in ('外', 要[3]))]
        各台 = 況 == '載著' and 要[3] != '外' and ('外' not in (處們 := [f[3] for f in 算.裝])) and (len({*處們}) == len(處們))
        return (str(同[0][5]), '') if len(同) == 1 and (len(算.裝) == 1 or 各台) else _說('說了不只一次' if 同 else '表上沒有這件事')

    def 沒算到(self, f, 要, 看):
        if 看.角色(f).split('·')[0] in ('坐下', '起來') and any(('x' in 攤(g) and _姿勢的(看.換(g, 看.帳.填), 看) for g in 看.帳.事實)):
            return f'有 {f[5]} 個人換了姿勢，站著、坐著的還有幾個不會算'
        if 要[0] == '量' and 看.角色(f).split('·')[0] in ('在等', '要裝', '全裝') and ({'率', '量'} <= {g[0] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if 'x' not in 攤(g) and (g[0] == '率' or str(g[5])[:1].isdigit()) and ((箱 := (g[4] if g[0] == '量' else g[3] if ['性質', '上限'] in g else _容量.底(g))) in 看.提過) and 看.同類(箱, [要[4]])}):
            return f'後來又裝了好幾 {看.叫(要[4])}，算不算在裡面，沒說'
        return self.在等的(f, 要, 看)

    @staticmethod
    def 在等的(f, 要, 看):
        if 看.角色(f).split('·')[0] != '在等' or 裝載.分裝(要, 看.帳.事實, 看) == '裝剩' or 要[0] not in ('量', '加總') or (not any((看.同類(o, [f[4]]) for _, o in 看.帳格(要)))):
            return None
        問句 = ' '.join((w for 格 in ('主', '處') for g, _, w in 看.文們(要) if g == 格)) if 要[1] in 看.源們 else ''
        return None if 問句 and '合計' not in 看.問法 else f'在等的 {f[5]} 個算不算在裡面，沒說'

    def 入簿(self, 號, t, 參, 簿):
        pass
