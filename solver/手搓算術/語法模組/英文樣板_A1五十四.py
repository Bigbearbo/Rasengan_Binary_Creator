# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
import 英文樣板_A1四十九 as C
import 英文樣板_A1五十一 as E
import 英文樣板_A1五十二 as F
import 英文樣板_A1五十三 as G
_我 = 'A1線第六十三任'
_ok = C._ok
_數RX = F._數RX

def 全關63():
    return os.environ.get('A1六十三') == '0' or G.全關62()

def _數們(t):
    return [(m.start(), m.end(), Fraction(m.group(0))) for m in re.finditer(_數RX, t)]

def _句們(t):
    return [s for s in _句成.切句(t.strip(), '舊前瞻大寫零九') if s]
_錢 = '(?i)\\$|\\b(?:dollars?|cents?|costs?|price|paid|pays?|spent|spends?|money)\\b|%|\\bpercent\\b'
_倍 = '(?i)\\b(?:times|twice|double\\w*|triple\\w*|thrice|half|halves|quarter|than|fraction|ratio|average)\\b|\\d/\\d'
_OF = '(?: of (?:them|these|those|this|the [a-z]+(?: [a-z]+)?))?'
_減RX = [f"(?P<n>{F._N}){_OF} (?:[a-z]+ ){{0,2}}?(?:wilted|didn't show up|did not show up|couldn't come|could not come|didn't come|did not come|were rotten|were left at home|were left behind|got sick|were broken|broke)\\b", f'\\b(?:finished|completed|deleted|ate|sold|lost|gave away|getting rid of|got rid of|threw away|used up)(?: the first)? (?P<n>{F._N}){_OF}', f'\\b(?:put|planted|placed) (?P<n>{F._N}){_OF} (?:in|into|on) (?:one|a|the big|the first|the large) [a-z]+']
_加RX = [f'(?P<n>{F._N}) more\\b', f'\\banother (?P<n>{F._N})\\b']
_組RX = [('大小', f'\\bwith (?P<n>{F._N})(?: [a-z]+){{0,2}} (?:in|on) each\\b'), ('大小', f'\\bwith (?P<n>{F._N}) (?:[a-z]+ )?(?:in|on) each [a-z]+'), ('大小', f'\\b(?:held|hold|holds|seat|seats|seated) (?P<n>{F._N}) [a-z]+ each\\b'), ('大小', f'\\bgroups of (?P<n>{F._N})\\b'), ('大小', f'\\b(?:in )?(?:rows|piles|stacks|bundles) of (?P<n>{F._N}) [a-z]+ each\\b'), ('大小', f'\\bcarry (?P<n>{F._N}) [a-z]+ at a time\\b'), ('大小', f'\\bwith (?P<n>{F._N}) [a-z]+(?: [a-z]+)? each\\b'), ('大小', f'\\bput (?P<n>{F._N}) [a-z]+ each\\b'), ('大小', f'\\b(?P<n>{F._N}) [a-z]+ a day are\\b'), ('大小', f'\\b[Ff]or every (?P<n>{F._N}) [a-z]+ (?:they|he|she|we|you) [a-z]+ (?:they|he|she|we|you) (?:earned|earn|earns|get|gets|got|received?|receives) (?:1|one|a) [a-z]+'), ('組數', f'\\b(?:split|divided?|sorted|separated|put) (?:the rest|the remaining|the ones? (?:she|he|they) still had|them|the [a-z]+) (?:into|in) (?P<n>{F._N}) (?:equal|different|separate|small|smaller)? ?[a-z]+'), ('組數', f'\\bstill had (?P<n>{F._N}) (?P<g>[a-z]+) of [a-z]+ to do\\b'), ('組數', f'\\b[Aa] group of (?P<n>{F._N}) [a-z]+\\b'), ('乘', f'\\beach (?:person|guest|friend|kid|child) (?:could|would|can|will) (?:have|get) exactly (?:(?P<n>{F._N}))\\b')]
_同量 = '(?i)\\b(?:the same (?:number|amount)|equal(?:ly)?|evenly|each got the same|the same amount)\\b'

def _在(m, 位):
    return m.start('n') <= 位 < m.end('n')
_物停 = {'of', 'for', 'to', 'in', 'on', 'with', 'from', 'and', 'at', 'which', 'that', 'who', 'but', 'each', 'a', 'the', 'this', 'these', 'them', 'it', 'he', 'she', 'they', 'his', 'her', 'their', 'if', 'into', 'were', 'was', 'are', 'is', 'had', 'has', 'have', 'will', 'would', 'did', 'do'}

def _物詞(後):
    ws = []
    for x in re.findall('[a-z]+(?:-[a-z]+)*|[^\\sa-z]', (後 or '').lower()):
        if not re.fullmatch('[a-z]+(?:-[a-z]+)*', x) or x in _物停:
            break
        ws.append(x)
        if len(ws) >= 3:
            break
    return ws

def _物對(w, 後):
    return any((F._同字(w, x) or w == x for x in _物詞(後)))
_問物RX = '(?i)how many (?:extra |leftover |remaining |more )?([a-z]+(?:-[a-z]+)*)'
_非物 = {'will', 'would', 'are', 'were', 'is', 'do', 'does', 'did', 'can', 'could', 'should', 'must', 'of', 'times'}

def 合減後分組(q):
    if 全關63():
        return None
    t = E._正(q)
    if re.search(_錢, t) or re.search(_倍, t) or ':' in t:
        return None
    數 = _數們(t)
    m1 = re.search(f'\\b[Ff]or every {F._N} [a-z]+[^.?!]*?\\b(?:earned|earn|earns|get|gets|got|received?|receives) (1|one|a) [a-z]+\\b', t)
    單位 = None
    if m1:
        單位 = True
        單位 = [x for x in 數 if x[0] == m1.start(1)]
        數 = [x for x in 數 if x[0] != m1.start(1)]
    if len(數) != 3:
        return None
    句 = _句們(t)
    問 = 句[-1] if 句 else ''
    if not re.match('(?i)(?:if [^?]*?,? )?how (?:many|long)\\b', 問):
        return None
    組 = None
    for 型, rx in _組RX:
        for m in re.finditer(rx, t):
            hit = [x for x in 數 if _在(m, x[0])]
            if hit:
                if 組 and 組[1] != hit[0]:
                    return None
                組 = (型, hit[0], m)
                break
    if not 組:
        return None
    型, k數, km = 組
    其 = [x for x in 數 if x is not k數]
    a, b = 其
    if a[0] > b[0]:
        a, b = (b, a)
    關 = None
    for rx in _減RX:
        for m in re.finditer(rx, t):
            if _在(m, b[0]):
                關 = '減'
    for rx in _加RX:
        for m in re.finditer(rx, t):
            if _在(m, b[0]):
                關 = '加' if 關 is None else '衝'
    if 關 is None:
        中 = t[a[1]:b[0]]
        if re.fullmatch("(?: [A-Za-z'-]+){1,4} and(?: [A-Za-z'-]+){0,3} ", 中) and (not re.search('(?i)\\b(?:but|gave|lost|left|sold|ate)\\b', 中)):
            w1, w2 = (_物詞(t[a[1]:]), _物詞(t[b[1]:]))
            人 = {'boys', 'girls', 'men', 'women', 'adults', 'children', 'kids', 'students', 'teachers', 'people', 'players', 'friends', 'guests'}
            if not w2 or (w1 and (F._同字(w1[-1], w2[-1]) or w1[-1] == w2[-1] or (w1[-1] in 人 and w2[-1] in 人))):
                關 = '加'
    if 關 not in ('加', '減'):
        return None
    if 關 == '減' and a[2] <= b[2]:
        return None
    池 = a[2] + b[2] if 關 == '加' else a[2] - b[2]
    K = k數[2]
    ql = 問.lower()
    if 型 == '大小':
        mq = re.match('(?i)(?:if [^?]*?,? )?how (many [a-z]+(?: [a-z]+)?|long)\\b', 問)
        if not mq:
            return None
        if mq.group(1).startswith('many'):
            問物 = mq.group(1).split()[1]
            if _物對(問物, t[a[1]:]):
                return None
        elif 'a day' not in km.group(0):
            return None
        if 池 % K:
            return None
        v = 池 / K
        式 = f"({a[2]}{('＋' if 關 == '加' else '−')}{b[2]})÷{K}"
    elif 型 == '組數':
        if not re.search('(?i)\\b(?:each|per|every)\\b', 問):
            return None
        if km.groupdict().get('g') is None and 'group of' not in km.group(0) and (not re.search(_同量, t)) and (not re.search('(?i)\\b(?:split|divid)', km.group(0))):
            return None
        if 'group of' in km.group(0) and (not re.search(_同量, t)):
            return None
        if km.groupdict().get('g') and (not re.search(_同量, t)):
            return None
        if 池 % K:
            return None
        v = 池 / K
        式 = f"({a[2]}{('＋' if 關 == '加' else '−')}{b[2]})÷{K}"
    else:
        if not re.search('(?i)how many (?:[a-z]+ )?(?:should|does|do|did|will|would|must) (?:he|she|they|[A-Z][a-z]+) (?:buy|need|get|make|bake|order)\\b', 問):
            return None
        v = 池 * K
        式 = f"({a[2]}{('＋' if 關 == '加' else '−')}{b[2]})×{K}"
    if v <= 0:
        return None
    return _ok(v, [f"合減後分組（{_我}）：池＝{a[2]} {('加' if 關 == '加' else '減')} {b[2]}＝{池}", f"分組句（{('每組' if 型 == '大小' else '組數' if 型 == '組數' else '每人')} {K}）：{km.group(0)}"] + (['率句的 1＝每組換 1 份（單位量）'] if 單位 else []) + [f'所求：{式}＝{v}'])
_平RX = [f'\\b(?:share|shared|sharing|divide|divided|dividing|split|splitting|distribute|distributed|distributing)\\b[^.?!]*?\\b(?:equally|evenly)\\b', f'\\b(?:equally|evenly) (?:among|between|into)\\b']
_每RX = [f'\\beach [a-z]+ (?:is to |will |would |can |could )?(?:contain|hold|have|get)s? (?P<n>{F._N})(?: [a-z]+)?(?: each)?\\b', f'\\bpaste (?P<n>{F._N}) of (?:this|them|these) to\\b', f'\\bput (?P<n>{F._N}) [a-z]+ (?:in|into|on) each\\b']

def 平分餘數(q):
    if 全關63():
        return None
    t = E._正(q)
    if re.search(_錢, t) or re.search(_倍, t) or ':' in t:
        return None
    數 = _數們(t)
    if len(數) != 2:
        return None
    句 = _句們(t)
    問 = 句[-1]
    陳 = ' '.join(句[:-1])
    if re.search('(?i)\\b(?:more|another|left over from|already)\\b', 陳):
        return None
    每 = None
    for rx in _每RX:
        m = re.search(rx, t)
        if m:
            每 = [x for x in 數 if _在(m, x[0])]
            break
    平 = any((re.search(rx, t) for rx in _平RX))
    if not 每 and (not 平):
        return None
    ql = 問.lower()
    剩 = re.search("\\b(?:left|leftover|left over|extra|remain\\w*|not be placed|not placed|won't be placed|will not be)\\b", ql)
    mr = re.search('(?i)\\bThe rest of the ([a-z]+) (?:are|were|is|was|will be) (?:given|donated|sent|taken) to the ([a-z]+)\\b', t)
    if mr and re.search(f'(?i)\\bto the {mr.group(2)}\\b', 問):
        剩 = True
    mq = re.search(_問物RX, 問)
    if 剩:
        if mq and mq.group(1).lower() not in _非物:
            總 = [x for x in 數 if _物對(mq.group(1).lower(), t[x[1]:]) and (not (每 and x is 每[0]))]
            if len(總) != 1:
                return None
            總 = 總[0]
        else:
            if 每:
                總 = [x for x in 數 if x is not 每[0]]
                總 = 總[0] if len(總) == 1 else None
            else:
                總 = 數[0]
            if 總 is None:
                return None
        D = [x for x in 數 if x is not 總][0]
        if 每 and 每[0] is not D:
            return None
        N, d = (總[2], D[2])
        if N.denominator != 1 or d.denominator != 1 or d <= 1 or (N <= d) or (N % d == 0):
            return None
        v = N % d
        return _ok(v, [f"平分餘數（{_我}）：總 {N}，{('每份' if 每 else '平分成')} {d}", f'所求：{N} mod {d}＝{v}', '【捨去餘數】餘下的不夠再分一份'])
    if not 每 or not mq:
        return None
    if not re.search('(?i)\\b(?:be able to|could|can) (?:make|fill|complete)\\b', 問):
        return None
    總 = [x for x in 數 if x is not 每[0]][0]
    if mq.group(1).lower() in _非物 or _物對(mq.group(1).lower(), t[總[1]:]):
        return None
    N, d = (總[2], 每[0][2])
    if N.denominator != 1 or d.denominator != 1 or d <= 1 or (N < d):
        return None
    v = N // d
    return _ok(Fraction(v), [f'平分餘數（{_我}）：總 {N}，每份 {d}', f'所求：⌊{N}÷{d}⌋＝{v}', '【捨去餘數】不夠一份的不算'])
_鐘 = '(?P<h>\\d{1,2}):(?P<m>\\d{2})(?:\\s*(?P<ap>[ap])\\.?\\s?m\\.?)?'

def _分(m):
    h, mi = (int(m.group('h')), int(m.group('m')))
    if mi >= 60 or h > 23:
        return None
    ap = (m.group('ap') or '').lower()
    if ap == 'p' and h < 12:
        h += 12
    if ap == 'a' and h == 12:
        h = 0
    return (h * 60 + mi, bool(ap))

def 時刻間隔(q):
    if 全關63():
        return None
    t = re.sub('\\s+', ' ', q.strip())
    鐘 = list(re.finditer(_鐘, t))
    if len(鐘) != 2:
        return None
    t1, t2 = (_分(鐘[0]), _分(鐘[1]))
    if not t1 or not t2:
        return None
    去鐘 = re.sub(_鐘, ' ', t)
    其 = re.findall('(?<![\\w.])\\d+(?:\\.\\d+)?(?![\\w])', 去鐘)
    句 = _句們(re.sub(_鐘, 'T', t))
    問 = 句[-1] if 句 else ''
    段 = 0
    說 = []
    if 其:
        if len(其) != 1:
            return None
        n = 其[0]
        m = re.search(f'\\b{n}[ -]minutes? later\\b|\\bin {n} minutes\\b|\\ban? {n}[ -]minute\\b', 去鐘)
        if not m:
            return None
        段 = int(n)
        說.append(f'一段 {段} 分鐘（{m.group(0)}）')
    if re.search('(?i)\\bhow much time\\b[^?]*\\bbetween\\b', 問):
        if not 段:
            return None
        if not re.search('(?i)\\bbetween (?:finishing|the end of|(?:the time (?:that )?)?(?:her|his|their|the) [a-z]+ (?:gets|get|got|comes|came|arrives|arrived) (?:home|back))\\b', 問):
            return None
    elif re.search('(?i)^how long did (?:it|the [a-z]+) take\\b', 問):
        if 段:
            return None
    else:
        return None
    a, b = (t1[0], t2[0])
    if b < a + 段 and (not (t1[1] and t2[1])):
        b += 12 * 60
    v = b - (a + 段)
    if v <= 0 or v >= 12 * 60:
        return None
    return _ok(Fraction(v), [f'時刻間隔（{_我}）：T1＝{鐘[0].group(0)}、T2＝{鐘[1].group(0)}' + ('；' + '；'.join(說) if 說 else ''), f'所求：T2 −（T1＋{段}）＝{v} 分鐘'])
_制 = {'mm': ('長', Fraction(1, 1000)), 'millimeter': ('長', Fraction(1, 1000)), 'millimeters': ('長', Fraction(1, 1000)), 'cm': ('長', Fraction(1, 100)), 'centimeter': ('長', Fraction(1, 100)), 'centimeters': ('長', Fraction(1, 100)), 'm': ('長', Fraction(1)), 'meter': ('長', Fraction(1)), 'meters': ('長', Fraction(1)), 'km': ('長', Fraction(1000)), 'kilometer': ('長', Fraction(1000)), 'kilometers': ('長', Fraction(1000)), 'mg': ('重', Fraction(1, 1000)), 'milligram': ('重', Fraction(1, 1000)), 'milligrams': ('重', Fraction(1, 1000)), 'g': ('重', Fraction(1)), 'gram': ('重', Fraction(1)), 'grams': ('重', Fraction(1)), 'kg': ('重', Fraction(1000)), 'kilogram': ('重', Fraction(1000)), 'kilograms': ('重', Fraction(1000)), 'ml': ('容', Fraction(1, 1000)), 'milliliter': ('容', Fraction(1, 1000)), 'milliliters': ('容', Fraction(1, 1000)), 'millilitre': ('容', Fraction(1, 1000)), 'millilitres': ('容', Fraction(1, 1000)), 'l': ('容', Fraction(1)), 'liter': ('容', Fraction(1)), 'liters': ('容', Fraction(1)), 'litre': ('容', Fraction(1)), 'litres': ('容', Fraction(1))}
_重入 = [0]

def _數字(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d != 1:
        return None
    s = f'{float(v):.6f}'.rstrip('0').rstrip('.')
    return s if Fraction(s) == v else None

def 公制換算(q):
    if 全關63() or _重入[0]:
        return None
    t = re.sub('\\s+', ' ', q.strip())
    句 = _句們(t)
    if len(句) < 2:
        return None
    問 = 句[-1]
    mq = re.search('(?i)\\bhow (?:many|much) ([a-z]+)\\b', 問)
    if not mq or mq.group(1).lower() not in _制 or len(mq.group(1)) <= 2:
        return None
    問字 = mq.group(1).lower()
    量綱, 問率 = _制[問字]
    換 = [0]
    同 = [0]

    def 改(m):
        u = m.group(2)
        ul = u.lower()
        if ul not in _制 or _制[ul][0] != 量綱:
            return m.group(0)
        v = Fraction(m.group(1).replace(',', '')) * _制[ul][1] / 問率
        s = _數字(v)
        if s is None:
            raise ValueError
        if _制[ul][1] != 問率:
            換[0] += 1
        else:
            同[0] += 1
        return f'{s} {問字}'
    try:
        陳2 = re.sub("(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?)\\s?(mm|cm|km|kg|mg|mL|ml|L|l|m|g|[a-z]+)\\b(?!')", 改, ' '.join(句[:-1]))
    except ValueError:
        return None
    if not 換[0]:
        return None
    t2 = 陳2 + ' ' + 問
    for mm in re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?\\s?([A-Za-z]+)\\b', 陳2):
        u = mm.group(1)
        if (u.lower() in _制 or u in ('L', 'mL')) and u.lower() != 問字:
            return None
    mo = re.search(f'(?i)\\bhow (?:many|much) {問字} of (?:the )?([a-z]+(?: [a-z]+)?)', 問)
    if mo:
        問物 = mo.group(1).split()[-1]
        for mm in re.finditer(f'\\b{問字} of (?:the |her |his |their )?([a-z]+(?: [a-z]+)?)', 陳2):
            物 = mm.group(1).split()[-1]
            if not (F._同字(問物, 物) or 問物 == 物):
                return None
    import 英文讀解 as ER
    _重入[0] = 1
    try:
        r = ER.解(t2)
    finally:
        _重入[0] = 0
    if r.get('status') != 'ok':
        return None
    r = dict(r)
    r['過程'] = [f'公制換算（{_我}）：問句單位 {問字}；同量綱的量換成 {問字} → {t2}', '交 英文讀解.解 重讀'] + list(r.get('過程', []))
    return r
_虛 = {'for', 'every', 'each', 'that', 'the', 'a', 'an', 'of', 'to', 'does', 'did', 'do', 'found', 'find', 'finds', 'voted', 'votes', 'vote', 'use', 'used', 'uses', 'students', 'people', 'there', 'were', 'was', 'is', 'are', 'total', 'how', 'many', 'much', 'fewer', 'more', 'less', 'than', 'in', 'he', 'she', 'they', 'his', 'her', 'if', 'what', 'amount', 'number', 'compared', 'ratio', 'games', 'game', 'ounces', 'ounce', 'and', 'with', 'by', 'who', 'received', 'receive', 'got', 'get', 'combined', 'altogether', 'all', 'play', 'played', 'plays', 'made', 'make', 'did'}
_詞根 = {'won': 'win', 'wins': 'win', 'winning': 'win', 'lost': 'lose', 'loses': 'lose', 'losses': 'lose', 'loss': 'lose', 'losing': 'lose'}

def _鍵(s):
    return {_詞根.get(w, w) for w in re.findall('[a-z]+(?:-[a-z]+)*', s.lower()) if w not in _虛 and (not w.isdigit())}

def 比例對應(q):
    if 全關63():
        return None
    t = E._正(q)
    if re.search('(?i)\\$|\\bdollars?\\b|\\bcents?\\b|%', t):
        return None
    句 = _句們(t)
    if len(句) < 2:
        return None
    問 = 句[-1]
    邊 = None
    m = re.search(f'\\b[Ff]or every ({F._N}) ([^,.;]+?), ([^,.;]+?) ({F._N})(?: [a-z-]+)?(?=[,.;]| for\\b)', t)
    if m:
        邊 = [(Fraction(m.group(1)), _鍵(m.group(2))), (Fraction(m.group(4)), _鍵(m.group(3)))]
        對句 = m.group(0)
    if not 邊:
        m = re.search(f'\\b[Ff]or every ({F._N}) ([^,.;]+?), ({F._N}) ([^,.;0-9]+?)(?=[.;])', t)
        if m:
            邊 = [(Fraction(m.group(1)), _鍵(m.group(2))), (Fraction(m.group(3)), _鍵(m.group(4)))]
            對句 = m.group(0)
    if not 邊:
        m = re.search(f'\\b({F._N}) ([a-z]+) of ([a-z ]+?) for every ({F._N}) \\2 of ([a-z ]+?)\\b(?=[,.;])', t)
        if m:
            邊 = [(Fraction(m.group(1)), _鍵(m.group(3))), (Fraction(m.group(4)), _鍵(m.group(5)))]
            對句 = m.group(0)
    if not 邊:
        m = re.search('(?i)\\bratio of ([a-z ]+?)(?: to | compared to )([a-z ]+?) (?:was|is) (\\d+):(\\d+)\\b', t)
        if m:
            邊 = [(Fraction(m.group(3)), _鍵(m.group(1))), (Fraction(m.group(4)), _鍵(m.group(2)))]
            對句 = m.group(0)
    if not 邊:
        return None
    k1, k2 = (邊[0][1] - 邊[1][1], 邊[1][1] - 邊[0][1])
    if not k1 or not k2:
        return None
    外 = t.replace(對句, ' ')
    數 = [(mm.start(), Fraction(mm.group(0))) for mm in re.finditer(_數RX, 外)]
    if len(數) != 1:
        return None
    pos = 數[0][0]
    所在 = [s for s in re.split('(?<=[.?!,])\\s+', 外) if re.search(_數RX, s)]
    if len(所在) != 1:
        return None
    鍵已 = _鍵(所在[0])
    if 所在[0].strip().endswith('?'):
        所在問 = True
    else:
        所在問 = False
    a1, a2 = (bool(鍵已 & k1), bool(鍵已 & k2))
    if a1 == a2:
        return None
    c = 數[0][1]
    i, j = (0, 1) if a1 else (1, 0)
    d = c * 邊[j][0] / 邊[i][0]
    if d.denominator != 1:
        return None
    問句 = 問 if not 所在問 else 問
    q鍵 = _鍵(re.sub(_數RX, ' ', 問句))
    mw = re.search('(?i)how many ((?:[a-z-]+ ){0,2}?[a-z-]+) (?:did|does|do|will|would|were|was|are|is|can)\\b', 問句)
    if mw:
        q鍵 -= _鍵(mw.group(1))
    ql = 問句.lower()
    kj, ki = (k2, k1) if j == 1 else (k1, k2)
    if re.search('\\b(?:fewer|more|less)\\b', ql):
        if not q鍵 & kj:
            return None
        v = abs(c - d)
        式 = f'|{c} − {c}×{邊[j][0]}÷{邊[i][0]}|'
    elif re.search('\\b(?:total|combined|altogether|in all|together)\\b', ql) and (not (q鍵 & kj and (not q鍵 & ki))):
        v = c + d
        式 = f'{c} ＋ {c}×{邊[j][0]}÷{邊[i][0]}'
    else:
        if not q鍵 & kj or q鍵 & ki:
            return None
        v = d
        式 = f'{c}×{邊[j][0]}÷{邊[i][0]}'
    if v <= 0:
        return None
    return _ok(v, [f'比例對應（{_我}）：對應句 {對句} → 兩邊 {邊[0][0]}：{邊[1][0]}', f"已知 {c} 在第 {i + 1} 邊（{'、'.join(sorted(鍵已 & (k1 if i == 0 else k2)))}）", f'所求：{式}＝{v}'])
_錢數 = f'({F._N}) (dollars?|cents?)'

def _元(n, u):
    v = Fraction(n)
    return v / 100 if u.startswith('cent') else v

def 固定費率反推(q):
    if 全關63():
        return None
    t = E._正(q)
    數 = _數們(t)
    if len(數) != 3:
        return None
    句 = _句們(t)
    問 = 句[-1]
    mr = list(re.finditer(f'\\b{_錢數} (?:an?|per|for each|each) ([a-z]+)\\b', t))
    if len(mr) != 1:
        return None
    mr = mr[0]
    R, 位 = (_元(mr.group(1), mr.group(2)), mr.group(3))
    if R <= 0:
        return None
    mq = re.search(f"(?i)\\bhow many ({位}s?|{(位[:-1] if 位.endswith('s') else 位)}s?)\\b", 問)
    if not mq:
        mq = re.search(f'(?i)\\bhow many minutes long\\b', 問) if 位 == 'minute' else None
    if not mq:
        return None
    mf = re.search(f'\\b{_錢數}(?: fixed fee| flat fee)? plus {re.escape(mr.group(0))}', t) or re.search(f'\\b(?:rental |fixed |flat )?fee of {_錢數}\\b', t)
    mp = re.search(f'\\bpaid {_錢數}\\b', t)
    mc = re.search(f'\\b(?:card for|card worth) {_錢數}\\b|\\b{_錢數} gift card\\b', t)
    ml = re.search(f'\\b{_錢數} left on (?:her|his|the|their) card\\b|\\bremaining credit on (?:her|his|the|their) card (?:is|was) {_錢數}\\b', t)
    if mf and mp and (not mc) and (not ml):
        F0, P = (_元(mf.group(1), mf.group(2)), _元(mp.group(1), mp.group(2)))
        x = (P - F0) / R
        式 = f'({P}−{F0})÷{R}'
    elif mc and ml and (not mf) and (not mp):
        g = [z for z in mc.groups() if z]
        C0 = _元(g[0], g[1])
        g = [z for z in ml.groups() if z]
        L = _元(g[0], g[1])
        x = (C0 - L) / R
        式 = f'({C0}−{L})÷{R}'
    else:
        return None
    if x <= 0 or x.denominator != 1:
        return None
    式 = re.sub('\\d+/\\d+', lambda z: _數字(Fraction(z.group(0))) or z.group(0), 式)
    return _ok(x, [f'固定費率反推（{_我}）：率 {_數字(R) or R} 元／{位}（{mr.group(0)}）', f'所求：{式}＝{x} {位}'])
_得動 = '(?:got|get|gets|brought|bring|found|find|collected|collect|picked|pick|received|receive|bought|buy|gathered|gather|made|make)'

def _物尾(片):
    ws = re.findall('[a-z]+', 片.lower())
    if 'of' in ws:
        ws = ws[ws.index('of') + 1:]
    return ws[-1] if ws else ''

def 起始量加各得(q):
    if 全關63():
        return None
    t = E._正(q)
    if re.search(_錢, t) or re.search(_倍, t):
        return None
    if len(_數們(t)) != 2:
        return None
    人 = '(?:[A-Z][a-z]+|(?:his|her|their) [a-z]+)'
    me = re.search(f'\\b([A-Z][a-z]+) and ({人}) {_得動} ({F._N}) ([a-z ]+?) each\\b', t)
    mi = re.search(f'\\b(?:initially|originally|already|at first) (?:have|had|has) ({F._N}) ((?:extra |more |spare )?[a-z ]+?)(?= in\\b| at\\b| on\\b|,|\\.| and\\b)', t)
    if not me or not mi:
        return None
    if me.group(2).split()[-1].lower() in ('friends', 'parents', 'family', 'kids', 'children', 'brothers', 'sisters'):
        return None
    句 = _句們(t)
    mq = re.search('(?i)\\bhow many ([a-z ]+?) (?:do|does|did|will|would|are|were) [^?]*\\b(?:in total|altogether|in all|total|now)\\b', 句[-1]) if 句 else None
    if not mq:
        return None
    物問, 物得, 物初 = (_物尾(mq.group(1)), _物尾(me.group(4)), _物尾(mi.group(2)))
    if not 物問 or not (F._同字(物問, 物得) or 物問 == 物得) or (not (F._同字(物問, 物初) or 物問 == 物初)):
        return None
    N, M = (Fraction(mi.group(1)), Fraction(me.group(3)))
    v = N + 2 * M
    return _ok(v, [f'起始量加各得（{_我}）：起始量 {N}（{mi.group(0)}）', f'{me.group(1)} and {me.group(2)} 各得 {M}（each → 2 人 × {M}＝{2 * M}）', f'物料對上：問 {物問}＝{物得}＝{物初}', f'所求：{N}＋2×{M}＝{v}'])
說法們 = (('合減後分組', 合減後分組), ('平分餘數', 平分餘數), ('時刻間隔', 時刻間隔), ('公制換算', 公制換算), ('比例對應', 比例對應), ('固定費率反推', 固定費率反推), ('起始量加各得', 起始量加各得))
族 = {'合減後分組': '總量分配', '平分餘數': '總量分配', '時刻間隔': '單帳鏈', '公制換算': '單位換算', '比例對應': '比例', '固定費率反推': '率乘量', '起始量加各得': '率乘量'}
觸發 = {'合減後分組': {'each', 'groups of', 'equal', 'same', 'a day', 'into', 'for every', 'at a time', 'rows of'}, '平分餘數': {'equally', 'evenly', 'each', 'paste'}, '時刻間隔': {':'}, '比例對應': {'for every', 'ratio'}, '固定費率反推': {'plus', 'fee', 'card'}, '起始量加各得': {'each'}, '公制換算': {'millimeters', 'centimeters', 'meters', 'kilometers', 'milligrams', 'grams', 'kilograms', 'milliliters', 'liters', 'litres', 'millilitres'}}
if not any((n == '合減後分組' for n, _ in E.說法們)):
    E.說法們 = E.說法們 + 說法們
    E.族.update(族)
    E.觸發.update(觸發)
