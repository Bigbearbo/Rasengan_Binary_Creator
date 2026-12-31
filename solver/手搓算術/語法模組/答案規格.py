# -*- coding: utf-8 -*-
import os
import re
import 題文正規
from fractions import Fraction as F
import 數詞 as _數詞表
_數詞 = {**_數詞表.一到(5), '1': 1, '2': 2, '3': 3, '4': 4, '5': 5}
_位名 = [('tenths?(?!\\s+of\\s+a\\s+percent)', 1), ('hundredths?', 2), ('thousandths?', 3), ('tenth\\s+of\\s+a\\s+percent', 1), ('whole\\s+(?:number|dollar|cent|percent|minute|hour|second|day|foot|inch|mile|meter|unit)s?', 0), ('integer', 0), ('(?:one|single)s?(?:\\s+place)?', 0), ('cents?|penny|pennies', 2), ('dollars?|percent(?:age)?(?:\\s+point)?|%|minutes?|hours?|seconds?|days?|years?|inch(?:es)?|feet|foot|miles?|meters?|centimeters?|kilometers?|pounds?|ounces?|grams?|kilograms?|degrees?|units?', 0), ('tens?(?!th)', -1), ('hundreds?(?!th)', -2), ('thousands?(?!th)', -3), ('0\\.1\\b', 1), ('0\\.01\\b', 2), ('0\\.001\\b', 3)]
_取捨動 = '(?:round(?:ed|ing)?|rounds)'
_向詞 = {'up': '上', 'down': '下'}
_可數物 = 'people|persons?|students?|children|kids?|adults?|players?|workers?|employees?|guests?|members?|teachers?|campers?|passengers?|friends?|boys?|girls?|men|women|volunteers?|bus(?:es)?|vans?|cars?|trucks?|taxis?|cabs?|boats?|trips?|planes?|trains?|tables?|chairs?|benches?|teams?|groups?|rooms?|tents?|houses?|boxes|crates?|cartons?|bags?|packs?|packages?|jars?|bottles?|cans?|containers?|baskets?|trays?|shelves|tickets?|batches|loads?|rides?'
_上詞 = '\\b(?:fewest|minimum|least|at\\s+least|need(?:ed|s)?|required?|must|enough\\s+to|smallest\\s+number)\\b'
_下詞 = '\\b(?:can|could|full|complete|whole|maximum|most|greatest\\s+number|largest\\s+number)\\b'

def _句們(全文):
    return [s.strip() for s in 題文正規.切句(全文 or '', '舊') if s.strip()]

def 問句(全文):
    句 = _句們(全文)
    for s in reversed(句):
        if '?' in s:
            return s
    return 句[-1] if 句 else ''

def _讀位(片):
    片 = 片.strip().lower()
    for pat, k in _位名:
        if re.match(pat + '\\b' if not pat.endswith('%') else pat, 片):
            return k
    return None
_指令句頭 = re.compile('^[\\s(\\[]*(?:please\\s+)?(?:round|give|express|write|answer|report|state|find|calculate|compute|determine|estimate|show|leave|keep|use)\\b', re.I)
_有答案詞 = re.compile('\\b(?:your|the|final|each)\\s+(?:final\\s+)?answers?\\b', re.I)
_敘事取捨 = re.compile(f'(?<!\\byou\\s)\\b{_取捨動}\\s+(?:(?:the|his|her|their|its|a|an)\\s+)?(?:[a-z]+\\s+){{0,2}}?\\$?\\d[\\d,.]*\\s+(?:up|down|off|(?:to|at)\\s+(?:the\\s+)?(?:nearest\\s+[a-z0-9.%]+(?:\\s+(?:of\\s+a\\s+percent|number|dollar|cent|percent|place))?|(?:one|two|three|four|five|[1-5])\\s+decimal\\s+places?))', re.I)
_反推取捨 = re.compile("(?:\\bround(?:s|ed|ing)?\\s+(?:up\\s+|down\\s+|off\\s+)?to\\s+(?:exactly\\s+|about\\s+)?|\\b(?:that|which|it|number)\\s+(?:is|becomes|gives|equals)\\s+)\\$?\\d[\\d,]*,?\\s+(?:[a-z']+\\s+){0,5}?to\\s+the\\s+nearest\\s+[a-z0-9.%]+", re.I)

def 反推取捨(句: str) -> str:
    m = _反推取捨.search(句)
    return m[0] if m else ''

def 交付句(全文):
    出 = []
    for s in _句們(全文):
        if not ('?' in s or _指令句頭.match(s) or _有答案詞.search(s)):
            continue
        頭 = _指令句頭.match(s)
        s = _反推取捨.sub(' ', s)
        出.append(_敘事取捨.sub(lambda m: m.group(0) if 頭 and m.start() < 頭.end() else ' ', s))
    return ' '.join(出)

def _讀取捨(全文, 問):
    t = 交付句(全文)
    m = re.search('\\b(?:to|with|at)\\s+(?:the\\s+)?(one|two|three|four|five|[1-5])\\s+decimal\\s+places?\\b', t, re.I)
    if m:
        k = _數詞[m.group(1).lower()]
        向 = _向近(t, m)
        return {'位': k, '向': 向, '原文': m.group(0), '來源': '明示'}
    for m in re.finditer('\\b(?:to|at)\\s+the\\s+nearest\\s+([a-z0-9.%]+(?:\\s+(?:of\\s+a\\s+percent|number|dollar|cent|percent|place))?)', t, re.I):
        k = _讀位(m.group(1))
        if k is None:
            continue
        return {'位': k, '向': _向近(t, m), '原文': m.group(0).rstrip('.'), '來源': '明示'}
    m = re.search(f'\\b{_取捨動}\\s+(?:(?:your|the|this|that|each|its)\\s+(?:final\\s+)?answers?\\s+|it\\s+|them\\s+|that\\s+)?(up|down|off)\\b', t, re.I)
    if m:
        return {'位': 0, '向': _向詞.get(m.group(1).lower(), '近'), '原文': m.group(0), '來源': '明示'}
    m = re.search('\\b(?:about|approximately|roughly|around)\\s+how\\s+many\\b', 問 or '', re.I)
    if m:
        return {'位': 0, '向': '近', '原文': m.group(0), '來源': '明示'}
    m = re.search('\\bwhat\\s+(?:is|was|are|were)\\s+the\\s+mean\\s+(?:of|for)\\b', 問 or '', re.I)
    if m and _慣例開() and (len(re.findall('\\d+(?:\\.\\d+)?', 全文 or '')) >= 3) and re.search('\\d\\s*,\\s+\\$?\\d', 全文 or ''):
        return {'位': 1, '向': '近', '原文': m.group(0), '來源': '慣例'}
    return None

def _向近(t, m):
    前 = t[max(0, m.start() - 40):m.end() + 12]
    n = re.search(f'\\b{_取捨動}\\s+(?:\\w+\\s+){{0,3}}?(up|down)\\b', 前, re.I)
    return _向詞[n.group(1).lower()] if n else '近'

def _讀形式(問, 全文):
    t = 全文 or ''
    if re.search('\\b(?:as|in)\\s+(?:a\\s+)?mixed\\s+numbers?\\b', t, re.I):
        return 'mixed'
    if re.search('\\b(?:as|in)\\s+(?:a\\s+|simplest\\s+)?(?:fraction|fractional\\s+form|fraction\\s+form)\\b|\\bwhat\\s+fraction\\b', t, re.I):
        return 'fraction'
    if re.search('\\b(?:as|in)\\s+(?:a\\s+)?decimals?(?:\\s+form)?\\b', t, re.I):
        return 'decimal'
    if re.search('\\b(?:as|in)\\s+(?:a\\s+)?percent(?:age)?\\b|\\bwhat\\s+percent(?:age)?\\b', t, re.I):
        return 'percent'
    return None

def _讀單位(問):
    m = re.search('\\b(?:in|how\\s+many)\\s+(cents|minutes|hours|seconds|days|weeks|months|years|inches|feet|yards|miles|meters|centimeters|millimeters|kilometers|ounces|pounds|grams|kilograms|cups|pints|quarts|gallons|liters|milliliters)\\b', 問 or '', re.I)
    return m.group(1).lower() if m else None

def _讀整數(問):
    m = re.search(f'\\bhow\\s+many\\s+(?:(?:more|full|complete|whole|additional|extra|different|separate|total|empty|new|small|large|big)\\s+)*({_可數物})\\b', 問 or '', re.I) or re.search(f'\\b(?:fewest|least|smallest|minimum|greatest|largest|maximum|most)\\s+number\\s+of\\s+(?:\\w+\\s+)?({_可數物})\\b', 問 or '', re.I)
    if not m:
        return None
    上 = re.search(_上詞, 問, re.I)
    下 = re.search(_下詞, 問, re.I)
    向 = '上' if 上 and (not 下) else '下' if 下 and (not 上) else None
    return {'物': m.group(1).lower(), '向': 向, '原文': m.group(0)}

def 規格(問句_, 全文):
    全文 = 全文 or 問句_ or ''
    問 = 問句_ or 問句(全文)
    return {'取捨': _讀取捨(全文, 問), '形式': _讀形式(問, 全文), '單位': _讀單位(問), '整數': _讀整數(問)}

def _取(v, k, 向):
    s = F(10) ** k
    x = v * s
    if 向 == '上':
        n = -(-x.numerator // x.denominator)
    elif 向 == '下':
        n = x.numerator // x.denominator
    else:
        a = abs(x)
        n = (a + F(1, 2)).numerator // (a + F(1, 2)).denominator
        n = -n if x < 0 else n
    return F(n) / s

def _字(v):
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    k = next((i for i in range(1, 8) if (v * 10 ** i).denominator == 1), None)
    return f'{float(v):.{k}f}' if k else f'{v}（≈{float(v):.4f}）'

def 套(精確答, 規):
    if 精確答 is None or not 規:
        return (精確答, '')
    v = F(精確答)
    取 = 規.get('取捨')
    if 取:
        w = _取(v, 取['位'], 取['向'])
        if w == v:
            return (v, '')
        向字 = {'近': '四捨五入', '上': '無條件進位', '下': '無條件捨去'}[取['向']]
        位字 = {0: '整數', 1: '十分位', 2: '百分位', 3: '千分位', -1: '十位', -2: '百位', -3: '千位'}.get(取['位'], f"小數 {取['位']} 位")
        來 = '題目寫' if 取['來源'] == '明示' else '資料集慣例'
        return (w, f"【答案規格】{來}「{取['原文']}」→ {向字}到{位字}：{_字(v)} → {_字(w)}")
    整 = 規.get('整數')
    if 整 and v.denominator != 1:
        if 整['向'] is None:
            return (None, f"拒：問句「{整['原文']}」要整數，精確答 {_字(v)} 除不盡，題目沒給進位或捨去方向（不猜）")
        w = _取(v, 0, 整['向'])
        return (w, f"【答案規格】「{整['原文']}」要整數、問句指向{('進位' if 整['向'] == '上' else '捨去')}：{_字(v)} → {_字(w)}")
    return (v, '')

def 開():
    return os.environ.get('答案規格層', '1') not in ('0', 'false', 'False')

def _慣例開():
    return os.environ.get('答案規格層_慣例', '0') not in ('0', 'false', 'False')

def 照題目取(q: str, r: dict) -> dict:
    規 = 規格(None, q) if r.get('判') == '答' and 開() else {}
    if (規.get('取捨') or {}).get('來源') != '明示':
        return r
    try:
        答, 說 = 套(r['答'], {'取捨': 規['取捨']})
    except (TypeError, ValueError, ZeroDivisionError):
        return r
    return dict(r, 答=str(答), 精確答=str(r['答']), 答顯示=None, 答句=None) if 說 else r

def 判分開():
    import sys as _s
    return os.environ.get('答案規格判分', '1') not in ('0', 'false', 'False') and '--舊判分' not in _s.argv
_判字們 = ('對', '錯', '近', '形式不同')

def _值(x):
    if x is None:
        return (None, '')
    if isinstance(x, F):
        return (F(x), '')
    if isinstance(x, int):
        return (F(x), '')
    if isinstance(x, float):
        return (F(repr(x)), '')
    s = str(x).strip().replace(',', '').replace('$', '').replace('−', '-').strip()
    形 = ''
    if s.endswith('%'):
        s, 形 = (s[:-1].strip(), '百分')
    m = re.fullmatch('(-?)(\\d+)\\s*(?:\\s|-|\\+)\\s*(\\d+)\\s*/\\s*(\\d+)', s)
    if m and int(m.group(4)):
        v = F(int(m.group(2))) + F(int(m.group(3)), int(m.group(4)))
        return (-v if m.group(1) else v, 形 or '帶分數')
    try:
        v = F(s.replace(' ', ''))
    except (ValueError, ZeroDivisionError):
        return (None, 形)
    return (v, 形 or ('分數' if '/' in s else ''))

def _有限位(G):
    return next((i for i in range(0, 31) if (G * 10 ** i).denominator == 1), None)

def _截(v, k):
    q = v * F(10) ** k
    n = q.numerator // q.denominator if q >= 0 else -(-q.numerator // q.denominator)
    return F(n) / F(10) ** k

def _換們(v, 題文, 問, 規, 程式答形='', 標答形=''):
    out = [(v, '')]
    問百分比 = 規.get('形式') == 'percent' or bool(re.search('\\bpercent(?:age)?\\b|%', 問 or '', re.I))
    要比值 = 規.get('形式') in ('decimal', 'fraction')
    程百, 標百 = (程式答形 == '百分', 標答形 == '百分')
    if 程百 and 標百:
        pass
    elif 標百:
        out.append((v * 100, '小數→百分比'))
    elif 程百:
        if not 問百分比 or 要比值:
            out.append((v / 100, '百分比→小數'))
    elif 問百分比:
        out.append((v / 100, '百分比→小數') if 要比值 else (v * 100, '小數→百分比'))
    if 規.get('單位') == 'cents' or re.search('\\bin\\s+cents\\b|\\bhow\\s+many\\s+cents\\b', 題文 or '', re.I):
        out.append((v * 100, '元→分'))
    return out
_多數 = re.compile('-?\\$?(?:\\d{1,3}(?:,\\d{3})+|\\d+)(?:\\.\\d+)?(?:\\s*/\\s*\\d+)?%?')
_不規則 = {'children': 'child', 'men': 'man', 'women': 'woman', 'people': 'person', 'geese': 'goose', 'mice': 'mouse', 'feet': 'foot', 'teeth': 'tooth'}

def _標幹(w):
    w = w.lower()
    if w in _不規則:
        return _不規則[w]
    if w.endswith('ies') and len(w) > 4:
        return w[:-3] + 'y'
    if re.search('(?:ches|shes|sses|xes)$', w):
        return w[:-2]
    if w.endswith('s') and (not w.endswith('ss')) and (len(w) > 2):
        return w[:-1]
    return w
_標虛 = {'and', 'the', 'a', 'an', 'of', 'are', 'is', 'there', 'with', 'were', 'was', 'tickets', 'ticket', 'dollars', 'dollar'}

def _多值(x):
    if x is None or isinstance(x, (F, int, float)):
        return None
    s = str(x).replace('−', '-').strip()
    if _值(s)[0] is not None and (not re.search(',\\s|;|\\s(?:and|&)\\s', s)):
        return None
    段們 = [p.strip() for p in re.split('\\s*[;,]\\s+|\\s*,\\s*(?=[A-Za-z])|\\s+and\\s+|\\s*&\\s*', s) if p.strip()]
    out = []
    for p in 段們:
        ms = list(_多數.finditer(p))
        if len(ms) != 1:
            return None
        v, _形 = _值(ms[0].group(0))
        if v is None:
            return None
        字 = {_標幹(w) for w in re.findall('[A-Za-z]+', p[:ms[0].start()] + ' ' + p[ms[0].end():])} - {_標幹(w) for w in _標虛}
        out.append((v, 字))
    return out if out else None

def _判多(程式答, 標答, 題文):
    a, g = (_多值(程式答), _多值(標答))
    if a is None and g is None:
        return None
    if a is not None and g is not None and (len(a) == 1) and (len(g) == 1):
        a, g = ([(a[0][0], set())], [(g[0][0], set())])
    if a is None or g is None:
        單 = a if a is not None else g
        if len(單) == 1:
            x = 單[0][0]
            return 判(x, 標答, 題文) if a is not None else 判(程式答, x, 題文)
        return ('錯', f"多值答案：{('程式答' if a is not None else '標答')}有 {len(單)} 個值、另一邊只有 1 個")
    if len(a) != len(g):
        return ('錯', f'多值答案：程式答 {len(a)} 個值、標答 {len(g)} 個值')

    def 配(x, y):
        return bool(x & y) or any((p.startswith(q) or q.startswith(p) for p in x for q in y if min(len(p), len(q)) >= 3))
    對法 = None
    if all((t for _, t in a)) and all((t for _, t in g)):
        from itertools import permutations
        可 = [p for p in permutations(range(len(g))) if all((配(a[i][1], g[j][1]) for i, j in enumerate(p)))]
        if len(可) == 1:
            對法, 依 = (可[0], '照標籤')
    if 對法 is None:
        對法, 依 = (tuple(range(len(g))), '照順序')
    序 = {'對': 0, '近': 1, '形式不同': 2, '錯': 3}
    最, 由們 = ('對', [])
    for i, j in enumerate(對法):
        jj, 理 = 判(a[i][0], g[j][0], 題文)
        由們.append(f'{_字(a[i][0])}↔{_字(g[j][0])} {jj}')
        if 序[jj] > 序[最]:
            最 = jj
    return (最, f'多值答案（{依}配對）：' + '；'.join(由們))

def 判(程式答, 標答, 題文=''):
    多 = _判多(程式答, 標答, 題文)
    if 多 is not None:
        return 多
    v, v形 = _值(程式答)
    G, g形 = _值(標答)
    if v is None:
        return ('錯', '程式答讀不出數值')
    if G is None:
        return ('錯', '標答讀不出數值')
    if v == G:
        if g形 in ('帶分數', '分數') and v形 != g形 and (G.denominator != 1):
            return ('對', f"形式換算：{('帶分數' if g形 == '帶分數' else '分數')}標答 {標答} ＝ 程式答 {_字(v)}")
        return ('對', '數值相等')
    題文 = 題文 or ''
    問 = 問句(題文) if 題文 else ''
    規 = 規格(問, 題文) if 題文 else {'取捨': None, '形式': None, '單位': None, '整數': None}
    取 = 規.get('取捨')
    if 取 and 取.get('來源') != '明示':
        取 = None
    候 = _換們(v, 題文, 問, 規, 程式答形=v形, 標答形=g形)
    for c, 換 in 候:
        if 換 and c == G:
            return ('對', f'形式換算（{換}）：{_字(v)} → {_字(c)}')
    if 取:
        for c, 換 in 候:
            w = _取(c, 取['位'], 取['向'])
            if w == G:
                return ('對', f"照題目規格取捨「{取['原文']}」：{_字(c)} → {_字(w)}" + (f'（先{換}）' if 換 else ''))
    k = _有限位(G) if not 取 else None
    if k and k >= 1:
        for c, 換 in 候:
            if c == G:
                continue
            if _取(c, k, '近') == G:
                return ('近', f'標答體例取捨：{_字(c)} 四捨五入到 {k} 位＝{_字(G)}，題文沒寫取捨' + (f'（先{換}）' if 換 else ''))
            if _截(c, k) == G:
                return ('近', f'標答體例取捨：{_字(c)} 截斷到 {k} 位＝{_字(G)}，題文沒寫取捨' + (f'（先{換}）' if 換 else ''))
    if G.denominator == 1 and (not 取) and (v.denominator != 1):
        if G in (_取(v, 0, '近'), _取(v, 0, '上'), _取(v, 0, '下')):
            return ('錯', f'防假陽性：標答整數 {_字(G)}、題文沒寫取捨，不把程式答 {_字(v)} 取成整數')
    if G != 0 and (v * 100 == G or v == G * 100) and ('百分' not in (v形, g形)):
        return ('形式不同', f'差 100 倍（{_字(v)} 對 {_字(G)}），題文沒寫 percent／cents')
    return ('錯', '數值不同')

def 掛(q, r):
    if not 開() or r.get('欄') != '主' or r.get('答') is None:
        return r
    規 = 規格(問句(q), q)
    答, 說 = 套(r['答'], 規)
    if not 說:
        return r
    if 答 is None and os.environ.get('答案規格層_整數拒', '0') in ('0', 'false', 'False'):
        r['答案規格'] = {'精確答': str(r['答']), '規格': 規, '通報': 說}
        return r
    r['答案規格'] = {'精確答': str(r['答']), '規格': 規}
    if 答 is None:
        r.update(欄='拒', 答=None, 拒因='答案規格層' + 說)
        r['步驟'] = list(r.get('步驟') or []) + [f'【答案規格】{說}']
        return r
    r['答'] = 答
    r['步驟'] = list(r.get('步驟') or []) + [說]
    return r
_例 = [('Amy recorded the results: 1, 6, 10, 4, 3, 3, 11, 3 and 10. What is the mean of the results?', F(17, 3), '不改'), ('He counted: 13, 8, 13, 21, 7 and 23. What is the mean of the numbers?', F(85, 6), '不改'), ('Scores were 69, 68, 70, 61, 74, 62, 65 and 74. What is the mean of the scores?', F(543, 8), '不改'), ('Tom ran 10 miles in 3 hours. What was his speed? Round your answer to the nearest tenth.', F(10, 3), '33/10'), ('Tom ran 10 miles in 3 hours. What was his speed, rounded to the nearest hundredth?', F(10, 3), '333/100'), ('A pizza costs $10 and is shared by 3 friends. How much does each pay, to the nearest cent?', F(10, 3), '333/100'), ('A bill of $100 is split among 7 people. How much does each person pay to the nearest dollar?', F(100, 7), '14'), ('Divide 22 by 7. Give the answer to two decimal places.', F(22, 7), '157/50'), ('Divide 22 by 7. Give the answer to 1 decimal place.', F(22, 7), '31/10'), ('The town has 12345 people after 3 years of growth. Round your answer to the nearest hundred.', F(37036, 3), '12300'), ('Each van holds 8 students. How many vans are needed for 30 students?', F(15, 4), '4'), ('100 students go on a trip and each bus holds 30. What is the fewest number of buses needed?', F(10, 3), '4'), ('130 students go on a trip and each bus holds 40. How many buses do they need to rent?', F(13, 4), '4'), ('Each box holds 6 eggs. How many full boxes can she fill with 20 eggs?', F(10, 3), '3'), ('She shares 10 cookies among 4 kids. How many kids are there?', F(5, 2), '拒'), ('While playing a trivia game Adam scored 283 points total. If he scored 71 points each round, about how many rounds did he play?', F(283, 71), '4'), ('The price rose by 3.5 dollars. Round up your answer. How much is it now if it was 7.25?', F(43, 4), '11'), ('Round down to the nearest whole number: 15 pies shared by 4 tables, how many pies per table?', F(15, 4), '3'), ('A recipe uses 0.5 cups of sugar per batch. How much sugar for 3 batches?', F(3, 2), '不改'), ('Joe drove a round trip of 25 miles each way. How far did he drive per hour if it took 3 hours?', F(50, 3), '不改'), ('She sold 34 cookies on her first round and 27 on her second round. What is the average per round?', F(61, 2), '不改'), ('He walked to the nearest restaurant 3 times, 7 miles total. What is the average distance per walk?', F(7, 3), '不改'), ('Scores were 39 and 50. What is the average score?', F(89, 2), '不改'), ('The mean of 2 numbers is 9 and 7 is added. What is the mean of the numbers now?', F(25, 3), '不改'), ("A merry-go-round has a circular platform with a diameter of 2 yards. What is the platform's area?", F(157, 50), '不改'), ('Each bus holds 30 students and 90 students go. How many buses?', F(3), '不改'), ('What fraction of the pie is left? He ate 1/3 of it.', F(2, 3), '不改'), ('How many pounds of flour did she use if each loaf takes 2.5 pounds and she made 3 loaves?', F(15, 2), '不改'), ('Tom rounded 2.34 to the nearest tenth before adding 1.26. What is the sum?', F(356, 100), '不改'), ('Mia rounded her score of 8.47 to one decimal place and then added 2.15. What number did she get?', F(1065, 100), '不改'), ('If Ann rounds 5.68 to the nearest whole number and adds 0.25, what is the result?', F(625, 100), '不改'), ('The store rounds every price to the nearest dollar. A pen costs 2.30 and a book costs 4.45. What is the total?', F(675, 100), '不改'), ('Round 3.456 to the nearest tenth.', F(3456, 1000), '7/2'), ('Tom rounded 2.34 to the nearest tenth before adding 1.26. What is the sum? Round your answer to the nearest whole number.', F(356, 100), '4'), ('Tom ran 10 miles in 3 hours. Give your answer to the nearest tenth. What was his speed?', F(10, 3), '33/10')]
_判例 = [(F(17, 3), '5.7', 'Amy recorded the results: 1, 6, 10, 4, 3, 3, 11, 3 and 10. What is the mean of the results?', '近', '標答體例'), (F(543, 8), '67.9', 'Scores were 69, 68, 70, 61, 74, 62, 65 and 74. What is the mean of the scores?', '近', '標答體例'), (F(10, 3), '3.3', 'Tom ran 10 miles in 3 hours. What was his speed? Round your answer to the nearest tenth.', '對', '照題目規格'), (F(10, 3), '3.33', 'Tom ran 10 miles in 3 hours. What was his speed, rounded to the nearest hundredth?', '對', '照題目規格'), (F(22, 7), '3.14', 'Divide 22 by 7. Give the answer to two decimal places.', '對', '照題目規格'), (F(22, 7), '3.1', 'Divide 22 by 7. Give the answer to 1 decimal place.', '對', '照題目規格'), (F(100, 7), '14', 'A bill of $100 is split among 7 people. How much does each person pay to the nearest dollar?', '對', '照題目規格'), (F(10, 3), '4', '100 students, each van holds 30. Round up your answer: how many vans?', '對', '照題目規格'), (F(283, 71), '4', 'Adam scored 283 points total. If he scored 71 points each round, about how many rounds did he play?', '對', '照題目規格'), (F(37036, 3), '12300', 'The town has 12345 people after growth. Round your answer to the nearest hundred.', '對', '照題目規格'), (F(10, 3), '3.4', 'Tom ran 10 miles in 3 hours. What was his speed? Round your answer to the nearest tenth.', '錯', '數值不同'), (F(1, 4), '25', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '對', '形式換算'), (F(25), '0.25', 'Out of 20 apples, 5 are rotten. What percentage of the apples are rotten, as a decimal?', '對', '形式換算'), (F(1, 4), '2.5', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '錯', '數值不同'), (F(1, 4), '25%', 'Out of 20 apples, 5 are rotten. How many of the apples are rotten, as a share?', '對', '形式換算'), (F(3, 2), '150', 'A pen costs $1.50. How much is the pen in cents?', '對', '形式換算'), (F(150), '1.5', 'A pen costs 150 cents. How many dollars is it?', '形式不同', '差 100 倍'), (F(5, 2), '2 1/2', 'She has 5 halves of a pie. How many pies is that as a mixed number?', '對', '形式換算'), (F(7, 3), '2 1/3', 'Split 7 cakes among 3 kids. How much cake does each kid get?', '對', '形式換算'), (F(1, 4), '25', 'Out of 20 apples, 5 are rotten. What part of the apples are rotten?', '形式不同', '差 100 倍'), ('0.25%', '25%', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '錯', '數值不同'), ('2500%', '25%', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '錯', '數值不同'), ('2500%', '25', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '錯', '數值不同'), (F(25), '25%', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '對', '數值相等'), (F(1, 4), '25%', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '對', '形式換算'), ('25%', '0.25', 'Out of 20 apples, 5 are rotten. What fraction of the apples are rotten, as a decimal?', '對', '形式換算'), ('25%', '25', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '對', '數值相等'), (F(25), '0.25', 'Out of 20 apples, 5 are rotten. What percent of the apples are rotten?', '形式不同', '差 100 倍'), (F(3, 2), '0.015', 'A pen costs $1.50. How much is the pen in cents?', '形式不同', '差 100 倍'), (F(8, 9), '0.888888', '8 pies shared by 9 kids. How much pie does each kid get?', '近', '標答體例'), (F(10, 3), '3.333', 'Divide 10 by 3.', '近', '標答體例'), (F(45, 2), '22.5', 'Scores were 20 and 25. What is the average?', '對', '數值相等'), (F(11, 2), '6', 'Each box holds 2 cups. How many boxes for 11 cups?', '錯', '防假陽性'), (F(11, 2), '5', 'Each box holds 2 cups. How many boxes for 11 cups?', '錯', '防假陽性'), (F(17, 3), '6', 'Amy recorded 1, 6, 10, 4, 3, 3, 11, 3 and 10. What is the mean of the results?', '錯', '防假陽性'), (F(299, 50), '6', 'The rope is 5.98 meters long. How long is the rope?', '錯', '防假陽性'), (F(10, 3), '3', 'Tom ran 10 miles in 3 hours. What was his speed? Round your answer to the nearest tenth.', '錯', '數值不同'), (F(7), '7', 'He had 3 and got 4 more. How many now?', '對', '數值相等'), (F(7), '8', 'He had 3 and got 4 more. How many now?', '錯', '數值不同'), (F(1, 3), '0.3', 'One third of the class. Round to the nearest tenth: what fraction?', '對', '照題目規格'), ('23 chickens, 12 rabbits', '23 chickens and 12 rabbits', '35 heads and 94 legs. How many chickens and how many rabbits?', '對', '多值答案（照標籤'), ('22 adult tickets, 18 child tickets', '22 adults, 18 children', '40 tickets sold for $384. How many adult and child tickets?', '對', '多值答案（照標籤'), ('12 rabbits, 23 chickens', '23 chickens; 12 rabbits', '35 heads and 94 legs. How many chickens and rabbits?', '對', '多值答案（照標籤'), ('30 cars, 10 bikes', '30 cars and 10 bikes', '40 vehicles and 140 wheels. How many cars and bikes?', '對', '多值答案（照標籤'), ('23, 12', '23 and 12', '35 heads and 94 legs. How many chickens and rabbits?', '對', '多值答案（照順序'), ('1,200 apples, 300 pears', '1200 apples and 300 pears', 'How many apples and pears?', '對', '多值答案（照標籤'), ('23 chickens, 12 rabbits', '12 chickens and 23 rabbits', '35 heads and 94 legs. How many chickens and how many rabbits?', '錯', '多值答案（照標籤'), ('23 chickens, 12 rabbits', '23', '35 heads and 94 legs. How many chickens are there?', '錯', '多值答案：程式答有 2'), ('23 chickens', '23 chickens, 12 rabbits', '35 heads and 94 legs. How many chickens and rabbits?', '錯', '多值答案：程式答 1 個值、標答 2'), ('22 tickets', '22', 'How many adult tickets?', '對', '數值相等'), (F(1200), '1,200', 'How many apples?', '對', '數值相等')]

def 測():
    好 = 0
    for q, v, 期 in _例:
        規 = 規格(問句(q), q)
        答, 說 = 套(v, 規)
        得 = '拒' if 答 is None else '不改' if not 說 else str(答)
        ok = 得 == 期
        好 += ok
        print(f"[{('對' if ok else '不對')}] 得 {得} 期望 {期}｜{說[:80]}｜{q[:70]}")
    print(f'套 {好}/{len(_例)}')
    好2 = 0
    for v, g, q, 期, 由 in _判例:
        j, 理 = 判(v, g, q)
        ok = j == 期 and 理.startswith(由)
        好2 += ok
        print(f"[{('對' if ok else '不對')}] 判 {j}（期望 {期}／{由}）｜{理[:70]}｜{q[:60]}")
    print(f'判 {好2}/{len(_判例)}')
    return 好 == len(_例) and 好2 == len(_判例)
if __name__ == '__main__':
    import sys
    if '--測' in sys.argv:
        sys.exit(0 if 測() else 1)
    q = ' '.join((a for a in sys.argv[1:]))
    print(規格(問句(q), q))
