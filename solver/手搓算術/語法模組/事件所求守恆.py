# -*- coding: utf-8 -*-
import os
import re
import threading
from fractions import Fraction
import 數詞 as _數詞表
_關 = ('0', 'false', 'False')
_本 = threading.local()

def _開(名):
    return os.environ.get(名, '1') not in _關

def _編(節):
    import 規則語言
    return 規則語言.編譯(節)

def _行們(節):
    import 概念詞
    return 概念詞._說法行(節)

def _行正(d):
    import 概念詞
    return 概念詞._行正規(d)
_字數 = {**_數詞表.冠, **_數詞表.一到(19), 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'dozen': 12}
_數字 = '(?:\\d+(?:,\\d{3})*(?:\\.\\d+)?)'
_數詞 = '(?:' + _數字 + '|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty)'

def _值(s):
    if s is None:
        return None
    s = str(s).lower().replace(',', '').replace('$', '')
    if s in _字數:
        return Fraction(_字數[s])
    try:
        return Fraction(s)
    except (ValueError, ZeroDivisionError):
        return None

def _句們(q):
    return [s.strip() for s in re.split('(?<=[.!?])\\s+', re.sub('\\s+', ' ', q.strip())) if s.strip()]

def _分(q):
    句 = _句們(q)
    if 句 and 句[-1].endswith('?'):
        問 = 句[-1]
        m = re.match('(?i)^(?:if|after|when) ([^,?]+), (how .+)$', 問)
        if m and re.search('\\d', m.group(1)):
            return (句[:-1] + [m.group(1)[0].upper() + m.group(1)[1:] + '.'], m.group(2)[0].upper() + m.group(2)[1:])
        return (句[:-1], 問)
    return (句, '')

def _題數(文):
    out = []
    for m in re.finditer('(?<![\\w.])\\$?(' + _數字 + ')(?![\\w])|\\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty)\\b', 文, re.I):
        out.append(_值(m.group(1) or m.group(2)))
    return out

def _幹(w):
    w = w.lower()
    for a, b in (('ies', 'y'), ('ves', 'f'), ('ches', 'ch'), ('shes', 'sh'), ('xes', 'x'), ('ses', 's'), ('s', '')):
        if w.endswith(a) and len(w) > len(a) + 1 and (not w.endswith('ss')):
            return w[:-len(a)] + b
    return w

def _同物(a, b):
    return bool(a) and bool(b) and (_幹(a) == _幹(b))

def _全用(文, 用):
    剩 = list(用)
    for v in _題數(文):
        if v in 剩:
            剩.remove(v)
        else:
            return False
    return True
_錢 = '\\$?(' + _數字 + ')(?: dollars?| bucks?)?'

def _單價(身, 物=None):
    pats = ['\\b(?:an? |one |each |every )?([a-z]+) (?:costs?|is priced at|sells for|is sold for|is) \\$?(' + _數字 + ')(?: dollars?)?(?: each| apiece)?\\b', '\\bsells? (?:its |their |the )?([a-z]+) (?:for|at) \\$?(' + _數字 + ')(?: dollars?)? (?:each|apiece|per [a-z]+|a piece)\\b', '\\b([a-z]+) (?:cost|are|sell for|are sold for) \\$?(' + _數字 + ')(?: dollars?)? (?:each|apiece|per [a-z]+)\\b', '\\$?(' + _數字 + ')(?: dollars?)? (?:per|for each|for every|for one|a) ([a-z]+)\\b']
    for 句 in 身:
        for i, p in enumerate(pats):
            for m in re.finditer(p, 句, re.I):
                x, v = (m.group(2), m.group(1)) if i == 3 else (m.group(1), m.group(2))
                if x.lower() in ('it', 'that', 'this', 'which', 'price', 'total', 'cost', 'discount', 'they', 'he', 'she'):
                    if 物 is None:
                        continue
                    x = 物
                if 物 is None or _同物(x, 物) or x.lower() in ('each', 'one', 'item', 'piece'):
                    return (_幹(x), _值(v))
    return None

def _買量(身, 物, 排除句=()):
    for 句 in 身:
        if 句 in 排除句:
            continue
        m = re.search('\\b(?:buys?|bought|purchases?|purchased|orders?|ordered|gets?|got) (' + _數詞 + ') ([a-z]+)\\b', 句, re.I)
        if m and _同物(m.group(2), 物):
            return ('量', _值(m.group(1)), 句)
        m = re.search('\\b(' + _數詞 + ') ([a-z]+) (?:are|were) (?:bought|purchased|ordered)\\b', 句, re.I)
        if m and _同物(m.group(2), 物):
            return ('量', _值(m.group(1)), 句)
    for 句 in 身:
        if 句 in 排除句:
            continue
        m = re.search('\\b(?:pays?|paid|spends?|spent|uses?|used|has|had) ' + _錢 + '(?! (?:more|less|each|per)\\b)', 句, re.I)
        if m and re.search('\\b(?:pays?|paid|spends?|spent)\\b|\\bon\\b|\\bto buy\\b', 句, re.I):
            return ('錢', _值(m.group(1)), 句)
    return None

def 週期句(身):
    週, 贈 = (_編('運算·每·比·週期'), _編('量·贈品'))
    for 句 in 身:
        if re.search('(?i)\\b' + 週 + '\\b', 句) and re.search('(?i)\\b' + 贈 + '\\b', 句):
            return 句
    return None

def 週期條件(q):
    身, 問 = _分(q)
    句 = 週期句(身)
    if not 句 or not 問:
        return None
    週, 贈 = (_編('運算·每·比·週期'), _編('量·贈品'))
    m = re.search('(?i)\\b' + 週 + ' (' + _數詞 + ') ([a-z]+)', 句)
    if not m:
        return None
    N, 物 = (_值(m.group(1)), m.group(2))
    其餘 = 句[:m.start()] + ' ' + 句[m.end():]
    ms = list(re.finditer('(?i)(?<![\\w.])(' + _數詞 + ') (?:(?:more|' + 贈 + ') )?(?:' + 贈 + ' )?([a-z]+)', 其餘))
    ms = [x for x in ms if _同物(x.group(2), 物)] or ms
    if len(ms) != 1 or not N:
        return None
    M = _值(ms[0].group(1))
    if M is None:
        return None
    價 = _單價([s for s in 身 if s != 句], 物)
    買 = _買量(身, 物, 排除句=(句,))
    if not 買:
        return None
    用 = [N, M]
    if 買[0] == '錢':
        if not 價 or not 價[1]:
            return None
        K = 買[1] / 價[1]
        if K.denominator != 1:
            return None
        用 += [買[1], 價[1]]
    else:
        K = 買[1]
        用.append(K)
        if 價:
            用.append(價[1])
    免 = K // N * M
    總 = K + 免
    ql = 問.lower()
    if re.search('\\bhow many (?:' + 贈 + ')\\b', ql) or re.search('\\b(?:' + 贈 + ')\\b.*\\bhow many\\b', ql):
        答, 格 = (免, '贈品數')
    elif re.search('\\bhow much\\b', ql) and re.search('\\b(?:pay|spend|cost|paid|spent)\\b', ql):
        if not 價:
            return None
        答, 格 = (K * 價[1], '付費金額')
    elif re.search('\\bhow many [a-z]+ (?:does|did|do|will) \\w+ (?:pay for|buy|purchase)\\b', ql) and (not re.search('\\b(?:in total|altogether|in all)\\b', ql)):
        答, 格 = (K, '付費數')
    elif re.search('(?i)\\b' + _編('守恆·所求·含贈') + '\\b', 問) and re.search('\\bhow many\\b', ql):
        mq = re.search('\\bhow many ([a-z]+)', ql)
        if mq and (not _同物(mq.group(1), 物)) and (mq.group(1) not in ('items', 'pieces', 'things')):
            return None
        答, 格 = (總, '付費＋贈品')
    else:
        return None
    if not _全用(' '.join(身), 用):
        return None
    說 = f'［週期條件］for every {N} {物} → 送 {M}；付費 {K}、贈 floor({K}÷{N})×{M}＝{免}；所求格＝{格} → {答}'
    return (答, 說)

def 門檻句(身):
    for 句 in 身:
        for d in _行們('運算·條件·門檻'):
            m = re.search('(?i)' + _行正(d), 句)
            if m:
                return (句, m, (d.get('槽位對應') or {}).get('比', '>='))
    return None

def 條件事件(q):
    身, 問 = _分(q)
    門 = 門檻句(身)
    if not 門 or not 問:
        return None
    句, m, 比 = 門
    mt = re.match('\\s*' + _錢, 句[m.end():])
    if not mt:
        return None
    T = _值(mt.group(1))
    其餘 = 句[:m.start()] + ' ； ' + 句[m.end() + mt.end():]
    md = re.search('(?i)\\bdiscount of ' + _錢, 其餘) or re.search('(?i)\\$?(' + _數字 + ')(?: dollars?)? off\\b', 其餘) or re.search('(?i)\\$?(' + _數字 + ')(?:-| )?dollars? (?:discount|rebate|coupon)\\b', 其餘) or re.search('(?i)\\$(' + _數字 + ') (?:discount|rebate)\\b', 其餘)
    pct = None
    if not md:
        md = re.search('(?i)(' + _數字 + ') ?(?:%|percent)(?: discount| off)?', 其餘)
        if not md:
            return None
        pct = _值(md.group(1))
        D = pct
    else:
        D = _值(md.group(1))
    物們 = [w for w in re.findall('(?i)\\b(?:buys?|bought|purchases?|orders?) ' + _數詞 + ' ([a-z]+)', ' '.join(身))]
    if len(set((_幹(w) for w in 物們))) != 1:
        return None
    物 = 物們[0]
    價 = _單價([s for s in 身 if s != 句], 物)
    買 = _買量([s for s in 身 if s != 句], 物)
    if not 價 or not 買 or 買[0] != '量':
        return None
    K = 買[1]
    原 = K * 價[1]
    成 = 原 >= T if 比 == '>=' else 原 > T
    實 = (原 - D if pct is None else 原 * (1 - pct / 100)) if 成 else 原
    ql = 問.lower()
    if not (re.search('\\bhow much\\b', ql) and re.search('\\b(?:pay|paid|spend|spent|cost|owe)\\b', ql)):
        return None
    if not _全用(' '.join(身), [T, D, K, 價[1]]):
        return None
    說 = f"［條件事件］原始總價 {K}×{價[1]}＝{原}；條件 總價 {比} {T} → {('成立' if 成 else '未觸發')}；" + (f"折扣 {D}{('%' if pct is not None else '')} → 付 {實}" if 成 else f'折扣 {D}＝已檢查未觸發（不算漏用）→ 付 {實}')
    return (實, 說)

def 逆句(身):
    退 = _編('移轉·逆·退款')
    for i, 句 in enumerate(身):
        if re.search('(?i)\\b' + 退 + '\\b', 句):
            return 句
        m = re.search('(?i)\\breturn(?:s|ed)? (?:the|his|her|their|its) ([a-z]+)', 句)
        if m and any((re.search('(?i)\\b(?:buys?|bought|purchases?|purchased|spends?|spent|pays?|paid)\\b[^.]*\\b' + re.escape(_幹(m.group(1))) + '(?:e?s)?\\b[^.]*(?:\\$|dollar)|(?:\\$|dollar)[^.]*\\b' + re.escape(_幹(m.group(1))), s) for s in 身[:i])):
            return 句
    return None

def _退比(子):
    for d in _行們('移轉·逆·退款'):
        if re.search('(?i)\\b' + _行正(d) + '\\b', 子):
            v = str((d.get('槽位對應') or {}).get('比例', '?'))
            return None if v == '?' else _值(v)
    return None

def 逆事件(q):
    身, 問 = _分(q)
    if not 逆句(身) or not 問:
        return None
    ql = 問.lower()
    if not re.search('\\bhow much money\\b|\\bhow many dollars\\b|\\bhow much (?:does|did|will|do) \\w+ have\\b', ql):
        return None
    主 = None
    存 = None
    付 = {}
    用 = []
    步 = []
    for 句 in 身:
        子們 = [x.strip(' ,') for x in re.split('(?i),? (?:and then|and|then)\\b |^(?:then|after that|later|next),? ', 句) if x and x.strip(' ,')]
        for 子 in 子們:
            子 = re.sub('(?i)^(?:then|after that|later|next|finally),? ', '', 子).rstrip('.')
            m = re.match('(?i)^([A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) (?:has|had|have|starts with|started with) ' + _錢 + '$', 子)
            if m and 存 is None:
                主, 存 = (m.group(1), _值(m.group(2)))
                用.append(存)
                步.append(f'起 {存}')
                continue
            if 存 is None:
                return None
            m = re.search('(?i)\\b(?:buys?|bought|purchases?|purchased) (?:a|an|the|one|some) ([a-z]+(?: [a-z]+)?) for ' + _錢 + '$', 子)
            if m:
                v = _值(m.group(2))
                付[_幹(m.group(1).split()[-1])] = v
                存 -= v
                用.append(v)
                步.append(f'買 {m.group(1)} −{v}')
                continue
            m = re.search('(?i)\\b(?:spends?|spent|pays?|paid) ' + _錢 + ' (?:on|for) (?:(?:a|an|the|one|some|his|her|their) )?([a-z]+(?: [a-z]+)?)$', 子)
            if m:
                v = _值(m.group(1))
                付[_幹(m.group(2).split()[-1])] = v
                存 -= v
                用.append(v)
                步.append(f'買 {m.group(2)} −{v}')
                continue
            m = re.search('(?i)\\breturn(?:s|ed)? (?:the|his|her|their|its) ([a-z]+(?: [a-z]+)?)$', 子)
            if m:
                物 = _幹(m.group(1).split()[-1])
                if 物 not in 付:
                    return None
                全句 = 句
                mr = re.search('(?i)\\brefund of ' + _錢, 全句)
                if mr:
                    v = _值(mr.group(1))
                    用.append(v)
                else:
                    比 = _退比(全句)
                    if 比 is None:
                        return None
                    v = 付[物] * 比
                存 += v
                步.append(f'退 {m.group(1)}（參照前一筆付款 {付[物]}）＋{v}')
                continue
            if re.search('(?i)\\b(?:receives?|received|gets?|got)\\b.*\\b(?:refund|money back)\\b', 子) and (not re.search('\\d', 子)):
                continue
            m = re.search('(?i)\\b(?:earns?|earned|receives?|received|gets?|got|finds?|found|is given|was given) ' + _錢 + '$', 子)
            if m:
                v = _值(m.group(1))
                存 += v
                用.append(v)
                步.append(f'得 +{v}')
                continue
            m = re.search('(?i)\\b(?:spends?|spent|loses?|lost|gives? away|gave away|pays?|paid) ' + _錢 + '$', 子)
            if m:
                v = _值(m.group(1))
                存 -= v
                用.append(v)
                步.append(f'失 −{v}')
                continue
            if re.search('\\d', 子):
                return None
    if 存 is None or not 步 or (not _全用(' '.join(身), 用)):
        return None
    if not any((x.startswith('退') for x in 步)):
        return None
    return (存, '［逆事件］' + '；'.join(步) + f' → {存}')

def 每份量(身):
    for 句 in 身:
        for d in _行們('守恆·每份量'):
            m = re.search('(?i)' + _行正(d), 句)
            if m:
                N = _值(m.group(1))
                容 = re.search('(?i)\\b(box|bag|basket|pack|package|crate|carton|jar|bundle|row|group|team|tray|plate|bowl|cup|shel|vase|envelope|container|case|bucket|bin|stack|pile)', m.group(0))
                if 容 and any((re.search('(?i)(?<![\\w.])' + _數詞 + ' (?:[a-z]+ )?' + 容.group(1), s) for s in 身 if s != 句)):
                    return None
                if N and len(_題數(句)) == 1:
                    return (N, 句)
                return None
    return None

def 餘數題(q):
    身, 問 = _分(q)
    if not 問 or not re.search('(?i)\\b' + _編('守恆·所求·餘數') + '\\b', 問):
        return None
    份 = 每份量(身)
    return 份

def 分裝餘數(q, 解器=None):
    身, 問 = _分(q)
    份 = 餘數題(q)
    if not 份:
        return None
    N, 句 = 份
    i = 身.index(句)
    if i != len(身) - 1 or i == 0:
        return None
    mq = re.search('(?i)\\bhow many ([a-z]+)', 問)
    if not mq:
        return None
    物 = mq.group(1)
    m0 = re.match('(?i)^(?:(an?|the) )?([a-z]+(?: [a-z]+)?) (?:has|had|have|owns|collected|bought|baked|picked) ', 身[0])
    if not m0:
        return None
    主 = 'the ' + m0.group(2) if m0.group(1) else m0.group(2)
    if 主.lower() in ('he', 'she', 'they'):
        return None
    子題 = ' '.join(身[:i]) + f' How many {物} does {主} have?'
    if 解器 is None:
        return None
    r = 解器(子題)
    if r.get('欄') != '主' or r.get('答') is None:
        return None
    存 = _值(r.get('答'))
    if 存 is None or 存.denominator != 1 or 存 < 0:
        return None
    答 = 存 % N
    return (答, f"［分裝餘數］前段讀成存量 {存}（{r.get('路')}）；每份 {N}、裝滿為止 → 餘 {存} mod {N}＝{答}")
_事件詞 = re.compile('(?i)free|extra|additional|bonus|refund|return|discount|贈|退|折扣|週期條件|條件事件|逆事件')

def _步文(q, r):
    句們 = [s.rstrip('.?!') for s in _句們(q)]
    out = []
    for x in r.get('步驟') or []:
        x = str(x)
        if any((len(s) >= 25 and s[:25] in x for s in 句們)):
            continue
        if x.startswith(('［事件守恆］', '［所求守恆］')):
            continue
        if re.search('背景|沒有量|不進帳|【丟失】|【未用|讀不出|改寫後|說法改寫', x):
            continue
        out.append(x)
    return '\n'.join(out)

def _進帳(句, 步):
    if _事件詞.search(步):
        return True
    for v in _題數(句):
        n = str(v.numerator) if v.denominator == 1 else f'{float(v):g}'
        if re.search('(?<![\\w.])' + re.escape(n) + '(?![\\w])', 步):
            return True
    return False

def 樹枝(q, 解器=None):
    for 名, f in (('週期條件', 週期條件), ('條件事件', 條件事件), ('逆事件', 逆事件)):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            return (x[0], x[1], 名)
    try:
        x = 分裝餘數(q, 解器)
    except Exception:
        x = None
    if x:
        return (x[0], x[1], '分裝餘數')
    return None

def _分數(v):
    return v if isinstance(v, Fraction) else _值(v)

def _步加(r, s):
    步 = r.get('步驟')
    if not isinstance(步, list):
        r['步驟'] = 步 = list(步 or [])
    步.append(s)

def _標(r, s):
    標們 = r.get('標記')
    if isinstance(標們, list):
        標們.append(s)

def _拒(r, 因, 標):
    原 = r.get('答')
    r['欄'], r['答'] = ('拒', None)
    r['拒因'] = 因
    _步加(r, f'［事件守恆］原答 {原} 改拒：{因}')
    _標(r, 標)
    return r

def _採(r, 枝, 原欄):
    答, 說, 名 = 枝
    原 = r.get('答')
    r.update(欄='主', 答=答, 路=f'事件所求守恆·{名}', 拒因='')
    _步加(r, 說)
    _步加(r, f"［事件守恆］{('原答 ' + str(原) + '（' + str(原欄) + '）' if 原 is not None else '原拒答')} → 樹枝 {名} 答 {答}（題中每個數都用到或已檢查未觸發）")
    _標(r, f'【事件守恆樹枝·{名}】')
    return r

def _疑(q, r, 步):
    身, _ = _分(q)
    歸 = _編('移轉·方向待定·歸還')
    import 規則語言
    for 句 in 身:
        if not re.search('(?i)\\b' + 歸 + '\\b', 句) or 規則語言.例外('移轉·方向待定·歸還', 句):
            continue
        for m in re.finditer('(?i)(?<![\\w.])(' + _數字 + ')(?: more| other| of the)?(?: [a-z]+){0,2} ' + 歸 + '\\b', 句):
            n = m.group(1).replace(',', '')
            if re.search('[−\\-]\\s*' + re.escape(n) + '(?![\\d])', 步):
                return f'疑：轉移方向不確定（{句[:70]}——沒寫去處），讀解卻當成減少 {n}'
    return None
_非名 = {'The', 'A', 'An', 'If', 'How', 'What', 'When', 'Where', 'Which', 'Who', 'Each', 'Every', 'He', 'She', 'They', 'It', 'His', 'Her', 'Their', 'Its', 'On', 'In', 'At', 'After', 'Before', 'Then', 'There', 'This', 'That', 'These', 'Those', 'For', 'Mr', 'Mrs', 'Ms', 'Dr', 'And', 'But', 'So', 'Later', 'Next', 'Finally', 'First', 'Now', 'Today', 'Yesterday', 'Tomorrow', 'I', 'We', 'You', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Some', 'All', 'Both', 'One'}

def _名們(s):
    return {w for w in re.findall('\\b[A-Z][a-z]+\\b', s) if w not in _非名}

def _迴圈步(r):
    步 = [str(x) for x in r.get('步驟') or []]
    i = next((k for k, x in enumerate(步) if x.startswith('［思考迴圈］')), None)
    return '\n'.join(步[i + 1:]) if i is not None else ''

def 迴圈再驗(q, r):
    身, 問 = _分(q)
    if not 問:
        return None
    for s in 身:
        m = re.search('(?i)\\b(?:asks?|asked|wonders?|wondered|wants? to know|wanted to know)\\b[^.?]*\\b(?:what|how many|how much|how old)\\b.*', s)
        if m:
            return f'所求守恆：題身另有一個所求（{s[:70]}），跟問句的所求互斥'
    問名 = _名們(問)
    for s in 身:
        if not re.search('\\d', s) and re.search('(?i)\\b(?:some|several|a few|a number of|part of|a portion of|a bunch of)\\b', s) and _名們(s) & 問名:
            if re.fullmatch('(?i)\\s*[A-Z][a-z]+ (?:had|has|started with|owned|kept) some [a-z ]+[.!]?\\s*', s) and re.search('(?i)\\b(?:at the (?:beginning|start)|at first|originally|initially|to (?:begin|start) with|in the beginning)\\b', 問):
                continue
            return f'事件守恆：未知量事件（{s[:70]}）影響問句的帳，量沒給'
    迴 = _迴圈步(r)
    if 迴:
        for s in 身:
            數 = [str(v.numerator) for v in _題數(s) if v.denominator == 1]
            if not (數 and any((re.search('(?<![\\w.])' + n + '(?![\\w])', 迴) for n in 數))):
                continue
            for g in re.finditer('\\b([A-Z][a-z]+) and ([A-Z][a-z]+)(?: [a-z]+){0,2} (?:together|combined)\\b', s):
                群 = [n for n in g.groups() if n not in _非名]
                提 = [n for n in 群 if re.search('\\b' + n + '\\b', 迴)]
                漏 = [n for n in 群 if n not in 提]
                if 提 and 漏:
                    return f"事件守恆：迴圈用了「{s[:60]}」的數，合體群只算到 {'、'.join(提)}，漏了 {'、'.join(漏)}"
    return None

def 守主答(q, r, 解器=None):
    if not isinstance(q, str) or getattr(_本, '裡', False):
        return r
    _本.裡 = True
    try:
        return _守(q, r, 解器)
    finally:
        _本.裡 = False

def _守(q, r, 解器):
    事開, 求開, 枝開 = (_開('事件守恆'), _開('所求守恆'), _開('事件守恆樹枝'))
    if not (事開 or 求開):
        return r
    if _開('思考迴圈再驗') and r.get('欄') in ('主', '通報') and (r.get('答') is not None) and ('思考迴圈' in str(r.get('路') or '')):
        因 = 迴圈再驗(q, r)
        if 因:
            return _拒(r, 因, '【思考迴圈再驗】')
    try:
        import 事件所求守恆_變形 as _變
        if r.get('欄') in ('主', '通報') and r.get('答') is not None:
            x = _變.查(q, r, _步文(q, r))
            if x and x[0] == '採':
                return _採(r, (x[1], x[2], '變形·' + x[3]), r.get('欄'))
            if x:
                return _拒(r, x[1], f'【變形守恆·{x[2]}】')
        elif r.get('欄') == '拒' and 枝開:
            x = _變.拒答樹枝(q)
            if x:
                return _採(r, (x[0], x[1], '變形·' + x[2]), '拒')
    except Exception:
        pass
    try:
        import 量錨守門 as _量錨
        if r.get('欄') in ('主', '通報') and r.get('答') is not None:
            因 = _量錨.查(q, r)
            if 因:
                return _拒(r, 因, '【量錨守門】')
    except Exception:
        pass
    身, 問 = _分(q)
    欄 = r.get('欄')
    有答 = 欄 in ('主', '通報') and r.get('答') is not None
    認 = []
    if 事開:
        for 種, f in (('週期條件', 週期句), ('逆事件', 逆句)):
            s = f(身)
            if s:
                認.append((種, s))
        g = 門檻句(身)
        if g:
            認.append(('條件事件', g[0]))
    餘 = 餘數題(q) if 求開 else None
    if not 認 and (not 餘) and (not (事開 and 有答 and re.search('(?i)\\b' + _編('移轉·方向待定·歸還') + '\\b', q))):
        return r
    枝 = 樹枝(q, 解器) if 枝開 and (認 or 餘) else None
    if not 有答:
        if 枝 and 欄 == '拒':
            return _採(r, 枝, 欄)
        return r
    答 = _分數(r.get('答'))
    步 = _步文(q, r)
    if 事開:
        疑 = _疑(q, r, 步)
        if 疑:
            r['通報'] = [*(r.get('通報') or ()), f'事件守恆：{疑}']
            return _拒(r, f'事件守恆：{疑}', '【事件守恆·疑】')
    漏 = [(種, s) for 種, s in 認 if not _進帳(s, 步)]
    if 漏:
        if 枝 and 枝[0] == 答:
            _步加(r, f'［事件守恆］{漏[0][0]} 事件沒在步驟裡，但樹枝 {枝[2]} 也答 {答} → 放行')
            return r
        if 枝:
            return _採(r, 枝, 欄)
        return _拒(r, f'事件守恆：認得的事件句沒進帳（{漏[0][0]}）：{漏[0][1][:80]}', '【事件守恆】')
    if 餘:
        N = 餘[0]
        if 答 is None or 答.denominator != 1 or (not 0 <= 答 < N):
            if 枝 and 枝[2] == '分裝餘數':
                return _採(r, 枝, 欄)
            return _拒(r, f"所求守恆：問 left over（餘數格 0≤答<{N}），答 {r.get('答')} 對不上", '【所求守恆·餘數】')
    if 認 and 枝 and (枝[2] == '週期條件') and (枝[0] != 答):
        if re.search('(?i)\\b' + _編('守恆·所求·含贈') + '\\b', 問):
            return _採(r, 枝, 欄)
    if 枝 and 枝[0] != 答:
        r['通報'] = [*(r.get('通報') or ()), f"事件守恆提醒：樹枝 {枝[2]} 答 {枝[0]}，跟 {r.get('答')} 不同（只通報）"]
        _步加(r, f'［事件守恆］樹枝 {枝[2]} 答 {枝[0]} 跟原答不同（原答事件有進帳，只通報）')
    return r
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for q in sys.argv[1:]:
        print(樹枝(q))
