# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys

def 題型只通報():
    return os.environ.get('題型守門只通報', '1') != '0'
省略表 = {'四八事件階段': ('①', '事件是否已發生（plans to／否定／條件 有寫）', None), '四八事件階段窄': ('①', '事件是否已發生（plans to／否定／條件 有寫）', None), '四八倍數詞未用': ('①', '倍數／分數詞', None), '四八所求即給': ('①', '所求指涉對象', None), '四八干擾每個': ('①', '指涉對象（Each one 指前句的物）', None), '四八含自己': ('①', '人數含自己（herself 有寫）', None), '四八專名所求': ('①', '所求範圍（限定的那一部分）', None), '四八總問無加': ('①', '所求範圍（總或部分）', None), '四八其餘總非總': ('①', '基準量（總或部分）', None), '四八加總含失': ('①', '動詞方向（失／給動詞有寫）', None), '四八借出所有': ('①', '所有權或持有（lend 有寫）', None), '四九倍比有算子': ('①', '倍比／百分比', None), '四九單位一致': ('①', '單位換算（兩種單位都有寫）', None), '四九所求限定在帳': ('①', '所求範圍（限定的那一部分）', None), '四九所求非已知': ('①', '所求指涉對象', None), '四九干擾須無關': ('①', '指涉對象（干擾數其實有關）', None), '四九生字動詞': ('③', '動詞方向（生字，得或失都可能）', None), '四九比較問要差': ('①', '所求範圍（差或合計）', None), '四九所求是物': ('①', '所求範圍（物名讀不出）', None), '四九總非部分': ('①', '基準量（總或部分）', None), '四九數字詞有出處': ('①', '英文數字詞', None), '四九比較句有差': ('①', '比較基準量', None), '四九列舉異物': ('③', '加總範圍（異物算不算）', None), 'A1七五收方': ('②', '收方起始量', '預設 0')}
類名 = {'①': '讀題疑點', '②': '規範省略', '③': '多讀法'}

def 通報化暫關():
    if os.environ.get('四八通報化全開', '1') == '1':
        return set()
    return {'倍數詞未用', '含自己'}

def 倍數詞未用擋():
    if '--不要倍數詞未用擋' in sys.argv:
        return False
    try:
        import 引擎請求開關 as _請
        v = _請.取('倍數詞未用擋', None)
    except Exception:
        v = None
    return str(v if v is not None else os.environ.get('倍數詞未用擋', '1')) != '0'

def 省略類(守名):
    return 省略表.get(守名, ('①', '未分類', None))[0]

def 題型通報(r, 守名, 因):
    類, 種, 預 = 省略表.get(守名, ('①', '未分類', None))
    尾 = f'→{預}' if 類 == '②' and 預 else ''
    return dict(r, 通報=[*(r.get('通報') or ()), f"【通報：題型守門·{守名}】{類}{類名[類]}｜省略：{種}{尾}｜{因}（照答 {r.get('value')}）"])

def _開(名=''):
    if os.environ.get('英文讀解_四八無') == '1':
        return False
    return not 名 or f'--不要讀解_四八{名}' not in sys.argv
_數RE = re.compile('\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty|hundred|dozen|half)\\b', re.I)
_沒發生RE = re.compile("\\bno\\s+[a-z]+\\s+(?:has|have)\\s+(?:yet\\s+)?(?:taken place|happened|occurred)\\b|\\b(?:it is|it's)\\s+(?:not known|unknown|unclear)\\s+whether\\b", re.I)
_現持RE = re.compile('\\bhow (?:many|much)\\b[^?]*\\b(?:does|do)\\s+[A-Za-z][a-z]*(?:\\s+and\\s+[A-Za-z][a-z]*)?\\s+(?:have|own|hold|still have)\\b[^?]*\\?', re.I)
_階段窄RE = re.compile('\\b(?:plans?|planned|planning|promises?|promised|intends?|intended|(?:is|are|was|were) going)\\s+to\\s+(?:give|send|hand|pay|lend|transfer|donate|sell|share|trade|offer|spend|buy)\\b', re.I)

def _事件階段窄(q, r=None):
    if isinstance(r, dict) and re.search('不進帳本|還沒履行', ' '.join(map(str, r.get('過程', [])))):
        return None
    s = _句(q)
    if len(s) < 2 or not s[-1].endswith('?') or (not _現持RE.search(s[-1])):
        return None
    for x in s[:-1]:
        if _階段窄RE.search(x) and _數RE.search(x) or _沒發生RE.search(x):
            return f'事件階段：「{x[:60]}」是還沒發生（或明說沒發生）的轉移，不能進帳'
    return None

def _句(q):
    return [s.strip() for s in _句成.切句(q.strip()) if s.strip()]
from fractions import Fraction as _F
import 數詞 as _數詞表
_倍詞 = (('\\b(?:half|halved|halving)\\b', '分', 2), ('\\b(?:twice|double[sd]?|doubling)\\b(?![- ]decker)(?! the (?:work|effort|shifts?|duty|trouble)\\b)', '倍', 2), ('\\b(?:triple[sd]?|tripling|thrice)\\b', '倍', 3), ('\\b(?:quadruple[sd]?|quadrupling)\\b', '倍', 4), ('\\b(?:a|one)[ -]third\\b|\\bthirds\\b', '分', 3), ('\\b(?:a|one)[ -]fourth\\b|\\bfourths\\b|\\b(?:a|one) quarter of\\b', '分', 4), ('\\b(?:a|one)[ -]fifth\\b|\\bfifths\\b', '分', 5), ('\\bbuy one,? get one\\b', '分', 2))
_幣 = (('\\bnickels?\\b', 5), ('\\bdimes?\\b', 10), ('\\bquarters\\b', 25))
_數詞 = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100, 'dozen': 12}
_過數RE = re.compile('(?<![\\w.])\\d+(?:\\.\\d+)?(?:\\s*/\\s*\\d+)?(?![\\d])')
_照抄行 = re.compile('^（|說法|改寫|輸入標準化')

def _數們(s):
    out = set()
    for m in _過數RE.finditer(s.replace(',', '')):
        t = re.sub('\\s+', '', m.group(0))
        try:
            out.add(_F(t))
        except (ValueError, ZeroDivisionError):
            pass
    return out

def _過程(r):
    return [str(x) for x in r.get('過程', []) if not _照抄行.search(str(x))]

def _題數(q):
    s = _數們(re.sub('\\$', ' ', q))
    for w in re.findall('[a-z]+', q.lower()):
        if w in _數詞:
            s.add(_F(_數詞[w]))
    return s

def _用到(種, f, 題, 過):
    基 = 題 | 過 if 種 == '倍' else 題
    for b in 基:
        if not b and '--不要讀解_五二零底' not in sys.argv:
            continue
        if 種 == '倍':
            候 = {f * b, b / f} | {f * b + c for c in 題} | {f * b - c for c in 題}
        else:
            候 = {b * k / f for k in range(1, f)}
            候 |= {x + c for x in 候 for c in 題} | {x - c for x in 候 for c in 題}
        if 候 & 過 - {b}:
            return True
    return any((_F(k, f) in 過 for k in range(1, f))) if 種 == '分' else False

def _倍數詞未用(q, r):
    行 = _過程(r)
    過 = set().union(*(_數們(x) for x in 行)) if 行 else set()
    if not 過:
        return None
    題 = _題數(q)
    文 = ' '.join(行).lower()
    全文 = ' '.join((str(x) for x in r.get('過程', []))).lower()
    for pat, 種, f in _倍詞:
        m = re.search(pat, q, re.I)
        算子 = re.search(f'(?:[*×÷/]\\s*{f}(?![\\d.])|(?<![\\d./]){f}\\s*[*×])', 文)
        if m and re.search(f'{re.escape(m.group(0).lower())}\\s*[×*]|[×*]\\s*{re.escape(m.group(0).lower())}', 全文):
            continue
        if m and 種 == '分' and any((b / f in 過 for b in 過 - 題 if b)):
            continue
        if m and re.search(f'(?<![\\d.]){f}\\s*[a-z]\\b', 文):
            continue
        if m and 種 == '分' and any(((a - c) / f in 過 - {a, c} - 題 for a in 題 | 過 for c in 過 if a > c)):
            continue
        if m and 種 == '分' and re.search('[×*]', 文) and any((re.search('(?<![\\d.])\\d+\\s*/\\s*\\d+(?![\\d.])|\\b(?:thirds?|fourths?|fifths?|sixths?|eighths?|tenths?|halves|quarters?|half)\\b', 句.replace(m.group(0), ' ', 1), re.I) for 句 in _句(q) if m.group(0) in 句)):
            continue
        if m and m.group(0).lower() not in 文 and (not 算子) and (not _用到(種, f, 題, 過)):
            return f"倍數詞未用：題中「{m.group(0)}」，過程找不到用過 {('×' if 種 == '倍' else '1/')}{f} 的算式"
    if re.search('\\bcents?\\b|¢', q, re.I):
        for pat, v in _幣:
            m = re.search(pat, q, re.I)
            if m and _F(v) not in 過:
                return f'倍數詞未用：硬幣「{m.group(0)}」＝{v}¢，過程沒有 {v}'
    if re.search('\\bmonthly\\b|\\bper month\\b|\\beach month\\b', q, re.I) and re.search('\\byear\\b', _句(q)[-1], re.I) and (_F(12) not in 過):
        return '倍數詞未用：每月的量問一年，過程沒有 12'
    return None

def _所求即給(q, r):
    行 = _過程(r)
    求 = next((m.group(1).strip() for x in 行 for m in [re.match('所求：([a-z][a-z ]*)$', x)] if m), None)
    if not 求:
        return None
    for x in 行:
        if x.startswith('等式：'):
            for e in re.split('[；;]', x[3:]):
                if re.fullmatch(f'\\s*{re.escape(求)}\\s*=\\s*\\d+(?:\\.\\d+)?\\s*', e):
                    return f'所求即給：所求 {求} 就是題目給的 {e.strip()}，沒有要算的'
    return None

def _含自己(q, r):
    if not re.search('\\b(?:herself|himself|themselves|yourself|myself)\\s+and\\s+(?:her|his|their|your|my)\\b[^.?!]*\\bfriends?\\b|\\bincluding\\s+(?:herself|himself|yourself|myself)\\b', q, re.I):
        return None
    過 = set().union(*(_數們(x) for x in _過程(r))) if _過程(r) else set()
    n們 = [_F(m.group(1)) for m in re.finditer('(\\d+)\\s+(?:[a-z]+\\s+)?friends\\b', q, re.I)]
    n們 += [_F(_數詞[m.group(1).lower()]) for m in re.finditer('\\b(one|two|three|four|five|six|seven|eight|nine|ten)\\s+(?:[a-z]+\\s+)?friends\\b', q, re.I)]
    if n們 and (not any((n + 1 in 過 for n in n們))):
        return f'含自己：題目說連自己一起，人數要 {n們[0] + 1}，過程沒有'
    文 = ' '.join(_過程(r))
    for n in n們:
        if re.search(f'[÷/]\\s*{n.numerator}(?![\\d.])', 文):
            return f'含自己：題目說連自己一起，人數要 {n + 1}，過程卻除以 {n}'
    return None
來源 = {}
_守們 = (('倍數詞未用', _倍數詞未用), ('所求即給', _所求即給), ('含自己', _含自己), ('事件階段窄', _事件階段窄))

def 出處開():
    return _開('出處') and os.environ.get('數字出處守門') != '0'
_明說無貢獻 = re.compile('帳不變|不收錢|免費|0 元|不是給出|不入帳|只\\s*\\d|【未用')

def 出處放行(q, r原, r擋):
    if '--不要讀解_五十出處放行' in sys.argv or not isinstance(r擋, dict) or r擋.get('status') == 'ok' or (not isinstance(r原, dict)) or (r原.get('status') != 'ok'):
        return r擋
    m = re.match('數字出處：數 (.+?) 沒讀成任何角色', str(r擋.get('拒因', '')))
    if not m or '錢的增減' in str(r擋.get('拒因', '')):
        return r擋
    行 = [str(x) for x in r原.get('過程', []) if not str(x).startswith('答：')]
    for 字 in m.group(1).split('、'):
        v = re.sub('[^\\d.]', '', 字)
        if not v:
            return r擋
        if any((re.search(f'(?<![\\d.]){re.escape(v)}(?![\\d.])', x) and _明說無貢獻.search(x) for x in 行)):
            continue
        if _問句選段(q, v, 行):
            continue
        if any((re.search(f'(?<![\\d.]){re.escape(v)}(?![\\d.])', 段) and re.search("\\b(?:without|not|never|didn't|did not|wasn't|weren't)\\b", 段, re.I) for 段 in re.split(',\\s*|\\s+(?:yet|but|and)\\s+', ' '.join(_句(q)[:-1])))):
            continue
        if '--不要讀解_五一組率干擾' not in sys.argv and _組率干擾(q, v):
            continue
        if '--不要讀解_五二收窄' not in sys.argv and _五二出處(q, v, 行):
            continue
        return r擋
    return dict(r原, 通報=r擋.get('通報', r原.get('通報')))
_組名 = '(?:packages?|packs?|boxes|box|groups?|rows?|bags?|sets?|piles?|stacks?|bundles?|crates?|cartons?|cases?|teams?)'

def _組率干擾(q, v):
    s = _句(q)
    問 = s[-1].lower()
    e = re.escape(v)
    for t in s[:-1]:
        for m in (re.search(f'\\b({_組名}) of {e}\\b', t, re.I), re.search(f'\\binto {e} ({_組名})\\b', t, re.I), re.search(f'\\b({_組名}) with {e} [a-z]+ in each\\b', t, re.I)):
            if m:
                組 = re.sub('(?:es|s)$', '', m.group(1).lower())
                if not re.search(f'\\b{re.escape(組)}', 問):
                    return True
    return False

def _實(t):
    return {w[:5] for w in re.findall('[a-z]+', t.lower()) if len(w) > 3}

def _五二出處(q, v, 行):
    s = _句(q)
    問 = s[-1]
    問l = 問.lower()
    e = f'(?<![\\d.]){re.escape(v)}(?![\\d.])'
    過 = set().union(*(_數們(x) for x in 行)) if 行 else set()
    句v = [t for t in s[:-1] if re.search(e, t)]
    if len(句v) != 1:
        return False
    t = 句v[0]
    for u in s[:-1]:
        段們 = [x for x in re.split(',?\\s+and\\s+|;\\s*', u) if x.strip()]
        有v = [x for x in 段們 if re.search(e, x)]
        if len(段們) < 2 or len(有v) != 1:
            continue
        for 別 in 段們:
            if 別 is 有v[0] or not _數們(別) or (not _數們(別) <= 過):
                continue
            獨v, 獨別 = (_實(有v[0]) - _實(別), _實(別) - _實(有v[0]))
            if 獨別 & _實(問) and (not 獨v & _實(問)):
                return True
    m = re.search('\\ba total of ' + e + ' ([a-z\\-]+)', t)
    if m and re.search('\\b(?:during|in|on|for|at) the [a-z]+', 問l):
        物 = m.group(1)[:5]
        if any((re.search(f'(?<![\\d.])\\d[\\d,.]* {re.escape(物)}', u) and _數們(u) & 過 for u in s[:-1] if u is not t)) or re.search(f'(?<![\\d.])(?!{re.escape(v)})\\d[\\d,.]* {re.escape(物)}', t.replace(m.group(0), '')):
            return True
    m = re.search(e + ' ([a-z\\-]+) (?:during|in|on|at) the ([A-Za-z]+)', t)
    if m and m.group(2).lower() not in 問l and re.search('\\ba total of (\\d[\\d,.]*) ' + re.escape(m.group(1)[:5]), q):
        tot = re.search('\\ba total of (\\d[\\d,.]*) ', q).group(1)
        if _F(tot.replace(',', '')) in 過:
            return True
    m = re.search('\\b([A-Z][a-z]+) had ' + '\\$?\\s?' + e + ' ([a-z]+)', t)
    if m and re.search('\\bnow\\b', 問l):
        for u in s[:-1]:
            mm = re.search(f'\\b{m.group(1)}\\b[^.]*\\bnow has \\$?\\s?(\\d[\\d,.]*) {re.escape(m.group(2)[:4])}', u)
            if mm and _F(mm.group(1).replace(',', '')) in 過:
                return True
    if re.search('\\b(?:first|remaining|last|next|other|following)\\s+' + e + '\\s+(?:days?|weeks?|months?|years?|hours?)\\b', t, re.I) and (not re.search('\\b(?:per|each|every|average|a day|a week|daily)\\b', 問l)):
        return True
    m = re.search(e + '\\s+([a-z]+)', t)
    別文 = ' '.join((u for u in s if u is not t)).lower()
    if m and m.group(1) not in {'more', 'less', 'fewer', 'times', 'of', 'each', 'per', 'dollars', 'dollar', 'cents', 'feet', 'foot', 'inches', 'meters', 'miles', 'pounds', 'hours', 'minutes', 'days', 'years'} and (m.group(1)[:5] not in 別文) and (not re.search('\\b(?:each|every|per)\\b', t, re.I)):
        return True
    主 = re.match('(?:If )?([A-Z][a-z]+) ', t)
    if 主 and 主.group(1).lower() not in 別文 and (主.group(1) not in ('There', 'The', 'If', 'A', 'An', 'In', 'On', 'During', 'After', 'Each')) and re.search('\\b(?:shorter|taller|older|younger|more|less|fewer|heavier|lighter)\\b', t):
        return True
    if re.search('\\bhow much\\b|\\bmoney\\b', 問l) and re.search('\\$\\s?\\d', t) and re.search(e + ' [a-z ]{1,20}?(?:for \\$|each (?:one |book |item )?costing the same|costing (?:him|her|them) the same)', t):
        return True
    if re.search('\\bhow much\\b|\\bmoney\\b', 問l) and re.search('\\bfor a total of \\$', t) and re.search('\\beach one costing the same\\b', t):
        return True
    return False

def _問句選段(q, v, 行):
    s = _句(q)
    問 = _實(s[-1])
    過 = set().union(*(_數們(x) for x in 行)) if 行 else set()
    for t in s[:-1]:
        段們 = [re.sub('^\\D*', '', x) for x in re.split(',?\\s+and\\s+|;\\s*', t)]
        if len(段們) < 2:
            continue
        有v = [x for x in 段們 if re.search(f'(?<![\\d.]){re.escape(v)}(?![\\d.])', x)]
        if len(有v) != 1:
            continue
        for 別 in 段們:
            if 別 is 有v[0]:
                continue
            別數 = _數們(別)
            if 別數 and 別數 <= 過 and (len(問 & _實(別)) >= 2) and (len(問 & _實(別)) > len(問 & _實(有v[0]))):
                return True
    return False

def 守(q, r):
    if not isinstance(r, dict) or r.get('status') != 'ok' or (not _開()):
        return r
    for 名, f in _守們:
        if not _開(名):
            continue
        try:
            因 = f(q, r)
        except Exception:
            因 = None
        if 因:
            if 題型只通報() and 省略類(f'四八{名}') != '③' and (名 not in 通報化暫關()) and (not (名 == '倍數詞未用' and 倍數詞未用擋())):
                return 題型通報(r, f'四八{名}', 因)
            因 = f'讀英文四八守門·{因}'
            return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（原答 {r.get('value')}）"], '通報': [*(r.get('通報') or ()), f"【通報：四八守門】{因}（原答 {r.get('value')}）"], '通報答': r.get('value'), '_四八原': r}
    return r
