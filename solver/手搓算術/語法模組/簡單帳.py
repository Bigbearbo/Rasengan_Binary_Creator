# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 字組 as _字
_數詞 = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'fifteen': 15, 'twenty': 20}
_N = '(\\d+(?:\\.\\d+)?|' + '|'.join((k for k in _數詞 if k not in ('a', 'an'))) + ')'
_容器字 = '(?i:' + '|'.join(sorted(map(re.escape, _字.字('容器名')), key=len, reverse=True)) + ')(?![a-z])'
_人 = '(?-i:(?!(?:They|We|You|I|There|This|That|These|Those|Each|Every|All|Some|Both|Then|Now|Later|Today|Tomorrow)\\b)[A-Z][a-z]+)'
_主 = '(?P<S>(?:[Tt]he\\s+)?' + _容器字 + '\\s+[A-Z]\\b|(?:[Tt]he|[Aa]n?)\\s+[a-z]+\\s+' + _容器字 + '\\b|(?:[Tt]he|[Aa]n?)\\s+[a-z]+|' + _人 + '|He|She|he|she|It|it)'
_物 = '(?P<x>[a-z]+(?:\\s+(?!(?:inside|in|into|onto|on|out|back|away|from|to|now|today|each|left|more|by|of|as|than|altogether|together)\\b)[a-z]+)?)'
_代 = '(?:his|her|its|their|the)'
_容 = '(?P<C>(?:(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir)\\s+)?(?:(?!(?:the|an?|his|her|their)\\b)[a-z]+\\s+)?' + _容器字 + '(?:\\s+[A-Z])?)'
_未來時 = '\\b(?:tomorrow|tonight|next\\s+\\w+|later|soon|in\\s+(?:a|an|\\d+|one|two|three)\\s+(?:day|days|week|weeks|hour|hours|month|months))\\b'
_意圖 = '\\b(?:wants?\\s+to|wanted\\s+to|plans?\\s+to|planned\\s+to|hopes?\\s+to|is\\s+going\\s+to|are\\s+going\\s+to|would\\s+like\\s+to|might|may)\\b'

def _數(s):
    s = s.lower()
    return Fraction(_數詞[s]) if s in _數詞 else Fraction(s)

def _單(w):
    w = w.lower().strip()
    if ' ' in w:
        a, b = w.rsplit(' ', 1)
        return a + ' ' + _單(b)
    for 尾, 換 in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('xes', 'x'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 1:
            return w[:-len(尾)] + 換
    return w

def _字式(組):
    return '(?:' + '|'.join(sorted(map(re.escape, _字.字(組)), key=len, reverse=True)) + ')'

class _讀:

    def __init__(self):
        self.末人 = None
        self.容們 = []

    def 主(self, s):
        k = self._主(s)
        if re.fullmatch('(?:[a-z]+\\s+)?' + _容器字 + '(?:\\s+[a-z])?', k):
            同 = [c for c in self.容們 if c != k and c.endswith(' ' + k)]
            if re.fullmatch(_容器字, k) and len(同) == 1:
                return 同[0]
            if k not in self.容們:
                self.容們.append(k)
        return k

    def _主(self, s):
        s = s.strip()
        if s.lower() in ('he', 'she'):
            if not self.末人:
                raise ValueError('代名詞沒有前文')
            return self.末人
        if s.lower() == 'it':
            raise ValueError('it 不收')
        k = re.sub('(?i)^(?:the|an?)\\s+', '', s).lower()
        if re.match('[A-Z][a-z]+$', s) and (not re.match(_容器字 + '$', k)):
            self.末人 = s.lower()
        return k

def _子句(s):
    return [c.strip() for c in re.split(',?\\s+and\\s+(?=(?:[Tt]he\\s+)?' + _容器字 + '\\s+[A-Z]\\b|[A-Z][a-z]+\\s+(?:has|have|had|holds|contains|owns)\\b)', s) if c.strip()]

def _事件(c, 讀):
    c = c.strip().rstrip('.')
    得, 失, 持, 倍字 = (_字式('簡單帳·得'), _字式('簡單帳·失'), _字式('簡單帳·持有'), _字式('簡單帳·倍'))
    取, 放 = (_字式('簡單帳·取出'), _字式('簡單帳·放入'))
    做者 = '(?P<S>[A-Z][a-z]+(?:\\s+[a-z]+)?|[Hh]e|[Ss]he|[Tt]hey|[Ww]e|I)'
    m = re.fullmatch(做者 + '\\s+(?:' + 失 + '|' + 取 + ')\\s+' + _N + '\\s+(?:of\\s+the\\s+)?' + _物 + '\\s+(?:out\\s+of|from|off)\\s+' + _容, c)
    if m:
        if re.fullmatch(_主, m.group('S')):
            讀.主(m.group('S'))
        return ('減', 讀.主(m.group('C')), _單(m.group('x')), _數(m.group(2)), None)
    m = re.fullmatch(做者 + '\\s+(?:' + 放 + ')\\s+(?:another\\s+)?' + _N + '\\s+(?:more\\s+)?' + _物 + '\\s+(?:back\\s+)?(?:in|into|inside|on|onto|to)\\s+' + _容, c)
    if m:
        if re.fullmatch(_主, m.group('S')):
            讀.主(m.group('S'))
        return ('加', 讀.主(m.group('C')), _單(m.group('x')), _數(m.group(2)), None)
    if re.search('\\b(?:to|from)\\b', c):
        return None
    m = re.fullmatch('(?i)there\\s+(?:are|is|were|was)\\s+' + _N + '\\s+' + _物 + '\\s+(?:in|inside|on)\\s+' + _容, c) or re.fullmatch('(?i)(?:in|inside|on)\\s+' + _容 + ',?\\s+there\\s+(?:are|is|were|was)\\s+' + _N + '\\s+' + _物, c)
    if m:
        return ('有', 讀.主(m.group('C')), _單(m.group('x')), _數(next((g for g in m.groups() if g and re.fullmatch(_N, g)))), None)
    m = re.fullmatch(_主 + '\\s+(?:' + 持 + '|is\\s+filled\\s+with|is\\s+full\\s+of|is\\s+holding|was\\s+filled\\s+with)\\s+' + _N + '\\s+' + _物 + '(?:\\s+(?:inside|in\\s+it|in\\s+total|on\\s+it))?', c)
    if m:
        return ('有', 讀.主(m.group('S')), _單(m.group('x')), _數(m.group(2)), None)
    m = re.fullmatch(_主 + '\\s+' + 得 + '\\s+' + _N + '\\s+(?:more\\s+)?' + _物, c)
    if m:
        return ('加', 讀.主(m.group('S')), _單(m.group('x')), _數(m.group(2)), None)
    m = re.fullmatch(_主 + '\\s+' + 失 + '\\s+' + _N + '\\s+' + _物, c)
    if m:
        return ('減', 讀.主(m.group('S')), _單(m.group('x')), _數(m.group(2)), None)
    m = re.fullmatch(_主 + '\\s+(?P<v>increases|increased|raises|raised|adds\\s+to|decreases|decreased|reduces|reduced|lowers|lowered|cuts|cut)\\s+' + _代 + '\\s+(?:number\\s+of\\s+)?' + _物 + '\\s+by\\s+' + _N, c)
    if m:
        型 = '加' if re.match('(?i)inc|rai|add', m.group('v')) else '減'
        return (型, 讀.主(m.group('S')), _單(m.group('x')), _數(m.groups()[-1]), None)
    m = re.fullmatch(_主 + '\\s+(?P<v>' + 倍字 + ')\\s+' + _代 + '\\s+(?:number\\s+of\\s+)?' + _物, c)
    if m:
        v = m.group('v').lower()
        倍 = next((k for 頭, k in (('doub', 2), ('trip', 3), ('quadr', 4), ('halv', Fraction(1, 2))) if v.startswith(頭)))
        return ('倍', 讀.主(m.group('S')), _單(m.group('x')), Fraction(倍), None)
    m = re.fullmatch(_主 + '\\s+(?P<v>multiplies|multiplied|divides|divided)\\s+' + _代 + '\\s+(?:number\\s+of\\s+)?' + _物 + '\\s+by\\s+' + _N, c)
    if m:
        k = _數(m.groups()[-1])
        return ('倍', 讀.主(m.group('S')), _單(m.group('x')), k if m.group('v').lower().startswith('mult') else 1 / k, None)
    m = re.fullmatch(_主 + '\\s+(?:has|have|had)\\s+(?:the\\s+same\\s+(?:number|amount)\\s+of\\s+' + _物 + '|as\\s+(?:many|much)\\s+' + _物.replace('x>', 'x2>') + ')\\s+as\\s+(?P<T>' + _人 + ')(?:\\s+(?:does|did|has|had))?', c)
    if m:
        x = m.group('x') or m.group('x2')
        return ('同', 讀.主(m.group('S')), _單(x), Fraction(1), m.group('T').lower())
    m = re.fullmatch(_主 + '\\s+(?:has|have|had)\\s+' + _N + '\\s+(?P<v>more|fewer|less)\\s+' + _物 + '\\s+than\\s+(?P<T>' + _人 + ')(?:\\s+(?:does|did|has|had))?', c)
    if m:
        d = _數(m.group(2))
        return ('比', 讀.主(m.group('S')), _單(m.group('x')), d if m.group('v').lower() == 'more' else -d, m.group('T').lower())
    m = re.fullmatch('(?i)' + _N + '\\s+(?:out\\s+)?of\\s+(?:the\\s+)?(?P<M>' + _N[1:-1] + ')\\s+' + _物 + '\\s+(?:are|were|is|was)\\s+(?P<Y>[a-z]+)', c)
    if m:
        return ('部分', None, _單(m.group('x')), _數(m.group(1)), (_數(m.group('M')), m.group('Y').lower()))
    return None

def _所求(q, 讀):
    q = q.strip().rstrip('?').strip()
    m = re.fullmatch('(?i)how\\s+many\\s+' + _物 + '\\s+(?:do|did)\\s+they\\s+have\\s+(?:altogether|in\\s+all|in\\s+total|together)', q)
    if m:
        return ('合', [], _單(m.group('x')), '')
    m = re.fullmatch('(?i)how\\s+many\\s+' + _物 + '\\s+(?:does|do|did|will)\\s+(?!(?:they|we|you|i)\\b)' + _主 + '\\s+(?:have|hold|contain|own)(?:\\s+(?P<t>now|left|in\\s+all|tomorrow|then|altogether))?', q)
    if m:
        return ('有', [讀.主(m.group('S'))], _單(m.group('x')), (m.group('t') or '').lower())
    m = re.fullmatch('(?i)how\\s+many\\s+' + _物 + '\\s+(?:(?:are|were|is)\\s+(?:there\\s+)?(?:still\\s+)?(?:left\\s+|remaining\\s+)?|(?:still\\s+)?remain(?:s|ed)?\\s+|(?:are|is)\\s+now\\s+)(?:in|inside|on)\\s+(?P<C>(?:the\\s+)?(?:(?!and\\b)[a-z]+\\s+)?' + _容器字 + '(?:\\s+[A-Z])?)(?:\\s+and\\s+(?P<C2>(?:the\\s+)?(?:(?!and\\b)[a-z]+\\s+)?' + _容器字 + '(?:\\s+[A-Z])?))?(?:\\s+(?P<t>now|altogether|in\\s+all|in\\s+total|together))?', q)
    if m:
        主們 = [讀.主(m.group('C'))] + ([讀.主(m.group('C2'))] if m.group('C2') else [])
        return ('有', 主們, _單(m.group('x')), (m.group('t') or '').lower())
    m = re.fullmatch('(?i)how\\s+many\\s+' + _物 + '\\s+(?:are|were)\\s+(?P<不>not\\s+)?(?P<Y>[a-z]+)', q)
    if m and m.group('Y').lower() not in ('there', 'in', 'inside', 'left'):
        return ('部分', [], _單(m.group('x')), (bool(m.group('不')), m.group('Y').lower()))
    m = re.fullmatch('(?i)how\\s+many\\s+' + _物 + '\\s+(?:do|did)\\s+they\\s+have\\s+(?:altogether|in\\s+all|in\\s+total|together)', q)
    if m:
        return ('合', [], _單(m.group('x')), '')
    return None

def _集合題(句們, T):
    if T.衝突:
        return {}
    定義句 = {n['來源'].split('：', 1)[0] for i, n in T.節點.items() if i.startswith('S') and n['成員'] and re.search('\\b(?:has|have|includes?|consists?)\\b', n['來源']) and (not re.search('\\d', n['來源'].split('：', 1)[1]))}
    值 = {}
    說, 用 = ([], False)
    for i, s in enumerate(句們[:-1]):
        if f'句{i}' in 定義句:
            說.append(f'〔集合〕定義句：{s[:60]}')
            continue
        m = re.search('(?i)\\b(?:their|the)\\s+(?P<x>[a-z]+)\\s+(?:is|are|was|were)\\s+in\\s+the\\s+ratio(?:\\s+of)?\\s+(?P<r>\\d+(?:\\s*:\\s*\\d+)+)(?:\\s*,\\s*(?:with\\s+)?\\$?(?P<n>\\d+)\\s+(?P<u>[a-z]+)\\s+in\\s+total)?', s)
        if m:
            同 = next((b for a, r, b, _ in T.關係 if r == '同一' and a.endswith(f'@句{i}') and (b in T.節點)), None)
            if not 同 or not m.group('n'):
                return None
            成 = T.節點[同]['成員']
            r = [int(x) for x in re.split('\\s*:\\s*', m.group('r'))]
            if len(r) != len(成):
                return {}
            物 = _單(m.group('u')) if m.group('u') not in ('money',) else 'dollar'
            總 = Fraction(m.group('n'))
            for e, k in zip(成, r):
                值[e, 物] = 總 * k / sum(r)
            值[同, 物] = 總
            說.append(f"〔集合 {同}〕比例 {m.group('r')} 分到成員 {'、'.join(成)}：" + '、'.join((f'{e}={值[e, 物]}' for e in 成)))
            用 = True
            continue
        _k = '(?:\\d+|two|three|four|five|six|seven|eight|nine|ten)'
        m = re.search('(?i)\\b(?:(?:(?P<k>' + _k + ')\\s+of\\s+(?:them|the\\s+\\w+)|(?:those|these|the)\\s+(?P<k2>' + _k + ')|another\\s+(?P<k3>' + _k + ')|(?:the\\s+|her\\s+|his\\s+|their\\s+)?(?P<k5>' + _k + ')\\s+[a-z]+s)\\s+each|each\\s+of\\s+(?:the|her|his|their|my|our)\\s+(?P<k4>' + _k + ')\\s+[a-z]+|(?P<them>each\\s+of\\s+them|they\\s+each))\\s+(?P<v>paid|pays|spent|spends|gave|gives|donated|donates|bought|buys|got|gets|received|receives|collected|collects|earned|earns|made|makes|picked|picks|ate|eats|has|have|had|owns|own|baked|bakes|read|reads|sold|sells|saved|saves|found|finds|lost|loses|used|uses)\\s+\\$?(?P<n>\\d+)\\s+(?P<more>more\\s+)?(?P<u>[a-z]+)?', s)
        if m:
            if m.group('k2'):
                子 = next((b for a, r, b, _ in T.關係 if r == '同一' and re.match('(?i)(?:those|these|the)\\s', a) and a.endswith(f'@句{i}') and (b in T.節點)), None)
            elif m.group('them'):
                子 = next((b for a, r, b, _ in T.關係 if r == '同一' and re.match('(?i)(?:them|they)@', a) and a.endswith(f'@句{i}') and (b in T.節點) and (not T.節點[b]['成員'])), None)
            else:
                子 = next((n['ID'] for n in T.節點.values() if n['來源'].startswith(f'句{i}：') and n['ID'].startswith('S') and (not n['成員']) and n['基數']), None)
            if not 子:
                return None
            k = T.節點[子]['基數']
            v字 = m.group('v').lower()
            v字 = 'have' if v字 in ('has', 'have', 'had', 'owns', 'own') else v字
            u字 = 'dollar' if '$' in m.group(0) or not m.group('u') or m.group('u') in ('more', 'for', 'on', 'in', 'each') else _單(m.group('u'))
            if v字 != 'have' and (子, 'have:' + u字) in 值:
                號 = 1 if v字 in _字.字('簡單帳·得') else -1 if v字 in _字.字('簡單帳·失') else 0
                if not 號:
                    return None
                值[子, 'have:' + u字] += 號 * k * Fraction(m.group('n'))
                說.append(f"〔集合 {子}（{k} 個）〕each {m.group('v')} {m.group('n')} → {子}.have:{u字} ＝ {值[子, 'have:' + u字]}")
                continue
            物 = v字 + ':' + u字
            值[子, 物] = 值.get((子, 物), Fraction(0)) + k * Fraction(m.group('n'))
            說.append(f"〔集合 {子}（{k} 人，成員未定）〕each {m.group('v')} {m.group('n')} → {子}.{物} ＝ {值[子, 物]}")
            用 = True
            continue
        if 用:
            return None
    if not 用:
        return None
    q = 句們[-1]
    if re.match('(?i)(?:did|does|is|was)\\s+[A-Z][a-z]+\\s+(?:pay|spend|give|get|receive|one of)', q):
        return {}
    m = re.search('(?i)how\\s+(?:much|many)\\s+more\\s+(?:[a-z]+\\s+)?(?:do|does|did)\\s+the\\s+(?P<a>\\w+)\\s+have\\s+than\\s+the\\s+(?P<b>\\w+)', q)
    if m:

        def 量(詞):
            n = next((i for i, x in T.節點.items() if x['名'].lower() == 'the ' + 詞.lower()), None) or (_單(詞) if _單(詞) in T.節點 else None)
            if n is None:
                return None
            物們 = {x for e, x in 值}
            if len(物們) != 1:
                return None
            x = 物們.pop()
            if (n, x) in 值:
                return 值[n, x]
            成 = T.節點[n]['成員']
            return sum((值[e, x] for e in 成)) if 成 and all(((e, x) in 值 for e in 成)) else None
        a, b = (量(m.group('a')), 量(m.group('b')))
        if a is None or b is None:
            return None
        v = a - b
        說.append(f"問：the {m.group('a')}（{a}）− the {m.group('b')}（{b}）＝ {v}")
        return {'值': v, '過程': ['短句：（簡單帳·集合查表）' + '；'.join(說), f'答：{v}']}
    m = re.search('(?i)how\\s+(?:much|many)\\s+(?:[a-z]+\\s+)?(?:do|does|did)\\s+(?:those|these|the|her|his|their|they)\\s*(?:(?P<k>two|three|four|five|six|seven|eight|nine|ten|\\d+)\\s+)?(?:\\w+\\s+)?(?P<v>pay|spend|give|donate|buy|get|receive|collect|earn|make|pick|eat|have|own|bake|read|sell|save)\\s+(?:in\\s+total|altogether|in\\s+all|together|combined)', q)
    if m:
        v問 = 'have' if m.group('v').lower() == 'own' else m.group('v').lower()
        候 = [(e, x) for e, x in 值 if x.startswith(re.sub('(?:y)$', '', v問)[:3])]
        子們 = {e for e, _ in 候 if e in T.節點 and (not T.節點[e]['成員'])}
        if len(子們) != 1:
            return None
        e = 子們.pop()
        v = sum((值[e2, x] for e2, x in 候 if e2 == e))
        說.append(f'問：{e} 合計 ＝ {v}')
        return {'值': v, '過程': ['短句：（簡單帳·集合查表）' + '；'.join(說), f'答：{v}']}
    return None
_K = '(?P<k>\\d+|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)'

def _每人事件(c, 讀):
    m = re.fullmatch('(?i)(?:each\\s+of\\s+(?:the|her|his|their|my|our)\\s+' + _K + '\\s+[a-z]+|(?:the\\s+|her\\s+|his\\s+|their\\s+|all\\s+)?' + _K.replace('<k>', '<k2>') + '\\s+[a-z]+\\s+each)\\s+(?P<rest>.+)', c.strip().rstrip('.'))
    if not m:
        return None
    k = _數(m.group('k') or m.group('k2'))
    末 = 讀.末人
    try:
        rest = m.group('rest')
        e = None
        for 句 in (rest, re.sub('^(\\w+)', lambda w: _現在式(w.group(1)), rest)):
            try:
                e = _事件('Zed ' + 句, 讀)
            except ValueError:
                e = None
            if e:
                break
    finally:
        讀.末人 = 末
    if not e or e[0] not in ('加', '減') or e[1] == 'zed':
        return None
    return (e[0], e[1], e[2], e[3] * k, None)

def _種類事件(s, 物集們):
    if not 物集們:
        return None
    s = s.strip().rstrip('.')

    def 找(y):
        y = _單(y)
        for P in 物集們:
            總 = P['屬']['總'] or ''
            for e in P['成員']:
                if e == y or e == f'{y} {總}' or (e.split(' ')[0] == y and len(P['成員'][0].split()) == 2):
                    return (P['屬']['容器'], e)
        return None
    m = re.fullmatch('(?i)' + _N + '\\s+of\\s+(?:the\\s+[a-z]+|them)\\s+(?:are|were|is)\\s+(?P<y>[a-z]+)', s)
    if m and 找(m.group('y')):
        C, e = 找(m.group('y'))
        return ('有', C, e, _數(m.group(1)), None)
    m = re.fullmatch('(?i)there\\s+(?:are|is|were)\\s+' + _N + '\\s+' + _物, s)
    if m and len({P['屬']['容器'] for P in 物集們}) == 1:
        x = _單(m.group('x'))
        P = 物集們[0]
        if x in P['成員']:
            return ('有', P['屬']['容器'], x, _數(m.group(1)), None)
    return None

def 解(q):
    句們 = [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]
    if len(句們) < 2 or not 句們[-1].endswith('?') or any((s.endswith('?') for s in 句們[:-1])):
        return None
    讀 = _讀()
    事們 = []
    try:
        import 集合表 as _集
        集 = _集.建(q)
        集們 = [n for i, n in 集.節點.items() if i.startswith('S') and len(n['成員']) >= 2]
    except Exception:
        集, 集們 = (None, [])
    物集們 = [n for n in 集.節點.values() if n['型別'] == '物品' and n['屬'].get('容器')] if 集 is not None else []
    if 集 is not None:
        r = _集合題(句們, 集)
        if r is not None:
            return r or None
    try:
        for s in 句們[:-1]:
            P物 = next((P for P in 物集們 if P['屬']['定義句'] == s), None)
            if P物:
                if P物['屬']['總數'] is not None:
                    事們.append((('有', P物['屬']['容器'], P物['屬']['總'], Fraction(P物['屬']['總數']), None), False))
                continue
            s = re.sub('(?i)^(?:then|later|now|today|first|next|after\\s+that|afterwards?|after\\s+a\\s+while|soon\\s+after|meanwhile|finally|eventually|in\\s+the\\s+end|at\\s+first|together),?\\s+', '', s.strip())
            s = s[:1].upper() + s[1:]
            未來 = bool(re.search('\\bwill\\b', s) and re.search(_未來時, s, re.I)) or bool(re.search(_意圖, s, re.I))
            s2 = re.sub('(?i)\\s*' + _未來時, '', s).strip()
            s2 = re.sub('(?i)^(?:then|later|now|today|first|next),?\\s+', '', s2)
            e = _種類事件(s2, 物集們)
            if e:
                事們.append((e, 未來))
                continue
            s2 = re.sub('(?i)\\s+(?:now|today|right now)(?=\\s*[.!]?$)', '', s2)
            s2 = re.sub('(?i)\\b(?:will|wants?\\s+to|wanted\\s+to|plans?\\s+to|planned\\s+to|hopes?\\s+to|is\\s+going\\s+to|are\\s+going\\s+to|would\\s+like\\s+to|might|may)\\s+(\\w+)', lambda m: _現在式(m.group(1)), s2)
            m集 = next(((P, m) for P in 集們 for m in [re.fullmatch(re.escape(P['名']) + '\\s+(?:together\\s+)?(?:have|has|had|hold|holds|held|contain|contains|own|owns)\\s+' + _N + '\\s+' + _物 + '(?:\\s+(?:together|in\\s+total|altogether|combined|in\\s+all))?\\.?', s2, re.I)] if m), None)
            if m集:
                P, m = m集
                事們.append((('有', P['ID'], _單(m.group('x')), _數(m.group(1)), None), 未來))
                continue
            for c in _子句(s2):
                e = _每人事件(c, 讀) or _事件(c, 讀)
                if e is None:
                    return None
                事們.append((e, 未來))
        求 = _所求(句們[-1], 讀)
    except (ValueError, KeyError, ZeroDivisionError):
        return None
    if not 求 or not 事們:
        return None
    型, 主們, 物, 另 = 求
    算未來 = 型 == '有' and 另 == 'tomorrow'
    帳, 部分, 說, 旁人, 推得 = ({}, {}, [], set(), set())

    def 推(x, S=None):
        for P in 物集們:
            C, 總, 成 = (P['屬']['容器'], P['屬']['總'], P['成員'])
            if S not in (None, C) or not 總 or 帳.get(C, {}).get(總) is None or (x not in 成 and x != 總):
                continue
            缺 = [e for e in 成 if 帳[C].get(e) is None]
            if len(缺) == 1:
                帳[C][缺[0]] = 帳[C][總] - sum((帳[C][e] for e in 成 if e != 缺[0]))
                推得.add((C, 缺[0]))
                說.append(f"〔種類集合 {P['ID']}〕查表寫帳：{C}.{總} ＝ {帳[C][總]}（{'＋'.join(成)}）→ {C}.{缺[0]} ＝ {帳[C][缺[0]]}")
        for P in 集們:
            if 帳.get(P['ID'], {}).get(x) is None:
                continue
            缺 = [e for e in P['成員'] if 帳.get(e, {}).get(x) is None]
            if len(缺) == 1:
                e = 缺[0]
                帳.setdefault(e, {})[x] = 帳[P['ID']][x] - sum((帳[y][x] for y in P['成員'] if y != e))
                推得.add((e, x))
                說.append(f"〔{('人物集合' if P['型別'] == '人' else '集合')} {P['ID']}〕查表寫帳：{P['ID']}（{'、'.join(P['成員'])}）.{x} ＝ {帳[P['ID']][x]} → {e} ＝ {帳[e][x]}")
    for (t, S, x, v, o), 未來 in 事們:
        if 未來 and (not 算未來):
            說.append(f'（未來／意圖，不動現在的帳）{t} {S} {x} {v}')
            continue
        if t in ('加', '減', '倍') and x not in 帳.get(S, {}):
            推(x, S)
        if t == '減' and x not in 帳.get(S, {}):
            源 = [P['屬']['容器'] for P in 物集們 if x in P['成員'] or x == P['屬']['總']] + [C for C, a in 帳.items() if x in a and re.fullmatch('(?:[a-z]+\\s+)?' + _容器字 + '(?:\\s+[a-z])?', C)]
            if len(set(源)) == 1 and S not in 源 and (not re.fullmatch('(?:[a-z]+\\s+)?' + _容器字 + '(?:\\s+[a-z])?', S)) and (not any((x in a for C, a in 帳.items() if C not in 源))):
                說.append(f'（{S} 沒有 {x} 的帳；{x} 只在 {源[0]} 的種類集合裡 → 從 {源[0]} 拿）')
                S = 源[0]
                推(x, S)
        if t in ('加', '減', '倍') and x not in 帳.get(S, {}) and (S not in 主們) and (型 == '有'):
            旁人.add(S)
            說.append(f"（主體綁定：{S} 的事件，不動 {'、'.join(主們)} 的帳）{t} {x} {v}")
            continue
        if t == '部分':
            部分[x] = (v, o)
            說.append(f'部分：{v} of {o[0]} {x} 是 {o[1]}')
            continue
        帳.setdefault(S, {})
        if t == '有':
            if x in 帳[S]:
                if (S, x) in 推得 and 帳[S][x] == v:
                    continue
                return None
            P = next((P for P in 物集們 if P['屬']['容器'] == S and (not P['屬']['總']) and (x not in P['成員'])), None)
            if P:
                P['屬']['總'] = x
            帳[S][x] = v
            推(x, S)
        elif t in ('同', '比'):
            if x not in 帳.get(o, {}) or x in 帳[S]:
                return None
            帳[S][x] = 帳[o][x] * v if t == '同' else 帳[o][x] + v
        else:
            if x not in 帳[S]:
                return None
            舊 = 帳[S][x]
            帳[S][x] = 帳[S][x] + v if t == '加' else 帳[S][x] - v if t == '減' else 帳[S][x] * v
            for P in 物集們:
                C, 總, 成 = (P['屬']['容器'], P['屬']['總'], P['成員'])
                if C == S and x in 成 and (總 in 帳[S]):
                    帳[S][總] += 帳[S][x] - 舊
                elif C == S and x == 總:
                    for e in 成:
                        帳[S].pop(e, None)
        說.append(f"{S}.{x} = {帳[S][x]}（{t} {v}{(' ' + o if isinstance(o, str) else '')}）")
    if 型 == '有':
        值 = Fraction(0)
        for S in 主們:
            if 帳.get(S, {}).get(物) is None:
                推(物, S)
            if 帳.get(S, {}).get(物) is None:
                P = next((P for P in 集們 if S in P['成員'] and 帳.get(P['ID'], {}).get(物) is not None and all((帳.get(e, {}).get(物) is not None for e in P['成員'] if e != S))), None)
                if not P:
                    return None
                帳.setdefault(S, {})[物] = 帳[P['ID']][物] - sum((帳[e][物] for e in P['成員'] if e != S))
                說.append(f"〔{('人物集合' if P['型別'] == '人' else '集合')} {P['ID']}〕查表：{P['ID']}（{'、'.join(P['成員'])}）.{物} ＝ {帳[P['ID']][物]} → {S} ＝ {帳[S][物]}")
            值 += 帳[S][物]
    elif 型 == '合':
        有們 = [a[物] for a in 帳.values() if 物 in a]
        if len(有們) < 2:
            return None
        值 = sum(有們)
    else:
        不, Y = 另
        if 物 not in 部分 or 部分[物][1][1] != Y:
            return None
        n, (M, _) = 部分[物]
        總們 = [a[物] for a in 帳.values() if 物 in a]
        if 總們 and 總們[0] != M:
            return None
        值 = M - n if 不 else n
    if 值 < 0:
        return None
    return {'值': 值, '過程': ['短句：（簡單帳·概念積木）' + '；'.join(說), f'答：{值}']}

def _現在式(v):
    v = v.lower()
    if v in ('have',):
        return 'has'
    if re.search('(?:s|sh|ch|x|z|o)$', v):
        return v + 'es'
    if re.search('[^aeiou]y$', v):
        return v[:-1] + 'ies'
    return v + 's'
