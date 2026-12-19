# -*- coding: utf-8 -*-
import re
import 規則語言 as _R
import 題文正規
_單位 = '(?P<u>minutes?|hours?|seconds?|days?|weeks?|pages?|miles?|feet|foot|inches?|meters?|yards?|kilometers?)'
_倍字 = _R.值('運算·倍·字', '倍')
_數詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
_第一 = re.compile(f'\\b(?:a|one) (?P<n>[a-z]+) that (?:was|is|lasted) (?P<v>\\d+(?:\\.\\d+)?) {_單位}(?: long)?\\b')
_第二 = re.compile('\\banother (?P<n>[a-z]+) that (?:was|is|lasted) (?P<k>' + _R.編譯('運算·倍·字', 位置='倍數.事實表句型.第二') + '|\\d+(?:\\.\\d+)?|two|three|four|five|six|seven|eight|nine|ten)(?: times)? (?P<adj>longer|shorter|as long)\\b(?P<尾>[^.?!]*)')

def _單(w):
    w = w.lower()
    return {'feet': 'foot', 'inches': 'inch'}.get(w, w[:-1] if w.endswith('s') else w)

def 讀表(q):
    句們 = [re.sub('\\s+', ' ', s).strip() for s in 題文正規.切句(q, 模式='句號') if s.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    陳, 問 = (' '.join(句們[:-1]), 句們[-1])
    m1 = _第一.search(陳)
    m2 = _第二.search(陳)
    if not (m1 and m2) or m1.start() > m2.start() or re.search('\\bthan\\b', m2.group('尾')):
        return None
    if _單(m1.group('n')) != _單(m2.group('n')):
        return None
    k字 = m2.group('k')
    if m2.group('adj') == 'as long':
        if not re.match('\\s*as\\b', m2.group('尾')) or k字 not in _倍字:
            return None
    數們 = re.findall('\\d+(?:\\.\\d+)?', 陳)
    if len(數們) != 1 + (0 if k字 in _倍字 or k字 in _數詞 else 1):
        return None
    if re.search('\\d', 問):
        return None
    k = _倍字.get(k字) or _數詞.get(k字) or k字
    u = m1.group('u')
    mq = re.match(f'(?i)how (?:many (?:total |more )?{_單位}|long)\\b(?P<rest>.*)\\?$', 問)
    if not mq:
        return None
    if mq.group('u') and _單(mq.group('u')) != _單(u):
        return None
    合 = re.search('\\b(?:total|in total|altogether|in all|combined|both)\\b', 問) or re.search('(?i)how many total', 問)
    if re.search('\\bmore\\b', 問):
        return None
    if 合:
        問行 = '問 x1 + x2'
    elif re.search(f"\\b(?:another|second|other|longer|shorter) {re.escape(m2.group('n'))}\\b", 問):
        問行 = '問 x2'
    else:
        return None
    if m2.group('adj') == 'shorter':
        比 = f't0 比較(x1, x2, 物1, 倍 {k})   # 兩端對調：前一個是後一個的 {k} 倍（{m2.group(0).strip()}）'
    else:
        比 = f"t0 比較(x2, x1, 物1, 倍 {k})   # 省略基準：{m2.group(0).strip()} → 基準＝前一個 {m1.group('n')}"
    行 = ['# 來源：事實表句型 省略基準倍（直接讀英文，未算）', __import__('事實旁路').名行('物1', _單(u), '可分'), f"量 x1 = {m1.group('v')} ; 第一個 {m1.group('n')}（{m1.group(0)}）", f"量 x2 = ? ; 另一個 {m2.group('n')}", 比, 問行]
    return '\n'.join(行) + '\n'
來源名 = '省略基準倍'

def _判(讀, q):
    try:
        表 = 讀(q)
    except Exception:
        表 = None
    if not 表:
        return {'結': '未轉', '表': None, '值': None}
    import 因果模擬 as CS
    r = CS.模擬(表)[0]
    return {'結': r['判'], '表': 表, '值': r['值'], '拒因': r.get('拒因')}

def 模擬值(表):
    try:
        j = _判(lambda _: 表, None)
    except Exception:
        return None
    return j['值'] if j['結'] == '答' else None

def _吐(j, q, 源):
    if j['表']:
        __import__('事實旁路').吐(q, 源, j['表'])
    return j

def _補(q, r, 判, 路, 說, 標):
    if r.get('欄') != '拒':
        return r
    j = 判(q)
    if j['結'] != '答':
        return r
    r.update(答=j['值'], 欄='主', 路=路, 拒因='')
    if isinstance(r.get('步驟'), list):
        r['步驟'].append(f"{說}答 {j['值']}")
    if isinstance(r.get('標記'), list):
        r['標記'].append(標)
    return r

def 組成合計表(來源, 物們, 屬們, 組, 已知=(), 關係行=(), 剩=None, 每件需要=True, 原組=()):
    import 事實旁路 as 旁
    行 = [f'# 來源：{來源}', '# 組成與分堆：種類屬性（每件需要／每件價）每個成員都繼承；所求＝Σ 成員數 × 種類屬性']
    行 += [f"名 物{i + 1} = {n} ; {旁.寫死標(n, '可數 不可分')} 種類".replace(';  ', '; ') for i, n in enumerate(物們)]
    行 += [f'名 屬{j + 1} = {u} ; 屬性' + (' 每件需要' if 每件需要 else '') for j, u in enumerate(屬們)]
    行 += [f't0 量(物{i + 1}, 屬{j + 1}, {旁.字(v)})' for i, j, v in 已知] + list(關係行)
    原項, 項 = ([], [])
    for k, (c, i) in enumerate(list(原組) + list(組), 1):
        行.append(f'量 n{k} = {旁.字(c)} ; {物們[i]} 的成員數（集合）')
        (原項 if k <= len(原組) else 項).extend((f'n{k} * 物{i + 1}.屬{j + 1}' for j in range(len(屬們)) if len(屬們) == 1 or any((a == i and b == j for a, b, _ in 已知))))
    if 剩 is not None:
        行.append(f'量 m1 = {旁.字(剩)} ; 原有的錢')
        原項.insert(0, 'm1')
    行.append('問 ' + (' + '.join(原項) + ' - ' + ' - '.join(項) if 原項 else ' + '.join(項)))
    return '\n'.join(行) + '\n'

def 判(q):
    return _判(讀表, q)

def 吐(q):
    try:
        表 = 讀表(q)
    except Exception:
        表 = None
    if 表:
        import 事實旁路 as FB
        FB.吐(q, 來源名, 表)
    if 種類改變開():
        吐種類(q)
    return 表
種類來源名 = '種類改變'
_數字 = {**_數詞, **_倍字}
_誤 = re.compile('(?P<p>[A-Z][a-z]+) (?:thought|believed|assumed) (?:that )?(?:he|she|they|[A-Z][a-z]+) (?:had )?(?P<v>bought|buys|had|has|got|adopted|caught|picked|collected|owned|purchased) (?P<n>\\d+) (?P<x>[a-z]+), but (?:some|a few|several|a number) of them (?:turned out to be|were actually|were really|are actually) (?P<y>[a-z]+)')
_K = '(?P<k>' + _R.編譯('比較·倍·K', 位置='比較倍K.事實表句型') + ')'
_比倍 = re.compile(f'the number of (?P<a>[a-z]+) (?:was|is|were) (?:{_K}) (?:the number of|as many as) (?P<b>[a-z]+)')
_比倍2 = re.compile(f'there (?:were|are|was) (?:{_K}) as many (?P<a>[a-z]+) as (?P<b>[a-z]+)')
_比差 = re.compile('there (?:were|are) (?P<d>\\d+) (?P<s>more|fewer) (?P<a>[a-z]+) than (?:real |actual )?(?P<b>[a-z]+)')
_問種 = re.compile('how many (?P<真>(?:real |actual |true )?)(?P<q>[a-z]+) (?:did (?:he|she|they|[A-Z][a-z]+) (?:actually |really )?(?:buy|have|get|adopt|catch|pick|collect|own|purchase)|(?:were|are) there)')

def _單數(w):
    from 事實表移轉 import _單
    return _單(w)

def 讀種類表(q):
    句們 = [re.sub('\\s+', ' ', s).strip() for s in 題文正規.切句(q, 模式='句號') if s.strip()]
    if len(句們) not in (2, 3) or not 句們[-1].endswith('?'):
        return None
    m = _誤.fullmatch(句們[0].rstrip('.'))
    if not m:
        return None
    問 = 句們[-1].rstrip('?').strip()
    關 = 句們[1].rstrip('.') if len(句們) == 3 else None
    mi = re.fullmatch('(?i)if (.+?), (how many .+)', 問)
    if mi:
        if 關 is not None:
            return None
        關, 問 = (mi.group(1), mi.group(2))
    if 關 is None:
        return None
    關 = 關[:1].lower() + 關[1:]
    問 = 問[:1].lower() + 問[1:]
    x, y = (_單數(m['x']), _單數(m['y']))
    if x == y:
        return None
    mq = _問種.fullmatch(問)
    if not mq:
        return None
    qx = _單數(mq['q'])
    if qx == y and (not mq['真']):
        問行 = '問 a2'
    elif qx == x and mq['真'].strip():
        問行 = '問 a1'
    else:
        return None
    碼 = {x: 'a1', y: 'a2'}
    用數 = 1
    mb = _比倍.fullmatch(關) or _比倍2.fullmatch(關)
    md = _比差.fullmatch(關) if not mb else None
    if mb:
        a, b = (_單數(mb['a']), _單數(mb['b']))
        k = mb['k']
        首 = k.split()[0]
        if 首.isdigit():
            用數 += 1
            k = 首
        elif 首 in _數字:
            k = str(_數字[首])
        else:
            return None
        比 = f't0 比較({碼.get(a)}, {碼.get(b)}, 數量, 倍 {k})   # {關}'
    elif md:
        a, b = (_單數(md['a']), _單數(md['b']))
        用數 += 1
        d = md['d'] if md['s'] == 'more' else f"-{md['d']}"
        比 = f't0 比較({碼.get(a)}, {碼.get(b)}, 數量, 差 {d})   # {關}'
    else:
        return None
    if {a, b} != {x, y}:
        return None
    if len(re.findall('\\d+(?:\\.\\d+)?', q)) != 用數:
        return None
    行 = ['# 來源：事實表句型 種類改變（組成與分堆：turned out to be＝其中一部分其實是別的種類，總數守恆）', f"名 人1 = {m['p']} ; 人", __import__('事實旁路').名行('物1', x, '可數 不可分'), __import__('事實旁路').名行('物2', y, '可數 不可分'), f"量 x1 = {m['n']} ; {m['p']} 以為的 {m['n']} {m['x']}（整群）", f'量 a1 = ? ; 可數不可分 其實是 {x} 的那堆（分堆）', f'量 a2 = ? ; 可數不可分 其實是 {y} 的那堆（分堆）', 't0 加總(x1, a1, a2)   # 組成：整群＝兩堆（種類改變，總數守恆）', 比, 問行]
    return '\n'.join(行) + '\n'

def 種類改變開():
    import os
    return os.environ.get('種類改變', '1') in ('1', 'true', 'True')

def 判種類(q):
    return _判(讀種類表, q)

def 吐種類(q):
    return _吐(判種類(q), q, 種類來源名)

def 補主答(q, r):
    return _補(q, r, 判種類, 種類來源名, '［種類改變］組成與分堆（整群＝兩堆，總數守恆）', '【種類改變】')
同工來源名 = '同工同酬'
_同K = '(?P<k>\\d+(?:\\.\\d+)?|\\d+/\\d+|two|three|four|five|six|seven|eight|nine|ten|twice|double|thrice|triple|half|one-half|one-third|a third|one-fourth|a quarter|one-fifth|a fifth)'
_同K值 = {'twice': '2', 'double': '2', 'thrice': '3', 'triple': '3', 'half': '1/2', 'one-half': '1/2', 'one-third': '1/3', 'a third': '1/3', 'one-fourth': '1/4', 'a quarter': '1/4', 'one-fifth': '1/5', 'a fifth': '1/5'}
_同主 = '(?:she|he|they|[A-Z][a-z]+)'
_同總 = re.compile(f'(?P<p>[A-Z][a-z]+) (?:made|earned|makes|earns) a total of \\$(?P<T>[\\d,]+(?:\\.\\d+)?)(?: from)? (?P<a1>[a-z]+(?: [a-z]+)?) and (?P<a2>[a-z]+(?: [a-z]+)?)')
_同倍1 = re.compile(f'{_同主} (?P<v>[a-z]+) (?P<A>[A-Z][a-z]+) {_同K}(?: times)? as (?:often|many (?:times|hours|days)|long|frequently) as {_同主} (?:did |(?P<v2>[a-z]+) )?(?P<B>[A-Z][a-z]+)')
_同倍2 = re.compile(f'the number of (?P<u>times|hours|days) {_同主} (?P<v>[a-z]+) (?P<A>[A-Z][a-z]+) (?:was|is) {_同K}(?: times)? (?:of )?the number of (?P=u) {_同主} (?P<v2>[a-z]+) (?P<B>[A-Z][a-z]+)')
_同錨 = re.compile(f'(?:if )?{_同主} (?:made|earned|makes|earns|got|gets) \\$(?P<m>[\\d,]+(?:\\.\\d+)?) (?:from |for |by )?(?P<v>[a-z]+) (?P<A>[A-Z][a-z]+)')
_同問 = re.compile(f'how much (?:money )?(?:did|does) {_同主} (?:earn|make|get) (?:from |for |by )?(?P<a>[a-z]+(?: [a-z]+)?)')

def _同根(a, b):
    a, b = (a.lower(), b.lower())
    n = min(5, len(a), len(b))
    return n >= 4 and a[:n] == b[:n]

def _同字集(片):
    return {_單數(w)[:5] for w in re.findall('[a-z]+', 片.lower()) if w not in ('and', 'the', 'from', 'for', 'by')}

def 讀同工表(q):
    句們 = [re.sub('\\s+', ' ', s).strip() for s in 題文正規.切句(q, 模式='句號') if s.strip()]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    mt = _同總.fullmatch(句們[0].rstrip('.'))
    if not mt:
        return None
    問 = 句們[-1].rstrip('?').strip()
    中 = [s.rstrip('.') for s in 句們[1:-1]]
    mi = re.fullmatch('(?i)(if .+?), (how much .+)', 問)
    if mi:
        中.append(mi.group(1))
        問 = mi.group(2)
    問 = 問[:1].lower() + 問[1:]
    人們, 比們, 錨, 工 = ([], [], None, None)
    用 = 1

    def 人(n):
        if n not in 人們:
            人們.append(n)
        return f'人{人們.index(n) + 1}'

    def K(字):
        nonlocal 用
        if re.fullmatch('\\d+(?:\\.\\d+)?|\\d+/\\d+', 字):
            用 += 1
            return 字
        return _同K值.get(字) or str(_數字[字])
    for s in 中:
        s1 = s[:1].lower() + s[1:]
        m = _同倍1.fullmatch(s1) or _同倍2.fullmatch(s1)
        if m:
            vs = [m['v']] + ([m['v2']] if m['v2'] else [])
            if 工 is None:
                工 = m['v']
            if not all((_同根(v, 工) for v in vs)) or m['A'] == m['B']:
                return None
            比們.append((人(m['A']), 人(m['B']), K(m['k']), s))
            continue
        m = _同錨.fullmatch(s1)
        if m and 錨 is None:
            錨 = (m['A'], m['m'].replace(',', ''), m['v'], s)
            用 += 1
            continue
        return None
    if not 比們 or 錨 is None or (not _同根(錨[2], 工)):
        return None
    if 錨[0] not in 人們:
        return None
    這, 那 = (mt['a2'], mt['a1']) if any((_同根(w, 工) for w in mt['a2'].split())) else (mt['a1'], mt['a2'])
    if not any((_同根(w, 工) for w in 這.split())) or any((_同根(w, 工) for w in 那.split())):
        return None
    mq = _同問.fullmatch(問)
    if not mq:
        return None
    if _同字集(mq['a']) == _同字集(那):
        問行 = '問 x2'
    elif any((_同根(w, 工) for w in mq['a'].split())) and len(mq['a'].split()) == 1:
        問行 = '問 x1 - x2'
    else:
        return None
    if re.search('\\d', 問):
        return None
    if len(re.findall('\\d+(?:/\\d+)?(?:\\.\\d+)?', q.replace(',', ''))) != 用:
        return None
    import 事實旁路 as FB
    行 = ['# 來源：事實表句型 同工同酬（比較網的次數比 經 同一份工作每次收費相同 傳到錢）', '# 【常識預設：同工同酬】題目省略每次收費；同一份工作每次收費相同 → 錢＝次數×同一費率 → 錢的比＝次數的比']
    行 += [f'名 人{i + 1} = {n} ; 人' for i, n in enumerate(人們)]
    行.append(FB.名行('錢', 'dollar', '可分'))
    行.append(f"量 x1 = {mt['T'].replace(',', '')} ; {mt['p']} 的總收入（{這}＋{那}）")
    行.append(f'量 x2 = ? ; {那} 的收入')
    for a, b, k, s in 比們:
        行.append(f't0 比較({a}, {b}, 錢, 倍 {k})   # {s}（次數比 → 錢比：同工同酬）')
    行.append(f't0 量({人(錨[0])}, 錢, {錨[1]})   # {錨[3]}')
    行.append('t0 加總(x1, ' + ', '.join((f'人{i + 1}.錢' for i in range(len(人們)))) + ', x2)   # 組成：總收入＝每個人的這份工作收入＋另一份工作')
    行.append(問行)
    return '\n'.join(行) + '\n'

def 同工同酬開():
    import os
    return os.environ.get('同工同酬', '1') not in ('0', 'false', 'False')

def 判同工(q):
    return _判(讀同工表, q)

def 補同工(q, r):
    if not 同工同酬開():
        return r
    return _補(q, r, 判同工, 同工來源名, '［同工同酬］比較網次數比經同一費率傳到錢【常識預設：同工同酬】', '【同工同酬】')
_時刻式 = re.compile("\\b(?P<h>\\d{1,2})(?::(?P<m>\\d{2}))?\\s*(?P<ap>a\\.?\\s?m\\.?|p\\.?\\s?m\\.?|o'?clock)?(?=\\W|$)", re.I)

def 時刻分(片):
    s = str(片).strip().lower()
    if re.fullmatch('(?:at\\s+)?(?:noon|midday)', s):
        return 720
    if re.fullmatch('(?:at\\s+)?midnight', s):
        return 0
    m = _時刻式.search(s)
    if not m:
        return None
    h, mi, ap = (int(m['h']), int(m['m'] or 0), (m['ap'] or '').replace('.', '').replace(' ', ''))
    if mi >= 60 or h > 23:
        return None
    if ap in ('am', 'pm'):
        if not 1 <= h <= 12:
            return None
        return (h % 12 + (12 if ap == 'pm' else 0)) * 60 + mi
    if h > 12 or h == 0:
        return h * 60 + mi
    return None

def 時刻字(分):
    分 = int(分) % 1440
    h, mi = divmod(分, 60)
    return f"{h % 12 or 12}:{mi:02d} {('a.m.' if h < 12 else 'p.m.')}"
_時點序 = [('\\b(?:early )?morning\\b|\\bbreakfast\\b', 1), ('\\bnoon\\b|\\bmidday\\b|\\blunch(?:time)?\\b', 2.5), ('\\bafternoon\\b', 4), ('\\bevening\\b|\\bdinner\\b|\\bsupper\\b', 5), ('\\bnight\\b|\\bbedtime\\b', 6)]
_週 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')

def 時點(片):
    s = str(片).lower()
    週 = next((i for i, w in enumerate(_週) if w in s), None)
    段 = next((v for p, v in _時點序 if re.search(p, s)), None)
    if 週 is None and 段 is None:
        分 = 時刻分(s)
        return None if 分 is None else 分 / 240
    return (週 or 0) * 10 + (段 or 0)

def 主體名(片):
    s = re.sub('^\\s*(?:the|a|an|his|her|their|its|our|my|your)\\s+', '', str(片).strip(), flags=re.I).strip(' ,.')
    if not s:
        return (None, None)
    s = re.sub('\\b(Mr|Mrs|Ms|Dr)\\.\\s+', '\\1_', s)
    if s[0].isupper():
        return (s.replace(' ', '_'), '人')
    if re.fullmatch('[a-z]+s', s) and (not s.endswith('ss')):
        return (s, '群')
    return (s.replace(' ', '_'), '物主')
