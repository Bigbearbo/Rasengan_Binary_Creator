# -*- coding: utf-8 -*-
from fractions import Fraction
import 事實_容量
import 事實_結果
from 事實種類 import 一種, 分不清, 性質, 拿, 登記, 題目沒說
from 讀者寫行 import 字表
_有 = '有'

def _型別(字: str) -> tuple:
    import 文法部件
    return 文法部件.型別(字.lower().split()[-1])

def _說的動作(名: str) -> set:
    import 詞形
    from 詞網帳 import wn
    單 = 詞形.單(名.lower().split()[-1])
    return {x for x in {單, *(r.name().lower() for s in wn.synsets(單, 'n') for l in s.lemmas() if l.name().lower() == 單 for r in l.derivationally_related_forms() if r.synset().pos() == 'v')} if 詞形.動詞原形(x) == x}

def _第幾句(f) -> int:
    return int(f[1][1:].split('.')[0])
from 詞形 import 單 as _單數

def _湊齊(做: str) -> bool:
    import 移轉字
    return 做 in 字表()['湊齊的動作'] or 移轉字.動詞表().get(做, ('', ''))[1] == '得'

def 還沒讀的(要, 事們, 看):
    沒讀 = 要[0] == '份' and str(要[5]).strip('"').lower() in 字表()['還沒讀的字'] and (要[6] == 'x')
    if not (沒讀 or (要[0] == '量' and 要[5] == 'x' and (看.角色(要).split('·')[0] == '剩下' or '剩下' in 看.問法))) or not 看.提過.get(要[4]):
        return None
    書 = [f for f in 事們 if f[0] == '量' and f[1] != 要[1] and (f[3] in 看.提過) and ('讀物' in _型別(看.叫(f[3])) or 看.叫(f[4]).lower() in 字表()['書裡面的']) and 看.同類(要[4], [f[4]])]
    讀 = lambda 動: 看.原形(str(動).strip('"')) == 'read'
    們 = [f for f in 事們 if f[0] == '做量' and 讀(f[4]) or (f[0] == '份' and 讀(f[5]) and ('x' not in map(str, f)))]
    if len(書) != 1 or len({f[3] for f in 們}) != 1 or (要[3] in {f[3] for f in 們} and any((f[0] == '量' and f[3] == 要[3] for f in 事們 if f[1] != 要[1]))):
        return None
    from 事實_做量 import 做幾分之幾
    新 = {f[1]: g for f in 們 if f[0] == '份' for g in 做幾分之幾(['做量', *f[1:4], 'read', 看.叫(f[4]), f[6]], 看) or ()}
    if any((f[0] == '份' and f[1] not in 新 for f in 們)):
        return None
    問 = ['目標', 要[1], 要[2], 們[0][3], 書[0][4], 'x', 'read']
    看.抄來源(要, 問, '還差')
    return ([新.get(f[1], f) for f in 事們], 問)

def _能動的(事們, 要, 看) -> list:
    事們 = [f.copy() if f[0] == '量' else f for f in 事們]
    出 = []
    for f in 事們:
        角 = 看.角色(f) if f[0] == '目標' else ''
        if 角 == '要·夠做' and 要[0] not in ('目標', '份', '比較') and (f[4] not in 要[3:6]):
            出.append(['量', f[1], f[2], f[3], f[4], f[5]])
        elif 角 == '要·夠做' and 要[0] == '目標' and (要[5] == 'x') and 看.同類(要[4], [f[4]]):
            出.append([*f[:6], 要[6]])
        elif 角 == '要·留著' and len((有 := [g for g in 事們 if g[0] == '量' and g[3] == f[3] and 看.同類(g[4], [f[4]]) and str(g[5]).replace('.', '', 1).isdigit()])) == 1 and (要[0] in ('做量', '做流') or (要[0] == '移轉' and f[3] in 要[3:5]) or 看.角色(要) == '還能花'):
            有[0][5] = f'({有[0][5]} - {f[5]})' if 要[0] != '做量' else str(Fraction(有[0][5]) - Fraction(f[5]))
        elif 角 == '要' and 要[0] == '移轉' and (要[3] == '外') and _一定要付(f, 看) and (len((有 := [g for g in 事們 if g[0] == '量' and g[3] == f[3] and (g[4] == f[4]) and (看.角色(g) == '最多花')])) == 1):
            有[0][5] = f'({有[0][5]} - {f[5]})'
        else:
            出.append(f)
    return 出

def _一定要付(f, 看) -> bool:
    from 基本.查 import 動作類
    return any((格 == '依' and w.isalpha() and (動作類(看.原形(w)) == '交出去') for 格, _, w in 看.文們(f)))

def _比打算的差多少(誰: str, 物: str, 看) -> str:
    表 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    比 = [(g, 質) for g in 表 if g[0] == '比較' and g[3] == g[4] == 誰 and (g[6] == '差') and (質 := 性質(g)).get('底事') and (看.原形(質['底事']) == 'plan')]
    if len(比) != 1 or not 看.同類(物, [比[0][0][5]]):
        return ''
    動 = 看.原形(比[0][1].get('事', ''))
    做 = [g[6] for g in 表 if g[0] in ('移轉', '做量') and 誰 in g[3:5] and (看.動詞(g) == 動) and str(g[6]).isdigit()]
    return f'{做[0]} - ({比[0][0][7]})' if len(做) == 1 else ''

@登記
class 目標(一種):
    有人在做 = True
    也問 = ('做量',)
    名, 重播欄, 看同問 = ('目標', ('誰', '物', '值', '做什麼'), True)

    def 可寫(self, 文們):
        return {_有, '1', *(字.replace(' ', '·') for 格, _, 字 in 文們 if 格 == '依')}
    只說要的 = True
    算成負的 = '要做的早就做完了，還剩幾個說不出來'

    def 旁邊的人(self, 參, 代):
        return [] if 代 in 參 else None

    def 挑(self, 空, f, 候, 看):
        if 空['缺'] != '人' or f[5] != 'x':
            return 候
        要的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == self.名 and g[5] != 'x'}
        return [x for x in 候 if x[0] in 要的] or 候

    def 補(self, 空, f, 看):
        要的 = {看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == self.名 and g[5] != 'x' and (看.原形(str(g[6])) == 看.原形(str(f[6])))}
        if f[5] == 'x' and (not 空['原字']) and (空['代號'] == f[3]) and (len(要的) == 1) and (要的 <= {*看.提過}):
            return (要的.pop(), '說過要做這件事的那個')
        if f[5] == 'x' and 空['代號'] == f[3] and (空['原字'].split('@')[0].lower() == 'it') and (not any((g[0] == self.名 and g[5] != 'x' for g in 看.帳.事實))):
            份主 = list(dict.fromkeys((看.換(g, 看.帳.填)[3] for g in 看.帳.事實 if g[0] == '份' and 'x' not in map(str, g) and (g[4] in {看.換(h, 看.帳.填)[3] for h in 看.帳.事實 if h[0] == '尺寸' and h[4] == '長'}))))
            if len(份主) == 1 and 份主[0] in 看.提過:
                return (份主[0], '走這條路的那個人')
        if f[5] == 'x' and (not 空['原字']) and (空['代號'] == f[4]) and (空['缺'] == '東西'):
            from 事實_做量 import 單位長時
            長們 = list(dict.fromkeys((看.換(g, 看.帳.填)[4] for g in 看.帳.事實 if g[0] == self.名 and g[5] != 'x' and (看.原形(str(g[6])) == 看.原形(str(f[6]))) and (單位長時(看.叫(看.換(g, 看.帳.填)[4]))[0] == '長'))))
            if not 長們:
                長們 = list(dict.fromkeys((str(看.換(g, 看.帳.填)[5]) for g in 看.帳.事實 if g[0] == '尺寸' and g[4] == '長' and (單位長時(str(看.換(g, 看.帳.填)[5]))[0] == '長'))))
            if len(長們) == 1:
                return (長們[0], '前面目標的單位')
        return super().補(空, f, 看)

    def 用得到同問(self, 要, 同問, 看):
        if self._問剩下(要, [看.換(g, 看.帳.填) for g in 看.帳.事實], 看):
            return True
        if 要[0] == self.名 and 看.提過.get(要[4]) and (看.提過[要[4]].類 == '錢') and all((看.角色(f) == '過了' for f in 同問 if f[0] == '做量')):
            return True
        return 要[0] == '份' and any((isinstance(x, list) and x[:2] == ['性質', '非'] for x in 要)) and any((g[0] == self.名 and 看.原形(str(g[6])) == 看.原形(str(要[5]).strip('"')) for g in 看.帳.事實))

    def _問做完要多久(self, 要, 事們, 看):
        from 事實_做量 import _單位, 是整件工作
        們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x']
        整件 = 要[3] in 看.提過 and 是整件工作(看.叫(要[3]))
        if 要[0] != '做量' or 要[6] != 'x' or 看.同問 or (_單位(要[5])[0] != '時') or (len(們) != 1) or (要[3] != 們[0][3] and (not 整件)) or (看.原形(str(要[4])) not in {'take', 'need', 'spend', 看.原形(str(們[0][6]))}):
            return None
        率 = self._照快慢(們[0][3], 們[0][6], 事們, 看)
        別 = [f for f in 事們 if f[0] in ('做量', '做率', '取分', '移轉') and f is not 率 and ('x' not in f) and (not f[1].endswith('.流')) and (not (整件 and f[0] == '做量' and (f[3] == 們[0][3]) and (看.角色(f).split('·')[0] == '停')))]
        if not 率 or 別 or _單數(str(率[5])) != _單數(看.叫(們[0][4]).split()[-1]):
            return None
        全 = ['做量', f'{們[0][1]}全', 們[0][2], 們[0][3], 率[4], 率[5], 們[0][5]]
        看.抄來源(們[0], 全, '做')
        return 全

    def _問剩下(self, 要, 事們, 看):
        if 要[0] == '量值' and '剩下' in 看.問法:
            們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (f[6] != _有) and (f[4] in 看.提過) and (_單數(看.叫(f[4])) == _單數(str(要[6]).strip('"')))]
            return 們[0] if len(們) == 1 and (not any((f[0] == '量值' and f[1] != 要[1] for f in 事們))) else None
        if 要[0] != '量' or (看.角色(要) != '剩下' and (not ('剩下' in 看.問法 and 看.提過.get(要[4]) and (看.提過[要[4]].類 == '單位')))):
            return None
        們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (f[6] != _有) and 看.同類(要[4], [f[4]])]
        有 = [f for f in 事們 if f[0] in ('量', '裝載') and f[1] != 要[1] and 看.同類(f[4], [要[4]])]
        return 們[0] if len(們) == 1 and (not 有) else None

    def 整理(self, 事們, 要, 看):
        事們 = _能動的(事們, 要, 看)
        if (缺 := [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (看.角色(f) == '還差')]):
            return self._補上就買得起(缺, 事們, 要, 看)
        if 要[0] == '份' and any((isinstance(x, list) and x[:2] == ['性質', '非'] for x in 要)):
            做 = 看.原形(str(要[5]).strip('"'))
            們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (看.原形(str(f[6])) == 做) and (要[3] in (f[3], '那裡') or 要[3] not in 看.提過) and 看.同類(要[4], [f[4]])]
            if len(們) == 1 and (not any((f[0] == '量' and f[4] == 要[4] for f in 事們))):
                return (事們, [self.名, 要[1], 要[2], 們[0][3], 們[0][4], 要[6], 們[0][6]])
        if 要[0] == '比較' and 要[3] == 要[4] and (要[6:8] == ['差', 'x']) and any((f[0] == self.名 and f[3] == 要[3] and (f[6] == _有) for f in 事們)):
            多 = [self.名, *要[1:4], 要[5], 'x', _有]
            看.抄來源(要, 多, '超過')
            return (事們, 多)
        if (全 := self._問做完要多久(要, 事們, 看)):
            return ([*(f for f in 事們 if f[0] != self.名), 全], 要)
        if (剩 := self._問剩下(要, 事們, 看)):
            return (事們, [self.名, 要[1], 要[2], 剩[3], 剩[4], 'x', 剩[6]])
        if 要[0] == '尺寸' and 要[4] == '長' and (要[6] == 'x') and (not any((f[0] == '尺寸' and f[3] == 要[3] and (f[1] != 要[1]) for f in 事們))):
            from 事實_做量 import 單位長時, 是一趟
            from 基本.查 import 字的用處
            if 是一趟((路 := 看.叫(要[3]).lower().split()[-1])) or '走的路' in 字的用處(路):
                目們 = [f for f in 事們 if f[0] == self.名 and f[5] != 'x' and (單位長時(看.叫(f[4]))[0] == '長')]
                if len(目們) == 1:
                    長 = ['尺寸', f'{目們[0][1]}長', 目們[0][2], 要[3], '長', 看.叫(目們[0][4]), 目們[0][5]]
                    看.抄來源(目們[0], 長, '尺寸')
                    return ([*事們, 長], 要)
        return (事們, 事實_容量.要買幾包(事們, 要, 看))

    def _補上就買得起(self, 缺: list, 事們, 要, 看):
        if 要[0] == '量' and any((f[0] == '量' and f[3:5] == 要[3:5] and (f[1] != 要[1]) for f in 事們)):
            return (事們, 要)
        買 = [f for f in 事們 if f[0] == self.名 and 看.角色(f) == '要買']
        if len(缺) != 1 or len(買) != 1 or 買[0][3] != 缺[0][3] or (str(買[0][5]) != '1') or (要[0] != '率') or (要[3] != 'x' and 要[6] != 'x') or (not 看.同類(要[4], [買[0][4]])):
            raise 分不清('還差多少說了，這樣問還不會算')
        問 = [self.名, 要[1], 要[2], *缺[0][3:5], 'x', _有]
        看.抄來源(要, 問, '買得起')
        return (事們, 問)

    def 變成(self, f, 看):
        return [f]

    def 沒算到(self, f, 要, 看):
        if not any((g[0] == self.名 and g[1] == f[1] for g in 看.事們)):
            return None
        if 看.角色(f) == '要·留著' and 要[0] == '量' and (看.角色(要) != '還能花'):
            return None
        if f[1] in getattr(看, '整件用了', ()):
            return None
        說的 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
        if any((g[0] == self.名 and g[5] != 'x' and (看.角色(g) == '還差') for g in 說的)):
            return None
        if self._問做完要多久(要, 說的, 看) or 事實_結果.項們(要, 看):
            return None
        if 要[0] == '做量' and 要[3] == f[3] and (看.原形(str(要[4])) == 看.原形(str(f[6]))) and any((g[0] == '做量' and g[3] == f[3] and str(g[6]).isdigit() for g in 看.同問)):
            return None
        from 事實_做量 import 單位長時 as _哪種
        if 要[0] == '移轉' and str(要[6]) == 'x' and any(('+' in str(x) and str(f[3]) in str(x).split('+') for x in 要[3:5])) and (not any((g[0] == '移轉' and g[1] != 要[1] and (str(f[3]) in {p for x in g[3:5] for p in str(x).split('+')}) for g in 說的))):
            raise 分不清(題目沒說(f'{看.叫(f[3])} 只說想要，做了沒有、做幾個沒說'))
        同物 = lambda 甲: _哪種(看.叫(str(甲)))[0] == _哪種(看.叫(str(f[4])))[0]
        做了幾個 = [str(g[-1]) for g in 說的 if g[0] == '做量' and g[3] == f[3] and 同物(g[5]) or (g[0] == '移轉' and g[4] == f[3] and 同物(g[5])) or (g[0] == '量' and g[3] == f[3] and 同物(g[4]))]
        if 要[0] in ('做率', '做量') and len(做了幾個) > 1 and all((x.isdigit() for x in 做了幾個)) and (str(f[5]) == str(sum(map(int, 做了幾個)))):
            return None
        if 拿('做量').扣過路長(看):
            return None
        做了的 = [g for g in 說的 if g[0] == 要[0]]
        if 要[0] in ('做量', '移轉') and 要[-1 if 要[0] == '移轉' else 6] == 'x' and any((g is not 要 and g[3:5] == 要[3:5] and ('x' not in g) and str(g[6]).isdigit() for g in 做了的 if len(g) > 6)):
            return None
        from 事實_做量 import 單位長時
        有快慢 = any((g[0] == '做率' and g[3] == 要[3] and ([看.原形(str(w)) for w in g[4:6]] == [看.原形(str(w)) for w in 要[4:6]] or (目標._是那件事(g, 要[4], 看) and 單位長時(str(g[5]))[0] == '長' and (str(要[5]).lower() == 'far' or 單位長時(str(要[5]))[0] == '長'))) and ('x' not in g) for g in 說的))
        if 要[0] == '做量' and 要[6] == 'x' and 有快慢:
            return None
        import 事實_配
        if 事實_配.乘過了(f, 要, 看):
            return None
        if 事實_配.照配用到(f, 要, 看):
            return None
        if 事實_配.是做法(f, 要, 看):
            return None
        if 要[0] == '率' and ' of ' in 看.叫(f[4]) and 拿('率').問那一批(要, 看.叫(f[4]), 看):
            return None
        if 要[0] == '尺寸' and 要[4] == '長' and (單位長時(看.叫(f[4]))[0] == '長'):
            return None
        return None if 要[0] == self.名 or (要[0] == '裝載' and 看.角色(要).startswith('要用') and (事實_容量._容量(看.事們, 看).要裝的(要, f[4], 要[4]) == [str(f[5])])) else '說的是要幾個，還沒做；問的不是還差幾個'

    def 找(self, 要, 事們, 看):
        _, _, _, 誰, 物, _, 做 = 要[:7]
        if 看.角色(要) == '問':
            們 = [f for f in 事們 if f[0] == self.名 and f[1] != 要[1] and (f[3:5] == 要[3:5]) and (f[5] != 'x')]
            if not 們 and (式 := _比打算的差多少(誰, 物, 看)):
                return (式, '')
            return (str(們[0][5]), '') if len(們) == 1 else (None, '要幾個說了不只一次')
        if 看.角色(要) == '買得起':
            差 = next((f[5] for f in 事們 if f[0] == self.名 and f[5] != 'x' and (看.角色(f) == '還差')))
            式, 因 = self._有幾個(誰, 物, 看)
            return (f'({式}) + {差}', '') if 式 else (None, 因)
        們 = [f for f in 事們 if f[0] == self.名 and f[3] == 誰 and 看.同類(物, [f[4]])]
        if not 們 and (樣 := 事實_結果.要的樣(做, 物, 看)):
            們 = [f for f in 事們 if f[0] == self.名 and f[3] == 誰 and 事實_結果.要的樣(f[6], f[4], 看) & 樣]
        if not 們 and 物 in 看.提過 and (動們 := _說的動作(看.叫(物))) and (那 := [f for f in 事們 if f[0] == self.名 and f[3] == 誰 and (f[5] != 'x') and (看.原形(str(f[6])) in 動們)]):
            們, 物, 做 = (那, 那[0][4], _有)
        if not 們:
            們 = [f for f in 事們 if f[0] == self.名 and f[3] in 看.提過 and (看.提過[f[3]].類 not in ('人', '組織', '動物')) and 看.同類(物, [f[4]])]
        if not 們 and 看.角色(要) == '還差' and (做 != _有):
            們 = [[self.名, f[1], f[2], 誰, f[4], f[5], 做] for f in 事們 if f[0] == '量' and f[3] == 誰 and 看.同類(物, [f[4]])]
        if not 們 and 看.角色(要) == '還差':
            們 = [[self.名, f[1], f[2], 誰, 物, f[-1], 做] for f in self._那段路(物, 做, 看)]
        if not 們 and 看.角色(要) == '還差' and (看.原形(str(做)) == 'read'):
            們 = [[self.名, f[1], f[2], 誰, f[4], f[5], 做] for f in 事們 if f[0] == '量' and f[3] in 看.提過 and (看.提過[f[3]].類 not in ('人', '組織', '動物')) and ('讀物' in _型別(看.叫(f[3]))) and 看.同類(物, [f[4]])]
        if any((f[0] != self.名 and (not (f[0] == '做量' and (做 == _有 and 看.角色(f) == '過了' or self._照快慢(誰, 做, 事們, 看)))) for f in 看.同問)):
            return (None, f'問的那句還有「{看.同問[0][0]}」沒用到')
        if 物 in 看.提過 and 看.提過[物].類 == '錢' and (not 們 or any((f[0] == self.名 for f in 看.同問))):
            if 們:
                return (None, '要多少錢說過了，又說要買什麼，是不是同一筆沒說')
            錢, 因 = self._要付多少(誰, 物, 事們, 看)
            式, 因 = self._有幾個(誰, 物, 看) if 錢 else (None, 因)
            return (f'{錢} - ({式})', '') if 式 else (None, 因)
        if not 們 and 事實_容量._容量(事們, 看).每個裝(物):
            裝 = ['裝載', f'{要[1]}要用', 要[2], 誰, 物, 要[5]]
            看.抄來源(要, 裝, '要用·多')
            return 拿('裝載').找(裝, 事們, 看)
        if len(們) != 1:
            return (None, '目標不只一個' if 們 else f'沒說 {看.叫(誰)} 要幾個 {看.叫(物)}')
        要的 = 看.原形(們[0][6]) if 們[0][6] != _有 else _有
        if 看.原形(做) != 要的 and (not 事實_結果.同一邊(做, 要的)) and (要的 != _有 and 做 != _有 or (要的 == _有 and 看.角色(要) == '還差·做掉' and (not _湊齊(看.原形(做))))):
            return (None, f'目標是{要的}，問的是{做}')
        if (成 := 事實_結果.做成幾次(誰, *((要的, 們[0][4]) if 做 == _有 else (做, 物)), 看)):
            return (f'{們[0][5]} - ({成})', '')
        式, 因 = self._有幾個(誰, 物, 看) if 要的 == _有 else self._做了幾個(誰, 物, 要的, 事們, 看, 要)
        if not 式 and 要的 == _有 and _湊齊(看.原形(做)):
            式, 因 = self._做了幾個(誰, 物, 看.原形(做), 事們, 看, 要)
        if 式 and 要的 != _有:
            看.各份 = [*getattr(看, '各份', []), f'{們[0][5]} + ({式})']
        if 式 and 看.角色(要) == '超過':
            return (f'({式}) - {們[0][5]}', '')
        變 = self._要做的變了幾個(們[0], 看) if 式 and 要的 != _有 else ''
        return (f'{們[0][5]} - ({式}){變}', '') if 式 else (None, 因)

    @staticmethod
    def _要做的變了幾個(目, 看) -> str:
        們 = [f for f in 看.搬的們() if '那裡' in f[3:5] and 看.同類(目[4], [f[5]]) and (_第幾句(f) > _第幾句(目))]
        return ''.join((f" {('-' if f[3] == '那裡' else '+')} {看.那筆的數(f)}" for f in 們))

    @staticmethod
    def _那段路(物, 做, 看) -> list:
        import 文法部件
        from 事實_做量 import _單位
        if _單位(看.叫(物))[0] != '長' or not 文法部件.走動(看.原形(str(做))):
            return []
        多遠 = {'離': 6, '尺寸': 6, '量值': 7}
        全 = [看.換(f, 看.帳.填) for f in 看.帳.事實]
        們 = [f for f in 全 if f[0] == '離' or (f[0] == '尺寸' and f[4] == '長') or (f[0] == '量值' and f[5] == '自己')]
        單 = next((i for i, c in enumerate(們[0]) if i > 2 and str(c).lower().rstrip('s') == 看.叫(物).lower().rstrip('s')), 0) if len(們) == 1 else 1
        return [[*f[:3], str(f[多遠[f[0]]])] for f in 們] if 單 else []

    def _要付多少(self, 誰, 錢, 事們, 看):
        價 = {}
        for f in 事們:
            底 = f[0] == '率' and (f[7] if len(f) > 7 and isinstance(f[7], str) and f[7] else f[4])
            if 底 in 看.提過 and 看.同類(錢, [f[5]]) and (['性質', '上限'] not in f):
                價.setdefault(底, []).append(f[6])
        買 = [f for f in 看.同問 if f[3] == 誰] or [f for f in 事們 if f[0] == self.名 and f[3] == 誰]
        if not 買 and any((f[0] == self.名 and f[4] in 看.提過 and any((看.同類(o, [f[4]]) for o in 價)) for f in 事們)):
            return (None, f'想買的不是 {看.叫(誰)}')
        if not 買 and len(價) != 1:
            return (None, '要買哪一樣沒說' if 價 else f'沒說 {看.叫(誰)} 要多少錢')
        說要的 = {f[1].split('.')[0] for f in 看.帳.事實 if f[0] == self.名}
        項, 尾 = ([], lambda o: 看.叫(o).lower().split()[-1])
        for 物, 幾 in [(f[4], f[5]) for f in 買] or [(next(iter(價)), '1')]:
            中 = [v for o, vs in 價.items() if o == 物 or 看.同類(物, [o]) for v in vs]
            if len(中) != 1:
                return (None, f'{看.叫(物)} 多少錢' + ('說了不只一次' if 中 else '沒說'))
            if not 看.同問 and any((f[1].split('.')[0] not in 說要的 and 誰 in f[3:] and any((isinstance(o, str) and o in 看.提過 and (尾(o) == 尾(物)) for o in f[3:])) for f in (看.換(g, 看.帳.填) for g in 看.帳.事實))):
                return (None, f'{看.叫(誰)} 已經有 {看.叫(物)} 了')
            項.append(f'{幾} * {中[0]}')
        return (f"({' + '.join(項)})", '')

    @staticmethod
    def _有幾個(誰, 物, 看):
        return 看.加起來([(誰, 物)] if 看.帳格(['量', '', '', 誰, 物, 'x']) and any((誰 in f[3:5] for f in 看.事們 if f[0] != '目標')) else [(p, 物) for p in str(誰).split('+')])

    @staticmethod
    def _是那件事(f, 做, 看) -> bool:
        from 事實_做量 import _怎麼做都算, _單位
        原, 做 = (看.原形(str(f[4])), 看.原形(str(做)))
        if f[0] == '做率' and _怎麼做都算(原) and (看.角色(f).split('·')[0] == '做'):
            return True
        return 原 == 做 or (f[0] in ('做量', '做率') and _單位(f[5])[0] in ('長', '時') and _怎麼做都算(做) and (看.角色(f).startswith('走') or __import__('文法部件').走動(原)))

    @staticmethod
    def _照快慢(誰, 做, 事們, 看):
        原 = 看.原形(str(做))
        率 = [f for f in 事們 if f[0] == '做率' and f[3] == 誰 and 目標._是那件事(f, 做, 看)]
        另 = [f for f in 事們 if f[0] == '移轉' and (not f[1].endswith('.流')) and (誰 in f[3:5]) and (看.動詞(f) == 原)]
        return 率[0] if len(率) == 1 and (not 另 or (看.同問 and all((_第幾句(f) < _第幾句(率[0]) for f in 另)))) else None

    @staticmethod
    def _做了幾個(誰, 物, 做, 事們, 看, 要):
        if '+' in str(誰) and (not any((誰 in f[3:5] for f in 事們 if f[0] != '目標'))):
            各 = [目標._做了幾個(p, 物, 做, 事們, 看, 要) for p in str(誰).split('+')]
            return (' + '.join((f'({式})' for 式, _ in 各)), '') if all((式 for 式, _ in 各)) else (None, next((因 for 式, 因 in 各 if not 式)))
        搬 = [f for f in 看.搬的們() if 誰 in f[3:5] and 看.同類(物, [f[5]])]
        同 = [f for f in 搬 if 看.動詞(f) == 做]
        單 = [f for f in 事們 if f[0] in ('做量', '做率', '去回', '比做量') and f[3] == 誰]
        if (率 := 目標._照快慢(誰, 做, 事們, 看)):
            式, 因 = 拿('做量').找(['做量', 率[1], 要[2], 誰, 率[4], 率[5], 'x'], 事們, 看)
            return (' + '.join([*map(看.那筆的數, [f for f in 同 if not f[1].endswith('.流')]), 式]), '') if 式 else (None, 因)
        做的 = [f for f in 單 if f[0] == '做量' and 目標._是那件事(f, 做, 看) and str(f[6]).replace('/', '').isdigit() and (_單數(str(f[5])) == _單數(看.叫(物).split()[-1]))]
        if len(做的) != len([f for f in 單 if 目標._是那件事(f, 做, 看)]):
            裝的 = [f for f in 事們 if f[0] == '率' and 看.同類(物, [f[5]]) and str(f[6]).isdigit()]
            if len(單) == 1 and (not 同) and (len(裝的) == 1) and (單[0][0] == '做量') and str(單[0][6]).isdigit() and (_單數(str(單[0][5])) == _單數(看.叫(裝的[0][7]).split()[-1])):
                return (f'{單[0][6]} * {裝的[0][6]}', '')
            return (None, f'{做} 了幾個，有的還不會算')
        if not 同 and (not 做的):
            全 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
            路 = [g for g in 全 if g[0] == '尺寸' and g[4] == '長']
            份們 = [g for g in 全 if g[0] == '份' and g[3] == 誰 and ('x' not in map(str, g)) and (len(路) == 1) and (g[4] == 路[0][3])]
            if len(份們) == 1:
                return (f'({份們[0][6]}) * ({路[0][6]})', '')
            return (None, f'沒說 {看.叫(誰)} 已經 {做} 了幾個')
        if 同 and 同[0][4] == 誰 and any((f[0] == '量' and f[3] == 誰 and 看.同類(物, [f[4]]) for f in 事們)):
            return (None, '手上本來就有的，算不算進目標沒說')
        return (' + '.join([*map(看.那筆的數, 同), *(str(f[6]) for f in 做的)]), '')

    def 有得問(self, 行們):
        import 看表
        import 詞形
        帳 = 看表.指揮帳(行們)
        self.要做的 = {(_單數(帳.提過[f[4]].字.lower().split()[-1]), 詞形.動詞原形(str(f[6])) or str(f[6])) for f in 帳.事實 if f[0] == self.名 and f[4] in 帳.提過}
        return any((x.startswith('(目標 ') or ('(尺寸 ' in x and ' 長 ' in x) for x in 行們))

    def 換問句(self, 問句):
        import re
        if re.fullmatch('How far (?:remains|is left)\\?', 問句):
            return ['It must travel x farther.']
        return self._到做完(問句)

    def _到做完(self, 問句) -> list:
        import 基本
        import 螺旋語 as 語
        from 基本.查 import 字的用處
        行 = 基本.讀(問句) if 問句.isascii() and ' until ' in 問句 else []
        詞, 角, 問 = ({d['號']: d for d in 語.取欄(行, '詞')}, 語.取欄(行, '角'), 語.取欄(行, '問'))
        from 時間速度讀者 import 做出通稱
        字 = {d['號']: d for d in 語.取欄(行, '字')} | 詞
        整件 = len(self.要做的) == 1 and any((r['依據'] == '被動的主詞' and r['誰'] in 字 and ('整件工作' in 字的用處(字[r['誰']]['原形'])) and (d['號'] == r['號']) and (做出通稱(d['原形']) or d['原形'] == 'do') for d in 語.取欄(行, '動') for r in 角))
        做完 = [(d, 詞[r['誰']]) for d in 語.取欄(行, '動') for r in 角 if r['號'] == d['號'] and r['角色'] == '受' and (r['依據'] == '被動的主詞') and (r['誰'] in 詞)]
        if len(問) != 1 or (not 整件 and (len(做完) != 1 or (做完[0][1]['原形'], 做完[0][0]['原形']) not in self.要做的 or (not any(('全部' in 字的用處(n['原字'].lower()) and n['跟'] == 做完[0][1]['號'] for n in 語.取欄(行, '數')))))) or any((n['值'] not in ('x', 'all') for n in 語.取欄(行, '數'))):
            return []
        from 事實_做量 import 是哪種單位
        單 = 詞.get(問[0]['什麼'], {}).get('原字') or ('long' if 問[0]['原字'].lower() == 'how long' else '')
        return [f'The job takes x {單}.'] if 單 == 'long' or 是哪種單位(單) == '時' else []

    def 入簿(self, 號, t, 參, 簿):
        return
