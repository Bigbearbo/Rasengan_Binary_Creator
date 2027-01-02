# -*- coding: utf-8 -*-
import re
from fractions import Fraction
from functools import lru_cache
import 數詞

def _或(詞們) -> str:
    return '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True)))

def 在用(句) -> list:
    return [(m.start(), m.end(), [('occupied', m.start())]) for m in re.finditer('(?<=\\b(?:are|was|not) )in use\\b|(?<=\\b(?:is) )in use\\b|(?<=\\b(?:were) )in use\\b', 句)]

def 歲數的合計(句) -> list:
    頭 = '(?:the (?:current |present )?(?:sum|total|combined total) of (their)(?: current| present)? ages|(their) (?:combined|total) ages?)(?: right now| now| today)? (is|was|will be|equals)|(their) ages (?:add up to|sum to|total)'
    m = re.search(f'(?i)(?:^|(?<=, ))(?:{頭}) (\\d+)(?: years)?(?=[.?!]?$)', 句)
    if not m:
        return []
    位 = next((m.start(k) for k in (1, 2, 4) if m[k]))
    動 = {'was': 'were', 'will be': 'will be'}.get((m[3] or '').lower(), 'are')
    return [(m.start(), m.start(5), [('They' if not m.start() else 'they', 位), (f' {動} ', None)]), (m.end(5), m.end(), [(' years old in total', None)])]

def 錢的合計(句) -> list:
    return [(m.start(), m.start(), [('in ', None)]) for m in re.finditer('(?<= dollars )total(?=[.?!]?$| and )', 句)]

def 有一共(句) -> list:
    接 = '(?!(?:in|on|at|for|from|to|with|of|by|per|each|that|who|which|left|more|and|or)\\b)[a-z]+'
    m = re.search(f'\\b(?:have|has|had|are|were) (a (?:combined |grand )?total of )\\d+(?: {接}){{1,3}}(?:(?:, {接})*,? and {接}(?: {接})?)?(?=[.?!]?$)', 句)
    return [(m.start(1), m.end(1), []), (m.end(), m.end(), [(' in total', None)])] if m else []

def 幾個的合計(句) -> list:
    return [(m.start(1), m.end(1), [('sum', m.start(1))]) for m in re.finditer('(?i)^the (total)(?= of \\d+ [a-z ]+ (?:is|was) )', 句)]

def 句尾的combined(句) -> list:
    return [(m.start(), m.end(), [('together', m.start())]) for m in re.finditer('(?<!\\bis )(?<!\\bare )(?<!\\bwas )(?<!\\bwere )(?<!\\bbe )(?<!\\bbeen )(?<!\\bnot )\\bcombined(?=[.?!]?$)', 句)]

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

def 被給的每人(句) -> list:
    import 詞形
    from 概念 import 動作
    出 = []
    for m in re.finditer('\\b(?P<是>(?:were|was|are|is)) (?P<每>each )?(?P<動>[a-z]+) (?=(?:an?|\\d+|x) [a-z]+(?: (?!each\\b|apiece\\b)[a-z]+)?(?P<尾> (?:each|apiece))?[.?])', 句):
        if bool(m['每']) != bool(m['尾']) and 動作.看(詞形.動詞原形(m['動']) or m['動']).哪種 == '交出去':
            出.append((m.start(), m.end() - 1, [('each got' if m['每'] else 'got', m.start('動'))]))
    return 出

def 全部平分(句) -> list:
    return [(m.start(), m.end(), [('It' if m['它'] else 'The', m.start('它' if m['它'] else '那'))]) for m in re.finditer('^All of (?:(?P<它>it)|(?P<那>the))(?= [^.?!]*\\b(?:equally|evenly)\\b)', 句)]

def 有的合起來(句) -> list:
    import 詞形
    from 概念 import 動作
    return [(m.start('合'), m.end('合'), [('altogether', m.start('合'))]) for m in re.finditer('\\b(?P<動>[a-z]+) (?:x|\\d+) (?:[a-z]+ ){1,2}(?P<合>between (?:them|the two of them))(?= now\\b|[.?,]|$)', 句) if 動作.看(詞形.動詞原形(m['動']) or m['動']).哪種 == '有']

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
_幾分 = f'(?:(an?|one|\\d+|[a-z]+)[ -]({_或(list(數詞.分母值))})s?|(\\d+)/(\\d+))'
_幾個 = '(an?|one|\\d+|two|three|four|five|six|seven|eight|nine|ten)'

def _一又幾分(n, 幾, 母字, 上, 下):
    import 數
    if 上:
        分 = Fraction(int(上), int(下)) if int(下) else None
    else:
        幾 = Fraction(1) if 幾.lower() in ('a', 'an') else 數.取值(幾, 相對=True)
        分 = 幾 / 數詞.分母值[母字.lower()] if 幾 is not None and 幾.denominator == 1 else None
    if n is None or n.denominator != 1 or 分 is None or (not 0 < 分 < 1):
        return None
    return _寫數(n + 分)

def _寫數(f) -> str:
    return f'{f.numerator}/{f.denominator}' if (10 ** 3 * f).denominator != 1 else f'{float(f):g}'

def _是量(字: str) -> bool:
    import 文法部件
    return 文法部件.主型(字.lower()) in ('時間', '度量')

def _多個(字: str) -> str:
    return 字 if 字.endswith('s') else 字 + 's'

def 又一半(句) -> list:
    import 數
    出 = []
    for m in re.finditer('(?i)\\b(\\d+|[a-z]+) and a half\\b(?! dozen)', 句):
        n = 數.取值(m[1], 相對=True)
        if n is not None and n.denominator == 1:
            出.append((m.start(), m.end(), [(f'{int(n)}.5', m.start())]))
    for m in re.finditer(f'(?i)\\b(\\d+|[a-z]+) and {_幾分}(?= ([a-z]+))', 句):
        寫成 = _是量(m[6]) and (m[3] or '').lower() != 'half' and _一又幾分(數.取值(m[1], 相對=True), *m.group(2, 3, 4, 5))
        if 寫成:
            出.append((m.start(), m.end(), [(寫成, m.start())]))
    for m in re.finditer(f'(?i)\\b{_幾個} ([a-z]+) and {_幾分}\\b(?! [a-z]*(?:dozen|of)\\b)', 句):
        n = Fraction(1) if m[1].lower() in ('a', 'an') else 數.取值(m[1], 相對=True)
        寫成 = _是量(m[2]) and _一又幾分(n, *m.group(3, 4, 5, 6))
        if 寫成:
            出.append((m.start(), m.end(), [(寫成, m.start()), (' ', None), (_多個(m[2]), m.start(2))]))
    return 出

def 幾個半單位(句) -> list:
    import 數
    出 = []
    for m in re.finditer('(?i)\\b(\\d+|[a-z]+)(?: (half|quarter)[ -]| (0\\.5|0\\.25) )([a-z]+)\\b', 句):
        n = 數.取值(m[1], 相對=True)
        if n is not None and n.denominator == 1 and (n > 1) and _是量(m[4]):
            f = n * (Fraction(1, 數詞.分母值[m[2].lower()]) if m[2] else Fraction(m[3]))
            出.append((m.start(), m.start(4), [(f'{_寫數(f)} ', m.start())]))
    return 出
_每什麼 = {'hourly': 'hour', 'daily': 'day', 'weekly': 'week', 'monthly': 'month', 'yearly': 'year'}

def 每什麼(字: str) -> str:
    return _每什麼.get(字.lower(), '')

def 幾次每(句) -> list:
    次 = _或([k for k, v in 數詞.次數詞.items() if v >= 2])
    出 = []
    for m in re.finditer(f'(?i)\\b({次}) (?:(a|an|per|every|each) ([a-z]+)|({_或(list(_每什麼))}))\\b', 句):
        幾次 = f'{數詞.次數詞[m[1].lower()]} times'
        if m[4]:
            出.append((m.start(), m.end(), [(f'{幾次} a {_每什麼[m[4].lower()]}', m.start())]))
        elif _是量(m[3]):
            出.append((m.start(1), m.end(1), [(幾次, m.start(1))]))
    return 出
_成堆 = {k: 數詞.單位型[k] for k in ('dozen', 'score')}

def 說是幾個(句) -> list:
    import 數
    出 = []
    for m in re.finditer(f"(?i)\\b{_幾個} baker['’]s dozens?(?: of)?\\b", 句):
        n = Fraction(1) if m[1].lower() in ('a', 'an') else 數.取值(m[1], 相對=True)
        if n is not None:
            出.append((m.start(), m.end(), [(str(int(n * 13)), m.start())]))
    for m in re.finditer('(?i)\\ba (?:couple|pair)(?: of(?= dozen\\b)|(?= more\\b)|(?= ([a-z]+)\\b))', 句):
        if not m[1] or _是量(m[1]):
            出.append((m.start(), m.end(), [('2', m.start())]))
    for m in re.finditer(f'(?i)\\b(?:(?:a )?(half)(?: of)?(?: a)?|(0\\.5)|{_幾分} of a) ({_或(list(_成堆))})\\b(?: of(?= [a-z]))?', 句):
        if m[4]:
            幾 = Fraction(1) if m[3].lower() in ('a', 'an') else 數.取值(m[3], 相對=True)
        分 = Fraction(1, 2) if m[1] or m[2] else 幾 and 幾 / 數詞.分母值[m[4].lower()] if m[4] else Fraction(int(m[5]), int(m[6]) or 1)
        個 = 分 and 分 * _成堆[m[7].lower()]
        if 個 and 分 < 1 and (個.denominator == 1):
            出.append((m.start(), m.end(), [(str(個), m.start())]))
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
        if m['動'] and 文法部件._原(m['動']) not in 前面 | {'do'} or (not m['動'] and m['那'] != 'as ') or (m['差'] and 數.取值(m['差'], 相對=True) is None) or (m['倍'].endswith(' times') and 數.取值(m['倍'].split()[0], 相對=True) is None):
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
_有比 = re.compile('(?i)\\bratio\\b')
_一種 = '(?:[a-z]+ )?[a-z]+s?'

def 比的to(句) -> list:
    出 = []
    for m in re.finditer('(?P<of> of)?(?P<空> )(?P<數>\\d+(?:\\.\\d+)?(?: to \\d+(?:\\.\\d+)?)+)(?![\\d:%])(?! [a-z]+s\\b)', 句) if _有比.search(句) else ():
        if m['of'] and (not re.search('(?i)\\bratio$', 句[:m.start()])) or (not m['of'] and (not re.search('(?i)\\b(?:ratio|is|was|are)$', 句[:m.start('空')]))):
            continue
        出 += [(m.start('of'), m.end('of'), [])] if m['of'] else []
        出 += [(m.start('數') + x.start(), m.start('數') + x.end(), [(':', None)]) for x in re.finditer(' to ', m['數'])]
    return 出

def 每幾個配幾個(句) -> list:
    if (m := re.match(f'(?P<頭>[Ff]or every )(?P<a>\\d+) (?P<甲>{_一種}?)(?: in [a-z ]+?)?,? there (?:are|is) (?P<b>\\d+) (?P<乙>{_一種}?)(?P<尾>(?: (?:at|in|on) the [a-z]+)?[.!])$', 句)):
        甲, 乙, 起, 前 = ('甲', '乙', 0, [('There are ', None)])
    elif (m := re.match(f'(?P<前>.*?\\b(?:[Tt]here are|has|have|had) )(?P<a>\\d+) (?P<甲>{_一種}) for every (?P<b>\\d+) (?P<乙>{_一種})(?P<尾>[.!]| in )', 句)):
        甲, 乙, 起, 前 = ('甲', '乙', m.end('前'), [])
    else:
        return []
    if not all((_是多數(m[k].split()[-1]) or m[k] in ('children', 'people', 'men', 'women', 'geese', 'mice') for k in (甲, 乙))):
        return []
    return [(起, m.start('尾'), [*前, (m[甲], m.start(甲)), (' and ', None), (m[乙], m.start(乙)), (' in the ratio ', None), (m['a'], m.start('a')), (':', None), (m['b'], m.start('b'))])]

def 兩色各是一種(句) -> list:
    if not _有比.search(句):
        return []
    from 詞網帳 import wn
    return [(m.end(1), m.end(1), [(' ' + m[3], None)]) for m in re.finditer('\\b([a-z]+) (?:and|to) ([a-z]+) ([a-z]+)\\b(?= (?:is|are|in|was|were)\\b)', 句) if (_是多數(m[3]) or (re.match(' in (?:the|a) ratio\\b', 句[m.end():]) and wn.synsets(m[3], 'n'))) and (not _是多數(m[1])) and (not _是多數(m[2])) and wn.synsets(m[1], 'a') and wn.synsets(m[2], 'a')]

def 幾份的什麼(句) -> list:
    們 = [*re.finditer(f'(?i)\\b(?:\\d+|{_或(數詞.整數詞())}) parts?(?= (?!of\\b)[a-z]+)', 句)]
    全 = re.findall('(?i)\\bparts?\\b', 句)
    return [(m.end(), m.end(), [(' of', None)]) for m in 們] if len(們) > 1 and len(全) == len(們) else []

def 比的第二種(句) -> list:
    from 詞網帳 import wn
    return [(m.start(1), m.start(1), [('the ', None)]) for m in re.finditer('\\bratio of (?:the )?[a-z]+(?: [a-z]+)? to ([a-z]+)(?= (?:in|for|on)\\b)', 句) if not _是多數(m[1]) and wn.synsets(m[1], 'n') and wn.synsets(m[1], 'v')]

def 打幾折(句) -> list:
    return [x for m in re.finditer('\\b(?:at|for) (\\d[\\d.]*%) (off)\\b(?! (?:of|the|his|her|its|their|each|every|a|an)\\b)', 句) for x in ((m.start(), m.start(1), [(句[m.start():m.start(1)], m.start()), ('a ', None)]), (m.start(2), m.end(2), [('discount', m.start(2))]))]

def 大寫的不(句) -> list:
    return [(m.start(), m.end(), [('not', m.start())]) for m in re.finditer('\\bNOT\\b', 句)]

def 沒寫零(句) -> list:
    return [(m.end() - 1, m.end() - 1, [('0', None)]) for m in re.finditer('(?<![\\d.])\\.(?=\\d)', 句) for m in [re.compile('\\.').match(句, m.start())]]

def 走去哪裡每天(句) -> list:
    from 基本.查 import 字式
    m = re.search(f"(?<= )each(?= {字式('一段時間', '一天裡的時段')}\\s*[.?]?$)", 句)
    return [(m.start(), m.end(), [('every', m.start())])] if m and re.search('\\bto (?:the |his |her |their )?[a-z]+ $', 句[:m.start()]) else []

def 句尾單位(句) -> list:
    m = re.search('(?<=\\d )[A-Za-z]{1,3}(?=\\.$)|(?<=[a-z] )[A-Z](?=\\.$)', 句)
    return [(m.end(), m.end(), [(' ', None)])] if m else []

def 縮寫比什麼(句) -> list:
    import 單位換算
    出 = []
    for m in re.finditer('(?<=\\d )(?P<位>[a-z]{1,3})(?= (?:[a-z]+er|farther|further|less|more)\\b)', 句):
        全 = 單位換算.單位({'m': 'meter', 'ft': 'foot'}.get(m['位'], m['位']))
        if m['位'] != 'in' and 全 and 全.english:
            出.append((m.start(), m.end(), [(全.english[-1], m.start())]))
    return 出

def 錢號在後(句) -> list:
    return [(m.start(), m.end(), [('$', m.end() - 1), (m[1], m.start())]) for m in re.finditer('(?<![\\w$.,])(\\d[\\d,]*(?:\\.\\d+)?)\\$(?!\\d)', 句)]

def 除了的說法(句) -> list:
    from 基本.共用 import 表
    幾個 = _除了幾個(句)
    誰 = [(m.start(1), m.end(1), [('except', m.start(1))]) for m in re.finditer(f"(?<=[a-z\\d] )({_或(表()['除外的說法'])})(?= [\\w$])", 句)]
    誰 += [x for x in _停的不算(句) if not any((x[0] < b and a < x[1] for a, b, _ in 誰))]
    誰 += [(a, b, [('except', a)]) for a, b in _整群後面的(句) if not any((x < b and a < y for x, y, _ in 誰))]
    return 幾個 + [x for x in 誰 if not any((a < x[1] and x[0] < b for a, b, _ in 幾個))]

def _說停(字: str) -> bool:
    import 詞形
    from 概念.一趟 import 是停
    return 是停(詞形.幹(字) or 字, 'n')

def _停的不算(句) -> list:
    from 基本.共用 import 表
    return [(m.start('說'), m.end('說'), [(' except', m.start('字'))]) for m in re.finditer(f"(?<=[a-z\\d])(?P<說> ?,? (?P<字>without|leaving out|ignoring|{_或(表()['除外的說法'])}))(?= (?:the|any|all|his|her|its|their) (?:[a-z]+ )?(?P<停>[a-z]+)(?: time)?[.?])", 句) if _說停(m['停'])]

def _除了幾個(句) -> list:
    import 數詞
    import 詞形
    from 基本.共用 import 表
    規 = 表()['整群後面才是除外']
    接 = _或([*規['字'], *表()['除外的說法'], 'except'])
    名 = '(?:the|his|her|their|its|my|our|these|those) (?:\\d+ )?[a-z]+(?: [a-z]+)?'
    出 = []
    for m in re.finditer(f'\\b(?i:all)(?P<群> (?:of )?(?:them|{名}?)| (?:\\d+ )?(?P<光>[a-z]+))?(?P<做> (?:was|were|are|is|have been|has been) [a-z]+)? (?P<但>{接}) (?P<數>(?i:\\d+|{_或(數詞.整數詞())}))\\b(?P<物> of (?:them|{名}?)| (?P<樣>[a-z]+) ones\\b| [a-z]+\\b)?', 句):
        群, 做, 物, 迄 = (m['群'] or '', m['做'] or '', m['物'] or '', m.end())
        if m['光'] and 詞形.幹(m['光']) in (None, m['光']):
            continue
        if 物 and (not 物.startswith(' of ')) and (not m['樣']) and (詞形.幹(物.strip()) in (None, 物.strip())):
            物, 迄 = ('', m.end('數'))
        尾 = 句[迄:]
        停了 = not 尾 or 尾[0] in '.,?!' or re.match(f" (?:{_或(規['接著還能說'])})\\b", 尾) or (尾.strip(' .!?').endswith('day') and ' ' not in 尾.strip())
        if not 停了 and (not (not 句[:m.start()].strip() and (群 or 物.startswith(' of ')) and (not 做))):
            continue
        if not 群 and (not 做) and (m['但'] == 'but') or (群 and 物.startswith(' of ') and (物 not in (群, ' of them'))):
            continue
        塊 = [('but', m.start('但')), (' ', None), (m['數'], m.start('數'))]
        if 群 or 物:
            塊 += [(群 or 物, m.start('群') if 群 else m.start('物'))] if not 群 or 群.startswith(' of ') else [(' of', None), (群, m.start('群'))]
        if m['光']:
            塊[3:] = [(' of the', None), (群, m.start('群'))]
        if m['樣']:
            名字 = re.search('[a-z]+$', 群)
            if not 名字 or 名字[0] == 'them':
                continue
            塊[3:] = [(' ', None), (m['樣'], m.start('樣')), (' ', None), (名字[0], m.start('群') + 名字.start())]
        if 做:
            塊 += [(做, m.start('做'))]
        出.append((m.start() + len('all '), 迄, 塊))
    return 出

def _整群後面的(句) -> list:
    import 數詞
    import 詞形
    from 詞網帳 import wn
    from 基本.共用 import 表
    規 = 表()['整群後面才是除外']
    數, 停 = (_或(數詞.整數詞()), _或(規['接著還能說']))
    是動作 = lambda w: not wn.synsets(w, 'n') and (not wn.synsets(w, 'a') or (詞形.查動詞(w) or {}).get('形') == '過') or (len(w) > 3 and w.endswith('ed'))
    出 = []
    for m in re.finditer(f"\\b(?P<群>(?i:{_或(規['整群'])})(?: of)?(?: [a-z]+){{0,3}}?) (?P<但>{_或(規['字'])}) (?P<頭>(?i:\\d+|{數})\\b|(?:the|his|her|their|its|my|our) (?:(?:\\d+|{數}) )?[a-z]+|[A-Z][a-z]+(?:,? (?:and|or) [A-Z][a-z]+|, [A-Z][a-z]+)*)(?P<身>(?: (?!(?:{停})\\b)[a-z]+){{0,3}})(?P<尾>[.,?!]|$| (?:{停})\\b)?", 句):
        if m['群'].lower() in ('all', 'each') or any((是動作(w) for w in m['群'].lower().split()[1:] if w not in ('of', 'the', 'them', 'these', 'those', 'his', 'her', 'their', 'its', 'my', 'our'))):
            continue
        在前 = not 句[:m.start()].strip(' ,')
        身 = [w for w in m['身'].split() if w not in ('of', 'them', 'the')]
        if 在前 or (m['尾'] is not None and (not any((是動作(w) for w in 身)))):
            出.append((m.start('但'), m.end('但')))
    return 出

def 除外說法一致(題: str) -> str:
    import 題文正規
    for 句 in 題文正規.切句(題):
        新 = 句
        for a, b, 換 in sorted(除了的說法(句), reverse=True):
            if 句[a:b] != 'excluding':
                新 = 新[:a] + ''.join((w for w, _ in 換)) + 新[b:]
        新 = re.sub('^((?:Then |Later,? )?[Aa]ll but \\S+) of them(?= [a-z])', '\\1', 新)
        題 = 題.replace(句, 新, 1) if 新 != 句 else 題
    return 題

def 如果問(題: str) -> str:
    m = re.search('\\bIf (?![^.?]* (?:had|were|would|instead)\\b)([^.?]+?), (how [^.?]+\\?)$', 題)
    if not m:
        return 題
    說過 = f' {m[1]}. '.lower() in f' {題[:m.start()]} '.lower()
    return f"{題[:m.start()]}{('' if 說過 else m[1][0].upper() + m[1][1:] + '. ')}{m[2][0].upper()}{m[2][1:]}"

def 上午下午(句) -> list:
    return [(m.start(1), m.end(1), [(m[1].upper(), m.start(1))]) for m in re.finditer('(?<=\\d )(am|pm)\\b', 句)]
_放滿 = re.compile('(?i)\\b(?P<是>was|were|is|are) (?:[a-z]+ly )?(?P<動>[a-z]+) (?P<介>with|into) (?=(?P<數>\\d[\\d,]*|x|[a-z]+(?:-[a-z]+)?) (?!more\\b|other\\b|additional\\b)[a-z]+)')

def _是過去分詞(字: str) -> bool:
    import 詞形
    原 = 詞形.動詞原形(字.lower())
    return bool(原) and 原 != 字.lower() and (not 字.lower().endswith(('ing', 's')))

def _不是人(字: str) -> bool:
    import 詞形
    from 基本 import 多義的
    return 字.islower() and 字 not in ('he', 'she', 'they', 'we', 'you', 'who', 'everyone', 'each') and ('人' not in 多義的.候選(詞形.幹(字) or 字))

def 被放滿(句) -> list:
    import 詞形
    from 基本 import 多義的
    from 基本.共用 import 表
    出 = []
    for m in _放滿.finditer(句):
        原 = 詞形.動詞原形(m['動'].lower())
        前 = re.findall('[A-Za-z]+', 句[:m.start()])
        if not _是數(m['數']) and m['數'] != 'x' or (原 not in 表()['放滿的動作' if m['介'] == 'with' else '切成的動作'] and (not (m['介'] == 'with' and _是過去分詞(m['動']) and 前 and _不是人(前[-1]) and (原 not in 表()['with是對象的動作'])))):
            continue
        if m['介'] == 'into' and (m['是'].lower() in ('is', 'are') or re.search('\\d', 句[:m.start()]) or (not 前) or ('食物' not in 多義的.候選(詞形.幹(前[-1].lower()) or 前[-1].lower()))):
            continue
        有 = {'was': 'had', 'were': 'had', 'is': 'has', 'are': 'have'}[m['是'].lower()]
        出.append((m.start(), m.end() - 1, [(有, m.start('是'))]))
    return 出
_地方在前 = re.compile('^[A-Z][a-z]+ (?i:the|a|an|his|her|their|its|my|our|this|that|each) (?P<處>(?:[a-z]+ )?(?!was\\b|were\\b)[a-z]+) (?P<動>(?:(?:was|were) )?(?P<末>[a-z]+)) (?=(?P<數>\\d[\\d,]*|[a-z]+(?:-[a-z]+)?) (?!more\\b|other\\b|additional\\b|of\\b)[a-z]+)')

def _地方動詞(句, 介們):
    import 詞形, 移轉字
    from 基本 import 多義的
    from 基本.共用 import 表
    m = _地方在前.match(句)
    if not m or 句.split()[0].lower() not in 介們 or (not _是數(m['數'])) or (not (_是過去分詞(m['末']) or m['末'] == 'lay')) or (移轉字.動詞表().get((原 := 詞形.動詞原形(m['末']))) and 原 not in 移轉字.字['放進去']):
        return None
    if m['處'].split()[-1] in 表()['代名詞'] or {'時間', '活動'} & {t for w in m['處'].split() for t in 多義的.候選(詞形.幹(w) or w)}:
        return None
    return m

def 地方在前(句) -> list:
    from 基本.共用 import 表
    m = _地方動詞(句, 表()['裝得下的介詞'])
    return [(m.start('動'), m.end('動'), [('were', m.start('動'))])] if m else []

def 旁邊在前(句) -> tuple:
    from 基本.共用 import 表
    m = _地方動詞(句, {*表()['在的介詞']} - {*表()['裝得下的介詞'], 'between', 'through', 'past', 'among', 'across'})
    return m.span('動') if m else ()

def 裝滿時(句) -> list:
    return [y for m in re.finditer('\\b(holds?|contains?)(?= \\S+ [a-z]+)[^.,;]*?((?:,? when| if) (?:it is |they are )?(?:completely )?full)(?=[.,])', 句) for y in ((m.start(1), m.end(1), [('can ', None), (re.sub('s$', '', m[1]), m.start(1))]), (m.start(2), m.end(2), []))]

def 燒完了(句) -> list:
    return [(m.start(), m.end(), [('went', m.start())]) for m in re.finditer('(?<=[a-z] )(?<!\\bwere )(?<!\\bwas )(?<!\\bare )(?<!\\bis )(?<!\\bhas )(?<!\\bhave )(?<!\\bhad )(?:burned|burnt)(?= out(?: |[.,!]))', 句)]

def 還在(句) -> list:
    出 = []
    for m in re.finditer('(?i)\\b(remains?)(?=(?: (?:in|on|at|inside) (?:the|his|her|their|its|a|each|[A-Z])[^?.,]*| now| altogether| in total| un(?:[a-z]+ed|sold|eaten|read|spent|cut|done))?[?.,])', 句):
        頭 = re.search('(?i)(?:\\bhow (many|much)\\b|(?:^|\\s)x\\b|(?:^|\\s)\\d+\\b)[^?.,;]*$', 句[:m.start()])
        if 頭 and (not re.search('(?i)\\b(?:will|would|can|could|must|should|to|did|does|do|not|that|which|who)\\b', 頭[0])):
            出.append((m.start(), m.end(), [('is ' if m[1].lower() == 'remains' else 'are ', m.start()), ('left', m.start() + 2)]))
    return 出
_每個那群 = re.compile('\\b(?P<全>[Ee]very|[Ee]ach) (?P<群>(?:[a-z]+ )?(?P<名>[a-z]+)) (?P<除>except(?: for)?|but) (?P<數>\\d[\\d,]*|[a-z]+)(?P<後>[.,;!?])')
_句首除了 = re.compile('^(?P<除>Except for|Except) (?P<誰>(?:[A-Z][a-z]+|(?:the|his|her|my|their|our) [a-z]+)(?: and (?:[A-Z][a-z]+|(?:the|his|her|my|their|our) [a-z]+))?), (?P<全>(?:every|no)(?:one|body)|nobody|no one|all (?:of )?(?:the|his|her|their) [a-z]+)(?= )')

def 每個除了幾個(句) -> list:
    import 詞形
    from 語形 import 構詞
    出 = []
    for m in _每個那群.finditer(句):
        if _是數(m['數']) and m['名'] not in ('page', 'room', 'question', 'problem', 'chapter', 'grade', 'number', 'floor', 'seat', 'day', 'track') and 構詞.複數(m['名']):
            出.append((m.start(), m.start('後'), [('All' if m['全'][0] == 'E' else 'all', m.start('全')), (' ', None), (m['除'].split()[0], m.start('除')), (' ', None), (m['數'], m.start('數')), (' of the ', None), (m['群'][:-len(m['名'])], m.start('群')), (構詞.複數(m['名']), m.start('名'))]))
    if (m := _句首除了.match(句)):
        出.append((0, m.end(), [(m['全'][0].upper() + m['全'][1:], m.start('全')), (' ', None), ('except', 0), (' ', None), (m['誰'], m.start('誰'))]))
    return 出

def 第幾頁(句) -> list:
    出 = []
    for m in re.finditer('(?P<從>from )?\\b(?P<名>pages|chapters|questions|problems|rooms) (?P<a>\\d+) (?P<到>through|thru|to|-) (?P<b>\\d+)\\b', 句):
        單 = m['名'][:-1]
        出.append((m.start('名'), m.end(), [*([] if m['從'] else [('from ', None)]), (單, m.start('名')), (' ', None), (m['a'], m.start('a')), (' ', None), ('to', m.start('到')), (' ' + 單 + ' ', None), (m['b'], m.start('b'))]))
    return 出

def 第幾和第幾(句) -> list:
    import 詞形
    from 常識 import 問值
    出 = []
    for m in re.finditer('\\b[Tt]he (?P<列>[a-z]+(?:, [a-z]+)*,? and) (?P<末>[a-z]+) (?P<名>[a-z]+)\\b', 句):
        序 = [k for k in re.finditer('[a-z]+', m['列']) if k[0] != 'and']
        if not all((問值.問(k, '第幾') for k in (*(x[0] for x in 序), *([] if m['末'] == 'last' else [m['末']])))):
            continue
        單 = 詞形.幹(m['名']) or m['名']
        出 += [(迄, 迄, [(' ', None), (單, m.start('名'))]) for k in 序 for 迄 in [m.start('列') + k.end()]]
        出 += [(k.start() + m.start('列'), k.start() + m.start('列'), [('the ', None)]) for k in 序[1:]]
        出.append((m.start('末'), m.start('末'), [('the ', None)]))
        if 單 != m['名']:
            出.append((m.start('名'), m.end('名'), [(單, m.start('名'))]))
    return 出

def 句尾的編號(句) -> list:
    return [(m.start(), m.start(), [(' ', None)]) for m in re.finditer('(?<=[a-z] [A-Z])\\.$', 句) if re.search('\\b([A-Z][a-z]+) [A-Z](?:,| and)', 句)]

def 一個樣子一份(句) -> list:
    from 份與整體 import _詞 as 樣表
    from 基本.共用 import 表
    出 = []
    for m in re.finditer('\\b(?P<列>[A-Za-z]+(?:, [A-Za-z]+)*,? and [A-Za-z]+) (?P<名>[a-z]+)\\b', 句):
        字們 = [k for k in re.finditer('[A-Za-z]+', m['列']) if k[0] != 'and']
        樣 = [k[0].lower() for k in 字們]
        if len({*樣}) != len(樣) or not (any(({*樣} <= {*組} for 組 in 樣表['互斥組'].values())) or all((k[0][0].isupper() and k[0].lower() in 表()['時間字'] for k in 字們))) or (not _是多數(m['名'])) or re.search('(?i)(?:\\d|\\b(?:a|an|' + _或(數詞.整數詞()) + ')) $', 句[:m.start()]):
            continue
        if len(樣) == 2 and (not re.match('(?: (?:are|were))? (?:both|each)\\b', 句[m.end():])) and (not re.search('\\d[\\d.,]*\\d? and \\$?\\d[\\d.]*(?: [a-z]+)*(?=[.,?])', 句)):
            continue
        出 += [(迄, 迄, [(' ', None), (m['名'], m.start('名'))]) for k in 字們[:-1] for 迄 in [m.start('列') + k.end()]]
    return 出

def 還有多久(句) -> list:
    return [(m.end(1), m.end(1), [(' are there', None)]) for m in re.finditer('\\b([Hh]ow many [a-z]+)(?= (?:until|till|before) (?:the|his|her|their|my|our|[A-Z])[^,]*\\?$)', 句)]

def 另外多付(句) -> list:
    return [(m.start('數'), m.end(), [(m['數'], m.start('數')), (' ', None), ('extra', m.start('多')), (' ', None), (m['物'], m.start('物'))]) for m in re.finditer('(?<![$\\d.])(?P<數>\\d[\\d.,]*) (?P<物>[a-z]+s) (?P<多>extra)(?= (?:for|to|on|in|each|per|every)\\b|[.,?])', 句)]

def 用錢付(句) -> list:
    return [(m.start(1), m.end(1), [('with', m.start(1))]) for m in re.finditer('\\b(?:pays?|paid|paying) (using)(?= )', 句)]

def 比完又說一次(句) -> list:
    誰 = '(?:[A-Z][a-z]+(?: and [A-Z][a-z]+)?|he|she|they|it|(?:the|his|her|their) [a-z]+(?: [a-z]+)?)'
    if (m := (re.search(f'\\b(?P<前>[a-z]+) \\$?\\d[^,;]* than (?:{誰}|an? [a-z]+(?: [a-z]+)?|[A-Z][a-z]+ [A-Z])(?P<掉> (?P=前))(?=[.?!]?$)', 句) or re.search(f'\\b(?:has|have|had)\\b[^,;]* than {誰}(?P<掉> (?:has|have|had))(?=[.?!]?$)', 句))):
        return [(m.start('掉'), m.end('掉'), [])]
    if (m := re.search('^(?:[^,;]*, )?(?P<誰>[A-Z][a-z]+|He|She|They)\\b[^,;]*? (?P<動>[a-z]+) [^,;]* than (?P<掉>(?P<又>he|she|they|[A-Z][a-z]+) (?P=動) )(?=(?:on|in|at|last|yesterday|the day)\\b)', 句)):
        if m['又'][0].islower() or m['又'] == m['誰']:
            return [(m.start('掉'), m.end('掉'), [])]
    return []

def 存的錢(句) -> list:
    if len(re.findall('\\d[\\d,.]*', 句)) != 1:
        return []
    錢 = '(?:\\$ ?\\d[\\d,]*(?:\\.\\d+)?|\\d[\\d,]*(?:\\.\\d+)? dollars)'
    if (m := (re.search(f'(?<=\\b(?:has|had) )(?P<一>{錢})(?P<尾> (?:in|of) (?:(?:his|her|their) )?savings)(?=[.?!]?$)', 句) or re.search(f'(?<=\\bhave )(?P<一>{錢})(?P<尾> (?:in|of) (?:their )?savings)(?=[.?!]?$)', 句))):
        return [(m.start('尾'), m.end('尾'), [])]
    if (m := re.search(f'\\b(?:has|had|have) (?P<掉>(?:an? (?:total )?balance|savings|a savings) of )(?={錢}[.?!]?$)', 句)):
        return [(m.start('掉'), m.end('掉'), [])]
    if (m := re.match(f"(?P<誰>[A-Z][a-z]+)(?P<掉>'s (?:total )?savings (?P<是>are|were|is|was|total|totaled)) (?={錢}[.?!]?$)", 句)):
        return [(m.start('掉'), m.end('掉'), [(' ', None), ('had' if m['是'] in ('were', 'was', 'totaled') else 'has', m.start('是'))])]
    return []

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
    return 數.取值(字, 相對=True) is not None

def 跟誰比(句) -> list:
    from 基本.共用 import 表
    from 詞網帳 import wn
    用 = 表()['用處']
    return [(m.start(), m.end(), [('than', m.start())]) for m in re.finditer('\\b(?:as )?compared (?:to|with)\\b', 句) if any((w in 用['比多少'] or (w.endswith('er') and w not in 用['另外的'] and (wn.synsets(w, 'a') or wn.synsets(w, 'r'))) for w in re.findall('[a-z]+', 句[:m.start()].lower()))) and (not re.search('\\bthan\\b', 句))]

def 每一個的(句) -> list:
    return [(m.start(), m.end(), [('Everyone' if m[0][0].isupper() else 'everyone', m.start())]) for m in re.finditer("\\b[Ee]verybody\\b(?!')", 句)] + [(m.start(), m.end(), [('Each' if m[0][0].isupper() else 'each', m.start())]) for m in re.finditer('\\b(?:[Ee]very|[Ee]ach) (?:single )?one(?= of (?:the|his|her|their|its|my|these|those)\\b)', 句)]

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

@lru_cache(maxsize=1)
def _零度式():
    字 = _或(數詞.整數詞())
    數形 = f'(?:\\d[\\d.]*|(?:{字})(?:-(?:{字}))?)'
    度 = '(degrees?(?: celsius| fahrenheit)?)'
    return (re.compile(f'(?i)(?<![-\\d.])\\b({數形}) {度} (below|above) (?:zero|0)\\b(?! degrees)'), re.compile(f'(?i)(?<![-\\d.])\\bminus ({數形}) {度}\\b'), re.compile(f'(?i)\\b(a|an|one|{數形}) (decades?|centur(?:y|ies))\\b'))

def 零度以下(句) -> list:
    低 = 句.lower()
    if 'zero' not in 低 and '0' not in 低 and ('minus' not in 低):
        return []
    import 數
    式1, 式2, _ = _零度式()
    出 = []
    if 'below' in 低 or 'above' in 低:
        for m in 式1.finditer(句):
            值 = m[1] if m[1][0].isdigit() else str(數.取值(m[1])) if 數.取值(m[1]) is not None else ''
            if 句[:m.start()].endswith('/'):
                continue
            if 值:
                符 = '-' if m[3].lower() == 'below' else ''
                出.append((m.start(), m.end(), [(符 + 值 + ' ', m.start(1)), (m[2], m.start(2))]))
    if 'minus' in 低:
        for m in 式2.finditer(句):
            if any((m.start() < b and a < m.end() for a, b, _ in 出)):
                continue
            值 = m[1] if m[1][0].isdigit() else str(數.取值(m[1])) if 數.取值(m[1]) is not None else ''
            if 值:
                出.append((m.start(), m.end(), [('-', None), (值, m.start(1)), (' ', None), (m[2], m.start(2))]))
    return 出

def 幾十年(句) -> list:
    低 = 句.lower()
    if 'decade' not in 低 and 'centur' not in 低:
        return []
    import 數
    _, _, 式3 = _零度式()
    出 = []
    for m in 式3.finditer(句):
        w = m[1].lower()
        v = Fraction(1) if w in ('a', 'an', 'one') else Fraction(w) if w[0].isdigit() else 數.取值(w)
        if v is None:
            continue
        乘 = 10 if m[2].lower().startswith('decade') else 100
        年 = v * 乘
        年字 = str(int(年)) if 年.denominator == 1 else str(float(年))
        出.append((m.start(), m.end(), [(年字, m.start(1)), (' ', None), ('years', m.start(2))]))
    return 出
_列 = re.compile('\\b(?P<列>\\d[\\d.]*(?:, \\d[\\d.]*)*,? and )(?P<末>\\d[\\d.]*) (?P<物>[a-z]+/[a-z]+|[a-z]+(?: per [a-z]+)?(?: of [a-z]+)?)\\b(?P<再> [a-z]+\\b)?')

@lru_cache(maxsize=1)
def _字列():
    字 = _或(數詞.整數詞())
    字 = f'(?:{字})(?:-(?:{字}))?'
    return re.compile(f'\\b(?P<列>{字}(?:, {字})+,? and )(?P<末>{字}) (?P<物>[a-z]+/[a-z]+|[a-z]+(?: per [a-z]+)?(?: of [a-z]+)?)\\b(?P<再> [a-z]+\\b)?')

def 共用的名詞(句) -> list:
    import 詞形
    from 補省略 import _量形 as 量形
    出 = []
    for m in [*_列.finditer(句), *_字列().finditer(句)]:
        首, 物 = (m['物'].split()[0], m['物'])
        if m['再'] and m['物'] == 首 and _是修飾(首) and _是多數(m['再'].strip()):
            首, 物 = (m['再'].strip(), m['物'] + m['再'])
        if ',' not in m['列'] and re.search('\\w \\b(?:box|[A-Z][a-z]+) $', 句[:m.start()]):
            continue
        if re.search('(?i)\\b(?:between|from|ages?|grades?|pages?|numbers?|rooms?|chapters?) $', 句[:m.start()]) or ((詞形.幹(首) or 首) == 首 and 首 not in _單複同形() and (m['物'] not in _縮())):
            continue
        多高 = m['再'] if m['再'] and m['再'].strip() in 量形 else ''
        for n in re.finditer('\\d[\\d.]*' if m['列'][0].isdigit() else '\\b(?!and\\b)[a-z]+(?:-[a-z]+)?', m['列']):
            迄 = m.start() + n.end()
            if 句[m.start() + n.start() - 1:m.start() + n.start()] == '$':
                continue
            出.append((迄, 迄, [(' ' + _縮().get(物, 物) + 多高, None)]))
    return 出

def _是多數(字: str) -> bool:
    import 詞形, 文法部件
    return (詞形.幹(字) or 字) != 字 or 單複同形的(字)

def 單複同形的(字: str) -> bool:
    return 字 in _動物同形()

@lru_cache(maxsize=1)
def _動物同形() -> frozenset:
    import json
    from pathlib import Path
    return frozenset(json.loads((Path(__file__).parents[1] / '常識' / '動作配什麼.json').read_text(encoding='utf-8'))['單複同形'].split())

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
