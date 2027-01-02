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
    if 向 == '同時' and 幾 not in (_無, 'x'):
        import 詞形
        return f'⟨{詞形.動詞原形(str(幾).strip(chr(34))) or 幾}那一刻⟩'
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
    說有多少, 看同問, 分單複, 整句歸我, 看幾個人 = (True, True, False, True, True)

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

    def 補(self, 空, f, 看):
        if 空['缺'] != '人' or 空['原字'].split('@')[0].lower() not in {'their', *__import__('基本.查', fromlist=['用處的字']).用處的字('做事的代名詞')} - {'it'}:
            return None
        們 = list(dict.fromkeys((q for g in 看.帳.事實 if g[0] in _種們 and g[1] != f[1] for p in 登記的[g[0]].誰們(g[3:]) for q in [看.帳.填.get(p, p)])))
        if not 看.角色(f).endswith('合計'):
            if f[0] == '歲數' and f[4] == 'x' and (空['原字'].split('@')[0].lower() in ('they', 'their')) and (len(們) > 1):
                今歲 = {(看.帳.填.get(g[3], g[3]), g[4]) for g in 看.帳.事實 if g[0] == '歲數' and g[1] != f[1] and (g[5] == '現在') and str(g[4]).isdigit() and (not 看.角色(g).endswith('合計'))}
                if {p for p, _ in 今歲} == set(們) and len({v for _, v in 今歲}) == 1:
                    return (們[0], '各人的現在歲數相同')
            return (們[0], '前面說過幾歲的只有這一個') if len(們) == 1 and 們[0] in 看.帳.提過 else None
        return ('+'.join(sorted(們)), '前面說過幾歲的那幾個') if len(們) > 2 and all((p in 看.帳.提過 for p in 們)) else None

    def 旁邊的人(self, 參, 代):
        return [p for p in self.誰們(參) if p != 代][::-1] if 代 in 參 else None

    def 找(self, 要, 事們, 看):
        if (外 := next((f for f in 看.同問 if f[0] not in _種們), None)):
            return (None, f'問的那句還有「{外[0]}」沒用到')
        種, 說過 = (登記的[要[0]], {p for f in 事們 if f[0] in _種們 for p in 登記的[f[0]].誰們(f[3:])})
        if (缺 := next((p for p in 種.誰們(要[3:]) if p not in 說過), None)):
            return (None, f'表上沒有 {看.叫(缺)} 的歲數')
        向, 幾 = 種.點(要[3:])
        if 向 == '現在' and re.search('(?i)\\bthen\\b', next((d['原問句'] for d in __import__('螺旋語').取欄(看.帳.行們, '問法')), '')):
            移 = [f for f in 事們 if f[0] == '週年' and f[4] == '再過' and (f[3] in 種.誰們(要[3:]))]
            if len(移) == 1:
                向, 幾 = (移[0][7], 移[0][8])
            else:
                return (None, '過了幾年沒說')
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
        問 = re.sub('(?i)\\bhow old in years\\b', 'How old', 問)
        問 = re.sub('(?i)\\bage in years\\b', 'age', 問)
        問 = re.sub('(?i)\\bat (?:its|his|her|their) (?:anniversary|birthday) (\\w+(?:[- ]\\w+)? years) later\\b', 'in \\1', 問)
        問 = re.sub('(?i)\\b(?!many\\b)((?:a|an|one|\\d+|\\w+(?:-\\w+)?) (?:years?|decades?|centur(?:y|ies))) from now\\b', 'in \\1', 問)
        import 數詞 as _數詞

        def _展十年(m):
            w = m[1].lower()
            v = 1 if w in {'one', *__import__('基本.查', fromlist=['用處的字']).用處的字('一個')} else int(w) if w.isdigit() else _數詞.整數詞().get(w)
            return f"{v * (10 if m[2].lower().startswith('decade') else 100)} years" if v else m[0]
        問 = re.sub('(?i)\\b(a|an|one|\\d+|[a-z]+(?:-[a-z]+)?) (decades?|centur(?:y|ies))\\b', _展十年, 問)
        if (m := re.fullmatch('(?i)(.+?), how old (will|was|is) (.+?)(?: be)?\\?', 問)):
            return [f"{大(m[3])} {('will be' if m[2].lower() == 'will' else m[2].lower())} x years old {小(m[1])}."]
        if (m := re.fullmatch('(?i)how old (was|is) ((?:(?:the|his|her|my) )?[a-z]+) (when .+?)\\?', 問)):
            return [f'{大(m[2])} {m[1].lower()} x years old {m[3]}.']
        if (m := re.fullmatch('(?i)how old will (.+?) be (then|in .+?|.+(?:from now|later))\\?', 問)):
            if m[2].lower() == 'then':
                return [f'{大(m[1])} is x years old.']
            return [f'{大(m[1])} will be x years old {m[2]}.']
        if (m := (re.fullmatch("(?i)what (is|was|will be) (?:(.+?)'s|(his|her|its|their)) (?:current |present )?age( .+?)?\\?", 問) or re.fullmatch("(?i)what (will) (?:(.+?)'s|(his|her|its|their)) age be( .+?)?\\?", 問))):
            誰 = m[2] or {'his': 'he', 'her': 'she', 'its': 'it', 'their': 'they'}[m[3].lower()]
            if 誰 == 'they' and (m[4] or '').strip().lower() == 'then':
                return ['They are x years old.']
            if 誰 == 'they':
                助 = {'is': 'are', 'was': 'were'}.get(m[1].lower(), 'will be')
                return [f"They {助} x years old{m[4] or ''}."]
            if (m[4] or '').strip().lower() == 'then':
                return [f'{大(誰)} is x years old.']
            return [f"{大(誰)} {('will be' if m[1].lower().startswith('will') else m[1].lower())} x years old{m[4] or ''}."]
        if (m := re.fullmatch('(?i)what (is|was|will be|will) (?:the (?:sum|total) of their ages|their (?:combined|total) ages?)(?: be)?( .+?)?\\?', 問)):
            return [f"They {('will be' if m[1].lower().startswith('will') else 'were' if m[1].lower() == 'was' else 'are')} x years old in total{m[2] or ''}."]
        問 = re.sub('(?i)(?<=anniversary) of (?:its |being )[a-z]+(?=\\?)', '', 問)
        問 = re.sub('(?i)^how many years has (.+?) been (?:open|around|there|in business)\\?$', 'How old is \\1?', 問)
        if (m := (re.fullmatch('(?i)how old is (.+?)\\?', 問) if 問 != 問句.strip() else None)):
            return [f'{大(m[1])} is x years old.']
        if (m := re.fullmatch('(?i)(?:in|after) how many (?:more )?years will (?:the (?:sum|total) of their ages|their (?:combined|total) ages?) be (\\d+)\\?', 問)):
            return [f'After x years they will be {m[1]} years old in total.']
        if (m := re.fullmatch('(?i)(?:(?:in|after) )?how many (?:more )?years(?: (?:from now|from today|in the future|into the future|later))? will (?P<誰>.+?) (?P<動>be|turn|reach|celebrate|mark|have) (?P<餘>.+?)\\?', 問)) or (m := re.fullmatch('(?i)how many (?:more )?years(?: (?:are there|is it|will it be|are left|remain))? (?:until|till|before) (?:(?P<誰>.+?) (?P<動>is|turns|reaches|celebrates|marks) )?(?P<餘>.+?)\\?', 問)):
            滿 = re.search('\\d(?:st|nd|rd|th) (?:anniversary|birthday)$', m['餘'])
            if 滿 or (m['誰'] and re.match('\\d', m['餘'])):
                return [f"After x years it will be {m['餘']}." if 滿 else f"After x years {m['誰']} will be {m['餘']}."]
        if (m := re.fullmatch('(?i)(?:in|after) how many years will (.+?) be (.+?)\\?', 問)):
            return [f'After x years {m[1]} will be {m[2]}.']
        if (m := re.fullmatch('(?i)in (?:what|which) year (was|will) (.+?)(?: be)? (\\d.*?|(?:\\w+ times|twice|half) as old as .+?)\\?', 問)):
            return [f"{大(m[2])} {('will be' if m[1].lower() == 'will' else 'was')} {m[3]} in the year x."]
        if (m := re.fullmatch('(?i)how many years ago was (.+?) (\\d+(?:.*? years old)?|(?:\\w+ times|twice|half) as old as .+?)\\?', 問)):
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

    def 找(self, 要, 事們, 看):
        做 = lambda f: {看.原形(字) for 格, _, 字 in 看.文們(f) if 格 == '依'}
        if 做(要) and (not any((f[0] == '出生' and f[3] == 要[3] and 做(f) & 做(要) for f in 事們))):
            return (None, 題目沒說('那件事是幾年前做的，沒說'))
        return super().找(要, 事們, 看)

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

@登記
class 週年(_歲數類):
    名 = '週年'

    def 可寫(self, 文們):
        return super().可寫(文們) | {'前', '後', '再過'}

    def 誰們(self, 參):
        return [參[0]]

    def 點(self, 參):
        return (參[4], 參[5])

    def 問(self, 要, 刻, 今):
        return (None, '問的不是還要幾年')

    def 入簿(self, 號, t, 參, 簿):
        if 參[1] == '再過':
            return
        滿 = F(參[1]) + (0 if 參[2] == _無 else F(參[3]) * (-1 if 參[2] == '前' else 1))
        簿.寫('比較', None, 0, _點名(簿, 號, *self.點(參)), 簿.值(_生(參[0])), '公尺', '差', 滿)
登記的 = {'歲數': 歲數(), '歲數比': 歲數比(), '出生': 出生(), '週年': 週年()}
_種們 = tuple(登記的)

def 說誰幾歲(f) -> list:
    return list(登記的[f[0]].誰們(f[3:])) if f[0] in _種們 else []

def _照寫的(f: list) -> list:
    return [*f[:7], f[7].strip('"'), *f[8:]] if f[0] == '事刻' else f

def _整天的鐘(事們: list) -> list:
    刻們 = [f for f in 事們 if f[0] == '事刻' and 'x' not in f]
    數們 = [F(f[6]) for f in 刻們 if f[7] == _無]
    if not 數們 or max(數們) < 13 or max(數們) >= 24 or (len(數們) != len([f for f in 刻們 if f[7] != '年'])) or (數們 != sorted(數們)):
        return 事們
    return [[*f[:6], str(F(f[6]) * 60), '整天的分', *f[8:]] if f in 刻們 and f[7] == _無 else f for f in 事們]

def _從零點(f):
    if f[7] in ('分', '整天的分'):
        return F(f[6])
    if f[7].lower() in ('noon', 'midday', 'midnight'):
        return F(__import__('事實表句型').時刻分(f[7]))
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
    式, 分, 知 = _哪一刻(要, 事們, 看)
    return 照鐘面答(式, 分, _說了午(知), 看) if 式 else (None, 分)

def _晚早(要, 事們, 看):
    全 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if f[1] != 要[1] and f not in 看.同問]
    刻們 = [f for f in 全 if f[0] == '事刻' and 'x' not in f and (f[3] == 要[3])]
    from 基本.查 import 用處的字
    預定標記 = 用處的字('說好的時候')
    預定 = [f for f in 刻們 if any((字.lower() in 預定標記 for 格, _, 字 in 看.文們(f) if 格 == '依'))]
    實際 = [f for f in 刻們 if f not in 預定]
    if len(預定) != 1 or len(實際) != 1:
        return (None, 題目沒說(f'{看.叫(要[3])} 原定與實際幾點，沒說清楚'))
    偏 = next((字.lower() for 格, _, 字 in 看.文們(要) if 格 == '依' and 字.lower() in ('late', 'early')), '')
    if not 偏:
        return (None, 題目沒說('問的是早到還是晚到，沒說'))
    甲, 乙 = (_照寫的(預定[0]), _照寫的(實際[0])) if 偏 == 'late' else (_照寫的(實際[0]), _照寫的(預定[0]))
    try:
        單, 差 = _相減(甲, 乙, _隔幾天(甲, 乙))
    except 分不清 as e:
        return (None, str(e))
    return (f'({差}) / ({_幾分鐘(要[6].strip(chr(34)))})', '') if 單 == 'minutes' else (None, '一頭是哪一年，問的是幾分鐘')

def _離那一點(要, 事們, 看) -> tuple:
    點 = [f for f in map(_照寫的, 看.同問) if f[0] == '事刻' and f[3] == '外']
    if len(點) != 1 or len(看.同問) != 1:
        return (None, '問的那句還有別的沒用到')
    動 = next((字 for 格, _, 字 in 看.文們(要) if 格 == '依'), '')
    事們 = [f for f in 事們 if f[1] != 點[0][1]]
    式, 分, 知 = _哪一刻(['事刻', *要[1:4], 動, 要[4], 'x', _無], [_照寫的(f) for f in 事們], 看)
    if not 式:
        return (None, 分)
    if _說了午(知) != _說了午(點[0]):
        return (None, 題目沒說('上午還是下午，沒說'))
    基, 圈 = (_從零點(點[0]), 1440 if _說了午(知) else 720)
    晚 = '-' not in str(要[7])
    差 = 分 - 基 if 晚 else 基 - 分
    補 = 差 % 圈 - 差
    return (f'({式} - {基} + {補}) / ({_幾分鐘(要[6].strip(chr(34)))})' if 晚 else f'({基} - ({式}) + {補}) / ({_幾分鐘(要[6].strip(chr(34)))})', '')

def _哪一刻(要, 事們, 看) -> tuple:
    刻們 = [f for f in _接前一件([f for f in 事們 if f[0] == '事刻']) if f[3] == 要[3]]
    if len({f[7] == '年' for f in 刻們}) != 1 or 刻們[0][7] == '年':
        return (None, f'{看.叫(要[3])} 幾點，沒說', None)
    同 = [f for f in 刻們 if 看.原形(f[4]) == 看.原形(要[4])] or [f for f in 刻們 if f[5] == 要[5] != '刻']
    另 = [f for f in 刻們 if f[5] != 要[5]]
    if len(同) > 1 or (not 同 and (len(另) != 1 or 要[5] == '刻')):
        return (None, f'{看.叫(要[3])} {要[4]} 是哪一刻，沒說清楚' if 要[5] == '刻' else f'{看.叫(要[3])} 說了好幾個時候', None)
    做的 = [f for f in 事們 if f[0] == '做量' and _是時間(f[5])]
    if 同:
        知, 式, 分 = (同[0], str(_從零點(同[0])), _從零點(同[0]))
    else:
        知 = 另[0]
        if not 做的 or any((f[6] == 'x' for f in 做的)) or (not (len(做的) == 1 and _就是這段(做的[0], 知, 要, 看) or _一段接一段(做的, 知, 要, 看))):
            if 做的 and 要[5] == '止' and all((f[3] == 要[3] for f in 做的)) and (看.角色(做的[-1]).split('·')[0] == '停'):
                return (None, 題目沒說('最後是停著，後來又走多久沒說'), None)
            return (None, '從頭到尾多久，沒說清楚', None)
        久 = ' + '.join((f'{f[6]} * {_幾分鐘(f[5])}' for f in 做的))
        久 = f'({久})' if len(做的) > 1 else 久
        式 = f'{_從零點(知)} + {久}' if 要[5] == '止' else f'{_從零點(知)} + 1440 - {久}'
        一共 = sum((F(str(f[6])) * _幾分鐘(f[5]) for f in 做的))
        分 = _從零點(知) + 一共 if 要[5] == '止' else _從零點(知) + 1440 - 一共
    return (式, 分, 知)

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
    from 時間速度讀者 import 說多久
    if 看.原形(知[4]) in ('start', 'begin') and 看.原形(str(要[4])) in ('finish', 'end', 'stop') and (看.角色(做).split('·')[0] not in ('停', '其中停', '連停')):
        return True
    return 說多久(動) or (動 == 'run' and 做[3] in 看.提過 and (看.提過[做[3]].類 not in ('人', '動物', '組織'))) or (走 and _是走(做[4])) or any((格 == '依' and 看.原形(字) == 動 and (字 != 知[4]) for 格, _, 字 in 看.文們(知)))

@登記
class 事刻(一種):
    倒著補 = False
    名, 分單複, 也問 = ('事刻', False, ('做量',))

    def 變成(self, f, 看):
        from 概念.一趟 import 是停
        if _是時間(f[7]) and re.fullmatch('\\d+(?:[./]\\d+)?', str(f[6])) and 是停(看.原形(f[4]), 'v'):
            前 = []
            for g in 看.帳.事實:
                if g[1] == f[1]:
                    break
                g = 看.換(g, 看.帳.填)
                if g[0] in ('做量', '做率', '事刻') and g[3] == f[3]:
                    前.append(g)
            if 前 and 前[-1][0] == '做率' and (not any((g[0] != '做率' for g in 前))) and (str(前[-1][7]) != 'x'):
                做 = ['做量', f'{f[1]}久', f[2], f[3], 前[-1][4], f[7], str(f[6])]
                看.抄來源(f, 做, '做')
                return [做]
        return super().變成(f, 看)

    def 算用到(self, 字, 問句, 要):
        return _說怎麼寫(字, 問句)

    def 可寫(self, 文們):
        return {_無, '起', '止', '刻', '現', '鐘', '年', '年後', *(字 for 格, _, 字 in 文們 if 格 == '依')}

    def 旁邊的人(self, 參, 代):
        return [] if 參[0] == 代 else None

    def 用得到同問(self, 要, 同問, 看):
        return 要[0] == '事刻' and all((f[0] == '鐘差' for f in 同問))

    def 整理(self, 事們, 要, 看):
        事們, 要 = (_整天的鐘([_照寫的(f) for f in 事們]), _照寫的(要))
        if 看.__dict__.setdefault('事刻排過', False):
            return (事們, 要)
        看.事刻排過 = True
        現們, 事們 = ([f for f in 事們 if f[0] == '事刻' and f[5] == '現'], [f for f in 事們 if f[0] != '事刻' or f[5] not in ('現', '鐘') or 要[0] == '刻差' or (f[5] == '現' and 要[0] == '鐘差')])
        if 現們:
            if (離 := _離現在多久(現們, 事們, 要, 看)):
                return ([*(f for f in 事們 if f[0] != '做量' or f[3] != 離[3] or (not _是時間(f[5]))), 離], 要)
        事們 = _頭尾(事們, 要, 看)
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
            停們 = [f for f in 做時 if f[3] == 甲[3] and 看.角色(f).split('·')[0] == '停' and ('接著' not in 看.角色(f).split('·')) and ('x' not in f)] if 單 == 'minutes' and (not _是停(看.原形(動), 'v')) and (看.原形(str(要[4])) != 'be') else []
            if 問時 and 要[3] == 甲[3] and (not 停們) and any((f[0] == '做' and 看.帳.填.get(f[3], f[3]) == 甲[3] and _是停(看.原形(str(f[4])), 'v') and any((格 == '誰' and 位 == 0 for 格, 位, _ in 看.文們(f))) for f in 看.帳.事實)):
                raise 分不清(題目沒說('休息了多久，沒說'))
            if 停們:
                全 = F(久)
                久 = str(全 - sum((F(str(f[6])) * _幾分鐘(f[5]) for f in 停們)))
                if F(久) <= 0:
                    raise 分不清('停的比從頭到尾還久')
                看.各份 = [*getattr(看, '各份', []), str(全 / 60), str(全), 久]
            天 = [f for f in 做時 if f[1].split('.')[0] == 甲[1].split('.')[0] and f[3:5] == 甲[3:5] and (str(f[5]).removesuffix('s') == 'day')]
            if 單 == 'minutes' and len(天) == 1 and (not 停們) and str(天[0][6]).isdigit():
                看.各份 = [*getattr(看, '各份', []), str(F(久) / 60 + int(天[0][6]) * 24), str(F(久) / 60), 久]
                久, 事們 = (str(F(久) * int(天[0][6])), [f for f in 事們 if f is not 天[0]])
            新.append((g := ['做量', f'{甲[1]}久', 甲[2], 甲[3], 動, 單, 久]))
            看.抄來源(甲, g, '持續' if 看.角色(要) == '持續' else '停' if _是停(看.原形(動), 'v') else '做')
        有了 = {(g[1], g[3]) for g in 新}
        return ([*(f for f in 事們 if f[0] != '做量' or (f[1], f[3]) not in 有了), *新], 要)

    def 找(self, 要, 事們, 看):
        if 要[6] != 'x' or 要[7] == '年後':
            return (None, '問的不是哪一刻')
        if _是時間(要[7]) and any((f[0] == '事刻' for f in 事們)):
            刻們 = _接前一件([f for f in 事們 if f[0] == '事刻'])
            這 = [f for f in 刻們 if f[3] == 要[3] and f[5] == 要[5]]
            前 = [f for f in 刻們 if f not in 這]
            if len(刻們) != 2 or len(這) != 1 or 刻們[1] != 這[0]:
                return (None, '比哪一件晚，沒說清楚')
            單, 久 = _相減(前[0], 這[0], _隔幾天(前[0], 這[0]))
            return (f'({久}) / ({_幾分鐘(要[7])})', '') if 單 == 'minutes' else (None, '問的是隔幾年')
        if 要[7] != '年':
            return _問幾點(要, 事們, 看)
        中 = [f for f in _接前一件([f for f in 事們 if f[0] == '事刻']) if f[3] == 要[3] and f[7] == '年' and (看.原形(f[4]) == 看.原形(要[4]))]
        return (中[0][6], '') if len(中) == 1 else (None, f"{看.叫(要[3])} 哪一年 {要[4]}，{('說了好幾次' if 中 else '沒說')}")

    def 換問句(self, 問句):
        from 概念 import 時刻和編號
        if (換 := 時刻和編號.問多久(問句)):
            return 換
        import 詞形
        from 時間速度讀者 import _表
        if (m := re.fullmatch(f"(?i)(?:(?:at )?what time|when) (?:did|does|do|will) (.+?) ({'|'.join([*_表['開始'], *_表['結束']])})((?: [a-z]+)*)\\?", 問句.strip())):
            return [f"{m[1][:1].upper()}{m[1][1:]} {詞形.動詞變化(m[2].lower())['過']}{m[3]} at x AM."]
        m = re.fullmatch('(?i)in (?:what|which) year did (.+?) ([a-z]+)\\?', 問句.strip())
        過 = 詞形.動詞變化(m[2]).get('過') if m else None
        return [f'{m[1][:1].upper()}{m[1][1:]} {過} in the year x.'] if 過 else []

    def 入簿(self, 號, t, 參, 簿):
        pass

def _離現在多久(現們, 事們, 要, 看):
    那 = [f for f in 事們 if f[0] == '事刻' and f[3] == 要[3] and (f[5] in ('刻', '起', '止')) and (看.原形(f[4]) == 看.原形(str(要[4])))] if 要[0] == '做量' and 要[6] == 'x' and _是時間(要[5]) else []
    加 = F(0)
    if len(現們) == 1 and (not 那) and (要[0] == '做量') and (要[6] == 'x') and _是時間(要[5]):
        那, 加 = _另一頭(事們, 要, 看)
    if len(現們) != 1 or len(那) != 1:
        return None
    if 加 and [str(x).strip('.') for x in 現們[0][6:8]] == [str(x).strip('.') for x in 那[0][6:8]]:
        單, 久 = ('minutes', '0')
    else:
        單, 久 = _相減([*現們[0][:5], '起', *現們[0][6:]], [*那[0][:5], '止', *那[0][6:]])
    if 加:
        if 單 != 'minutes':
            return None
        已 = F(久) - 1440 if 加 > 0 and F(久) > 720 else F(久)
        if 已 + 加 <= 0:
            raise 分不清('照說的時間早就結束了')
        久 = str(已 + 加)
    新 = ['做量', f'{那[0][1]}離', 那[0][2], 那[0][3], 要[4], 單, 久]
    看.抄來源(那[0], 新, 看.角色(要) if 看.角色(要) in ('持續', '過了') else '做')
    return 新

def _另一頭(事們, 要, 看) -> tuple:
    import 載入
    表 = 載入.表('時間速度讀者.json')
    端 = '止' if 看.原形(str(要[4])) in 表['結束'] else '起' if 看.原形(str(要[4])) in 表['開始'] else ''
    刻們 = [f for f in 事們 if f[0] == '事刻' and f[3] == 要[3]]
    做的 = [f for f in 事們 if f[0] == '做量' and _是時間(f[5]) and (f[6] != 'x')]
    if not 端 or len(刻們) != 1 or {刻們[0][5], 端} != {'起', '止'} or (len(做的) != 1) or (not _就是這段(做的[0], 刻們[0], 要, 看)):
        return ([], F(0))
    return (刻們, F(str(做的[0][6])) * _幾分鐘(做的[0][5]) * (1 if 端 == '止' else -1))

def _頭尾(事們, 要, 看) -> list:
    刻們 = [f for f in 事們 if f[0] == '事刻']
    問多久 = 要[0] == '做量' and 要[6] == 'x' and _是時間(要[5])
    他的 = [f for f in 刻們 if f[3] == 要[3]]
    if 問多久 and len(他的) == 2 and (看.角色(要) != '持續') and (看.原形(str(要[4])) == 'be'):
        from 概念.時刻和編號 import 字們
        問的 = {字 for 格, _, 字 in 看.文們(要) if 格 == '依' and 字 not in (要[4], 要[5])}
        走了 = 看.原形(str(他的[0][4])) in 字們('離開的動作') and (not 問的 & 字們('不在的樣子'))
        if 問的 and 走了 or (他的[0][5] == '刻' and (not 問的 & {字 for 格, _, 字 in 看.文們(他的[0]) if 格 == '依'})):
            raise 分不清('什麼時候變成那個樣子，沒說')
    if not any((f[5] == '刻' for f in 刻們)):
        return 事們
    if not 問多久 or len(他的) != 2 or 看.原形(str(要[4])) not in ('be', 'last', 'take', 'stay') or (他的[0][5] == '止') or (他的[1][5] == '起'):
        if 問多久 and len(他的) > 1:
            raise 分不清('從哪一刻到哪一刻算在做這件事，沒說')
        return 事們
    換 = {id(他的[0]): '起', id(他的[1]): '止'}
    return [[*f[:5], 換[id(f)], *f[6:]] if id(f) in 換 else f for f in 事們]

def 照鐘面答(式: str, 分, 說午: bool, 看) -> tuple:
    問 = set(看.問法)
    if '只要幾分' in 問:
        return (f'({式}) - {int(分) // 60 * 60}', '')
    if '只要幾點' in 問 or '二十四小時' in 問:
        if '二十四小時' in 問 and (not 說午):
            return (None, 題目沒說('上午還是下午，沒說'))
        時 = int(分) // 60 % 24
        return (str(時 if '二十四小時' in 問 else 時 % 12 or 12), '') if '只要幾點' in 問 else (None, '24 小時的寫法還不會')
    看.時點 = 說午
    return (式, '')

def _那幾次(件: str, 修: list, 全: list, 看) -> list:
    import 詞形
    同 = lambda 甲, 乙: 看.原形(甲) == 看.原形(乙) or 詞形.同幹(甲, 乙)

    def 對(f):
        誰 = 看.叫(f[3]).lower().split()
        事 = [w.lower() for 格, _, w in 看.文們(f) if 格 == '依']
        return any((同(件, w) for w in (f[4].lower(), *誰, *事))) and all((any((同(m, w) for w in (*誰, *事))) for m in 修))
    return [f for f in map(_照寫的, 全) if f[0] == '事刻' and 'x' not in f and (f[5] in ('起', '止', '刻')) and 對(f)]

def _第幾次(字: list, 全: list, 看) -> list:
    import 數詞
    if len(字) < 2 or 字[0] not in 數詞.第幾:
        return []
    們 = _那幾次(字[-1], 字[1:-1], 全, 看)
    return 們[數詞.第幾[字[0]] - 1:][:1] if [_從零點(f) for f in 們] == sorted({_從零點(f) for f in 們}) else []

def _兩次隔多久(名: list, 全: list, 要, 看):
    件, *修 = 名
    們 = _那幾次(件, 修, 全, 看)
    if len(們) != 2:
        return (None, 題目沒說(f'{件} 不是剛好說了兩個時候'))
    單, 久 = _相減(*們, _隔幾天(*們))
    return (f'({久}) / ({_幾分鐘(要[6].strip(chr(34)))})', '') if 單 == 'minutes' else (None, '一頭是哪一年，問的是幾分鐘')

def _說怎麼寫(字, 問句) -> bool:
    return 字 in ('24', '12') and bool(re.search(f'(?i)\\b{字}[- ]hour (?:clock|format|time)', 問句))

@登記
class 鐘差(一種):
    名, 看同問, 也問 = ('鐘差', True, ('事刻',))
    倒著補 = False

    def 可寫(self, 文們):
        return {_無, '外', '起', '止', '刻', '-x'}

    def 接手(self, 要, 事們, 看):
        全 = [f for f in 看.帳.事實 if f[1] != 要[1]]
        if 要[0] == self.名:
            return True
        return 要[0] == '事刻' and 要[6] == 'x' and (要[5] in ('現', '鐘') or any((f[0] == self.名 and f[3] == 要[3] and (f[4] != _無) for f in 全)))

    def 算用到(self, 字, 問句, 要):
        return _說怎麼寫(字, 問句) or (字.lower() in ('two', '2') and 要[0] == self.名 and (要[3] == 要[5] == _無))

    def 用得到同問(self, 要, 同問, 看):
        return 要[0] == '事刻' and all((f[0] == self.名 for f in 同問)) or (要[0] == self.名 and 看.角色(要).endswith('離那一點'))

    def 找(self, 要, 事們, 看):
        if 看.角色(要).endswith('離那一點'):
            return _離那一點(要, 事們, 看)
        if 看.角色(要).endswith('晚早'):
            return _晚早(要, 事們, 看)
        全 = [看.換(f, 看.帳.填) for f in 看.帳.事實 if f[1] != 要[1] and f not in 看.同問]
        if 要[0] == self.名 and 看.角色(要).endswith('兩個') and (not any((f[0] == self.名 or (f[0] == '事刻' and f[5] == '鐘') for f in 全))):
            return _兩次隔多久([w.lower() for 格, _, w in 看.文們(要) if 格 == '依' and (not re.fullmatch('(?i)two|2', w))], 全, 要, 看)
        知, 邊 = ({}, [])
        件們 = {f[3] for f in 全 if f[0] in ('事刻', self.名) and '起' in (f[5] if f[0] == '事刻' else f[4]) and (f[3] != _無)}
        過了 = [f for f in 全 if f[0] == self.名 and (f[3], f[4], f[5]) == (_無, '起', '外')]
        if len(過了) > 1 or (過了 and len(件們) > 1):
            return (None, 題目沒說('從什麼時候過了這麼久，沒說清楚'))
        if 過了 and 件們:
            全 = [f if f not in 過了 else [*f[:3], *件們, *f[4:]] for f in 全]
        elif 過了 and (要[0] != '事刻' or 要[5] not in ('現', '鐘')):
            return (None, 題目沒說('從什麼時候過了這麼久，沒說清楚'))
        else:
            全 = [f for f in 全 if f not in 過了]
        點 = lambda 誰, 端: (誰, 端 if 端 in ('起', '止') else _無)
        for f in map(_照寫的, 全):
            if f[0] == '事刻' and 'x' not in f and (f[5] in ('現', '鐘', '起', '止', '刻')):
                知.setdefault(點(f[3], f[5]), []).append(f)
            elif f[0] == self.名 and 'x' not in str(f[7]):
                邊.append((點(f[3], f[4]), 點(f[5], _無), F(str(f[7])) * _幾分鐘(f[6].strip('"'))))
        說午 = {_說了午(f) for 們 in 知.values() for f in 們}
        if len(說午) != 1:
            return (None, '幾點，沒說' if not 說午 else '有的說了上午下午，有的沒說')
        if any((len({_從零點(f) for f in 們}) > 1 for 們 in 知.values())):
            return (None, '同一個鐘說了兩個時候')
        多 = sum((F(str(f[7])) * _幾分鐘(f[6].strip('"')) for f in 看.同問 if f[0] == self.名), F(0))
        多 -= sum((F(str(f[7])) * _幾分鐘(f[6].strip('"')) for f in 過了 if not 件們), F(0))

        def 走到(從):
            到, 等 = ({從: F(0)}, [從])
            while 等:
                這 = 等.pop()
                for 甲, 乙, 差 in 邊:
                    for x, y, d in ((甲, 乙, 差), (乙, 甲, -差)):
                        if y == 這 and x not in 到:
                            到[x] = 到[這] + d
                            等.append(x)
            return 到

        def 幾分(這):
            出 = {(_從零點(們[0]) + 走到(k)[這]) % (1440 if True in 說午 else 720) for k, 們 in 知.items() if 這 in 走到(k)}
            return 出.pop() if len(出) == 1 else None
        if 要[0] == self.名 and 要[3] == 要[5] == _無:
            兩 = {k for k in [*知, *(x for a, b, _ in 邊 for x in (a, b))] if k[0] != '外'}
            if len(兩) != 2 or 看.同問 or any((幾分(k) is None for k in 兩)):
                return (None, 題目沒說('是哪兩個的時候，沒說清楚'))
            a, b = sorted((幾分(k) for k in 兩))
            return (f'({b - a}) / ({_幾分鐘(要[6].strip(chr(34)))})', '')
        if 要[0] == self.名:
            甲, 乙 = (點(要[3], 要[4]), 點(要[5], _無))
            if 看.同問 or None in ((a := 幾分(甲)), (b := 幾分(乙))):
                return (None, 題目沒說(f'{看.叫(要[3])} 幾點，或跟誰比，沒說'))
            差 = a - b if str(要[7]) == 'x' else b - a
            if 差 <= 0:
                return (None, '問的跟說的方向相反，或跨過半夜，看不出來')
            return (f'({差}) / ({_幾分鐘(要[6].strip(chr(34)))})', '')
        這 = 點(要[3], 要[5])
        值 = 幾分(這)
        if 值 is None:
            return (None, 題目沒說(f'{看.叫(要[3])} 幾點，沒說'))
        return 照鐘面答(f'{值} + 1440 + ({多})', 值 + 1440 + 多, True in 說午, 看)

    def 有得問(self, 行們):
        import 看表
        return any((f[0] in (self.名, '事刻') for f in 看表.事實們(行們)))

    def 換問句(self, 問句):
        from 概念 import 時刻和編號
        return 時刻和編號.問鐘面(問句)

    def 入簿(self, 號, t, 參, 簿):
        pass

@登記
class 刻差(一種):
    名 = '刻差'

    def 可寫(self, 文們):
        return {'起', '止', '現', '外', _無}

    def 接手(self, 要, 事們, 看):
        return 要[0] == self.名

    def 找(self, 要, 事們, 看):
        刻們 = _接前一件([_照寫的(f) for f in 事們 if f[0] == '事刻' and 'x' not in f])
        if not 刻們 and (連 := _連續段經過(要, 事們, 看)) is not None:
            return 連
        if not 刻們 and (要[3] == '起' or 看.叫(要[4]).lower() == 'start') and (要[5] == '止' or 看.叫(要[6]).lower() in ('end', 'trip', 'journey', 'wait')):
            import 詞形
            from 概念.一趟 import 是停
            from 事實_做量 import 配趟, 段名
            if any((是停(w, 'v') for w in 看.沒說多少的動作())):
                return (None, 題目沒說('停了多久，沒說'))
            趟查 = 配趟(事們, 看.角色)
            有停 = any((t.類 == '停' or any((是停(詞形.動詞原形(w.lower()) or w.lower(), 'v') for w in t.動)) for t in 趟查))
            止名 = 看.叫(要[6]).lower()
            if not 有停 and (是停(止名, 'n') or any((是停(詞形.動詞原形(w) or w, 'v') for x in 看.帳.行們 if x.startswith(('拆｜', '不懂｜')) for w in re.findall('[a-z]+', x.lower())))):
                return (None, 題目沒說('停了多久，沒說'))
            趟們 = [t for t in 趟查 if t.類 in ('走', '做', '停', '事')]
            if 趟們 and len({t.主 for t in 趟們}) == 1 and all(('時' in t.量 or (t.速 is not None and '長' in t.量) for t in 趟們)):
                時 = ' + '.join((段名(t, '時') for t in 趟們))
                return (f'({時}) / ({_幾分鐘(要[7])})', '')
        兩頭 = []
        做 = {看.原形(字) for 格, _, 字 in 看.文們(要) if 格 == '依'} if 看.角色(要) == '多久以前' else set()
        for 端, 誰 in (要[3:5], 要[5:7]):
            字 = {*看.叫(誰).lower().split()}
            中 = [f for f in 刻們 if (f[3] == 誰 or 字 <= {*看.叫(f[3]).lower().split()}) and (端 == _無 or f[5] == 端)]
            中 = [f for f in 中 if 誰 == '外' or not 做 or 看.原形(f[4]) in 做]
            if 端 == _無 and len(中) > 1:
                中 = [f for f in 中 if f[5] == ('止' if not 兩頭 else '起')]
            中 = 中 or _第幾次(看.叫(誰).lower().split(), 事們, 看)
            if len(中) != 1:
                return (None, 題目沒說(f"{看.叫(誰).replace('外', '現在')} 是幾點，沒說") if not 中 else f'{看.叫(誰)} 說了好幾個時候')
            兩頭.append(中[0])
        單, 久 = _相減(*兩頭, _隔幾天(*兩頭))
        return (f'({久}) / ({_幾分鐘(要[7])})', '') if 單 == 'minutes' else (None, '一頭是哪一年，問的是幾分鐘')

def _接前一件(刻們: list) -> list:
    出 = []
    for f in 刻們:
        if _是時間(f[7]) and (not _月號(f[7])):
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

def _月號(字: str) -> int:
    import calendar
    w = str(字).strip('"').strip().lower()
    return next((i for i in range(1, 13) if calendar.month_name[i].lower() == w), 0)

def _相減(甲, 乙, 隔天=None) -> tuple:
    m1, m2 = (_月號(甲[7]), _月號(乙[7]))
    if m1 or m2:
        import calendar
        from datetime import date
        if not (m1 and m2) or not str(甲[6]).isdigit() or (not str(乙[6]).isdigit()):
            raise 分不清('日期起迄不完整')
        d1, d2 = (int(甲[6]), int(乙[6]))
        if not 1 <= d1 <= calendar.monthrange(2023, m1)[1] or not 1 <= d2 <= calendar.monthrange(2023, m2)[1]:
            raise 分不清('日期超出該月天數或未給年份無法判定閏日')
        y2 = 2024 if m1 == 12 and m2 == 1 else 2023
        dt1, dt2 = (date(2023, m1, d1), date(y2, m2, d2))
        if dt2 < dt1:
            raise 分不清('結束日期比開始日期早')
        if dt1 <= date(2023, 2, 28) and dt2 >= date(2023, 3, 1):
            raise 分不清('跨過二月底未給年份，無法判定是否閏年')
        return ('days', str((dt2 - dt1).days + 1))
    if '年' in (甲[7], 乙[7]):
        if 甲[7] != 乙[7]:
            raise 分不清('一頭是哪一年，一頭是幾點')
        差 = F(乙[6]) - F(甲[6])
    else:
        a, b = (_從零點(甲), _從零點(乙))
        if _說了午(甲) != _說了午(乙):
            if 隔天 or '整天的分' in (甲[7], 乙[7]) or (not 0 < (b - a) % 720 <= 480):
                raise 分不清('幾點，沒說是上午還是下午')
            return ('minutes', str((b - a) % 720))
        if 隔天 and (not _說了午(甲)):
            raise 分不清('隔了天，沒說是上午還是下午')
        差 = b - a + 1440 * 隔天 if 隔天 is not None else b - a if not _說了午(甲) or 乙[7] == '整天的分' else (b - a) % 1440
        if 差 < 0 and (not 隔天) and (not _說了午(甲)) and ('整天的分' not in (甲[7], 乙[7])) and (差 + 720 <= 480):
            差 += 720
    if 差 <= 0:
        raise 分不清('結束比開始早，沒說是上午還是下午')
    return ('years' if 甲[7] == '年' else 'minutes', str(差))

def _對上段(字: str, t, 事們, 看) -> bool:
    import 詞形
    if 字 in ('trip', 'journey'):
        return True
    根們 = {字, 詞形.動詞原形(字) or 字, 詞形.幹(字) or 字}
    動原 = {看.原形(w) for w in t.動}
    if 根們 & 動原:
        return True
    return any((字 in str(f[5]).lower().split('·') or any((g in 看.原形(w) for _, _, w in 看.文們(f) for g in 根們)) for f in 事們 if f[1] in t.哪幾筆))

def _連續段經過(要, 事們, 看):
    if 看.角色(要) != '隔多久' or 看.同問 or '外' in (要[4], 要[6]):
        return None
    if not any((f[0] in ('做量', '做率') for f in 事們)):
        return None
    import 詞形
    from 事實_做量 import 配趟, 段名 as _名
    from 時間速度讀者 import 端 as 哪端
    趟們 = 配趟(事們, 看.角色)
    if not 趟們 or any((t.類 not in ('走', '做', '停') or t.加 or t.比 or t.差 or t.一起做 or t.合組 for t in 趟們)):
        return None
    主們 = {t.主 for t in 趟們 if t.主 and t.主 != _無}
    if len(主們) != 1:
        return (None, '不同主體的段落不能合算經過時間')
    甲端, 甲, 乙端, 乙 = (要[3], 要[4], 要[5], 要[6])
    甲字, 乙字 = (看.叫(甲).lower().strip('"'), 看.叫(乙).lower().strip('"'))
    甲端點 = 甲端 if 甲端 in ('起', '止') else 哪端(詞形.動詞原形(甲字) or 甲字)
    乙端點 = 乙端 if 乙端 in ('起', '止') else 哪端(詞形.動詞原形(乙字) or 乙字)
    if 甲端點 not in ('起', '止') or 乙端點 not in ('起', '止'):
        return None
    甲泛 = 哪端(詞形.動詞原形(甲字) or 甲字) == '起' or 甲字 in ('trip', 'journey')
    乙泛 = 哪端(詞形.動詞原形(乙字) or 乙字) == '止' or 乙字 in ('trip', 'journey')
    if 甲泛 and 乙泛 and (甲端點 == '起') and (乙端點 == '止'):
        選 = 趟們
    else:
        甲中 = [0] if 甲泛 and 甲端點 == '起' else [i for i, t in enumerate(趟們) if _對上段(甲字, t, 事們, 看)]
        乙中 = [len(趟們) - 1] if 乙泛 and 乙端點 == '止' else [i for i, t in enumerate(趟們) if _對上段(乙字, t, 事們, 看)]
        if not 甲中:
            return (None, 題目沒說(f'{看.叫(甲)} 多久沒說'))
        if not 乙中:
            return (None, 題目沒說(f'{看.叫(乙)} 多久沒說'))
        if len(甲中) > 1 or len(乙中) > 1:
            return (None, '同一種活動做了好幾次，不知道哪一次')
        起位 = 甲中[0] if 甲端點 == '起' else 甲中[0] + 1
        止位 = 乙中[0] + 1 if 乙端點 == '止' else 乙中[0]
        if 起位 > 止位:
            return (None, '結束比開始早')
        if 起位 == 止位:
            return ('0', '')
        選 = 趟們[起位:止位]
    if any((not ('時' in t.量 and (not isinstance(t.量['時'], str)) or (t.類 in ('走', '做') and t.速 is not None and (t.速[0] in t.量) and (not isinstance(t.量[t.速[0]], str)))) for t in 選)):
        return (None, 題目沒說('有一段多久沒說'))
    return ('(' + ' + '.join((_名(t, '時') for t in 選)) + f') / ({_幾分鐘(要[7])})', '')
相減 = _相減
隔幾天 = _隔幾天
照寫的 = _照寫的
