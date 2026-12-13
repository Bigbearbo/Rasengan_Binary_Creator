# -*- coding: utf-8 -*-
import re
import sys as _sys
from . import 概念庫 as 庫
_持有兜底 = '--不要正規句持有兜底修' in _sys.argv
_量度單位 = {'hour', 'minute', 'second', 'day', 'week', 'month', 'year', 'mile', 'kilometer', 'km', 'meter', 'foot', 'feet', 'yard', 'inch', 'lap', 'trip', 'page', 'time', 'step'}
名 = "(?:(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir) )?[A-Za-z][A-Za-z'’.-]*(?: [A-Za-z][A-Za-z'’-]*){0,3}?"
物 = '[a-z][a-z-]*(?: [a-z][a-z-]*){0,2}?'
數 = '(?:\\d+/\\d+|\\$?\\d[\\d,]*(?:\\.\\d+)?%?)'

def _名(x):
    return re.sub('^(?:the|an?|his|her|their) ', '', x.strip(), flags=re.I).lower()

def _物(x):
    from .詞形 import 詞組單數
    return 詞組單數(x)

def _數(x):
    x = x.replace(',', '').replace('$', '')
    return f'{x[:-1]}/100' if x.endswith('%') else x

def 量(text, 主體=None, 物名=None, 具=None):
    t = text.strip()
    if re.fullmatch(數, t):
        return _數(t)
    m = re.fullmatch(f"({數}) of ({名})['’]s? ({物})", t)
    if m:
        誰, 什麼 = (_名(m.group(2)), _物(m.group(3)))
        if 主體 is not None and 誰 == 主體 and (物名 is None or 什麼 == 物名):
            return {'概念': '比例份', '參數': ['現在', '？', _數(m.group(1))]}
        return {'概念': '乘', '參數': [_數(m.group(1)), {'概念': '擁有', '參數': [誰, 什麼, '？', '現在']}]}
    m = re.fullmatch(f'(?:({數}) (?:of|times) )?the ([a-z0-9][a-z0-9 -]*)', t)
    if m and 具 and (m.group(2).strip() in 具):
        q = m.group(2).strip()
        ref = {'概念': '擁有', '參數': [q, 具[q], '？', '—']}
        return ref if not m.group(1) else {'概念': '乘', '參數': [_數(m.group(1)), ref]}
    return None

def _動詞(上位們):
    return '|'.join(sorted({re.escape(w) for c, r in 庫.庫.items() if r['上位'] in 上位們 for w in r['說法']['en']}, key=len, reverse=True))
_數字詞 = {w: str(i) for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_數字詞.update({'thirty': '30', 'forty': '40', 'fifty': '50', 'sixty': '60', 'a dozen': '12'})

def _降級(s, 景, 具=()):
    s = re.sub('(?<![Tt]he )\\b(' + '|'.join(_數字詞) + ')\\b(?! of the\\b)', lambda k: _數字詞[k.group(1).lower()], s, flags=re.I) if not s.startswith('One ') else s
    s = re.sub('\\$(\\d[\\d,]*(?:\\.\\d+)?)', '\\1 dollars', s)
    s = re.sub('^How much money\\b', 'How many dollars', s)
    s = re.sub('\\btwice as\\b', '2 times as', s)
    s = re.sub('\\bhalf as\\b', '1/2 times as', s)
    s = re.sub('\\btwice the\\b', '2 times the', s)
    s = re.sub('\\bhalf of\\b', '1/2 of', s)
    s = re.sub('\\b(?:gives?|gave) away\\b', 'loses', s)
    s = re.sub('\\b(?:trips? to and from|back and forth trips?|round-trips?)\\b', lambda k: 'round trips' if 's' in k.group(0)[-6:] or k.group(0).startswith('trips') else 'round trip', s)
    s = re.sub(f'^(.+?) (?:gives?|gave|sends?|sent|pays?|paid) ([A-Z][\\w.]*(?: [A-Z][\\w.]*)*) ({數}) ({物})$', '\\1 gives \\3 \\4 to \\2', s)
    s = re.sub(f'^(.+? [a-z]+ {數}) more ({物})$', '\\1 \\2', s)
    if 景.get('主') and re.match('(?:He|She|They|It) ', s):
        s = re.sub('^(?:He|She|They|It)\\b', 景['主'], s)
    m = re.match('((?:[Tt]he )?[A-Z][\\w.]*(?: [A-Z][\\w.]*)*) ', s)
    if m and (not s.startswith(('How ', 'What ', 'Each ', 'One ', 'There '))):
        s = re.sub(f' of (?:his|her|their|its|the) ({物})$', lambda k: k.group(0) if k.group(1) in 具 else f" of {m.group(1)}'s {k.group(1)}", s)
    return s

def 讀一句(句, 句號=None, 原文=None, 具=None, 景=None):
    具 = 具 or {}
    景 = 景 if 景 is not None else {}
    for k in ('有', '花', '分', '每', '價'):
        景.setdefault(k, {})
    景.setdefault('買', set())
    景.setdefault('出', set())
    s = _降級(句.strip().rstrip('.?!').strip(), 景, 具)
    行 = lambda c, *p: {'概念': c, '參數': list(p), '句號': 句號, '原文': 原文 if 原文 is not None else 句, '出處': '正規句', '正規句': 句}
    Q = lambda node: 行('問題', node)
    H = lambda a, x, t='現在': {'概念': '擁有', '參數': [_名(a), _物(x), '？', t]}
    具文 = f"(?:{數} (?:of|times) )?the (?:{'|'.join(sorted(map(re.escape, 具), key=len, reverse=True))})" if 具 else '(?!x)x'
    量文 = f"(?:{數}(?: of {名}['’]s? {物})?)"
    具物 = lambda t: next((具[q] for q in sorted(具, key=len, reverse=True) if t.strip().endswith('the ' + q)), None)
    有 = lambda x: 景['有'].get(_物(x), [])
    if 具:
        具名 = '|'.join(sorted(map(re.escape, 具), key=len, reverse=True))
        參 = lambda q: {'概念': '擁有', '參數': [q, 具[q], '？', '—']}
        if (m := re.fullmatch(f'[Tt]he ({具名}) (?:is|are|was|were|has|have) ({數}) ((?!of |times ){物})', s)):
            return [行('擁有', m.group(1), 具[m.group(1)], _數(m.group(2)), '—')]
        if (m := re.fullmatch(f'[Tt]he ({具名}) (?:is|are|was|were) ({數}) (of|times) the ({具名})', s)):
            return [行('擁有', m.group(1), 具[m.group(1)], {'概念': '乘', '參數': [_數(m.group(2)), 參(m.group(4))]}, '—')]
        if (m := re.fullmatch(f'[Tt]he ({具名}) (?:has|have|had) ({數}) (more|fewer|less) ({物}) than the ({具名})', s)):
            v = _數(m.group(2))
            return [行('擁有', m.group(1), 具[m.group(1)], {'概念': '加' if m.group(3) == 'more' else '減', '參數': [參(m.group(5)), v]}, '—')]
        元 = f'(?:the (?:{具名})|{數})'
        if (m := re.fullmatch(f'[Tt]he ({具名}) (?:is|are|was|were) ({元})((?: (?:plus|minus|times|divided by) {元})+)(?: {物})?', s)):
            值 = lambda t: 參(t[4:]) if t.startswith('the ') else _數(t)
            式 = 值(m.group(2))
            for op, q in re.findall(f' (plus|minus|times|divided by) ({元})', m.group(3)):
                式 = {'概念': {'plus': '加', 'minus': '減', 'times': '乘', 'divided by': '除'}[op], '參數': [式, 值(q)]}
            return [行('擁有', m.group(1), 具[m.group(1)], 式, '—')]
        if (m := re.fullmatch(f'[Tt]he ({具名}) (?:is|are|was|were) the ({具名}) (up to|above) ({數})', s)):
            return [行('擁有', m.group(1), 具[m.group(1)], {'概念': '門檻內' if m.group(3) == 'up to' else '超過', '參數': [參(m.group(2)), _數(m.group(4))]}, '—')]
        if (m := re.fullmatch(f'What (?:percent|percentage) of the ({具名}) (?:is|are) the ({具名})', s)):
            return [Q({'概念': '乘', '參數': [{'概念': '除', '參數': [參(m.group(2)), 參(m.group(1))]}, '100']})]
        if (m := re.fullmatch(f'(?:What is|How (?:many|much)(?: {物})? (?:is|are)) the ({具名})', s)):
            return [Q(參(m.group(1)))]
    if re.fullmatch(f'Not needed: {數}(?: {物})?', s):
        return []
    if (m := re.fullmatch(f'[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are) an unknown (?:number|amount) of ({物})', s)):
        return []
    if (m := re.fullmatch(f'(?:One|Each|An?) ({物}) costs? an unknown price', s)):
        景['價'][_物(m.group(1))] = '？'
        return []
    if (m := re.fullmatch(f'({名}) (?:pays?|paid|spends?|spent) ({數}) dollars? (?:in all|in total|altogether)', s)):
        if _名(m.group(1)) in 景['買']:
            return [行('方程', {'概念': '成本', '參數': [_名(m.group(1))]}, _數(m.group(2)))]
    if (m := re.fullmatch(f'How much (?:does|do|did) (?:one|1|each|an?) ({物}) cost', s)):
        if _物(m.group(1)) in 景['價']:
            return [Q({'概念': '單價', '參數': [_物(m.group(1)), '？']})]
    if (m := re.fullmatch(f"The ratio of ({名})['’]s? ({物}) to ({名})['’]s? ({物}) is ({數})(?: to |:)({數})", s)):
        if _物(m.group(2)) == _物(m.group(4)):
            return [行('比例', [_名(m.group(1)), _名(m.group(3))], [_數(m.group(5)), _數(m.group(6))], _物(m.group(2)))]
    if (m := re.fullmatch(f'({名}) and ({名}) have ({數}) ({物}) (?:in total|in all|together|altogether)', s)):
        x = m.group(4)
        return [行('方程', {'概念': '加', '參數': [H(m.group(1), x, '—'), H(m.group(2), x, '—')]}, _數(m.group(3)))]
    if (m := re.fullmatch(f'How old (?:is|are|was) ({名})', s)):
        return [Q(H(m.group(1), 'age'))]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) (?:does|do|did|will) ({名}) need', s)):
        if _物(m.group(1)) in 景['每']:
            x, n = 景['每'][_物(m.group(1))]
            return [Q({'概念': '除', '參數': [H(m.group(2), x), n]})]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) (?:does|do|did|will) ({名}) (?:spend|pay|use|eat|lose)(?: (?:in total|in all|altogether))?', s)):
        a, x = (_名(m.group(2)), _物(m.group(1)))
        if 景['花'].get((a, x)):
            hs = [H(y, x, '—') for y in 景['花'][a, x]]
            return [Q(hs[0] if len(hs) == 1 else {'概念': '加', '參數': hs})]
        if a in 景['買']:
            return [Q({'概念': '成本', '參數': [a]})]
        if a in 有(x):
            return [Q({'概念': '遺失', '參數': [a, x, '？']})]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) (?:are|is|were|was) (?:there|left)(?: (?:now|in total|in all))?', s)):
        x = _物(m.group(1))
        for X, 部 in 景['分'].items():
            if x in 部:
                return [Q(H(x, X, '—'))]
        hs = 有(x)
        a = hs[0] if len(hs) == 1 else 景.get('主') if 景.get('主') in hs else None
        return [Q(H(a, x))] if a else None
    if (m := re.fullmatch(f'How (?:many|much) ({物}) do they have(?: (?:in total|in all|together|altogether))?', s)):
        hs = 有(m.group(1))
        return [Q({'概念': '加', '參數': [H(a, m.group(1)) for a in hs]})] if len(hs) >= 2 else None
    if (m := re.fullmatch(f'How (?:many|much) ({物}) (?:does|do|did|will) ({名}) have(?: (?:now|left|in the end|in total|in all))?', s)):
        if _名(m.group(2)) not in 有(m.group(1)) and _物(m.group(1)) in 景['出']:
            return [Q({'概念': '產出', '參數': [_名(m.group(2)), _物(m.group(1)), '全部']})]
    if (m := re.fullmatch(f'There (?:are|is|were|was) ({數}) ({物})', s)):
        return [行('擁有', 'there', _物(m.group(2)), _數(m.group(1)), '—')]
    if (m := re.fullmatch(f'({數}) of the ({物}) (?:are|is|were|was) ({物})', s)):
        return [行('擁有', _物(m.group(3)), _物(m.group(2)), _數(m.group(1)), '—')]
    if (m := re.fullmatch(f'The rest (?:are|is|were|was) ({物})', s)):
        if 景['分']:
            X, 部 = list(景['分'].items())[-1]
            整 = [a for a in 景['有'].get(X, []) if a not in 部]
            if len(整) == 1:
                return [行('擁有', _物(m.group(1)), X, {'概念': '減', '參數': [H(整[0], X, '—')] + [H(y, X, '—') for y in 部]}, '—')]
        return None
    if (m := re.fullmatch(f'({名}) (?:is|are|was) ({數}) years? old', s)):
        return [行('擁有', _名(m.group(1)), 'age', _數(m.group(2)), '—')]
    if (m := re.fullmatch(f'({名}) (?:is|are|was) ({數}) years? (older|younger) than ({名})', s)):
        return [行('比較差', _名(m.group(1)), _名(m.group(4)), 'age', _數(m.group(2)) if m.group(3) == 'older' else '-' + _數(m.group(2)))]
    if (m := re.fullmatch(f'({名}) (?:is|are|was) ({數}) times as old as ({名})', s)):
        return [行('比較倍', _名(m.group(1)), _名(m.group(3)), 'age', _數(m.group(2)))]
    if (m := re.fullmatch(f'({名}) (?:has|have|had) ({數}) (more|fewer|less) ({物}) than ({數}) times the number of ({物}) ({名}) (?:has|have|had)', s)):
        if _物(m.group(4)) == _物(m.group(6)):
            k = {'概念': '乘', '參數': [_數(m.group(5)), H(m.group(7), m.group(4))]}
            return [行('擁有', _名(m.group(1)), _物(m.group(4)), {'概念': '加' if m.group(3) == 'more' else '減', '參數': [k, _數(m.group(2))]}, '—')]
    if (m := re.fullmatch(f'({名}) (?:spends?|spent|uses?|used) ({數}) ({物}) on ({物})', s)):
        return [行('擁有', _名(m.group(1)) + '：' + _物(m.group(4)), _物(m.group(3)), _數(m.group(2)), '—')]
    if (m := re.fullmatch(f'({名}) (?:buys?|bought) ({數}) ({物})', s)):
        if _物(m.group(3)) in 景['價']:
            return [行('購買', _名(m.group(1)), _物(m.group(3)), _數(m.group(2)), '？' if 景['價'][_物(m.group(3))] == '？' else {'概念': '單價', '參數': [_物(m.group(3)), '？']})]
    if (m := re.fullmatch(f'How (?:many|much) more ({物}) does ({名}) need to have ({量文}|{具文})(?: {物})?', s)):
        v = 量(m.group(3), 具=具)
        return [Q({'概念': '減', '參數': [v, H(m.group(2), m.group(1))]})] if v is not None else None
    if (m := re.fullmatch(f'How (?:many|much) more ({物}) does ({名}) have than ({名})', s)):
        return [Q({'概念': '減', '參數': [H(m.group(2), m.group(1)), H(m.group(3), m.group(1))]})]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) do ({名}(?:, {名})*,? and {名}) have (?:in total|in all|together|altogether)', s)):
        誰 = [x for x in re.split(',? and |, ', m.group(2)) if x]
        return [Q({'概念': '加', '參數': [H(a, m.group(1)) for a in 誰]})]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) (?:does|do|did|will) ({名}) [a-z]+ (?:in all|in total|altogether)', s)):
        return [Q({'概念': '產出', '參數': [_名(m.group(2)), _物(m.group(1)), '全部']})]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) does ({名}) (?:make|do|write|earn|produce|get|need|pay|spend|use|travel|work|read|run|walk|save|sell|bake|collect)(?: (?:in all|in total|altogether))?', s)):
        return [Q({'概念': '產出', '參數': [_名(m.group(2)), _物(m.group(1)), '全部']})]
    if (m := re.fullmatch(f'How (?:many|much) ({物}) (?:does|do|did|will) ({名}) have(?: (?:now|left|in the end))?', s)):
        return [Q(H(m.group(2), m.group(1)))]
    if s.lower().startswith(('how ', 'what ')):
        return None
    if (m := re.fullmatch(f'(?:One|Each|An?) ({物}) costs? ({數})(?: dollars?| cents?)?', s)):
        return [行('單價', _物(m.group(1)), _數(m.group(2)))]
    if (m := re.fullmatch(f'Each ({物}) (?:has|have|holds?|contains?|costs?|takes?|needs?|gets?) ({數}) ({物})', s)):
        return [行('每組', _物(m.group(1)), _物(m.group(3)), _數(m.group(2)))]
    if (m := re.fullmatch(f'({名}) (?:[a-z]+s?) ({數}) ({物}) (?:per|each|every|an?) ({物})', s)):
        return [行('速率', _名(m.group(1)), _物(m.group(3)), _數(m.group(2)), _物(m.group(4)))]
    if (m := re.fullmatch(f'({名}) (?:has|have|had) ({數}) times as (?:many|much) ({物}) as ({名})', s)):
        return [行('比較倍', _名(m.group(1)), _名(m.group(4)), _物(m.group(3)), _數(m.group(2)))]
    if (m := re.fullmatch(f'({名}) (?:has|have|had) (\\d+(?:\\.\\d+)?)% (more|fewer|less) ({物}) than ({名})', s)):
        k = 100 + float(m.group(2)) if m.group(3) == 'more' else 100 - float(m.group(2))
        return [行('比較倍', _名(m.group(1)), _名(m.group(5)), _物(m.group(4)), f'{k:g}/100')]
    if (m := re.fullmatch(f'({名}) (?:has|have|had) ({數}) (more|fewer|less) ({物}) than ({名})', s)):
        v = _數(m.group(2))
        return [行('比較差', _名(m.group(1)), _名(m.group(5)), _物(m.group(4)), v if m.group(3) == 'more' else '-' + v)]
    if (m := re.fullmatch(f"({名}) (?:{_動詞(('流出',))}) ({數}) of ({名})['’]s? ({物}) to ({名})", s)):
        a, x = (_名(m.group(1)), _物(m.group(4)))
        v = 量(f"{m.group(2)} of {m.group(3)}'s {m.group(4)}", a, x)
        return [行('移轉', a, _名(m.group(5)), x, v)] if v is not None else None
    if (m := re.fullmatch(f"({名}) (?:{_動詞(('流出',))}) ({具文}) to ({名})", s)):
        return [行('移轉', _名(m.group(1)), _名(m.group(3)), 具物(m.group(2)), 量(m.group(2), 具=具))]
    if (m := re.fullmatch(f"({名}) (?:{_動詞(('流出',))}) ({數}) ({物}) to ({名})", s)):
        return [行('移轉', _名(m.group(1)), _名(m.group(4)), _物(m.group(3)), _數(m.group(2)))]
    if (m := re.fullmatch(f"({名}) (?:{_動詞(('持有',))}|is|are|was|were) ({具文})", s)):
        return [行('擁有', _名(m.group(1)), 具物(m.group(2)), 量(m.group(2), 具=具), '—')]
    if (m := re.fullmatch(f"({名}) (?:{_動詞(('持有',))}|is|are|was|were) ({數}) ({物})", s)):
        return [行('擁有', _名(m.group(1)), _物(m.group(3)), _數(m.group(2)), '—')]
    if (m := re.fullmatch(f"({名}) (?:{_動詞(('持有',))}|is|are|was|were) ({數} of {名}['’]s? {物})", s)):
        v = 量(m.group(2))
        x = _物(re.search(f"['’]s? ({物})$", m.group(2)).group(1))
        return [行('擁有', _名(m.group(1)), x, v, '—')] if v is not None else None
    for 上位們, 號 in ((('流入',), ''), (('流出', '變狀態'), '-')):
        if (m := re.fullmatch(f"({名}) (?:{_動詞(上位們)}|{('gains?|adds?' if not 號 else 'removes?|drops?')}) ({數}) ({物}) (?:per|each|every|an?) ({物}) for ({數}) ({物})", s)):
            if _物(m.group(4)) == _物(m.group(6)):
                v = {'概念': '乘', '參數': [_數(m.group(2)), _數(m.group(5))]}
                return [行('變化', _名(m.group(1)), _物(m.group(3)), {'概念': '負', '參數': [v]} if 號 else v, '—')]
        動 = f"(?:{_動詞(上位們)}|{('gains?|adds?' if not 號 else 'removes?|drops?')})"
        a = x = v = None
        if (m := re.fullmatch(f"({名}) {動} ({數}) of ({名})['’]s? ({物})", s)):
            a, x = (_名(m.group(1)), _物(m.group(4)))
            v = 量(f"{m.group(2)} of {m.group(3)}'s {m.group(4)}", a, x)
        elif (m := re.fullmatch(f'({名}) {動} ({具文})', s)):
            a, x, v = (_名(m.group(1)), 具物(m.group(2)), 量(m.group(2), 具=具))
        elif (m := re.fullmatch(f'({名}) {動} ({數}) ({物})', s)):
            a, x, v = (_名(m.group(1)), _物(m.group(3)), _數(m.group(2)))
        if v is not None:
            return [行('變化', a, x, ({'概念': '負', '參數': [v]} if isinstance(v, dict) else '-' + v) if 號 else v, '—')]
    if (m := re.fullmatch(f'({名}) [a-z]+(?: for)? ({數}) ({物})', s)) and (_持有兜底 or _物(m.group(3)).split()[-1] in _量度單位):
        return [行('擁有', _名(m.group(1)), _物(m.group(3)), _數(m.group(2)), '—')]
    return None
from . import 詞表 as _W
_起詞 = _W.起詞_正規句
_今詞 = _W.今詞_正規句

def 讀(句們, 原文們=None, 改動們=None):
    列 = [x if isinstance(x, (tuple, list)) else (k, x) for k, x in enumerate(句們, 1)]
    具 = {}
    列 = [(n, re.sub('^\\s*\\(?[Cc]ommon knowledge\\)?:\\s*', '', 句), bool(re.match('^\\s*\\(?[Cc]ommon knowledge', 句))) for n, 句 in 列]
    列 = [(n, re.sub('^(?:An?|One|1) (?=[a-z]+ (?:has|have) )', 'Each ', 句) if 常 else 句, 常) for n, 句, 常 in 列]
    每記 = []

    def 順(句):
        if not re.match('\\s*[Tt]he ', 句):
            每記.append(None)
        if re.match('\\s*[Tt]he ', 句):
            句 = re.sub('\\b(is|are|was|were) (' + '|'.join(_數字詞) + ')\\b', lambda m: f'{m.group(1)} {_數字詞[m.group(2).lower()]}', 句)
            句 = re.sub('\\b(is|are|was|were) twice the\\b', '\\1 2 times the', 句)
            句 = re.sub('\\b(is|are|was|were) half (?:of )?the\\b', '\\1 1/2 of the', 句)
            m = re.match(f'^(\\s*[Tt]he [a-z0-9][a-z0-9 -]*? (?:is|are|was|were) {數} [a-z-]+(?: [a-z-]+)?) (?:per|for each|each|a|an|every) ([a-z-]+)(\\s*\\.?\\s*)$', 句)
            if m:
                每記.append(_物(m.group(2)))
                句 = m.group(1) + m.group(3)
            else:
                每記.append(None)
        return 句
    列 = [(n, 順(句), 常) for n, 句, 常 in 列]
    for _ in range(3):
        for n, 句, _常 in 列:
            t = 句.strip().rstrip('.').strip()
            m = re.fullmatch(f'[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are|was|were|has|have) (?:{數}) (?:(?:more|fewer|less) )?((?!of |times ){物})(?: than .+| as .+)?', t) or re.fullmatch(f'[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are|was|were|has|have) (?:{數}) times as (?:many|much) ({物}) as .+', t)
            m = m or re.fullmatch(f'[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are) an unknown (?:number|amount) of ({物})', t)
            if m:
                具.setdefault(m.group(1).strip(), _物(m.group(2)))
            m = re.fullmatch(f'[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are|was|were) ((?:the [a-z0-9][a-z0-9 -]*?|{數})(?: (?:plus|minus|times|divided by) (?:the [a-z0-9][a-z0-9 -]*?|{數}))+?)(?: ({物}))?', t)
            if m and m.group(1).strip() not in 具:
                名們 = [q for q in re.findall('the ([a-z0-9][a-z0-9 -]*?)(?= (?:plus|minus|times|divided by) |$| [a-z-]+$)', m.group(2)) if q in 具]
                if m.group(3) and (not m.group(2).rstrip().endswith(m.group(3))) and (m.group(3) not in 具):
                    具[m.group(1).strip()] = _物(m.group(3))
                elif 名們:
                    具[m.group(1).strip()] = 具[名們[0]]
            for q in sorted(具, key=len, reverse=True):
                m = re.fullmatch(f'[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are|was|were|has|have) (?:{數} (?:of|times) )?the {re.escape(q)}(?: (?:plus|minus|times|divided by) the .+| (?:up to|above) {數})?', t)
                if m:
                    具.setdefault(m.group(1).strip(), 具[q])
    卡, 景 = ([], {})
    for 第, (n, 句, 常) in enumerate(列):
        r = 讀一句(句, n, (原文們 or {}).get(n), 具, 景)
        if r and 第 < len(每記) and 每記[第]:
            for x in r:
                if x['概念'] == '擁有':
                    x['每'] = 每記[第]
                    x['關係'] = '單價' if x['參數'][1] in ('dollar', 'cent', 'usd', 'euro', 'pound', 'yen') else '速率'
        改 = (改動們[第] if 改動們 and 第 < len(改動們) else None) or []
        if r and 改:
            時態 = next((c.get('原時態') for c in 改 if isinstance(c, dict) and c.get('原時態')), None)
            範圍 = [c['範圍'] for c in 改 if isinstance(c, dict) and c.get('範圍')]
            點 = '起' if any((w in str(g).lower() for g in 範圍 for w in _起詞)) else '現在' if any((str(g).lower().strip() in _今詞 for g in 範圍)) else None
            for x in r:
                if 時態:
                    x['原時態'] = 時態
                if 範圍:
                    x['範圍'] = list(範圍)
                if 點 and x['概念'] == '擁有' and (len(x['參數']) >= 4) and (x['參數'][3] == '—') and isinstance(x['參數'][2], str) and (x['參數'][0] not in 具):
                    x['參數'][3] = 點
        for x in r or []:
            if x['概念'] == '擁有' and x['參數'][0] in 具:
                x['參數'][1] = 具[x['參數'][0]]
        for x in r or []:
            q = x['參數']
            if x['概念'] == '擁有' and q[0] in 具:
                if q[0] in 景.setdefault('定', set()):
                    x['概念'], x['參數'] = ('方程', [{'概念': '擁有', '參數': [q[0], q[1], '？', '—']}, q[2]])
                景['定'].add(q[0])
        補 = []
        for x in r or []:
            q = x['參數']
            if x['概念'] == '變化' and isinstance(q[2], (str, dict)) and (q[0] not in 景.get('有', {}).get(q[1], [])):
                源 = [(y, n_) for y, (x_, n_) in 景.get('每', {}).items() if x_ == q[1] and q[0] in 景.get('有', {}).get(y, [])]
                if len(源) == 1:
                    補.append({'概念': '擁有', '參數': [q[0], q[1], {'概念': '乘', '參數': [{'概念': '擁有', '參數': [q[0], 源[0][0], '？', '—']}, 源[0][1]]}, '—'], '句號': x.get('句號'), '原文': x.get('原文'), '出處': '正規句', '已確認': True})
                    景['有'].setdefault(q[1], []).append(q[0])
        if 補:
            r[:0] = 補
        for x in r or []:
            q = x['參數']
            if x['概念'] == '變化' and isinstance(q[2], str) and (not q[2].startswith('-')) and (q[0] not in 景.get('有', {}).get(q[1], [])):
                x['概念'] = '擁有'
        for x in list(r or []):
            for v in x['參數']:
                if isinstance(v, str) and v.endswith('round trip') and (v not in 景.setdefault('往返', set())):
                    景['往返'].add(v)
                    r.append({'概念': '每組', '參數': [v, v[:-len('round trip')] + 'trip', '2'], '句號': n, '原文': 句, '出處': '常識', '已確認': True})
        for x in r or []:
            c, q = (x['概念'], x['參數'])
            if c in ('擁有', '變化', '比較差', '比較倍') and isinstance(q[0], str):
                物名 = q[1] if c in ('擁有', '變化') else q[2]
                if '：' in q[0]:
                    景['花'].setdefault((q[0].split('：')[0], 物名), []).append(q[0])
                elif re.fullmatch(f'{數} of the .+', _降級(句.strip().rstrip('.'), 景)) or re.match('The rest ', 句.strip()):
                    景['分'].setdefault(物名, []).append(q[0])
                elif q[0] not in 景['有'].setdefault(物名, []):
                    景['有'][物名].append(q[0])
                if c != '擁有' or 物名 != 'age':
                    景['主'] = q[0] if '：' not in q[0] and q[0] != 'there' else 景.get('主')
            elif c == '移轉':
                for a in q[:2]:
                    if a not in 景['有'].setdefault(q[2], []):
                        景['有'][q[2]].append(a)
            elif c == '每組':
                景['每'][q[0]] = (q[1], q[2])
                景['出'].add(q[1])
            elif c == '速率':
                景['出'].add(q[1])
            elif c == '單價':
                景['價'][q[0]] = q[1]
            elif c == '購買':
                景['買'].add(q[0])
        if r and 常:
            r = [dict(x, 出處='常識', 已確認=True) for x in r]
        卡 += r if r is not None else [{'概念': '未讀', '參數': [句, '未讀：不是正規句的樣子'], '句號': n, '原文': 句}]
    return 卡

def 出處守門(句們, 題文):
    from .原句 import 找數, 數式
    from .轉換層 import _常用數, _分數詞換數
    文 = _分數詞換數(題文)
    文 = re.sub('(?<![\\d.])\\.(\\d)', '0.\\1', 文)
    列 = [x if isinstance(x, str) else x[1] for x in 句們]
    名們 = sorted({m.group(1) for 句 in 列 for m in [re.match('\\s*(?:\\(?[Cc]ommon knowledge\\)?:\\s*)?[Tt]he ([a-z0-9][a-z0-9 -]*?) (?:is|are|was|were|has|have) ', 句)] if m}, key=len, reverse=True)
    for 句 in 列:
        if re.match('\\s*\\(?[Cc]ommon knowledge', 句):
            continue
        for q in 名們:
            句 = re.sub(f'\\b[Tt]he {re.escape(q)}\\b', ' the Q ', 句)
        for m in 數式.finditer(re.sub('\\b\\d+(?:st|nd|rd|th)\\b', ' ', 句)):
            v = m.group(0).replace(',', '')
            if float(v) in _常用數 or 找數(文, v):
                continue
            return f'改寫裡的數 {m.group(0)} 題目裡找不到（自己先算了，或抄了別題？）'
    return None

def 漏數守門(句們, 題文):
    from .原句 import 找數, 數式
    from .轉換層 import _常用數
    列 = [x if isinstance(x, str) else x[1] for x in 句們]
    全 = re.sub('(?<![\\d.])\\.(\\d)', '0.\\1', ' '.join(列))
    文 = re.sub('(?<![\\d.])\\.(\\d)', '0.\\1', re.sub('\\b\\d+(?:st|nd|rd|th)\\b', ' ', 題文))
    for m in 數式.finditer(文):
        v = m.group(0).replace(',', '')
        if float(v) in _常用數 or 找數(全, v):
            continue
        return f'題目裡的 {m.group(0)} 沒寫進改寫（漏了條件？用不到請寫 Not needed: {m.group(0)}.）'
    return None

def 檢查(句們, 題文=None):
    from .原句 import 找數, 數式
    列 = [x if isinstance(x, str) else x[1] for x in 句們]
    醒 = []
    if 題文:
        全 = ' '.join(列)
        for m in 數式.finditer(題文):
            v = m.group(0)
            if not 找數(全, v) and (not 找數(全, str(float(v.replace(',', '')) / 100).rstrip('0').rstrip('.'))):
                醒.append(f'題目裡的 {v} 沒寫進改寫')
    具 = {}
    卡 = 讀(列)
    for s in 卡:
        if s['概念'] == '擁有' and isinstance(s['參數'][0], str):
            具[s['參數'][0]] = s['參數'][1]

    def 物們(x):
        if isinstance(x, dict) and x.get('概念') == '擁有':
            return {具.get(x['參數'][0], x['參數'][1])}
        return set()
    用過 = set()

    def 走(x):
        if isinstance(x, dict):
            if x.get('概念') == '擁有' and len(x['參數']) > 2 and (x['參數'][2] in ('？', '?')):
                用過.add(x['參數'][0])
            if x.get('概念') in ('加', '減'):
                種 = set().union(*[物們(y) for y in x['參數']])
                if len(種) > 1:
                    醒.append('加減的兩邊不是同一種東西：' + '、'.join(sorted(種)))
            for y in x.get('參數', []):
                走(y)
        elif isinstance(x, list):
            for y in x:
                走(y)
    for s in 卡:
        走({'概念': '_', '參數': [y for y in s['參數'][2 if s['概念'] == '擁有' else 0:]]})
    for s in 卡:
        if s['概念'] == '擁有' and isinstance(s['參數'][0], str) and (s['參數'][0] not in 用過) and (s.get('出處') != '常識'):
            醒.append(f"定義了沒用到：{s['參數'][0]}")
    return list(dict.fromkeys(醒))

def 樣子說明(寫法='事件'):
    if 寫法 == '列式':
        return 'Rewrite the problem as a list of named quantities, one per sentence. Use ONLY these sentence shapes and ONLY numbers from the problem:\n- The Q is N X.                               e.g. The ticket price is 40 dollars.\n- The Q is K times the Q1.   /   The Q is F of the Q1.      (K, F: a number, fraction or percent from the problem)\n- The Q is the Q1 plus the Q2.   /   minus   /   times   /   divided by      (you may chain: the Q1 minus the Q2 minus the Q3)\n- The Q has N more X than the Q1.   /   The Q has N fewer X than the Q1.   /   The Q has P% more X than the Q1.\n- The Q is the Q1 up to N.   /   The Q is the Q1 above N.      (the part within a limit / the part over a limit)\n- The Q is an unknown number of X.            (for something the problem does not give; saying the same Q twice makes an equation)\nEvery Q is a short lowercase name you choose (1-3 words), and every Q you use must be defined in some sentence.\nEnd with ONE question:  What is the Q?   or   What percent of the Q is the Q1?\nDo not calculate anything: every number you write must appear in the problem. If a fact everyone knows is needed, write it as: Common knowledge: The year length is 12 months.'
    return 'Rewrite the problem as simple sentences, one fact per sentence, using ONLY these sentence shapes and ONLY numbers and names from the problem:\n- A has N X.   /   There are N X.\n- A has K times as many X as B.   /   A has N more X than B.   /   A has N fewer X than B.   /   A has P% more X than B.\n- A gets N X.   /   A loses N X.   (you may use buys, earns, eats, spends, sells ...)   /   A loses N X per U for M U.\n- A gives N X to B.\n- Each C has N X.   /   A makes N X per U.   /   A makes N round trips.\n- Each X costs N dollars.   /   A buys N X.\n- N of the X are Y.   /   The rest are Z.\n- A is N years old.   /   A is N years older than B.\n- The ratio of A\'s X to B\'s X is M to N.   /   A and B have T X in total.\nN can be a number, a fraction, a percent, or "F of A\'s X".\nEnd with ONE question in one of these shapes:\n- How many X does A have?   /   How many X are left?\n- How many X do A and B have in total?\n- How many more X does A have than B?   /   How many more X does A need to have N?\n- How many X does A make in all?   /   How much money does A spend?   /   How old is A?\nDo not calculate anything. Do not add facts that are not in the problem; if a fact everyone knows is needed, write it as: Common knowledge: Each year has 52 weeks.'
_範例 = {'事件': [('Lee mows one lawn and charges $33. Last week he mowed 16 lawns and three customers each gave him a $10 tip. How many dollars did Lee earn mowing lawns last week?', 'Lee earns 33 dollars per lawn. Lee has 16 lawns. Lee earns 10 dollars per tip. Lee has 3 tips. How many dollars does Lee earn in all?'), ('A boxer weighs 97 kg at 4 months from a fight. He is on a diet that allows him to lose 3 kg per month until the day of the fight. How much will he weigh on the day of the fight?', 'The boxer has 97 kg. The boxer loses 3 kg per month for 4 months. How many kg does the boxer have?')], '列式': [("Ann's favorite store was having a summer clearance. For $75 she bought 5 pairs of shorts for $7 each and 2 pairs of shoes for $10 each. She also bought 4 tops, all at the same price. How much did each top cost?", 'The total paid is 75 dollars. The short price is 7 dollars. The short cost is 5 times the short price. The shoe price is 10 dollars. The shoe cost is 2 times the shoe price. The top cost is the total paid minus the short cost minus the shoe cost. The top price is an unknown number of dollars. The top cost is 4 times the top price. What is the top price?'), ('A concert ticket costs $40. Mr. Benson bought 12 tickets and received a 5% discount for every ticket bought that exceeds 10. How much did Mr. Benson pay in all?', 'The ticket price is 40 dollars. The ticket count is 12 tickets. The regular tickets is the ticket count up to 10. The extra tickets is the ticket count above 10. The discount is 5% of the ticket price. The discount price is the ticket price minus the discount. The regular cost is the regular tickets times the ticket price. The extra cost is the extra tickets times the discount price. The total cost is the regular cost plus the extra cost. What is the total cost?')]}

def 提示(題目, 寫法='事件'):
    例 = '\n\n'.join((f'Problem: {q}\nRewrite: {a}' for q, a in _範例[寫法]))
    return f'{樣子說明(寫法)}\n\n{例}\n\nProblem: {題目}\nRewrite:'

def 切句(文):
    文 = re.sub('^\\s*Rewrite:\\s*', '', 文.strip())
    文 = re.sub('\\b(Mr|Mrs|Ms|Dr|St)\\.', '\\1§', 文)
    return [x.strip().replace('§', '.') for x in re.findall('[^.?!\\n]+(?:\\.(?=\\d)[^.?!\\n]+)*[.?!]', 文) if x.strip()]
