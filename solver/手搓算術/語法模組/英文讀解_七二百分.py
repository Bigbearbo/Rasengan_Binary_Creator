# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
_幣 = '(?:\\$\\s?|Rs\\.?\\s?|₹\\s?)'
_數 = '(?:\\d{1,3}(?:,\\d{3})+|\\d+)(?:\\.\\d+)?'
_價 = _幣 + _數
_百 = '(?P<p>\\d+(?:\\.\\d+)?)\\s?(?:%|percent\\b)'
_殘詞 = re.compile('(?i)%|\\bpercent|\\bdiscount|\\btax(?:es)?\\b|\\bprofit|\\bgain\\b|\\bloss\\b|\\bgratuity|\\btip\\b|\\brebate|\\bmarkup|\\bmarked up\\b|\\bincrease|\\bdecrease|\\braise\\b|\\bcoupons?\\b|\\bget[- ]1[- ]free\\b|\\bfree\\b')
中 = []
除錯 = []
指名 = []

def 開():
    return os.environ.get('英文讀解_七二百分', '1') != '0' and '--不要讀解_七二百分' not in sys.argv

def 適用(q):
    return bool(re.search('(?i)%|\\bpercent\\b|\\bdiscount|\\btax\\b|\\bprofit\\b|\\bloss\\b|\\bgratuity\\b|\\bget[- ]1[- ]free\\b', q))

def _值(s):
    return Fraction(re.search(_數, s).group(0).replace(',', ''))

def _寫(v, 幣='$'):
    v = Fraction(v)
    if v.denominator == 1:
        t = str(v.numerator)
    else:
        t = f'{float(v):.6f}'.rstrip('0').rstrip('.')
        if Fraction(t) != v:
            return None
    return f'{幣}{t}'

def _幣字(s):
    m = re.match(_幣, s)
    t = m.group(0).strip() if m else '$'
    return t if t == '$' or t == '₹' else t + ' '

def _幹(w):
    w = w.lower()
    for suf in ('ings', 'ing', 'ies', 'es', 'ed', 's'):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[:len(w) - len(suf)]
    return w

def _實詞(s):
    return {_幹(w) for w in re.findall('[a-z]+', s.lower())} - {'the', 'all', 'a', 'an', 'of', 'on', 'total', 'cost', 'each', 'his', 'her', 'their', 'item', 'price', 'purchase'}

class _不收(Exception):
    pass

def _價目(s):
    out = []
    for m in re.finditer('(?i)(?P<v>' + _價 + ')\\s+on\\s+(?P<y>[a-z][a-z \\-]*?)(?=[,.;]| and\\b)', s):
        out.append((m.start('v'), m.end('v'), m.group('v'), m.group('y'), None))
    for m in re.finditer('(?i)\\b(?P<n>\\d+)\\s+(?P<y>[a-z][a-z \\-]*?),?\\s+(?:each\\s+)?(?:at|for)\\s+(?:a price of\\s+)?(?P<v>' + _價 + ')(?:\\s+each)?\\b', s):
        out.append((m.start('v'), m.end('v'), m.group('v'), m.group('y'), int(m.group('n'))))
    for m in re.finditer('(?i)\\b(?P<n>\\d+)\\s+(?P<y>[a-z][a-z \\-]*?),\\s+where each [a-z]+ costs\\s+(?P<v>' + _價 + ')', s):
        out.append((m.start('v'), m.end('v'), m.group('v'), m.group('y'), int(m.group('n'))))
    return out

def _換(s, 起, 迄, 新):
    return s[:起] + 新 + s[迄:]

def _扣稅(q, 說):
    關們 = []
    for m in re.finditer('(?i)(?:an?\\s+)?' + _百 + '\\s+(?P<k>(?:[a-z]+\\s+)?(?:discount|tax|off))(?:\\s+coupon)?\\s+on\\s+(?:all\\s+)?(?:the\\s+total\\s+cost\\s+of\\s+)?(?:the\\s+)?(?P<y>[a-z][a-z \\-]*?)(?=[,.;]| and\\b| but\\b)', q):
        k = m.group('k').lower()
        f = Fraction(m.group('p')) / 100
        關們.append((m, 1 - f if 'discount' in k or k.endswith('off') else 1 + f, '扣' if 'discount' in k or k.endswith('off') else '稅'))
    if not 關們:
        return q
    項 = _價目(q)
    改 = {}
    已對 = []
    for m, k, 名 in 關們:
        y = _實詞(m.group('y'))
        if not y:
            raise _不收('關係對象讀不出')
        候 = [i for i, t in enumerate(項) if y & _實詞(t[3]) or any((a[:5] == b[:5] for a in y for b in _實詞(t[3]) if len(a) >= 5 and len(b) >= 5))]
        if len(候) != 1:
            raise _不收(f"{名} 對象 {m.group('y')} 對到 {len(候)} 個價目項")
        if os.environ.get('英文讀解_七四百分守門', '1') != '0' and any((i0 == 候[0] and y0 != y for i0, y0 in 已對)):
            raise _不收(f"{名} 對象 {m.group('y')} 跟別的關係對到同一個價目項")
        已對.append((候[0], y))
        改.setdefault(候[0], Fraction(1))
        改[候[0]] *= k
        說.append(f'{名} {m.group(0).strip()} → {項[候[0]][3].strip()} 的價 ×{k}')
        if len(項) >= 2:
            指名.append(1)
    for i in sorted(改, key=lambda i: -項[i][0]):
        起, 迄, v, y, n = 項[i]
        新 = _寫(_值(v) * 改[i], _幣字(v))
        if not 新:
            raise _不收('改寫值不是有限小數')
        q = _換(q, 起, 迄, 新)
    for _ in range(4):
        m = re.search('(?i)(?:^|(?<=[.!?]\\s))[^.?!]*?' + '\\d+(?:\\.\\d+)?\\s?(?:%|percent)\\s+(?:[a-z]+\\s+)?(?:discount|tax|off)(?:\\s+coupon)?\\s+on\\b[^.?!]*[.!]\\s*', q)
        if not m:
            break
        if os.environ.get('英文讀解_七四百分守門', '1') != '0':
            句 = m.group(0)
            讀到 = sum((1 for mm, _k, _n in 關們 if mm.group(0).strip() and mm.group(0).strip() in 句))
            if len(re.findall('(?i)\\d+(?:\\.\\d+)?\\s?(?:%|percent\\b)', 句)) > 讀到:
                raise _不收('關係句裡有沒讀到的百分比')
        q = q[:m.start()] + q[m.end():]
    return q

def _買送(q, 說):
    m = re.search('(?i)\\bbuy[- ](?P<k>\\d+)[- ]get[- ]1[- ]free(?:\\s+(?:discount|deal|offer))?\\s+on\\s+(?:the\\s+)?(?P<y>[a-z]+)', q)
    if not m:
        return q
    k = int(m.group('k'))
    y = _實詞(m.group('y'))
    候 = [t for t in _價目(q) if t[4] and _實詞(t[3]) & y]
    if len(候) != 1:
        raise _不收('買送對象不唯一')
    起, 迄, v, yy, n = 候[0]
    付 = n - n // (k + 1)
    句首 = q.rfind(str(n), 0, 起)
    q = q[:句首] + str(付) + q[句首 + len(str(n)):]
    說.append(f'買{k}送1：{n} 個 {yy.strip()} 只付 {付} 個')
    q = re.sub('(?i)\\ban?\\s+buy[- ]\\d+[- ]get[- ]1[- ]free(?:\\s+(?:discount|deal|offer))?\\s+on\\s+(?:the\\s+)?[a-z]+\\s*(?:and\\s+)?', '', q)
    return q

def _含(q, 說):
    m = re.search('(?i)(?P<v>' + _價 + ')\\s*,?\\s+including\\s+(?:an?\\s+)?' + _百 + '\\s+(?P<k>tip|gratuity|tax|sales tax|service charge)(?:\\s+for\\s+service)?', q)
    if not m:
        return q
    if not re.search('(?i)\\bexcluding\\b|\\bbefore (?:the )?(?:tip|gratuity|tax)\\b|\\bwithout (?:the )?(?:tip|gratuity|tax)\\b', q):
        raise _不收('含稅總額但問句沒說不含')
    新 = _寫(_值(m.group('v')) / (1 + Fraction(m.group('p')) / 100), _幣字(m.group('v')))
    if not 新:
        raise _不收('改寫值不是有限小數')
    說.append(f'含 {m.group(0)} → 不含 {新}')
    q = q[:m.start()] + 新 + q[m.end():]
    q = re.sub('(?i),?\\s*(?:excluding|before|without) (?:the )?(?:tip|gratuity|tax)\\b', '', q)
    return q

def _部(q, 說):
    式們 = [('(?i)\\bhas a (?P<u>population|staff|membership|budget|collection) in which ' + _百 + ' of (?:the |its )?(?:total|whole)(?: \\1)? (?:is|was|equals) (?P<n>' + _數 + ')', lambda m, T: f"has a {m.group('u')} of {T}"), ('(?i)' + _百 + ' of the (?P<u>population|staff|budget|collection) of (?P<s>(?:the )?[a-z][a-z ]*?) (?:is|was|equals) (?P<n>' + _數 + ')', lambda m, T: f"{m.group('s')} has a {m.group('u')} of {T}")]
    for 式, 寫 in 式們:
        for _ in range(4):
            m = re.search(式, q)
            if not m:
                break
            T = _值(m.group('n')) / (Fraction(m.group('p')) / 100)
            if T.denominator != 1:
                raise _不收('部分÷比例 不是整數')
            說.append(f'部 {m.group(0)} → 總 {T}')
            q = q[:m.start()] + 寫(m, T.numerator) + q[m.end():]
    return q

def _漲(q, 說):
    m = re.search('(?i)(?:the )?percentage (?P<k>increase|decrease) (?:is|was) ' + _百, q)
    m2 = re.search('(?i)\\b(?P<k>increase[sd]?|decrease[sd]?|raise[sd]?|rise[sd]?|rose) (?:by|of) ' + _百, q)
    mm = m or m2
    if not mm:
        return q
    基 = [x for x in re.finditer(_價, q[:mm.start()])]
    if len(基) != 1:
        raise _不收('漲跌基準價不唯一')
    k = 1 + Fraction(mm.group('p')) / 100 * (1 if mm.group('k').lower().startswith(('increase', 'raise', 'rise', 'rose')) else -1)
    新值 = _值(基[0].group(0)) * k
    if 新值.denominator != 1 and abs(新值 - round(新值)) < Fraction(1, 100):
        新值 = Fraction(round(新值))
    新 = _寫(新值, _幣字(基[0].group(0)))
    if not 新:
        raise _不收('漲跌值不是有限小數')
    q = re.sub('(?i)\\s*(?:The )?percentage (?:increase|decrease) (?:is|was) \\d+(?:\\.\\d+)?\\s?(?:%|percent)\\.?', '', q) if m else q[:mm.start()] + q[mm.end():]
    句 = re.search('(?i)[^.?!]*\\ba certain amount\\b[^.?!]*', q)
    if not 句:
        raise _不收('沒有待換的新值句')
    新句 = re.sub('(?i)\\ba certain amount\\b', 新, 句.group(0))
    說.append(f'漲 {基[0].group(0)} ×{k} → {新}')
    q = q[:句.start()] + 新句 + q[句.end():]
    return q

def _單位利(q, 說):
    m = re.search('(?i)\\bat a (?P<k>profit|loss|gain) of (?P<v>' + _價 + ') per (?P<u>[a-z]+)', q)
    if not m:
        return q
    mc = re.search('(?i)\\bcost price (?:for|of) (?:one|1|a|each) ' + m.group('u')[:5] + '[a-z]* (?:of [a-z]+ )?is (?P<c>' + _價 + ')', q)
    if not mc:
        raise _不收('單位利潤缺成本價')
    c = _值(mc.group('c')) + (_值(m.group('v')) if m.group('k').lower() in ('profit', 'gain') else -_值(m.group('v')))
    新 = _寫(c, _幣字(mc.group('c')))
    說.append(f"利 成本 {mc.group('c')} {m.group('k')} {m.group('v')}/{m.group('u')} → 售 {新}/{m.group('u')}")
    q = q[:m.start()] + f"at {新} per {m.group('u')}" + q[m.end():]
    q = re.sub('(?i)\\s*His cost price (?:for|of) (?:one|1|a|each) [a-z]+(?: of [a-z]+)? is ' + _價 + '\\.', '', q)
    q = re.sub('(?i)\\bfor some amount at\\b', 'at', q)
    return q

def _利(q, 說):
    m = re.search('(?i)\\b(?:at|with|for) a (?P<k>profit|gain|loss) of ' + _百, q)
    if not m:
        return q
    前 = list(re.finditer(_價, q[:m.start()]))
    if len(前) != 1:
        raise _不收('成本價不唯一')
    k = 1 + Fraction(m.group('p')) / 100 * (1 if m.group('k').lower() in ('profit', 'gain') else -1)
    新 = _寫(_值(前[0].group(0)) * k, _幣字(前[0].group(0)))
    if not 新:
        raise _不收('改寫值不是有限小數')
    說.append(f'利 {前[0].group(0)} ×{k} → 售價 {新}')
    return q[:m.start()] + f'for {新}' + q[m.end():]

def _整句扣(q, 說):
    m = re.search('(?i)\\bat an? ' + _百 + ' (?:discount|off)\\b|\\bwith an? ' + _百.replace('?P<p>', '?P<p2>') + ' (?:discount|off)\\b', q)
    if not m:
        return q
    p = m.group('p') or m.group('p2')
    句頭 = max(q.rfind('. ', 0, m.start()) + 1, 0)
    前 = list(re.finditer(_價, q[句頭:m.start()]))
    if len(前) != 1:
        raise _不收('折扣基準價不唯一')
    v = 前[0]
    新 = _寫(_值(v.group(0)) * (1 - Fraction(p) / 100), _幣字(v.group(0)))
    if not 新:
        raise _不收('改寫值不是有限小數')
    說.append(f'扣 {v.group(0)} ×{1 - Fraction(p) / 100} → {新}')
    q = q[:句頭 + v.start()] + 新 + q[句頭 + v.end():m.start()] + q[m.end():]
    return q

def 改寫(q):
    說 = []
    s = q
    指名.clear()
    try:
        for f in (_買送, _扣稅, _含, _單位利, _利, _整句扣, _部, _漲):
            s = f(s, 說)
    except _不收 as e:
        除錯.append(str(e))
        return None
    if not 說:
        除錯.append('沒有可改的關係句')
        return None
    s = re.sub('(?i),?\\s+each at a price of (' + _價 + ')', ' at \\1 each', s)
    s = re.sub('(?i)\\b(\\d+ [a-z][a-z \\-]*?) for (' + _價 + ') each\\b', '\\1 at \\2 each', s)
    s = re.sub('(?i),\\s+where each [a-z]+ costs (' + _價 + ')', ' at \\1 each', s)
    s = re.sub('(?:\\bRs\\.?\\s?|₹\\s?)(?=\\d)', '$', s)
    s = re.sub('(?i)\\bfor all (?:his|her|their) shopping\\?', 'in total?', s)
    s = re.sub('(?i)\\bFor how much did (\\w+) sell (the [a-z ]+?)\\?', 'How much money did \\1 get for \\2?', s)
    s = re.sub('(?i)\\bGiven these discounts and tax(?:es)?,\\s*(\\w)', lambda m: m.group(1).upper(), s)
    s = re.sub('(?i)\\s+and applying the discount coupons?\\b', '', s)
    s = re.sub('(?i)\\s*Additionally, he used\\s*\\.', '', s)
    s = re.sub('\\s+', ' ', s).strip()
    s = re.sub('\\s+([,.?])', '\\1', s)
    if _殘詞.search(s):
        除錯.append(f'殘詞 {_殘詞.search(s).group(0)}｜{s[:200]}')
        return None
    return (s, 說)

def _鏈():
    import 英文讀解_A1八七 as a87
    import 英文讀解_A1八八 as a88
    import 英文讀解_A1八九 as a89
    import 英文讀解_A1九四 as a94
    import 英文讀解_A1九五 as a95
    return [(n, m.解) for n, m in (('A1八七', a87), ('A1八八', a88), ('A1八九', a89), ('A1九四', a94), ('A1九五', a95)) if m.開()]

def 解(q, 主解=None):
    if 中:
        return None
    try:
        g = 改寫(q)
    except Exception:
        return None
    if not g:
        return None
    s, 說 = g
    中.append(1)
    try:
        答們 = []
        鏈 = _鏈() + ([('主讀法', 主解)] if 主解 else [])
        for 名, f in 鏈:
            try:
                r = f(s)
            except Exception:
                r = None
            if r and r.get('status') == 'ok' and (r.get('value') is not None):
                答們.append((名, r))
    finally:
        中.pop()
    if not 答們:
        return None
    值們 = {Fraction(str(r['value'])) for _, r in 答們}
    if len(值們) != 1:
        return None
    名, r = 答們[0]
    v = r['value']
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"讀英文七二 百分改寫：{'；'.join(說)}", f'正規題：{s}'] + list(r.get('過程') or []) + [f'（DP {名} 算）']}

def 蓋(q, r, 主解):
    if os.environ.get('英文讀解_七二百分_蓋', '1') == '0' or r.get('status') != 'ok':
        return None
    if not re.search('(?i)%\\s+(?:[a-z]+\\s+)?(?:discount|tax|off)(?:\\s+coupon)?\\s+on\\b', q):
        return None
    try:
        g = 改寫(q)
    except Exception:
        return None
    if not g or not 指名:
        return None
    r2 = 解(q, 主解)
    if not r2:
        return None
    try:
        if Fraction(str(r2['value'])) == Fraction(str(r.get('value'))):
            return None
    except (ValueError, ZeroDivisionError):
        return None
    return dict(r2, 過程=list(r2['過程']) + [f"（讀英文七二 蓋過主讀法 {r.get('value')}：扣／稅只對指名的那一項）"])
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(改寫(q))
        print(解(q))
