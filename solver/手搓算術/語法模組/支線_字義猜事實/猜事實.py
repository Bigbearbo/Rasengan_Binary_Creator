# -*- coding: utf-8 -*-
import json, os, re, sys
from collections import Counter, defaultdict
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(HERE)
if MOD not in sys.path:
    sys.path.insert(0, MOD)
_詞 = None
_wn = None

def _基礎詞():
    global _詞
    if _詞 is None:
        _詞 = json.load(open(os.path.join(MOD, '知識庫', '基礎詞.json'), encoding='utf-8'))['詞']
    return _詞

def _網():
    global _wn
    if _wn is None:
        from 詞網帳 import wn
        _wn = wn
    return _wn
核心到類 = {'賣出': '出', '成本': '出', '購買': '入', '移轉': '移轉', '擁有': '持有'}
錨 = {'出': ['sell.v.01', 'spend.v.01', 'consume.v.02', 'use.v.01', 'remove.v.01'], '入': ['buy.v.01', 'get.v.01', 'receive.v.01'], '移轉': ['give.v.03', 'give.v.01', 'transfer.v.05'], '持有': ['own.v.01', 'have.v.01']}
_類快取 = {}

def 動詞類(lemma):
    if lemma in _類快取:
        return _類快取[lemma]
    v = _基礎詞().get(lemma) or {}
    類 = 核心到類.get(v.get('核心概念'))
    if not 類:
        wn = _網()
        好, 分 = (None, 0.0)
        for s in wn.synsets(lemma, 'v')[:5]:
            for k, 名們 in 錨.items():
                for 名 in 名們:
                    try:
                        x = s.wup_similarity(wn.synset(名)) or 0
                    except Exception:
                        x = 0
                    if x > 分:
                        好, 分 = (k, x)
        類 = 好 if 分 >= 0.4 else None
    _類快取[lemma] = 類
    return 類

def 名詞類(n):
    try:
        s = _網().synsets(n, 'n')
        return s[0].lexname() if s else '?'
    except Exception:
        return '?'
分數字 = {'half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'one-third': Fraction(1, 3), 'two-thirds': Fraction(2, 3), 'one-quarter': Fraction(1, 4), 'a quarter': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'three-quarters': Fraction(3, 4), 'three-fourths': Fraction(3, 4)}
_序 = {'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
_數字 = {'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50}
修飾表 = {'original': '初', 'originally': '初', 'initial': '初', 'initially': '初', 'first': '初', 'began': '初', 'started': '初', 'start': '初', 'before': '初', 'prior': '初', 'beginning': '初', 'remaining': '剩', 'remain': '剩', 'remains': '剩', 'left': '剩', 'resulting': '剩', 'unsold': '剩', 'still': '剩', 'more': '加', 'another': '加', 'additional': '加', 'total': '總', 'altogether': '總', 'combined': '總'}
非人 = {'Of', 'The', 'A', 'An', 'After', 'Having', 'From', 'Among', 'Following', 'Given', 'Determine', 'Find', 'Calculate', 'Compute', 'What', 'How', 'On', 'In', 'By', 'When', 'If', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'Red', 'Blue', 'Green', 'Work', 'State', 'Identify', 'Each', 'Before', 'During', 'Once', 'With', 'Since', 'There', 'This', 'That', 'These', 'Those', 'Its', 'His', 'Her', 'He', 'She', 'They', 'It', 'Then', 'Later', 'Next', 'Now', 'Also'}
主體名詞 = '(shop|store|farmer|school|tank|box|bakery|library|class|company|factory|club|jar|basket|team|garden|warehouse|market|baker|teacher|girl|boy|man|woman)'
剩字 = '(remaining|remain|remains|left|unsold|still|resulting)'

def _分數(s):
    s = s.lower()
    for k, v in sorted(分數字.items(), key=lambda x: -len(x[0])):
        if re.search('\\b' + re.escape(k) + '\\b', s):
            return v
    m = re.search('\\b(one|two|three|four|five|six|seven|eight|nine)[- ](halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)\\b', s)
    if m:
        return Fraction(_數字[m.group(1)], _序[m.group(2)])
    m = re.search('\\b(\\d+)\\s*/\\s*(\\d+)\\b', s)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    m = re.search('(\\d+(?:\\.\\d+)?)\\s*(%|percent)', s)
    if m:
        return Fraction(m.group(1)) / 100
    return None

def _人們(文):
    return [w for w in re.findall('\\b([A-Z][a-z]+)\\b', 文) if w not in 非人]

def 骨架(S, 前文=''):
    文 = S.replace('’', "'")
    小 = 文.lower()
    無分 = re.sub('\\d+\\s*/\\s*\\d+|\\d+(?:\\.\\d+)?\\s*(?:%|percent)', ' ', 文)
    錢 = re.search('\\$\\s?(\\d+(?:\\.\\d+)?)', 無分)
    數們 = [m.group(1) for m in re.finditer('(?<![\\d/.])(\\d+(?:\\.\\d+)?)(?![\\d/%])', 無分)]
    if not 數們:
        m = re.search('\\b(' + '|'.join(_數字) + ')\\s+([a-z]+s)\\b', 小)
        if m and (not re.search('\\b' + m.group(1) + '[- ](halves|thirds?|quarters?|fourths?|fifths?|sixths?|sevenths?|eighths?|ninths?|tenths?)', 小)):
            數們 = [str(_數字[m.group(1)])]
            無分 = re.sub('\\b' + m.group(1) + '\\b', 數們[0], 無分, count=1, flags=re.I)
    N = 數們[0] if 數們 else None
    物 = None
    if 錢:
        物 = 'dollars'
    elif N:
        m = re.search('\\b' + re.escape(N) + '\\s+(?:[a-z]+\\s+)?([a-z]+s)\\b', 無分)
        物 = m.group(1) if m else None
    if not 物:
        m = re.search('\\b(?:the|its|his|her|their)\\s+(?:[a-z]+\\s+)?([a-z]+s)\\b', 文)
        物 = m.group(1) if m else None
    if not 物 and 前文:
        m = list(re.finditer('\\b\\d+\\s+(?:[a-z]+\\s+)?([a-z]+s)\\b', 前文))
        物 = m[-1].group(1) if m else 'dollars' if '$' in 前文 or 'dollar' in 前文 else None
    人們 = _人們(文)
    前人 = _人們(前文)
    if not 人們 and 前人 and re.search('\\b(he|she|his|her|him)\\b', 文, re.I):
        人們 = [前人[-1]]
    主 = 人們[0] if 人們 else None
    if not 主:
        m = re.search('\\b(?:a|an|the)\\s+(?:[a-z]+\\s+)?' + 主體名詞 + '\\b', 文 + ' ' + 前文, re.I)
        主 = 'The ' + m.group(1).lower() if m else 前人[-1] if 前人 else None
    動 = []
    wn = _網()
    for w in re.findall('[a-z]+', 小):
        lem = wn.morphy(w, 'v')
        if not lem:
            n = wn.morphy(w, 'n')
            if n and n not in ('percent',):
                try:
                    for s in wn.synsets(n, 'n')[:1]:
                        for l in s.lemmas():
                            for d in l.derivationally_related_forms():
                                if d.synset().pos() == 'v':
                                    lem = d.name()
                                    break
                except Exception:
                    lem = None
        if lem and lem not in ('be', 'have', 'do', 'need', 'contain') and (len(lem) > 2):
            類 = 動詞類(lem)
            if 類 and (lem, 類) not in 動:
                動.append((lem, 類))
    修 = sorted({修飾表[w] for w in re.findall('[a-z]+', 小) if w in 修飾表})
    結構 = []
    if re.match('\\s*Of the\\b', 文):
        結構.append('前置Of')
    if re.match('\\s*(After|Having|Following)\\b', 文):
        結構.append('前置分詞')
    被動 = bool(re.search('\\b(is|are|was|were|been|be|got|gets)\\s+(\\w+ed|sold|spent|given|handed|lent|paid|sent|taken|bought|awarded|shown|told|thrown|brought|left)\\b', 文))
    if 被動:
        結構.append('被動')
    if re.match('\\s*(Determine|Find|Calculate|Compute|Work out|Identify|State)\\b', 文):
        結構.append('祈使')
    if 文.strip().endswith('?') or re.match('\\s*(How|What|Which)\\b', 文):
        結構.append('問')
    位 = set()
    if N:
        i = 無分.find(N)
        左, 右 = (無分[max(0, i - 30):i].lower(), 無分[i + len(N):i + len(N) + 40].lower())
        if re.search('(of the|of her|of his|of its|of their|collection of|stock of|supply of|group of)\\s*\\$?\\s*$', 左):
            位.add('N左of')
        if re.search('\\b' + 剩字 + '\\b', 右[:30]) or re.search('\\b' + 剩字 + '\\b[^.]{0,12}$', 左):
            位.add('N旁剩')
        if re.search('\\b(with|has|have|had|owns|holds|contains)\\s*\\$?\\s*$', 左):
            位.add('N左有')
    by = re.search('\\bby\\s+([A-Z][a-z]+)', 文)
    to = re.search('\\bto\\s+([A-Z][a-z]+)', 文)
    fr = re.search('\\bfrom\\s+([A-Z][a-z]+)', 文)
    if by and by.group(1) not in 非人:
        位.add('by人')
    if to and to.group(1) not in 非人:
        位.add('to人')
    if fr and fr.group(1) not in 非人:
        位.add('from人')
    if 被動:
        位.add('被動')
    if len(人們) >= 2:
        位.add('兩人')
    F = _分數(文)
    return {'主': 主, '人們': 人們, 'N': N, '物': 物, 'F': F, '動': 動, '修': 修, '結構': 結構, '位': sorted(位), '名類': 名詞類(物.rstrip('s')) if 物 else '?', 'by': by.group(1) if by else None, 'to': to.group(1) if to else None, 'from': fr.group(1) if fr else None}

def _分字(F):
    if F is None:
        return None
    if F.denominator in (20, 25, 50, 100) or ((F * 100).denominator == 1 and F.denominator > 10):
        return f'{F * 100}%'
    return f'{F.numerator}/{F.denominator}'

def 讀法們(S, 前文, 問句=False):
    k = 骨架(S, 前文)
    主, N, 物, F = (k['主'], k['N'], k['物'], k['F'])
    if not 主 or not 物:
        return (k, [])
    錢 = 物 == 'dollars'
    類們 = [c for _, c in k['動']]
    類 = next((c for c in 類們 if c in ('移轉', '出', '入')), None)
    lem們 = [l for l, _ in k['動']]
    if 類 == '出':
        動字 = 'sells' if any((l in ('sell', 'sale') for l in lem們)) else 'spends' if 錢 else 'uses'
    elif 類 == '入':
        動字 = 'buys'
    else:
        動字 = 'gives away'
    改 = []
    if 問句 or '祈使' in k['結構'] or '問' in k['結構']:
        量詞 = 'How much money' if 錢 else f'How many {物}'
        if '初' in k['修']:
            改.append(('問初', f'{量詞} did {主} have at first?'))
        改.append(('問剩', f'{量詞} does {主} have left?'))
        改.append(('問現', f'{量詞} does {主} have now?'))
        if '總' in k['修']:
            改.append(('問總', f'{量詞} does {主} have in total?'))
        if 類 == '出':
            改.append(('問出', f"{量詞} does {主} {(動字[:-1] if 動字.endswith('s') else 動字)}?"))
        return (k, 改[:5])
    Fs = _分字(F)
    量 = (f'{N} dollars' if 錢 else f'{N} {物}') if N else None
    兩 = [p for p in k['人們']][:2]
    if (類 in ('移轉', '出') or (類 is None and N)) and len(兩) == 2 and (N or Fs):
        A, B = 兩
        給 = f'{N} {物}' if N else f'{Fs} of the {物}'
        改.append(('主給', f'{A} gives {給} to {B}.'))
        改.append(('反給', f'{B} gives {給} to {A}.'))
        return (k, 改)
    if N and Fs and (類 in ('出', '移轉')):
        改.append(('有N出分', f'{主} has {量}. {主} {動字} {Fs} of the {物}.'))
        改.append(('出分後剩N', f'{主} {動字} {Fs} of the {物}. {主} has {量} left.'))
    elif N and Fs and (類 == '入'):
        改.append(('有N入分', f'{主} has {量}. {主} buys {Fs} more {物}.'))
    elif Fs and 類 in ('出', '移轉'):
        改.append(('出分', f'{主} {動字} {Fs} of the {物}.'))
        改.append(('出分剩', f'{主} {動字} {Fs} of the remaining {物}.'))
    if N and (not Fs):
        if 類 in ('出', '移轉'):
            改.append(('出N', f'{主} {動字} {量}.'))
        if 類 == '入' or '加' in k['修']:
            改.append(('入N', f'{主} gets {N} more dollars.' if 錢 else f'{主} buys {N} more {物}.'))
        改.append(('剩N', f'{主} has {量} left.'))
        改.append(('有N', f'{主} has {量}.'))
    seen, out = (set(), [])
    for 名, 句 in 改:
        if 句 not in seen:
            seen.add(句)
            out.append((名, 句))
    return (k, out[:5])
字義先驗 = {'有N出分': 3, '出分後剩N': 1, '有N入分': 3, '出分': 3, '出分剩': 1, '出N': 2, '入N': 2, '剩N': 0.5, '有N': 1, '主給': 3, '反給': 1, '問剩': 3, '問現': 2, '問初': 2.5, '問總': 2, '問出': 1}

def 線索鍵(k, 名):
    return json.dumps({'動詞類': sorted({c for _, c in k['動']}), '位': k['位'], '修': k['修'], '讀法': 名}, ensure_ascii=False, sort_keys=True)

def 分(k, 名, 排, 經驗):
    s = 字義先驗.get(名, 0)
    if 名 == '問初' and '初' in k['修']:
        s += 2
    if 排 in ('b', 'c'):
        位 = set(k['位'])
        if 'N旁剩' in 位 and 名 in ('出分後剩N', '剩N'):
            s += 3
        if 'N旁剩' in 位 and 名 in ('有N出分', '有N', '有N入分'):
            s -= 2
        if ('N左of' in 位 or 'N左有' in 位) and 名 in ('有N出分', '有N', '有N入分'):
            s += 1
        if '被動' in 位 and 'by人' in 位 and (名 == '反給'):
            s += 3
        if '被動' in 位 and 'by人' not in 位 and ('to人' not in 位) and (名 == '反給'):
            s += 3
        if 'to人' in 位 and '被動' not in 位 and (名 == '主給'):
            s += 1
        if 'from人' in 位 and 名 == '反給':
            s += 3
    if 排 in ('c', 'd') and 經驗 is not None:
        e = 經驗.get(線索鍵(k, 名))
        if e:
            s += 4 * (e['對'] - e['錯']) / (e['對'] + e['錯'] + 1)
    return s
_指 = None
_快取 = {}

def 主答(q):
    global _指
    if q in _快取:
        return _快取[q]
    if _指 is None:
        import 指揮前置 as 指
        _指 = 指
    try:
        r = _指.事實表答(q)
        r = {'判': r.get('判'), '答': r.get('答'), '因': str(r.get('因') or '')}
    except Exception as e:
        r = {'判': '拒', '答': None, '因': f'例外 {type(e).__name__}'}
    _快取[q] = r
    return r

def _值(x):
    try:
        return Fraction(str(x).replace(',', '').strip())
    except Exception:
        return None

def _卡句(題, r):
    因 = r.get('因') or ''
    句們 = re.split('(?<=[.?!])\\s+', 題.strip())
    if '沒有問句' in 因:
        return (句們[-1], True)
    m = re.search('[：:]\\s*(.+?)\\s*$', 因)
    if not m:
        return (None, False)
    S = m.group(1).rstrip('?').strip()
    原 = next((s for s in 句們 if s.rstrip('?.!').strip()[:40] == S.rstrip('?.!').strip()[:40]), None)
    if 原 is None:
        原 = next((s for s in 句們 if S[:25] and S[:25] in s), None)
    if 原 is None:
        return (None, False)
    問 = 原.strip().endswith('?') or bool(re.match('\\s*(How|What|Which|Determine|Find|Calculate|Compute|Work out)\\b', 原))
    return (原, 問)

def 展開(題, 層=0, 預算=None):
    預算 = 預算 if 預算 is not None else [int(os.environ.get('猜事實預算', '20'))]
    r = 主答(題)
    if r['判'] == '答':
        v = _值(r['答'])
        return {'答': str(r['答']) if v is not None and v >= 0 else None}
    if 層 >= 3 or 預算[0] <= 0:
        return {'答': None}
    原, 問 = _卡句(題, r)
    if not 原:
        return {'答': None}
    前文 = 題[:題.find(原)]
    k, 讀們 = 讀法們(原, 前文, 問句=問)
    子 = []
    for 名, 新句 in 讀們:
        if 預算[0] <= 0:
            break
        預算[0] -= 1
        新題 = 題.replace(原, 新句, 1)
        if '沒有問句' in r['因']:
            新題 = 題.rstrip() + ' ' + 新句
        r2 = 主答(新題)
        if r2['判'] != '答':
            原2, _ = _卡句(新題, r2)
            if not 原2 or 原2 == 原:
                子.append((名, 新題, {'答': None}))
                continue
        子.append((名, 新題, 展開(新題, 層 + 1, 預算)))
    return {'答': None, '句': 原, 'k': k, '子': 子}

def 首猜(樹, 排, 經驗):
    if 樹.get('答') is not None:
        return (樹['答'], [])
    if '子' not in 樹:
        return (None, [])
    k = 樹['k']
    for 名, 新題, 子樹 in sorted(樹['子'], key=lambda x: -分(k, x[0], 排, 經驗)):
        a, 路 = 首猜(子樹, 排, 經驗)
        if a is not None:
            return (a, [(k, 名)] + 路)
    return (None, [])

def 全答(樹):
    if 樹.get('答') is not None:
        return {樹['答']}
    out = set()
    for _, _, 子樹 in 樹.get('子', []):
        out |= 全答(子樹)
    return out

def 變形題(q):
    return re.sub('(?<![\\d/.])(\\d+)(?![\\d/])', lambda m: str(int(m.group(1)) + 6), q)

def 讀題檔(p):
    t = open(p, encoding='utf-8').read()
    if p.endswith('.jsonl'):
        for l in t.splitlines():
            if l.strip():
                d = json.loads(l)
                yield (d.get('號'), d.get('文') or d.get('題'), str(d.get('標')))
        return
    for i, m in enumerate(re.finditer('(.+?)\\nAnswer:\\s*(\\S+)', t, re.S)):
        yield (f'{os.path.basename(p)}#{i + 1}', m.group(1).strip(), m.group(2).strip())

def _讀帳(p):
    d = {}
    if p and os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            if l.strip():
                x = json.loads(l)
                d[x['鍵']] = {'對': x['對'], '錯': x['錯'], '例': x.get('例', [])}
    return d

def _寫帳(p, d, 提案=False):
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        for 鍵, x in sorted(d.items(), key=lambda kv: -kv[1]['對']):
            y = {'鍵': 鍵, **x}
            if 提案:
                y['提案進主線'] = x['對'] >= 5 and x['錯'] == 0
            f.write(json.dumps(y, ensure_ascii=False) + '\n')

def 跑(檔們, 帳=None, 經驗檔=None, 出=None, 記=print):
    帳 = 帳 or os.path.join(HERE, '自學規則帳.jsonl')
    經驗檔 = 經驗檔 or os.path.join(HERE, '經驗帳.jsonl')
    規則 = _讀帳(帳)
    經驗 = _讀帳(經驗檔)
    計 = Counter()
    結果們 = []
    for p in 檔們:
        for 號, q, 標 in 讀題檔(p):
            樹 = 展開(q)
            if 樹.get('答') is not None:
                計['主答'] += 1
                結果們.append({'號': 號, '判': '主答'})
                continue
            vb = _值(標)

            def 是(a):
                return a is not None and (_值(a) == vb if vb is not None else str(a) == 標)
            列 = {'號': 號}
            for 排 in ('a', 'b', 'c'):
                a, 路 = 首猜(樹, 排, 經驗)
                列[排] = {'答': a, '路': [名 for _, 名 in 路], '對': 是(a)}
                if a is not None:
                    計[f'{排}猜'] += 1
                    計[f'{排}對' if 是(a) else f'{排}錯'] += 1
            a, 路 = 首猜(樹, 'c', 經驗)
            if a is None:
                計['拒'] += 1
                列['判'] = '拒'
                結果們.append(列)
                continue
            k0 = 樹['k']
            同答讀法 = [名 for 名, _, 子樹 in 樹['子'] if a in 全答(子樹)]
            待辨 = len(同答讀法) > 1
            列.update({'判': '猜', '待辨': 待辨, '同答讀法': 同答讀法, '卡句': 樹['句'], '首猜讀法': 路[0][1] if 路 else None})
            if 待辨:
                計['待辨'] += 1
                列['區分題'] = 變形題(q)
            對 = 是(a)
            for k, 名 in 路:
                e = 經驗.setdefault(線索鍵(k, 名), {'對': 0, '錯': 0, '例': []})
                e['對' if 對 else '錯'] += 1
                if not 對 and len(e['例']) < 8:
                    e['例'].append(號)
            if 對 and (not 待辨):
                for k, 名 in 路:
                    鍵 = json.dumps({'動詞類': sorted({c for _, c in k['動']}), '名詞類': k['名類'], '修': k['修'], '結構': k['結構'], '位': k['位'], '讀法': 名}, ensure_ascii=False, sort_keys=True)
                    x = 規則.setdefault(鍵, {'對': 0, '錯': 0, '例': []})
                    x['對'] += 1
                    if len(x['例']) < 8:
                        x['例'].append(號)
            elif not 對:
                for k, 名 in 路:
                    鍵 = json.dumps({'動詞類': sorted({c for _, c in k['動']}), '名詞類': k['名類'], '修': k['修'], '結構': k['結構'], '位': k['位'], '讀法': 名}, ensure_ascii=False, sort_keys=True)
                    if 鍵 in 規則:
                        規則[鍵]['錯'] += 1
            結果們.append(列)
    _寫帳(帳, 規則, 提案=True)
    _寫帳(經驗檔, 經驗)
    if 出:
        with open(出, 'w', encoding='utf-8', newline='\n') as f:
            for x in 結果們:
                f.write(json.dumps(x, ensure_ascii=False, default=str) + '\n')
    提案 = sum((1 for d in 規則.values() if d['對'] >= 5 and d['錯'] == 0))
    記(f"[猜事實] 主答 {計['主答']}｜拒（沒有讀法算得出）{計['拒']}｜待辨 {計['待辨']}｜規則 {len(規則)} 條，提案進主線 {提案} 條")
    for 排, 名 in (('a', '只字義'), ('b', '＋左右位置'), ('c', '＋經驗帳')):
        記(f"  首猜 {名}：猜 {計[排 + '猜']}，對 {計[排 + '對']}／錯 {計[排 + '錯']}")
    return (計, 結果們)

def 對照實驗(檔, 經驗檔=None, 記=print):
    經驗 = _讀帳(經驗檔) if 經驗檔 else {}
    經驗d = {}
    計 = Counter()
    for 號, q, 標 in 讀題檔(檔):
        句們 = re.split('(?<=[.?!])\\s+', q.strip())
        原 = 句們[2]
        k, 讀們 = 讀法們(原, ' '.join(句們[:2]))
        if not 讀們:
            計['沒讀法'] += 1
            continue
        式 = '被動' if '被動' in k['結構'] else '主動'
        結 = {}
        for 名, 新句 in 讀們:
            r = 主答(q.replace(原, 新句, 1))
            結[名] = r['答'] if r['判'] == '答' else None
        for 排 in ('a', 'b', 'c', 'd'):
            名 = max(讀們, key=lambda x: 分(k, x[0], 排, 經驗 if 排 == 'c' else 經驗d))[0]
            對 = 結[名] is not None and _值(結[名]) == _值(標)
            計[式, 排, '對' if 對 else '錯'] += 1
        for 排, 帳 in (('c', 經驗), ('d', 經驗d)):
            名 = max(讀們, key=lambda x: 分(k, x[0], 排, 帳))[0]
            對 = 結[名] is not None and _值(結[名]) == _值(標)
            e = 帳.setdefault(線索鍵(k, 名), {'對': 0, '錯': 0, '例': []})
            e['對' if 對 else '錯'] += 1
            if not 對:
                for 名2, _ in 讀們:
                    if 名2 != 名 and 結[名2] is not None and (_值(結[名2]) == _值(標)):
                        帳.setdefault(線索鍵(k, 名2), {'對': 0, '錯': 0, '例': []})['對'] += 1
    for 式 in ('主動', '被動'):
        記(f'[對照 {式}] ' + '｜'.join((f"{名} 首猜對 {計[式, 排, '對']}／錯 {計[式, 排, '錯']}" for 排, 名 in (('a', '只字義'), ('b', '＋位置'), ('c', '＋位置＋經驗'), ('d', '字義＋經驗（無手寫位置規則）')))))
    if 計['沒讀法']:
        記(f"[對照] 沒讀法 {計['沒讀法']}")
    if 經驗檔:
        _寫帳(經驗檔, 經驗)
    return 計
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == '對照':
        kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
        對照實驗(a[1], kv.get('--經驗'))
        sys.exit(0)
    kv = {x.split('=', 1)[0]: x.split('=', 1)[1] for x in a if x.startswith('--') and '=' in x}
    檔們 = [x for x in a if not x.startswith('--')]
    跑(檔們, kv.get('--帳'), kv.get('--經驗'), kv.get('--出'))
