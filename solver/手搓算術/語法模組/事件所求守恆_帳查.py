# -*- coding: utf-8 -*-
import re
from fractions import Fraction
_數 = '\\d[\\d,]*'
_負 = 'sells|sold|sell|gives away|gave away|give away|uses|used|use|eats|ate|eat|loses|lost|lose|spends|spent|spend|donates|donated|donate|ships|shipped|ship|lends|lent|lend|delivers|delivered|deliver'
_正 = 'buys|bought|buy|receives|received|receive|gets|got|get|adds|added|add|makes|made|make|bakes|baked|bake|collects|collected|collect|finds|found|find|picks|picked|pick|earns|earned|earn|restocks|restocked|restock'
_事名 = {'sale': 'sell', 'sales': 'sell', 'selling': 'sell', 'purchase': 'buy', 'purchases': 'buy', 'delivery': 'deliver', 'deliveries': 'deliver', 'donation': 'donate', 'shipment': 'ship', 'restock': 'restock', 'restocking': 'restock'}
_原 = {'sells': 'sell', 'sold': 'sell', 'buys': 'buy', 'bought': 'buy', 'delivers': 'deliver', 'delivered': 'deliver', 'donates': 'donate', 'donated': 'donate', 'ships': 'ship', 'shipped': 'ship', 'restocks': 'restock', 'restocked': 'restock'}
_代 = '(?:He|She|It|They)'

def _句們(q):
    return [s.strip() for s in re.split('(?<=[.!?])\\s+', re.sub('\\s+', ' ', q.strip())) if s.strip()]

def _身問(q):
    s = _句們(q)
    if len(s) < 2 or not s[-1].endswith('?'):
        return (None, None)
    return (s[:-1], s[-1])

def _主(t):
    t = t.strip()
    return re.sub('(?i)^(?:a|an|the) ', '', t).lower()

def _幹(w):
    w = (w or '').lower()
    return w[:-1] if w.endswith('s') and (not w.endswith('ss')) else w

def _數們(s):
    return re.findall('(?<![\\w.])\\$?(' + _數 + ')(?![\\d.]*\\w)', s)
_標 = '(?:in|during) the ([a-z]+)|on ([A-Z][a-z]+day)|at (noon|night|lunch)'

def 時點帳(q):
    身, 問 = _身問(q)
    if not 身:
        return None
    m = re.match('(?i)^How many ([a-z]+) (?:does|did|do) (.+?) (?:have|has)(?: left)? (?:just |right |immediately )?(after|before) (?:the|his|her|its|their) ([a-z]+) ([a-z]+)\\?$', 問)
    if not m:
        return None
    物, 誰, 前後, 修, 名 = m.groups()
    前後 = 前後.lower()
    事動 = _事名.get(名.lower())
    if not 事動:
        return None
    m0 = re.match('^(.+?) (?:has|had|have|started with|starts with) (' + _數 + ') ([a-z]+)(?: (?:at the (?:beginning|start) of the day|in stock))?\\.$', 身[0])
    if not m0 or _主(m0.group(1)) != _主(誰) or _幹(m0.group(3)) != _幹(物):
        return None
    帳 = [Fraction(m0.group(2).replace(',', ''))]
    事 = []
    for t in 身[1:]:
        ms = re.match('^(.+?) (' + _負 + '|' + _正 + ') ', t)
        if not ms or not (re.fullmatch(_代, ms.group(1)) or _主(ms.group(1)) == _主(誰)):
            return None
        尾 = t[ms.end(1) + 1:].rstrip('.')
        子們 = re.split(',? and (?:then )?|, (?:then )?', 尾)
        前動 = None
        用 = 0
        for 子 in 子們:
            mc = re.fullmatch('(?:(?:' + 代主(誰) + ') )?(?:(' + _負 + '|' + _正 + ') )?(' + _數 + ')(?: ([a-z]+))? (?:' + _標 + ')', 子.strip())
            if not mc:
                return None
            動 = mc.group(1) or 前動
            if not 動 or (mc.group(3) and _幹(mc.group(3)) != _幹(物)):
                return None
            前動 = 動
            號 = +1 if re.fullmatch(_正, 動) else -1
            標 = (mc.group(4) or mc.group(5) or mc.group(6)).lower()
            事.append((_原.get(動, 動), 號, Fraction(mc.group(2).replace(',', '')), 標))
            用 += 1
        if 用 != len(_數們(t)):
            return None
    if len(事) < 2:
        return None
    中 = [i for i, e in enumerate(事) if e[3] == 修.lower()]
    if len(中) != 1:
        return None
    k = 中[0]
    if not 事[k][0].startswith(事動):
        return None
    for e in 事:
        帳.append(帳[-1] + e[1] * e[2])
    v = 帳[k + 1] if 前後 == 'after' else 帳[k]
    if v < 0:
        return None
    格 = '→'.join((str(x) for x in 帳))
    return (v, f"［時點帳］{誰} 帳 {格}；所求依附事件「{修} {名}」（第 {k + 1} 筆）的{('後' if 前後 == 'after' else '前')}一格＝{v}")

def 代主(誰):
    return _代 + '|' + re.escape(誰)
_給 = '(?:gives|gave|hands|handed|passes|passed|lends|lent|returns|returned)'

def 移轉帳(q):
    身, 問 = _身問(q)
    if not 身:
        return None
    mq = re.match('^How many ([a-z]+) (?:does|do|did) ([A-Z][a-z]+) (?:have|has)(?: now| at the end| in the end| after that)?\\?$', 問)
    if not mq:
        return None
    物, 誰 = mq.groups()
    帳 = {}
    移 = []
    for t in 身:
        有 = list(re.finditer('\\b([A-Z][a-z]+) (?:has|had|have) (' + _數 + ') ([a-z]+)', t))
        if 有:
            if re.sub('\\b([A-Z][a-z]+) (?:has|had|have) (' + _數 + ') ([a-z]+)', '', t).strip(' ,.') not in ('', 'and'):
                return None
            for m in 有:
                if m.group(1) in 帳 or _幹(m.group(3)) != _幹(物):
                    return None
                帳[m.group(1)] = Fraction(m.group(2).replace(',', ''))
            continue
        m = re.fullmatch('([A-Z][a-z]+|He|She) ' + _給 + ' ([A-Z][a-z]+|him|her) (' + _數 + ') ([a-z]+)( back)?\\.', t) or re.fullmatch('([A-Z][a-z]+|He|She) ' + _給 + ' (' + _數 + ') ([a-z]+)( back)? to ([A-Z][a-z]+|him|her)\\.', t)
        if not m:
            return None
        g = m.groups()
        if re.match('\\d', g[1]):
            主, 量, 物2, 回, 受 = g
        else:
            主, 受, 量, 物2, 回 = g
        if _幹(物2) != _幹(物):
            return None
        移.append((主, 受, Fraction(量.replace(',', '')), bool(回)))
    if len(帳) != 2 or 誰 not in 帳 or (not 移):
        return None
    A, B = list(帳)
    他 = {A: B, B: A}
    說 = []
    前 = None
    for 主, 受, 量, 回 in 移:
        主名 = 主 if 主 in 帳 else None
        受名 = 受 if 受 in 帳 else None
        if 主 not in 帳 and 主 not in ('He', 'She') or (受 not in 帳 and 受 not in ('him', 'her')):
            return None
        if 回:
            if not 前:
                return None
            期主, 期受 = (前[1], 前[0])
            if 主名 and 主名 != 期主 or (受名 and 受名 != 期受):
                return None
            主名, 受名 = (期主, 期受)
        elif 主名 and (not 受名):
            受名 = 他[主名]
        elif 受名 and (not 主名):
            主名 = 他[受名]
        elif not 主名 and (not 受名):
            return None
        if 主名 == 受名:
            return None
        帳[主名] -= 量
        帳[受名] += 量
        if 帳[主名] < 0:
            return None
        說.append(f"{主名}→{受名} {量}{('（back＝反轉前一筆）' if 回 else '')}")
        前 = (主名, 受名)
    if not any((re.search('\\b(?:he|she|him|her)\\b', t, re.I) or re.search('\\bback\\b', t) for t in 身)):
        return None
    return (帳[誰], f"［移轉帳］{'；'.join(說)} → {誰} {帳[誰]}")

def 等量(q):
    import 英文讀解_A1七七 as _A77
    x = _A77._等量(re.sub('\\s+', ' ', q.strip()))
    if not x or x[0] <= 0:
        return None
    return (x[0], f'［等量移轉］{x[1]}')
_分字 = {'half': Fraction(1, 2), 'a half': Fraction(1, 2), 'one half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'a fifth': Fraction(1, 5), 'one fifth': Fraction(1, 5), 'two thirds': Fraction(2, 3), 'three quarters': Fraction(3, 4), 'three fourths': Fraction(3, 4), 'two fifths': Fraction(2, 5), 'three fifths': Fraction(3, 5), 'four fifths': Fraction(4, 5)}
_分樣 = '(?:\\d+/\\d+|\\d+(?:\\.\\d+)?%|' + '|'.join(sorted(map(re.escape, _分字), key=len, reverse=True)) + ')'

def _分值(s):
    s = s.lower().strip()
    if s in _分字:
        return _分字[s]
    if s.endswith('%'):
        return Fraction(s[:-1]) / 100
    return Fraction(s)

def 部分逆推(q):
    身, 問 = _身問(q)
    if not 身 or len(身) != 2:
        return None
    分句 = 數句 = None
    for s in 身:
        mf = re.fullmatch('(?i)(' + _分樣 + ") of (?:the |all the |all |his |her |their )?([a-z]+)(?: (?:in|at|on|of) [a-z' ]+?)? (?:are|were|is|was) ([a-z]+)(?:,? and the (?:rest|others|remaining(?: [a-z]+)?) (?:are|were|is|was) ([a-z]+))?\\.", s)
        mn = re.fullmatch('(?i)(?:there (?:are|were) |(?:the|a|an|this|that) [a-z ]+? (?:has|had|have) )(' + _數 + ") ([a-z]+(?: [a-z]+)?)(?: (?:in|at|on) [a-z' ]+)?\\.", s)
        if mf and (not 分句):
            分句 = mf
        elif mn and (not 數句):
            數句 = mn
    if not 分句 or not 數句:
        return None
    f = _分值(分句.group(1))
    X, Y = (_幹(分句.group(2)), _幹(分句.group(3)))
    名 = [_幹(w) for w in 數句.group(2).split()]
    部名 = f'{分句.group(1)} of {分句.group(2)} are {分句.group(3)}'
    if 分句.group(4) and _幹(分句.group(4)) in 名 and (Y not in 名):
        f, Y = (1 - f, _幹(分句.group(4)))
        部名 = f'the rest（1−{分句.group(1)}）are {分句.group(4)}'
    if not 0 < f < 1 or X == Y or Y not in 名 or (len(名) == 2 and 名[1] not in (X, Y)) or (len(_數們(' '.join(身))) != len(_數們(分句.group(1))) + 1):
        return None
    mq = re.fullmatch("(?i)How many ([a-z]+) (?:are|were) (?:there(?: in [a-z' ]+)?|(?:in|at|on) [a-z' ]+)\\?|How many ([a-z]+) (?:does|do|did) [a-z' ]+ have(?: in total| altogether)?\\?", 問)
    if not mq or _幹(mq.group(1) or mq.group(2)) != X:
        return None
    N = Fraction(數句.group(1).replace(',', ''))
    v = N / f
    if v.denominator != 1 or v <= N:
        return None
    return (v, f'［部分逆推］{部名}；{N} {數句.group(2)}＝部分 → 整體 {N}÷{f}＝{v}')

def 所求單位(q, 答, 步):
    import 單位換算 as _U
    身, 問 = _身問(q)
    if not 身 or 答 is None or 答 <= 0:
        return None
    m = re.match('(?i)^How many ([a-z]+) (?:of )?(?:the |his |her |their |its )?[a-z]+', 問)
    u = _U.單位(m.group(1)) if m else None
    if not u or u.dim != '個數' or u.factor == 1:
        return None
    全 = ' '.join(身)
    if any((_U.單位(w) is not None and _U.單位(w).canon == u.canon for w in re.findall('[a-z]+', 全, re.I))):
        倍 = _U.倍(m.group(1), 'item')
        帶 = [mm for mm in re.finditer('(?i)(?<![\\w.,])(' + _數 + ') ([a-z]+)', 全)]
        if not 倍 or 倍 == 1 or (not 帶) or (len(帶) != len(_數們(全))):
            return None
        if any((_U.單位(mm.group(2)) is None or _U.單位(mm.group(2)).canon != u.canon for mm in 帶)):
            return None
        步文 = str(步 or '')
        換們 = [Fraction(mm.group(1).replace(',', '')) * 倍 for mm in 帶]
        if not all((re.search('(?<![\\w./])' + str(v) + '(?![\\w/])', 步文) for v in 換們)) or 答 != sum(換們):
            return None
        return (答 / 倍, f"［所求單位］問 {m.group(1)}、題身數的也是 {m.group(1)}，主答用了換成件數的 {'、'.join(map(str, 換們))} → {答}÷{倍}＝{答 / 倍}")
    倍 = _U.倍(m.group(1), 'item')
    if not 倍 or 倍 == 1 or any((Fraction(x.replace(',', '')) == 倍 for x in _數們(全))):
        return None
    if re.search('(?<![\\w.])' + str(倍) + '(?![\\w])', str(步 or '')):
        return None
    return (答 / 倍, f'［所求單位］問 {m.group(1)}（1 {m.group(1)}＝{倍} 個，單位換算.倍）、題身數的是件數 → {答}÷{倍}＝{答 / 倍}')
樹枝們 = (('時點帳', 時點帳), ('移轉帳', 移轉帳), ('等量', 等量), ('部分逆推', 部分逆推))
if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    for q in sys.argv[1:]:
        for 名, f in 樹枝們:
            print(名, f(q))
