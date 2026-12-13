# -*- coding: utf-8 -*-
import re, copy
未知 = ('？', '?')
小數詞 = {'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100, 'thousand': 1000}
數式 = re.compile('(?<![\\w.,])(\\d{1,3}(?:,\\d{3})+|\\d+)(\\.\\d+)?(?![\\d]|[.,]\\d)')

def 是數(v):
    return isinstance(v, str) and re.fullmatch('[+-]?\\d[\\d,]*(?:\\.\\d+)?', v.strip()) is not None

def 找數(句, v):
    目 = float(v.replace(',', '').lstrip('+-'))
    out = [(m.start(), m.end()) for m in 數式.finditer(句) if float(m.group(0).replace(',', '')) == 目]
    for w, n in 小數詞.items():
        if n == 目:
            out += [(m.start(), m.end()) for m in re.finditer('(?<![\\w-])' + w + '(?![\\w-])', 句, re.I)]
    return sorted(out)

def 找詞(句, 詞):
    詞 = str(詞).strip()
    if not 詞 or not re.fullmatch("[A-Za-z][A-Za-z' -]*", 詞):
        return []
    e = re.escape(詞)
    複 = e[:-1] + 'ies' if 詞.endswith('y') and len(詞) > 2 else None
    pat = '(?<![\\w-])(?:(%s)|(%s(?:es|s)%s))(?![\\w-])' % (e, e, '|' + 複 if 複 else '')
    return [(m.start(), m.end(), m.group(2) is not None) for m in re.finditer(pat, 句, re.I)]

def _複(詞):
    return 詞[:-1] + 'ies' if 詞.endswith('y') and len(詞) > 2 and (詞[-2] not in 'aeiou') else 詞 + ('es' if 詞.endswith(('x', 'ch', 'sh', 's')) else 's')

def 換一格(句, 舊, 新):
    if 是數(舊) and 是數(新):
        位 = 找數(句, 舊)
        if len(位) != 1:
            return (None, f'數 {舊} 在句子裡有 {len(位)} 處')
        a, b = 位[0]
        return (句[:a] + 新.lstrip('+-') + 句[b:], None)
    if isinstance(舊, str) and isinstance(新, str) and (not 是數(舊)) and (not 是數(新)):
        位 = 找詞(句, 舊)
        if len(位) != 1:
            return (None, f'詞 {舊} 在句子裡有 {len(位)} 處')
        a, b, 複 = 位[0]
        w = _複(新) if 複 else 新
        if 句[a].isupper():
            w = w[:1].upper() + w[1:]
        return (句[:a] + w + 句[b:], None)
    return (None, '這一格不是單純的數或詞')

def _葉(x, 路=()):
    if isinstance(x, dict):
        for k, q in enumerate(x.get('參數', [])):
            yield from _葉(q, 路 + (k,))
    elif isinstance(x, list):
        for k, q in enumerate(x):
            yield from _葉(q, 路 + (k,))
    else:
        yield (路, x)

def 換卡(parsed, 換):
    新 = copy.deepcopy(parsed)
    記 = []
    for s in 新:
        動 = []

        def 走(x):
            if isinstance(x, dict):
                x['參數'] = [走(q) for q in x.get('參數', [])]
                return x
            if isinstance(x, list):
                return [走(q) for q in x]
            鍵 = x.lstrip('+') if isinstance(x, str) else x
            負 = isinstance(鍵, str) and 鍵.startswith('-') and 是數(鍵)
            k = 鍵[1:] if 負 else 鍵
            if isinstance(k, str) and k in 換:
                動.append((k, 換[k]))
                return ('-' if 負 else '') + 換[k]
            return x
        走(s)
        記.append(動)
    return (新, 記)

def 換說(parsed, 換, 句子們=None):
    新, 記 = 換卡(parsed, 換)
    句 = {}
    for s in parsed:
        if s.get('句號') is not None and s.get('原文'):
            句.setdefault(s['句號'], s['原文'])
    if 句子們:
        for n, t in enumerate(句子們, 1):
            句.setdefault(n, t)
    沒, 做過 = ([], set())
    for s, 動 in zip(parsed, 記):
        n = s.get('句號')
        for 舊, 新值 in 動:
            if (n, 舊) in 做過 or n not in 句:
                continue
            做過.add((n, 舊))
            r, 為 = 換一格(句[n], 舊, 新值)
            if r is None:
                沒.append((n, 舊, 為))
            else:
                句[n] = r
    for s in 新:
        if s.get('句號') in 句:
            s['原文'] = 句[s['句號']]
    return {'卡': 新, '題目': ' '.join((句[n] for n in sorted(句))) if 句子們 else None, '沒換成': 沒}

def 可換的數(parsed, 不換概念=('預設值', '換算', '題內單位')):
    好, 壞 = (set(), set())
    for s in parsed:
        for _, v in _葉(s):
            if not 是數(v) or '.' in v:
                continue
            k = v.lstrip('+-')
            if s.get('概念') in 不換概念 or len(找數(s.get('原文') or '', k)) != 1:
                壞.add(k)
            else:
                好.add(k)
    return 好 - 壞
_換算常識 = [(60, 'second', 'minute'), (60, 'minute', 'hour'), (24, 'hour', 'day'), (7, 'day', 'week'), (30, 'day', 'month'), (31, 'day', 'month'), (28, 'day', 'month'), (12, 'month', 'year'), (52, 'week', 'year'), (365, 'day', 'year'), (366, 'day', 'year'), (4, 'week', 'month'), (12, 'inch', 'f(?:oo|ee)t'), (3, 'f(?:oo|ee)t', 'yard'), (5280, 'f(?:oo|ee)t', 'mile'), (16, 'ounce', 'pound'), (2000, 'pound', 'ton'), (128, 'ounce', 'gallon'), (4, 'quart', 'gallon'), (2, 'pint', 'quart'), (2, 'cup', 'pint'), (8, 'ounce', 'cup'), (100, 'cent', 'dollar'), (25, 'cent', 'quarter'), (10, 'cent', 'dime'), (5, 'cent', 'nickel'), (1000, 'gram', 'kilogram|kg'), (1000, 'meter', 'kilometer|km'), (100, 'centimeter|cm', 'meter'), (10, 'millimeter|mm', 'centimeter|cm'), (1000, 'milliliter|ml', 'liter|litre|L'), (12, '\\w+', 'dozen'), (2, '\\w+', 'pair'), (100, '\\w+', 'percent|%'), (360, 'degree', 'circle'), (180, 'degree', 'triangle')]

def 鎖住的數(題文):
    鎖 = {}
    for 句 in re.split('(?<=[.?!)])\\s+', 題文):
        for n, a, b in _換算常識:
            if re.search(f'\\b(?:{a})s?\\b', 句, re.I) and re.search(f'(?:\\b(?:{b})s?\\b|{b}(?=\\W|$))' if b != 'percent|%' else '%|\\bpercent', 句, re.I) and 找數(句, str(n)):
                鎖[str(n)] = f'常識換算（{句.strip()[:50]}）'
    if re.search('\\b100\\s*(?:%|percent)', 題文):
        鎖['100'] = '百分比上限'
    for m in re.finditer('\\d[\\d,.]*(?:\\s*,\\s*\\d[\\d,.]*)*,?\\s+and\\s+\\d[\\d,.]*', 題文):
        k = len(re.findall('\\d[\\d,.]*', m.group(0)))
        if k >= 2 and 找數(題文.replace(m.group(0), ' '), str(k)):
            鎖[str(k)] = f'列舉的項數（{m.group(0)[:40]}）'
    return 鎖
_有上限的詞 = 'charg|batter|full|fill|capacity|complet|finish|progress|done|loaded|download|upload|tank|discount|off\\\\b|sale|chance|probab|attendance|humidity|score|grade|correct|accura'

def 先驗題(原題, 新題):
    壞 = []

    def 百(文):
        out = []
        for 句 in re.split('(?<=[.?!)])\\s+', 文):
            for m in re.finditer('(\\d[\\d,]*(?:\\.\\d+)?)\\s*(?:%|percent)', 句):
                後 = 句[m.end():m.end() + 40].lower()
                比較 = re.match('\\s*(?:as (?:many|much)|more|less|fewer|of (?:what|the (?:number|amount))|faster|slower|longer|higher|bigger|larger|taller|heavier)', 後) is not None
                out.append((float(m.group(1).replace(',', '')), not 比較 and re.search(_有上限的詞, 句, re.I) is not None))
        return out
    舊上限 = [v for v, 限 in 百(原題) if 限]
    for v, 限 in 百(新題):
        if 限 and v > 100 and (not 舊上限 or max(舊上限) <= 100):
            壞.append(f'有上限的百分比超過 100：{v:g}%')
            break
    for v, why in 鎖住的數(原題).items():
        if len(找數(新題, v)) < len(找數(原題, v)):
            壞.append(f'鎖住的數 {v} 被改了：{why}')
    return 壞
