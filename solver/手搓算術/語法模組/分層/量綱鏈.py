# -*- coding: utf-8 -*-
import itertools, collections, re, sys
from fractions import Fraction as F
from 分層 import 拆所求 as S
空 = S.空

def _值(x):
    if not isinstance(x, str):
        return None
    t = x.strip().rstrip('%')
    try:
        v = F(t)
    except (ValueError, ZeroDivisionError):
        return None
    v = v / 100 if x.strip().endswith('%') else v
    if type(x) is not str:
        from 說式 import 數 as _數
        return _數.句數(x, v)
    return v
from 分層 import 詞表 as _W
錢名 = _W.錢名_量綱鏈
量詞頭開 = '--不要A2量詞頭' not in sys.argv
量詞 = {'cup', 'tablespoon', 'teaspoon', 'tbsp', 'tsp', 'liter', 'litre', 'milliliter', 'ml', 'gallon', 'quart', 'pint', 'ounce', 'pound', 'gram', 'kilogram', 'kg', 'ton', 'meter', 'foot', 'inch', 'yard', 'mile', 'centimeter', 'cm', 'kilometer', 'km'}

def _量詞頭(u, 品名):
    ws = str(u).lower().split()
    if not 量詞頭開 or len(ws) < 2:
        return u
    from 分層 import 詞形 as W
    頭 = W.單數(ws[0])
    if 頭 not in 量詞 or ws[1] == 'of':
        return u
    在 = {W.單數(str(x).lower()) for x in 品名}
    return 頭 if 頭 in 在 else u

def _綱(p, 品名):
    d, 標 = S.量綱(p, 品名)
    out = collections.Counter()
    for u, e in d.items():
        u = _量詞頭(u, 品名)
        out['usd' if str(u).lower() in 錢名 else u] += e
    return (collections.Counter({u: e for u, e in out.items() if e}), 標)

def 量們(parsed, 品名):
    out = []
    for i, p in enumerate(parsed):
        c, a = (p.get('概念'), p.get('參數', []))
        if c not in ('擁有', '速率', '單價') or p.get('_併入'):
            continue
        n = a[1] if c == '單價' else a[2] if len(a) > 2 else None
        v = _值(n)
        if v is None or v == 0:
            continue
        d, 標 = _綱(p, 品名)
        if not d:
            continue
        d = _價量詞(p, d, parsed)
        out.append({'量綱': frozenset(d.items()), '值': v, '主': tuple(標), '句': p.get('句號'), '名': f'{c}{a[:2]}', 'i': i, **({'名單人數': True} if p.get('_個數') else {})})
    return out
價量詞開 = '--不要A2價量詞' not in sys.argv

def _價量詞(p, d, parsed):
    if not 價量詞開:
        return d
    from 分層 import 詞形 as W
    c, a = (p.get('概念'), p.get('參數', []))
    頭 = lambda x: W.單數(str(x).lower().split()[0]) if str(x).strip() else ''
    if c == '單價' and len(a) > 2 and isinstance(a[2], str) and (W.單數(a[2].strip().lower()) in 量詞):
        U, M = (W.單數(a[2].strip().lower()), str(a[0]))
        if any((q.get('概念') == '速率' and len(q.get('參數', [])) > 3 and (W.單數(str(q['參數'][1]).lower()) == U) and (頭(q['參數'][3]) == 頭(M)) and (str(q['參數'][3]).lower() != M.lower()) for q in parsed)):
            return collections.Counter({'usd': 1, U: -1})
    if c == '擁有' and len(a) > 1 and isinstance(a[1], str):
        ws = a[1].lower().split()
        if len(ws) == 2 and W.單數(ws[1]) in 量詞 and (d.get(a[1]) == 1):
            if any((q.get('概念') == '單價' and len(q.get('參數', [])) > 2 and (str(q['參數'][0]).lower() == ws[0]) and (W.單數(str(q['參數'][2]).lower()) == W.單數(ws[1])) for q in parsed)):
                d = collections.Counter(d)
                d[a[1]] -= 1
                d[str(next((q['參數'][0] for q in parsed if q.get('概念') == '單價' and str(q['參數'][0]).lower() == ws[0])))] += 1
                return collections.Counter({u: e for u, e in d.items() if e})
    return d
單位別名開 = '--不要A2二十單位別名' not in sys.argv
_別名虛字 = {'of', 'for', 'the', 'a', 'an', 'per', 'each', 'to'}

def 併別名(qs):
    if not 單位別名開:
        return qs
    from 分層 import 詞形 as W
    向 = collections.defaultdict(set)
    for q in qs:
        for u, e in q['量綱']:
            向[u].add(e > 0)
    單 = {u: W.單數(str(u).lower()) for u in 向 if len(str(u).split()) == 1}
    表 = {}
    for a, s in 向.items():
        if len(str(a).split()) < 2 or len(s) != 1:
            continue
        字 = [W.單數(w) for w in str(a).lower().split() if w not in _別名虛字]
        候 = {b for b, sb in 單.items() if sb in 字 and len(向[b]) == 1 and (向[b] != s)}
        if len(候) == 1:
            表[a] = 候.pop()
    if not 表:
        return qs
    out = []
    for q in qs:
        c = collections.Counter()
        for u, e in q['量綱']:
            c[表.get(u, u)] += e
        out.append(dict(q, 量綱=frozenset(((u, e) for u, e in c.items() if e))))
    return out
分段率開 = '--不要A2二一分段率' not in sys.argv
_分段每 = re.compile('\\s*(\\d+(?:\\.\\d+)?)\\s+([a-z][a-z \\-]*)\\s*', re.I)

def 拆分段率(qs):
    if not 分段率開:
        return qs
    from 分層 import 詞形 as W
    out, 拆 = ([], False)
    for q in qs:
        d = dict(q['量綱'])
        段 = [(u, m) for u, e in d.items() if e == -1 and (m := _分段每.fullmatch(str(u)))]
        if len(段) != 1:
            out.append(q)
            continue
        u, m = 段[0]
        n = F(m.group(1))
        if n == 0:
            return None
        ws = m.group(2).lower().split()
        單位 = ' '.join(ws[:-1] + [W.單數(ws[-1])])
        段名 = '段·' + '_'.join(str(u).split())
        d.pop(u)
        d[段名] = -1
        out.append(dict(q, 量綱=frozenset(d.items())))
        out.append({'量綱': frozenset({(單位, 1), (段名, -1)}), '值': _值(m.group(1)), '主': q.get('主', ()), '句': q.get('句'), '名': f'分段[{u}]'})
        拆 = True
    return out if 拆 else qs
質 = [13, 17, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67]
基本時間單位 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year'}

def 分段相加(結, 全, 段內排序=False):
    段 = [r for r in 結 if r[3] <= 全 and len(r[3]) >= 2]
    分 = set()
    for k in (2, 3):
        for 組 in itertools.combinations(段, k):
            ids = [r[3] for r in 組]
            if sum(map(len, ids)) == len(全) and frozenset().union(*ids) == 全:
                分.add((sum((r[1] for r in 組)), tuple(sorted((tuple(sorted(r[2]) if 段內排序 else r[2]) for r in 組)))))
        if 分:
            break
    return 分
枚舉合計開 = True
推算式內算寫了 = True
枚舉限全部開 = '--不要A2枚舉限全部' not in sys.argv

def _所求是全部(parsed):
    asks = [p for p in parsed if p.get('概念') == '問題']
    q = asks[0]['參數'][0] if len(asks) == 1 and asks[0].get('參數') else None
    if not isinstance(q, dict):
        return True
    if q.get('概念') != '加':
        return True if not any((isinstance(x, dict) for x in q.get('參數', []))) else False
    return all((isinstance(x, dict) and (not any((isinstance(y, dict) for y in x.get('參數', [])))) for x in q.get('參數', [])))
枚舉整名開 = '--不要A2十九枚舉整名' not in sys.argv

def _所求主人(parsed):
    asks = [p for p in parsed if p.get('概念') == '問題']
    q = asks[0]['參數'][0] if len(asks) == 1 and asks[0].get('參數') else None
    if not isinstance(q, dict) or not q.get('參數') or isinstance(q['參數'][0], dict):
        return None
    主 = str(q['參數'][0]).strip().lower()
    return None if 主 in ('', '-', '—') else 主

def 枚舉合計(qs, 目標, parsed):
    分 = set()
    if 枚舉限全部開 and (not _所求是全部(parsed)):
        return 分
    for q0 in qs:
        p0 = parsed[q0['i']] if isinstance(q0.get('i'), int) and q0['i'] < len(parsed) else {}
        a0 = p0.get('參數', [])
        if p0.get('概念') != '擁有' or len(q0['量綱']) != 1 or len(a0) < 3:
            continue
        (u, k), = q0['量綱']
        n = _值(a0[2])
        if k != 1 or n is None or n.denominator != 1 or (not 2 <= n <= 9):
            continue
        n = int(n)
        餘 = [q for q in qs if q is not q0]
        if len({q['名'] for q in 餘}) != len(餘):
            continue
        全 = frozenset((id(q) for q in 餘))
        結 = [r for r in 候選(餘, 目標, 可合=False) if r[3] <= 全]
        字 = re.compile('\\b' + re.escape((str(u).lower().split() or [''])[-1].rstrip('s')) + ('(?:s|es)?\\b' if 枚舉整名開 else ''))
        if 枚舉整名開 and (所主 := _所求主人(parsed)) and (所主 in {str(parsed[q['i']].get('參數', [''])[0]).strip().lower() for q in 餘 if isinstance(q.get('i'), int)}):
            continue
        if not any((字.search(str(parsed[q['i']].get('參數', [''])[0]).lower()) for q in 餘 if isinstance(q.get('i'), int))):
            continue
        含 = collections.defaultdict(list)
        for r in 結:
            for x in r[3]:
                含[x].append(r)
        序 = [id(q) for q in 餘]
        步 = [0]

        def 找(已, 選):
            步[0] += 1
            if 步[0] > 20000 or len(分) > 4:
                return
            剩 = [x for x in 序 if x not in 已]
            if not 剩:
                if len(選) == n:
                    分.add((sum((r[1] for r in 選)), tuple((tuple(r[2]) for r in 選))))
                return
            if len(選) >= n:
                return
            for r in 含[剩[0]]:
                if not r[3] & 已:
                    找(已 | r[3], 選 + [r])
        找(frozenset(), [])
    return 分
提公因數開 = '--不要A2提公因數' not in sys.argv
名單平分開 = '--不要A2名單平分' not in sys.argv

def 提公因數(qs, 目標):
    分 = set()
    for c in qs:
        餘 = [q for q in qs if q is not c]
        if len(餘) < 4:
            continue
        全 = frozenset((id(q) for q in 餘))
        除 = 名單平分開 and c.get('名單人數') and (len(c['量綱']) == 1) and all((dict(目標).get(u) == -k for u, k in c['量綱']))
        for e in (1, -1) if 除 else (1,):
            d = collections.Counter(dict(目標))
            for u, k in c['量綱']:
                d[u] -= k * e
            目 = frozenset(((u, k) for u, k in d.items() if k))
            if not 目:
                continue
            for v, 式 in 分段相加(候選(餘, 目, 可合=False), 全):
                分.add((v * c['值'] if e > 0 else v / c['值'], tuple((tuple(x) + ((c['名'], e),) for x in 式))))
    if not 分 and 列舉每段開:
        分 = _列舉每段(qs, 目標)
    return 分
列舉每段開 = '--不要A2列舉每段' not in sys.argv

def _列舉每段(qs, 目標):
    分 = set()
    for c in qs:
        if not c.get('名單人數') or len(c['量綱']) != 1:
            continue
        餘 = [q for q in qs if q is not c]
        if not 2 <= len(餘) <= 3 or len({q['句'] for q in 餘}) != 1 or (not all((str(q['名']).startswith('速率') for q in 餘))):
            continue
        d = collections.Counter(dict(目標))
        for u, k in c['量綱']:
            d[u] -= k
        目 = frozenset(((u, k) for u, k in d.items() if k))
        if not all((q['量綱'] == 目 for q in 餘)):
            continue
        分.add((sum((q['值'] for q in 餘)) * c['值'], tuple((((q['名'], 1), (c['名'], 1)) for q in 餘))))
    return 分

def _乘(組):
    d = collections.Counter()
    v = F(1)
    for q, e in 組:
        for u, k in q['量綱']:
            d[u] += k * e
        v = v * q['值'] if e > 0 else v / q['值']
    return (frozenset(((u, k) for u, k in d.items() if k)), v)
合字 = re.compile('\\b(total|in all|altogether|combined|together|both|all of them|them|they)\\b', re.I)

def 候選(qs, 目標, 最多=5, 可合=True):
    qs = list(qs)
    群 = collections.defaultdict(list)
    for q in qs:
        群[q['量綱']].append(q)
    for d, g in 群.items():
        if 可合 and len(g) > 1 and (len({q['主'] for q in g}) == len(g)):
            qs.append({'量綱': d, '值': sum((q['值'] for q in g)), '主': ('合計',), '句': None, '名': '合計(' + '+'.join((q['名'] for q in g)) + ')', '含': g})
    結 = []
    n = len(qs)
    for k in range(1, min(最多, n) + 1):
        for 選 in itertools.combinations(range(n), k):
            用 = [qs[i] for i in 選]
            含 = [id(x) for q in 用 for x in q.get('含', [q])]
            if len(含) != len(set(含)):
                continue
            合 = [q for q in 用 if q.get('含')]
            if len(合) > 1:
                continue
            if 合 and any((set(q['主']) & {s for x in 合[0]['含'] for s in x['主']} for q in 用 if not q.get('含'))):
                continue
            for 號 in itertools.product((1, -1), repeat=k):
                d, v = _乘(list(zip(用, 號)))
                if d == 目標:
                    結.append((len(set(含)), v, [(q['名'], e) for q, e in zip(用, 號)], frozenset(含)))
    return 結
減字 = re.compile('\\b(average|mean|differ\\w*|more|less|fewer|left|remain\\w*|longer|shorter|faster|slower|older|younger|than|after|before|change|rest|extra|percent|%|fraction|half|twice|each|per)\\b', re.I)

def 原文數(parsed):
    s = set()
    for p in parsed:
        for m in re.finditer('(?<![\\w.])\\$?(\\d[\\d,]*(?:\\.\\d+)?)', str(p.get('原文') or '')):
            try:
                s.add(F(m.group(1).replace(',', '')))
            except ValueError:
                pass
    return s - 率分母一(parsed)
率分母一開 = '--不要A2率分母一' not in sys.argv

def 率分母一(parsed):
    if not 率分母一開:
        return set()
    分母 = collections.defaultdict(set)
    for p in parsed:
        a, c = (p.get('參數', []), p.get('概念'))
        j = 3 if c == '速率' else 2 if c == '單價' else None
        if j is not None and len(a) > j and isinstance(a[j], str) and re.fullmatch('[a-z][a-z \\-]*', a[j].strip(), re.I):
            分母[str(p.get('原文') or '')].add(a[j].strip().lower())
    有一 = False
    for 句 in {str(p.get('原文') or '') for p in parsed}:
        for m in re.finditer('(?<![\\w.])\\$?(\\d[\\d,]*(?:\\.\\d+)?)', 句):
            try:
                if F(m.group(1).replace(',', '')) != 1:
                    continue
            except ValueError:
                continue
            後 = 句[m.end():].lower()
            if not any((re.match('\\s+' + re.escape(u) + '(?:e?s)?\\b', 後) for u in 分母.get(句, ()))):
                return set()
            有一 = True
    return {F(1)} if 有一 else set()
分數原文開 = '--不要A2分數原文' not in sys.argv

def 分數抵(parsed, 漏, 有):
    if not 分數原文開 or not 漏:
        return 漏
    漏 = set(漏)
    for p in parsed:
        for m in re.finditer('(?<![\\w./])(\\d+)/(\\d+)(?![\\w/])', str(p.get('原文') or '')):
            a, b = (int(m.group(1)), int(m.group(2)))
            if b and F(a, b) in 有:
                漏 -= {F(a), F(b)}
    return 漏
名內數開 = '--不要A2名內數' not in sys.argv

def 名內數(parsed):
    s = set()
    if not 名內數開:
        return s

    def 走(x):
        if isinstance(x, dict):
            for a in x.get('參數', []):
                走(a)
        elif isinstance(x, list):
            for a in x:
                走(a)
        elif isinstance(x, str) and _值(x) is None:
            for m in re.finditer('(?<![\\w./])(\\d+)(?=\\s+[a-z])', x, re.I):
                s.add(F(m.group(1)))
    for p in parsed:
        if p.get('概念') in ('擁有', '速率', '單價'):
            a = p.get('參數', [])
            走([a[j] for j in (0, 1, 3) if j < len(a) and (not (p.get('概念') == '單價' and j == 1))])
    return s
事件 = {'變化', '移轉', '購買', '賣出'}

def 有個數(x):
    if isinstance(x, dict):
        return x.get('概念') == '個數' or any((有個數(a) for a in x.get('參數', [])))
    if isinstance(x, list):
        return any((有個數(a) for a in x))
    return False
_時段片語 = re.compile('\\bafter\\s+(?:\\w+ing\\s+)?(?:for\\s+)?(?:\\d[\\d.,]*|an?|one|two|three|four|five|six|seven|eight|nine|ten|twelve)\\s+(?:second|minute|hour|day|week|month|year)s?\\b', re.I)

def 所求句減字(句):
    m = 減字.search(re.sub('\\bhow (much|many)\\b', '', 句, flags=re.I))
    return m.group(1) if m and m.group(1).lower() not in ('each', 'per') else None

def 沒用到有數事實(parsed, 也吃=()):
    for p in parsed:
        if p.get('概念') not in ('擁有', '速率', '單價', '問題', *也吃) and any((_值(a) is not None for a in p.get('參數', []) if isinstance(a, str))):
            return f"有數的事實沒用到（{p.get('概念')}）"
    if any((有個數(p) for p in parsed if p.get('概念') != '問題')):
        return '有「個數」事實沒用到'
    return None
方程當推算 = True
字面式自算 = True
常識數當量 = True

def _字面式(x):
    if isinstance(x, str):
        return _值(x)
    if not isinstance(x, dict):
        return None
    c, a = (x.get('概念'), x.get('參數', []))
    vs = [_字面式(q) for q in a]
    if not vs or any((v is None for v in vs)):
        return None
    if c == '加':
        return sum(vs, F(0))
    if c == '減' and len(vs) == 2:
        return vs[0] - vs[1]
    if c == '乘':
        r = F(1)
        for v in vs:
            r *= v
        return r
    if c == '除' and len(vs) == 2 and (vs[1] != 0):
        return vs[0] / vs[1]
    return None
_常識單位 = re.compile('^\\s*([a-z]+?)s?\\s+(?:in|per)\\s+(?:an?\\s+)?[a-z]+\\s*$', re.I)

def 常識量們(parsed):
    out = []
    if not 常識數當量:
        return out
    for i, p in enumerate(parsed):
        a = p.get('參數', [])
        if p.get('概念') != '預設值' or len(a) < 2 or (not isinstance(a[1], str)):
            continue
        v, m = (_值(a[0]), _常識單位.match(a[1]))
        if v is None or v == 0 or (not m):
            continue
        out.append({'量綱': frozenset({(m.group(1).lower(), 1)}), '值': v, '主': (), '句': p.get('句號'), '名': f'預設值{a[:2]}', 'i': i})
    return out

def 解推算(parsed):
    from 分層 import 轉換層 as C
    事實 = [p for p in parsed if p.get('概念') != '問題']
    新 = []
    併入 = set()
    for p in parsed:
        c, a = (p.get('概念'), p.get('參數', []))
        if 方程當推算 and c == '方程' and (len(a) == 2):
            for 左, 右 in ((a[0], a[1]), (a[1], a[0])):
                if isinstance(左, dict) and 左.get('概念') in ('擁有', '速率') and (len(左.get('參數', [])) > 2) and (str(左['參數'][2]) in ('?', '？')) and isinstance(右, dict):
                    p = dict(p, 概念=左['概念'], 參數=list(左['參數'][:2]) + [右] + list(左['參數'][3:]))
                    c, a = (p['概念'], p['參數'])
                    併入 |= _引用格(右)
                    break
        k = 1 if c == '單價' else 2
        if 字面式自算 and c == '速率' and (len(a) > k) and isinstance(a[k], dict) and ((v := _字面式(a[k])) is not None):
            字 = f'{v.numerator}/{v.denominator}' if v.denominator != 1 else str(v.numerator)
            if getattr(v, '說', None) is not None:
                from 說式 import 數 as _數
                字 = _數.推字(字, v.說)
            p = dict(p, 參數=a[:k] + [字] + a[k + 1:])
            新.append(p)
            continue
        if c in ('擁有', '速率', '單價') and len(a) > k and isinstance(a[k], dict):
            其他 = [q for q in 事實 if q is not p]
            r = C.答(其他 + [{'概念': '問題', '參數': [a[k]], '原文': '', '句號': p.get('句號'), '出處': '量綱鏈推算'}], 開=C.全功能)
            if r.get('status') != 'ok':
                return (None, f"推算行解不出（第 {p.get('句號')} 句：{str(r.get('reason'))[:30]}）")
            個 = a[k].get('概念') == '個數'
            p = dict(p, 參數=a[:k] + [str(r['value'])] + a[k + 1:], _式內=_式內數([p]))
            if 個:
                p['_個數'] = True
        新.append(p)
    if 併入:
        新 = [dict(p, _併入=True) if p.get('概念') in ('擁有', '速率') and (p.get('概念'), *map(str, p.get('參數', [])[:2])) in 併入 and (_值(p['參數'][2] if len(p.get('參數', [])) > 2 else None) is not None) else p for p in 新]
    return (新, None)

def _引用格(x):
    出 = set()
    if isinstance(x, dict):
        if x.get('概念') in ('擁有', '速率') and len(x.get('參數', [])) >= 2:
            出.add((x['概念'], *map(str, x['參數'][:2])))
        for y in x.get('參數', []):
            出 |= _引用格(y)
    elif isinstance(x, list):
        for y in x:
            出 |= _引用格(y)
    return 出
式內數算寫了 = False

def _式內數(parsed):
    出 = set()

    def 走(z):
        if isinstance(z, dict):
            for y in z.get('參數', []):
                走(y)
        elif isinstance(z, list):
            for y in z:
                走(y)
        elif (v := _值(z)) is not None:
            出.add(v)
    for p in parsed:
        c, a = (p.get('概念'), p.get('參數', []))
        if c == '問題':
            continue
        for y in a:
            if isinstance(y, dict):
                走(y)
    return 出
期差開 = '--不要A2期差' not in sys.argv

def 期差(parsed):
    if not 期差開 or any((p.get('概念') in 事件 for p in parsed)):
        return None
    from 分層 import 帳 as B
    起字 = set(B.開始字) | {'起'}
    末字 = set(B.結束字) | {'末', '現在'}
    格 = collections.defaultdict(list)
    for i, p in enumerate(parsed):
        a = p.get('參數', [])
        if p.get('概念') == '擁有' and len(a) > 3 and all((isinstance(x, str) for x in a[:4])):
            格[a[0], a[1]].append(i)
    目 = next((p['參數'][0] for p in parsed if p.get('概念') == '問題'), None)
    if isinstance(目, dict) and 目.get('概念') == '擁有' and (len(目.get('參數', [])) > 1):
        目 = tuple(目['參數'][:2])
    候 = []
    for k, ii in 格.items():
        if len(ii) != 2 or k == 目:
            continue
        t = [str(parsed[i]['參數'][3]).strip().lower() for i in ii]
        v = [_值(parsed[i]['參數'][2]) for i in ii]
        if None in v:
            continue
        if t[0] in 起字 and t[1] in 末字:
            差 = v[0] - v[1]
        elif t[1] in 起字 and t[0] in 末字:
            差 = v[1] - v[0]
        else:
            continue
        if 差 > 0:
            候.append((k, ii, 差))
    if len(候) != 1:
        return None
    (主, 物), ii, 差 = 候[0]
    新 = [dict(p, _併入=True) if i in ii else p for i, p in enumerate(parsed)]
    字 = str(差)
    if getattr(差, '說', None) is not None:
        from 說式 import 數 as _N
        字 = _N.推字(字, 差.說)
    新.append({'概念': '擁有', '參數': [主, 物, 字, '-'], '句號': parsed[ii[1]].get('句號'), '原文': ''})
    return 新
子類合計開 = '--不要A2子類合計' not in sys.argv

def _詞幹(w):
    w = w.lower()
    for 尾 in ('ing', 'es', 's'):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            return w[:-len(尾)]
    return w

def 子類合計卡(parsed):
    if not 子類合計開:
        return None
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict) or asks[0]['參數'][0].get('概念') != '擁有':
        return None
    if any((p.get('概念') in 事件 for p in parsed)):
        return None
    qa = asks[0]['參數'][0].get('參數', [])
    u = str(qa[1]).strip().lower() if len(qa) > 1 else ''
    if u not in 基本時間單位:
        return None
    句 = str(asks[0].get('原文') or '')
    if not 合字.search(句):
        return None
    率們, 單們, 其他 = ([], [], [])
    for i, p in enumerate(parsed):
        c, a = (p.get('概念'), p.get('參數', []))
        if c in ('擁有', '速率', '單價') and p is not asks[0]:
            if c == '速率' and len(a) >= 4 and str(a[1]).lower().startswith(u + ' ') and str(a[3]).lower().startswith(u + ' '):
                率們.append(i)
            elif c == '擁有' and len(a) >= 3 and (str(a[1]).strip().lower() == u):
                單們.append(i)
            else:
                其他.append(i)
    if not 率們 or len(單們) != 1 or 其他:
        return None
    D = {str(parsed[i]['參數'][3]).strip().lower() for i in 率們}
    分子 = [str(parsed[i]['參數'][1]).strip().lower() for i in 率們]
    if len(D) != 1 or len(set(分子)) != len(分子):
        return None
    D = D.pop()
    句字 = {_詞幹(w) for w in re.findall('[A-Za-z]+', 句)}
    句字 |= {w[:-1] for w in 句字 if len(w) > 3 and w[-1] == w[-2]}

    def 幹(單位):
        w = 單位[len(u):].split()
        return _詞幹(w[0]) if w else ''
    if not all((幹(a) and 幹(a) in 句字 for a in 分子)):
        return None
    項單位 = list(分子) + ([D] if 幹(D) and 幹(D) in 句字 and (幹(D) not in {幹(a) for a in 分子}) else [])
    if not 2 <= len(項單位) <= 4:
        return None
    主 = qa[0]
    新 = [dict(p) for p in parsed]
    h = 新[單們[0]]
    h['參數'] = list(h['參數'])
    h['參數'][1] = D
    q = 新[parsed.index(asks[0])]
    q['參數'] = [{'概念': '加', '參數': [{'概念': '擁有', '參數': [主, x, '？', '—']} for x in 項單位]}] + list(q['參數'][1:])
    return 新

def 答(parsed):
    r = _答(parsed)
    if r.get('status') != 'ok' and (p2 := 期差(parsed)) is not None:
        r2 = _答(p2)
        if r2.get('status') == 'ok':
            return dict(r2, 期差=True)
    if r.get('status') != 'ok' and (p3 := 子類合計卡(parsed)) is not None:
        r3 = 逐項合計(p3, 速率式內=True)
        if r3.get('status') == 'ok':
            return dict(r3, 子類合計=True)
    if r.get('status') != 'ok' and '有量用不到' in str(r.get('reason')) and ((p4 := 推算引用併入卡(parsed)) is not None):
        r4 = _答(p4)
        if r4.get('status') == 'ok':
            return dict(r4, 推算引用併入=True)
    return r
推算引用併入 = '--不要A2推算引用併入' not in sys.argv
兩份都問開 = True

def 兩份都問(問主, 甲, 乙):
    if not 兩份都問開:
        return False
    字 = lambda s: set(re.findall('[a-z0-9]+', str(s).lower()))
    差1, 差2 = (字(甲) - 字(乙), 字(乙) - 字(甲))
    return bool(差1 and 差2 and (差1 | 差2 <= 字(問主)))

def 推算引用併入卡(parsed):
    if not 推算引用併入:
        return None
    問 = [p for p in parsed if p.get('概念') == '問題']
    問主 = str(問[0]['參數'][0].get('參數', ['-'])[0]) if len(問) == 1 and isinstance(問[0]['參數'][0], dict) else '-'
    引 = set()
    for p in parsed:
        a = p.get('參數', [])
        if p.get('概念') in ('擁有', '速率') and len(a) > 2 and isinstance(a[2], dict):
            引 |= {g for g in _引用格(a[2]) if g[2] == str(a[1]) and g[1] != str(a[0]) and (g[1] != 問主) and (not 兩份都問(問主, g[1], a[0]))}
    if not 引:
        return None
    新 = [dict(p, _併入=True) if p.get('概念') in ('擁有', '速率') and (p.get('概念'), *map(str, p.get('參數', [])[:2])) in 引 and (_值(p['參數'][2] if len(p.get('參數', [])) > 2 else None) is not None) else p for p in parsed]
    return 新 if any((p.get('_併入') for p in 新)) else None
門檻不當量開 = '--不要A1門檻不當量' not in sys.argv
單筆費開 = '--不要A2二一單筆費' not in sys.argv
費字 = {'fee', 'charge', 'surcharge', 'tax', 'shipping', 'delivery', 'deposit', 'installation', 'service', 'membership', 'registration'}

def 標單筆費(qs, 目標):
    if not 單筆費開 or 目標 != frozenset({('usd', 1)}):
        return qs
    from 分層 import 詞形 as W
    out = []
    for q in qs:
        d = dict(q['量綱'])
        物 = [u for u, e in d.items() if e == -1 and u != 'usd']
        if str(q.get('名', '')).startswith('單價') and d.get('usd') == 1 and (len(d) == 2) and (len(物) == 1) and str(物[0]).split() and (W.單數(str(物[0]).lower().split()[-1]) in 費字) and (not any((物[0] in dict(o['量綱']) for o in qs if o is not q))):
            q = dict(q, _單筆費=True, 量綱=frozenset({('usd', 1)}))
        out.append(q)
    return out
總額反解開 = '--不要A2二二總額反解' not in sys.argv
總額字 = re.compile('\\b(want|wants|need|needs|goal|target|pay|pays|paid|spend|spends|spent|total|budget|altogether|aim)\\b', re.I)

def _鏈們(qs, 目標, 最多=4):
    out = []
    for k in range(1, min(最多, len(qs)) + 1):
        for 選 in itertools.combinations(range(len(qs)), k):
            for 號 in itertools.product((1, -1), repeat=k):
                d, v = _乘([(qs[i], e) for i, e in zip(選, 號)])
                if d == 目標:
                    out.append((v, frozenset(選), [(qs[i]['名'], e) for i, e in zip(選, 號)]))
    return out

def 總額反解(qs, 目標):
    if not 總額反解開:
        return []
    qs = [q for q in qs if not q.get('含') and (not q.get('_單筆費'))]
    目 = dict(目標)
    結 = []
    for ti, T in enumerate(qs):
        D = dict(T['量綱'])
        if len(D) != 1 or set(D.values()) != {1} or D == 目 or str(T['名']).startswith('預設值') or (not ('usd' in D or 總額字.search(str(T['名'])))):
            continue
        需 = collections.Counter(D)
        需.subtract(collections.Counter(目))
        需 = frozenset(((u, k) for u, k in 需.items() if k))
        餘 = [q for i, q in enumerate(qs) if i != ti]
        if any((q['量綱'] == T['量綱'] for q in 餘)):
            continue
        段全 = [c for c in _鏈們(餘, T['量綱']) if len(c[1]) >= 2]
        if not 段全:
            continue
        for 值C, 選C, 式C in _鏈們(餘, 需, 3):
            全 = frozenset(range(len(餘))) - 選C
            if not 全:
                continue
            段們 = [c for c in 段全 if not c[1] & 選C]

            def 走(剩, 和, 式):
                if not 剩:
                    s = 和[0]
                    for v in 和[1:]:
                        s = s + v
                    x = (T['值'] - s) / 值C
                    if x > 0:
                        結.append((x, [[(T['名'], 1)]] + 式 + [式C]))
                    return
                頭 = min(剩)
                for v, ids, f in 段們:
                    if 頭 in ids and ids <= 剩:
                        走(剩 - ids, 和 + [v], 式 + [f])
            走(全, [], [])
    return 結
限量加項開 = '--不要A3三十限量加項' not in sys.argv
_限量字 = re.compile('\\b(up to|at most|no more than|maximum|max|capacity|can (?:hold|support|carry|fit|accommodate|take)|limit|calls? for|needs?|requires?|required)\\b', re.I)

def 限量加項(分, qs_, parsed):
    名表 = collections.defaultdict(list)
    for q in qs_:
        名表[q['名']].append(q)

    def 限(名):
        for q in 名表.get(名, []):
            for x in q.get('含', [q]):
                i = x.get('i')
                句 = str(parsed[i].get('原文') or '') if isinstance(i, int) and 0 <= i < len(parsed) else ''
                if _限量字.search(句):
                    return 句
        return None
    for _, 式 in 分:
        段限 = [next((s for s in (限(名) for 名, _ in 段) if s), None) for 段 in 式]
        if any(段限) and (not all(段限)):
            s = next((s for s in 段限 if s))
            return f'限量加項：上限／需求句的量（{s[:40]}）跟實有量的鏈相加［讀錯：界線不是存量］'
    return None

def _是門檻行(p):
    a = p.get('參數') or []
    return bool(a) and isinstance(a[0], str) and (a[0].strip().lower().startswith('threshold ') or p.get('概念') in ('threshold', '門檻'))
枚舉份開 = '--不要A1二一枚舉份' not in sys.argv
_集體字 = re.compile('\\b(and|all|both|total|together|every|each|everyone|everybody|they|them|group|team|family)\\b')

def _枚舉份核對(式, qs, parsed):
    名們 = {n for 鏈 in 式 for n, _ in 鏈}
    餘 = [q for q in qs if q['名'] not in 名們]
    if len(餘) != 1 or len(餘[0]['量綱']) != 1:
        return None
    (X, _), = 餘[0]['量綱']
    X = (str(X).lower().split() or [''])[-1]
    X = X[:-1] if X.endswith('s') and len(X) > 3 else X
    表 = {q['名']: q for q in qs}

    def 核(q):
        i = q.get('i')
        if not isinstance(i, int) or i >= len(parsed):
            return ''
        return str(parsed[i].get('參數', [''])[0]).split('｜')[0].strip().lower()
    各份 = []
    for 鏈 in 式:
        各份.append(frozenset((c for n, _ in 鏈 if n in 表 and (c := 核(表[n])) and (c not in ('-', '—')))))
    複 = re.compile('\\b' + re.escape(X) + '(?:s|es)\\b')
    for 主們 in 各份:
        for c in 主們:
            if _集體字.search(c) or 複.search(c):
                return f"枚舉合計：「{餘[0]['名'][:30]}」當 N 份，但有一份的主人「{c}」是集合／合計，不是其中一份"
    if all(各份) and len(set(各份)) < len(各份):
        return '枚舉合計：N 份的主人完全相同（同一個東西裡的幾種量，不是 N 個各自一份；個數是倍數不是份數）'
    字 = re.compile('\\b' + re.escape(X) + '(?:s|es)?\\b')
    if not any((字.search(c) for 主們 in 各份 for c in 主們)):
        return '枚舉合計：個數的單位沒出現在任何一份的主人名字裡（接不上）'
    return None
問句取整開 = '--不要F2二二問句取整' not in sys.argv
_說四捨五入 = re.compile('\\bround(?:ed|ing)?\\b|to the nearest', re.I)
_取整方向字 = re.compile('\\b(up|down|next|whole|full|at least|at most|least|ceil\\w*|floor\\w*|complete|entire)\\b', re.I)

def _問句說四捨五入(parsed):
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1:
        return False
    t = str(asks[0].get('原文') or '')
    return bool(_說四捨五入.search(t)) and (not _取整方向字.search(t))

def _答(parsed):
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict):
        return {'status': '拒', 'reason': '量綱鏈：問題不是剛好一個'}
    if (e := [p.get('概念') for p in parsed if p.get('概念') in 事件]):
        return {'status': '拒', 'reason': f'量綱鏈：有事件（{e[0]}），帳本交給程式腦'}
    if 門檻不當量開 and any((_是門檻行(p) for p in parsed)):
        return {'status': '拒', 'reason': '量綱鏈：卡上有門檻行（threshold），門檻是分段界線不是量，交加班／分段積木'}
    式內 = _式內數(parsed) if 式內數算寫了 else set()
    if 字面式自算:
        式內 = set(式內) | _式內數([p for p in parsed if p.get('概念') == '速率' and any((isinstance(q, dict) and _字面式(q) is not None for q in p.get('參數', [])))])
    parsed, why = 解推算(parsed)
    if why:
        return {'status': '拒', 'reason': '量綱鏈：' + why}
    式內 = set(式內) | {_值(p['參數'][2]) for p in parsed if p.get('_併入')}
    asks = [p for p in parsed if p.get('概念') == '問題']
    句 = str(asks[0].get('原文') or '')
    if (w := 所求句減字(句)):
        return {'status': '拒', 'reason': f'量綱鏈：所求句有「{w}」，不是純乘除鏈'}
    品名 = S.品名們(parsed)
    目d, _ = _綱(asks[0]['參數'][0], 品名)
    if not 目d:
        return {'status': '拒', 'reason': '量綱鏈：所求沒有單位'}
    目標 = frozenset(目d.items())
    qs = 拆分段率(量們(parsed, 品名) + 常識量們(parsed))
    if qs is None:
        return {'status': '拒', 'reason': '量綱鏈：分段速率的段長是 0'}
    qs = 併別名(qs)
    if len(qs) > 12:
        return {'status': '拒', 'reason': '量綱鏈：事實太多'}
    可合 = bool(合字.search(句))
    qs = 標單筆費(qs, 目標)
    全 = frozenset((id(q) for q in qs))
    用枚舉 = [False]
    用總額 = [False]

    def 解(qs_):
        if (費 := [q for q in qs_ if q.get('_單筆費')]):
            餘 = [q for q in qs_ if not q.get('_單筆費')]
            r = 解(餘) if 餘 else '只有單筆費用'
            if isinstance(r, str):
                return r
            if sum((len(x) for x in r[1])) < 2:
                return '單筆費用以外只用到一個已知量'
            return (r[0] + sum((q['值'] for q in 費)), r[1] + [[(q['名'], 1)] for q in 費])

        def 總額(原因):
            r = 總額反解(qs_, 目標)
            if not r:
                return 原因
            if len({v for v, _ in r}) != 1:
                return f'歧義（總額反解 {len({v for v, _ in r})} 個值）'
            用總額[0] = True
            return min(r, key=lambda x: sum(map(len, x[1])))
        結 = 候選(qs_, 目標, 可合=可合)
        if not 結:
            return 總額('單位鏈不出所求')
        全_ = frozenset((id(q) for q in qs_))
        滿 = [r for r in 結 if r[3] == 全_]
        if 滿:
            值們 = {r[1] for r in 滿}
            if len(值們) != 1:
                return f'歧義（{len(值們)} 個值）'
            r = min(滿, key=lambda r: len(r[2]))
            return (r[1], [r[2]])
        if len(qs_) < 2:
            return '只用到一個已知量（所求不會是題目給的數）'
        分 = 分段相加(結, 全_)
        if not 分 and 枚舉合計開:
            分 = 枚舉合計(qs_, 目標, parsed)
            if 分:
                用枚舉[0] = True
        if not 分 and 提公因數開:
            分 = 提公因數(qs_, 目標)
        if not 分:
            return 總額(f'有量用不到（最多一條鏈用 {max((len(r[3]) for r in 結))}／{len(全_)} 個）')
        if 限量加項開 and (why := 限量加項(分, qs_, parsed)):
            return why
        if len({v for v, _ in 分}) != 1:
            return f'歧義（分段相加 {len({v for v, _ in 分})} 個值）'
        v, 式 = min(分, key=lambda x: len(x[1]))
        return (v, [list(x) for x in 式])
    r1 = 解(qs)
    if isinstance(r1, str):
        return {'status': '拒', 'reason': '量綱鏈：' + r1}
    v, 式 = r1
    if sum((len(x) for x in 式)) == 1:
        return {'status': '拒', 'reason': '量綱鏈：只用到一個已知量（所求不會是題目給的數）'}
    if 枚舉份開 and 用枚舉[0] and (why := _枚舉份核對(式, qs, parsed)):
        return {'status': '拒', 'reason': '量綱鏈：' + why}
    總額答 = 用總額[0]
    r2 = 解([dict(q, 值=F(質[i % len(質)])) for i, q in enumerate(qs)])
    if 總額答:
        pass
    elif isinstance(r2, str) or sorted(map(sorted, r2[1])) != sorted(map(sorted, 式)):
        return {'status': '拒', 'reason': '量綱鏈：換數字後選法變了（湊巧）'}
    if 推算式內算寫了 and 用枚舉[0]:
        式內 = set(式內) | {x for p in parsed for x in p.get('_式內', ())}
    if (漏 := 分數抵(parsed, 原文數(parsed) - {x['值'] for x in qs} - 式內 - 名內數(parsed), {x['值'] for x in qs} | ({_值(p['參數'][2]) for p in parsed if p.get('_併入')} if 推算引用併入 else set()))):
        return {'status': '拒', 'reason': f'量綱鏈：原文有數沒寫成事實（{sorted(漏)[:3]}）'}
    if (why := 沒用到有數事實(parsed, ('預設值',) if 常識數當量 else ())):
        return {'status': '拒', 'reason': '量綱鏈：' + why}
    if 問句取整開 and v > 0 and (v.denominator != 1) and _問句說四捨五入(parsed):
        v = F((v.numerator * 2 + v.denominator) // (2 * v.denominator))
    if v < 0 or v.denominator != 1:
        return {'status': '拒', 'reason': '量綱鏈：非整數或負'}
    from 說式 import 數 as _說
    return _說.交(dict({'status': 'ok', 'value': str(v), '式': 式, '用了': len(qs)}, **{'總額反解': True} if 總額答 else {}), None, v, 格式=lambda z: str(F(z)))
逐項合計開 = True

def 逐項合計(parsed, 速率式內=False):
    if not 逐項合計開:
        return {'status': '拒', 'reason': '逐項合計：關'}
    asks = [p for p in parsed if p.get('概念') == '問題']
    if len(asks) != 1 or not isinstance(asks[0]['參數'][0], dict) or asks[0]['參數'][0].get('概念') != '加':
        return {'status': '拒', 'reason': '逐項合計：所求不是 加'}
    if (e := [p.get('概念') for p in parsed if p.get('概念') in 事件]):
        return {'status': '拒', 'reason': f'逐項合計：有事件（{e[0]}）'}
    項們 = asks[0]['參數'][0].get('參數', [])
    if not 2 <= len(項們) <= 4 or not all((isinstance(t, dict) and t.get('概念') in ('擁有', '速率') for t in 項們)):
        return {'status': '拒', 'reason': '逐項合計：每項要是 擁有／速率'}
    式內 = _式內數(parsed) if 式內數算寫了 else set()
    if 速率式內 and 字面式自算:
        式內 = set(式內) | _式內數([p for p in parsed if p.get('概念') == '速率' and any((isinstance(q, dict) and _字面式(q) is not None for q in p.get('參數', [])))])
    parsed, why = 解推算(parsed)
    if why:
        return {'status': '拒', 'reason': '逐項合計：' + why}
    式內 = set(式內) | {_值(p['參數'][2]) for p in parsed if p.get('_併入')}
    句 = str(asks[0].get('原文') or '')
    if (w := 所求句減字(句)):
        return {'status': '拒', 'reason': f'逐項合計：所求句有「{w}」'}
    品名 = S.品名們(parsed)
    目們 = []
    for t in 項們:
        d, _ = _綱(t, 品名)
        if not d:
            return {'status': '拒', 'reason': '逐項合計：有一項沒有單位'}
        目們.append(frozenset(d.items()))
    if len(set(目們)) != len(目們):
        return {'status': '拒', 'reason': '逐項合計：兩項單位一樣'}
    qs = 量們(parsed, 品名) + 常識量們(parsed)
    if len(qs) > 12:
        return {'status': '拒', 'reason': '逐項合計：事實太多'}

    def 解(qs_):
        全_ = frozenset((id(q) for q in qs_))
        各 = [候選(qs_, 目, 可合=False) for 目 in 目們]
        if not all(各):
            return '有一項單位鏈不出'
        if sum((len(x) for x in 各)) > 200:
            return '候選太多'
        行 = {}
        for 組 in itertools.product(*各):
            if frozenset().union(*(r[3] for r in 組)) != 全_:
                continue
            行[tuple((tuple(r[2]) for r in 組))] = sum((r[1] for r in 組))
        if not 行:
            return '合起來用不完全部量'
        if len(set(行.values())) != 1:
            return f'歧義（{len(set(行.values()))} 個值）'
        式 = min(行, key=lambda k: sum(map(len, k)))
        return (行[式], 式)
    r1 = 解(qs)
    if isinstance(r1, str):
        return {'status': '拒', 'reason': '逐項合計：' + r1}
    v, 式 = r1
    r2 = 解([dict(q, 值=F(質[i % len(質)])) for i, q in enumerate(qs)])
    if isinstance(r2, str) or r2[1] != 式:
        return {'status': '拒', 'reason': '逐項合計：換數字後選法變了（湊巧）'}
    if (漏 := (原文數(parsed) - {x['值'] for x in qs} - 式內)):
        return {'status': '拒', 'reason': f'逐項合計：原文有數沒寫成事實（{sorted(漏)[:3]}）'}
    if (why := 沒用到有數事實(parsed, ('預設值',) if 常識數當量 else ())):
        return {'status': '拒', 'reason': '逐項合計：' + why}
    if v < 0 or v.denominator != 1:
        return {'status': '拒', 'reason': '逐項合計：非整數或負'}
    from 說式 import 數 as _說
    return _說.交({'status': 'ok', 'value': str(v), '式': [list(x) for x in 式], '用了': len(qs)}, None, v, 格式=lambda z: str(F(z)))
