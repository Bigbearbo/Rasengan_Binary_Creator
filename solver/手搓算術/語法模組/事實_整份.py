# -*- coding: utf-8 -*-
from fractions import Fraction as F
import re
import 螺旋語 as 語
import 詞形
from 基本.查 import 用處的字
from 事實種類 import 一種, 分不清, 登記, 題目沒說

def _原問句(看) -> str:
    return next((d['原問句'] for d in 語.取欄(看.帳.行們, '問法')), '')

def _問剩下(看) -> bool:
    return any(('剩下' in x.split('｜')[1].split() for x in 看.帳.行們 if x.startswith('問法｜')))

def _叫(o, 看) -> str:
    w = (看.叫(o) if o in 看.提過 else str(o)).lower().split()[-1]
    return 詞形.幹(w) or w

def _哪一個(g, 看, 物: str) -> tuple:
    from 概念.行成事實 import 說哪時候
    名 = next((字.lower().split() for 格, _, 字 in 看.文們(g) if 格 == '物' and _叫(字, 看) == 物), []) if g[1] in 看.源們 else []
    return tuple((w for w in 名[:-1] if not 說哪時候([w]) and w not in 用處的字('其餘') | 用處的字('全部') | {'whole', 'entire', 'same', 'the', 'a', 'an'}))

def _是一種(甲: str, 乙: str) -> bool:
    from 大類小類 import 是一種
    return 是一種(詞形.幹(甲) or 甲, 詞形.幹(乙) or 乙)

def 裡面有(物, 看, 手上=False):
    量們 = [g for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and str(g[5]).isdigit() and (g[4] in 看.提過)]
    有 = [g for g in 量們 if g[3] in 看.提過 and 看.提過[g[3]].類 != '人' and (_叫(g[3], 看) == 物)]
    if not 有 and 手上:
        有 = [g for g in 量們 if 看.叫(g[4]).lower().endswith(f' of {物}') or (看.提過[g[4]].類 == '錢' and 物 in ('money', _叫(g[4], 看)))]
        有 = 有 if len(量們) == 1 else []
    return (有[0][4], int(有[0][5])) if len(有) == 1 else None

def _做的那些推回去(物, 看):
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    份們 = [g for g in 們 if g[0] in ('份', '整份') and '/' in str(g[6]) and (_叫(g[4], 看) == 物)]
    if len(份們) != 1:
        return None
    頭 = lambda 字: 看.原形(str(字).strip('"').split()[0].lower())
    做們 = [g for g in 們 if g[0] == '做量' and g[3] == 份們[0][3] and str(g[6]).isdigit() and (頭(g[4]) == 頭(份們[0][5]))]
    import 事實_份
    import 事實_取分
    單 = 事實_份.做的東西(做們[0], 看.提過) if len(做們) == 1 and 事實_取分.同一次(做們[0], 份們[0], 看) else ''
    全 = int(做們[0][6]) / F(份們[0][6]) if 單 else F(1, 2)
    return (單, int(全), int(做們[0][6])) if 全.denominator == 1 else None

def 剩多少(看):
    們 = [(g[4] if g[0] == '量' else str(g[6]).strip('"'), F(str(g[5] if g[0] == '量' else g[7])), g[1]) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and re.fullmatch('\\d+(?:/\\d+)?', str(g[5])) and (看.源們[g[1]][4] == '剩下' or 看.源們[g[1]][5] == '現在') or (g[0] == '量值' and re.fullmatch('\\d+(?:/\\d+)?', str(g[7])) and ('現' in str(g[8:])))]
    return (_叫(們[0][0], 看), 們[0][1], 們[0][2]) if len(們) == 1 else None

def _讀成整份(看) -> bool:
    return any((g[0] == '整份' and 'x' not in g for g in 看.帳.事實))

def 說的是整個(f, 看) -> bool:
    物 = f[5] if f[0] == '取分' else f[4]
    return '/' in str(f[6]) and (any((g[0] == '整份' for g in 看.帳.事實)) or any((問本來(看.換(g, 看.帳.填), 看) for g in 看.帳.事實 if 'x' in g)) or 裡面有(_叫(看.換(物, 看.帳.填), 看), 看) is not None)

def _是其餘的(g, 看) -> bool:
    return 看.源們[g[1]][4] == '剩下的幾成' or (g[0] == '取分' and g[7:8] == ['現在'] and (not any((格 == '底' for 格, _, _ in 看.文們(g))))) or any((格 in ('物', '底') and {*字.lower().split()} & 用處的字('其餘') for 格, _, 字 in 看.文們(g)))

def _換了人(甲, 乙, 看) -> bool:
    名 = [next((字 for 格, _, 字 in 看.文們(g) if 格 in ('主', '來')), '') for g in (甲, 乙)]
    return 甲[3] != 乙[3] or (名[0] != 名[1] and all((n[:1].isupper() and n.lower() not in 用處的字('做事的代名詞') for n in 名)))

def _另有一份(g, 看) -> bool:
    from 基本.共用 import 表 as 登記表
    if not hasattr(看.帳, '哪一句') or g[1] not in 看.源們:
        return False
    句 = 看.帳.哪一句(g)
    for 格, 位, 字 in 看.文們(g):
        if 格 != '物' or not 句.startswith(字, 位):
            continue
        前 = 句[:位].lower().split()[-1:]
        return bool(前 and 前[0] in 用處的字('一個') | set(登記表()['他的'].values()))
    return False

def _份們(物: str, 看, 要) -> list:
    出 = []
    整個 = lambda g: g[5] if g[0] == '取分' else g[4]
    說的 = {_叫(整個(看.換(g, 看.帳.填)), 看) for g in 看.帳.事實 if g[0] in ('整份', '份', '取分') and g[1] != 要[1]}
    if len(說的) == 1 and 物 not in 說的 and (要[0] == '整份') and _是一種(next(iter(說的)), 物):
        物 = 說的.pop()
    哪個們 = {_哪一個(g, 看, 物) for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] in ('整份', '份', '取分') and g[1] != 要[1] and (_叫(整個(g), 看) == 物)}
    問哪個 = _哪一個(要, 看, 物) if 要[0] == '整份' else ()
    if len(哪個們 - {()}) > 1 and (not 問哪個 or 問哪個 not in 哪個們) or (問哪個 and 哪個們 - {()} and (問哪個 not in 哪個們)):
        raise 分不清(題目沒說(f'{物} 不只一個，問的是哪一個沒說'))
    for g in (看.換(g, 看.帳.填) for g in 看.帳.事實):
        if g[1] == 要[1] or g[0] in ('做', '早於'):
            continue
        if len(哪個們 - {()}) > 1 and g[0] in ('整份', '份', '取分') and (_叫(整個(g), 看) == 物) and (_哪一個(g, 看, 物) != 問哪個):
            continue
        if g[0] in ('整份', '份', '取分') and re.fullmatch('\\d+/\\d+', str(g[6])):
            東西, 誰, 動 = (g[5], g[3], 看.動詞(g).split('·')[0]) if g[0] == '取分' else (g[4], g[3], str(g[5]))
            片 = 裡面有(物, 看, _讀成整份(看))
            是片 = _叫(東西, 看) != 物 and 片 is not None and (東西 == 片[0])
            if 是片 and 出 and (g[7:8] == ['現在']):
                raise 分不清('是一開始那些的，還是剩下的，沒說')
            if _叫(東西, 看) != 物 and (not 是片) or ['性質', '非'] in g:
                raise 分不清('還有別的東西的幾分之幾')
            份 = F(str(g[6])) * (1 - sum((x[3] for x in 出)) if _是其餘的(g, 看) or (g[0] == '取分' and g[7:8] == ['現在'] and 出 and (not _換了人(g, 出[-1][4], 看))) else 1)
            if _問剩下(看) and 出 and _換了人(g, 出[-1][4], 看) and _另有一份(g, 看):
                raise 分不清(題目沒說(f'{物}  可能各有一份，沒說問哪一份'))
            出.append((誰, 看.原形(動.split()[0]), {字.lower() for 格, _, 字 in 看.文們(g) if 格 == '依'}, 份, g))
        elif (有 := 裡面有(物, 看, _讀成整份(看))) and (g[0] == '移轉' and g[4] == '外' and (g[5] == 有[0]) and str(g[6]).isdigit() or (g[0] == '做量' and _叫(g[5], 看) == _叫(有[0], 看) and str(g[6]).isdigit())):
            from 事實_率 import 每人的乘開
            from 整理_每人做的 import 說了幾個
            表, 原 = ([看.換(h, 看.帳.填) for h in 看.帳.事實], g)
            g = 每人的乘開(g, 表, 看)
            if g != 原:
                看.記下(f'{看.叫(g[3])} 每個人都一樣', f"算進去 {' '.join((號 for 號, 叫, _ in 說了幾個(表, 看.提過) if 叫 == 看.叫(g[3])))}：每個人幾個乘幾個人")
            出.append((g[3], 看.原形(看.動詞(g).split('·')[0] if g[0] == '移轉' else str(g[4]).split('·')[0]), {字.lower() for 格, _, 字 in 看.文們(g) if 格 == '依'}, F(int(g[6]), 有[1]), g))
        elif g[0] in ('量', '量值') and (留 := 剩多少(看)) and (g[1] == 留[2]):
            continue
        elif g[0] == '量' and (g[3] in 看.提過 and _叫(g[3], 看) == 物 or ((有 := 裡面有(物, 看, _讀成整份(看))) and g[4] == 有[0])):
            continue
        elif g[0] == '量' and g[4] in 看.提過 and (看.提過[g[4]].類 == '人'):
            continue
        else:
            raise 分不清('除了這幾份，還說了別的事')
    if not 出:
        raise 分不清('拿去了幾分之幾，沒說')
    if sum((x[3] for x in 出)) > 1:
        raise 分不清(題目沒說('每一份加起來比整個還多'))
    return 出

def _問句說的(看, 除: set) -> set:
    import 接基本行
    return {d['原字'].lower() for d in 語.取欄(list(接基本行.基本行(_原問句(看))), '詞') if d['型別'] != '人' and (詞形.幹(d['原字'].lower()) or d['原字'].lower()) not in 除}

def _說原來(名: str) -> bool:
    from 概念.行成事實 import 說哪時候
    return 說哪時候(名.lower().split()[:-1]) == '原'

def 問本來(要, 看):
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實]
    份們 = [g for g in 們 if g[0] in ('整份', '份', '取分') and '/' in str(g[6])]
    物們, 留 = ({_叫(g[5 if g[0] == '取分' else 4], 看) for g in 份們}, 剩多少(看))
    if len(物們) != 1 or not 留 or 'x' not in 要 or (看.源們[要[1]][4] == '剩下') or _問剩下(看):
        return None
    物, = 物們
    if 物 == 留[0]:
        return None
    文 = {_叫(字, 看) for 格, _, 字 in 看.文們(要) if 格 == '依'}
    是它 = lambda o: o in 看.提過 and _叫(o, 看) == 物
    問整個 = 要[0] == '整份' and 看.源們[要[1]][4] == '問本來' and 是它(要[4]) and (文 <= {留[0]}) or (要[0] == '量' and 要[4] in 看.提過 and (是它(要[3]) and _叫(要[4], 看) == 留[0] or (看.叫(要[4]).lower().endswith(f' of {物}') and _叫(看.叫(要[4]).split(' of ')[0], 看) == 留[0]) or (_叫(要[4], 看) == 留[0] and 要[3] in {g[3] for g in 份們 if g[0] == '取分'}))) or (要[0] == '尺寸' and 要[4] == '長' and 是它(要[3]) and (_叫(str(要[5]).strip('"'), 看) == 留[0])) or (要[0] == '率' and 是它(要[4]) and _說原來(看.叫(要[4]))) or (要[0] == '量值' and 是它(要[3]) and ('原' in str(要[8:])))
    return (物, None, '外', '', set(), 留[1]) if 問整個 else None

def 那份的價(要, 看):
    from 概念 import 比例
    if 要[0] == '量' and str(要[5]) == 'x' and (要[3] in 看.提過) and (要[4] in 看.提過) and (推 := _做的那些推回去(_叫(要[3], 看), 看)) and (推[0] == 要[4]):
        return F(推[1])
    if 要[0] in ('目標', '量') and 'x' in map(str, 要) and (要[4] in 看.提過) and (要[0] == '目標' or 看.源們[要[1]][4] == '剩下' or _問剩下(看)):
        for 物 in {_叫(看.換(g, 看.帳.填)[4], 看) for g in 看.帳.事實 if g[0] in ('份', '整份') and '/' in str(g[6])}:
            if (推 := _做的那些推回去(物, 看)) and 推[0] == 要[4] and (sum((g[0] in ('做量', '移轉', '取分', '量') and 'x' not in map(str, g) for g in 看.帳.事實)) == 1):
                return F(推[1] - 推[2])
    if 要[0] != '率' or str(要[6]) != 'x':
        return None
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != 要[1]]
    份們 = [g for g in 們 if g[0] == '整份' and '/' in str(g[6])]
    價們 = [g for g in 們 if g[0] == '率']
    if len(份們) != 1 or len(價們) != 1 or 份們[0][4] != 要[4] or (not str(價們[0][6]).isdigit()) or (價們[0][5] != 要[5]) or (_叫(價們[0][4], 看) not in 比例.字['一份']):
        return None
    誰的 = {d['值'].lower() for d in 語.取欄(看.帳.行們, '歸') if d['代號'] == 價們[0][4] and d['哪種'] == '誰的'}
    return F(價們[0][6]) / F(份們[0][6]) if 誰的 == {看.叫(份們[0][3]).lower()} else None

def 剩多大(要, 看):
    if 要[0] != '尺寸' or 要[4] != '剩面積':
        return None
    們 = [看.換(g, 看.帳.填) for g in 看.帳.事實 if g[1] != 要[1]]
    份們, 塊們 = ([g for g in 們 if g[0] == '整份'], {g[3] for g in 們 if g[0] == '尺寸'})
    if not 份們 or len(塊們) != 1 or {g[4] for g in 份們} != 塊們 or any((g[0] not in ('整份', '尺寸') for g in 們)) or (not all((re.fullmatch('\\d+/\\d+', str(g[6])) and ['性質', '非'] not in g and (not _是其餘的(g, 看)) for g in 份們))):
        return None
    if (留 := (1 - sum((F(str(g[6])) for g in 份們)))) < 0:
        raise 分不清(題目沒說('每一份加起來比整個還多'))
    import 事實_尺寸
    return 事實_尺寸.面積多大(min(塊們), 要, 看) * 留

@登記
class 整份(一種):
    名, 倒著補 = ('整份', False)

    def 補(self, 空, f, 看):
        if 空['代號'] == f[4]:
            前 = {g[4] if g[0] != '取分' else g[5] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[1] != f[1] and g[0] in ('整份', '份', '取分') and ('/' in str(g[6]))}
            from 概念 import 漲跌
            if len(前) != 1 and (any((格 == '主' and 漲跌.是賣家(字) for 格, _, 字 in 看.文們(f))) or 漲跌.是折扣(看.句(f) if callable(看.句) else 看.句)):
                return (None, '店打幾成折，歸漲跌那支')
            if not 前:
                前 = {g[4] for g in (看.換(g, 看.帳.填) for g in 看.帳.事實) if g[0] == '量' and g[1] != f[1] and (g[4] in 看.提過) and (看.提過[g[4]].類 not in ('單位', '錢', '時間'))}
            return (前.pop(), '前面說的那一整個') if len(前) == 1 else (None, 題目沒說('是哪一個東西的幾分之幾，沒說'))
        return None

    def 沒算到(self, f, 要, 看):
        if 要[0] == '尺寸' and 要[4] != '剩面積' and (要[3] in 看.提過) and (f[4] in 看.提過) and (f[4] != 要[3]):
            return None
        return None if 那份的價(要, 看) is not None or 剩多大(要, 看) is not None or self._問什麼(要, 看) else '說的是整個的幾分之幾，不知道一共幾個'

    def 變成(self, f, 看):
        return [f]

    def _問什麼(self, 要, 看):
        文 = {字.lower() for 格, _, 字 in 看.文們(要) if 格 == '依'}
        if (倒 := 問本來(要, 看)):
            return 倒
        if 要[0] == '整份' and 看.源們[要[1]][4] == '問本來':
            return None
        if 要[0] == '整份':
            return (_叫(要[4], 看), 看.源們[要[1]][4] == '剩下幾成', 要[3], 看.原形(str(要[5]).split()[0]), 文, 1)
        片 = {'量': 4, '移轉': 5, '做量': 5, '份': 4, '目標': 4}.get(要[0])
        if not 片 or 'x' not in (要[5], 要[6:7] and 要[6]):
            return None
        for 物 in {_叫(看.換(g, 看.帳.填)[5 if g[0] == '取分' else 4], 看) for g in 看.帳.事實 if g[0] in ('整份', '份', '取分')}:
            有 = 裡面有(物, 看, _讀成整份(看))
            if 有 and _叫(有[0], 看) == _叫(要[片], 看) and any((g[0] in ('整份', '份', '取分') and '/' in str(g[6]) and (_叫(看.換(g, 看.帳.填)[5 if g[0] == '取分' else 4], 看) == 物) for g in 看.帳.事實)):
                剩 = 要[0] == '目標' or 看.源們[要[1]][4] == '剩下' or (要[0] == '量' and _問剩下(看))
                動 = '' if 剩 else 要[5] if 要[0] == '份' else 要[4] if 要[0] == '做量' else 看.動詞(要).split('·')[0]
                return (物, 剩, 要[3], 看.原形(str(動).split()[0]) if 動 else '', _問句說的(看, {物, _叫(有[0], 看)}), 有[1]) if 剩 or 動 else None
        return None

    def _流動總量(self, 要, 事們, 看):
        if 要[0] != '整份' or _叫(要[4], 看) not in ('volume', 'amount'):
            return None
        事 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if 'x' not in map(str, f)]
        if any((f[0] in ('量', '裝載', '整份', '份', '取分') for f in 事)):
            return None
        import 事實_做量 as 做
        趟們 = [t for t in 做.配趟(事, 看.角色) if t.速 and '時' in t.量]
        if not 趟們 or len({t.速[0] for t in 趟們}) != 1:
            return None
        from fractions import Fraction as F
        總 = sum((F(str(t.速[1])) * F(str(t.量['時'])) for t in 趟們), F(0))
        return str(總)

    def 接手(self, 要, 事們, 看):
        return 要[0] != '整份' and (那份的價(要, 看) is not None or 剩多大(要, 看) is not None or self._問什麼(要, 看) is not None)

    def 找(self, 要, 事們, 看):
        if (整個 := 那份的價(要, 看)) is not None:
            return (str(整個), '')
        if (剩的 := 剩多大(要, 看)) is not None:
            return (str(剩的), '')
        if not (問 := self._問什麼(要, 看)):
            if (流 := self._流動總量(要, 事們, 看)) is not None:
                return (流, '')
            raise 分不清('本來有多少，還差剩下多少沒說')
        物, 剩, 誰, 做, 問的, 幾片 = 問
        們 = _份們(物, 看, 要)
        if 剩 is None:
            if not (留 := (1 - sum((x[3] for x in 們)))):
                raise 分不清('都拿完了，剩下的不知道是整個的幾成')
            return (str(幾片 / 留), '')
        if 剩:
            return (self._寫((1 - sum((x[3] for x in 們))) * 幾片, 要, 看), '')
        挑 = [x for x in 們 if 誰 in ('外', '那裡', x[0]) or (誰 in 看.提過 and _叫(誰, 看) == 物) or ('+' in str(誰) and x[0] in str(誰).split('+'))]
        挑 = [x for x in 挑 if x[1] == 做]
        說過 = {w for x in 們 for w in x[2]}
        if (指 := (問的 & 說過)):
            挑 = [x for x in 挑 if x[2] & 指]
        elif 問的 and (not all((說過 and all((_是一種(x, w) for x in 說過)) or re.match('(?:these|those|the two|both)\\b', w) for w in 問的))):
            raise 分不清(題目沒說(f"{'、'.join(sorted(問的))} 是哪一份，沒說"))
        if not 挑:
            raise 分不清('問的那一份題目沒說')
        return (self._寫(sum((x[3] for x in 挑)) * 幾片, 要, 看), '')

    @staticmethod
    def _寫(v: F, 要, 看) -> str:
        import 單位換算
        片 = 要[{'量': 4, '移轉': 5, '做量': 5, '份': 4, '目標': 4}[要[0]]] if 要[0] != '整份' and v.denominator != 1 else ''
        if 片 in 看.提過 and 看.提過[片].類 not in ('錢', '單位', '時間') and (not 單位換算.單位(_叫(片, 看))):
            raise 分不清(題目沒說(f'{看.叫(片)} 是一個一個數的，算出來不是整數'))
        return str(v * 100 if 要[0] == '整份' and re.search('(?i)\\bpercent', _原問句(看)) else v)
