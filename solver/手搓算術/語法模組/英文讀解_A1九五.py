# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as z
import 英文讀解_A1八九 as z89
import 英文讀解_A1九四 as z94
中 = []
_拒 = z._拒
_N = '\\d+(?:\\.\\d+)?'

def 開():
    return os.environ.get('A1九五', '1') != '0' and '--不要A1九五' not in sys.argv

def _子(名):
    return os.environ.get('A1九五_' + 名, '1') != '0' and '--不要A1九五_' + 名 not in sys.argv

def _前(q):
    return z94._前(q)

def _句(s):
    return z._句(s)

def _錢們(s):
    return re.findall('\\$(' + _N + ')', s)

def _數頭(s, 頭, 冠='(?:' + _N + ')'):
    out = []
    for m in re.finditer('(?i)(?<![\\w.$])(' + 冠 + ') ', s):
        ws = re.match("(?i)((?:[a-z'-]+(?: |$)){0,3})", re.split('[.,;:?!]', s[m.end():])[0]).group(1).split()
        for k in range(min(3, len(ws))):
            if z._單(ws[k].lower().strip("'")) == 頭:
                out.append((m.group(1), s[m.start():m.end()] + ' '.join(ws[:k + 1])))
                break
    return out

def _九四(文):
    舊 = list(z94.中)
    try:
        z94.中.clear()
        return z94.算(文)
    finally:
        z94.中[:] = 舊
_項 = re.compile('There are (' + _N + ') ([a-z-]+?)s\\. Each \\2 (?:costs \\$(' + _N + ')|takes (' + _N + ') ([a-z]+)s)\\.')

def _價項(文):
    out = []
    鍵價 = {}
    for m in re.finditer('Each ([a-z-]+) costs \\$(' + _N + ')\\.', 文):
        鍵價[m.group(1)] = m.group(2)
    for m in re.finditer('There are (' + _N + ') ([a-z-]+?)s\\.', 文):
        k = m.group(2)
        if k not in 鍵價:
            raise _拒(f'正規句的 {k} 沒有價')
        out.append((m.group(1), k, 鍵價[k]))
    if not out:
        raise _拒('A1九四 沒讀出價目項')
    return out
_店 = '(?:shop|store|bakery|market|stand|vendor|cafe|café|restaurant|company|seller|merchant|boutique|deli|florist|shopkeeper|supermarket|mall|outlet|kiosk)'
_容 = '(?:set|pack|box|bag|bottle|jar|can|carton|bundle|bunch|pair|case|crate|roll|tube|packet|basket)'

def _前寫(s):
    記 = []
    if not _子('前寫'):
        return (s, 記)
    s2 = re.sub('(?i)\\b(' + _N + ') (?:different )?(?:types|kinds|varieties|sorts|flavors) of ([a-z]+)', '\\1 \\2', s)
    if s2 != s:
        記.append('種類：N types of X → N X')
        s = s2
    s2 = re.sub('(?i)(?<![\\w.$])\\d+-(?=[a-z])', '', s)
    if s2 != s:
        記.append('連字號形容詞去數字')
        s = s2
    句們 = _句(s)
    新們 = []
    改名 = {}
    for 句 in 句們:
        m = re.match("(?i)^(?:a|an|the|one) (?:[a-z'-]+ ){0,2}" + _店 + ' sells (.+?)\\.$', 句)
        if not m or 句 is 句們[-1]:
            新們.append(句)
            continue
        項們 = re.split('(?i),? and |, ', m.group(1))
        定 = []
        for 項 in 項們:
            mm = re.match('(?i)^(?:one|a|an|1) (' + _容 + ') of ((?:[a-z]+ ){0,2}[a-z]+) (?:at|for) \\$(' + _N + ') (?:each|apiece|a piece|per \\1|a \\1)$', 項)
            if mm:
                u, x, p = (mm.group(1).lower(), mm.group(2).lower(), mm.group(3))
                名 = '-'.join([z._單(w) for w in x.split()] + [u])
                改名[u, x] = 名
                定.append(f'Each {名} costs ${p}.')
                continue
            mm = re.match('(?i)^((?:[a-z]+ ){0,2}[a-z]+) (?:at|for) \\$(' + _N + ') (?:each|apiece|a piece)$', 項)
            if mm and (not re.search('\\d', mm.group(1))):
                定.append(f'Each {z._單(mm.group(1).split()[-1])} costs ${mm.group(2)}.')
                continue
            定 = None
            break
        if not 定:
            新們.append(句)
            continue
        新們.extend(定)
        記.append(f'店家句是定價：{句[:60]}')
    s = ' '.join(新們)
    for (u, x), 名 in 改名.items():
        s = re.sub('(?i)\\b(' + _N + '|one|two|three|four|five|a|an) ' + u + '(?:s|es)? of ' + re.escape(x) + '\\b', lambda m: f'{m.group(1)} {名}' + ('s' if m.group(1).lower() not in ('1', 'one', 'a', 'an') else ''), s)
    m = re.search('(?i)\\b((?:a|an|one) (' + _容 + ') of ([a-z]+)(?:,? and (?:a|an|one) (' + _容 + ') of ([a-z]+))*) (?:for|per|in) each ([a-z]+)\\b', s)
    if m:
        Z = z._單(m.group(6).lower())
        數Z = _數頭(s, Z)
        if len(數Z) == 1:
            n, 段 = 數Z[0]
            件們 = re.findall('(?i)(?:a|an|one) (' + _容 + ') of ([a-z]+)', m.group(1))
            新 = ' and '.join((f'{n} {u}s of {x}' for u, x in 件們))
            總稱句 = next((t for t in _句(s) if 段 in t), '')
            s = s[:m.start()] + 新 + s[m.end():]
            s = s.replace(段, 'the ' + 段[len(n) + 1:], 1)
            for u, x in 件們:
                s = re.sub('(?i)\\b(' + re.escape(x) + ' (?:cost|costs|are|is|were|was) \\$' + _N + ') (?:a|per|each) (?:pair|set)\\b', '\\1 a ' + u.lower(), s)
            句們 = _句(s)
            問 = 句們[-1]
            for mm in re.finditer('(?i)\\bthe ((?:[a-z]+ )?[a-z]+)\\b', 問):
                ws = mm.group(1).lower().split()
                if all((re.search('(?i)\\b' + re.escape(w) + '\\b', 總稱句) for w in ws)) and (not any((z._單(w) in {x for _, x in 件們} for w in ws))):
                    問 = 問.replace(mm.group(0), 'everything', 1)
                    break
            s = ' '.join(句們[:-1] + [問])
            記.append(f'成雙：for each {Z} × {n}')
    return (s, 記)
_得 = '(?:got|gets|get|earned|earns|earn|has|had|have|received|receives|saved|saves|won|wins|was given|were given|is given|collected|made|makes|raised|raises)'

def 算剩(q):
    s = _前(q)
    s, 記 = _前寫(s)
    句們 = _句(s)
    問 = 句們[-1]
    if not re.search('(?i)\\b(?:left|remaining|remain|remains)\\b', 問):
        raise _拒('剩：問句沒有 left／remaining')
    if re.search('(?i)\\b(?:more|fewer|less|than|each|per|every)\\b|\\d', 問):
        raise _拒('剩：問句有 more／each／數字')
    預 = []
    for k, 句 in enumerate(句們[:-1]):
        錢 = _錢們(句)
        if len(錢) == 1 and len(re.findall('\\d', re.sub('\\$' + _N, '', 句))) == 0 and (re.search('(?i)\\b' + _得 + '\\b', 句) or re.search('(?i)\\b(?:amounted to|amounts to|totaled|totalled)\\b', 句)):
            if re.search('(?i)\\b(?:cost|costs|spent|spend|spends|paid|pay|pays|bought|buy|buys|price|each|per)\\b', 句):
                continue
            預.append((k, 錢[0], 句))
    if len(預) != 1:
        raise _拒(f'剩：預算句不唯一（{len(預)}）')
    k, B, 預句 = 預[0]
    主 = re.match('^(The [a-z ]+?|They|He|She|(?:[A-Z][a-z]+)(?: [A-Z][a-z]+)?) ' + _得 + '?', 預句)
    if not 主:
        raise _拒('剩：預算句讀不出主詞')
    人 = 主.group(1)
    if 人 in ('He', 'She', 'They') or 人.startswith('The '):
        人 = 'Sam'
    人 = 人.split()[0]
    問人 = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', 問[1:]) if w not in ('I',)]
    if 問人 and 問人[0] != 主.group(1).split()[0]:
        raise _拒('剩：問句的人不是預算主詞')
    身 = 句們[:k] + 句們[k + 1:-1]
    名0 = 主.group(1).split()[0]
    for t in 身:
        if not re.search('\\d', t):
            continue
        首 = re.match('^([A-Z][a-z]+)(?: ([a-z]+))?', t)
        if not 首:
            continue
        w, w2 = (首.group(1), 首.group(2) or '')
        if w in ('His', 'Her', 'Their', 'My', 'Our') or (w not in ('He', 'She', 'They', 'It', 'The', 'A', 'An', 'Each', 'Every', 'Then', 'Also', 'After', 'Later', 'Next', 'Finally', 'There', 名0, 'We', 'I') and w2 not in ('tickets', 'ticket')):
            raise _拒(f'剩：花錢的句子主詞 {w} 不是預算主詞')
    新身 = []
    for t in 身:
        m1 = re.search('(?i)\\$(' + _N + ') (?:per|a|for each|each) (person|people|kid|child|student|guest|ticket)\\b', t)
        m2 = re.search('(?i)\\b(' + _N + ') (people|persons|kids|children|students|guests)\\b(?: (?:are|were|will be) (?:going|coming|attending)| (?:go|went|come|came|attend|attended))', t)
        if m1 and m2 and (len(re.findall('\\d', re.sub('\\$?' + _N, '#', t))) == 0) and (len(re.findall('\\$?' + _N, t)) == 2):
            新身.append(f'They buy {m2.group(1)} person-admissions at ${m1.group(1)} each.')
            記.append('每人價×人數 → N person-admissions')
        else:
            新身.append(t)
    文 = ' '.join(新身 + ['How much money did they spend?'])
    _, 式, 說, 正, _名 = _九四(文)
    if _名 != '價':
        raise _拒('剩：A1九四 不是讀成價目')
    項們 = _價項(正)
    帳 = [f'{人} has ${B}.'] + [f'{人} buys {n} {k}s at ${p} each.' for n, k, p in 項們] + [f'How much money does {人} have left?']
    帳文 = ' '.join(帳)
    值, 式2 = z89.算剩(帳文)
    return (值, 式2, f'預算 ${B} − 價目項（{說}）' + ('；' + '；'.join(記) if 記 else ''), 帳文)
_問價 = re.compile('(?i)\\bhow much (?:money )?(?:does|did|do|will|would|was|is) (?:(each|a|an|one|the) )?((?:[a-z-]+ ){0,2}?[a-z-]+) (?:cost|costs)\\b(?: (?:her|him|them|me|us|[A-Z][a-z]+))?\\??$')

def 算反推(q):
    s = _前(q)
    s, 記 = _前寫(s)
    句們 = _句(s)
    問 = 句們[-1]
    問 = re.sub('(?i)^in dollars,? ', '', 問)
    m = _問價.search(問)
    if not m:
        raise _拒('反推：問句不是 how much did (each|a|the) X cost')
    限, X = ((m.group(1) or '').lower(), m.group(2).lower())
    Xh = z._單(X.split()[-1])
    身 = ' '.join(句們[:-1])
    總, 找 = (None, Fraction(0))
    總句 = []
    mt = re.search('(?i)\\b(?:the )?total (?:cost|price|bill|amount)(?: of [^.$]*?)? (?:was|is|were|came to|comes to) \\$(' + _N + ')', 身)
    mp = re.search('(?i)\\b(?:gave|gives|give|paid|pays|pay|handed|hands|hand) (?:the (?:cashier|clerk|store|shopkeeper|seller|cashier lady) |him |her |them )?\\$(' + _N + ')(?: bill)?', 身)
    if mt and mp:
        raise _拒('反推：總額句兩種都有')
    if mt:
        總 = Fraction(mt.group(1))
        總句.append(mt.group(0))
    elif mp:
        總 = Fraction(mp.group(1))
        總句.append(mp.group(0))
        mc = re.search('(?i)\\b(?:got|gets|get|received|receives|receive) no change\\b', 身)
        mc2 = re.search('(?i)\\b(?:got|gets|get|received|receives|receive) (?:back )?\\$(' + _N + ') (?:in |as |of )?change\\b|\\b(?:got|gets|get|received|receives) \\$(' + _N + ') back\\b', 身)
        if mc and mc2:
            raise _拒('反推：找零兩種說法')
        if mc2:
            找 = Fraction(mc2.group(1) or mc2.group(2))
            總句.append(mc2.group(0))
        elif mc:
            總句.append(mc.group(0))
        else:
            raise _拒('反推：付款沒說找零')
    else:
        raise _拒('反推：沒有總額句')
    數X = _數頭(身, Xh, '(?:' + _N + '|one|a|an)')
    裸X = [x.group(0) for x in re.finditer('(?i)\\b(?:were|was|is|are|and|bought|buys|buy) ((?:[a-z-]+ ){0,2}?)([a-z-]+)\\b(?=[.,]|$)', 身) if z._單(x.group(2).lower()) == Xh]
    n = None
    去 = None
    if len(數X) == 1:
        g = 數X[0][0].lower()
        n = Fraction(1) if g in ('one', 'a', 'an') else Fraction(g)
        去 = 數X[0][1]
    elif not 數X and len(裸X) == 1 and (限 in ('the', '')):
        n = Fraction(1)
        去 = 裸X[0]
    else:
        raise _拒(f'反推：未知項 {X} 在題身找不到唯一一處')
    for t in _句(身):
        if 去 in t:
            rest = t.replace(去, ' ')
            if re.search('(?i)\\b' + re.escape(X.split()[-1]) + 's?\\b', rest):
                raise _拒('反推：未知項在同句出現兩次')
    身2 = 身
    for t in 總句:
        身2 = 身2.replace(t, ' ')
    身2 = 身2.replace(去, ' ')
    句2 = []
    for t in _句(身2):
        t = re.sub('(?i)\\s*,?\\s*\\band\\s*(?=[.,]|$)', '', t)
        t = re.sub('\\s+([.,])', '\\1', re.sub('\\s+', ' ', t)).strip()
        t = re.sub(',\\s*\\.$|,$', '.', t)
        if re.search('\\d', t):
            句2.append(t)
        elif re.search('(?i)\\b(?:only other|other|rest|remaining)\\b', t) or not t.strip(' .,'):
            continue
        else:
            句2.append(t)
    錢已 = _錢們(' '.join(句2))
    帳 = []
    說已 = ''
    if 錢已:
        整 = re.findall('(?i)\\b(?:the |a |an )?([a-z-]+) (?:cost|costs|was|were|is|are) (?:her |him |them |me |us )?\\$(' + _N + ')(?![\\w.]*\\s*(?:each|apiece|per|a |an ))', ' '.join(句2))
        if len(整) == len(錢已) and len({z._單(a.lower()) for a, _ in 整}) == len(整) and (not re.search('\\b\\d', re.sub('\\$' + _N, '', ' '.join(句2)))):
            if any((z._單(a.lower()) == Xh for a, _ in 整)):
                raise _拒('反推：未知項有整筆價')
            帳 = [f'Sam spends ${v}.' for _, v in 整]
            說已 = '整筆 ' + '、'.join((f'{a} ${v}' for a, v in 整))
        else:
            文 = ' '.join(句2 + ['How much money did she spend?'])
            _, 式, 說, 正, _名 = _九四(文)
            if _名 != '價':
                raise _拒('反推：已知項 A1九四 不是讀成價目')
            項們 = _價項(正)
            if any((Xh in k.split('-') for _, k, _p in 項們)):
                raise _拒('反推：未知項有價')
            帳 = [f'Sam buys {a} {k}s at ${p} each.' for a, k, p in 項們]
            說已 = 說
    elif re.search('\\d', ' '.join(句2)):
        raise _拒('反推：已知部分有數字但沒有錢')
    帳文 = ' '.join([f'Sam has ${z94._寫(總)}.'] + ([f'Sam spends ${z94._寫(找)}.'] if 找 else []) + 帳 + ['How much money does Sam have left?'])
    if not 帳 and (not 找):
        值, 式2 = (總, f'${z94._寫(總)}')
    else:
        值, 式2 = z89.算剩(帳文)
    if n != 1:
        if 限 not in ('each', 'a', 'an', 'one'):
            raise _拒('反推：未知項多件、問句沒問每件')
        值 = 值 / n
        式2 = f'{式2} ÷ {z94._寫(n)} {Xh}（每件＝小計÷件數）'
    elif 限 == 'each':
        raise _拒('反推：問每件但只有一件')
    return (值, 式2, f'反推：總額 ${z94._寫(總)}' + (f'−找零 ${z94._寫(找)}' if 找 else '') + (f'−已知（{說已}）' if 說已 else '') + f' → 未知 {X}' + ('；' + '；'.join(記) if 記 else ''), 帳文)

def 算比(q):
    s = _前(q)
    s, 記 = _前寫(s)
    句們 = _句(s)
    問 = 句們[-1]
    m = re.match("(?i)^how (?:many dollars |much (?:money )?)more (?:did|does|do|will|would) (?:the )?((?:[a-z'-]+ ){0,2}?[a-z'-]+) cost(?: in total| altogether)? than (?:the |did the |do the |does the )?((?:[a-z'-]+ ){0,2}?[a-z'-]+)(?: cost)?(?: in total| altogether)?\\?$", 問)
    if not m:
        raise _拒('比：問句不是 how many dollars more did A cost than B')
    A, B = (m.group(1).lower().split(), m.group(2).lower().split())
    共 = set(A) & set(B)
    A = [re.sub("'s?$", '', w) for w in A if w not in 共] or A
    B = [re.sub("'s?$", '', w) for w in B if w not in 共] or B
    身 = 句們[:-1]
    值們, 項們 = ([], [])
    for g in (A, B):
        文 = ' '.join(身 + [f"How much did the {' '.join(g)} cost?"])
        v, 式, 說, 正, 名 = _九四(文)
        if 名 != '價':
            raise _拒('比：A1九四 不是讀成價目')
        值們.append((v, 說))
        項們.append({k for _, k, _p in _價項(正)})
    if 項們[0] & 項們[1]:
        raise _拒('比：兩組重疊')
    全 = _九四(' '.join(身 + ['How much did everything cost?']))
    if {k for _, k, _p in _價項(全[3])} != 項們[0] | 項們[1]:
        raise _拒('比：兩組沒用完全部價目項')
    帳文 = f'Amy has ${z94._寫(值們[0][0])}. Bob has ${z94._寫(值們[1][0])}. How many more dollars does Amy have than Bob?'
    值, 式2 = z89.算差(帳文)
    return (值, 式2, f"比：{' '.join(A)}（{值們[0][1]}）對 {' '.join(B)}（{值們[1][1]}）" + ('；' + '；'.join(記) if 記 else ''), 帳文)

def 算加量(q):
    s = _前(q)
    句們 = _句(s)
    if len(句們) != 2:
        raise _拒('加量：要剛好一句題身＋一句問句')
    m = re.match('^([A-Z][a-z]+) (?:took|takes|spent|spends|needed|needs) (' + _N + ') (minutes?|hours?|days?|weeks?) to ([a-z]+) (' + _N + ') ([a-z]+)\\.$', 句們[0])
    if not m:
        raise _拒('加量：題身不是 S took T U to V N X')
    S, T, U, V, N, X = m.groups()
    問 = 句們[1]
    mm = re.search('(?i)\\b(?:if|when) (?:she|he|they|' + S + ') (?:paints?|[a-z]+s?) (' + _N + ') more ([a-z]+)\\b', 問)
    if not mm or z._單(mm.group(2).lower()) != z._單(X.lower()):
        raise _拒('加量：問句沒有 M more X')
    M = mm.group(1)
    全 = bool(re.search('(?i)\\ball (?:the |of the |of her |of his )?' + re.escape(X.lower()) + '\\b|\\btotal\\b', 問))
    if re.search('(?i)\\b(?:twice|half|faster|slower|than|each|per|every)\\b|%', s):
        raise _拒('加量：有關係詞')
    if not re.search('(?i)\\b(?:time|how long|how many ' + U.rstrip('s') + 's?)\\b', 問):
        raise _拒('加量：不是問時間')
    文 = f'It took {S} {T} {U} to {V} {N} {X}. How long would it take {S} to {V} {M} {X}?'
    v, 式, 說, 正, 名 = _九四(文)
    if 名 != '率':
        raise _拒('加量：A1九四 沒讀成同率')
    if 全:
        值 = v + Fraction(T)
        式 = f'{式}；全部＝原本 {T} {U} ＋ 再做 {z94._寫(v)} = {z94._寫(值)}'
    else:
        值 = v
    return (值, 式, f'加量：{說}' + ('（all／total → 加回原本時間）' if 全 else ''), 正)
_讀法們 = [('剩', 算剩), ('反推', 算反推), ('比', 算比), ('加量', 算加量)]

def _前寫價(q):
    s = _前(q)
    s2, 記 = _前寫(s)
    if not 記:
        raise _拒('前寫：沒改到')
    v, 式, 說, 文, 名 = _九四(s2)
    return (v, 式, f"前寫（{'；'.join(記)}）→ A1九四 {名}：{說}", 文)
_讀法們.append(('前寫', _前寫價))

def _九七(q):
    import 英文讀解_A1九七 as z97
    x = z97.算(q)
    if not x:
        raise _拒('九七：沒有讀法')
    return x
_讀法們.append(('九七', _九七))

def _百(q):
    import 英文讀解_A1百 as z100
    v, 說, 名, 文 = z100.算(q)
    return (v, 名, 說, 文)
_讀法們.append(('百', _百))

def _百一(q):
    import 英文讀解_A1百一 as z101
    v, 說, 名, 文 = z101.算(q)
    return (v, 名, 說, 文)
_讀法們.append(('百一', _百一))

def _百二(q):
    import 英文讀解_A1百二 as z102
    try:
        v, 說, 名, 文 = z102.算(q)
    except z102._拒:
        raise
    except Exception as e:
        raise _拒(f'百二 例外 {type(e).__name__}') from e
    return (v, 名, 說, 文)
_讀法們.append(('百二', _百二))

def _百三(q):
    import 英文讀解_A1百三 as z103
    if not z103.開():
        raise _拒('百三 關')
    try:
        v, 說, 名, 文 = z103.算(q)
    except z103._拒:
        raise
    except Exception as e:
        raise _拒(f'百三 例外 {type(e).__name__}') from e
    return (v, 名, 說, 文)
_讀法們.append(('百三', _百三))

def 算(q):
    因們 = []
    for 名, f in _讀法們:
        if not _子(名):
            continue
        try:
            值, 式, 說, 文 = f(q)
        except (_拒, z89._拒) as e:
            因們.append(f'{名}：{e}')
            continue
        if 值 <= 0 and (not (值 == 0 and 名 == '百三' and ('投入（剩下那批）0 ' in str(說)))):
            因們.append(f'{名}：答不為正')
            continue
        if (值 * 100).denominator != 1:
            因們.append(f'{名}：答不是兩位小數')
            continue
        return (值, 式, 說, 文, 名)
    raise _拒('｜'.join(因們) or '沒有讀法')

def 解(q):
    if 中 or not 開():
        return None
    中.append(1)
    try:
        值, 式, 說, 文, 名 = 算(q)
    except Exception:
        return None
    finally:
        中.pop()
    v = int(值) if 值.denominator == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1九五 {名}：{說}）', f'（正規句：{文}）', f'（DP：{式}）', f'答：{v}']}

def 拒因(q):
    try:
        算(q)
        return None
    except (_拒, z89._拒) as e:
        return str(e)
    except Exception as e:
        return f'例外 {type(e).__name__}: {e}'

def 適用(題文):
    try:
        t = 題文 or ''
        return bool(re.search('\\$|\\b(?:took|takes|spent|needed) \\S+ (?:minutes?|hours?|days?|weeks?) to\\b', t)) or bool(re.search('\\d', t))
    except Exception:
        return False
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            try:
                print(算(a))
            except (_拒, z89._拒) as e:
                print('拒：', e)
