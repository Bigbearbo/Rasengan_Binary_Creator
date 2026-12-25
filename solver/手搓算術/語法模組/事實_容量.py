# -*- coding: utf-8 -*-
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 占位讀者
import 換成問的單位
import 詞形
from 事實種類 import 一種, 分不清, 拿, 攤, 登記
_字 = json.loads(Path(__file__).with_name('占位讀者.json').read_text(encoding='utf-8'))
_情形 = {*_字['佔了'], *_字['空的']}

def _是位子(o, 看) -> bool:
    return o in 看.提過 and 看.叫(o).lower().split()[-1] in _字['位子']

def _問剩幾位(f, 看) -> bool:
    return f[0] == '量' and _是位子(f[4], 看) and (看.源們[f[1]][4] == '剩下')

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

def _說(因):
    return (None, 因)

def _單位(看, f) -> str:
    字 = next((字 for 格, _, 字 in 看.文們(f) if 格 == '物'), '').lower().partition(' of ')[0]
    return 詞形.幹(字) or 字

def _幹(w: str) -> str:
    return 詞形.幹(w) or w

def _換算(要: str, 有: str) -> str:
    return str(n) if (n := 換成問的單位.倍(有, 要)) is not None else ''

class _容量:

    def __init__(self, 事們, 看):
        self.事們, self.看 = (事們, 看)
        self.裝 = [f for f in 事們 if f[0] == '裝載']
        self.限 = [f for f in 看.旁 if ['性質', '上限'] in f]

    def 同類(self, 要, 有):
        return 要 in self.看.提過 and 有 in self.看.提過 and bool(self.看.同類(要, [有]))

    def 況(self, f):
        return self.看.角色(f).split('·')

    def 說法(self, f):
        return self.看.角色(f)

    def 是主(self, o):
        return o in self.看.提過 and self.看.提過[o].類 in ('人', '組織')

    def 是人(self, o):
        return o in self.看.提過 and self.看.提過[o].類 == '人'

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
        分 = {}
        for f in 這:
            況, *多 = self.況(f)
            分.setdefault(況, []).append((f, '多' in 多))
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
            return (' '.join([str(底[0][0][5]), *(f'+ {f[5]}' for f, _ in 底[1:]), *動, *進出]), '')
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
        if 直:
            return (str(直[0][5]), '') if len(直) == 1 and len(self.裝) == 1 and (len(有) <= 1) else _說('空幾個說過了，後來又有變動')
        if len(有) != 1:
            return _說('不知道是哪裡的位子' if 有 else '沒說一共有幾個位子')
        佔, 因 = self.佔(有[0][0], len({p for (p, o), _ in self.有幾個(位) if not self.情形(o)}) == 1, 位)
        return (f'{有[0][1]} - ({佔})', '') if 佔 else _說(因)

    def 還能裝(self, 要):
        處, 物 = (要[3], 要[4])
        限 = self.上限(處, 物, _單位(self.看, 要))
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
        每 = self.每個裝(箱)
        if len(每) != 1:
            return _說(f'沒說 {self.看.叫(箱)} 最多裝幾個' if not 每 else '上限有兩種')
        if any((self.況(f)[-1] == '剛好' for f in self.限)):
            return _說('每個要剛好裝滿，要幾個才夠說不準')
        (幾, 物), = 每
        裝 = [f for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '要裝']
        總 = self.要裝的(要, 物, 箱)
        if len(總) != 1:
            return _說('要裝幾個分不清' if 總 else '沒說要裝幾個')
        手 = [g for (p, o), g in self.有幾個(箱)]
        if 多:
            return (f'上整 ({總[0]} - {手[0]} * {幾}) ÷ {幾}', '') if len(手) == 1 else _說('手上有幾個分不清')
        if 手 and (not 裝):
            return _說('已經有幾個了，問的是全部要幾個還是另外要幾個分不清')
        return (f'上整 {總[0]} ÷ {幾}', '')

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
        出 = [(f[6], f[5]) for f in self.限 if self.同箱(箱, f[3], f) or self.趟(箱, f)]
        出 += [(f[6], f[5]) for f in self.事們 if f[0] == '率' and ['性質', '上限'] not in f and self.同箱(箱, self.底(f), f)]
        出 += [(f[5], f[4]) for f in self.裝 if self.況(f)[0] == '載著' and self.同箱(箱, f[3], f)]
        return 出 + [(f[5], f[4]) for f in self.事們 if f[0] == '量' and self.同箱(箱, f[3], f)]

    def 總容量(self, 要):
        _, *說 = self.況(要)
        問幾 = next((f[5] for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '問幾個箱'), '2' if '兩個' in 說 else None)
        行 = [(f[3], f[5], f[6], f) for f in self.限] + [(self.底(f), f[5], f[6], f) for f in self.事們 if f[0] == '率' and ['性質', '上限'] not in f]
        行 += [(f[3], f[4], f[5], f) for f in self.裝 if self.況(f)[0] == '載著']
        行 = [x for x in 行 if x[0] in self.看.提過 and x[1] in self.看.提過 and (self.看.提過[x[1]].類 != '錢' or (要[4] in self.看.提過 and self.看.提過[要[4]].類 == '錢'))]
        if '誰' in 說:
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

    def 要裝的(self, 要, 物, 箱) -> list:
        if (裝 := [f for f in self.看.同問 if f[0] == '裝載' and self.況(f)[0] == '要裝']):
            if not self.同類(物, 裝[0][4]) and self.看.叫(物).lower() != _單位(self.看, 裝[0]) and (not (self.是人(物) and self.是人(裝[0][4]))):
                return []
            裝 = [f for f in 裝 if '全部' not in self.況(f)]
        if 裝:
            有 = [f[5] for f in self.事們 if f[0] == '量' and f[3] != '外' and self.同類(物, f[4]) and (not self.同箱(箱, f[3]))]
            return [str(裝[0][5]), *(str(n) for n in 有 if str(n) != str(裝[0][5]))]
        誰 = 要[3] if self.是主(要[3]) else None
        if (全 := [f for f in self.裝 if self.況(f)[0] == '全裝' and self.同類(物, f[4]) and self.是主(f[3])]):
            if len(全) > 1 or (誰 and 誰 != 全[0][3]):
                return []
            們 = [f'{p}.{o}@{全[0][2]}' for (p, o), _ in self.有幾個(物) if p == 全[0][3]]
            return [f"({' + '.join(們)})" if len(們) > 1 else 們[0]] if 們 else []
        等 = [str(f[5]) for f in self.裝 if self.況(f)[0] in ('在等', '坐著') and self.同類(物, f[4])]
        有 = [(p, g) for (p, o), g in self.有幾個(物) if not self.同箱(箱, p)]
        if 誰 and any((self.是主(p) for p, _ in 有)):
            有 = [x for x in 有 if x[0] == 誰]
        return 等 + [g for _, g in 有]

    def 裝起來(self, 要, 況):
        if 況 == '裝滿':
            每 = self.每個裝(要[4])
        else:
            每 = [(f[6], f[5]) for f in [*self.事們, *self.限] if f[0] == '率' and self.同類(要[4], f[5])]
        if len(每) != 1:
            return _說('沒說一個裝幾個' if not 每 else '一個裝幾個有兩種說法')
        (幾, 物), = 每
        箱 = 要[4] if 況 == '裝滿' else next((f[3] if f[3] in self.看.提過 and ['性質', '上限'] in f else self.底(f) for f in [*self.事們, *self.限] if f[0] == '率'))
        if [f for f in self.事們 if f[0] == '量' and self.同箱(箱, f[4])]:
            return _說('容器有幾個說過了，不一定都裝得完')
        總 = self.要裝的(要, 物, 箱)
        if len(總) != 1:
            return _說('要裝幾個分不清' if 總 else '沒說要裝幾個')
        if 況 == '裝滿':
            return (f'下整 {總[0]} ÷ {幾}', '')
        self.事們.append(['整除', f'{要[1]}整', f't{self.看.現}', 總[0], str(幾), 'k9801', 'k9802', 'k9803', None])
        return (f'{總[0]} - {幾} * k9801', '')

    def 趟(self, 箱, f):
        return self.看.叫(箱).lower().split()[-1] in ('trip', 'load', 'ride') and (f[4] == 箱 or f[4] == '外')

def 當作有(g, 看) -> list:
    return [(g[3], g[4])] if g[0] == '裝載' and 看.角色(g) in ('也許滿', '載著') else []

@登記
class 裝載(一種):
    名, 看同問, 重播欄 = ('裝載', True, ('處', '物', '值'))
    分單複 = False

    def 接手(self, 要, 事們, 看):
        return _問剩幾位(要, 看) and self.說了誰佔(要, 事們, 看)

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
        if 看.問 or 看.源們[f[1]][4] not in ('幾成滿', '也許滿', '幾成佔', '幾成空', '載著'):
            return [f]
        if str(f[5])[:1].isdigit() and 看.源們[f[1]][4].startswith('幾成') and (F(f[5]) > 1):
            raise 分不清(f'最多只能裝滿，題目說裝了 {f[5]}')
        事實 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        if 看.源們[f[1]][4] == '載著':
            if not any((g[0] == '量' and g[3] == f[3] and (看.叫(g[4]).lower().split()[-1] in _字['位子']) for g in 事實)):
                return [f]
            g = ['量', f'{f[1]}載', *f[2:6]]
            看.抄來源(f, g, '持有')
            return [g]
        import 事實_量
        if 看.源們[f[1]][4] == '也許滿' and (每 := 事實_量.一盒一盒說的(f, 看)):
            return 拿('率').變成(每, 看)
        if 看.源們[f[1]][4] == '也許滿':
            if any((g[0] == '量' and g[3] == f[3] and ('x' not in 攤(g)) or (g[0] == '移轉' and g[4] == f[3] and ('x' not in 攤(g)) and (not self._本來就有(g, 看) or self._會滿出來(f, 看, 事實))) or (g[0] == '裝載' and ('x' in 攤(g) or (g[3] == f[3] and g[1] != f[1] and (not (看.角色(g) == '也許滿' and g[4] != f[4]))))) or (g[0] == '混' and 看.源們[g[1]][4].startswith('加')) for g in 事實)):
                return []
            出 = [['量', f'{f[1]}滿', f[2], *f[3:6]], *(self._喝這裡的(f, 看, 事實, _單位(看, f), {f[4]}) if '剩下' in 看.問法 else [])]
            for g in 出:
                看.抄來源(f, g, '當作滿的')
            return 出
        中 = [g for g in 事實 if g[0] == '率' and ['性質', '上限'] in g and (g[3] == f[3])]
        位 = [g for g in 事實 if g[0] == '量' and g[3] == f[3] and (看.叫(g[4]).lower().split()[-1] in _字['位子'])]
        空 = 看.源們[f[1]][4] == '幾成空'
        if 看.源們[f[1]][4] in ('幾成佔', '幾成空'):
            中, 位 = ([], [g for g in 事實 if g[0] == '量' and 'x' not in 攤(g) and (f[3] in ('外', g[3])) and (看.叫(g[4]).lower().split()[-1] == 看.叫(f[4]).lower().split()[-1])])
            if len(位) != 1:
                raise 分不清('不知道是哪裡的位子' if 位 else '沒說一共有幾個位子')
            f = [*f[:3], 位[0][3], *f[4:]]
        if not 中 and (not 位) and any((g[0] == '尺寸' and g[3] == f[3] for g in 事實)):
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
                    滿 = F(f[5]) * F(全) + sum((F(g[6]) for g in 事實 if g[0] == '移轉' and g[4] == f[3])) > F(全)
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
            出 += self._喝這裡的(f, 看, 事實, 單, 物們)
        for g in 出:
            看.抄來源(f, g, ('空的' if 空 else '佔了') if g[0] == '裝載' else '幾成滿的')
        return 出

    @staticmethod
    def _說成份(f, 看):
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
    def _喝這裡的(f, 看, 事實, 單, 物們) -> list:
        質 = lambda o: 看.叫(o).lower().partition(' of ')[2]
        名 = lambda o: 詞形.幹(看.叫(o).lower()) or 看.叫(o).lower()

        def 同一種(o):
            return any((質(o) == 質(x) or not 質(o) if 質(x) else 名(o) == 名(x) for x in 物們))
        喝 = [g for g in 事實 if g[0] == '移轉' and g[4] == '外' and ('x' not in 攤(g)) and 同一種(g[5]) and (g[3] in 看.提過) and (看.提過[g[3]].類 == '人') and (_單位(看, g) == 單 or _換算(單, _單位(看, g))) and (not any((h[0] in ('量', '移轉') and g[3] in (h[3], h[4]) and (h[1] != g[1]) for h in 事實)))]
        if len([g for g in 事實 if g[0] == '率' and ['性質', '上限'] in g]) != 1:
            return []
        return [['移轉', f'{f[1]}喝{i}{j}', g[2], f[3], '外', o, g[6] if _單位(看, g) == 單 else str(F(g[6]) * F(_換算(單, _單位(看, g))))] for j, g in enumerate(喝) for i, o in enumerate(sorted(物們))]

    @staticmethod
    def _本來就有(g, 看) -> bool:
        from 基本 import 查
        先少過 = any((int(h[2][1:]) < int(g[2][1:]) and (h[0] == '升降' and h[3] == g[4] and (h[5] == '降') or (h[0] == '移轉' and h[3] == g[4])) for h in (看.換(x, 看.帳.填) for x in 看.帳.事實)))
        return 先少過 or bool({w.lower() for 格, _, w in 看.文們(g) if 格 == '依'} & {*查.用處的字('又一份')})

    def 補(self, 空, f, 看):
        if 空['缺'] == '人' and (not any((x.類 == '人' for x in 看.提過.values()))):
            return ('外', '前面沒有認得的人，不管是誰裝的')
        return None

    def 挑(self, 空, f, 候, 看):
        if 空['缺'] != '人' or 'x' not in 攤(f):
            return 候
        裝的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == '裝載' and 看.源們[g[1]][4] == '全裝'}
        return [x for x in 候 if x[0] in 裝的] or 候

    def 換問句(self, 問句):
        return [x for x in [占位讀者.換總容(問句)] if x]

    def 可寫(self, 文們):
        return {'0'} if any((字.lower() == 'empty' for _, _, 字 in 文們)) else set()

    def 找(self, 要, 事們, 看):
        if 要[2] == 't0' and any((拿(f[0]).是事件 for f in 事們)):
            return _說('問的是一開始，還沒做')
        算 = _容量(事們, 看)
        if _問剩幾位(要, 看):
            處們 = {f[3] for f in 事們 if f[0] == '量' and f[4] == 要[4]}
            return 算.空幾個([*要[:3], 要[3] if 要[3] in 處們 else '外', *要[4:]])
        況 = 算.況(要)[0]
        if 況 not in ('要用', '總容量') and 看.同問:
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
            有 = {p for (p, _), _ in 算.有幾個(要[4])}
            處 = 要[3] if 要[3] != '外' else next(iter(有)) if len(有) == 1 else None
            return 算.佔(處, len(有) == 1, 要[4]) if 處 else _說('不知道是哪裡的位子')
        同 = [f for f in 算.裝 if 算.況(f)[0] == 況 and 算.同類(要[4], f[4]) and (要[3] == '外' or f[3] in ('外', 要[3]))]
        return (str(同[0][5]), '') if len(同) == 1 and len(算.裝) == 1 else _說('說了不只一次' if 同 else '表上沒有這件事')

    def 沒算到(self, f, 要, 看):
        if 看.角色(f).split('·')[0] in ('坐下', '起來') and any(('x' in 攤(g) and _姿勢的(看.換(g, 看.帳.填), 看) for g in 看.帳.事實)):
            return f'有 {f[5]} 個人換了姿勢，站著、坐著的還有幾個不會算'
        return self.在等的(f, 要, 看)

    @staticmethod
    def 在等的(f, 要, 看):
        if 看.角色(f).split('·')[0] != '在等' or 要[0] not in ('量', '加總') or (not any((看.同類(o, [f[4]]) for _, o in 看.帳格(要)))):
            return None
        問句 = ' '.join((w for 格 in ('主', '處') for g, _, w in 看.文們(要) if g == 格)) if 要[1] in 看.源們 else ''
        return None if 問句 and '合計' not in 看.問法 else f'在等的 {f[5]} 個算不算在裡面，沒說'

    def 入簿(self, 號, t, 參, 簿):
        pass
