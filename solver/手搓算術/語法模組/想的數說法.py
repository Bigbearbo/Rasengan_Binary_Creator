# -*- coding: utf-8 -*-
from __future__ import annotations
import re
from functools import lru_cache
import 數詞
from 基本.查 import 字式
_k = '(\\d+(?:\\.\\d+)?)'
_它 = '(?:an? (?:certain |mystery |secret |unknown )?number|(?:the|my|his|her|that|this|your) (?:mystery |secret |unknown |original )?(?:number|result|answer|product|sum|quotient|difference|total)|it|that|this)'
_倍 = {'doubl': 2, 'tripl': 3, 'quadrupl': 4}
_步 = [(f'(?:multipl(?:y|ies|ied|ying) )(?:{_它} )?by {_k}', 'multiply {n} by {k}'), (f'divid(?:e|es|ed|ing) (?:{_它} )?by {_k}', 'divide {n} by {k}'), (f'add(?:s|ed|ing)? {_k}(?: (?:more )?to {_它})?', 'add {k}{to}'), (f'(?:subtract(?:s|ed|ing)?|t(?:ake|akes|ook|aking) away) {_k}(?: from {_它})?', 'subtract {k}{從}'), (f'(?:increas(?:e|es|ed|ing) (?:{_它} )?by) {_k}', 'add {k}{to}'), (f'(?:(?:decreas|reduc)(?:e|es|ed|ing) (?:{_它} )?by) {_k}', 'subtract {k}{從}'), (f'{_k} (?:is|was) (?:then )?added(?: to {_它})?', 'add {k}{to}'), (f'{_k} (?:is|was) (?:then )?(?:subtracted|taken away)(?: from {_它})?', 'subtract {k}{從}'), (f'halv(?:e|es|ed|ing)(?: {_它})?', 'divide {n} by 2')]
_得 = f'(?:(?:the|his|her|my|your) (?:final |end )?(?:result|answer|number|total) (?:is|was|equals)|(?:<誰> )?(?:gets?|got|getting|ends? up with|ended up with|has|had|gives?|gave|equals?|equaled|to (?:get|give|make|obtain|reach))|(?:is|was)) {_k}|{_k} (?:is|was) left'
_開 = f'(?:<誰> )?(?:(?:am|is|was) thinking of|thinks? of|thought of|picks?|picked|chooses?|chose|starts? with|started with|begins? with|began with|takes?|took|take) an? (?:certain |mystery |secret )?number|(?:what|which) number|an? (?:certain |mystery |secret )?number'
_問尾 = re.compile("^(?:(?:what|which) (?:is|was) (?:the|my|his|her|your|[A-Z][a-z]+'s) (?:original |starting |mystery |secret |unknown |first )?number|(?:what|which) (?:original |starting )?number did (?:he|she|i|you|they|[A-Z][a-z]+) (?:start with|choose|pick|think of|begin with|take)|(?:what|which) (?:is|was) the number (?:he|she|i|you|they|[A-Z][a-z]+) (?:started with|chose|picked|thought of)|find (?:the|my|his|her|[A-Z][a-z]+'s) (?:original |starting |mystery |secret |unknown )?number)[?.]$", re.I)

def _切段(身: str) -> list:
    return [x.strip() for x in re.split('(?:\\s*[.;,]\\s+|\\s+and\\s+|^|\\s+)(?:and\\s+)?(?:then\\s+|next,?\\s+|finally,?\\s+)|\\s*[.;,]\\s+(?:and\\s+)?|\\s+and\\s+', 身) if x and x.strip()]

def _一步步(句們: list) -> str:
    尾 = 句們[-1]
    if _問尾.match(尾):
        身 = ' '.join(句們[:-1])
    elif (m := re.match('^(?:What|Which) number,? (?=(?:when |if )?[a-z]+(?:ed)\\b)(.+)\\?$', 尾)) and len(句們) == 1:
        身 = m[1]
    elif (m := re.match('^(?:What|Which) (?:is|was) the number (?:if|when) (.+)\\?$', 尾)) and len(句們) == 1:
        身 = m[1]
    else:
        return ''
    全 = re.sub('\\b[A-Z][a-z]+\\b', lambda w: 數詞.整數詞() and str(數詞.整數詞()[w[0].lower()]) if w[0].lower() in 數詞.整數詞() else w[0], 身)
    人 = '(?:i|you|he|she|they|we|[A-Z][a-z]+)'
    全 = re.sub('\\b[a-z]+\\b', lambda w: str(數詞.整數詞()[w[0]]) if w[0] in 數詞.整數詞() and w[0] not in ('a', 'an') else w[0], 全).rstrip('.')
    全 = re.sub('\\b(is|was) then\\b', '\\1', 全)
    全 = re.sub(f'\\b(subtract(?:s|ed|ing)?|t(?:ake|akes|ook|aking) away|add(?:s|ed|ing)?) (\\d+) (from|to) (?:(\\d+) times|(twice)) (an? number|it)\\b', lambda m: f'multiply {m[6]} by {m[4] or 2} and {m[1]} {m[2]}', 全, flags=re.I)
    全 = re.sub('\\b(?:this|that|which) (?=(?:gives?|gave|equals?|is|was) \\d)', '', 全, flags=re.I)
    全 = re.sub('\\b(to (?:get|give|make|obtain|reach) \\d)', ', \\1', 全)
    全 = re.sub('(?<!to )\\b((?:gives?|gave|equals?|equaled) \\d)', ', \\1', 全)
    步, 得, 開 = ([], None, False)
    for 段 in _切段(全):
        段 = re.sub('^(?:when|if|after|suppose|first|now|so|then)\\b,? *', '', 段, flags=re.I)
        段 = re.sub('^(?:it|the (?:result|number|answer)) (?:is|was) (?=[a-z]+ed\\b)', '', 段, flags=re.I)
        段 = re.sub('^an? (?:certain |mystery |secret )?number (?:is|was )?\\s*(?=[a-z]+ed\\b)', '', 段, flags=re.I)
        if not 段:
            continue
        if not 步 and re.fullmatch(_開.replace('<誰>', 人), 段, re.I):
            開 = True
            continue
        if (m := re.fullmatch(_得.replace('<誰>', 人), 段, re.I)):
            if 得 is not None or not 步:
                return ''
            得 = m[1] or m[2]
            continue
        光 = re.sub(f'^{人} (?=[a-z]+)', '', 段, flags=re.I) if not re.match('(?i)(?:multipl|divid|add|subtract|doubl|tripl|quadrupl|halv|increas|decreas|reduc|tak)', 段) else 段
        if 得 is not None:
            return ''
        if (m := re.fullmatch(f'(doubl|tripl|quadrupl)(?:e|es|ed|ing)(?: {_它})?', 光, re.I)):
            步.append(('multiply {n} by {k}', str(_倍[m[1].lower()])))
            continue
        for 式, 寫 in _步:
            if (m := re.fullmatch(式, 光, re.I)):
                步.append((寫, m[1] if m.groups() else ''))
                break
        else:
            return ''
    if 得 is None or not 步 or len(步) > 4:
        return ''
    寫的 = [寫.format(n='a number' if i == 0 else 'the result', k=k, to=' to a number' if i == 0 else '', 從=' from a number' if i == 0 else '') for i, (寫, k) in enumerate(步)]
    連 = 寫的[0] if len(寫的) == 1 else ' and '.join(寫的) if len(寫的) == 2 else ', '.join(寫的[:-1]) + ', and ' + 寫的[-1]
    return f'If you {連}, you get {得}. What is the number?'
_兩 = '(?:two|2)'
_n = '(-?\\d+(?:\\.\\d+)?)'
_和 = [f'^(?:Their|Its) (?P<算>sum|difference) is {_n}\\.$', f'^The (?P<算>sum|difference) (?:of|between) (?:them|(?:the|these) (?:{_兩} )?numbers) is {_n}\\.$', f'^(?:The|These|Together,? the|Together,? they) (?:{_兩} )?(?:numbers )?(?:add up to|total|sum to) {_n}\\.$', f'^{_兩} numbers (?:add up to|total|sum to|have a sum of) {_n}\\.$', f'^The (?:sum|total) of {_兩} numbers is {_n}\\.$']

def _兩個數(句們: list) -> str:
    q = re.match('^(?:What|Which) (?:is|was) the (larger|smaller|greater|bigger|lesser) (?:number|one|of the (?:two |2 )?numbers|of the two)\\?$|^Find the (larger|smaller|greater|bigger|lesser) (?:number|one)\\.$', 句們[-1], re.I)
    if not q or len(句們) not in (2, 3):
        return ''
    問 = 'larger' if (q[1] or q[2]).lower() in ('larger', 'greater', 'bigger') else 'smaller'
    和, 比 = ([], [])
    身 = []
    for s in 句們[:-1]:
        s = re.sub('^A pair of numbers has ', 'Two numbers have ', s)
        if (m := re.match(f'^({_兩} numbers) differ by {_n} and ((?:add up to|total|sum to) {_n})\\.$', s, re.I)):
            身 += [f'Their difference is {m[2]}.', f'{m[1]} {m[3]}.']
        elif (m := re.match(f'^({_兩} numbers (?:add up to|total|sum to) {_n}) and differ by {_n}\\.$', s, re.I)):
            身 += [f'{m[1]}.', f'Their difference is {m[3]}.']
        elif (m := re.match(f'^The (larger|greater|bigger)( of (?:the )?{_兩} numbers| number| one)? exceeds the (?:smaller|other|lesser)(?: number| one)? by {_n}\\.$', s, re.I)):
            身.append(f'The larger number is {m[3]} more than the smaller number.')
        else:
            身.append(re.sub('(\\S+ times) as (?:large|big|great|much) as (?=the )', '\\1 ', s))
    for s in 身:
        s = re.sub('^One(?: of (?:them|the (?:two |2 )?numbers|the two))? is ', 'One number is ', s)
        if (m := re.match(f'^{_兩} numbers have an? (sum|difference) of {_n} and an? (sum|difference) of {_n}\\.$', s, re.I)):
            和 += [(m[1], m[2]), (m[3], m[4])]
        elif (m := next((m for 式 in _和 if (m := re.match(式, s, re.I))), None)):
            和.append((m.groupdict().get('算') or 'sum', m.groups()[-1]))
        elif (m := re.match('^(?:One|A) number is (.+? (?:than|times)|twice|double|half) (?:another|the other|a second)(?: number| one)?\\.$', s, re.I)):
            比.append(f'One number is {m[1]} the other.')
        elif (m := re.match(f'^The (larger|smaller|greater|bigger) (?:of (?:the )?{_兩} numbers|number|one)? ?is (.+? (?:than|times)|twice|double|half) the (?:larger|smaller|greater|bigger|other|lesser)(?: number| one)?\\.$', s, re.I)):
            大 = m[1].lower() != 'smaller'
            比.append(f"The {('larger' if 大 else 'smaller')} number is {m[2]} the {('smaller' if 大 else 'larger')} number.")
        else:
            return ''
    if len(和) == 2 and (not 比) and ({a.lower() for a, _ in 和} == {'sum', 'difference'}):
        d = {a.lower(): v for a, v in 和}
        return f"The sum of two numbers is {d['sum']} and their difference is {d['difference']}. What is the {問} number?"
    if len(和) == 1 and len(比) == 1:
        return f'The {和[0][0].lower()} of two numbers is {和[0][1]}. {比[0]} What is the {問} number?'
    return ''
_大字 = {'larger', 'greater', 'bigger', 'higher', 'largest', 'greatest', 'biggest', 'highest'}
_小字 = {'smaller', 'lesser', 'lower', 'smallest', 'lowest', 'least'}
_和字 = {'sum', 'sums', 'total', 'totals', 'add', 'adds', 'added', 'together', 'altogether', 'combined', 'summed'}
_差字 = {'differ', 'differs', 'difference', 'exceed', 'exceeds', 'exceeding', 'than', 'apart', 'short', 'subtracting'}
_閒字 = {'the', 'a', 'an', 'of', 'one', 'two', 'other', 'another', 'second', 'first', 'number', 'numbers', 'integer', 'integers', 'secret', 'think', 'leaves', 'yet', 'that', 'combined', 'them', 'they', 'it', 'is', 'are', 'was', 'their', 'its', 'these', 'by', 'to', 'up', 'have', 'has', 'with', 'between', 'and', 'in', 'make', 'makes', 'equal', 'equals', 'give', 'gives', 'whole', 'pair', 'positive', 'certain', 'more', 'less', 'when', 'whereas', 'while', 'whose', 'from', 'falls', 'fall', 'if'} | _大字 | _小字
_問閒 = {'what', 'which', 'is', 'the', 'of', 'two', 'number', 'numbers', 'one', 'value', 'and', 'its', 'it', 'them', 'these', 'must', 'be', 'integer', 'integers', 'whole', 'positive', 'that'}

def _認字兩個數(句們: list) -> str:
    from 比例的說法 import _寫成數字
    from 和差的認字 import 問成平句
    from 整體的幾成 import 身和問
    全 = ' '.join(句們)
    if not re.search('\\b[Ww]hich [^.?]+, and what\\b', 全):
        前們, 問 = 身和問(全)
        句們 = [*前們, 問]
    if (m := (re.match('^(.*\\b(?:of|between) (?:the )?(?:two|2) (?:numbers|integers)) whose (.+)\\?$', 句們[-1]) if 句們 else None)):
        句們 = [*句們[:-1], f'The {m[2]}.', m[1] + '?']
    if len(句們) not in (2, 3):
        return ''
    問 = re.findall('[a-z]+', 問成平句(句們[-1]).lower())
    向 = {'larger' if w in _大字 else 'smaller' for w in 問 if w in _大字 | _小字}
    if len(向) != 1 or re.search('\\d', re.sub('\\b[12]\\b', '', 句們[-1])) or set(問) - _問閒 - _大字 - _小字:
        return ''
    身 = ' ; '.join((x.rstrip('.') for x in 句們[:-1]))
    身 = re.sub('\\b(?:[Tt]wo|2) (?=(?:[a-z]+ ){0,2}(?:numbers|integers)\\b)|\\b(?:[Oo]ne|1) (?=(?:number|of|is|exceeds|exceeding|more)\\b)', '', 身)
    身 = re.sub('(?i)\\b(?:added )?(together|altogether|combined), (?=(?:they|the|these)\\b)', '\\1 ', 身)
    段們 = [x.strip() for x in re.split('\\s*;\\s*|, (?:whereas|while) |,? and (?=(?:one|the|their|its|they|together|altogether|differ|exceed|add|a|an|have|has|is)\\b|exceeds)|, (?=(?:their|its|they|together|altogether|with|the|one|differing)\\b)', 身) if x.strip()]
    得 = {}
    for x in 段們:
        x = _寫成數字(x)
        數, 字 = (re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w%])', x), set(re.findall('[a-z]+', x.lower())))
        if 字 - _閒字 - _和字 - _差字:
            return ''
        if not 數 and (not 字 & (_和字 | _差字)):
            continue
        種 = [k for k, w in (('sum', _和字), ('difference', _差字)) if 字 & w]
        if len(數) != 1 or len(種) != 1 or 種[0] in 得 or ('than' in 字 and (not 字 & (_大字 | _小字 | {'more', 'less'}))):
            return ''
        得[種[0]] = 數[0]
    if len(得) != 2 or float(得['sum']) < float(得['difference']):
        return ''
    return f"The sum of two numbers is {得['sum']} and their difference is {得['difference']}. What is the {向.pop()} number?"
_X = '(?:an?|the|some) (?:(?:certain|mystery|secret|unknown|given) )*number|(?:the |an? )?unknown'
_倍字 = '(?:(?P<k>\\d+(?:\\.\\d+)?) times|(?P<二>twice|double|half)(?: of)?)'
_尾步 = [(f'(?:multiplied|scaled) by {_k}', '倍'), (f'divided by {_k}', '分'), (f'(?:increased|raised) by {_k}', '多'), (f'(?:decreased|reduced|lessened|diminished) by {_k}', '少'), ('(doubl|tripl|quadrupl)ed', '倍'), ('halved', '半')]

def _說式子(文: str):
    文 = re.sub('^the (?:result|answer|outcome) (?:of|when|from) (?=[a-z]+ing\\b)', '', 文.strip().strip(','))
    if re.fullmatch(_X, 文):
        return ('x', [])
    if re.fullmatch(_k, 文):
        return (文, [])

    def 再(裡, *步):
        果 = _說式子(裡)
        return (果[0], [*果[1], *步]) if 果 else None
    if (m := re.fullmatch('(?P<前>.+?),? (?:(?:and )?then |and |when (?:it is )?|once )?(?P<步>(?:multiplied|scaled|divided|increased|raised|decreased|reduced|lessened|diminished) by \\d+(?:\\.\\d+)?|doubled|tripled|quadrupled|halved)', 文)):
        for 式, 動 in _尾步:
            if (n := re.fullmatch(式, m['步'])):
                return 再(m['前'], ('分', '2') if 動 == '半' else (動, str(_倍.get(n[1], n[1]))))
    for 式, 動 in ((f'adding {_k} to (.+)', '多'), (f'(?:subtracting|taking(?: away)?|removing|deducting) {_k}(?: away)? from (.+)', '少'), ('(?:multiplying|dividing|increasing|decreasing|reducing) (.+) by (\\d+(?:\\.\\d+)?)', ''), ('(doubl|tripl|quadrupl|halv)ing (.+)', '')):
        if (m := re.fullmatch(式, 文)):
            if 動:
                return 再(m[2], (動, m[1]))
            if m[2].replace('.', '').isdigit():
                return 再(m[1], ({'mul': '倍', 'div': '分', 'inc': '多'}.get(文[:3], '少'), m[2]))
            return 再(m[2], ('分', '2') if m[1] == 'halv' else ('倍', str(_倍[m[1]])))
    if (m := re.fullmatch(f'(?:the )?(?P<算>sum|total|difference|product|quotient) (?:of|between) (?P<甲>.+?) and (?P<乙>.+)', 文)):
        甲, 乙 = (m['甲'], m['乙'])
        if re.fullmatch(_k, 甲) and m['算'] in ('sum', 'total', 'product'):
            甲, 乙 = (乙, 甲)
        return 再(甲, ({'sum': '多', 'total': '多', 'difference': '少', 'product': '倍', 'quotient': '分'}[m['算']], 乙)) if re.fullmatch(_k, 乙) else None
    if (m := re.fullmatch(f'{_k} (more|greater|larger|less|fewer|smaller) than (.+)', 文)):
        return 再(m[3], ('多' if m[2] in ('more', 'greater', 'larger') else '少', m[1]))
    if (m := re.fullmatch(f'(?P<甲>.+?) (?P<算>plus|minus|and|less) {_k}(?: more)?', 文)):
        if m['算'] != 'and' or 文.endswith(' more'):
            return 再(m['甲'], ('多' if m['算'] in ('plus', 'and') else '少', m[3]))
    if (m := re.fullmatch(f'{_k} plus (.+)', 文)):
        return 再(m[2], ('多', m[1]))
    if (m := re.fullmatch(f'{_倍字} (?:as (?:much|large|big|great) as )?(?P<裡>.+)', 文)):
        if re.search(' (?:plus|minus) ', m['裡']) and (not m['裡'].startswith(('the sum', 'the difference'))):
            return None
        return 再(m['裡'], ('分', '2') if m['二'] == 'half' else ('倍', m['k'] or '2'))
    return None
_等 = '(?: is equal to| is the same as| is| was| equals?| gives?| gave| makes?| yields?| results in| produces?| leaves| comes to| totals)'
_反 = {'多': '少', '少': '多', '倍': '分', '分': '倍'}
_步寫 = {'多': 'add {k}{to}', '少': 'subtract {k}{從}', '倍': 'multiply {n} by {k}', '分': 'divide {n} by {k}'}

@lru_cache(None)
def _問數():
    import 拔問
    return re.compile('^(?:(?:what|which) (?:is|was)|<令>|name|identify|state) (?:the|that|this)(?: (?:original|starting|unknown|mystery|secret|certain|missing))* (?:number|value|unknown)(?: (?P<後>(?:plus|minus) \\d+|(?:multiplied|divided|increased|decreased|reduced) by \\d+|doubled|tripled|halved))?[?.]$|^(?:what|which) (?:value|number) (?:satisfies|fits|makes|fulfills) (?:this|that|the|it)(?: (?:relationship|condition|statement|equation|description|sentence|true))*\\?$|^what (?:could|must|can) the number be\\?$'.replace('<令>', '|'.join(拔問.命令詞())), re.I)

def _式子(句們: list) -> str:
    if len(句們) == 3 and re.fullmatch("(?:[A-Z][a-z]*|I) (?:am|is|was|'m)?\\s?(?:thinking|thinks|thought|think) of an? (?:[a-z]+ )?number\\.", 句們[0]):
        句們 = [re.sub('\\b(?:my|the|this|his|her|that) (?:[a-z]+ )?number\\b', 'a number', 句們[1]), re.sub('\\b(?:my|his|her) (?=(?:[a-z]+ )?number\\b)', 'the ', 句們[2])]
    if len(句們) != 2 or not (q := _問數().match(句們[1])):
        return ''
    字 = 數詞.整數詞()
    句 = re.sub('\\b[a-z]+\\b', lambda w: str(字[w[0]]) if w[0] in 字 and w[0] not in ('a', 'an') else w[0], 句們[0].rstrip('.').lower())
    句 = re.sub('^(?:if|when|suppose|suppose that) ', '', 句)
    組 = set()
    if (m := re.fullmatch(f'(.+?),? exceeds (.+) by {_k}', 句)):
        甲, 乙 = (_說式子(m[1]), _說式子(m[2]))
        組 |= {(甲[0], (*甲[1], ('少', m[3])), 乙[0], tuple(乙[1]))} if 甲 and 乙 else set()
    for m in re.finditer(_等 + '(?= )', 句):
        甲, 乙 = (_說式子(句[:m.start()]), _說式子(句[m.end():]))
        if 甲 and 乙:
            組.add((甲[0], tuple(甲[1]), 乙[0], tuple(乙[1])))
    if len(組) != 1:
        return ''
    甲底, 甲步, 乙底, 乙步 = next(iter(組))
    if (甲底 == 'x') == (乙底 == 'x'):
        return ''
    if 乙底 == 'x':
        甲底, 甲步, 乙底, 乙步 = (乙底, 乙步, 甲底, 甲步)
    問步 = _說式子('a number ' + q['後'].lower())[1] if q['後'] else []
    步 = [*((_反[動], k) for 動, k in reversed(問步)), *甲步, *((_反[動], k) for 動, k in reversed(乙步))]
    if not 步 or len(步) > 4:
        return ''
    寫的 = [_步寫[動].format(n='a number' if i == 0 else 'the result', k=k, to=' to a number' if i == 0 else '', 從=' from a number' if i == 0 else '') for i, (動, k) in enumerate(步)]
    連 = 寫的[0] if len(寫的) == 1 else ' and '.join(寫的) if len(寫的) == 2 else ', '.join(寫的[:-1]) + ', and ' + 寫的[-1]
    return f'If you {連}, you get {乙底}. What is the number?'

def _多幾成(句們: list) -> str:
    if len(句們) != 2 or not _問尾.match(句們[1]):
        return ''
    m = re.match(f'^(?:(?:When|If) )?an? number (?:is )?(increased|decreased|reduced) by {_k} ?(?:%|percent),? (?:is|equals|the result is|it is|it becomes|you get) {_k}\\.$', 句們[0], re.I)
    if not m or float(m[2]) != int(float(m[2])):
        return ''
    成 = 100 + (1 if m[1].lower() == 'increased' else -1) * int(float(m[2]))
    return f'{成} percent of a number is {m[3]}. What is the number?' if 成 > 0 else ''

def 照題(題: str) -> str:
    if not re.search('\\b(?:numbers?|integers?|unknown)\\b', 題, re.I):
        return 題
    import 題文正規
    句們 = [x.strip() for x in 題文正規.切句(題) if x.strip()]
    if not 句們 or len(句們) > 8:
        return 題
    return _多幾成(句們) or _兩個數(句們) or _認字兩個數(句們) or _一步步(句們) or _式子(句們) or 題
if __name__ == '__main__':
    import sys
    for q in sys.argv[1:]:
        print(照題(q))
