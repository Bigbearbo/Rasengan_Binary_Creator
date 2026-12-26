# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 事實種類 import 一種, 分不清, 性質, 登記, 題目沒說
_無 = '無'
_現在 = 1000

def _生(人: str) -> str:
    return f'⟨{人}出生⟩'

def _今(事們) -> str:
    return '⟨現在⟩' if any((f[0] in _種們 and '年份' in f for f in 事們)) else str(_現在)

def _刻(號, 向, 幾, 今) -> str:
    if 向 == '同時' or 幾 == 'x':
        return f"⟨{號.split('.')[0]}那一刻⟩"
    return str(幾) if 向 == '年份' else 今 if 向 == '現在' else f"({今} {('-' if 向 == '往前' else '+')} ({幾}))"

def _點名(簿, 號, 向, 幾) -> str:
    今 = _今(簿.事們)
    if 向 not in ('往前', '往後') or 幾 == 'x' or 今 == str(_現在):
        刻 = _刻(號, 向, 幾, 今)
        return 簿.值(刻 if '(' not in 刻 else str(_現在 + F(幾) * (-1 if 向 == '往前' else 1)))
    名 = 簿.未知('歲')
    簿.寫('比較', None, 0, *((名, 簿.值(今)) if 向 == '往後' else (簿.值(今), 名)), '公尺', '差', 簿.值(幾))
    return 名

def _是年(看, 物) -> bool:
    return 物 in 看.提過 and 看.提過[物].類 == '時間' and (看.提過[物].字.lower() in ('year', 'years'))

class _歲數類(一種):
    說有多少, 看同問, 分單複, 整句歸我 = (True, True, False, True)

    def 可寫(self, 文們):
        return {_無, '現在', '往前', '往後', '同時', '年份', '那時', *(['1'] if any((格 == '倍' and re.match('(?i)as ', 字) for 格, _, 字 in 文們)) else ())}

    def 整理(self, 事們, 要, 看):
        if 看.__dict__.setdefault('歲數排過', False):
            return (事們, 要)
        看.歲數排過 = True
        出 = [['歲數', *f[1:4], f[5], '現在', _無] if f[0] == '量' and _是年(看, f[4]) and ('x' not in map(str, f)) else f for f in 事們]
        if 要[0] == '量' and _是年(看, 要[4]) and (要[5] == 'x'):
            要 = ['歲數', *要[1:4], 'x', '現在', _無]
        return (出 + [f for f in 看.同問 if f[0] in _種們], 要)

    def 接手(self, 要, 事們, 看):
        return isinstance(self, 歲數) and 要[0] in _種們

    def 旁邊的人(self, 參, 代):
        return [p for p in self.誰們(參) if p != 代][::-1] if 代 in 參 else None

    def 找(self, 要, 事們, 看):
        if (外 := next((f for f in 看.同問 if f[0] not in _種們), None)):
            return (None, f'問的那句還有「{外[0]}」沒用到')
        種, 說過 = (登記的[要[0]], {p for f in 事們 if f[0] in _種們 for p in 登記的[f[0]].誰們(f[3:])})
        if (缺 := next((p for p in 種.誰們(要[3:]) if p not in 說過), None)):
            return (None, f'表上沒有 {看.叫(缺)} 的歲數')
        向, 幾 = 種.點(要[3:])
        今 = _今([*事們, 要])
        刻 = _刻(要[1], 向, 幾, 今)
        if 幾 == 'x':
            事們.append(要)
            return (刻 if 向 == '年份' else f'{刻} - {今}' if 向 == '往後' else f'{今} - {刻}', '')
        return 種.問(要, 刻, 今)

    def 換問句(self, 問句):
        問 = 問句.strip()
        大 = lambda w: w[:1].upper() + w[1:]
        問 = re.sub('(?i)\\bby the time\\b', 'when', 問)
        小 = lambda w: re.sub('^(?:When|In|After|By|\\w+ years|\\d+)\\b', lambda m: m[0].lower(), w)
        if (m := re.fullmatch('(?i)(.+?), how old (will|was|is) (.+?)(?: be)?\\?', 問)):
            return [f"{大(m[3])} {('will be' if m[2].lower() == 'will' else m[2].lower())} x years old {小(m[1])}."]
        if (m := (re.fullmatch("(?i)what (is|was|will be) (?:(.+?)'s|(his|her)) (?:current |present )?age( .+?)?\\?", 問) or re.fullmatch("(?i)what (will) (?:(.+?)'s|(his|her)) age be( .+?)?\\?", 問))):
            誰 = m[2] or {'his': 'he', 'her': 'she'}[m[3].lower()]
            return [f"{大(誰)} {('will be' if m[1].lower().startswith('will') else m[1].lower())} x years old{m[4] or ''}."]
        if (m := re.fullmatch('(?i)what (is|was|will be|will) (?:the (?:sum|total) of their ages|their (?:combined|total) ages?)(?: be)?( .+?)?\\?', 問)):
            return [f"They {('will be' if m[1].lower().startswith('will') else 'were' if m[1].lower() == 'was' else 'are')} x years old in total{m[2] or ''}."]
        if (m := re.fullmatch('(?i)(?:in|after) how many years will (.+?) be (.+?)\\?', 問)):
            return [f'After x years {m[1]} will be {m[2]}.']
        if (m := re.fullmatch('(?i)in (?:what|which) year (was|will) (.+?)(?: be)? (\\d.*?|(?:\\w+ times|twice|half) as old as .+?)\\?', 問)):
            return [f"{大(m[2])} {('will be' if m[1].lower() == 'will' else 'was')} {m[3]} in the year x."]
        if (m := re.fullmatch('(?i)how many years ago was (.+?) (\\d.*? years old|(?:\\w+ times|twice|half) as old as .+?)\\?', 問)):
            return [f'X years ago {m[1]} was {m[2]}.'.replace('X', 'x', 1)]
        if (m := re.fullmatch('(?i)how (?:many years |much )(older|younger) (is|was|will) ([^,?]+?)(?: be)? than ([^,?]+)\\?', 問)):
            return [f"{大(m[3])} {('will be' if m[2].lower() == 'will' else m[2])} x years {m[1]} than {m[4]}."]
        return []

    def 幾歲(self, 簿, 人, 刻):
        名 = 簿.未知('歲')
        簿.寫('比較', None, 0, 刻, 簿.值(_生(人)), '公尺', '差', 名)
        return 名

@登記
class 歲數(_歲數類):
    名 = '歲數'

    def 誰們(self, 參):
        return str(參[0]).split('+')

    def 變成(self, f, 看):
        合 = 看.角色(f).endswith('合計')
        if 合 and '+' not in str(f[3]):
            raise 分不清('合起來幾歲，是哪幾個人沒說')
        super().變成([*f[:3], '', *f[4:]] if 合 else f, 看)
        return [f]

    def 點(self, 參):
        return (參[2], 參[3])

    def 問(self, 要, 刻, 今):
        return (' + '.join((f'({刻} - {_生(p)})' for p in self.誰們(要[3:]))) if '+' in 要[3] else f'{刻} - {_生(要[3])}', '') if 要[4] == 'x' else (None, '問的不是幾歲')

    def 入簿(self, 號, t, 參, 簿):
        刻 = _點名(簿, 號, *self.點(參))
        if len((們 := self.誰們(參))) > 1:
            return 簿.寫('加總', None, 0, 簿.值(參[1]), [self.幾歲(簿, p, 刻) for p in 們])
        簿.寫('比較', None, 0, 刻, 簿.值(_生(參[0])), '公尺', '差', 簿.值(參[1]))

@登記
class 出生(_歲數類):
    名 = '出生'

    def 誰們(self, 參):
        return [參[0]]

    def 點(self, 參):
        return (參[1], 參[2])

    def 問(self, 要, 刻, 今):
        return (None, '問的不是幾歲')

    def 入簿(self, 號, t, 參, 簿):
        簿.寫('比較', None, 0, _點名(簿, 號, *self.點(參)), 簿.值(_生(參[0])), '公尺', '差', F(0))

@登記
class 歲數比(_歲數類):
    名 = '歲數比'

    def 誰們(self, 參):
        return 參[:2]

    def 點(self, 參):
        return (參[4], 參[5])

    def 問(self, 要, 刻, 今):
        甲, 乙, 倍, 差 = 要[3:7]
        a, b = (f'({刻} - {_生(甲)})', f"({(今 if 要[9] == '現在' else 刻)} - {_生(乙)})")
        if 倍 == 'x' and 差 == _無:
            return (f'{a} / {b}', '')
        return (f'{a} - {b}' if 差 == 'x' else f'{b} - {a}', '') if 倍 == _無 and 差 in ('x', '-x') else (None, '問的不是差幾歲、幾倍')

    def 入簿(self, 號, t, 參, 簿):
        甲, 乙, 倍, 差, 向, 幾, 乙在 = 參[:7]
        刻 = _點名(簿, 號, 向, 幾)
        甲名, 底 = (self.幾歲(簿, 甲, 刻), self.幾歲(簿, 乙, _點名(簿, 號, '現在', _無) if 乙在 == '現在' else 刻))
        if 倍 != _無:
            名 = 甲名 if 差 == _無 else 簿.未知('歲')
            簿.寫('比較', None, 0, 名, 底, '公尺', '倍', 簿.值(倍))
            底 = 名
        if 差 != _無:
            簿.寫('比較', None, 0, 甲名, 底, '公尺', '差', 簿.值(差))
登記的 = {'歲數': 歲數(), '歲數比': 歲數比(), '出生': 出生()}
_種們 = tuple(登記的)

def 說誰幾歲(f) -> list:
    return list(登記的[f[0]].誰們(f[3:])) if f[0] in _種們 else []

def _照寫的(f: list) -> list:
    return [*f[:7], f[7].strip('"'), *f[8:]] if f[0] == '事刻' else f

def _從零點(f):
    if f[7] in ('分', '整天的分'):
        return F(f[6])
    值, 午 = (F(f[6]), f[7].lower().replace('.', '')[:1])
    if not 0 <= 值 < 13 or 午 not in ('a', 'p', _無):
        raise 分不清('幾點，沒說是上午還是下午')
    return (值 % 12 + (12 if 午 == 'p' else 0)) * 60

def _說了午(f) -> bool:
    return f[7] not in (_無, '分')

def _幾分鐘(單位: str) -> F:
    from 事實_做量 import _單位
    return _單位(單位)[1]

def 寫成幾點(分, 說了午: bool) -> str:
    from 事實表句型 import 時刻字
    字 = 時刻字(分)
    return 字 if 說了午 else 字.partition(' ')[0]

def _問幾點(要, 事們, 看) -> tuple:
    if not getattr(看, '會寫幾點', False):
        return (None, '問的是幾點，答案還不會寫成鐘面')
    刻們 = [f for f in _接前一件([f for f in 事們 if f[0] == '事刻']) if f[3] == 要[3]]
    if len({f[7] == '年' for f in 刻們}) != 1 or 刻們[0][7] == '年':
        return (None, f'{看.叫(要[3])} 幾點，沒說')
    同 = [f for f in 刻們 if 看.原形(f[4]) == 看.原形(要[4])] or [f for f in 刻們 if f[5] == 要[5]]
    另 = [f for f in 刻們 if f[5] != 要[5]]
    if len(同) > 1 or (not 同 and len(另) != 1):
        return (None, f'{看.叫(要[3])} 說了好幾個時候')
    做的 = [f for f in 事們 if f[0] == '做量' and _是時間(f[5])]
    if 同:
        知, 式 = (同[0], str(_從零點(同[0])))
    else:
        知 = 另[0]
        if not 做的 or any((f[6] == 'x' for f in 做的)) or (not (len(做的) == 1 and _就是這段(做的[0], 知, 要, 看) or _一段接一段(做的, 知, 要, 看))):
            if 做的 and 要[5] == '止' and all((f[3] == 要[3] for f in 做的)) and (看.角色(做的[-1]).split('·')[0] == '停'):
                return (None, 題目沒說('最後是停著，後來又走多久沒說'))
            return (None, '從頭到尾多久，沒說清楚')
        久 = ' + '.join((f'{f[6]} * {_幾分鐘(f[5])}' for f in 做的))
        久 = f'({久})' if len(做的) > 1 else 久
        式 = f'{_從零點(知)} + {久}' if 要[5] == '止' else f'{_從零點(知)} + 1440 - {久}'
    看.時點 = _說了午(知)
    return (式, '')

def _一段接一段(做的, 知, 要, 看) -> bool:
    角 = [看.角色(f).split('·')[0] for f in 做的]
    走 = [_就是這段(f, 知, 要, 看) or (k > 0 and 看.原形(f[4]) == 'continue') for k, (f, r) in enumerate(zip(做的, 角)) if r != '停']
    角 = ['走' if k and 看.原形(f[4]) == 'continue' else r for k, (f, r) in enumerate(zip(做的, 角))]
    return all((f[3] == 要[3] for f in 做的)) and {*角} <= {'走', '停'} and (角[0] == 角[-1] == '走') and all(走)

def _就是這段(做, 知, 要, 看) -> bool:
    from 時間速度讀者 import _是走
    走 = any((看.原形(x[4]) in ('leave', 'depart', 'arrive', 'reach', 'land') for x in (知, 要)))
    if 做[3] in 看.提過 and _是一趟(看.叫(做[3])):
        return 走
    if 做[3] != 要[3]:
        return False
    動 = 看.原形(做[4])
    return 動 in ('last', 'be', 'take') or (走 and _是走(做[4])) or any((格 == '依' and 看.原形(字) == 動 and (字 != 知[4]) for 格, _, 字 in 看.文們(知)))

@登記
class 事刻(一種):
    名, 分單複 = ('事刻', False)

    def 可寫(self, 文們):
        return {_無, '起', '止', '年', '年後', *(字 for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 參[0] == 代 else None

    def 整理(self, 事們, 要, 看):
        事們, 要 = ([_照寫的(f) for f in 事們], _照寫的(要))
        if 看.__dict__.setdefault('事刻排過', False):
            return (事們, 要)
        看.事刻排過 = True
        刻們 = _接前一件([f for f in 事們 if f[0] == '事刻'])
        做時 = [f for f in 事們 if f[0] == '做量' and _是時間(f[5])]
        對 = {}
        for f in 刻們:
            對.setdefault((f[1].split('.')[0], f[3], f[4]), []).append(f)
        出 = [(甲, 乙, 甲[4]) for 們 in 對.values() if [f[5] for f in 們] == ['起', '止'] for 甲, 乙 in [們]]
        問時 = 要[0] == '做量' and 要[6] == 'x' and _是時間(要[5])
        if not 出 and 問時 and ([f[5] for f in 刻們] == ['起', '止']) and (刻們[0][3] == 刻們[1][3]):
            主 = 刻們[0][3]
            if any((f[3] == 主 for f in 做時)):
                raise 分不清('從頭到尾多久，跟題目另外說的那段時間是不是同一段，沒說')
            if 要[3] != 主 and any((f[0] == '做量' and f[3] != 主 and 看.角色(f).startswith('鐘點') for f in 事們)):
                raise 分不清('說了不只一趟，問的是哪一趟沒說')
            if 要[3] == 主 or (要[3] in 看.提過 and _是一趟(看.叫(要[3]))):
                要 = [*要[:3], 主, *要[4:]]
                出 = [(*刻們, 要[4])]
        新 = []
        from 概念.一趟 import _是停
        for 甲, 乙, 動 in 出:
            單, 久 = _相減(甲, 乙, _隔幾天(甲, 乙))
            停們 = [f for f in 做時 if f[3] == 甲[3] and 看.角色(f).split('·')[0] == '停' and ('接著' not in 看.角色(f).split('·')) and ('x' not in f)] if 單 == 'minutes' and (not _是停(看.原形(動), 'v')) else []
            if 停們:
                全 = F(久)
                久 = str(全 - sum((F(str(f[6])) * _幾分鐘(f[5]) for f in 停們)))
                if F(久) <= 0:
                    raise 分不清('停的比從頭到尾還久')
                看.各份 = [*getattr(看, '各份', []), str(全 / 60), str(全), 久]
            新.append((g := ['做量', f'{甲[1]}久', 甲[2], 甲[3], 動, 單, 久]))
            看.抄來源(甲, g, '持續' if 看.角色(要) == '持續' else '停' if _是停(看.原形(動), 'v') else '做')
        return ([*事們, *新], 要)

    def 找(self, 要, 事們, 看):
        if 要[6] != 'x' or 要[7] == '年後':
            return (None, '問的不是哪一刻')
        if 要[7] != '年':
            return _問幾點(要, 事們, 看)
        中 = [f for f in _接前一件([f for f in 事們 if f[0] == '事刻']) if f[3] == 要[3] and f[7] == '年' and (看.原形(f[4]) == 看.原形(要[4]))]
        return (中[0][6], '') if len(中) == 1 else (None, f"{看.叫(要[3])} 哪一年 {要[4]}，{('說了好幾次' if 中 else '沒說')}")

    def 換問句(self, 問句):
        import 詞形
        from 時間速度讀者 import _表
        if (m := re.fullmatch(f"(?i)(?:(?:at )?what time|when) (?:did|does|do|will) (.+?) ({'|'.join([*_表['開始'], *_表['結束']])})((?: [a-z]+)*)\\?", 問句.strip())):
            return [f"{m[1][:1].upper()}{m[1][1:]} {詞形.動詞變化(m[2].lower())['過']}{m[3]} at x AM."]
        m = re.fullmatch('(?i)in (?:what|which) year did (.+?) ([a-z]+)\\?', 問句.strip())
        過 = 詞形.動詞變化(m[2]).get('過') if m else None
        return [f'{m[1][:1].upper()}{m[1][1:]} {過} in the year x.'] if 過 else []

    def 入簿(self, 號, t, 參, 簿):
        pass

def _接前一件(刻們: list) -> list:
    出 = []
    for f in 刻們:
        if _是時間(f[7]):
            if not 出 or 出[-1][3] != f[3] or 出[-1][7] == '年' or ('x' in (出[-1][6], f[6])):
                raise 分不清('過了多久，從哪一件事算起，沒說')
            幾 = _從零點(出[-1]) + F(f[6]) * _幾分鐘(f[7])
            f = [*f[:6], str(幾), '分' if 出[-1][7] in (_無, '分') else '整天的分']
        if f[7] == '年後':
            if not 出 or 出[-1][7] != '年' or 'x' in (出[-1][6], f[6]):
                raise 分不清('幾年後，從哪一件事算起，沒說')
            f = [*f[:6], str(F(出[-1][6]) + F(f[6])), '年']
        出.append(f)
    return 出

def _是時間(字: str) -> bool:
    import 文法部件
    return '時間' in 文法部件.型別(字)

def _是一趟(字: str) -> bool:
    from 事實_做量 import _是一趟 as 是
    return 是(字)

def _隔幾天(甲, 乙):
    from 時間速度讀者 import _表
    甲天, 乙天 = ((性質(f).get('哪天') or '').strip('"').lower() for f in (甲, 乙))
    if not 乙天 or 甲天 == 乙天:
        return 0 if 乙天 else None
    if 乙天 in _表['隔天']:
        return 1
    import 數詞
    if (m := re.fullmatch('(\\S+) days? later', 乙天)) and (幾 := (int(m[1]) if m[1].isdigit() else 數詞.個.get(m[1]))):
        return 幾
    if not 甲天 and 乙天 in _表['星期']:
        return None
    if {甲天, 乙天} <= {*_表['星期']}:
        return (_表['星期'].index(乙天) - _表['星期'].index(甲天)) % 7
    raise 分不清('是不是同一天，看不出來')

def _相減(甲, 乙, 隔天=None) -> tuple:
    if '年' in (甲[7], 乙[7]):
        if 甲[7] != 乙[7]:
            raise 分不清('一頭是哪一年，一頭是幾點')
        差 = F(乙[6]) - F(甲[6])
    else:
        a, b = (_從零點(甲), _從零點(乙))
        if _說了午(甲) != _說了午(乙):
            raise 分不清('幾點，沒說是上午還是下午')
        if 隔天 and (not _說了午(甲)):
            raise 分不清('隔了天，沒說是上午還是下午')
        差 = b - a + 1440 * 隔天 if 隔天 is not None else b - a if not _說了午(甲) or 乙[7] == '整天的分' else (b - a) % 1440
        if 差 < 0 and (not 隔天) and (not _說了午(甲)) and ('整天的分' not in (甲[7], 乙[7])) and (差 + 720 <= 480):
            差 += 720
    if 差 <= 0:
        raise 分不清('結束比開始早，沒說是上午還是下午')
    return ('years' if 甲[7] == '年' else 'minutes', str(差))
