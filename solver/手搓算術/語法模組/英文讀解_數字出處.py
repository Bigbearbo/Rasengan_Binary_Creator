# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
from fractions import Fraction
_數 = re.compile('(?<![\\w.])(\\d{1,3}(?:,\\d{3})+|\\d+)(?:\\.(\\d+))?(?:\\s*/\\s*(\\d+))?(?![\\w])')
_序數 = re.compile('^(?:st|nd|rd|th)\\b', re.I)
_詞 = re.compile('[a-z]+|\\d+(?:\\.\\d+)?', re.I)
_代號 = re.compile('(?<![A-Za-z])[a-z]{1,2}\\d+(?=\\()|(?<![A-Za-z])[nsqxyk]\\d+\\b')
_句序 = re.compile('第\\s*\\d+\\s*(?:句|段|步|筆)')
_錢增減 = re.compile('\\b(?:delivery|deliver(?:ed|y)? fee|shipping|ship(?:ped)?|fees?|discount(?:ed|s)?|off|tax(?:es)?|tips?|tipped|charges?|charged|surcharge|coupons?|rebates?|refunds?|service|handling|postage|deposit|commission|interest|penalt(?:y|ies)|fine[sd]?|extra)\\b', re.I)
_錢 = re.compile('\\$|\\b(?:dollars?|cents?|bucks?|money|price|cost|costs|pay|pays|paid|spend|spends|spent|percent)\\b|%', re.I)

def _值(m):
    a = m.group(1).replace(',', '')
    try:
        if m.group(3):
            return Fraction(int(a), int(m.group(3))) if int(m.group(3)) else None
        return Fraction(a + ('.' + m.group(2) if m.group(2) else ''))
    except Exception:
        return None
_過數 = re.compile('(?<![A-Za-z\\d.])(\\d{1,3}(?:,\\d{3})+|\\d+)(?:\\.(\\d+))?(?:\\s*/\\s*(\\d+))?(?!\\d)')

def 題中數(q, 數字詞=None, 帶位=False):
    t = 數字詞(q) if 數字詞 else q
    out = []
    for 句m in re.finditer('(?:[^.!?]|[.!?](?!\\s|$))+[.!?]*', t):
        s, 基 = (句m.group(0), 句m.start())
        for m in _數.finditer(s):
            後 = s[m.end():m.end() + 3]
            前 = s[max(0, m.start() - 1):m.start()]
            if _序數.match(後) or 後.startswith(':') or 前 == ':':
                continue
            if re.search('\\b(?:no\\.|number|#)\\s*$', s[max(0, m.start() - 8):m.start()], re.I):
                continue
            v = _值(m)
            if v is not None:
                out.append((m.group(0), v, s.strip(), (基 + m.start(), 基 + m.end())) if 帶位 else (m.group(0), v, s.strip()))
    return out

def _五元(q):
    w = [x.lower() for x in _詞.findall(q)]
    return {tuple(w[i:i + 5]) for i in range(len(w) - 4)}

def 過程數(q, 行們, 數字詞=None):
    五 = _五元(q) | (_五元(數字詞(q)) if 數字詞 else set())
    值們 = set()
    for x in 行們:
        x = _句序.sub(' ', _代號.sub(' ', str(x)))
        詞位 = [(m.start(), m.end(), m.group(0).lower()) for m in _詞.finditer(x)]
        蓋 = [False] * len(詞位)
        for i in range(len(詞位) - 4):
            if tuple((w for _, _, w in 詞位[i:i + 5])) in 五:
                for j in range(i, i + 5):
                    蓋[j] = True
        if any(蓋):
            段, 前 = ([], 0)
            for (a, b, _), c in zip(詞位, 蓋):
                if c:
                    段.append(x[前:a])
                    前 = b
            段.append(x[前:])
            x = ' '.join(段)
        for m in _過數.finditer(x):
            v = _值(m)
            if v is not None:
                值們.add(v)
        for m in re.finditer('(?<![\\w.])\\.(\\d+)', x):
            值們.add(Fraction('0.' + m.group(1)))
    return 值們

def _有角色(v, 字面, 句, 值們):
    if v in 值們:
        return True
    if re.search('\\bcents?\\b', 句, re.I) and v / 100 in 值們:
        return True
    if '%' in 句 or 'percent' in 句.lower():
        if v / 100 in 值們 or 1 - v / 100 in 值們 or 1 + v / 100 in 值們:
            return True
    return False
_算行 = re.compile('[＝=×÷＋−*]|\\d\\s*[+/-]\\s*\\d|^(?:所求|式|解|答|等式)')
_年齡句 = re.compile('\\b\\d+(?:\\.\\d+)?[- ]years?[- ]old\\b|\\bage(?:d)? (?:of )?\\d+\\b', re.I)
_指稱 = re.compile('\\b(?:the|these|those|both|all|her|his|their|its) $', re.I)

def _換(v):
    if v.denominator != 1:
        return v + 1
    return v + 4 if v * 2 + 1 == v + 3 else v + 3
_詞2 = re.compile("[A-Za-z][A-Za-z'-]*|[,.;:!?$%]|\\d+(?:\\.\\d+)?")
_片停 = {'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'from', 'with', 'that', 'which', 'who', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'each', 'per', 'than', 'more', 'less', 'fewer', 'if', 'while', 'when', 'after', 'before', 'into', 'she', 'he', 'they', 'it', 'we', 'i', 'you', 'his', 'her', 'their', 'its', 'will', 'would', 'can', 'could', 'did', 'do', 'does', 'without', 'during', 'through', 'ago', 'left', 'now', 'then', 'today', 'yesterday', 'by', 'as', 'so', 'yet'}
_錢詞 = {'dollar', 'dollars', 'cent', 'cents', 'buck', 'bucks', 'money', 'price', 'cost', 'costs', 'pay', 'paid', 'spent', 'spend'}
_變詞 = {'more', 'less', 'fewer', 'than', 'times', 'twice', 'half', 'gave', 'give', 'gives', 'lost', 'lose', 'ate', 'eat', 'sold', 'sell', 'spent', 'used', 'left', 'each', 'per', 'bought', 'buy', 'took', 'take', 'every', 'other', 'remaining', 'rest'}
_序 = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth']
_非名 = {'How', 'If', 'The', 'A', 'An', 'Last', 'During', 'After', 'Before', 'At', 'In', 'On', 'Then', 'Now', 'She', 'He', 'They', 'It', 'We', 'I', 'There', 'This', 'That', 'Every', 'Each', 'Together', 'While', 'When', 'Being', 'For', 'My', 'Our', 'His', 'Her', 'Their', 'One', 'Two', 'Three', 'Mr', 'Mrs', 'Ms', 'Dr', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'But', 'And', 'So', 'Also', 'What', 'Which', 'Who', 'To', 'From', 'Of', 'With', 'By', 'Some', 'All'}

def _同(a, b):
    if a == b:
        return True
    for x, y in ((a, b), (b, a)):
        if x == y + 's' or x == y + 'es' or (y.endswith('y') and x == y[:-1] + 'ies'):
            return True
    return False

def _在(w, 詞們):
    return any((_同(w, x) for x in 詞們))

def _詞列(s):
    return [x.lower() for x in _詞2.findall(s) if x[0].isalpha()]

def _名詞片(後文):
    out = []
    for m in _詞2.finditer(後文):
        x = m.group(0)
        if not x[0].isalpha():
            break
        w = x.lower()
        if w in ('of', 'the', 'a', 'an') or (not out and w in ('more', 'less', 'fewer', 'additional', 'extra', 'new')):
            continue
        if w in _片停 or (out and out[-1].endswith('s') and (len(w) > 4) and w.endswith(('ed', 'ing'))):
            break
        out.append(w)
        if len(out) >= 4:
            break
    return out

def _有空指(t):
    for m in re.finditer('\\b(?:each|every)\\b\\s*([A-Za-z]+|[^A-Za-z\\s]|$)', t, re.I):
        nx = m.group(1).lower()
        if not nx[:1].isalpha() or nx in ('one', 'has', 'have', 'had', 'is', 'was', 'are', 'were', 'costs', 'cost', 'contains', 'holds', 'got', 'gets', 'get', 'with', 'weighs', 'can', 'will', 'would'):
            return True
    return bool(re.search('\\bthem\\b', t, re.I))
_單位 = {'hour', 'hours', 'minute', 'minutes', 'second', 'seconds', 'day', 'days', 'week', 'weeks', 'month', 'months', 'year', 'years', 'mile', 'miles', 'km', 'kilometers', 'meters', 'meter', 'feet', 'foot', 'inches', 'inch', 'pounds', 'pound', 'kg', 'kilograms', 'grams', 'gallons', 'gallon', 'liters', 'liter', 'cups', 'ounces', 'yards', 'laps', 'times'}
_容器 = {'row', 'box', 'boxe', 'bag', 'pack', 'group', 'team', 'table', 'shelf', 'shelve', 'shelves', 'basket', 'jar', 'tray', 'carton', 'crate', 'bundle', 'stack', 'pile', 'class', 'classe', 'bus', 'buse', 'page', 'plate', 'bowl', 'bottle', 'can', 'case', 'package', 'packet', 'set', 'batch', 'layer', 'column', 'section', 'floor', 'room', 'vase', 'pot', 'tank', 'cage', 'bookshelf', 'bookshelve', 'container', 'envelope', 'folder', 'album', 'drawer', 'truck', 'van', 'boat', 'trip', 'load', 'lap', 'round', 'session', 'lesson'}

def _問物(問):
    問 = 問.lower()
    m = re.search("\\bhow many\\s+(?:more\\s+|fewer\\s+|less\\s+)?([a-z][a-z'-]*)", 問) or re.search("\\b(?:total\\s+)?number of\\s+([a-z][a-z'-]*)", 問) or re.search("\\btotal of\\s+([a-z][a-z'-]*)", 問) or re.search("\\bhow much money\\b.*\\bselling (?:the |all the )?([a-z][a-z'-]*)", 問)
    if not m or m.group(1) in ('more', 'did', 'does', 'do', 'is', 'are', 'was', 'were', 'will', 'would', 'can', 'have', 'has', 'times', 'the', 'his', 'her', 'their', 'of'):
        return None
    return m.group(1)
_不規則 = {'had': 'have', 'has': 'have', 'gave': 'give', 'kept': 'keep', 'sold': 'sell', 'bought': 'buy', 'took': 'take', 'got': 'get', 'made': 'make', 'ate': 'eat', 'lost': 'lose', 'won': 'win', 'held': 'hold', 'holds': 'hold', 'found': 'find', 'broke': 'break', 'froze': 'freeze', 'spent': 'spend', 'stuck': 'stick', 'swam': 'swim', 'began': 'begin', 'owns': 'own'}

def _動根(w):
    w = _不規則.get(w, w)
    for suf in ('ied', 'ed', 'es', 's', 'ing'):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[:-len(suf)][:5]
    return w[:5]

def _問動詞(ql):
    m = re.search('\\b(?:did|does|do|will|would)\\s+(?:[a-z]+\\s+){1,3}?([a-z]+)\\b', ql)
    return _動根(m.group(1)) if m else None

def _起始量(t, 位, 問, 角色位):
    ql = 問.lower()
    差問 = re.search('\\bhow many (?:more|fewer|less)\\b', ql) and ' than ' in ql
    合問 = re.search('\\bhow many\\b.*\\b(?:in all|altogether|in total|total)\\b', ql)
    if not (差問 or 合問):
        return None
    句們 = [m for m in re.finditer('(?:[^.!?]|[.!?](?!\\s|$))+[.!?]*', t)]
    自 = next((m for m in 句們 if m.start() <= 位[0] < m.end()), None)
    if 自 is None or len(句們) < 2 or 自 is 句們[-1]:
        return None
    首 = 自.group(0)
    if len(_數.findall(首)) != 1 or re.search('\\b(?:than|times|each|per|more|less|fewer|twice|half|if)\\b', 首, re.I):
        return None
    if 自 is not 句們[0] and (not re.search('\\b(?:has|have|had|holds|held|contains|contained|owns|keeps|kept)\\b', 首, re.I)):
        return None
    有 = [p for p, _ in 角色位 if not 自.start() <= p[0] < 自.end()]
    if len(有) < 2:
        return None
    if 合問:
        動 = _問動詞(ql)
        if not 動 or not any((動 in {_動根(w) for w in _詞列(m.group(0))} for m in 句們 if any((m.start() <= p[0] < m.end() for p in 有)))):
            return None
    虛 = {'the', 'a', 'an', 'of', 'in', 'on', 'at', 'to', 'she', 'he', 'they', 'his', 'her', 'their', 'there', 'is', 'are', 'was', 'were', 'did', 'does', 'do', 'how', 'many', 'more', 'than', 'that', 'those', 'ones', 'for', 'with', 'by', 'into', 'it', 'its'}
    片 = set(_名詞片(t[位[1]:]))
    首實 = {_動根(w.lower()) for w in re.findall("[A-Za-z][A-Za-z'-]*", 首) if not w[:1].isupper() and w.lower() not in 虛 and (w.lower() not in 片)}
    問實 = {_動根(w) for w in _詞列(問) if w not in 虛}
    if 首實 & 問實 or 'have' in 問實 or 'left' in 問實:
        return None
    return '未用：起始量（問兩事件差）'

def _句標籤(t, 位, 片, 問, 角色位):
    句們 = [(m.start(), m.end()) for m in re.finditer('(?:[^.!?]|[.!?](?!\\s|$))+[.!?]*', t)]
    問起 = t.rfind(問)
    句們 = [s for s in 句們 if s[0] < 問起]

    def 組(s):
        out = []
        for m in _數.finditer(t, s[0], s[1]):
            p = _名詞片(t[m.end():])
            if p:
                out.append(((m.start(), m.end()), p[-1]))
        return out
    自 = next((s for s in 句們 if s[0] <= 位[0] < s[1]), None)
    if not 自:
        return None
    自組 = 組(自)
    自物 = sorted({w.rstrip('s') for _, w in 自組})
    if len(自組) < 2 or len(自物) < 2:
        return None
    有 = {p for p, _ in 角色位}
    問詞 = set(_詞列(問))
    停 = _片停 - {'now', 'then', 'today', 'yesterday', 'were', 'was', 'are', 'is', 'left'} | {'the', 'a', 'an', 'of', 'there', 'some', 'his', 'her', 'only', 's'}

    def 標(s, 別):
        詞 = {w for w in _詞列(t[s[0]:s[1]]) if w not in 停 and (not any((_同(w, x) or w == x.rstrip('s') for x in 自物)))}
        return 詞 - 別
    for 他 in 句們:
        if 他 == 自:
            continue
        他組 = 組(他)
        if sorted({w.rstrip('s') for _, w in 他組}) != 自物:
            continue
        他詞 = {w for w in _詞列(t[他[0]:他[1]]) if w not in 停}
        自詞 = {w for w in _詞列(t[自[0]:自[1]]) if w not in 停}
        自標, 他標 = (標(自, 他詞), 標(他, 自詞))
        if 他標 & 問詞 and (not 自標 & 問詞) and any((p in 有 for p, _ in 他組)):
            return '未用：句標籤（' + ' '.join(sorted(自標)) + '）'
    return None

def 句級無關(t, 位, 句, 問, 角色位):
    前 = t[max(0, 位[0] - 2):位[0]]
    片 = _名詞片(t[位[1]:])
    錢片 = '$' in 前 or any((w in _錢詞 for w in 片))
    問詞 = _詞列(問)
    句首 = t.rfind(問)
    本文 = t[:句首] if 句首 > 0 else t
    物 = _問物(問)
    if 片 and (not 錢片) and 物 and _在(物, _詞列(本文)) and (not any((_在(w, 問詞) for w in 片))) and (not _有空指(t)):

        def _形(w):
            out = {w, w + 's'}
            if w.endswith('s'):
                out.add(w[:-1])
            if w.endswith('es'):
                out.add(w[:-2])
            if w.endswith('ies'):
                out.add(w[:-3] + 'y')
            return '|'.join((re.escape(x) for x in sorted(out, key=len, reverse=True)))
        餘文 = re.sub('\\$\\s*\\d+(?:\\.\\d+)?\\s*(?:dollars?\\s+)?(?:off|for|per|on)?\\s*(?:each|every|a|an|per)\\s+([a-z][a-z-]*)', lambda m: ' ' if not _在(m.group(1).lower(), 問詞) else m.group(0), 本文[:位[0]] + ' ' + 本文[位[1]:], flags=re.I) if 物 else 本文[:位[0]] + ' ' + 本文[位[1]:]
        單位指 = any((re.search('\\b(?:each|every|per|a|an|one)\\s+(?:of\\s+(?:the|his|her|their)\\s+)?(?:[a-z-]+\\s+)?(?:' + _形(w) + ')\\b', 餘文, re.I) for w in 片 if len(w) > 2))
        時問 = any((w in _單位 for w in 片)) and re.search('\\b(?:per|each|every|rate|how long|how fast|speed|hours?|minutes?|days?)\\b', 問.lower())
        容器 = any((w.rstrip('s') in _容器 or w in _容器 for w in 片))
        if any((w in _單位 for w in 片)) and re.search('\\b(?:per|each|every|a|an)\\s+(?:hour|day|week|minute|month|year)\\b', t, re.I):
            容器 = True
        if not 單位指 and (not 時問) and (not 容器):
            return '未用：別物（' + ' '.join(片) + '）'
    單 = re.match('\\s*(?:dollars?\\s+)?(?:off|for|per|on)\\s+(?:each|every|a|an|one)\\s+([a-z][a-z-]*)', t[位[1]:], re.I)
    if 錢片 and 單 and 物 and re.search('\\b(?:make|makes|made|earns?|earned|profit)\\b', 句, re.I) and (not _在(單.group(1).lower(), 問詞)) and _在(物, _詞列(本文)):
        return '未用：別物單價（each ' + 單.group(1).lower() + '）'
    m = re.search('\\bhow much more (?:does|did|do) an? ([a-z-]+) cost than an? ([a-z-]+)', 問.lower())
    if m and 片 and (not 錢片) and any((_同(片[-1], x) for x in m.groups())) and re.search('\\bsold\\b', 句, re.I):
        return '未用：件數（問單價）'
    if len(片) >= 2 and (not 錢片) and 物 and (not _有空指(t)):
        ql = 問.lower()
        m = re.search("\\b([a-z][a-z'-]*)\\s+" + re.escape(片[-1]) + '\\b', ql) or re.search("\\b([a-z][a-z'-]*)\\s+" + re.escape(片[-1].rstrip('s')) + '\\b', ql)
        if m and m.group(1) not in 片 and (m.group(1) not in ('many', 'more', 'the', 'of', 'fewer', 'less', 'total', 'all')) and (not any((_在(w, 問詞) for w in 片[:-1]))) and re.search('\\b\\d+\\s+' + re.escape(m.group(1)) + '\\b', t, re.I):
            return '未用：別物（' + ' '.join(片) + '）'
    for 主 in 片 if not 錢片 and 2 <= 句_值(t, 位) <= 10 else []:
        他文 = t[:位[0]] + ' ' + t[位[1]:]
        帶名 = {s for s in _序 if re.search('\\b' + s + '\\s+(?:[a-z-]+\\s+)?(' + re.escape(主) + '|' + re.escape(主.rstrip('s')) + ')\\w*', 他文, re.I)}
        全序 = {s for s in _序 if re.search('\\bthe ' + s + '\\b', 他文, re.I)} | 帶名
        if 帶名 and (len(全序) >= 2 or 句_值(t, 位) == len(全序)) or (句_值(t, 位) == 2 and re.search('\\bone\\s+' + re.escape(主.rstrip('s')), 他文, re.I) and re.search('\\bthe other\\b', 他文, re.I)):
            return '指稱：計數（' + 主 + '）'
    if 片 and 片[0] in _單位 and re.match('\\s*[a-z]+\\s+ago\\b', t[位[1]:], re.I) and (not re.search('\\b(?:old|age|ago|years?|months?|weeks?|days?|hours?|long|when)\\b', 問.lower())):
        return '未用：背景時間（' + 片[0] + ' ago）'
    if re.search('\\b(?:grade|room|level|route|bus|apartment|floor|gate|platform|channel|lane)\\s+$', t[max(0, 位[0] - 12):位[0]], re.I) and (not re.search('\\b(?:grade|room|level|route|bus|apartment|floor|gate|platform|channel|lane)\\b', 問.lower())):
        return '指稱：編號'
    問名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if w not in _非名}
    if 問名:
        句起 = t.find(句)
        if not 0 <= 句起 <= 位[0] < 句起 + len(句):
            句起 = max(t.rfind('. ', 0, 位[0]) + 2, 0)
        _切 = ',|\\band\\b|\\bwhile\\b|\\bbut\\b|\\bwho\\b|(?<=[.!?])\\s+'
        段們 = re.split(_切, t[句起:位[1]])
        名 = None
        for 段 in 段們:
            ns = [w for w in re.findall('\\b[A-Z][a-z]+\\b', 段) if w not in _非名]
            if ns:
                名 = ns[-1]
        句迄 = 句起 + len(句) if 0 <= 句起 <= 位[0] < 句起 + len(句) else len(t)
        本段 = 段們[-1] + re.split(_切, t[位[1]:句迄])[0]
        像名 = 名 and (len(re.findall('\\b' + 名 + '\\b', t)) >= 2 or not re.search('(?:^|[.!?]\\s+)' + 名 + '\\b', t) or re.search('\\b' + 名 + '\\s+(?:did|does|has|had|is|was|got|gave|bought|sold|made|[a-z]+ed)\\b', t))
        同段 = any((名 and re.search('\\b' + 名 + '\\b', 段) and any((re.search('\\b' + n + '\\b', 段, re.I) for n in 問名)) for 段 in re.split(_切, t)))
        if 像名 and 名 not in 問名 and (not 同段) and (not any((n.lower() in 本段.lower() for n in 問名))) and (not set(_詞列(本段)) & {'than', 'times', 'twice', 'half', 'as', 'from', 'to', 'gave', 'gives', 'give', 'more', 'less', 'fewer'}):
            return '未用：別人的帳（' + 名 + '）'
        句文 = t[句起:句迄]
        if 像名 and 名 not in 問名 and (len(問名) == 1) and 片 and (not 錢片) and re.match('\\s*' + 名 + '\\b', 句文) and re.search('\\bthan\\s+(?:' + '|'.join(問名) + ')\\b', 句文, re.I) and (not re.search('\\b' + 名 + '\\b', 問)):
            P = next(iter(問名))
            for m in re.finditer('(?:[^.!?]|[.!?](?!\\s|$))+[.!?]*', t):
                s = m.group(0)
                if m.start() == 句起 or ' than ' in s or (not re.search('\\b' + P + '\\b', s, re.I)) or (s.strip() == 問.strip()):
                    continue
                for n in _數.finditer(t, m.start(), m.end()):
                    p2 = _名詞片(t[n.end():])
                    if p2 and _同(p2[-1], 片[-1]) and any((q == (n.start(), n.end()) for q, _ in 角色位)):
                        return '未用：別人的帳（' + 名 + ' 比 ' + P + '）'
    if 角色位 and 片 and (not 錢片):
        標 = _標籤(t, 位, 句, 片[0], 角色位)
        if 標:
            自, 兄們 = 標
            if 自 and (not any((_在(w, 問詞) for w in 自))) and any((兄 & set(問詞) for 兄 in 兄們)):
                return '未用：標籤（' + ' '.join(sorted(自)) + '）'
    if 角色位 and 片 and (not 錢片):
        證 = _句標籤(t, 位, 片, 問, 角色位)
        if 證:
            return 證
    if 角色位 and (not 錢片):
        證 = _起始量(t, 位, 問, 角色位)
        if 證:
            return 證
    ql = 問.lower()
    if 角色位 and 片 and (not 錢片) and re.search('\\bleft\\b', ql):
        自句 = next((m for m in re.finditer('(?:[^.!?]|[.!?](?!\\s|$))+[.!?]*', t) if m.start() <= 位[0] < m.end()), None)
        if 自句 and (not re.search('\\bleft\\b', 自句.group(0), re.I)):
            for p, _ in 角色位:
                if p[0] > 位[0] and (not 自句.start() <= p[0] < 自句.end()):
                    後片 = _名詞片(t[p[1]:])
                    後句 = next((m.group(0) for m in re.finditer('(?:[^.!?]|[.!?](?!\\s|$))+[.!?]*', t) if m.start() <= p[0] < m.end()), '')
                    if 後片 and _同(後片[0], 片[-1]) and re.match('\\s*[a-z-]+\\s+left\\b', t[p[1]:], re.I) and (後句.strip() != 問.strip()):
                        return '未用：起點（問終態 left，終態已給）'
    return None

def 句_值(t, 位):
    try:
        return Fraction(t[位[0]:位[1]].replace(',', ''))
    except Exception:
        return Fraction(-1)

def _標籤(t, 位, 句, 頭, 角色位):
    句起 = t.find(句)
    if 句起 < 0 or not 句起 <= 位[0] < 句起 + len(句):
        return None
    句迄 = 句起 + len(句)
    組 = []
    for m in _數.finditer(t, 句起, 句迄):
        p = (m.start(), m.end())
        片 = _名詞片(t[p[1]:])
        if 片 and _同(片[0], 頭):
            組.append(p)
    if len(組) < 2 or (位[0], 位[1]) not in 組:
        return None
    for a, b in zip(組, 組[1:]):
        if set(_詞列(t[a[1]:b[0]])) & _變詞:
            return None

    def 段詞(i, 向前):
        if 向前:
            a, b = (組[i][1], 組[i + 1][0] if i + 1 < len(組) else 句迄)
        else:
            a, b = (組[i - 1][1] if i else 句起, 組[i][0])
        return {w for w in _詞列(t[a:b]) if w not in _片停 and w not in ('the', 'a', 'an', 'of', 's')}
    for 向前 in (True, False):
        段 = [段詞(i, 向前) for i in range(len(組))]
        別 = [s - set().union(*(段[j] for j in range(len(組)) if j != i)) for i, s in enumerate(段)]
        if all(別):
            自i = 組.index((位[0], 位[1]))
            有 = {p for p, _ in 角色位}
            return (別[自i], [別[j] for j in range(len(組)) if j != 自i and 組[j] in 有])
    return None

def _值字(v):
    return str(v.numerator) if v.denominator == 1 else f'{float(v):.6f}'.rstrip('0').rstrip('.')

def 擾動用到(q, r, 位, v, 解, 數字詞=None):
    t = 數字詞(q) if 數字詞 else q
    for v2 in (v * 2 + 1, _換(v)):
        q2 = t[:位[0]] + _值字(v2) + t[位[1]:]
        try:
            r2 = 解(q2)
        except Exception:
            return True
        if r2.get('status') != 'ok':
            return True
        try:
            if Fraction(str(r2.get('value'))) != Fraction(str(r.get('value'))):
                return True
        except Exception:
            return True
    return False

def 缺(q, r, 數字詞=None, 解=None, 角色=None):
    if r.get('status') != 'ok':
        return ([], [])
    if 角色 is None:
        角色 = {}
    行們 = [str(x) for x in r.get('過程', ())] + [str(x) for x in r.get('通報') or ()]
    行們 = [x for x in 行們 if '數字出處' not in x and (not x.startswith('答：')) and ('數字詞有出處' not in x)]
    未用行 = [x for x in 行們 if '【未用' in x]
    用值 = 過程數(q, [x for x in 行們 if '【未用' not in x and _算行.search(x)], 數字詞)
    未用值 = set()
    for x in 未用行:
        for m in _過數.finditer(_代號.sub(' ', x)):
            v = _值(m)
            if v is not None:
                未用值.add(v)
    t = 數字詞(q) if 數字詞 else q
    問原 = _句成.切句(t.strip())[-1]
    問 = 問原.lower()
    沒, 錢干, 看過 = ([], [], set())
    有位, 待 = ([], [])
    for 字面, v, 句, 位 in 題中數(q, 數字詞, 帶位=True):
        if (v, 句) in 看過:
            continue
        看過.add((v, 句))
        句錢 = 句
        if re.search('\\b(?:make|makes|made|earns?|earned)\\b', 句, re.I):
            句錢 = re.sub('\\$\\s*\\d+(?:\\.\\d+)?\\s*(?:dollars?\\s+)?off each\\b', ' ', 句, flags=re.I)
        錢句 = bool(_錢增減.search(句錢) and _錢.search(句錢))
        if _有角色(v, 字面, 句, 未用值):
            if 錢句:
                錢干.append(字面)
            else:
                角色[字面] = '未用'
            continue
        if _有角色(v, 字面, 句, 用值):
            角色[字面] = '算式'
            有位.append((位, 字面))
            continue
        if 解 is not None and 擾動用到(q, r, 位, v, 解, 數字詞):
            角色[字面] = '擾動'
            有位.append((位, 字面))
            continue
        if _指稱.search(t[max(0, 位[0] - 8):位[0]]) and (not 錢句):
            角色[字面] = '指稱'
            continue
        if _年齡句.search(句) and (not re.search('\\b(?:old|age|years?)\\b', 問)) and (not 錢句):
            角色[字面] = '未用：年齡句'
            continue
        待.append((字面, 句, 位, 錢句))
    for 字面, 句, 位, 錢句 in 待:
        證 = None
        if not 錢句 and os.environ.get('數字出處句級') != '0':
            try:
                證 = 句級無關(t, 位, 句, 問原, 有位)
            except Exception:
                證 = None
        if not 證:
            try:
                import 所求 as _所求
                if _所求.八十錢開() and _所求.重述總時(t, 位, 問原):
                    證 = '指稱：問句重述總時段'
            except Exception:
                證 = None
        if 證:
            角色[字面] = 證
            continue
        沒.append(字面)
    return (沒, 錢干)

def 守門(q, r, 開, 數字詞=None, 解=None):
    if r.get('status') != 'ok':
        原 = r.get('_四八原')
        if isinstance(原, dict) and 原.get('status') == 'ok':
            try:
                沒, 錢干 = 缺(q, 原, 數字詞, 解)
            except Exception:
                return r
            if 沒 or 錢干:
                因 = '；'.join((x for x in (f"數 {'、'.join(沒)} 沒讀成任何角色" if 沒 else '', f"數 {'、'.join(錢干)} 是錢的增減，不能當干擾" if 錢干 else '') if x))
                return dict(r, 通報=[*(r.get('通報') or ()), f"【通報：數字出處】{因}（四八已拒；原答 {原.get('value')}）"])
        return r
    try:
        沒, 錢干 = 缺(q, r, 數字詞, 解)
    except Exception as e:
        return dict(r, 通報=[*(r.get('通報') or ()), f'【數字出處診斷失敗】{type(e).__name__}'])
    if not 沒 and (not 錢干):
        return r
    因 = '；'.join((x for x in (f"數 {'、'.join(沒)} 沒讀成任何角色（沒進帳、也沒標未用）" if 沒 else '', f"數 {'、'.join(錢干)} 是錢的增減（運費／折扣／稅／小費…），不能當干擾" if 錢干 else '') if x))
    報 = f"【通報：數字出處】{因}（原答 {r.get('value')}{('' if 解 else '；未擾動驗，只看過程算式')}）"
    if not 開:
        return dict(r, 通報=[*(r.get('通報') or ()), 報])
    return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '拒因': '數字出處：' + 因, '過程': [*[x for x in r.get('過程', []) if not str(x).startswith('答：')], f"沒答：{因}（數字出處守門；原答 {r.get('value')}）"], '通報': [*(r.get('通報') or ()), 報], '通報答': r.get('value')}
