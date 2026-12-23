# -*- coding: utf-8 -*-
import json
import os
import re
from fractions import Fraction
_檔 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表_分', '設備槽位.jsonl')
_表 = None

def _載() -> dict:
    global _表
    if _表 is None:
        _表 = {}
        with open(_檔, encoding='utf-8') as f:
            for l in f:
                if l.strip():
                    d = json.loads(l)
                    _表[d['表']] = d
    return _表

def _選(k, 場=None) -> str:
    out = []
    for w in sorted(_載()[k]['詞'], key=len, reverse=True):
        if '{場}' in w:
            if 場:
                out.append(re.escape(w.replace('{場}', 'QQ場QQ')).replace('QQ場QQ', '(?:[a-z]+ )?' + re.escape(場)))
        else:
            out.append(re.escape(w))
    return '|'.join(out) or '(?!)'

def _幹(w: str) -> str:
    w = w.lower()
    if w.endswith('ies'):
        return w[:-3] + 'y'
    if re.search('(?:ses|xes|ches|shes)$', w):
        return w[:-2]
    return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w
_場式 = '(?:the|a|an|this|that) (?:[a-z]+ )?(?P<場>[a-z]+)'

def _讀問(問: str):
    空 = _選('空位詞')
    q = re.sub('\\s+(?:now|today|right now)(?=\\?$)', '', 問)
    尾場 = f"(?: (?:in|on|at) {_場式.replace('(?P<場>', '(?P<問場>')})?"
    設修 = f"(?:(?:{_選('設備修飾')}) )?"
    m = re.fullmatch(f'How many (?:{空}) {設修}(?P<d>[a-z]+)(?: (?:are|were)(?: there| left| still there)?)?{尾場}\\?', q) or re.fullmatch(f'How many {設修}(?P<d>[a-z]+) (?:are|were|remain) (?:still )?(?:{空}){尾場}\\?', q) or re.fullmatch(f'How many (?:{空}) {設修}(?P<d>[a-z]+) (?:are|were) (?:still )?(?:left|there){尾場}\\?', q)
    if m:
        return ('空', _幹(m['d']), m['問場'])
    m = re.fullmatch(f"How many more (?P<u>[a-z]+) can (?:{_選('容問動')})(?: (?:in|on|at) (?:the|those|these) (?:[a-z]+ )?(?P<問場>[a-z]+))?\\?", q)
    if m:
        return ('容', _幹(m['u']), m['問場'])
    m = re.fullmatch(f"How many (?P<u>[a-z]+) (?:are|were) (?:there )?(?:on|in|aboard) {_場式.replace('(?P<場>', '(?P<問場>')}\\?", q)
    if m:
        return ('上', _幹(m['u']), m['問場'])
    m = re.fullmatch(f"How many (?P<u>[a-z]+) (?:are|were) (?:still )?standing(?: (?:on|in) {_場式.replace('(?P<場>', '(?P<問場>')})?\\?", q)
    if m:
        return ('站', _幹(m['u']), m['問場'])
    m = re.fullmatch(f"How many more (?P<d>[a-z]+) (?:are|will be|would be) (?:{_選('缺問')})(?: to (?:seat|fit|hold|serve) (?:all )?(?:the |of the )?(?:[a-z]+))?\\?", q)
    if m:
        return ('缺', _幹(m['d']), None)
    return None

def 讀(讀者, 句們) -> str | None:
    if len(句們) >= 2 and 句們[-1].endswith('?') and (問 := _讀問(句們[-1].strip())) and (問[0] in ('上', '站')):
        因 = _讀(讀者, 句們)
        return None if 因 is None else '不歸'
    return _讀(讀者, 句們)

def _讀(讀者, 句們) -> str | None:
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return '不歸'
    問 = _讀問(句們[-1].strip())
    if not 問:
        return '不歸'
    種, 問詞, 問場 = 問
    前 = re.compile(_載()['前修飾']['式'])
    身 = [re.sub('\\s+', ' ', s.strip()) for s in 句們[:-1]]
    身 = [(lambda t: t[0].upper() + t[1:])(前.sub('', s)) for s in 身]
    身 = [_句前整理(s) for s in 身]
    身 = [x for s in 身 for x in _拆設備句(s)]
    設備 = []
    排, 每排0 = (None, None)
    for s in 身:
        m = re.fullmatch(f"(?:The|A|An) (?:[a-z]+ )?(?P<場>[a-z]+) (?:{_選('設備動詞')}) (?P<n>\\d+) (?P<r>[a-z]+) of (?P<d>[a-z]+)\\.", s)
        if m:
            設備.append((s, int(m['n']), _幹(m['d']), m['場'].lower()))
            排 = _幹(m['r'])
            continue
        m = re.fullmatch(f"(?:The|A|An) (?:[a-z]+ )?(?P<場>[a-z]+) (?:{_選('設備動詞')}) (?P<n>\\d+) (?P<r>[a-z]+) (?:with|of) (?P<k>\\d+) (?P<d>[a-z]+)(?: each| in each (?P<r2>[a-z]+)| per (?P<r3>[a-z]+))?\\.", s)
        if m and _幹(m['r']) == _幹(m['r2'] or m['r3'] or m['r']):
            設備.append((s, int(m['n']), _幹(m['d']), m['場'].lower()))
            排, 每排0 = (_幹(m['r']), int(m['k']))
            continue
        m = re.fullmatch(f"(?:The|A|An) (?:[a-z]+ )?(?P<場>[a-z]+) (?:{_選('設備動詞')}) (?P<n>\\d+) (?:(?:{_選('設備修飾')}) )?(?P<d>[a-z]+)\\.", s) or re.fullmatch(f"There (?:are|were) (?P<n>\\d+) (?:(?:{_選('設備修飾')}) )?(?P<d>[a-z]+) (?:in|on|at) {_場式}\\.", s) or re.fullmatch('There (?:are|were) (?P<n>\\d+) (?P<d>[a-z]+)\\.', s)
        if m:
            設備.append((s, int(m['n']), _幹(m['d']), (m.groupdict().get('場') or '').lower() or None))
    總們 = []
    if 種 in ('上', '站'):
        總們 = [(d[0], d[1]) for d in 設備 if d[2] == 問詞]
        設備 = [d for d in 設備 if d[2] != 問詞]
    if len(設備) > 1 and 問場:
        設備 = [d for d in 設備 if d[3] and _幹(d[3]) == _幹(問場)] or 設備
    別樣 = set()
    if len({d[2] for d in 設備}) > 1 and len({d[3] for d in 設備}) == 1:
        留 = {問詞} if 種 in ('空', '缺') else {d[2] for d in 設備 if any((re.search(f"\\b{re.escape(d[2])}s? (?:is|are|was|were) (?:{_選('佔被動')})\\b", s) for s in 身))}
        if len(留) == 1:
            別樣 = {d[0] for d in 設備 if d[2] not in 留}
            設備 = [d for d in 設備 if d[2] in 留]
    if len(設備) != 1:
        return '不歸' if not 設備 else '【漏讀】槽位題：設備句不只一句（哪一個場所的位子不唯一）'
    設句, n, 設, 場 = 設備[0]
    略句 = 別樣 | {d[0] for d in 總們} | {s for s in 身 if s != 設句 and re.fullmatch(f"(?:The|A|An) (?:[a-z]+ )?[a-z]+ (?:{_選('設備動詞')}) \\d+ {re.escape(設)}s?\\.", s)}
    每排 = 每排0
    if 種 in ('空', '缺') and 問詞 != 設 or (種 in ('上', '站') and 問詞 == 設):
        return '不歸'
    if 問場 and 場 and (_幹(問場) not in (_幹(場), 設)):
        return '【關係讀錯】槽位題：問的場所跟設備句的場所不同'
    時點 = [w for w in _載()['時點詞']['詞'] if w not in ('today', 'now')]
    否 = re.compile(_載()['否定']['式'])
    段式 = re.compile(_載()['時段']['式'])
    x, 使用者 = (None, None)
    佔們, 離們 = ([], [])
    站們, 總們 = ([], [k for _, k in 總們])
    人修 = f"(?:(?:{_選('人數修飾')}) )?"
    滿式 = re.compile(_載()['佔滿']['式'])
    站內 = re.compile(f"(?:{_選('站在場內')})")
    for s in 身:
        if s == 設句 or s in 略句:
            continue
        if 排:
            m = re.fullmatch(f'(?:Each|Every) {re.escape(排)} (?:has|holds|contains) (?P<k>\\d+) (?P<d>[a-z]+)\\.', s)
            if m and _幹(m['d']) == 設:
                每排 = int(m['k'])
                continue
        if 否.search(s):
            return f'【漏讀】槽位題：佔用句有否定（不是佔用）：{s}'
        if re.search('(?i)\\b(?:' + '|'.join(map(re.escape, 時點)) + ')\\b', s):
            return f'【漏讀】槽位題：佔用句是別的時點：{s}'
        t = 段式.sub('', s[:-1]) + '.'
        t = re.sub('\\s+(?:now|today)\\.$', '.', t)
        片們 = re.split(',? and (?=\\d)', t[:-1])
        for p in 片們:
            p = _片整理(p.strip())
            m = 滿式.fullmatch(p)
            if m and _幹(m['d'] or m['d1']) == 設:
                if m['k'] and int(m['k']) != n or 排:
                    return f'【漏讀】槽位題：坐滿句的數跟設備數對不上：{s}'
                佔們.append((n, '設'))
                continue
            m = re.fullmatch(f"(?:The (?:[a-z]+ )?[a-z]+ )?(?:{_選('載客動詞')}) (?P<k>\\d+) (?P<u>[a-z]+)", p)
            if m and _幹(m['u']) != 設:
                總們.append(int(m['k']))
                continue
            m = re.fullmatch(f"(?:Each|Every|One|A|An) (?P<d>[a-z]+) (?:{_選('容量動詞')}) (?P<x>\\d+) (?P<u>[a-z]+)", p)
            if m and _幹(m['d']) == 設:
                if x is not None:
                    return '【漏讀】槽位題：容量句不只一句'
                x, 使用者 = (int(m['x']), _幹(m['u']))
                continue
            m = re.fullmatch(f"(?P<k>\\d+) (?:more )?(?P<d>[a-z]+) (?:are|were|have been|got|are now|were now) (?:already )?(?:{_選('佔被動')})(?: by (?:the )?[a-z]+)?(?: (?:in|on|at) {_場式})?", p)
            if m and _幹(m['d']) == 設:
                if m.groupdict().get('場') and 場 and (_幹(m['場']) != _幹(場)):
                    return f'【關係讀錯】槽位題：佔用句的場所跟設備句不同：{s}'
                佔們.append((int(m['k']), '設'))
                continue
            m = re.fullmatch(f"(?P<k>\\d+) (?:more )?tickets (?:are|were|have been) sold(?: for (?:the|a|an) (?:[a-z]+ )?(?:{_選('場次詞')}))?", p)
            if m and (not 使用者):
                佔們.append((int(m['k']), '用'))
                continue
            m = re.fullmatch(f"(?P<k>\\d+) {人修}(?P<u>[a-z]+) (?P<v>{_選('不佔')})(?: [a-z ]+)?", p)
            if m and _幹(m['u']) != 設:
                if 站內.fullmatch(m['v']):
                    站們.append(int(m['k']))
                continue
            m = re.fullmatch(f"(?P<k>\\d+) {人修}(?P<u>[a-z]+) (?P<v>{_選('使用者佔', 場)})(?: (?:at|on|in) (?:the|a|an|their|his|her) (?:[a-z]+ )?(?P<場2>[a-z]+)| (?:an? |the )?(?:(?:{_選('空位詞')}) )?(?P<o>[a-z]+))?", p)
            if m and m['o'] and (_幹(m['o']) != 設):
                m = None
            if m and any((m['v'] in 組['動'] and 設 not in 組['設'] for 組 in _載().get('動詞配設備', {}).get('詞', []))):
                return f"【漏讀】槽位題：佔用動詞佔不了這種設備（{m['v']} 不佔 {設}）：{s}"
            if m and _幹(m['u']) != 設:
                if m['場2'] and 場 and (_幹(m['場2']) not in (_幹(場), 設)):
                    return f'【關係讀錯】槽位題：佔用句的場所跟設備句不同：{s}'
                if 使用者 and _幹(m['u']) != 使用者 and (not re.fullmatch('people|person', m['u'])):
                    return f'【漏讀】槽位題：佔用的使用者跟容量句的使用者不同：{s}'
                佔們.append((int(m['k']), '用'))
                continue
            m = re.fullmatch(f"(?P<k>\\d+) (?:of (?:them|the [a-z]+) |{人修})?(?P<u>[a-z]+)? ?(?:{_選('使用者離')})(?: (?:the|a|an|their|his|her) [a-z]+)?", p)
            if m and (not m['u'] or _幹(m['u']) != 設):
                離們.append((int(m['k']), '用'))
                continue
            return f'【漏讀】槽位題：這句讀不懂：{s}'
    if not 佔們:
        return '【漏讀】槽位題：沒有佔用句'
    x = x or 1
    if 種 in ('上', '站') and (x != 1 or 排 or 離們):
        return '【不支援】槽位題：問車上／站著幾人，這版只接一位一人、沒有離開句'
    if 種 == '上' and 總們:
        return '【不支援】槽位題：問車上幾人又給了總人數（不重算）'
    if 種 == '站' and (len(總們) != 1 or 站們):
        return '【漏讀】槽位題：問站著幾人要恰好一個使用者總數'
    if x != 1 and any((u == '設' for _, u in 佔們)):
        return '【不支援】槽位題：一台多人時，設備當主詞的佔用（3 tables are taken）是佔幾個位子不明'
    if 種 == '空' and x != 1:
        return '【不支援】槽位題：一台多人時問空幾台不明（部分坐滿）'
    if 種 == '容' and x == 1 and (使用者 is None) and (問詞 == 設):
        return '不歸'
    簿 = 讀者.簿
    物 = 簿.物號(設 if x == 1 else f'{設} slot')

    def 開(值, 前):
        名 = 簿.新量名(前)
        簿.量名[名] = 值
        return 名
    if 排 and 每排 is None:
        return '【漏讀】槽位題：有幾排但沒說每排幾個'
    if 排:
        排名 = 開(Fraction(n), '排')
        n名 = 開(None, '設')
        簿.事實.append(('比較', 'W槽排', 0, n名, 排名, 簿.物號(設), '倍', Fraction(每排)))
    else:
        n名 = 開(Fraction(n), '設')
    if x == 1:
        容 = n名
    else:
        容 = 開(None, '容')
        簿.事實.append(('比較', 'W槽容', 0, 容, n名, 物, '倍', Fraction(x)))
    佔名們 = [開(Fraction(k), '佔') for k, _ in 佔們]
    離名們 = [開(Fraction(k), '離') for k, _ in 離們]
    if 種 in ('上', '站'):
        空 = 開(None, '空')
        簿.事實.append(('加總', 'W槽位', 0, 容, 佔名們 + [空]))
        if 種 == '上':
            所求 = 開(None, '車上')
            簿.事實.append(('加總', 'W槽上', 0, 所求, 佔名們 + [開(Fraction(k), '站') for k in 站們]))
        else:
            所求 = 開(None, '站')
            簿.事實.append(('加總', 'W槽站', 0, 開(Fraction(總們[0]), '用總'), 佔名們 + [所求]))
        簿.問 = 所求
    elif 種 in ('空', '容'):
        空 = 開(None, '空')
        if 離名們:
            左 = 開(None, '槽左')
            簿.事實.append(('加總', 'W槽位', 0, 左, [容] + 離名們))
            簿.事實.append(('加總', 'W槽位', 0, 左, 佔名們 + [空]))
        else:
            簿.事實.append(('加總', 'W槽位', 0, 容, 佔名們 + [空]))
        簿.問 = 空
    else:
        if 離名們:
            return '【不支援】槽位題：缺幾台問又有離開句（這版不接）'
        總 = 開(None, '用總')
        簿.事實.append(('加總', 'W槽位', 0, 總, 佔名們))
        商, 餘, 進 = (開(None, '商'), 開(None, '餘'), 開(None, '進'))
        簿.事實.append(('整除', 'W槽缺', 0, 總, Fraction(x), 商, 餘, 進, False))
        所求 = 開(None, '缺')
        簿.事實.append(('加總', 'W槽缺', 0, 進, [n名, 所求]))
        簿.問 = 所求
    讀者.簿.整題讀 = '槽位模擬'
    return None

def _句前整理(s: str) -> str:
    import 英文拆接
    s = re.sub('^Another (?=\\d|[a-z])', '', s)
    s = re.sub('^((?:The|A|An) (?:[a-z]+ )?[a-z]+) also (?=has|had|have)', '\\1 ', s)
    s = re.sub('(^|, and |, | and )([A-Za-z]+(?:-[a-z]+)?)(?= [a-z])', lambda m: m.group(1) + (d if m.group(2).lower() != 'one' and re.fullmatch('\\d+', (d := 英文拆接.數字詞(m.group(2)))) else m.group(2)), s)
    return s[0].upper() + s[1:] if s else s

def _拆設備句(s: str) -> list[str]:
    m = re.fullmatch('(?P<a>There (?:are|were) \\d+ [a-z]+ (?:on|in|at) an? (?P<場>(?:[a-z]+ )?[a-z]+)) with (?P<b>\\d+ [a-z]+(?:,? and .*)?)\\.', s)
    if m:
        return [m['a'] + '.', *_拆設備句(f"The {m['場']} has {m['b']}.")]
    m = re.fullmatch('(?P<a>(?:(?:The|A|An) (?:[a-z]+ )?[a-z]+ (?:has|had)|There (?:are|were)) \\d+ (?:[a-z]+ )*?(?P<d>[a-z]+)(?P<場> (?:in|on|at) (?:the|a|an) [a-z ]+?)?)(?:, of which (?P<n1>\\d+)|, (?P<n2>\\d+) of which|,? and (?P<n3>\\d+) of (?:them|these)) (?P<v>(?:are|were|have been) [a-z]+)\\.', s)
    if m:
        return [m['a'] + '.', f"{m['n1'] or m['n2'] or m['n3']} {m['d']} {m['v']}."]
    m = re.fullmatch('(?P<a>(?:The|A|An) (?:[a-z]+ )?[a-z]+ (?:has|had|have) \\d+ [a-z ]+?),? and (?P<b>(?:all|every|carries|carried|\\d)\\b.*)\\.', s)
    if not m:
        return [s]
    b = m['b']
    return [m['a'] + '.', (b if re.match('carrie', b) else b[0].upper() + b[1:]) + '.']

def _片整理(p: str) -> str:
    p = re.sub('^There (?:are|were) (?:also )?(?=\\d)', '', p)
    佔 = _選('佔被動')
    p = re.sub(f'^(\\d+) ({佔}) ([a-z]+)$', '\\1 \\3 are \\2', p)
    p = re.sub('^(\\d+) (standing|waiting|seated) ([a-z]+)$', '\\1 \\3 are \\2', p)
    p = re.sub('^(\\d+) ([a-z]+) ((?:waiting|standing)\\b.*)$', '\\1 \\2 are \\3', p)
    return p
