# -*- coding: utf-8 -*-
import os, re
from fractions import Fraction
import 英文樣板_A1四十九 as C
import 英文樣板_A1五十一 as E
_我 = 'A1線第六十一任'
_ok = C._ok
_N = E._N

def 全關61():
    return os.environ.get('A1六十一') == '0'

def _拆問(q):
    t = E._正(q)
    句們 = C._句(t)
    if len(句們) < 1:
        return None
    問 = 句們[-1]
    陳 = 句們[:-1]
    if not 問.rstrip().endswith('?'):
        return None
    m = re.match('(?i)(?:if|after|when) (.+?),\\s*((?:then )?(?:how|what)\\b.+)$', 問)
    if m:
        陳, 問 = (陳 + [m.group(1)], m.group(2))
    m = re.match('(?i)((?:how|what)\\b.+?),? if (.+?)\\?$', 問)
    if m:
        陳, 問 = (陳 + [m.group(2)], m.group(1) + '?')
    m = re.match('(?i)(.+?), (how (?:many|much|far|long|old|tall)\\b.+)$', 問)
    if m and (not re.match('(?i)how\\b', 問)):
        陳, 問 = (陳 + [m.group(1)], m.group(2))
    if not re.match('(?i)(?:then )?(?:how|what)\\b', 問):
        return None
    陳 = [re.sub('^(?i:if|so|and|but|then|also)\\s+', '', s.strip()) for s in 陳]
    return (陳, 問.strip())
_單位 = {'inches', 'inch', 'feet', 'foot', 'meters', 'meter', 'centimeters', 'cm', 'miles', 'mile', 'kilometers', 'km', 'yards', 'yard', 'pounds', 'pound', 'lbs', 'lb', 'ounces', 'ounce', 'grams', 'gram', 'kilograms', 'kg', 'tons', 'ton', 'gallons', 'gallon', 'liters', 'liter', 'cups', 'cup', 'quarts', 'pints', 'minutes', 'minute', 'hours', 'hour', 'seconds', 'days', 'day', 'weeks', 'week', 'months', 'years', 'dollars', 'dollar', 'cents', 'cent', 'degrees', 'points', 'point', 'steps', 'square', 'acres', 'pages', 'page'}
_時名 = '(?:hours?|minutes?|seconds?|days?|weeks?|months?|years?)'
_禁陳 = "\\b(?:each|per|every|times|twice|double|triple|thrice|half|quarter|than|percent|out of|of them|of the|of her|of his|of their|left|remain(?:s|ed|ing)?|rest|except|instead|average|fewer|less|didn't|did not|don't|not|n't|no longer|ratio|equal(?:ly)?|split|divide[sd]?|share[sd]?|some|several|a few|how|[a-z]+ed up|o'clock|am|pm)\\b|%|:\\d|\\d+/\\d+|\\d+\\.\\d+"
_減 = {'lost', 'lose', 'loses', 'gave', 'give', 'gives', 'ate', 'eat', 'eats', 'spent', 'spend', 'spends', 'sold', 'sell', 'sells', 'used', 'use', 'uses', 'took', 'take', 'takes', 'broke', 'threw', 'donated', 'returned', 'paid', 'pay', 'pays', 'drank', 'lent', 'shared', 'sent', 'mailed', 'removed', 'deleted', 'cut', 'dropped', 'missed', 'subtract', 'subtracted', 'minus', 'away', 'off', 'out'}
_不規 = {'caught': 'catch', 'ate': 'eat', 'made': 'make', 'bought': 'buy', 'found': 'find', 'got': 'get', 'took': 'take', 'saw': 'see', 'met': 'meet', 'brought': 'bring', 'spent': 'spend', 'sold': 'sell', 'had': 'have', 'has': 'have', 'gave': 'give', 'ran': 'run', 'drove': 'drive', 'flew': 'fly', 'won': 'win', 'did': 'do', 'wrote': 'write', 'built': 'build', 'grew': 'grow', 'drew': 'draw', 'swam': 'swim', 'threw': 'throw', 'kept': 'keep', 'lost': 'lose', 'paid': 'pay', 'sent': 'send', 'spun': 'spin', 'sang': 'sing', 'rode': 'ride', 'fed': 'feed', 'read': 'read', 'picked': 'pick', 'baked': 'bake', 'planted': 'plant', 'collected': 'collect', 'gathered': 'gather', 'counted': 'count', 'received': 'receive', 'were': 'be', 'was': 'be', 'is': 'be', 'are': 'be', 'felt': 'feel', 'put': 'put', 'told': 'tell', 'taught': 'teach', 'dug': 'dig'}

def _詞幹(w):
    w = w.lower()
    if w in _不規:
        return _不規[w]
    for suf in ('ies', 'ied', 'ing', 'es', 'ed', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            b = w[:-len(suf)]
            if suf in ('ies', 'ied'):
                b += 'y'
            if len(b) >= 3 and b[-1] == b[-2] and (suf in ('ed', 'ing')):
                b = b[:-1]
            return b
    return w
_數RX = f'(?<![\\w/:.]){_N}(?![\\w/:])'

def _份帳(陳們):
    份 = []
    for s in 陳們:
        if not re.search(_數RX, s):
            continue
        s = s.strip().rstrip('.!')
        子 = re.split(',? and (?=\\d)|, (?=\\d)|,? and (?=(?:[A-Z][a-z]+|[Hh]is \\w+|[Hh]er \\w+|[Tt]heir \\w+|[Tt]he other \\w+|[Tt]hey|[Hh]e|[Ss]he) )|,? while |; ', s)
        for c in 子:
            ns = list(re.finditer(_數RX, c))
            if not ns:
                continue
            if len(ns) != 1:
                return None
            m = ns[0]
            前 = c[:m.start()]
            if re.search('(?i)\\b(?:grade|room|page|chapter|day|level|number|no|year|class|route|bus|channel|floor|lake|street|avenue|highway|team)\\s*$', 前):
                return None
            v = Fraction(m.group(0))
            if 1900 <= v <= 2100 and re.search('(?i)\\b(?:in|since|year)\\s*$', 前):
                return None
            後 = c[m.end():]
            頭 = E._頭(後)
            if 頭 and 頭.lower() in ('more', 'new'):
                頭 = None
            if 頭 is None and 份:
                頭 = 份[-1][1]
            份.append((v, 頭, c))
    return 份 or None

def _同字(w, 字串):
    return bool(re.search(f'(?i)\\b{re.escape(w[:max(4, len(w) - 2)])}', 字串))
_泛 = {'how', 'many', 'much', 'did', 'do', 'does', 'were', 'was', 'are', 'is', 'there', 'in', 'total', 'all', 'altogether', 'combined', 'together', 'both', 'the', 'a', 'an', 'of', 'they', 'he', 'she', 'it', 'we', 'i', 'you', 'his', 'her', 'their', 'them', 'have', 'has', 'had', 'be', 'been', 'able', 'to', 'will', 'would', 'could', 'can', 'that', 'this', 'those', 'these', 'from', 'on', 'at', 'for', 'with', 'by', 'and', 'so', 'far', 'get', 'got', 'make', 'made', 'day', 'trip', 'group', 's', 'who', 'what', 'number', 'amount', 'overall', 'whole', 'entire', 'number'}
_合標 = '\\b(?:in total|total|altogether|in all|combined|together|both|overall|all together|all)\\b'

def 列舉合計(q):
    if os.environ.get('列舉合計分組讓位', '1') != '0' and re.search('(?i)\\bas many (?:[a-z]+ )*?as possible\\b|\\bidentical (?:sets|groups|bags|boxes|packs|baskets)\\b|\\b(?:greatest|largest) number of\\b', q):
        return None
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    ql = 問.lower()
    if re.search('\\d', 問) or re.search("(?i)\\b(?:more|less|fewer|than|left|remain\\w*|each|per|every|difference|need\\w*|still|average|times|half|percent|rest|other|others|else|except|not|n't|only|first|second|third|last|extra|change|longer|shorter|older|younger|farther|far|fast|tall|long|old|wide|high|deep|heavy|cost|price|spare|before|after|now|then|initially|start|begin|originally|per|without|instead|another|would|could|should|left|altogether if)\\b", 問):
        return None
    if not re.match('(?i)how (?:many|much)\\b', 問):
        return None
    陳文 = ' '.join(陳們)
    數句 = [s for s in 陳們 if re.search(_數RX, s)]
    if len(數句) != 1 or re.search(_禁陳, ' '.join(數句), re.I) or re.search('\\$', 陳文):
        return None
    if re.search('(?i)\\b(?:now|left|double|twice|half|times|than|rest|remain\\w*)\\b', 陳文) or re.search('(?i)\\b(?:gave|gives|lost|loses|sold|sells|ate|eats|spent|spends|took|takes)\\b', ' '.join((s for s in 陳們 if not re.search(_數RX, s)))):
        return None
    if re.search('(?i)\\b(?:rest|remaining|remainder|pattern|trend|continues?|ratio|perimeter|width|length|wide|long|tall|each|per|every|left|times|twice|half|than)\\b|\\barea of\\b|\\d:\\d', 陳文 + ' ' + 問):
        return None
    if re.search('(?i)\\b(?:now|total|totally|altogether|in all|together|combined|then|after|before|later|more|another|first|second|third|fourth|last|next|other)\\b', 數句[0]):
        return None
    份 = _份帳(數句)
    if not 份 or len(份) < 2:
        return None
    if len(份) != len(re.findall(_數RX, 陳文)):
        return None
    頭們 = [h for _, h, _ in 份]
    if any((h is None for h in 頭們)):
        return None
    單 = {h.lower() for h in 頭們 if h.lower() in _單位}
    if 單 and (len(單) > 1 or len(單) != len({h.lower() for h in 頭們})):
        return None
    if 單 and next(iter(單)) in ('dollars', 'dollar', 'cents', 'cent'):
        return None
    if 單 and (not re.search(f'(?i)\\bhow much\\b|\\b{re.escape(next(iter(單))[:4])}', 問)):
        return None
    if not 單 and re.match('(?i)how much\\b', 問):
        return None
    動陳 = {_詞幹(w) for w in re.findall("[a-z']+", 陳文.lower())}
    動問 = {_詞幹(w) for w in re.findall("[a-z']+", ql)}
    減陳 = {_詞幹(w) for w in re.findall("[a-z']+", ' '.join(數句).lower()) if w in _減}
    if 減陳 and (not 減陳 <= 動問):
        return None
    共字 = re.sub(_數RX, ' ', ' '.join((s for s in 陳們 if not re.search(_數RX, s))))
    共前 = 數句[0][:re.search(_數RX, 數句[0]).start()]
    份字 = [' '.join(re.findall("[A-Za-z']+", c[re.search(_數RX, c).start():])) for _, _, c in 份]
    份字[0] = ' '.join(re.findall("[A-Za-z']+", 份[0][2][len(共前):] if 份[0][2].startswith(共前) else 份[0][2]))
    for w in re.findall("[A-Za-z']+", 問):
        wl = w.lower()
        if wl in _泛 or len(wl) < 3:
            continue
        中 = sum((1 for s in 份字 if _同字(wl, s)))
        if 0 < 中 < len(份) and (not _同字(wl, 共前)):
            return None
    問頭 = E._頭(re.sub('(?i)^how (?:many|much) ', '', 問))
    if 問頭 and 問頭.lower() not in _單位:
        全同 = all((h and C._同(h, 問頭) for h in 頭們))
        if not 全同:
            if any((h and C._同(h, 問頭) for h in 頭們)):
                return None
            if not (_同字(問頭.lower(), 共字) or _同字(問頭.lower(), 共前)):
                return None
    名們 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', ' '.join((c for _, _, c in 份))) if w not in E._非名60}
    問名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if w not in E._非名60 and w != 'How'}
    有合 = bool(re.search(_合標, 問, re.I))
    多人 = len(名們) >= 2 or bool(re.search('(?i)\\b(?:his|her|their) (?:sister|brother|friend|mother|father|mom|dad|cousin|son|daughter|wife|husband)s?\\b|\\bthe other\\b', ' '.join((c for _, _, c in 份))))
    if 多人 and (len(問名) == 1 or re.search('(?i)\\b(?:he|she|i|you)\\b', 問)):
        return None
    背景名 = {w for w in re.findall('\\b[A-Z][a-z]+\\b', 共字) if w not in E._非名60}
    if 問名 and 名們 and (not 問名 <= 名們 | 背景名 | set(re.findall('\\b[A-Z][a-z]+\\b', 共前))):
        return None
    if 問名 and (not 全關61()):
        if 名們 and (not 問名 <= 名們):
            return None
        if not 名們:
            if not re.match('(?i)\\s*(?:if |then |so )?(?:he|she|they)\\b', 數句[0]) or 背景名 != 問名:
                return None
    if not 問名 and (not 名們) and (len(背景名) > 1) and re.match('(?i)\\s*(?:if |then |so )?(?:he|she)\\b', 數句[0]) and (not 全關61()):
        return None
    if 多人 and 名們 - 背景名 and 背景名 - 名們 and re.search('(?i)\\b[A-Z][a-z]+ and [A-Z][a-z]+\\b', 共字):
        return None
    同動 = any((v in 動陳 for v in 動問 - {_詞幹(w) for w in _泛} - {'how', 'many', 'much'} if len(v) >= 3 and v not in {_詞幹(h) for h in 頭們}))
    if not (有合 or 同動 or re.search('(?i)\\b(?:are|were|is|was) there\\b', 問)):
        return None
    v = sum((x for x, _, _ in 份))
    return _ok(v, ['列舉合計：' + '＋'.join((f'{x}（{h}）' for x, h, _ in 份)) + f'＝{v}'])
_目RX = [f'(?i)\\b(?:needs?|needed|will need|requires?|required) (?:to (?:have|get|collect|make|find|move|learn|read|buy|sell|raise|plant|bake|fill it with|reach|earn|save) )?(?:a total of |at least )?(?P<n>{_N})\\b', f'(?i)\\bgoal is (?:to (?:\\w+ ){{1,2}})?(?P<n>{_N})\\b', f'(?i)\\b(?:the )?total (?:needed|required) is (?P<n>{_N})\\b', f'(?i)\\b(?:required|needed|target) [a-z ]{{0,20}}?is (?P<n>{_N})\\b', f'(?i)\\bagreed to \\w+ (?P<n>{_N})\\b', f'(?i)\\bwants? to (?:buy|get) an? (?P<n>{_N}) dollars? [a-z]+', f'(?i)\\bfill it with (?P<n>{_N})\\b']

def 目標還差(q):
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    if not re.match('(?i)how (?:many|much) more\\b', 問) or re.search('(?i)\\b(?:than|each|per|every|times|left over|change)\\b', 問):
        return None
    if not re.search('(?i)\\b(?:need|needs|needed|remain|remains|left|to reach|reach|should|must|have to|has to|to buy|to collect|to get|to fill|to go|to add|increase|to finish|to make|to move|to learn|to find|to save)\\b', 問):
        return None
    陳文 = ' '.join(陳們)
    if re.search('(?i)\\b(?:each|per|times|twice|double|half|than|%|percent|lost|gave|spent|ate|used|broke|sold|left|of them)\\b|\\d+/\\d+', 陳文):
        return None
    if re.search('(?i)\\b(?:every|each) (?:day|week|month|year|night|morning)\\b', 陳文) and (not re.search('(?i)goal is to \\w+ \\d+ \\w+ every', 陳文)):
        return None
    目, 有, 用 = ([], [], set())
    for s in 陳們:
        for rx in _目RX:
            for m in re.finditer(rx, s):
                if m.start('n') not in 用:
                    目.append((Fraction(m.group('n')), s, m))
                    用.add(m.start('n'))
    if not 目:
        return None
    if len(目) > 1 and (not all((re.search('(?i)wants? to (?:buy|get)', m.group(0)) for _, _, m in 目))):
        return None
    for s in 陳們:
        for m in re.finditer(_數RX, s):
            if m.start() in 用 and any((mm.start('n') == m.start() and ss is s for _, ss, mm in 目)):
                continue
            前 = s[:m.start()]
            if not re.search('(?i)\\b(?:has|have|had|got|gets|found|finds|saved|moved|collected|learned|covered|gathered|picked|made|read|raised|earned|bought|planted|baked|cooked|built|sewed|knitted|painted|wrote|contains?|is at|is|already|another|initially)\\b[^.,;]{0,40}$', 前):
                return None
            if re.search('(?i)\\b(?:wants?|need|needs|goal|required|total)\\b[^.,;]{0,30}$', 前):
                return None
            有.append((Fraction(m.group(0)), s, m))
    if not 有:
        return None
    if len(目) + len(有) != len(re.findall(_數RX, 陳文)):
        return None

    def 頭(s, m):
        if re.match('\\s*dollars?\\b', s[m.end():]):
            return 'dollars'
        h = E._頭(s[m.end():])
        return h.lower() if h and h.lower() not in ('more', 'new', 'so', 'already') else None
    頭們 = {頭(s, m) for _, s, m in 目 + 有} - {None}
    單 = {h for h in 頭們 if h in _單位}
    if len({h.rstrip('s') for h in 單}) > 1:
        return None
    物 = {h.rstrip('s') for h in 頭們 if h not in _單位}
    if len(物) > 1 or (物 and 單):
        return None
    錢目 = any(('dollar' in (頭(s, m) or '') for _, s, m in 目))
    錢有 = any(('dollar' in (頭(s, m) or '') for _, s, m in 有))
    if 錢目 != 錢有:
        return None
    if re.search('(?i)\\bmoney\\b', 問) and (not 錢目):
        return None

    def 料(s, m):
        mm = re.match('\\s*(?:[a-z]+ ){1,2}?of (?:the |his |her |their )?([a-z]+(?: [a-z]+)?)', s[m.end():], re.I)
        return (E._頭(mm.group(1)) or mm.group(1).split()[-1]).lower().rstrip('s') if mm else None
    料們 = {料(s, m) for _, s, m in 目 + 有} - {None}
    if len(料們) > 1:
        return None
    問料 = re.search('(?i)^how (?:many|much) more (?:[a-z]+ of )?([a-z]+)', 問)
    if 料們 and 問料 and (問料.group(1).lower().rstrip('s') not in 料們 | {h.rstrip('s') for h in 頭們} | {'money'}):
        return None

    def 名(s, m):
        return {w for w in re.findall('\\b[A-Z][a-z]+\\b', s[:m.start()]) if w not in E._非名60 and w not in ('Each', 'Every')}
    名們 = set().union(*(名(s, m) for _, s, m in 目 + 有)) | {w for w in re.findall('\\b[A-Z][a-z]+\\b', 問) if w not in E._非名60 and w != 'How'}
    if len(名們) > 1:
        群 = re.findall('\\b([A-Z][a-z]+) and ([A-Z][a-z]+)\\b', 陳文)
        if not (re.search('\\b(?:they|we)\\b', 問) and any((set(g) >= 名們 for g in 群))):
            return None
    v = sum((x for x, _, _ in 目)) - sum((x for x, _, _ in 有))
    if v <= 0:
        return None
    return _ok(v, ['目標還差：目標 ' + '＋'.join((str(x) for x, _, _ in 目)) + ' − 已有 ' + '＋'.join((str(x) for x, _, _ in 有)) + f'＝{v}'])

def 兩量比差(q):
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    m = re.match('(?i)how (?:many|much) more (?P<a>.+?) than (?P<b>.+?)\\?$', 問)
    if not m:
        return None
    陳文 = ' '.join(陳們)
    數句 = [s for s in 陳們 if re.search(_數RX, s)]
    if re.search(_禁陳.replace('than|', ''), ' '.join(數句), re.I) or re.search('(?i)\\b(?:than|more|lost|gave|spent|ate|used|sold|added|bought|found|got)\\b', ' '.join(數句)):
        return None
    份 = _份帳(數句)
    if not 份 or len(份) != 2 or len(re.findall(_數RX, 陳文)) != 2:
        return None
    a, b = (m.group('a'), m.group('b'))
    a = re.sub('(?i)\\b(?:are there|were there|is there|was there|does|do|did|has|have|had|is|are|was|were)\\b.*$', '', a).strip() or a

    def 對(片, 另):
        ws = [w for w in re.findall("[A-Za-z']+", 片) if w.lower() not in _泛 and len(w) >= 3 and (not _同字(w.lower(), 另))]
        if not ws:
            return None
        中 = [i for i, (_, _, c) in enumerate(份) if all((_同字(w.lower(), c) for w in ws))]
        return 中[0] if len(中) == 1 else None
    ia = 對(m.group('a'), m.group('b'))
    ib = 對(m.group('b'), m.group('a'))
    if ia is None or ib is None or ia == ib:
        return None

    def 動(c):
        return {_詞幹(w) for w in re.findall('[a-z]+', c.lower()) if w in _不規 or (w.endswith('ed') and len(w) > 4)} - {'be', 'have'}
    va, vb = (動(份[ia][2]), 動(份[ib][2]))
    if va and vb and (not va & vb):
        return None
    單 = {(h or '').lower() for _, h, _ in 份}
    if len(單) > 1 and 單 & _單位:
        return None
    v = 份[ia][0] - 份[ib][0]
    if v <= 0:
        return None
    return _ok(v, [f"兩量比差：{份[ia][0]}（{m.group('a')}）−{份[ib][0]}（{m.group('b')}）＝{v}"])
_名 = "[a-z][a-z'-]*(?: [a-z][a-z'-]*){0,3}?"
_率RX = [f'(?P<k>{_N}) (?P<x>{_名}) (?:for|in|on|from|to) (?:each|every|one|a|an|1|per) (?P<y>{_名})(?=[ ,.?;]|$)', f'(?P<k>{_N}) (?P<x>{_名}) per (?P<y>{_名})(?=[ ,.?;]|$)', f'\\b(?:each|every) (?P<y>{_名}) (?:has|have|had|having|holds?|contains?|containing|gets?|weighs?|costs?|is|was|scored|earned|can hold|can carry|takes?|can take|with)(?: an? [a-z ]+? of| an? [a-z ]+?, with| about| around)? (?P<k>{_N}) (?P<x>{_名})(?=[ ,.?;]|$)', f'\\bit takes (?P<k>{_N}) (?P<x>{_名}) to [a-z]+ (?:one|a|an|1) (?P<y>{_名})(?=[ ,.?;]|$)', f'\\b(?:charges?|uses?|needs?) (?P<k>{_N}) (?P<x>{_名}) to [a-z]+ (?:one|a|an|1) (?P<y>{_名})(?=[ ,.?;]|$)', f'(?P<y>[a-z]+)\\b[^.?]*?, (?:with )?each (?:one |of them )?(?:having|has|with|containing|holding|weighing|costing) (?P<k>{_N}) (?P<x>{_名})(?=[ ,.?;]|$)', f'^(?P<y>[^.?]*?)\\b(?:worth|at|for|have|has|had|having|with|weigh|weighs|cost|costs|is|are|was|were) (?P<k>{_N}) (?P<x>{_名}) each\\b']
_數名RX = f"(?<![\\w/:.])(?P<n>{_N}) (?P<y>[a-z][a-z' -]{{0,40}})"
_別名 = {'kg': 'kilograms', 'kgs': 'kilograms', 'kilogram': 'kilograms', 'lbs': 'pounds', 'lb': 'pounds', 'pound': 'pounds', 'km': 'kilometers', 'kilometer': 'kilometers', 'cm': 'centimeters', 'bucks': 'dollars', 'buck': 'dollars', 'dollar': 'dollars', 'hr': 'hours', 'hrs': 'hours', 'mins': 'minutes', 'min': 'minutes', 'oz': 'ounces'}

def _尾(片):
    ws = [_別名.get(w, w) for w in re.findall('[a-z]+', (片 or '').lower()) if w not in ('of', 'the', 'a', 'an', 'his', 'her', 'their')]
    return ws

def _名合(a, b):
    A, B = (_尾(a), _尾(b))
    if not A or not B:
        return False
    if any((C._同(x, y) for x in A for y in B if len(x) >= 3 and len(y) >= 3)):
        return True
    a2, b2 = (''.join(A).rstrip('s'), ''.join(B).rstrip('s'))
    return min(len(a2), len(b2)) >= 5 and (a2.endswith(b2) or b2.endswith(a2))

def 率乘量(q):
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    陳文 = ' '.join(陳們)
    陳數 = [Fraction(m.group(0)) for m in re.finditer(_數RX, 陳文)]
    陳數名 = {re.sub('\\s+', ' ', m.group(0)).lower() for m in re.finditer(f'(?<![\\w/:.]){_N} [a-z]+', 陳文)}
    問重 = [m.group(0).lower() for m in re.finditer(f'(?<![\\w/:.]){_N} [a-z]+', 問) if m.group(0).lower() in 陳數名]
    問數 = [Fraction(m.group(0)) for m in re.finditer(_數RX, 問)]
    if len(陳數) + len(問數) - len(問重) != 2 or len(問數) > 1:
        return None
    if re.search('(?i)\\b(?:daily|weekly|monthly|yearly|hourly|nightly)\\b|\\b(?:a|an|per|each|every) (?:day|week|month|year|hour|night)\\b', 陳文) and re.search('(?i)\\b(?:days?|weeks?|months?|years?|hours?|nights?)\\b', 問):
        return None
    主問 = re.search('\\b(?:did|does|do|will|would|can|could|should|must) (?:the ([a-z]+)|(?:he|she|they|I|you|we|it)\\b|([A-Z][a-z]+))', 問)
    數陳 = ' '.join((s for s in 陳們 if re.search(_數RX, s)))
    if 主問:
        if 主問.group(1) and (not re.search(f'(?i)\\b{re.escape(主問.group(1)[:-1] if len(主問.group(1)) > 4 else 主問.group(1))}', 數陳)):
            return None
        if 主問.group(2) and 主問.group(2) not in 陳文:
            return None
    if re.search('(?i)\\b(?:each|per|every|average|left|remain\\w*|more|less|fewer|than|rest|only|half|twice|double|times|percent|except|change|difference|extra|save[sd]?|other|after|before|now)\\b|%', 問):
        return None
    陳查 = re.sub('(?i)\\b(?:was|were|is|are) divided into (?=\\d)', ' has ', 陳文)
    if re.search('(?i)\\b(?:than|half|twice|double|triple|times|left|remain\\w*|rest|but|except|lost|gave away|ate|used up|percent|of them|out of|shar\\w*|split\\w*|divid\\w*|equally|evenly|another|more|less|fewer|discount|off|tax|tip|fee|shipping|delivery|plus|extra|already|then|after|before|additional|drops?|added|adds?|total)\\b|%|\\d+/\\d+', 陳查.replace('a total of', '')):
        return None
    if not re.match('(?i)how (?:many|much|far|long)\\b|what (?:is|was) the total\\b', 問):
        return None
    m = re.search(f'(?i)(?P<n>{_N}) (?:pieces of )?(?P<k>{_N}) dollars? (?:dollar )?bills?\\b', 陳文)
    if m:
        if len(陳數) != 2 or not re.search('(?i)\\b(?:value|how much|money|amount|savings)\\b', 問):
            return None
        k, n = (Fraction(m.group('k')), Fraction(m.group('n')))
        return _ok(k * n, [f'率乘量：{n} 張 × 面額 {k} dollars ＝ {k * n}'])
    率們 = []
    for s in 陳們 + [問]:
        for j, rx in enumerate(_率RX):
            for m in re.finditer(rx, s, re.I):
                y = m.group('y')
                if j < len(_率RX) - 2:
                    y = E._頭(s[m.start('y'):]) or y
                else:
                    y = s[:m.start('k')]
                率們.append((Fraction(m.group('k')), m.group('x'), y, s, m.start('k'), j >= len(_率RX) - 2))
    if len({(id(r[3]), r[4]) for r in 率們}) != 1:
        return None
    k, x, y, 率句, 率位, 前段 = 率們[0]
    if re.match('(?i)(?:of )?(?:them|it|those|these)\\b', x):
        return None
    件 = []
    for s in 陳們 + [問]:
        for m in re.finditer(_數名RX, s):
            if s is 率句 and m.start('n') == 率位:
                continue
            if s is 問 and Fraction(m.group('n')) in 陳數:
                continue
            件.append((Fraction(m.group('n')), m.group('y'), s))
    if len(件) != 1:
        return None
    n, 件名, 件句 = 件[0]
    件頭 = E._頭(件名) or ''
    件名 = re.sub('(?i)\\b(?:in|on|at|with|that|which|who|to|for|from|and|into|onto)\\b.*$', '', 件名).strip(' ,') or 件名
    if not 前段 and y and (len(y.split()) <= 3):
        y頭 = y.split()[-1]
        合 = bool(件頭) and (C._同(件頭, y頭) or _別名.get(件頭.lower(), 件頭.lower()).rstrip('s') == _別名.get(y頭.lower(), y頭.lower()).rstrip('s'))
        if not 合:
            a2, b2 = (''.join(_尾(件名)).rstrip('s'), ''.join(_尾(y)).rstrip('s'))
            合 = len(b2) >= 5 and a2.endswith(b2)
    else:
        合 = bool(件頭) and _名合(件頭, y)
    if not 合:
        return None
    ys = _尾(y)
    時 = '^(?:second|minute|hour|day|week|month|year)s?$'
    if any((re.match(時, w) for w in ys)) and (not any((re.match(時, w) and any((C._同(w, z) for z in ys)) for w in _尾(件名)))):
        return None
    問名 = re.sub('(?i)^(?:how (?:many|much)|what (?:is|was) the total(?: number of| amount of)?) ', '', 問)
    問頭 = E._頭(問名)
    if re.match('(?i)how much money\\b|how much (?:will|would|did|does|do)\\b|what (?:is|was) the total (?:value|cost|amount|price)\\b', 問):
        if not re.search('(?i)\\b(?:dollars?|bucks|cents?)\\b', x):
            return None
    elif re.match('(?i)how far\\b', 問):
        if not re.search('(?i)\\b(?:miles?|kilometers?|km|meters?|feet|yards?)\\b', x):
            return None
    elif re.match('(?i)how long\\b', 問):
        if not re.search('(?i)\\b(?:minutes?|hours?|seconds?|days?)\\b', x):
            return None
    elif re.match('(?i)what (?:is|was) the total area\\b', 問):
        if not re.search('(?i)\\b(?:acres?|square)\\b', x):
            return None
    elif 問頭 is None and re.match('(?i)how many (?:did|does|do|will|would|can|could)\\b', 問):
        if not re.search('(?i)\\btotal|in all|altogether\\b', 問):
            return None
    else:
        if not 問頭 or not (_名合(問頭, x) or _名合(' '.join(_尾(問名)[:3]), _尾(x)[-1] if _尾(x) else '')):
            return None
        if _名合(問頭, y) and (not _名合(問頭, x)):
            return None
    v = k * n
    return _ok(v, [f'率乘量：每 {y} {k} {x} × {n} {件名} ＝ {v}'])
_總RX = [f'(?i)\\b(?:a|the) (?:combined )?total (?:of )?(?P<t>{_N})\\b', f'(?i)(?<![\\w/:.])(?P<t>{_N}) (?:[a-z]+ ){{0,4}}?(?:in total|in all|altogether|total|totals|combined)\\b', f'(?i)\\btogether,? (?:they |we |the [a-z]+ )?(?:have|has|had|found|picked|weigh|weighed|collected|made|scored|got|earned|own|owned|read|sold|caught|planted|baked) (?:a total of )?(?P<t>{_N})\\b', f'(?i)\\b(?:have|has|had|weigh|weighed|own|owned) (?P<t>{_N}) (?:[a-z]+ ){{0,3}}?together\\b', f'(?i)\\b(?:the )?total (?:was|is|were|came to) (?P<t>{_N})\\b']

def 總分差(q):
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    import 英文讀解_A1九六 as _96
    if _96.擋總分差(問, ' '.join(陳們)):
        return None
    if not re.match('(?i)how (?:many|much|old)\\b', 問) or re.search('(?i)\\b(?:more|less|fewer|than|left|remain\\w*|each|per|every|average|(?<!many )times|half|difference|now|then|after|before|total|altogether|in all|together|both|combined|change|extra|still)\\b|\\d', 問):
        return None
    陳文 = ' '.join(陳們)
    if re.search('(?i)\\b(?:than|twice|double|half|each|per|every|left|remain\\w*|percent|more|less|fewer|after|before|then|now|equal(?:ly)?|same|average|ratio|but)\\b|(?<!\\d )\\btimes\\b|\\btimes (?:as|more|less|the)\\b|%|\\d+/\\d+', 陳文):
        return None
    if re.search('(?i)\\b(?:a|an|one) (?:day|week|month|year|hour|minute|second|night|game|time)\\b', 陳文):
        return None
    總 = []
    for i, s in enumerate(陳們):
        for rx in _總RX:
            for m in re.finditer(rx, s):
                if (i, m.start('t')) not in [(j, p) for j, p, _ in 總]:
                    總.append((i, m.start('t'), Fraction(m.group('t'))))
    if not 總:
        數句 = [i for i, s in enumerate(陳們) if re.search(_數RX, s)]
        if len(數句) >= 2 and len(re.findall(_數RX, 陳們[數句[0]])) == 1:
            m0 = re.search(_數RX, 陳們[數句[0]])
            h0 = E._頭(陳們[數句[0]][m0.end():])
            後頭 = [E._頭(s[m.end():]) for i in 數句[1:] for m in re.finditer(_數RX, 陳們[i]) for s in [陳們[i]]]
            後句 = ' '.join((陳們[i] for i in 數句[1:]))
            if re.search('(?i)\\b(?:gave|gives|give|got|gets|received?|bought|buys|sold|sells|lost|loses|found|finds|ate|eats|took|takes|back|added|adds|spent|used|threw|picked|won|traded)\\b', 後句):
                pass
            elif h0 and 後頭 and all((h and C._同(h, h0) for h in 後頭)) and re.search(f'(?i)^how many [a-z]+ {re.escape(h0[:-1])}', 問) and re.match('(?i)\\s*(?:there (?:are|were|is|was)|\\d+ of (?:them|the)|\\d+ [a-z]+ (?:[a-z]+ )?(?:are|were))\\b', 後句):
                總 = [(數句[0], m0.start(), Fraction(m0.group(0)))]
    if len(總) != 1:
        return None
    ti, tp, T = 總[0]
    if len(re.findall(_數RX, 陳們[ti])) != 1 or re.search('(?i)\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|first|second|third|fourth|single|identical)\\b', 陳們[ti]):
        return None
    if re.match('\\s*[A-Z][a-z]+ and [A-Z][a-z]+ (?:have|has|had|own|owned)\\b', 陳們[ti]) and (not re.search('(?i)\\btotal\\b', 陳們[ti])):
        return None
    if re.search('(?i)\\b(?:one|single|apiece|identical)\\b', 問):
        return None
    總頭 = E._頭(陳們[ti][tp:].split(' ', 1)[1] if ' ' in 陳們[ti][tp:] else '')
    for i, s in enumerate(陳們):
        if i != ti and re.search('(?i)\\b(?:lost|gave away|spent|ate|sold|used|bought)\\b', s) and (not re.search('(?i)\\b(?:lost|spent|ate|sold|used|bought)\\b', 陳們[ti])):
            return None
    份 = []
    for i, s in enumerate(陳們):
        for c in re.split(',? and (?=\\S+ (?:\\S+ )?\\d)|,? and (?=\\d)|, |; | and (?=[A-Z])', s):
            if len(re.findall(_數RX, c)) > 1:
                return None
            for m in re.finditer(_數RX, c):
                if i == ti and re.search(re.escape(m.group(0)), 陳們[ti][max(0, tp - 2):tp + len(m.group(0)) + 2]) and (陳們[ti].find(c) <= tp < 陳們[ti].find(c) + len(c) + 1):
                    continue
                份.append((Fraction(m.group(0)), c))
    if not 份 or len(份) + 1 != len(re.findall(_數RX, 陳文)):
        return None
    if len(份) > 3:
        return None
    if os.environ.get('讀英文三十三物名') not in ('0', 'false', 'False') and any((re.search(f'(?i)\\b(?:into|among|between) {x.numerator} [a-z]+', c) for x, c in 份)):
        return None
    總單 = (總頭 or '').lower() if (總頭 or '').lower() in _單位 else None
    for x, c in 份:
        mm = re.search(re.escape(str(x.numerator)) + '\\b', c)
        h = (E._頭(c[mm.end():]) or '').lower() if mm else ''
        if 總單 and h and (h != 總單) and (h in _單位 or 總單 in ('dollars', 'dollar', 'cents')):
            return None
    問2 = re.sub("\\b[A-Za-z]+ ?'s\\b", ' ', 問)
    共 = 陳們[ti]
    目標 = []
    for w in re.findall('[A-Za-z]+', 問2):
        wl = w.lower()
        if wl in _泛 or len(wl) < 3 or wl in ('old', 'weigh', 'weighs', 'find', 'found', 'have', 'has'):
            continue
        中 = sum((1 for _, c in 份 if _同字(wl, c)))
        if 中 == len(份) and (_同字(wl, 共) or (w[0].islower() and len(份) >= 1 and (wl not in E._人群))):
            continue
        if 中 > 0:
            return None
        目標.append(wl)
    if not 目標:
        return None
    if re.match('(?i)how old\\b', 問) and (not re.search('(?i)\\bages?\\b', 陳文)):
        return None
    v = T - sum((x for x, _ in 份))
    if v <= 0:
        return None
    return _ok(v, [f'總分差：總 {T} − 份 ' + '＋'.join((str(x) for x, _ in 份)) + f"＝{v}（問 {' '.join(目標)}）"])
_平詞 = '\\b(?:equally|equal|evenly|the same number|the same amount|same number|same amount|divided|divides|divide|split|splits|share|shares|shared)\\b'

def 總除(q):
    if 全關61():
        return None
    r = _拆問(q)
    if not r:
        return None
    陳們, 問 = r
    陳文 = ' '.join(陳們)
    全 = 陳文 + ' ' + 問
    數 = [(Fraction(m.group(0)), m) for m in re.finditer(_數RX, 全)]
    if len(數) != 2:
        return None
    if re.search('(?i)\\b(?:left|remain\\w*|more|less|fewer|than|times|twice|half|double|rest|but|except|about|approximately|around|percent|after|before|already|another|extra|lost|gave away|minus|himself|herself|themselves|myself|including|include|includes|plus|and (?:his|her|their|my) [a-z]+)\\b|%|\\d+/\\d+|\\d+\\.\\d+', 全):
        return None
    if not re.match('(?i)how (?:many|much|long)\\b|what (?:would|will|is|was) the (?:length|weight|cost)\\b', 問):
        return None
    (a, ma), (b, mb) = 數
    名a = (E._頭(全[ma.end():]) or '').lower()
    名b = (E._頭(全[mb.end():]) or '').lower()
    問名 = re.sub('(?i)^how (?:many|much) ', '', 問)
    問頭 = (E._頭(問名) or '').lower()
    每問 = re.search('(?i)\\b(?:each|per|every|apiece)\\b|\\bin one\\b', 問)
    平 = re.search(_平詞, 全, re.I) or re.search(f'(?i)\\beach of (?:his|her|their|the) {_N}\\b', 問)
    if 每問 and 平:
        T, n = (a, b) if a > b else (b, a)
        T名, n名 = (名a, 名b) if a > b else (名b, 名a)
        if not T名 or not n名 or C._同(T名, n名):
            return None
        if 問頭 and (not (C._同(問頭, T名) or _別名.get(問頭, 問頭).rstrip('s') == _別名.get(T名, T名).rstrip('s'))) and (問頭 not in ('much',)):
            if not re.match('(?i)how much\\b', 問):
                return None
        if T % n:
            return None
        v = T / n
        return _ok(v, [f'總除（平分）：{T} {T名} ÷ {n} {n名} ＝ {v}'])
    if 每問:
        return None
    率們 = []
    for s in 陳們 + [問]:
        for j, rx in enumerate(_率RX[:5]):
            for m in re.finditer(rx, s, re.I):
                率們.append((Fraction(m.group('k')), m.group('x'), E._頭(s[m.start('y'):]) or m.group('y')))
        for m in re.finditer(f'(?i)\\b(?:each|every|one|a|an) (?P<y>[a-z]+(?: [a-z]+)?) (?:costs?|cost|is|was|weighs?) (?P<k>{_N}) (?P<x>[a-z]+)', s):
            率們.append((Fraction(m.group('k')), m.group('x'), m.group('y')))
        for m in re.finditer(f'(?i)\\b(?:charges?|costs?) (?P<k>{_N}) (?P<x>dollars) to [a-z]+ (?:a|an|one) (?P<y>[a-z]+)', s):
            率們.append((Fraction(m.group('k')), m.group('x'), m.group('y')))
    if len({(k, x) for k, x, _ in 率們}) != 1:
        return None
    k, x, y = 率們[0]
    T = b if k == a else a if k == b else None
    if T is None or T == k:
        return None
    T名 = 名a if T == a else 名b
    x頭 = (E._頭(x) or x.split()[0]).lower()
    if not (C._同(T名, x頭) or _別名.get(T名, T名).rstrip('s') == _別名.get(x頭, x頭).rstrip('s')):
        return None
    y頭 = (y.split()[-1] if y else '').lower()
    if not 問頭 or not (C._同(問頭, y頭) or ''.join(_尾(問名)[:2]).rstrip('s').endswith(y頭.rstrip('s')) or y頭.rstrip('s').endswith(問頭.rstrip('s'))):
        return None
    if T % k:
        return None
    v = T / k
    return _ok(v, [f'總除（率除）：{T} {T名} ÷ 每 {y} {k} {x} ＝ {v}'])
說法們 = (('列舉合計', 列舉合計), ('目標還差', 目標還差), ('兩量比差', 兩量比差), ('率乘量', 率乘量), ('總分差', 總分差), ('總除', 總除))
族 = {'列舉合計': '部分比例', '目標還差': '目標差', '兩量比差': '差比較', '率乘量': '率乘量', '總分差': '部分比例', '總除': '總量分配'}
觸發 = {'列舉合計': {'how many', 'how much'}, '目標還差': {'more'}, '兩量比差': {'than'}, '率乘量': {'each', 'every', 'per', ' a ', ' an ', 'one', 'takes', 'bills'}, '總分差': {'how many', 'how much', 'how old'}, '總除': {'how many', 'how much', 'how long'}}
_出框 = ('Giving', 'Commerce_sell', 'Commerce_pay', 'Lending', 'Sending', 'Abandonment', 'Expend_resource', 'Ingestion', 'Transfer')
_出詞 = None

def 出動詞(q):
    global _出詞
    if 全關61():
        return None
    if _出詞 is None:
        import json
        from pathlib import Path
        詞 = set()
        try:
            d = json.loads((Path(__file__).resolve().parent / '知識庫' / '框架動詞_FrameNet.json').read_text(encoding='utf-8'))
            詞 |= {k for k, v in d.get('上線', {}).items() if v.get('方向') == '-'}
            for 框 in _出框:
                詞 |= set(d.get('候選', {}).get(框, []))
        except Exception:
            pass
        _出詞 = 詞 - {'will', 'down', 'advance', 'file', 'change', 'reach', 'treat', 'hand', 'post', 'express', 'level', 'key', 'bear', 'fold', 'lunch', 'snack', 'feast', 'breakfast', 'lap', 'nurse', 'tuck', 'sup', 'dine', 'forward', 'route', 'wire', 'fax', 'refer', 'net'}
    for w in re.findall('[a-z]+', q.lower()):
        for b in (w, w[:-1], w[:-2], w[:-3]):
            if len(b) >= 3 and b in _出詞 and (w in (b, b + 's', b + 'es', b + 'd', b + 'ed', b + 'ing', b + b[-1] + 'ed')):
                return w
    return None
if not any((n == '列舉合計' for n, _ in E.說法們)):
    E.說法們 = E.說法們 + 說法們
    E.族.update(族)
    E.觸發.update(觸發)
