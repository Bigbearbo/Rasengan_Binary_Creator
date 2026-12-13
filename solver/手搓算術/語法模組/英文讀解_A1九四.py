# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as z
import 英文讀解_A1九六 as _96
import 英文讀解_A1九七 as _97
中 = []
_拒 = z._拒

def 開():
    return os.environ.get('A1九四', '1') != '0' and '--不要A1九四' not in sys.argv

def _子(名):
    return os.environ.get('A1九四_' + 名, '1') != '0' and '--不要A1九四_' + 名 not in sys.argv
_N = '\\d+(?:\\.\\d+)?'
_人頭 = z._上位表['person'] | {'people', 'friend', 'person', 'sibling', 'cousin', 'classmate', 'roommate', 'coworker', 'colleague'}
_時 = z._時 | {'min', 'hr'}

def _寫(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    for k in range(1, 5):
        if (v * 10 ** k).denominator == 1:
            return f'{float(v):.{k}f}'
    return f'{v.numerator}/{v.denominator}'

def _句(s):
    return z._句(s)

def _前(q):
    s = z._正規(q)
    s = re.sub('(?<![\\w.$])(\\d+(?:\\.\\d+)?)\\$', '$\\1', s)
    s = re.sub('\\$\\s+(\\d)', '$\\1', s)
    s = re.sub('(?i)\\bzero\\b', '0', s)
    s = re.sub('\\s+', ' ', s).strip()
    return s

def _數們(s):
    return re.findall('(?<![\\w.$/-])\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w-]*[A-Za-z])', s)

def _切問(s):
    句們 = _句(s)
    if not 句們:
        raise _拒('句數不足')
    問 = 句們[-1]
    if not (問.endswith('?') or re.match('(?i)^(?:calculate|find|determine|compute|what)\\b', 問)):
        raise _拒('最後一句不是問句')
    條 = []
    主 = 問
    m = re.match('(?i)^(?:if|given that|assuming|knowing that) (.+?),? (?:then )?((?:how|what|calculate|find|determine)\\b.*)$', 主)
    if m:
        條.append(m.group(1))
        主 = m.group(2)
    m = re.match('(?i)^(.*?\\b(?:how|what)\\b.*?),? (?:if|when|assuming) (.+?)\\??$', 主)
    if m:
        條.append(m.group(2))
        主 = m.group(1) + '?'
    if len(句們) < 2 and (not 條):
        raise _拒('句數不足')
    return (句們[:-1], 主, 條)

def _DP(文, 准加=True, 上限=10):
    舊 = z._量上限
    z._量上限 = 上限
    try:
        return z.算(文, 准加=准加)
    finally:
        z._量上限 = 舊

def _字(s):
    return re.findall("\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?|[A-Za-z][A-Za-z'-]*|[,;:.?!]", s)

def _NP(字們, i):
    頭, j = z._片語(字們, i)
    if not 頭:
        罐 = _97.罐頭(字們, i)
        if not 罐:
            return None
        頭, j = 罐
    mods = [z._單(re.sub("'s?$", '', w.lower())) for w in 字們[i:j - 1]]
    of = None
    if j + 1 < len(字們) and 字們[j].lower() == 'of':
        h2, j2 = z._片語(字們, j + 1)
        if h2:
            of, j = (h2, j2)
    return (mods, 頭, of, j)
_非件 = {'dollar', 'cent', 'time', 'star', 'percent', 'year', 'month', 'week', 'day', 'hour', 'minute', 'second', 'mile', 'foot', 'inch', 'type', 'kind', 'different', 'total'}
_泛 = {'money', 'dollar', 'total', 'amount', 'cost', 'price', 'everything', 'all', 'bill', 'order', 'item', 'thing', 'supply', 'rental', 'rent', 'spend', 'pay', 'need', 'much', 'many', 'will', 'did', 'does', 'do', 'is', 'was', 'the', 'in', 'on', 'for', 'of', 'he', 'she', 'they', 'it', 'her', 'his', 'their', 'altogether', 'together', 'how', 'what', 'would', 'be', 'have', 'has', 'had', 'to', 'a', 'an', 'you', 'we', 'i', 'cost', 'spent', 'paid', 'pays', 'spends', 'costs', 'need', 'needs', 'purchase', 'buy', 'bought', 'dollars', 'all', 'in', 'at', 'with', 'this', 'that', 'these', 'those', 'and', 'or', 'by', 'from', 'out', 'up', 'your', 'our', 'my', 'its', 'were', 'are', 'been', 'being', 'can', 'could', 'should', 'must', 'shall', 'may', 'might', 'if', 'so', 'then', 'there', 'here'}

class _件:

    def __init__(self, n, mods, head, of, 句號, 位):
        self.n, self.mods, self.head, self.of, self.句號, self.位 = (n, [m for m in mods if m], head, of, 句號, 位)
        self.價 = None

    def 名(self):
        return ' '.join(self.mods + [self.head] + ([f'of {self.of}'] if self.of else []))

class _價:

    def __init__(self, v, mods, head, of, 單位, 尾名, 行內=None):
        self.v, self.mods, self.head, self.of, self.單位, self.尾名, self.行內 = (v, [m for m in mods if m], head, of, 單位, 尾名, 行內)

    def 名(self):
        return ' '.join(self.mods + [self.head] + ([f'of {self.of}'] if self.of else []))

def _np字(t):
    t = re.sub('(?i)^and\\s+', '', t.strip())
    t = re.sub('(?i)^(?:each|every|a|an|one|1|the|his|her|their|its)\\s+', '', t)
    t = re.sub('(?i)\\s+(?:rental|rent)$', '', t)
    if ' of ' in t:
        前, of = t.split(' of ', 1)
        of = z._單(of.split()[-1].lower())
    else:
        前, of = (t, None)
    w = [re.sub("'s?$", '', x.lower()) for x in 前.split()]
    if not w or not all((re.fullmatch('[a-z][a-z-]*', x) for x in w)):
        return None
    if any((x in z._名停 - {'each'} for x in w)):
        return None
    return ([z._單(x) for x in w[:-1]], z._單(w[-1]), of)

def _幹(w):
    return z._幹(z._單(w))

def _配(c, p):
    if p.行內 is not None:
        return 0
    ch, ph = (_幹(c.head), _幹(p.head))
    cof = _幹(c.of) if c.of else None
    pof = _幹(p.of) if p.of else None
    分 = 0
    if pof:
        if cof != pof or ch != ph:
            return 0
        分 = 3
    elif ch == ph or (len(ph) >= 4 and len(ch) >= 4 and (ph in ch or ch in ph)):
        分 = 2
    elif cof and cof == ph and (p.尾名 is None or _幹(p.尾名) == ch):
        分 = 2
    elif _幹(c.head) in {_幹(m) for m in p.mods}:
        分 = 2
        return 分
    else:
        return 0
    if p.mods and c.mods:
        if not {_幹(m) for m in p.mods} & {_幹(m) for m in c.mods}:
            return 0
        分 += 1
    elif p.mods and (not c.mods):
        分 -= 1
    if p.尾名 and _幹(p.尾名) not in (ch, cof, ph):
        return 0
    return max(分, 0)
_價動 = '(?:costs?|is|are|was|were|sells? for|sold for|goes for|go for|priced at|rental (?:is|was)|rent (?:is|was|costs?))'
_定義 = re.compile("(?i)(?:(?<=^)|(?<=\\. )|(?<=, )|(?<=; )|(?<=and )|(?<=that )|(?<=if )|(?<=: )|(?<=while ))((?:(?:each|every|a|an|one|1|the) )?(?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*(?: of [a-z][a-z'-]*)?) " + _價動 + ' \\$(' + _N + ')(?: (each|apiece|a piece)| (?:per|a|an|each|for each|for every) ([a-z]+))?(?=[ ,.;?!]|$)')
_省略 = re.compile("(?i)(?:, |, and |and )((?:each|every|a|an|one) (?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*(?: of [a-z][a-z'-]*)?) \\$(" + _N + ')(?: (each|apiece))?(?=[ ,.;?!]|$)')
_時定義 = re.compile('(?i)\\bit (?:takes|took|will take) (?:(?:him|her|them|me|us|[A-Z][a-z]+) )?(' + _N + ") (minutes?|hours?|seconds?|days?) to [a-z]+(?: [a-z]+)? (?:a|an|one|1|each) ((?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*(?: of [a-z][a-z'-]*)?)(?=[ ,.;?!]|$)")
_時省 = re.compile('(?i)(?:(?<=, )|(?<=, and )|(?<= and ))(' + _N + ") (minutes?|hours?|seconds?|days?) to [a-z]+(?: [a-z]+)? (?:a|an|one|1|each) ((?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*(?: of [a-z][a-z'-]*)?)(?=[ ,.;?!]|$)")

def _讀價(s):

    def _遮(m):
        return re.sub('(?i)(?<![\\w.$])(?:one|1)(?= [a-z])', 'a', m.group(0))
    for rx in (_定義, _時定義, _時省):
        s = rx.sub(_遮, s)
    字們 = _字(s)
    句號 = 0
    件們, 價們 = ([], [])
    i = 0
    while i < len(字們):
        w = 字們[i]
        if w in '.?!':
            句號 += 1
        if re.fullmatch(_N, w):
            r = _NP(字們, i + 1)
            if r and r[1] not in _非件 and (r[1] not in _時):
                mods, head, of, j = r
                c = _件(Fraction(w), mods, head, of, 句號, i)
                件們.append(c)
                k = j
                if k + 2 < len(字們) and 字們[k].lower() in ('on', 'in') and re.fullmatch('[A-Za-z][A-Za-z-]*', 字們[k + 1]) and (字們[k + 2].lower() in ('for', 'at')):
                    c.mods = c.mods + [字們[k + 1].lower()]
                    k += 2
                if k < len(字們) and 字們[k] == ',':
                    k += 1
                連 = ' '.join(字們[k:k + 3]).lower()
                m = re.match('(at|for|priced at|that cost|that costs|which cost|which costs|that are|costing|that is|which are)\\b', 連)
                if m:
                    k += len(m.group(1).split())
                    if k < len(字們) and 字們[k].startswith('$'):
                        P = Fraction(字們[k][1:])
                        尾 = ' '.join(字們[k + 1:k + 3]).lower()
                        mm = re.match('(each|apiece|a piece)\\b(?: ([a-z]+))?|(?:per|a|an|each|for each|for every) ([a-z]+)', 尾)
                        尾名 = None
                        有每 = False
                        if mm:
                            有每 = True
                            尾名 = mm.group(3) or (mm.group(2) if mm.group(2) and mm.group(2) not in z._名停 and (mm.group(2) not in ('and',)) else None)
                        if 尾名 and _幹(尾名) not in (_幹(head), _幹(of) if of else None) and (z._單(尾名) not in ('plate', 'pack', 'piece', 'box', 'tray', 'liter', 'set')):
                            raise _拒(f'行內價的每件名 {尾名} 和件數物對不上')
                        c.價 = _價(P, mods, head, of, 'dollar', 尾名, 行內=(有每, m.group(1)))
                        價們.append(c.價)
                        i = k + 1
                        continue
                    if k < len(字們) and re.fullmatch(_N, 字們[k]):
                        pass
        i += 1
    for c in 件們:
        if c.價 and c.價.行內 and (not c.價.行內[0]):
            if c.價.行內[1] in ('for', 'costing'):
                raise _拒('N X for $P 沒寫 each（可能是總價）')
            同句 = [d for d in 件們 if d.句號 == c.句號 and d is not c and d.價 and d.價.行內 and d.價.行內[0]]
            if not 同句:
                raise _拒('N X that cost $P 沒寫 each（同句別項也沒 each）')
    for m in list(_定義.finditer(s)) + list(_省略.finditer(s)):
        np = _np字(m.group(1))
        if not np:
            continue
        尾名 = m.group(4) if m.re is _定義 else None
        if 尾名 and 尾名.lower() in ('day', 'week', 'month', 'year', 'hour', 'minute', 'night', 'person', 'month'):
            raise _拒(f'價是期間率 per {尾名}')
        價們.append(_價(Fraction(m.group(2)), np[0], np[1], np[2], 'dollar', 尾名))
    時們 = list(_時定義.finditer(s))
    if 時們:
        時們 += list(_時省.finditer(s))
    for m in 時們:
        np = _np字(m.group(3))
        if np:
            價們.append(_價(Fraction(m.group(1)), np[0], np[1], np[2], z._單(m.group(2)), None))
    return (件們, 價們, s)
_價擋 = re.compile('(?i)%|\\bpercent|\\bdiscount|\\btax\\b|\\btip\\b|\\boff\\b|\\bcoupon|\\bon sale\\b|\\bdozen|\\bchange\\b|\\bleft\\b|\\bremain|\\bsave[ds]?\\b|\\bprofit|\\bcheaper|\\bmore expensive|\\bless expensive|\\bthan\\b|\\bmore\\b|\\bless\\b|\\bfewer\\b|\\btwice\\b|\\bhalf\\b|\\bdouble|\\bgave\\b|\\bgive[sn]?\\b|\\bate\\b|\\beaten\\b|\\bsold\\b|\\bsells?\\b|\\breturn|\\brefund|\\bowe|\\bbudget|\\bearn|\\bwage|\\bevery (?:other|\\d)|\\bonly\\b|\\bfree\\b|\\bdeposit|\\bshipping|\\bfee\\b|\\bdelivery|\\bper (?:day|week|month|hour|night|year)\\b|\\b(?:a|each|every) (?:day|week|month|night|year)\\b|\\bdaily\\b|\\bweekly\\b|\\bmonthly\\b|\\binstead\\b|\\bwould have\\b|\\bplan(?:s|ned)? to\\b|\\bshould\\b|\\balready\\b|\\b(?:read|reads|wrote|lost|found|made|baked|cooked|borrowed|received|won|owns?|owned)\\b|\\bremaining\\b|\\bthe rest\\b|\\bbetween\\b|\\bor\\b|\\bdifferently\\b')
_各買 = re.compile('(?i)\\b(?:both|they|we|and [A-Za-z]+) each\\b|\\beach (?:of them |of us )?(?:buy|bought|get|got|take|took|pay|paid|have|had|order|ordered|purchase[sd]?|rent(?:ed)?)s?\\b|\\beach of (?:his|her|their|the) [a-z]+\\b')

def 算價(q):
    s = _前(q)
    s = _96.店價改寫(s)
    if _價擋.search(re.sub('(?i)\\bsplit the bill equally|\\bshare the bill equally|\\bsplit (?:the cost )?evenly', ' ', s)):
        raise _拒('價：題中有 折扣／稅／找零／剩／比較／賣／給 等（不是單純價目）')
    if _各買.search(re.sub('(?i)\\beach of them (?:pay|contribute)\\b(?=.*\\b(?:split|share)\\b.*\\b(?:equally|evenly)\\b)', ' ', s)):
        raise _拒('價：多人各買')
    陳, 主, 條 = _切問(s)
    主l = 主.lower()
    if not re.search('(?i)\\bhow much\\b|\\bhow many dollars\\b|\\b(?:total|the|average) (?:amount|cost|price|bill)\\b|\\bhow long\\b|\\bhow many (?:minutes|hours|seconds)\\b', 主):
        raise _拒('價：不是問錢／時間')
    分 = bool(re.search('(?i)\\b(?:split|share)\\b.*\\b(?:equally|evenly)\\b|\\bequally\\b|\\bevenly\\b', s))
    if re.search('(?i)\\b(?:split|splits|share|shares|shared|divide|divides|divided)\\b', s) and (not 分):
        raise _拒('價：分攤但沒說均分（splits the cost with his friends）')
    m = re.search('(?i)\\b(?:did|does|do|will|would|must|should) (?:the |his |her |their )([a-z]+)\\b', 主)
    if m and (not re.search('(?i)\\b' + re.escape(z._單(m.group(1))), ' '.join(陳 + 條))) and (not (_96.開('總稱主語') and m.group(1).lower() in _96.總稱主語)):
        raise _拒(f'價：所求主語 {m.group(1)} 題中沒有')
    均 = bool(re.search('(?i)\\baverage (?:price|cost)\\b.*\\bper ([a-z]+)', 主))
    if re.search('(?i)\\beach\\b|\\bper\\b|\\baverage\\b', 主) and (not (分 or 均)):
        raise _拒('價：所求帶 each／per（每份）')
    主 = _96.去重述(主, ' '.join(陳 + 條))
    主l = 主.lower()
    件們, 價們, 全文 = _讀價(' '.join(陳 + 條 + [主]))
    if not 價們:
        raise _拒('價：沒有價目句')
    數 = _數們(全文)
    if len(數) != len(件們) + len(價們):
        raise _拒(f'價：有數字沒讀成件數／價（{len(數)} 個數、件 {len(件們)}、價 {len(價們)}）')
    人數 = []
    for c in 件們:
        if c.價:
            continue
        分們 = sorted(((_配(c, p), k) for k, p in enumerate(價們)), reverse=True)
        if not 分們 or 分們[0][0] == 0:
            if c.head in _人頭 and (not c.of):
                人數.append(c)
                continue
            raise _拒(f'價：件數 {c.n} {c.名()} 配不到價')
        if len(分們) > 1 and 分們[1][0] == 分們[0][0]:
            raise _拒(f'價：件數 {c.n} {c.名()} 配到兩個價')
        c.價 = 價們[分們[0][1]]
    無定義 = 全文
    for rx in (_定義, _省略, _時定義, _時省):
        無定義 = rx.sub(' ', 無定義)
    頭們 = {_幹(p.head) for p in 價們} | {_幹(c.head) for c in 件們 if c.價}
    for mm in re.finditer('(?i)\\b(?:a|an|another)\\s+([a-z][a-z-]*)(?:\\s+([a-z][a-z-]*))?', 無定義):
        if {_幹(mm.group(1)), _幹(mm.group(2) or '')} & 頭們 and (not re.match('(?i)\\s*(?:each|apiece|piece)\\b', 無定義[mm.end():])):
            raise _拒(f'價：沒寫數的一件 {mm.group(0)}')
    用價 = {id(c.價) for c in 件們 if c.價}
    for p in 價們:
        if id(p) not in 用價:
            raise _拒(f'價：價 {p.v} {p.名()} 沒有件數')
    單位們 = {p.單位 for p in 價們}
    if len(單位們) != 1:
        raise _拒('價：錢和時間混在一起')
    單位 = 單位們.pop()
    問時 = bool(re.search('(?i)\\bhow long\\b|\\bhow many (?:minutes|hours|seconds)\\b', 主))
    if 問時 != (單位 != 'dollar'):
        raise _拒('價：所求單位和價的單位不同')
    人名 = set()
    for t in 陳 + 條:
        if re.search('\\d', t):
            人名 |= {w for w in re.findall('(?<![-\\w])([A-Z][a-z]+)\\b(?!-)', t) if w not in z._非人大寫 and w.lower() not in z._名停 | z._虛 | {'each', 'every', 'there', 'it', 'one', 'child', 'adult', 'spam', 'english', 'french'}}
    問人 = {w for w in re.findall('(?<!^)\\b([A-Z][a-z]+)\\b', 主) if w not in z._非人大寫 and w not in ('How', 'What', 'I')}
    if len(人名) >= 2 and (問人 and len(問人 & 人名) == 1 or not re.search('(?i)\\b(?:their|they|them|together|altogether|in all|in total|both)\\b', 主)):
        raise _拒('價：題中多人、問句沒問合計')
    if 問人 - 人名 and 人名:
        raise _拒('價：問句的人題身沒有')
    組 = []
    for c in 件們:
        if c.價 and all((c.價 is not g for g in 組)):
            組.append(c.價)
    問字 = {_幹(w) for w in re.findall('[a-z][a-z-]*', 主l)} - {_幹(w) for w in _泛} - {_幹(c.head) for c in 人數}
    問字 |= _97.罐問字(主l)

    def _中(g, w):
        return any((_幹(c.head) == w or (c.of and _幹(c.of) == w) for c in 件們 if c.價 is g)) or _幹(g.head) == w or (len(w) >= 4 and any((w in _幹(c.head) or _幹(c.head) in w for c in 件們 if c.價 is g)))
    點 = [g for g in 組 if any((_中(g, w) for w in 問字))]
    全類 = _97.全類(主, ' '.join(陳 + 條))
    if 全類:
        點 = []
    for mm in [] if 全類 else re.finditer('(?i)\\b(?:the|all the|all of the|on|for|of) ((?:[a-z][a-z-]* ){0,2}[a-z][a-z-]*)', 主):
        h = mm.group(1).split()[-1].lower()
        if _幹(h) in {_幹(w) for w in _泛} or h in z._名停 or z._單(h) in _人頭 or (z._單(h) in z._時):
            continue
        if not any((_中(g, _幹(h)) for g in 組)):
            raise _拒(f'價：所求的 {h} 對不到任何一項')
    if 點 and len(點) < len(組):
        if not re.search('(?i)\\b(?:the|all the|on the|for the|of the)\\s+(?:[a-z-]+ )?[a-z-]+', 主):
            raise _拒('價：所求點名部分物但不是 the X')
        組 = 點
    鍵 = {}
    for g in 組:
        cs = [c for c in 件們 if c.價 is g]
        基 = cs[0].of + '-' + cs[0].head if cs[0].of else cs[0].head
        if any(((d.of + '-' + d.head if d.of else d.head) == 基 for h in 組 if h is not g for d in 件們 if d.價 is h)):
            尾 = '-' + 'abcdefghij'[len(鍵) % 10] if _96.開('均價') else f'-{len(鍵)}'
            基 = '-'.join(cs[0].mods + [基]) if cs[0].mods else 基 + 尾
        鍵[id(g)] = re.sub('[^a-z-]', '', 基.lower()) + '-item'
    if len(set(鍵.values())) != len(鍵):
        raise _拒('價：鍵名撞名')
    行 = []
    for g in 組:
        k = 鍵[id(g)]
        for c in 件們:
            if c.價 is g:
                行.append(f'There are {_寫(c.n)} {k}s.')
        if 單位 == 'dollar':
            行.append(f'Each {k} costs ${_寫(g.v)}.')
        else:
            行.append(f'Each {k} takes {_寫(g.v)} {g.單位}s.')
    問 = 'How much money is spent?' if 單位 == 'dollar' else f'How many {單位}s does it take?'
    文 = ' '.join(行 + [問])
    try:
        值, 式 = _DP(文, 准加=True)
        多 = False
    except _拒 as e:
        if '量太多' not in str(e) or not _97.開('分項') or len(組) < 2:
            raise
        多 = True
    if 多:
        值, 式們 = (Fraction(0), [])
        for g in 組:
            k = 鍵[id(g)]
            小 = [f'There are {_寫(c.n)} {k}s.' for c in 件們 if c.價 is g]
            小.append(f'Each {k} costs ${_寫(g.v)}.' if 單位 == 'dollar' else f'Each {k} takes {_寫(g.v)} {g.單位}s.')
            v1, s1 = _DP(' '.join(小 + [問]), 准加=True)
            值 += Fraction(v1)
            式們.append(f'({s1})')
        式 = '+'.join(式們) + '（分項小計合計邊）'
    說 = '；'.join((f'{_寫(g.v)} {單位}/{鍵[id(g)]}' for g in 組))
    if 分:
        if len(人數) != 1:
            raise _拒('價：均分要剛好一個人數')
        n = 人數[0].n
        值 = 值 / n
        式 = f'{式} ÷ {_寫(n)} {人數[0].head}（均分邊）'
    elif 人數:
        raise _拒('價：有人數沒用到')
    if 均:
        cnt = sum((c.n for c in 件們 if c.價 in 組))
        值 = 值 / cnt
        式 = f'{式} ÷ {_寫(cnt)} 件（平均單價邊＝合計錢÷合計件數）'
    return (值, 式, f'價目讀成率：{說}', 文)
_率句們 = [(re.compile('(?i)\\bit (?:takes|took) (?:(?:him|her|them|me|us|[A-Z][a-z]+) )?(' + _N + ') (minutes?|hours?|seconds?|days?|weeks?) to ([a-z]+) (' + _N + ") ((?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*(?: of [a-z][a-z'-]*)?)(?=[ ,.;?!]|$)"), 'tvnx'), (re.compile('(?i)\\b(?:during|in) (' + _N + ') (minutes?|hours?|seconds?|days?|weeks?), ([a-z ]+?) (?:can |could |will )?([a-z]+) (' + _N + ") ((?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*)(?=[ ,.;?!]|$)"), 'tsvnx'), (re.compile('(?i)\\b([A-Za-z][a-z ]*?) (?:can |could )?([a-z]+) (' + _N + ") ((?:[a-z][a-z'-]* ){0,2}?[a-z][a-z'-]*) in (" + _N + ') (minutes?|hours?|seconds?|days?|weeks?)(?=[ ,.;?!]|$)'), 'svnxt'), (re.compile('(?i)\\b([a-z][a-z ]*?) (?:running|working|used|operating) for (' + _N + ') (minutes?|hours?|days?) (?:would|will|can) ([a-z]+) (' + _N + ') ([a-z]+)(?=[ ,.;?!]|$)'), 'xtvny')]

def 算率(q):
    s = _前(q)
    if re.search('(?i)%|\\bpercent|\\btwice\\b|\\bhalf\\b|\\bthan\\b|\\bmore\\b|\\bless\\b|\\bfewer\\b|\\bleft\\b|\\bfaster\\b|\\bslower\\b|\\bevery\\b|\\bper\\b|\\beach\\b|\\baverage\\b', s):
        raise _拒('率：有關係詞／每／per（交別的讀法）')
    句們 = _句(s)
    if len(句們) < 2:
        raise _拒('率：句數不足')
    命 = None
    for k, 句 in enumerate(句們[:-1]):
        for rx, 型 in _率句們:
            m = rx.search(句)
            if not m:
                continue
            g = m.groups()
            if 型 == 'tvnx':
                T, U, V, N, X = (g[0], g[1], g[2], g[3], g[4])
                主 = ''
            elif 型 == 'tsvnx':
                T, U, 主, V, N, X = g
            elif 型 == 'svnxt':
                主, V, N, X, T, U = g
            else:
                主, T, U, V, N, X = (g[0], g[1], g[2], g[3], g[4], g[5])
            if 命 is not None:
                raise _拒('率：兩個率句')
            if len(_數們(句)) != 2:
                raise _拒('率：率句不只兩個數')
            X0 = X.split(' of ')[0].split()[-1]
            if z._單(X0) in z._時 or z._單(X0) in ('dollar', 'cent'):
                raise _拒('率：率的物是時間／錢')
            率 = Fraction(N) / Fraction(T)
            新句 = f"{(主.strip() + ' ' if 主.strip() and 型 != 'xtvny' else 'The ' + 主.strip() + ' ' if 型 == 'xtvny' else 'It ')}{V} {_寫(率)} {X} per {z._單(U)}."
            命 = (k, 新句, f'{N} {X} / {T} {U} → {_寫(率)} {X} per {z._單(U)}')
            break
    if 命 is None:
        raise _拒('率：沒有率句')
    k, 新句, 說 = 命
    問 = 句們[-1]
    問 = re.sub('(?i),? ?(?:at|with) (?:the|this|that) same (?:rate|pace|speed)\\b,?', ' ', 問)
    問 = re.sub('(?i),? ?if (?:he|she|it|they) (?:would )?keeps? (?:his|her|its|their) efficiency\\b', '', 問)
    if re.search('(?i)\\badditional\\b', 問):
        if len(re.findall('(?i)\\badditional\\b', 問)) != 2:
            raise _拒('率：additional 只有一邊')
        問 = re.sub('(?i)\\ban additional\\b', '', 問)
        問 = re.sub('(?i)\\badditional\\b', '', 問)
    問 = re.sub('\\s+', ' ', 問).strip()
    問 = re.sub('^(?:,\\s*)', '', 問)
    if not 問[:1].isupper():
        問 = 問[:1].upper() + 問[1:]
    m = re.match('(?i)^(how (?:long|many [a-z]+|much [a-z]+)) (will|would|does|did|do) it take (?:(him|her|them|[A-Z][a-z]+) )?to ([a-z]+) (?:the |an? )?(' + _N + ') ([a-z ]+?)\\?$', 問)
    if m:
        新問 = f'{m.group(5)} {m.group(6)} are {m.group(4)}ed. {m.group(1)[:1].upper()}{m.group(1)[1:]} {m.group(2)} it take?'
        問 = 新問
    文 = ' '.join(句們[:k] + [新句] + 句們[k + 1:-1] + [問])
    值, 式 = _DP(文, 准加=False, 上限=7)
    return (值, 式, f'同率縮放讀成率：{說}', 文)

def 算均(q):
    s = _前(q)
    陳, 主, 條 = _切問(s)
    m = re.search('(?i)\\baverage (?:number of |amount of |amount, in |)?([a-z]+)', 主)
    if not m:
        raise _拒('均：不是問平均')
    if re.search('(?i)\\bper (?:day|week|month|year|hour|minute)\\b|\\ba (?:day|week|month)\\b|\\b(?:daily|weekly|monthly)\\b', 主) or re.search('(?i)\\baverage (?:price|cost|speed|rate)\\b', 主):
        raise _拒('均：問每期／單價／速率平均（不是列表平均）')
    if re.search('(?i)%|\\bpercent|\\btwice\\b|\\bthrice\\b|\\bdoubled?\\b|\\btripled?\\b|\\bhalf\\b|\\bthan\\b|\\bmore\\b|\\bless\\b|\\bfewer\\b|\\bleft\\b|\\beach\\b(?! (?:of them|person|one))|\\bper\\b|\\btimes\\b|\\bsame\\b|\\bagain\\b|\\banother\\b|\\bonly\\b', ' '.join(陳 + 條)):
        raise _拒('均：題身有關係詞／每')
    體 = 陳 + 條
    數們 = _數們(' '.join(體 + [主]))
    if len(_數們(主)) or len(數們) < 2:
        raise _拒('均：數不夠或問句帶數')
    單們, 值們 = ([], [])
    for t in 體:
        for mm in re.finditer("(?<![\\w.$/-])(\\d+(?:\\.\\d+)?)(?![\\w-]*[A-Za-z])( [a-z][a-z'-]*)?", t):
            w = (mm.group(2) or '').strip()
            if w and w not in z._名停:
                單們.append(z._單(w))
            else:
                mt = re.search('(?i)\\b([a-z]+) (?:is|was|were|are) ' + re.escape(mm.group(1)) + '\\b', t)
                if not mt:
                    單們.append('')
                else:
                    單們.append(z._單(mt.group(1).lower()))
            值們.append(Fraction(mm.group(1)))
    if len(值們) != len(數們):
        raise _拒('均：數沒讀齊')
    if '' in 單們 and len(set(單們)) == 1:
        raise _拒('均：讀不出單位')
    有 = [u for u in 單們 if u]
    if len(set(有)) != 1:
        raise _拒(f'均：單位不一 {sorted(set(單們))}')
    U = 有[0]
    if 單們.count('') > 0:
        raise _拒('均：有數沒單位')
    問U = z._單(m.group(1).lower())
    if 問U not in (U, 'temperature', 'rainfall', 'amount') and (not re.search('(?i)\\bin ' + re.escape(U[:4]), 主)):
        if 問U != U:
            raise _拒(f'均：問的 {問U} 和題身 {U} 不同')
    文 = ' '.join((f'There are {_寫(v)} {U}-units.' for v in 值們)) + f' How many {U}-units are there in total?'
    和, 式 = _DP(文, 准加=True)
    return (和 / len(值們), f'{式} ÷ {len(值們)} 個（平均邊＝總和÷個數）', f'列表平均：{len(值們)} 個 {U}', 文)
_實 = '(?:has|have|had|ate|eats?|eaten|rode|rides?|ran|runs?|finished(?: it)?|scored?|scores|collected|collects?|picked|picks?|caught|catches|found|finds?|made|makes?|bought|buys?|read|reads|got|gets?|owns?|owned|baked|bakes?|sold|sells?|drew|draws?|wrote|writes?|saved|saves?|swam|swims?|walked|walks?|jumped|jumps?|did|does|won|wins?|earned|earns?|grew|grows?|planted|plants?|counted|counts?|needs?|needed|spent|spends?|kicked|kicks?|threw|throws?|sang|sings?|watched|watches|played|plays?|completed|completes?)'
_主 = '(?P<s>(?:[Aa]thlete|[Pp]layer|[Rr]unner|[Tt]eam) \\d+|(?:[Tt]heir|[Hh]is|[Hh]er) (?:mother|father|mom|dad|brother|sister|friend|son|daughter|cousin|aunt|uncle|grandma|grandpa|grandmother|grandfather)|[A-Z][a-z]+)'
_物 = '(?:(?:his|her|their|its) [a-z]+ )?'
_U2 = '[a-z]+(?: (?!more\\b|fewer\\b|less\\b|than\\b|as\\b)[a-z]+)?'
_RE事 = re.compile('^' + _主 + ' ' + _實 + ' ' + _物 + '(?:for )?(?P<n>' + _N + ') (?P<u>' + _U2 + ')$')
_RE差 = re.compile('^' + _主 + ' ' + _實 + ' ' + _物 + '(?:for )?(?P<n>' + _N + ') (?:(?P<u1>' + _U2 + ') )?(?P<d>more|fewer|less) (?:(?P<u2>' + _U2 + ') )?than (?P<t>.+)$')
_RE倍 = re.compile('^' + _主 + ' ' + _實 + ' ' + _物 + '(?P<k>twice|thrice|(?:' + _N + ') times) as many(?: (?P<u>' + _U2 + '))?(?: as (?P<t>.+))?$')

def _正單(u):
    w = u.lower().split()
    return ' '.join(w[:-1] + [z._單(w[-1])])

def _正主(t):
    t = t.strip().rstrip('.?!,').strip()
    t = re.sub('(?i)^(?:athlete|player|runner|team) ', lambda m: m.group(0).lower(), t)
    t = re.sub("(?i)'s$", '', t)
    return t.lower()

def 算倍差(q):
    s = _前(q)
    if re.search('(?i)\\bwho\\b|\\bwhich\\b|\\bage\\b|\\byears? old\\b|\\bolder\\b|\\byounger\\b|\\bas fast\\b|\\b(?:more|less|fewer) than (?:twice|\\d+ times|half)|%|\\bpercent|\\bhalf\\b|\\bper\\b|\\beach\\b|\\bevery\\b|\\$|\\bleft\\b|\\bremain', s):
        raise _拒('倍差：有本件不收的說法')
    陳, 主, 條 = _切問(s)
    體 = ' '.join(陳 + 條)
    if re.search('(?i)\\btogether\\b|\\bcombined\\b|\\bin total\\b|\\baltogether\\b', 體) or re.search('\\b[A-Z][a-z]+ and (?:[Hh]is |[Hh]er |[Tt]heir )?[A-Za-z][a-z]+ ' + _實 + '\\b', 體):
        raise _拒('倍差：兩人合計量（Ann and Bo played 24）')
    if re.search('(?i)\\bmore\\b|\\bfewer\\b|\\bless\\b|\\bthan\\b|\\bcompared?\\b|\\bdifference\\b|\\bdiffer\\b', 主):
        raise _拒('倍差：問差（交別的讀法）')
    子們 = []
    for t in 陳 + 條:
        t = t.rstrip('.!?')
        for c in re.split(',? and (?=(?:[A-Z]|their |his |her |athlete ))|, (?=(?:[A-Z]|their |his |her |athlete |then ))|; ', t):
            c = re.sub('(?i)^(?:then|and|if) ', '', c.strip())
            if re.search('\\d|twice|thrice', c):
                子們.append(c)
            elif re.search('(?i)\\b' + _實 + '\\b|\\b(?:lost|gave|gives|ate|sold|took|threw|broke|spent)\\b', c):
                raise _拒(f'倍差：沒寫數的事件句（{c[:40]}）')
    事, 邊 = ({}, [])
    單 = set()
    前主 = None
    頭數 = None
    for c in 子們:
        m = _RE差.match(c)
        if m:
            u = m.group('u1') or m.group('u2')
            if m.group('u1') and m.group('u2'):
                raise _拒('倍差：差句兩個單位')
            if u:
                單.add(_正單(u))
            t = _正主(m.group('t'))
            號 = 1 if m.group('d') == 'more' else -1
            邊.append(('差', _正主(m.group('s')), t, 號 * Fraction(m.group('n'))))
            前主 = _正主(m.group('s'))
            continue
        m = _RE倍.match(c)
        if m:
            kw = m.group('k').lower()
            k = Fraction(2) if kw == 'twice' else Fraction(3) if kw == 'thrice' else Fraction(kw.split()[0])
            if m.group('u'):
                單.add(_正單(m.group('u')))
            t = _正主(m.group('t')) if m.group('t') else 前主
            if not t:
                raise _拒('倍差：倍句沒有被指的人')
            邊.append(('倍', _正主(m.group('s')), t, k))
            前主 = _正主(m.group('s'))
            continue
        m = _RE事.match(c)
        if m:
            e = _正主(m.group('s'))
            if e in 事:
                raise _拒('倍差：同一人兩個量')
            事[e] = Fraction(m.group('n'))
            單.add(_正單(m.group('u')))
            前主 = e
            continue
        m = re.match('(?i)^(\\d+) ([a-z]+) (?:joined|took part in|participated in|competed in|entered|ran in|are in|were in)\\b', c)
        if m and 頭數 is None and (z._單(m.group(2).lower()) in _人頭 | {'athlete', 'runner', 'player', 'racer', 'swimmer', 'team'}):
            頭數 = int(m.group(1))
            continue
        raise _拒(f'倍差：子句讀不出（{c[:40]}）')
    if not 邊:
        raise _拒('倍差：沒有關係邊')
    if 'time' in 單 and any((e[0] == '差' for e in 邊)):
        單.discard('time')
        單.add('time')
    if len(單) != 1:
        raise _拒(f'倍差：單位不一 {sorted(單)}')
    U = 單.pop()
    人們 = set(事) | {e[1] for e in 邊} | {e[2] for e in 邊}
    if 人們 & {'he', 'she', 'they', 'it', 'we', 'i', 'you', 'there', 'this', 'that', 'each', 'every', 'both', 'all'}:
        raise _拒('倍差：代名詞當人')
    if any((re.search('\\s(?:and|or)\\s|\\d+ [a-z]', p) and (not re.match('(?:athlete|player|runner|team) \\d+$', p)) for p in 人們)):
        raise _拒('倍差：被指的人讀不乾淨')
    數n = len(_數們(re.sub('(?i)\\b(?:athlete|player|runner|team) \\d+', 'X', ' '.join(陳 + 條))))
    倍數字 = sum((1 for c in 子們 if re.search('\\b\\d+(?:\\.\\d+)? times as many\\b', c)))
    if 數n != len(事) + sum((1 for e in 邊 if e[0] == '差')) + 倍數字 + (1 if 頭數 is not None else 0):
        raise _拒('倍差：有數字沒讀到')
    if 頭數 is not None and 頭數 != len(人們):
        raise _拒('倍差：開頭的人數和讀到的人數不同')
    值 = dict(事)
    for _ in range(len(邊) + 2):
        for 型, a, t, k in 邊:
            if 型 == '差':
                if t in 值 and a not in 值:
                    值[a] = 值[t] + k
                elif a in 值 and t not in 值:
                    值[t] = 值[a] - k
            elif t in 值 and a not in 值:
                值[a] = 值[t] * k
            elif a in 值 and t not in 值:
                值[t] = 值[a] / k
    for 型, a, t, k in 邊:
        if a in 值 and t in 值 and (值[a] != (值[t] + k if 型 == '差' else 值[t] * k)):
            raise _拒('倍差：邊和事實不一致')
    if any((v < 0 or v.denominator != 1 for v in 值.values())):
        raise _拒('倍差：算出負數或非整數')
    合 = bool(re.search('(?i)\\b(?:in total|total|altogether|together|in all|combined|they|them|both|all)\\b', 主))
    問名 = {_正主(w) for w in re.findall('(?<!^)\\b([A-Z][a-z]+)\\b', 主) if w not in ('How', 'What', 'If', 'I')}
    if 合 and 問名:
        if not 問名 <= set(值):
            raise _拒('倍差：問句點名的人題身沒有／沒解出')
        取 = sorted(問名)
    elif 合:
        if set(值) != 人們:
            raise _拒('倍差：有人沒解出')
        取 = sorted(人們)
    else:
        mm = re.search('(?i)\\b(?:does|did|do|will|would|can) ' + _主 + '\\b', 主) or re.search('(?i)\\bhow many [a-z]+ (?:did |does )?' + _主, 主)
        if not mm:
            raise _拒('倍差：問句讀不出問誰')
        e = _正主(mm.group('s'))
        if e not in 值:
            raise _拒('倍差：問的人沒解出')
        取 = [e]
    if not re.search('(?i)\\b' + re.escape(U[:4]) + '|\\bhow long\\b', 主):
        raise _拒('倍差：問句單位和題身不同')
    U鍵 = U.replace(' ', '-')
    行 = [f'Person{chr(65 + i)} has {_寫(值[e])} {U鍵}-units.' for i, e in enumerate(取)]
    文 = ' '.join(行) + f' How many {U鍵}-units are there in total?'
    v, 式 = _DP(文, 准加=True)
    說 = '；'.join((f'{e}={_寫(值[e])}' for e in sorted(值)))
    return (v, 式, f'關係邊解值：{說}', 文)
_讀法們 = [('價', 算價), ('率', 算率), ('均', 算均), ('倍差', 算倍差)]

def 算(q):
    因們 = []
    for 名, f in _讀法們:
        if not _子(名):
            continue
        try:
            值, 式, 說, 文 = f(q)
        except _拒 as e:
            因們.append(f'{名}：{e}')
            continue
        if 值 <= 0:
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
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1九四 {名}：{說}）', f'（正規句：{文}）', f'（A1八七 通用問句：{式}）', f'答：{v}']}
拒因 = z.拒因法(算, _拒)

def 適用(題文):
    try:
        t = 題文 or ''
        return bool(re.search('(?i)\\d|\\b(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|twenty|thirty|zero)\\b', t)) and bool(re.search('(?i)\\$|\\bcosts?\\b|\\baverage\\b|\\btwice\\b|\\btimes as many\\b|\\b(?:more|fewer|less) [a-z ]*than\\b|\\btakes?\\b|\\btook\\b|\\bin \\d|\\bduring\\b|\\brunning for\\b|\\bthrice\\b', t))
    except Exception:
        return False
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            try:
                print(算(a))
            except _拒 as e:
                print('拒：', e)
