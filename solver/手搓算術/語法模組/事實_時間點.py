# -*- coding: utf-8 -*-
import re
from fractions import Fraction as F
from 事實種類 import 一種, 分不清, 登記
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
        return [參[0]]

    def 點(self, 參):
        return (參[2], 參[3])

    def 問(self, 要, 刻, 今):
        return (f'{刻} - {_生(要[3])}', '') if 要[4] == 'x' else (None, '問的不是幾歲')

    def 入簿(self, 號, t, 參, 簿):
        簿.寫('比較', None, 0, _點名(簿, 號, *self.點(參)), 簿.值(_生(參[0])), '公尺', '差', 簿.值(參[1]))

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

def _幾分(值: str, 單: str):
    值, 午 = (F(值), 單.lower().replace('.', '')[:1])
    return None if not 0 <= 值 < 13 else (值 % 12 + (12 if 午 == 'p' else 0)) * 60

@登記
class 事刻(一種):
    名, 分單複 = ('事刻', False)

    def 可寫(self, 文們):
        return {_無, '起', '止', '年', '年後', *(字 for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 參[0] == 代 else None

    def 整理(self, 事們, 要, 看):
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
            if 要[3] == 主 or (要[3] in 看.提過 and _是一趟(看.叫(要[3]))):
                要 = [*要[:3], 主, *要[4:]]
                出 = [(*刻們, 要[4])]
        新 = []
        for 甲, 乙, 動 in 出:
            新.append((g := ['做量', f'{甲[1]}久', 甲[2], 甲[3], 動, *_相減(甲, 乙)]))
            看.抄來源(甲, g, '持續' if 看.角色(要) == '持續' else '做')
        return ([*事們, *新], 要)

    def 找(self, 要, 事們, 看):
        if 要[6] != 'x' or 要[7] != '年':
            return (None, '問的是幾點，答案還不會寫成鐘面')
        中 = [f for f in _接前一件([f for f in 事們 if f[0] == '事刻']) if f[3] == 要[3] and f[7] == '年' and (看.原形(f[4]) == 看.原形(要[4]))]
        return (中[0][6], '') if len(中) == 1 else (None, f"{看.叫(要[3])} 哪一年 {要[4]}，{('說了好幾次' if 中 else '沒說')}")

    def 換問句(self, 問句):
        import 詞形
        m = re.fullmatch('(?i)in (?:what|which) year did (.+?) ([a-z]+)\\?', 問句.strip())
        過 = 詞形.動詞變化(m[2]).get('過') if m else None
        return [f'{m[1][:1].upper()}{m[1][1:]} {過} in the year x.'] if 過 else []

    def 入簿(self, 號, t, 參, 簿):
        pass

def _接前一件(刻們: list) -> list:
    出 = []
    for f in 刻們:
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

def _相減(甲, 乙) -> tuple:
    if '年' in (甲[7], 乙[7]):
        if 甲[7] != 乙[7]:
            raise 分不清('一頭是哪一年，一頭是幾點')
        差 = F(乙[6]) - F(甲[6])
    else:
        a, b = (_幾分(甲[6], 甲[7]), _幾分(乙[6], 乙[7]))
        if a is None or b is None or (甲[7] == _無) != (乙[7] == _無):
            raise 分不清('幾點，沒說是上午還是下午')
        差 = b - a if 甲[7] == _無 else (b - a) % 1440
    if 差 <= 0:
        raise 分不清('結束比開始早，沒說是上午還是下午')
    return ('years' if 甲[7] == '年' else 'minutes', str(差))
