# -*- coding: utf-8 -*-
import re
from fractions import Fraction
from functools import lru_cache

def _或(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True)))

def 最多最少(句) -> list:
    return [(m.start(), m.end(), [('at most' if m[1].lower() == 'maximum' else 'at least', m.start())]) for m in re.finditer('(?i)\\ba (maximum|minimum) of(?= \\d)', 句)]

def 問幾成(句) -> list:
    return [(m.start(), m.end(), [('x of', m.start())]) for m in re.finditer('^What (?:percent|percentage|fraction|part) of\\b', 句)]

def 斜線的每(句) -> list:
    from 基本.共用 import 表
    出 = []
    for m in re.finditer('\\$\\d[\\d.,]*(/)([a-z]+)\\b', 句):
        出.append((m.start(1), m.end(1), [(' per ', None)]))
    for m in re.finditer('(?<=\\d )([A-Za-z]+)/([a-z]+)\\b', 句):
        if m[0].lower() in _縮():
            continue
        出 += [(m.start(1), m.end(1), [(表()['單位縮寫'][m[1]], m.start(1))])] if m[1] in 表()['單位縮寫'] else []
        出 += [(m.end(1), m.start(2), [(' per ', None)])] + ([(m.start(2), m.end(2), [(表()['單位縮寫'][m[2]], m.start(2))])] if m[2] in 表()['單位縮寫'] else [])
    return 出

def 夾在中間的合計(句) -> list:
    return [(m.start(), m.end(), [('altogether', m.start())]) for m in re.finditer('\\bin (?:all|total)(?= and )|\\bin all(?=[.,?!]|$)', 句)]

def 長乘寬(句) -> list:
    return [(m.start(1), m.end(1), [('by', m.start(1))]) for m in re.finditer('(?<=\\d )([x×])(?= \\d)', 句)]

def 比的空格(句) -> list:
    return [(m.start(1), m.end(1), []) for m in re.finditer('(?<=\\d)( )(?=: \\d)', 句)] + [(m.start(1), m.end(1), []) for m in re.finditer('(?<=\\d :)( )(?=\\d)', 句)]

def 又一半(句) -> list:
    import 數
    import 文法部件
    出 = []
    for m in re.finditer('(?i)\\b(\\d+|[a-z]+) and a half\\b(?! dozen)', 句):
        n = 數.取值(m[1])
        if n is not None and n.denominator == 1:
            出.append((m.start(), m.end(), [(f'{int(n)}.5', m.start())]))
    for m in re.finditer('(?i)\\b(an?|one|\\d+|two|three|four|five|six) ([a-z]+) and a half\\b(?! [a-z]*(?:dozen|of)\\b)', 句):
        n = Fraction(1) if m[1].lower() in ('a', 'an') else 數.取值(m[1])
        if n is not None and 文法部件.主型(m[2].lower()) in ('時間', '度量'):
            出.append((m.start(), m.end(), [(f'{int(n)}.5', m.start()), (' ', None), (m[2] + ('' if m[2].endswith('s') else 's'), m.start(2))]))
    return 出

def 一半的(句) -> list:
    return [(m.end(), m.end(), [(' of', None)]) for m in re.finditer('(?i)\\bhalf(?= (?:that|this|these|those|the|his|her|their|its|my|our) [a-z]+(?! [a-z]+ing\\b))', 句)]

def 倍的那個(句) -> list:
    return [(m.start(1), m.end(1), [('as much as', m.start(1))]) for m in re.finditer('\\b(?:twice|thrice|half|times) (that of|what)\\b', 句)]

def 大寫的不(句) -> list:
    return [(m.start(), m.end(), [('not', m.start())]) for m in re.finditer('\\bNOT\\b', 句)]

def 沒寫零(句) -> list:
    return [(m.end() - 1, m.end() - 1, [('0', None)]) for m in re.finditer('(?<![\\d.])\\.(?=\\d)', 句) for m in [re.compile('\\.').match(句, m.start())]]

def 句尾單位(句) -> list:
    m = re.search('(?<=\\d )[A-Za-z]{1,3}(?=\\.$)|(?<=[a-z] )[A-Z](?=\\.$)', 句)
    return [(m.end(), m.end(), [(' ', None)])] if m else []

def 錢號在後(句) -> list:
    return [(m.start(), m.end(), [('$', m.end() - 1), (m[1], m.start())]) for m in re.finditer('(?<![\\w$.,])(\\d[\\d,]*(?:\\.\\d+)?)\\$(?!\\d)', 句)]

def 除了的說法(句) -> list:
    from 基本.共用 import 表
    return [(m.start(1), m.end(1), [('except', m.start(1))]) for m in re.finditer(f"(?<=[a-z\\d] )({_或(表()['除外的說法'])})(?= [\\w$])", 句)]

def 用錢付(句) -> list:
    return [(m.start(1), m.end(1), [('with', m.start(1))]) for m in re.finditer('\\b(?:pays?|paid|paying) (using)(?= )', 句)]

def 鈔票(句) -> list:
    import 問句讀法
    鈔 = _或((w for w in 問句讀法.載()['持鈔']['鈔詞'] if not w.endswith('s')))
    出 = []
    for m in re.finditer(f'(?i)\\b(?:(?:an?|one|his|her) )(?:(?P<元>\\$) ?(?P<數>\\d[\\d,.]*)|(?P<數二>\\d[\\d,.]*|[a-z]+)[ -]dollar) (?:{鈔})\\b(?! for\\b)', 句):
        if m['元']:
            出.append((m.start(), m.end(), [('$', m.start('元')), (m['數'], m.start('數'))]))
        elif _是數(m['數二']):
            出.append((m.start(), m.end(), [(m['數二'], m.start('數二')), (' ', None), ('dollars', m.end('數二') + 1)]))
    return 出

def _是數(字: str) -> bool:
    import 數
    return 數.取值(字) is not None

def 跟誰比(句) -> list:
    from 基本.共用 import 表
    from 詞網帳 import wn
    用 = 表()['用處']
    return [(m.start(), m.end(), [('than', m.start())]) for m in re.finditer('\\b(?:as )?compared (?:to|with)\\b', 句) if any((w in 用['比多少'] or (w.endswith('er') and w not in 用['另外的'] and (wn.synsets(w, 'a') or wn.synsets(w, 'r'))) for w in re.findall('[a-z]+', 句[:m.start()].lower()))) and (not re.search('\\bthan\\b', 句))]

def 每一個的(句) -> list:
    return [(m.start(), m.end(), [('Each' if m[0][0].isupper() else 'each', m.start())]) for m in re.finditer('\\b(?:[Ee]very|[Ee]ach) (?:single )?one(?= of (?:the|his|her|their|its|my|these|those)\\b)', 句)]

def 幾個裡面幾個(句) -> list:
    return [(m.start(1), m.end(1), []) for m in re.finditer('(?<=\\d )(out )(?=of (?:the )?\\d)', 句)]

def 省掉的那是(句) -> list:
    return [(m.start(1), m.start(1), [('which is ', None)]) for m in re.finditer('(?<=[a-z]), (\\d+) (?:more|fewer|less) than (?=[A-Z][a-z]+[.,])', 句)]

def 列在後面(句) -> list:
    return [(m.start(), m.end(), []) for m in re.finditer('(?<=[a-z] )the following(?: [a-z]+)?: (?=[\\da-z])', 句)]

def 旁的話(句) -> list:
    import 字義
    話 = _或(字義._詞['旁的話'])
    return [(m.start(), m.end(), []) for m in re.finditer(f'(?i)^(?:{話}),? (?=\\S)|, (?:{話})(?:,(?= )|(?=[.!?]$))', 句)]

@lru_cache(maxsize=1)
def _縮() -> dict:
    from 單位 import 表 as 單位表
    return {k.lower(): v for k, v in 單位表.fixed_table().rate_abbrev.items()}

def 速度縮寫(句) -> list:
    出 = []
    for m in re.finditer(f'(?i)(?<![A-Za-z/])(?:{_或(_縮())})(?![A-Za-z/])', 句):
        前, 每, 後 = _縮()[m[0].lower()].partition(' per ')
        出.append((m.start(), m.end(), [*([(' ', None)] if 句[m.start() - 1:m.start()].isdigit() else []), (前, m.start()), (每, None), (後[:1], m.end() - 1), (後[1:], None)]))
    return 出
_點 = re.compile('(?i)\\b(?:(?P<半>half)|(?:a )?(?P<刻>quarter)|(?P<分>\\d{1,2}|[a-z]+(?:-[a-z]+)?)(?: minutes?)?) (?P<向>past|after|to|before|till) (?P<時>\\d{1,2}|[a-z]+)\\b(?!:)(?! (?:[a-z]+s)\\b)')

def 幾點(句) -> list:
    import 數
    from 常識 import 問值
    出 = []
    for m in _點.finditer(句):
        if not re.search("(?i)\\b(?:at|is|was|from|until|till|by|around|about|before|after|to|it's)(?: a)? $", 句[:m.start()]) or (m['向'] in ('after', 'to', 'before') and (not (m['刻'] or m['半'])) and ('minute' not in m[0].lower()) and (not re.search('(?i)\\bat $', 句[:m.start()]))):
            continue
        時 = 數.取值(m['時'])
        分 = 60 * 問值.問('half', '幾分之幾') if m['半'] else 60 * 問值.問('quarter', '幾分之幾') if m['刻'] else 數.取值(m['分'])
        if 時 is None or 分 is None or (not 1 <= 時 <= 12) or (not 0 < 分 < 60):
            continue
        總 = 時 * 60 + (分 if m['向'].lower() in ('past', 'after') else -分)
        h, mi = divmod(int(總), 60)
        出.append((m.start(), m.end(), [(f'{h or 12}:{mi:02d}', m.start())]))
    return 出
_列 = re.compile('\\b(?P<列>\\d[\\d.]*(?:, \\d[\\d.]*)*,? and )(?P<末>\\d[\\d.]*) (?P<物>[a-z]+/[a-z]+|[a-z]+(?: per [a-z]+)?(?: of [a-z]+)?)\\b')

def 共用的名詞(句) -> list:
    import 詞形
    出 = []
    for m in _列.finditer(句):
        首 = m['物'].split()[0]
        if re.search('(?i)\\b(?:between|from|ages?|grades?|pages?|numbers?|rooms?|chapters?) $', 句[:m.start()]) or ((詞形.幹(首) or 首) == 首 and 首 not in _單複同形() and (m['物'] not in _縮())):
            continue
        for n in re.finditer('\\d[\\d.]*', m['列']):
            迄 = m.start() + n.end()
            出.append((迄, 迄, [(' ' + _縮().get(m['物'], m['物']), None)]))
    return 出

@lru_cache(maxsize=1)
def _單複同形() -> set:
    from 單位 import 表 as 單位表
    return {w for w in ('cm', 'mm', 'm', 'km', 'kg', 'g', 'ml', 'mL', 'L', 'mph') if 單位表.fixed_table().lookup(w) or w in 單位表.fixed_table().after_number}
_欠of = re.compile('\\b(?P<前>has|have|had|with|and|of) (?P<冠>an? )?(?P<量>(?:base |surface |side |total )?[a-z]+) (?P<數>\\d[\\d.,/]* ?[A-Za-z]+)')

def 省掉的of(句) -> list:
    出 = []
    for m in _欠of.finditer(句):
        字 = m['量'].split()[-1]
        if _是屬性(字):
            出 += [] if m['冠'] else [(m.start('量'), m.start('量'), [('a ', None)])]
            出.append((m.end('量'), m.end('量'), [(' of', None)]))
    return 出

@lru_cache(maxsize=1024)
def _是屬性(字: str) -> bool:
    import 文法部件
    from 詞網帳 import wn
    if 字 == 'side':
        return True
    return 'attribute.n.02' in 文法部件._上位(文法部件._義(字)[:4]) and (not wn.synsets(字, 'a')) and (not 字.endswith('s'))
