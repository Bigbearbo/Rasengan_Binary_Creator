# -*- coding: utf-8 -*-
import re
from fractions import Fraction
from functools import lru_cache
import 數詞

def _或(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True)))

def 在用(句) -> list:
    return [(m.start(), m.end(), [('occupied', m.start())]) for m in re.finditer('(?<=\\b(?:are|was|not) )in use\\b|(?<=\\b(?:is) )in use\\b|(?<=\\b(?:were) )in use\\b', 句)]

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

def 長乘寬的東西(句) -> list:
    from 單位換算 import _複數
    from 基本.剖 import 單位縮寫字
    出 = []
    if len(re.findall('\\d[- ][a-z]+[- ]by[- ]\\d', 句)) > 1:
        return []
    for m in re.finditer('(?<=\\ba )(\\d[\\d.]*)[- ]([a-z]+)[- ]by[- ](\\d[\\d.]*)[- ]\\2 ([a-z]+(?: [a-z]+)?)(?=[.?!]|$)', 句):
        if 單位縮寫字(m[2]):
            多 = _複數(m[2])
            出.append((m.start(), m.end(), [(m[4], m.start(4)), (' that is ', None), (m[1], m.start(1)), (' ', None), (多, m.start(2)), (' by ', None), (m[3], m.start(3)), (' ' + 多, None)]))
    return 出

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
_倍 = f'(?P<倍>{_或(數詞.倍數詞)}|(?:\\d[\\d.]*|[a-z]+) times|(?:\\d+/\\d+|[a-z]+-(?:thirds?|fourths?|fifths?|quarters?|halves)|a (?:third|quarter|fifth))(?P<的> of)?)'
_幾倍的數 = re.compile(f'\\b(?:(?P<差>\\d[\\d,.]*|[a-z]+) (?P<多>more|less|fewer) than )?{_倍} (?P<數目>the (?:number|amount) of|as many) (?P<物>[a-z]+(?: [a-z]+){{0,2}}?) (?P<那>that |as )?(?P<誰>[A-Z][a-z]+|he|she|they|it|I|we|(?:the|his|her|their|my) [a-z]+(?: [a-z]+)?)(?: (?P<動>[a-z]+)(?: to)?)?(?=[.,?!;]| (?:and|in|on|at|for|last|the)\\b)')

def 幾倍的數目(句) -> list:
    import 數
    import 文法部件
    出 = []
    for m in _幾倍的數.finditer(句):
        前面 = {文法部件._原(w) for w in re.findall('[a-z]+', 句[:m.start()])}
        if m['數目'] == 'as many' and (not (m['差'] and m['那'] == 'as ')):
            continue
        if m['誰'] in ('he', 'she', 'they', 'it', 'I', 'we') and 句[m.end():m.end() + 1] not in set('.,?!;'):
            continue
        if m['動'] and 文法部件._原(m['動']) not in 前面 | {'do'} or (not m['動'] and m['那'] != 'as ') or (m['差'] and 數.取值(m['差']) is None) or (m['倍'].endswith(' times') and 數.取值(m['倍'].split()[0]) is None):
            continue
        物同 = re.search('\\b(?:more|less|fewer) (?P<物>[a-z]+(?: [a-z]+){0,2}) than $', 句[:m.start()])
        if 物同 and 物同['物'] != m['物']:
            continue
        倍 = m['倍'][:-3] if m['的'] else m['倍']
        if m['倍'] in 數詞.倍數詞 and 數詞.倍數詞[m['倍']] >= 2:
            倍 = 'twice' if 數詞.倍數詞[m['倍']] == 2 else str(數詞.倍數詞[m['倍']])
        if m['差']:
            出.append((m.end('多'), m.end('多'), [(' ', None), (m['物'], m.start('物'))]))
        出.append((m.start('倍'), m.end('物' if m['差'] or 物同 else '數目'), [(倍, m.start('倍')), (' times as many' if m['倍'] in 數詞.倍數詞 and 倍.isdigit() else ' as many', None)]))
        if m['那'] == 'that ':
            出.append((m.start('那'), m.end('那') - 1, [('as', None)]))
        elif not m['那']:
            出.append((m.start('誰'), m.start('誰'), [('as ', None)]))
        if m['動'] and 句[m.end():m.end() + 1] in set('.,?!;'):
            出.append((m.end('誰'), m.end(), []))
    return 出

def 在旁邊的說法(句) -> list:
    return [(m.start(), m.end(), [('near', m.start())]) for m in re.finditer('\\b(?:next to|across from|close to)\\b(?= (?:the|a|an|his|her|their|its|my|our|[A-Z])\\b)', 句)]

def 句首的時候(句) -> list:
    import 文法部件
    return [(m.end(), m.end(), [(',', None)]) for m in re.finditer('^(?:Last|Next|This) ([A-Z]?[a-z]+)(?= [A-Z][a-z]+ [a-z])', 句) if 文法部件.主型(m[1].lower()) == '時間']

def 一開始(句) -> list:
    return [(m.start(), m.end(), [('Initially' if m[0][0] == 'A' else 'initially', m.start())]) for m in re.finditer('\\b[Aa]t first\\b(?=[,.?!;]|$| than\\b| (?:[A-Z][a-z]+|the|he|she|it|they|there|his|her|its|their|we) [a-z])', 句)]

def 省掉的that_are(句) -> list:
    import 詞形
    m = re.match('What (?:is|was) the (?:[a-z]+ )?number of (?:[a-z]+ ){1,2}?(?<!\\b(?:he|we|it) )(?<!\\bshe )(?<!\\bthey )([a-z]+(?:ed|en|ld|de|wn|ght))(?= per | each | every |\\?)', 句)
    return [(m.start(1), m.start(1), [('that are ', None)])] if m and 詞形.查動詞(m[1]) else []

def 打幾折(句) -> list:
    return [x for m in re.finditer('\\b(?:at|for) (\\d[\\d.]*%) (off)\\b(?! (?:of|the|his|her|its|their|each|every|a|an)\\b)', 句) for x in ((m.start(), m.start(1), [(句[m.start():m.start(1)], m.start()), ('a ', None)]), (m.start(2), m.end(2), [('discount', m.start(2))]))]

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

def 每幾個有幾個(句) -> list:
    import 數
    出 = []
    for m in re.finditer('(?i)\\b(?P<幾>\\d+|[a-z]+) (?:out of|in|of) (?:every|each) (?P<共>\\d+|[a-z]+) (?=[a-z])', 句):
        甲, 乙 = (數.取值(m['幾']), 數.取值(m['共']))
        if 甲 and 乙 and (0 < 甲 < 乙):
            出.append((m.start(), m.end(), [(f'{甲}/{乙} of the ', m.start())]))
    return 出

def 幾個裡面幾個(句) -> list:
    return [(m.start(1), m.end(1), []) for m in re.finditer('(?<=\\d )(out )(?=of (?:the )?\\d)', 句)]

def 省掉的那是(句) -> list:
    return [(m.start(1), m.start(1), [('which is ', None)]) for m in re.finditer('(?<=[a-z]), (\\d+) (?:more|fewer|less) than (?=[A-Z][a-z]+[.,])', 句)]
_省that = re.compile('(?i:\\b(?:average|mean|total) (?:number|amount) of )(?P<物>[a-z]+(?: [a-z]+)?) (?P<誰>(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+(?: [A-Z][a-z]+)?(?: and [A-Z][a-z]+)?) (?P<動>[a-z]+)\\b')

def 省掉的that(句) -> list:
    import 詞形
    return [(m.start('誰'), m.start('誰'), [('that ', None)]) for m in _省that.finditer(句) if 詞形.動詞原形(m['動']) and m['物'].split()[-1] not in ('that', 'which', 'of', 'and', 'for')]

def 重說的有(句) -> list:
    return [(m.start(1), m.end(1), []) for m in re.finditer('^(?:That|This) (?:is|was) (?:[^,.]+ )?(?:more|fewer|less|many|much)\\b[^,.]* (?:than|as) [^,.]+?( (?:has|have|had|does|did))(?=\\.?$)', 句)]

def 列在後面(句) -> list:
    return [(m.start(), m.end(), []) for m in re.finditer('(?<=[a-z] )the following(?: [a-z]+)?: (?=[\\da-z])', 句)]

def 旁的話(句) -> list:
    import 字義
    話, 到現在 = (_或(字義._詞['旁的話']), _或(字義._詞['到現在為止']))
    return [(m.start(), m.end(), []) for m in re.finditer(f'(?i)^(?:{話}),? (?=\\S)|, (?:{話})(?:,(?= )|(?=[.!?]$))|^(?:{到現在}),? (?=\\S)|,? (?:{到現在})(?=[.!?]$)', 句)]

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
_列 = re.compile('\\b(?P<列>\\d[\\d.]*(?:, \\d[\\d.]*)*,? and )(?P<末>\\d[\\d.]*) (?P<物>[a-z]+/[a-z]+|[a-z]+(?: per [a-z]+)?(?: of [a-z]+)?)\\b(?P<再> [a-z]+\\b)?')

def 共用的名詞(句) -> list:
    import 詞形
    出 = []
    for m in _列.finditer(句):
        首, 物 = (m['物'].split()[0], m['物'])
        if m['再'] and m['物'] == 首 and _是修飾(首) and _是多數(m['再'].strip()):
            首, 物 = (m['再'].strip(), m['物'] + m['再'])
        if ',' not in m['列'] and re.search('\\w \\b(?:box|[A-Z][a-z]+) $', 句[:m.start()]):
            continue
        if re.search('(?i)\\b(?:between|from|ages?|grades?|pages?|numbers?|rooms?|chapters?) $', 句[:m.start()]) or ((詞形.幹(首) or 首) == 首 and 首 not in _單複同形() and (m['物'] not in _縮())):
            continue
        for n in re.finditer('\\d[\\d.]*', m['列']):
            迄 = m.start() + n.end()
            if 句[m.start() + n.start() - 1:m.start() + n.start()] == '$':
                continue
            出.append((迄, 迄, [(' ' + _縮().get(物, 物), None)]))
    return 出

def _是多數(字: str) -> bool:
    import 詞形
    return (詞形.幹(字) or 字) != 字

@lru_cache(maxsize=1024)
def _是修飾(字: str) -> bool:
    from 詞網帳 import wn
    from 基本.共用 import 表
    return not _是多數(字) and 字 not in {w for 們 in 表()['用處'].values() if isinstance(們, list) for w in 們} | {'times', 'percent', 'and', 'or', 'to', 'of'} and any((wn.synsets(字, 類) for 類 in 'nas'))
_兩頭 = re.compile('\\bfrom (?P<甲>\\$?\\d[\\d.,/]*%?)(?P<甲物> (?!to )[a-z]+(?: (?!to )[a-z]+){0,2})? to (?P<乙>\\$?\\d[\\d.,/]*\\b%?)(?P<乙物>(?: [a-z]+){0,3})')

@lru_cache(None)
def 會變的(字: str) -> bool:
    import json
    from pathlib import Path
    import 文法部件
    from 基本.共用 import 表
    from 基本.查 import 變哪邊
    原 = 文法部件._原(字)
    漲跌 = json.loads((Path(__file__).resolve().parents[1] / '漲跌讀者.json').read_text(encoding='utf-8'))
    return 原 in {*漲跌['漲'], *漲跌['跌'], *表()['會變的動詞']} or (文法部件.動型(原)[0] in ('做', '移動', '看情況') and bool(變哪邊(原)))

def _前面的字(前文: str) -> list:
    return re.findall('[A-Za-z]+', re.split('[,;.] ', 前文)[-1])

def 說在變(前: list) -> bool:
    from 基本.共用 import 表
    import 文法部件
    i = next((i for i in range(len(前) - 1, 0, -1) if 會變的(前[i])), None)
    if i is None and 前 and (前[0][:1].islower() is False) and (len(前) > 1) and 會變的(前[0]):
        i = 0
    if i is None:
        return False
    後 = [w for w in 前[i + 1:] if w.lower() not in ('up', 'down', 'back', 'again') and (not w.endswith('ly'))]
    助 = [w.lower() for w in 前[max(0, i - 3):i]]
    return 文法部件._原(前[i]) not in 表()['要有東西才變的動詞'] or bool(後) or any((文法部件._原(w) in ('be', 'get') for w in 助))

def _量的名(字們: str) -> str:
    import 詞形
    詞 = 字們.split()
    for k in (1, 2):
        if len(詞) >= k and (詞[k - 1] in _單複同形() | {'percent'} or (詞形.幹(詞[k - 1]) or 詞[k - 1]) != 詞[k - 1]):
            return ' '.join(詞[:k + 2] if 詞[k:k + 1] == ['per'] and len(詞) > k + 1 else 詞[:k])
    return ''

def 兩頭共用(句) -> list:
    出 = []
    for m in _兩頭.finditer(句):
        前 = _前面的字(句[:m.start()])
        if not 說在變(前):
            continue
        甲物, 乙物 = (_量的名(m['甲物'] or ''), _量的名(m['乙物']))
        if 乙物 and (not 甲物) and (m['甲'][0] != '$') and (m['甲'][-1] != '%'):
            出.append((m.end('甲'), m.end('甲'), [(' ' + 乙物, None)]))
        elif 甲物 and (not 乙物) and (m['乙'][0] != '$') and (m['乙'][-1] != '%'):
            出.append((m.end('乙'), m.end('乙'), [(' ' + 甲物, None)]))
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
