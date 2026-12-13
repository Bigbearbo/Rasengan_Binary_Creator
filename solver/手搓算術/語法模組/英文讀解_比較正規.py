# -*- coding: utf-8 -*-
import re
_N = '(?:\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|forty|fifty)'
_倍 = '(?:' + _N + ' times|twice|thrice|half|double|triple|quadruple|a third|a quarter|one third|one fourth)'
_主 = "(?P<S>(?:[A-Z][a-z]+(?:'s [a-z]+)?|The [a-z]+(?: [a-z]+)?|An? [a-z]+(?: [a-z]+)?|He|She|They|It))"
_動 = '(?P<V>(?!has\\b|have\\b|had\\b|is\\b|are\\b|was\\b|were\\b)[a-z]+(?:s|ed)|scored|picked|sold|bought|read|ran|made|ate|caught|found|won|got|took|gave|drew|wrote|saw|built|grew|earned|collected)'
_X = '(?P<X>[a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)'
_T = "(?P<T>[A-Z][a-z]+(?:'s [a-z]+)?|the [a-z]+(?: [a-z]+)?|his [a-z]+|her [a-z]+|(?:he|she|they) (?:did|does|do))"

def 開():
    return __import__('引擎請求開關').取('讀英文四十比較正規') in (None, True, 1, '1', 'true')

def _詞(s):
    s = re.sub('\\btriple\\b', '3 times', s)
    s = re.sub('\\bquadruple\\b', '4 times', s)
    s = re.sub('\\bdouble\\b(?= (?:the|as|what))', 'twice', s)
    return re.sub('\\bthrice\\b', '3 times', s)

def 正規(s, 帶報=False):
    報 = []
    尾 = '.' if s.rstrip().endswith('.') else ''
    t = _詞(s.rstrip().rstrip('.'))
    if t != s.rstrip().rstrip('.'):
        報.append('倍數詞')
    m = re.search('\\b(' + _倍 + ') the (?:number|amount) of ' + _X + ' (?:that |as )?' + _T + '(?: (?:has|have|had|does|did|[a-z]+(?:s|ed)))?$', t)
    if m:
        t = t[:m.start()] + f"{m.group(1)} as many {m.group('X')} as {m.group('T')}"
        報.append('the number of → as many as')
    t2 = re.sub('\\b(' + _N + ' times) (?:more|as many) ' + _X + ' than\\b', lambda m: f"{m.group(1)} as many {m.group('X')} as", t)
    if t2 != t:
        t, 報 = (t2, 報 + ['times more than → times as many as'])
    t2 = re.sub('\\b(' + _N + ') ' + _X + ' (?:less|fewer) than\\b', lambda m: f"{m.group(1)} fewer {m.group('X')} than", t)
    t2 = re.sub('\\b(' + _N + ') less ' + _X + ' than\\b', lambda m: f"{m.group(1)} fewer {m.group('X')} than", t2)
    t2 = re.sub('\\b(' + _N + ') ' + _X + ' more than\\b(?! ' + _N + ')', lambda m: f"{m.group(1)} more {m.group('X')} than", t2)
    if t2 != t:
        t, 報 = (t2, 報 + ['N X less／more than → N fewer／more X than'])
    m = re.match('^' + _主 + ' ' + _動 + ' (?P<C>(?:' + _倍 + ' as (?:many|much)|' + _N + ' (?:more|fewer|less)) [a-z][a-z\\- ]*? (?:as|than) ' + _T.replace('?P<T>', '') + ')$', t)
    if m:
        t = f"{m.group('S')} has {m.group('C')}"
        t = re.sub(' (?:did|does|do|has|have|had)$', '', t)
        報.append(f"動詞 {m.group('V')} → has（比較跟動詞無關）")
    t = t + 尾
    return (t, 報) if 帶報 else t

def 問句對應(問, 改過的動詞):
    for v in 改過的動詞:
        l = re.sub('(?:ed|s)$', '', v)
        m = re.match('^How many ([a-z][a-z\\- ]*?) (?:did|does|do|will|would) ([A-Z][a-z]+|he|she|they|the [a-z]+(?: [a-z]+)?) (?:' + re.escape(l) + '[a-z]*|' + re.escape(v) + ')((?: (?:in total|altogether|in all|together))?)\\?$', 問)
        if m:
            助 = 'do' if m.group(2) == 'they' else 'does'
            return f'How many {m.group(1)} {助} {m.group(2)} have{m.group(3)}?'
    return 問

def 整題(q):
    句 = re.split('(?<=[.?!]) (?=[A-Z$\\d])', re.sub('\\s+', ' ', q).strip())
    報, 動們, 出 = ([], [], [])
    for s in 句:
        if s.endswith('?'):
            出.append(s)
            continue
        s2, r = 正規(s, True)
        出.append(s2)
        報 += r
        動們 += [x.split()[1] for x in r if x.startswith('動詞 ')]
    if 動們:
        for i, s in enumerate(出):
            if s.endswith('?'):
                出[i] = 問句對應(s, 動們)
                continue
            for v in set(動們):
                s2 = re.sub('^(' + _主.replace('?P<S>', '') + ') ' + re.escape(v) + ' (?=' + _N + ' [a-z])', '\\1 has ', s)
                if s2 != s:
                    出[i] = s2
                    報.append(f'同動詞句 {v} → has')
                    break
    return (' '.join(出), 報) if 報 else (q, [])
