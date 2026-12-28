# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 英文樣板_A1四十九 as C
import 英文樣板_A1五十一 as E
import 英文樣板_A1五十二 as F
import 英文樣板_A1五十三 as G
import 題文正規
_我 = 'A1線第六十三任'
_ok = C._ok
_數RX = F._數RX

def 全關63():
    return os.environ.get('A1六十三') == '0' or G.全關62()

def _數們(t):
    return [(m.start(), m.end(), Fraction(m.group(0))) for m in re.finditer(_數RX, t)]

def _句們(t):
    return [s for s in 題文正規.切句(t.strip(), '舊前瞻大寫零九') if s]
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
_平RX = [f'\\b(?:share|shared|sharing|divide|divided|dividing|split|splitting|distribute|distributed|distributing)\\b[^.?!]*?\\b(?:equally|evenly)\\b', f'\\b(?:equally|evenly) (?:among|between|into)\\b']
_每RX = [f'\\beach [a-z]+ (?:is to |will |would |can |could )?(?:contain|hold|have|get)s? (?P<n>{F._N})(?: [a-z]+)?(?: each)?\\b', f'\\bpaste (?P<n>{F._N}) of (?:this|them|these) to\\b', f'\\bput (?P<n>{F._N}) [a-z]+ (?:in|into|on) each\\b']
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
    所在 = [s for s in 題文正規.切句(外, '舊含逗號') if re.search(_數RX, s)]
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
_得動 = '(?:got|get|gets|brought|bring|found|find|collected|collect|picked|pick|received|receive|bought|buy|gathered|gather|made|make)'

def _物尾(片):
    ws = re.findall('[a-z]+', 片.lower())
    if 'of' in ws:
        ws = ws[ws.index('of') + 1:]
    return ws[-1] if ws else ''
說法們 = (('公制換算', 公制換算), ('比例對應', 比例對應))
族 = {'公制換算': '單位換算', '比例對應': '比例'}
觸發 = {'合減後分組': {'each', 'groups of', 'equal', 'same', 'a day', 'into', 'for every', 'at a time', 'rows of'}, '平分餘數': {'equally', 'evenly', 'each', 'paste'}, '時刻間隔': {':'}, '比例對應': {'for every', 'ratio'}, '固定費率反推': {'plus', 'fee', 'card'}, '起始量加各得': {'each'}, '公制換算': {'millimeters', 'centimeters', 'meters', 'kilometers', 'milligrams', 'grams', 'kilograms', 'milliliters', 'liters', 'litres', 'millilitres'}}
if not any((n == '合減後分組' for n, _ in E.說法們)):
    E.說法們 = E.說法們 + 說法們
    E.族.update(族)
    E.觸發.update(觸發)
