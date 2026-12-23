# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import 題文正規
from fractions import Fraction as F
import 引擎請求開關
import 所求

def _開(名):
    return os.environ.get(名, '1') not in ('0', 'false', 'False')

def _數詞():
    import 思考迴圈 as T
    return T._數詞

def _數字串(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else str(float(v)) if (v * 100).denominator == 1 else f'{v.numerator}/{v.denominator}'
_擋 = re.compile('\\b(?:dozens?|half|halves|twice|double|triple|thrice|percent|quarter|thirds?|fourths?|fifths?|sevenths?|eighths?)\\b|%|\\d/\\d', re.I)

def _切(q):
    q = re.sub('\\b(Mr|Mrs|Ms|Dr|St|Jr)\\.\\s+', '\\1 ', q.strip())
    m = re.search('([^.!?]*\\?)\\s*$', q)
    if not m:
        return (q, '')
    return (q[:m.start()].strip(), m.group(1).strip())

def _數們(s):
    import 數 as _數模
    return _數模.相容(s, _數詞())
_量單 = '(?:milliliters?|liters?|meters?|centimeters?|millimeters?|kilometers?|grams?|kilograms?|ounces?|pounds?|inches|inch|feet|foot|yards?|miles?|seconds?|minutes?|hours?|days?|weeks?|months?|years?|cents?|quarts?|gallons?|cups?|pints?)'

def _問單不符(問, 數):
    m = re.search('\\b(?:how many|in|number of)\\s+(' + _量單 + ')\\b', 問, re.I)
    if not m:
        return False
    u = _單一(m.group(1)) if m.group(1).lower() not in ('inches', 'inch') else 'inch'
    return not any((x[5] and (_單一(x[5]) == u or (x[5].lower() in ('inches', 'inch') and u == 'inch')) for x in 數))
_出 = '(?:keeps?|kept|uses?|used|sets? aside|puts? aside|sets?|removes?|removed|sells?|sold|gives?|gave|eats?|ate|takes?|took|donates?|donated|spends?|spent|loses?|lost|saves?|saved|reserves?|reserved|breaks?|broke|throws? away|threw away|mails?|mailed|sends?|sent|hands? out|handed out|plants?|planted|returns?|returned|trades?|traded|discards?|discarded|wraps?|wrapped|bakes? with|drinks?|drank|pours? out|poured out|spills?|spilled)'
_入 = '(?:orders?|ordered|buys?|bought|receives?|received|gets?|got|adds?|added|finds?|found|picks? up|picked up|collects?|collected|earns?|earned|more)'
_起 = '(?:has|had|have|starts? with|started with|begins? with|began with|bakes?|baked|makes?|made|brings?|brought|picks?|picked|collects?|collected|gathers?|gathered|buys?|bought|grows?|grew|harvests?|harvested|prepares?|prepared|holds?|held|contains?|there (?:are|were|is|was)|owns?|owned)'
_除 = re.compile('\\b(?:(?:equally|evenly)\\s+(?:among|between|into|to|across|on|onto|in|over|for)\\s+(?:the\\s+|her\\s+|his\\s+|their\\s+|its\\s+)?(?P<a>\\w+)|(?:among|between|into|to|across|on|onto|in)\\s+(?:the\\s+|her\\s+|his\\s+|their\\s+)?(?P<b>\\w+)\\s+[a-z-]+(?:\\s+[a-z-]+)?,?\\s+(?:equally|evenly|with (?:the same number|an equal number|the same amount|equal numbers?)))', re.I)
_剩指 = re.compile("\\b(?:the rest|the remaining|all the remaining|remaining|the others|all the others|the other [a-z]+|the unused|unused|what is left|what's left|the leftover|leftover|left over|the remainder)\\b", re.I)
_積 = [re.compile('(?P<n>\\b\\w+) (?P<w>[a-z]+)(?: of [a-z ]+?)?,? (?:each )?(?:with|containing|holding|that each (?:hold|contain|have)) (?P<m>\\w+) [a-z -]+? (?:in|on|inside) each(?: [a-z]+)?\\b', re.I), re.compile('(?P<n>\\b\\w+) (?P<w>[a-z]+),? each (?:with|containing|holding) (?P<m>\\w+) [a-z -]+?\\b(?=[,.]| and)', re.I), re.compile('(?P<n>\\b\\w+) (?P<w>[a-z]+) of (?P<m>\\w+) [a-z -]+? each\\b', re.I), re.compile('(?P<m>\\b\\w+) [a-z -]+? to each of (?:the |her |his |their )?(?P<n>\\w+)\\b', re.I)]

def _值(w):
    w = w.lower().replace(',', '')
    詞 = _數詞()
    if w in 詞:
        return F(詞[w])
    try:
        return F(w)
    except Exception:
        return None

def 分剩(q):
    if not _開('思考迴圈_分剩'):
        return None
    本, 問 = _切(q)
    hm = re.search('\\bhow (?:many|much)\\b.*', 問, re.I)
    if not hm or not re.search('\\b(?:each|per|every|one)\\b', hm.group(0), re.I) or re.search('\\b(?:left|more|fewer|less|in all|total|altogether)\\b', hm.group(0), re.I):
        return None
    if _擋.search(本) or re.search('[?]', 本) or _數們(問):
        return None
    if _問單不符(問, _數們(本)):
        return None
    除們 = list(_除.finditer(本))
    if len(除們) != 1:
        return None
    md = 除們[0]
    M = _值(md.group('a') or md.group('b'))
    if not M or M < 2:
        return None
    m_pos = md.start('a') if md.group('a') else md.start('b')
    積們 = []
    for pat in _積:
        for m in pat.finditer(本):
            n, mm = (_值(m.group('n')), _值(m.group('m')))
            if n and mm and (m.end() <= md.start()) and (not any((a <= m.start() < b or a < m.end() <= b for a, b, *_ in 積們))):
                積們.append((m.start('n') if m.start('n') < m.start('m') else m.start('m'), m.end(), n * mm, m.group(0), n, mm))
    積們.sort()
    數 = [x for x in _數們(本) if x[0] < md.start() or x[0] > md.end()]
    數 = [x for x in 數 if not x[0] == m_pos]
    項 = []
    for x in 數:
        if any((a <= x[0] < b for a, b, *_ in 積們)):
            continue
        項.append((x[0], x[2], x[3], None))
    for a, b, v, t, n, mm in 積們:
        項.append((a, v, t, (n, mm)))
    項.sort()
    if not 項 or any((p > md.start() for p, *_ in 項)):
        return None
    帳 = None
    步 = []
    記 = []
    句界 = [m.end() for m in re.finditer('[.!;]\\s', 本)]
    for i, (p, v, t, 積) in enumerate(項):
        句首 = max([0] + [e for e in 句界 if e <= p])
        前 = 本[句首:p]
        前近 = 前[-60:]
        if 帳 is None:
            if re.search('\\b' + _出 + '\\b', 前, re.I) and (not re.search('\\b' + _起 + '\\b', 前, re.I)):
                return None
            帳 = v
            步.append(f'Start: {_數字串(v)}' + (f' ({_數字串(積[0])} × {_數字串(積[1])})' if 積 else '') + '.')
            記.append(('起', v, 積))
            continue
        if re.search('\\ball\\s*$', 前近, re.I) and v == 帳:
            continue
        if re.search('\\b(?:and|with)\\s*$', 前近, re.I) and re.search('\\b(?:combines?|combined|mixes|mixed|puts? together|pools?|pooled)\\b', 前, re.I):
            種 = '入'
        elif re.search('\\bcontaining\\s+(?:\\$?\\d+,?\\s*)+(?:and\\s*)?$', 前近, re.I) or (re.search('\\b(?:\\d+,? )+and\\s*$', 前近) and re.search('\\bcontaining\\b', 前)):
            種 = '入'
        else:
            動們 = [(m.end(), '出') for m in re.finditer('\\b' + _出 + '\\b', 前, re.I)] + [(m.end(), '入') for m in re.finditer('\\b' + _入 + '\\b', 前, re.I)]
            if re.match('\\s*(?:[a-z]+\\s+)?more\\b', 本[p + len(t):p + len(t) + 20], re.I) and (not re.match('\\s*(?:[a-z]+\\s+)?more than\\b', 本[p + len(t):p + len(t) + 25], re.I)):
                動們.append((10 ** 6, '入'))
            if not 動們:
                return None
            種 = max(動們)[1]
        if 種 == '出':
            新 = 帳 - v
            步.append(f'Take away {_數字串(v)}' + (f' ({_數字串(積[0])} × {_數字串(積[1])})' if 積 else '') + f': {_數字串(帳)} − {_數字串(v)} = {_數字串(新)}.')
        else:
            新 = 帳 + v
            步.append(f'Add {_數字串(v)}: {_數字串(帳)} + {_數字串(v)} = {_數字串(新)}.')
        記.append((種, v, 積))
        帳 = 新
    出過 = any((s.startswith('Take away') for s in 步))
    if 出過 and (not _剩指.search(本[:md.end() + 30])):
        return None
    if _開('思考迴圈_分剩持有'):
        if not 出過 and _剩指.search(本[max([0] + [e for e in 句界 if e <= md.start()]):md.end() + 30]):
            return None
        起人 = re.match('\\s*([A-Z][a-z]+)\\b', 本)
        分句 = 本[max([0] + [e for e in 句界 if e <= md.start()]):md.start()]
        分人 = re.match('\\s*([A-Z][a-z]+)\\b', 分句)
        _虛 = {'The', 'A', 'An', 'He', 'She', 'They', 'It', 'Then', 'Later', 'Next', 'Finally', 'After', 'There', 'Each', 'If', 'Every', 'His', 'Her', 'Their'}
        if 起人 and 分人 and (起人.group(1) not in _虛) and (分人.group(1) not in _虛) and (起人.group(1) != 分人.group(1)):
            return None
    if 帳 is None or 帳 <= 0 or (帳 / M).denominator != 1:
        return None
    v = 帳 / M
    步.append(f"Sharing the {_數字串(帳)} equally {(md.group(0).split()[1] if md.group('a') else 'among')} {_數字串(M)}: {_數字串(帳)} ÷ {_數字串(M)} = {_數字串(v)} each.")
    記.append(('平分', M, None))
    return {'答': v, '步': 步, '工具': ['流水帳（起／入／出）', '平分'], '記': 記}
_均門量 = '\\d+(?:\\.\\d+)?'
_均門名 = '[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}?'
_均門接 = '(?:\\s*,\\s*(?:and\\s+)?|\\s+and\\s+)'
_均門考試 = re.compile(f'(?P<主體>[a-z]+) (?:scored|earned|received|got) (?P<列>.+) in the (?P<範圍>[a-z-]+) exam\\.', re.I)
_均門具名 = re.compile(f'(?P<量>{_均門量}) (?P<單>[a-z-]+) in (?P<名>{_均門名})', re.I)
_均門明列 = re.compile(f'(?P<筆數>\\w+) (?:(?P<限定>[a-z-]+) )?(?P<成員>[a-z-]+) (?P<動>have|had|hold|held|contain|contained|weigh|weighed) (?P<列>{_均門量}(?:{_均門接}{_均門量})+) (?P<單>[a-z-]+)(?:,? respectively)?\\.', re.I)

def 平均門檻計數(本, 目):
    from operator import eq, ge, gt, le, lt
    if 目.get('範圍'):
        m = _均門考試.fullmatch(本)
        if not m or any((m[k].lower() != 目[k].lower() for k in ('主體', '範圍'))):
            return None
        量列 = [_均門具名.fullmatch(t) for t in re.split(_均門接, m['列'], flags=re.I)]
        if len(量列) < 2 or not all(量列) or len({_單一(r['單']) for r in 量列}) != 1:
            return None
        if len({r['名'].lower() for r in 量列}) != len(量列):
            return None
        列 = [(r['名'], F(r['量'])) for r in 量列]
        單 = 量列[0]['單']
    else:
        m = _均門明列.fullmatch(本)
        if not m or _單一(m['成員']) != _單一(目['成員']):
            return None
        if (m['限定'] or '').lower() in {'other', 'additional', 'remaining', 'more'}:
            return None
        本是重量 = m['動'].lower().startswith('weigh')
        問動 = 目['動'].lower()
        if 本是重量 and 問動 in {'hold', 'contain'} or (not 本是重量 and 問動.startswith('weigh')):
            return None
        單 = m['單']
        量義 = (目.get('量義') or '').lower()
        if 量義 in {'weight', 'length'} and (not _條均正單(單, 量義)):
            return None
        if 目.get('單位') and _單一(單) != _單一(目['單位']):
            return None
        值們 = re.split(_均門接, m['列'], flags=re.I)
        if _值(m['筆數']) != len(值們):
            return None
        列 = [(f"{目['成員']} #{i}", F(v)) for i, v in enumerate(值們, 1)]
    合 = sum((v for _, v in 列))
    平均 = 合 / len(列)
    比較 = {'>': gt, '>=': ge, '<': lt, '<=': le, '==': eq}[目['比較']]
    留 = [名 for 名, v in 列 if 比較(v, 平均)]
    原列 = ', '.join((f'{名}: {_數字串(v)} {單}' for 名, v in 列))
    步 = [f'Measurements: {原列}.', f'Mean = {_數字串(合)} ÷ {len(列)} = {_數字串(平均)} {單}.', f"Count where measurement {目['比較']} {_數字串(平均)}: {len(留)}" + (f" ({', '.join(留)})." if 留 else '.')]
    return {'答': F(len(留)), '步': 步, '工具': ['合計', '平均', '比較', '計數']}
_條均數 = 所求._條均數
_條均單 = 所求._條均單
_條均問界 = re.compile('(?:\\. |, )(?=(?:what (?:was|is)|find|calculate) the (?:average|mean) )', re.I)
_條均量 = re.compile(f'(?P<值>{_條均數})(?: (?P<單>{_條均單}))?', re.I)
_條均列 = re.compile('(?P<筆數>\\w+) (?P<群>[a-z-]+) (?P<動>weigh(?:ed)?|measur(?:e|ed)|hold|held) (?P<列>.+)\\.', re.I)
_條均情境 = re.compile("When the (?P<屬性>weight|length|volume) of (?P<筆數>\\w+) (?P<群>[a-z-]+)(?: in [a-z’'-]+(?: [a-z’'-]+){0,5}?)? (?:is|was) (?P<列>.+),", re.I)
_條均單位 = {'weight': {'kg': 'kilogram', 'g': 'gram', 'lb': 'pound', 'oz': 'ounce'}, 'length': {'km': 'kilometer', 'm': 'meter', 'cm': 'centimeter', 'mm': 'millimeter', 'in': 'inch', 'ft': 'foot', 'yd': 'yard'}, 'volume': {'l': 'liter', 'ml': 'milliliter', 'gal': 'gallon'}}
_條均動詞 = {'weight': ('weigh',), 'length': ('measur',), 'volume': ('hold', 'held')}
_條均屬性比較 = {'heavier than': 'weight', 'lighter than': 'weight', 'longer than': 'length', 'shorter than': 'length'}

def _條均正單(原單, 屬性):
    別名 = _條均單位[屬性]
    主, _, 括 = 原單.lower().partition(' (')
    主 = 別名.get(主, _單一(主))
    if 主 not in 別名.values() or (括 and 別名.get(括[:-1]) != 主):
        return None
    return 主

def _條均切(q):
    m = _條均問界.search(q)
    if m:
        return (q[:m.start() + 1], 所求.條件平均所求(q[m.end():]))
    return ('', None)

def 條件平均(本, 目):
    from operator import eq, ge, gt, le, lt
    屬性 = 目['屬性']
    問動 = 目['動']
    if _條均屬性比較.get(目['關係'], 屬性) != 屬性:
        return None
    if 問動 and 問動 not in {'are', 'were'} and (not 問動.startswith(_條均動詞[屬性])):
        return None
    if not 問動 and 目['關係'] not in _條均屬性比較:
        return None
    if (m := _條均情境.fullmatch(本)):
        if m['屬性'].lower() != 屬性:
            return None
    else:
        m = _條均列.fullmatch(本)
        if not m or not m['動'].lower().startswith(_條均動詞[屬性]):
            return None
    if _單一(m['群']) != _單一(目['群']):
        return None
    原列 = [_條均量.fullmatch(t) for t in re.split(_均門接, m['列'], flags=re.I)]
    if not all(原列) or _值(m['筆數']) != len(原列):
        return None
    原單 = [t['單'] for t in 原列]
    if not 原單[-1] or (any(原單[:-1]) and (not all(原單))):
        return None
    單 = _條均正單(目['單'], 屬性)
    if not 單 or any((_條均正單(u, 屬性) != 單 for u in 原單 if u)):
        return None
    門 = F(目['門檻'])
    比較 = {'>': gt, '>=': ge, '<': lt, '<=': le, '==': eq}[目['比較']]
    留 = [F(t['值']) for t in 原列 if 比較(F(t['值']), 門)]
    if not 留:
        return None
    合 = sum(留)
    答 = 合 / len(留)
    步 = [f"Measurements for {m['筆數']} {m['群']}: {m['列']}.", f"Measurements {目['比較']} {_數字串(門)} {單}: {', '.join((_數字串(v) for v in 留))}.", f'Average of those measurements = {_數字串(合)} ÷ {len(留)} = {_數字串(答)} {單}.']
    return {'答': 答, '步': 步, '工具': ['比較', '篩選', '合計', '平均']}

def 均列(q):
    if not _開('思考迴圈_均列'):
        return None
    if _開('思考迴圈_條件平均') and (not _擋.search(q)):
        量列, 條件 = _條均切(q.strip())
        if 條件 and (not 引擎請求開關.指定('降解重跑_中')):
            return 條件平均(量列, 條件)
    本, 問 = _切(q)
    if not 問 or _擋.search(q):
        return None
    if _開('思考迴圈_平均門檻計數') and (目 := 所求.平均門檻計數所求(問)):
        return 平均門檻計數(本, 目)
    if 所求.平均是比較基準(問):
        return None
    數 = _數們(本)
    if _問單不符(問, 數):
        return None
    均非整 = os.environ.get('思考迴圈_均非整', '1') not in ('0', 'false', 'False')
    資0 = [x for x in 數 if x[3][0].isdigit() or x[3].startswith('$')]
    if any((x[2] not in {y[2] for y in 數} and (not (均非整 and x[2] == len(資0))) for x in _數們(問))):
        return None
    if re.search('\\b(?:average|mean)\\b', 問, re.I) and re.search('\\b(?:what|how)\\b', 問, re.I) and (len(數) >= 2):
        if _數們(問) and (not (均非整 and all((x[2] == len(資0) and (not x[3][0].isdigit()) for x in _數們(問))))):
            return None
        資 = [x for x in 數 if x[3][0].isdigit() or x[3].startswith('$')]
        詞 = [x for x in 數 if not (x[3][0].isdigit() or x[3].startswith('$'))]
        if len(資) < 2:
            return None
        if 詞 and (not (len(詞) == 1 and 詞[0][2] == len(資) and (詞[0][0] < 資[0][0] or 詞[0][0] > 資[-1][0]))):
            return None
        for a, b in zip(資, 資[1:]):
            中 = 本[a[1]:b[0]]
            if len(中) > 45 or re.search('[.;]|\\b(?:more|less|fewer|than|times|each|per|every|left|gave|sold|lost)\\b', 中, re.I):
                return None
        單們 = {x[5] for x in 資 if x[5] and x[5] not in ('and', 'on', 'in', 'respectively', 'of')}
        if len({u.rstrip('s') for u in 單們}) > 1:
            return None
        合 = sum((x[2] for x in 資))
        v = 合 / len(資)
        if v.denominator != 1 and all((x[2].denominator == 1 for x in 資)) and (not 均非整):
            return None
        步 = [f"The {len(資)} values are {', '.join((_數字串(x[2]) for x in 資))}; together {' + '.join((_數字串(x[2]) for x in 資))} = {_數字串(合)}.", f'Average = {_數字串(合)} ÷ {len(資)} = {_數字串(v)}.']
        return {'答': v, '步': 步, '工具': ['合計', '平均']}
    if re.search('\\b(?:in all|across all|altogether|in total|total|combined)\\b', 問, re.I) and len(數) == 2 and re.search('\\b(?:averaged|averages|an average of|on average)\\b', 本, re.I):
        ma = re.search('\\b(?:averaged|averages|an average of|on average,?)\\s+(\\$?\\d[\\d,]*(?:\\.\\d+)?)', 本, re.I)
        if not ma:
            return None
        A = _值(ma.group(1).lstrip('$'))
        其 = [x for x in 數 if x[0] != ma.start(1)]
        if len(其) != 1 or A is None:
            return None
        N = 其[0][2]
        if N.denominator != 1 or N < 2:
            return None
        v = A * N
        return {'答': v, '步': [f'An average of {_數字串(A)} each time over {_數字串(N)} times means {_數字串(A)} × {_數字串(N)} = {_數字串(v)} in all.'], '工具': ['平均（反算合計）']}
    return None
_時單 = {'second': F(1, 60), 'minute': F(1), 'min': F(1), 'hour': F(60), 'hr': F(60), 'day': F(1440)}

def _時(u):
    u = (u or '').lower().rstrip('s')
    return _時單.get(u)
_加權段量 = '(?:\\d+(?:\\.\\d+)?|[a-z]+)'
_加權段名 = '[a-z-]+'
_加權狀態 = 'in use|occupied|open|active|running|available|empty'
_加權擴時 = f'{_加權段量} [a-z]+'
_加權問 = re.compile(f'(?:(?:over|during) (?:the (?:full |entire |whole )?|all )(?P<前範圍>{_加權擴時}), )?what (?:was|is) the (?:time-weighted )?(?:average|mean) number of (?P<對象>{_加權段名}) (?P<狀態>{_加權狀態})(?: (?:over|during) (?:the (?:full |entire |whole )?|all )(?P<後範圍>{_加權擴時}))?\\?', re.I)
_加權容量 = re.compile(f'(?:the|a|an) [a-z-]+(?: [a-z-]+){{0,3}}? (?:has|had) (?P<量>{_加權段量}) (?P<對象>{_加權段名})\\.', re.I)
_加權窗 = re.compile(f'(?:during|over) (?:a|an|the) (?P<長>{_加權段量})-(?P<時>[a-z]+) (?:check|observation|period|run|session|shift|trial), ', re.I)
_加權段 = re.compile(f'(?:exactly |only )?(?P<量>{_加權段量})(?: (?P<對象>{_加權段名}))? (?:(?:is|are|was|were) (?P<狀態>{_加權狀態}) )?for (?:each of )?the (?P<次>first|next) (?:(?P<長>{_加權段量}) )?(?P<時>[a-z]+)', re.I)
_加權分段 = re.compile('\\s*,\\s*(?:(?:and|while)\\s+)?|\\s+(?:and|while)\\s+', re.I)

def _加權分鐘(長, 時):
    if 長 is None and 時.lower().endswith('s'):
        return None
    單 = _時(時)
    量 = _值(長 or '1')
    return 量 * 單 if 單 and 量 is not None and (量 > 0) else None

def 時段加權平均(q):
    if not _開('思考迴圈_時段加權平均') or 引擎請求開關.指定('降解重跑_中'):
        return None
    句們 = 題文正規.切句(q)
    if len(句們) not in (2, 3):
        return None
    m = _加權問.fullmatch(句們[-1])
    if not m:
        return None
    對象, 狀態 = (_單一(m['對象']), m['狀態'].lower())
    範圍 = [_加權分鐘(*m[k].split()) for k in ('前範圍', '後範圍') if m[k]]
    容量 = None
    if len(句們) == 3:
        容 = _加權容量.fullmatch(句們[0])
        if not 容 or _單一(容['對象']) != 對象:
            return None
        容量 = _值(容['量'])
        if 容量 is None or 容量 < 0 or 容量.denominator != 1:
            return None
    本 = 句們[-2].removesuffix('.')
    if (窗 := _加權窗.match(本)):
        範圍.append(_加權分鐘(窗['長'], 窗['時']))
        本 = 本[窗.end():]
    if not 範圍 or not all(範圍):
        return None
    段們 = [_加權段.fullmatch(t) for t in _加權分段.split(本)]
    if len(段們) < 2 or not all(段們):
        return None
    if 段們[0]['次'].lower() != 'first' or any((t['次'].lower() != 'next' for t in 段們[1:])):
        return None
    首狀態 = 段們[0]['狀態']
    if not 首狀態 or (容量 is None and 段們[0]['對象'] is None):
        return None
    if any(((t['狀態'] or 首狀態).lower() != 狀態 or (t['對象'] and _單一(t['對象']) != 對象) for t in 段們)):
        return None
    值時 = [(_值(t['量']), _加權分鐘(t['長'], t['時'])) for t in 段們]
    if any((v is None or v < 0 or v.denominator != 1 or (not t) or (容量 is not None and v > 容量) for v, t in 值時)):
        return None
    長 = sum((t for _, t in 值時))
    if any((t != 長 for t in 範圍)):
        return None
    合 = sum((v * t for v, t in 值時))
    步 = [f'{段.group(0)}: {_數字串(v)} × {_數字串(t)} minutes = {_數字串(v * t)} {對象}-minutes.' for 段, (v, t) in zip(段們, 值時)]
    答 = 合 / 長
    步.append(f'Time-weighted average = {_數字串(合)} {對象}-minutes ÷ {_數字串(長)} minutes = {_數字串(答)}.')
    return {'答': 答, '步': 步, '工具': ['時長換算', '時段乘積', '合計', '加權平均']}

def 時長(q):
    if not _開('思考迴圈_時長'):
        return None
    本, 問 = _切(q)
    mq = re.search('\\bhow many (minutes|hours)\\b', 問, re.I)
    if not mq or _擋.search(q) or _數們(問.replace(mq.group(0), '')):
        return None
    if not (re.search('\\b(?:start|beginning|begins?|starts?)\\b', 問, re.I) and re.search('\\b(?:end|ends|finish|finishes|until|done)\\b', 問, re.I)):
        return None
    問單 = _時(mq.group(1))
    數 = _數們(本)
    if not 數:
        return None
    用 = set()
    合 = F(0)
    步 = []
    for m in re.finditer('(\\d+(?:\\.\\d+)?) ([a-z]+) at (?:a (?:steady |constant )?(?:speed|pace|rate) of )?(\\d+(?:\\.\\d+)?) \\2 (?:per|an|each|a) (hour|minute)', 本, re.I):
        d, s = (F(m.group(1)), F(m.group(3)))
        t = d / s * _時(m.group(4))
        合 += t
        用 |= {m.start(1), m.start(3)}
        步.append(f'{_數字串(d)} {m.group(2)} at {_數字串(s)} {m.group(2)} per {m.group(4)} takes {_數字串(d)} ÷ {_數字串(s)} = {_數字串(d / s)} {m.group(4)}s = {_數字串(t / 問單)} {mq.group(1)}.')
    for x in 數:
        if x[0] in 用:
            continue
        k = _時(x[5])
        if k is None:
            return None
        合 += x[2] * k
        步.append(f"{_數字串(x[2])} {x[5].rstrip('s')}{('s' if x[2] != 1 else '')} = {_數字串(x[2] * k / 問單)} {mq.group(1)}.")
    if len(步) < 2:
        return None
    v = 合 / 問單
    段 = ' + '.join((s.rsplit('= ', 1)[1].split(' ')[0] for s in 步))
    步.append(f'From the start to the end: {段} = {_數字串(v)} {mq.group(1)}.')
    return {'答': v, '步': 步, '工具': ['時長換算', '合計（時間段）']}
_進 = {('meter', 'centimeter'): 100, ('kilometer', 'meter'): 1000, ('meter', 'millimeter'): 1000, ('centimeter', 'millimeter'): 10, ('hour', 'minute'): 60, ('minute', 'second'): 60, ('day', 'hour'): 24, ('week', 'day'): 7, ('year', 'month'): 12, ('liter', 'milliliter'): 1000, ('kilogram', 'gram'): 1000, ('foot', 'inch'): 12, ('feet', 'inch'): 12, ('yard', 'foot'): 3, ('yard', 'feet'): 3, ('pound', 'ounce'): 16, ('dollar', 'cent'): 100, ('gallon', 'quart'): 4}

def _單一(u):
    u = u.lower()
    if u in ('feet', 'foot'):
        return 'foot'
    if u == 'inches':
        return 'inch'
    return u[:-1] if u.endswith('s') else u

def 混單位正規(q):
    if not _開('思考迴圈_混單位'):
        return (q, [])
    說 = []

    def 換(m):
        a, u1, b, u2 = (F(m.group(1)), _單一(m.group(2)), F(m.group(3)), _單一(m.group(4)))
        k = _進.get((u1, u2))
        if not k or b >= k:
            return m.group(0)
        v = a * k + b
        u2原 = m.group(4) if m.group(4).lower().endswith(('s', 'feet')) else m.group(4) + 's'
        if m.group(4).lower() == 'foot':
            u2原 = 'feet'
        說.append(f'{m.group(0)} is {_數字串(a)} × {k} + {_數字串(b)} = {_數字串(v)} {u2原}.')
        return f'{_數字串(v)} {u2原}'
    q2 = re.sub('\\b(\\d+) ([a-z]+) and (\\d+) ([a-z]+)\\b', 換, q)
    return (q2, 說)

def 混單位問(q):
    if not _開('思考迴圈_混單位'):
        return None
    q2, 說 = 混單位正規(q)
    if len(說) != 1:
        return None
    本, 問 = _切(q2)
    數 = _數們(本)
    if len(數) != 1 or _數們(問):
        return None
    u = 數[0][5]
    if not u or not re.search('\\b(?:in|how many) ' + re.escape(u.rstrip('s')) + 's?\\b', 問, re.I):
        return None
    if not re.search('\\b(?:how long|total length|how many|how much|what is (?:its|the) (?:total )?(?:[a-z]+ )?(?:length|weight|amount|time|distance|volume|mass))\\b', 問, re.I):
        return None
    return {'答': 數[0][2], '步': 說, '工具': ['單位換算（大單位×進率＋小單位）']}
_付 = '(?:pays?|paid|spends?|spent|gives?|gave|hands? over|handed over)'

def 單價(q):
    if not _開('思考迴圈_單價'):
        return None
    本, 問 = _切(q)
    if not 問 or _擋.search(q) or (not re.search('\\b(?:how much|how many dollars|what (?:is|was) the (?:price|cost)|what amount)\\b', 問, re.I)):
        return None
    pats = ['\\b' + _付 + ' (?:a total of |in all )?\\$(?P<t>\\d[\\d,]*(?:\\.\\d+)?)(?: in all| in total| altogether)? (?:for|on) (?P<n>\\w+) (?:identical |same |matching )?(?P<x>[a-z-]+(?: [a-z-]+)?)', '\\b' + _付 + ' (?:a total of )?(?P<t>\\d[\\d,]*(?:\\.\\d+)?) dollars (?:in all |in total |altogether )?(?:for|on) (?P<n>\\w+) (?:identical |same |matching )?(?P<x>[a-z-]+(?: [a-z-]+)?)', '\\b(?:a |one )?(?:set|pack|box|bag|bundle|package|carton|case) of (?P<n>\\w+) (?:identical |same |matching )?(?P<x>[a-z-]+(?: [a-z-]+)?) (?:costs?|sells? for|is priced at) \\$?(?P<t>\\d[\\d,]*(?:\\.\\d+)?)', '(?<![\\w$])(?P<n>\\w+) (?:identical |same |matching )?(?P<x>[a-z-]+(?: [a-z-]+)?) (?:cost|costs|sell for|are priced at) \\$?(?P<t>\\d[\\d,]*(?:\\.\\d+)?)(?: dollars)?(?: in all| in total| altogether| together)?\\b']
    m = None
    for p in pats:
        m = re.search(p, 本, re.I)
        if m:
            break
    if not m:
        return None
    N, T_ = (_值(m.group('n')), _值(m.group('t')))
    if not N or not T_ or N < 2 or (N.denominator != 1):
        return None
    物 = m.group('x').split()[-1].lower()
    物單 = 物[:-1] if 物.endswith('s') else 物
    if re.search('\\b(?:each|per)\\b', 本[m.start():m.end() + 12], re.I) and (not re.search('\\bcost the same|same price|same amount|identical\\b', 本, re.I)):
        return None
    題數 = _數們(本)
    rate = T_ / N
    問數 = [x for x in _數們(問) if x[3].lower() != 'one']
    其 = [x for x in 題數 if x[0] not in (m.start('n'), m.start('t')) and (not m.start('t') - 1 == x[0])]
    if len(其) == 1 and (not 問數) and re.search('\\b(?:buy|buys|bought|purchase|purchases|order|orders|get|gets|needs?)\\s+(?:another\\s+)?$', 本[max(0, 其[0][0] - 20):其[0][0]], re.I) and re.match('\\s*(?:more |of the same |of these |of those |of them\\b|identical |same )?(?:[a-z-]+ )?' + re.escape(物單), 本[其[0][1]:其[0][1] + 40], re.I):
        問數 = 其
    elif 其:
        return None
    步 = [f'{_數字串(N)} {物} cost {_數字串(T_)} dollars, so one {物單} costs {_數字串(T_)} ÷ {_數字串(N)} = {_數字串(rate)} dollars.']
    if not 問數:
        if not re.search('\\b(?:one|each|a single|per|every|a)\\s+(?:[a-z-]+\\s+)?' + re.escape(物單) + '\\b', 問, re.I) and (not re.search('\\b(?:one|each) of (?:them|these|those)\\b', 問, re.I)):
            return None
        return {'答': rate, '步': 步, '工具': ['率乘·求率（單價＝總價÷件數）']}
    if len(問數) != 1:
        return None
    if 問數 is 其 and (not re.search('\\b(?:pay|cost|spend|owe)\\b', 問, re.I)):
        return None
    if 問數 is not 其 and (not re.search('\\b' + re.escape(物單) + '(?:e?s)?\\b', 問, re.I)):
        return None
    M = 問數[0][2]
    if M.denominator != 1 or M < 1:
        return None
    v = rate * M
    步.append(f'{_數字串(M)} {物} cost {_數字串(M)} × {_數字串(rate)} = {_數字串(v)} dollars.')
    return {'答': v, '步': 步, '工具': ['率乘·求率（單價）', '率乘·求總']}
_率樣 = re.compile('(?P<r>\\d+(?:\\.\\d+)?) (?P<u>[a-z]+) (?:per|an|a|each|every) (?P<t>hour|minute|second|day)\\b', re.I)
_段樣 = re.compile('(?P<n>\\d+(?:\\.\\d+)?) (?P<tu>hours?|minutes?|seconds?|days?)\\b', re.I)
_段主樣 = re.compile('^(?:(?:then|next|later|after that|first|finally|in the [a-z]+|on [A-Z][a-z]+),? )*(?:(?:an?|the|another|his|her|their) )?(?P<s>[A-Za-z]+(?: [a-z]+)?)', re.I)
_段代 = {'he', 'she', 'it', 'they', 'then', 'and'}

def _各段是誰(本, 率們, 問):
    主們, 前 = ([], None)
    for m in 率們:
        a = max((本.rfind(x, 0, m.start()) for x in '.!?')) + 1
        ms = _段主樣.match(本[a:m.start()].strip())
        名 = ms['s'].lower().split() if ms else None
        if 名 and 名[0] in _段代:
            名 = 前
        主們.append(名)
        前 = 名
    if any((x is None for x in 主們)) or (len({x[0] for x in 主們}) == 1 and len({tuple(x) for x in 主們}) == 1):
        return list(range(len(率們)))
    mq = re.search('\\b(?:does|did|do|will|can|has|have) (?P<s>(?:(?:the|an?|his|her) )?[A-Za-z]+(?: [a-z]+)?(?: and [A-Za-z ]+?)?) ', 問, re.I)
    問主 = [w for w in mq['s'].lower().split() if w not in ('the', 'a', 'an', 'his', 'her')] if mq else []
    if len({x[0] for x in 主們}) == 1 and len(主們[0]) and (not (問主 and any((x[:2] == 問主[:2] for x in 主們)))):
        return list(range(len(率們)))
    if not 問主 or 問主[0] in ('they', 'both', 'all', 'these', 'those') or 'and' in 問主:
        return list(range(len(率們)))
    中 = [i for i, x in enumerate(主們) if 問主[0] == x[0] and (len(x) < 2 or len(問主) < 2 or 問主[1] == x[1] or (len({y[0] for y in 主們}) > 1))]
    return 中 or None

def 速率(q):
    if not _開('思考迴圈_速率'):
        return None
    q2, 混說 = 混單位正規(q)
    本, 問 = _切(q2)
    if not 問 or _擋.search(q2) or re.search('\\$|%', q2):
        return None
    if re.search('\\b(?:every|daily|weekly|weeks?|months?|years?|each day|a day|per day|(?:mon|tues|wednes|thurs|fri|satur|sun)days?|round trip|back)\\b', q2, re.I):
        return None
    率們 = list(_率樣.finditer(本))
    全數 = _數們(本) + _數們(問)
    if 率們:
        mq = re.search('\\bhow (?:many ([a-z]+)|far)\\b', 問, re.I)
        if not mq or re.search('\\b(?:each|per|left|more|less|fewer|than|remain\\w*|still)\\b', 問, re.I):
            return None
        if re.search('\\b(?:are|is|were|was)\\s+(?:there\\s+)?(?:in|inside)\\b|\\bnow\\b', 問, re.I):
            return None
        u = 率們[0].group('u').lower()
        if any((m.group('u').lower() != u for m in 率們)) or (mq.group(1) and _單一(mq.group(1)) != _單一(u)):
            return None
        率位 = {m.start('r') for m in 率們}
        段們 = [(m.start() + (0 if src == '本' else 10 ** 6), F(m.group('n')), m.group('tu')) for src, s in (('本', 本), ('問', 問)) for m in _段樣.finditer(s) if not (src == '本' and m.start() in 率位)]
        if len(段們) != len(率們):
            return None
        if any((p >= 10 ** 6 for p, *_ in 段們)) and len(率們) != 1:
            return None
        if len(全數) != len(率們) + len(段們):
            return None
        if len(率們) > 1:
            for m, (p, n, tu) in zip(率們, 段們):
                a = 本.rfind('.', 0, m.start())
                e = 本.find('.', m.end())
                if not (a < p and (e == -1 or p < e)):
                    return None
        if len(率們) > 1:
            if re.search('\\b(?:farther|further|longer|difference|compared|apart)\\b', 問, re.I):
                return None
            號 = _各段是誰(本, 率們, 問)
            if 號 is None:
                return None
            率們, 段們 = ([率們[i] for i in 號], [段們[i] for i in 號])
        合 = F(0)
        步 = list(混說)
        for m, (p, n, tu) in zip(率們, 段們):
            r, t單 = (F(m.group('r')), m.group('t').lower())
            t = n * _時(tu) / _時(t單)
            合 += r * t
            步.append(f'{_數字串(r)} {u} per {t單} for {_數字串(n)} {tu}' + (f' (= {_數字串(t)} {t單}s)' if _時(tu) != _時(t單) else '') + f': {_數字串(r)} × {_數字串(t)} = {_數字串(r * t)} {u}.')
        if len(率們) > 1:
            步.append(f"Altogether {' + '.join((_數字串(F(m.group('r')) * n * _時(tu) / _時(m.group('t'))) for m, (p, n, tu) in zip(率們, 段們)))} = {_數字串(合)} {u}.")
        記 = {'段': [(F(m.group('r')), n, _時(tu) / _時(m.group('t').lower())) for m, (p, n, tu) in zip(率們, 段們)], '長': u, '時': 率們[0].group('t').lower()}
        return {'答': 合, '步': 步, '工具': ['率乘·求總（距離＝速率×時間）'] + (['分段合計'] if len(率們) > 1 else []), '記': 記}
    if not re.search('\\b(?:speed|how fast|per hour|an hour|each hour|per minute|each minute|average rate)\\b', 問, re.I):
        return None
    段們 = list(_段樣.finditer(本))
    if len(段們) != 1 or len(全數) != 2 or _數們(問):
        return None
    距 = [x for x in _數們(本) if x[0] != 段們[0].start()]
    if len(距) != 1 or not 距[0][5] or _時(距[0][5]) is not None:
        return None
    u = 距[0][5]
    mu = re.search('\\b(?:in|how many) ([a-z]+) (?:per|an|each|a) (hour|minute)\\b', 問, re.I)
    問時 = (mu.group(2) if mu else 'hour').lower()
    if mu and _單一(mu.group(1)) != _單一(u):
        return None
    if not re.search('\\b(?:in|over|for|takes?|took)\\s+$', 本[max(0, 段們[0].start() - 8):段們[0].start()], re.I):
        return None
    t = F(段們[0].group('n')) * _時(段們[0].group('tu')) / _時(問時)
    v = 距[0][2] / t
    步 = [f'{_數字串(距[0][2])} {u} in {段們[0].group(0)}' + (f' (= {_數字串(t)} {問時}s)' if t != F(段們[0].group('n')) else '') + f': {_數字串(距[0][2])} ÷ {_數字串(t)} = {_數字串(v)} {u} per {問時}.']
    return {'答': v, '步': 步, '工具': ['率乘·求率（速率＝距離÷時間）']}
_讀數問頭 = '(?:what (?:was|is)|find|calculate) the (?:average|mean)'
_讀數列問 = re.compile(f'{_讀數問頭} of (?:those|the) (?P<數>{_加權段量}) (?:readings|observations)[?.]', re.I)
_讀數觀測者 = re.compile('(?:an?|the) [a-z-]+(?: [a-z-]+){0,2}? (?:counts|counted|records|recorded|reports|reported) ', re.I)
_讀數定點 = re.compile(f'(?P<值>{_加權段量})(?: (?P<對象>[a-z-]+))? (?P<狀態>{_加權狀態}) at the end of (?:the (?P<序>[a-z]+)(?: (?P<時>[a-z]+))?|(?P<單>[a-z]+) (?P<次>\\d+))', re.I)
_讀數物 = '[a-z-]+(?: [a-z-]+)?'
_讀數群 = re.compile(f'(?P<數>{_加權段量}) (?P<群>[a-z-]+) used (?:a|an|the) (?P<物>{_讀數物}) in turn\\.', re.I)
_讀數時間 = re.compile(f'the (?P<序>[a-z]+) spent (?P<值>{_加權段量})(?: (?P<時>[a-z]+))?(?: at the (?P<物>{_讀數物}))?', re.I)
_讀數時間問 = re.compile(f'{_讀數問頭} time each (?P<群>[a-z-]+) spent using the (?P<物>{_讀數物}), in (?P<時>[a-z]+)[?.]', re.I)
_讀數接 = re.compile('\\s*,\\s*(?:(?:and|whereas|while)\\s+)?|\\s+(?:and|whereas|while)\\s+', re.I)

def _讀數定點列(本, 筆數):
    from 數字前處理 import _序數
    窗 = _加權窗.match(本)
    範圍 = _加權分鐘(窗['長'], 窗['時']) if 窗 else None
    if 窗 and (not 範圍):
        return None
    本 = 本[窗.end():] if 窗 else 本
    主 = _讀數觀測者.match(本)
    if not 主:
        return None
    段們 = [_讀數定點.fullmatch(t) for t in _讀數接.split(本[主.end():])]
    if 筆數 is None or len(段們) < 2 or len(段們) != 筆數 or (not all(段們)):
        return None
    首 = 段們[0]
    首時, 首群 = (首['時'] or 首['單'], 首['對象'])
    if not 首時 or not 首群:
        return None
    明示時 = [_時(t['時'] or t['單']) for t in 段們 if t['時'] or t['單']]
    if len(明示時) < len(段們) and len(set(明示時)) != 1:
        return None
    觀測 = []
    for t in 段們:
        群 = t['對象'] or 首群
        if _單一(群) != _單一(首群) or t['狀態'].lower() != 首['狀態'].lower():
            return None
        時單 = t['時'] or t['單'] or 首時
        次 = int(t['次']) if t['次'] else _序數.get(t['序'].lower())
        點 = _加權分鐘(str(次), 時單) if 次 else None
        值 = _值(t['值'])
        if not 點 or (範圍 and 點 > 範圍) or 值 is None or (值 < 0) or (值.denominator != 1):
            return None
        觀測.append((點, t.group(0), 值))
    if len({點 for 點, _, _ in 觀測}) != len(觀測):
        return None
    return ([(原句, 值) for _, 原句, 值 in 觀測], 首群)

def _讀數時長列(群句, 本, 問):
    from 數字前處理 import _序數
    源 = _讀數群.fullmatch(群句)
    問時 = _時(問['時'])
    if not 源 or not 問時 or _單一(源['群']) != _單一(問['群']) or (源['物'].lower() != 問['物'].lower()):
        return None
    段們 = [_讀數時間.fullmatch(t) for t in _讀數接.split(本)]
    if len(段們) < 2 or _值(源['數']) != len(段們) or (not all(段們)):
        return None
    首時 = 段們[0]['時']
    if not 首時:
        return None
    明示時 = [_時(t['時']) for t in 段們 if t['時']]
    if len(明示時) < len(段們) and len(set(明示時)) != 1:
        return None
    觀測 = []
    for i, t in enumerate(段們, 1):
        if _序數.get(t['序'].lower()) != i or (t['物'] and t['物'].lower() != 源['物'].lower()):
            return None
        時單 = _時(t['時'] or 首時)
        值 = _值(t['值'])
        if not 時單 or 值 is None or 值 < 0:
            return None
        觀測.append((t.group(0), 值 * 時單 / 問時))
    return (觀測, 問['時'].lower())

def 讀數平均(q):
    if not _開('思考迴圈_讀數平均') or 引擎請求開關.指定('降解重跑_中'):
        return None
    句們 = 題文正規.切句(q)
    收 = None
    if len(句們) == 2 and (目 := _讀數列問.fullmatch(句們[-1])):
        收 = _讀數定點列(句們[0].removesuffix('.'), _值(目['數']))
    elif len(句們) == 3 and (目 := _讀數時間問.fullmatch(句們[-1])):
        收 = _讀數時長列(句們[0], 句們[1].removesuffix('.'), 目)
    if not 收:
        return None
    觀測, 單 = 收
    合 = sum((v for _, v in 觀測))
    答 = 合 / len(觀測)
    步 = [f'{原句}: {_數字串(v)} {單}.' for 原句, v in 觀測]
    步.append(f'Mean of the {len(觀測)} readings = {_數字串(合)} ÷ {len(觀測)} = {_數字串(答)} {單}.')
    return {'答': 答, '步': 步, '工具': ['樣本量', '合計', '平均']}

def 求(q):
    for f in (混單位問, 讀數平均, 時段加權平均, 時長, 均列, 分剩, 單價, 速率):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            return x
    return None
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print(求(' '.join(sys.argv[1:])))
