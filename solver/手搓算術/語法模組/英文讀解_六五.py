# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
import 規則語言 as _R
_K字 = _R.編譯('運算·倍·字', 位置='倍數.六五.只twice')
from 英文讀解_六三 import 切句, _數, _值, _單

def 開():
    return os.environ.get('英文讀解_六五', '1') != '0' and '--不要讀解_六五' not in sys.argv

def _子(k):
    return 開() and os.environ.get(f'英文讀解_六五_{k}', '1') != '0'

def _拒(r, 因):
    過 = list(r.get('過程', ())) + [f'短句：【拒】{因}（讀英文六五）']
    return {'status': 'refuse', '路由': r.get('路由', '英文讀解'), 'value': None, '推測': False, '過程': 過, '拒因': 因}
_存動 = re.compile('(?i)\\b(?:save|saves|saved|saving)\\b(?: up)?(?: (?:another|an extra|a total of|exactly|only|just))? (?P<n>' + _數 + ') (?P<x>[a-z]+)')
_錢 = re.compile('(?i)^(?:dollars?|cents?|bucks?|euros?|pounds?|money|pennies|penny|nickels?|dimes?|quarters?|percent|%)$')

def 存守(q, r):
    if not _子('存') or r.get('status') != 'ok':
        return None
    句們 = 切句(q)
    if len(句們) < 2:
        return None
    問 = _問尾(句們[-1])
    if re.search('(?i)\\bsav(?:e|es|ed|ing)\\b', 問):
        return None
    前文 = ''
    for s in 句們[:-1]:
        for m in _存動.finditer(s):
            x = m.group('x').lower()
            if s[max(0, m.start('n') - 1):m.start('n')] == '$' or _錢.match(x) or x in ('of', 'dozen', 'more', 'extra'):
                continue
            if re.sub('[\\s.!]+$', '', s[m.end():]):
                continue
            頭 = re.escape(x[:-1] if x.endswith('s') and len(x) > 3 else x)
            if not re.search('(?i)(?<![\\w.])' + _數 + ' (?:[a-z]+ ){0,2}' + 頭, 前文 + ' ' + s[:m.start()]):
                continue
            return _拒(r, f"save {m.group('n')} {m.group('x')}：存款得／留著不用 兩讀法得失相反，非錢物判不出（概念表 save）")
        前文 += ' ' + s
    return None
_分詞 = {'half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'a half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'one-fourth': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'two-thirds': Fraction(2, 3), 'three-fourths': Fraction(3, 4), 'three-quarters': Fraction(3, 4), 'one-fifth': Fraction(1, 5), 'a fifth': Fraction(1, 5), 'two-fifths': Fraction(2, 5), 'three-fifths': Fraction(3, 5), 'four-fifths': Fraction(4, 5)}
_比 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+|' + '|'.join(sorted(map(re.escape, _分詞), key=len, reverse=True)) + ')'

def _比值(s):
    s = s.lower().strip()
    m = re.fullmatch('(\\d+(?:\\.\\d+)?)(?:%| percent)', s)
    if m:
        return Fraction(m.group(1)) / 100
    m = re.fullmatch('(\\d+)/(\\d+)', s)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    return _分詞[s]

def _數個(全):
    from 英文讀解_六三 import _數們
    全 = re.sub('\\b\\d+/\\d+\\b', ' 1 ', 全)
    全 = re.sub('(?i)\\b(?:two|three|four|five|six|ten) times\\b', ' 倍 ', 全)
    return _數們(全)

def _問尾(問):
    return re.split('(?i),\\s*(?=(?:how|what|calculate|find)\\b)', 問)[-1].strip()

def _乾(v):
    return v is not None and v >= 0
_移出 = '(?P<v>let|lets|released|releases|set free|sets free|gave away|gives away|threw away|throws away|threw back|throws back|sold|sells|donated|donates|gave|gives|lost|loses|ate|eats|used|uses|spent|spends|returned|returns)'

def 比例移出(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    m1 = re.search('(?i)\\b(?P<s>[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey) (?:caught|catches|had|has|have|picked|picks|collected|collects|bought|buys|baked|bakes|made|makes|found|finds|grew|grows|harvested|harvests|got|gets|received|receives|owned|owns) (?P<n>' + _數 + ') (?P<x>[a-z]+)\\b', 全)
    if not m1:
        return None
    後 = 全[m1.end():]
    m2 = re.search('(?i)^(?:,? (?:and )?then|,? and|\\.(?: (?:Then|Later|Afterwards|After that),?)? (?:he|she|they|[A-Z][a-z]+)) (?:' + _移出 + ') (?P<p>' + _比 + ') of (?:them|those|it|the ' + re.escape(m1.group('x')) + ')(?: go| away| back| free)?\\.?', 後)
    if not m2:
        return None
    if re.sub('\\s+', ' ', 後[m2.end():]).strip() != 句們[-1].strip() and re.sub('\\s+', ' ', 後[m2.end():]).strip() != '':
        return None
    if len(_數個(全)) != 2:
        return None
    n, p = (_值(m1.group('n')), _比值(m2.group('p')))
    if p > 1:
        return None
    if re.search('(?i)^how many(?: ' + re.escape(m1.group('x')) + ')? (?:did|does|do|will) (?:he|she|they|[A-Z][a-z]+) (?:keep|have left|still have|have now|have)\\b|^how many(?: ' + re.escape(m1.group('x')) + ')? (?:are|were|is|was) (?:left|remaining)\\b', 問):
        v = n * (1 - p)
        說 = f"{n} {m1.group('x')} × (1 − {p})＝{v}（{m2.group('v')} {m2.group('p')} of them＝比例份移出，剩下的留著）"
    elif re.search('(?i)^how many(?: ' + re.escape(m1.group('x')) + ')? (?:did|does|do|will) (?:he|she|they|[A-Z][a-z]+) ' + re.escape(re.split('\\s', m2.group('v'))[0][:3]), 問):
        v = n * p
        說 = f'{n} × {p}＝{v}（問的就是移出量）'
    else:
        return None
    if v.denominator != 1:
        return None
    return (v, '二 比例移出', 說)
_期 = '(?P<u>day|week|month|year|hour|minute)'

def 速率個數(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 3:
        return None
    m1 = re.search('(?i)\\b(?:a|an|one|each|every) (?P<x>[a-z]+) (?P<v>[a-z]+s) (?P<r>' + _數 + ') (?P<y>[a-z]+)(?: of [a-z]+)? (?:a|an|per|each|every) ' + _期 + '\\b', 全)
    if not m1:
        return None
    x = m1.group('x').lower()
    m2 = re.search('(?i)\\b(?:[A-Z][a-z]+|[Hh]e|[Ss]he|[Tt]hey|[Tt]he [a-z]+) (?:has|have|had|owns|own|keeps|keep|raises|raise) (?P<n>' + _數 + ') (?P<xs>[a-z]+)\\b', 全)
    if not m2 or _單(m2.group('xs')) != _單(x):
        return None
    y = m1.group('y').lower()
    m3 = re.search('(?i)^how (?:many|much) (?P<y>[a-z]+) .*?\\b(?:in|for|over|after) (?P<d>' + _數 + ') (?P<u>[a-z]+)\\?$', 問)
    if not m3 or _單(m3.group('y')) != _單(y) or _單(m3.group('u')) != m1.group('u').lower():
        return None
    if not re.search('(?i)\\b' + re.escape(_單(x)) + 's?\\b|\\bthey\\b', 問):
        return None
    r_, n, d = (_值(m1.group('r')), _值(m2.group('n')), _值(m3.group('d')))
    return (r_ * n * d, '三 速率×個數×時段', f"每 {x} 每 {m1.group('u')} {r_} {y} × {n} {x} × {d} {m3.group('u')}＝{r_ * n * d}")

def _錢或數(s):
    s = s.strip()
    if s.startswith('$'):
        return Fraction(s[1:].replace(',', ''))
    return _值(s)
_量 = '(?:\\$\\d[\\d,]*(?:\\.\\d+)?|' + _數 + ')'

def 比較合計(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 2:
        return None
    m = re.search('(?i)\\b(?P<a>[A-Z][a-z]+) (?:will )?(?P<v>[a-z]+) (?P<d>' + _量 + ') (?P<dir>more|less|fewer)(?: [a-z]+)?(?: (?:in|per|each|a) [a-z]+)? than (?P<b>[A-Z][a-z]+)\\b', 全)
    if m:
        a, b = (m.group('a'), m.group('b'))
        if a == b or a.lower() in ('if', 'the', 'how'):
            return None
        mb = re.search('(?i)\\b' + re.escape(b) + ' (?:will )?[a-z]+ (?P<n>' + _量 + ')\\b', 全[m.end():])
        if not mb:
            return None
        if not re.search('(?i)\\b(?:' + re.escape(a) + ' and ' + re.escape(b) + '|' + re.escape(b) + ' and ' + re.escape(a) + ')\\b.*\\b(?:combined|together|altogether|in total|in all|total)\\b|\\btotal\\b.*\\b(?:both|' + re.escape(a) + ' and ' + re.escape(b) + ')\\b', 問):
            return None
        d, n = (_錢或數(m.group('d')), _錢或數(mb.group('n')))
        a值 = n + d if m.group('dir').lower() == 'more' else n - d
        if a值 < 0:
            return None
        return (n + a值, '四 比較差合計', f"{b}＝{n}；{a} 比 {b} {m.group('dir')} {d} → {a值}；合計 {n + a值}")
    m = re.search('(?i)\\b(?P<a>[A-Z][a-z]+) is (?P<d>' + _數 + ') years? (?P<dir>older|younger) than (?P<b>[A-Z][a-z]+)\\b', 全)
    s = re.search('(?i)\\bthe sum of their ages is (?P<s>' + _數 + ')\\b', 全)
    q = re.search('(?i)^how old is (?P<w>[A-Z][a-z]+)\\?$', 問)
    if not (m and s and q) or q.group('w') not in (m.group('a'), m.group('b')):
        return None
    d, S = (_值(m.group('d')), _值(s.group('s')))
    大 = (S + d) / 2
    a值 = 大 if m.group('dir').lower() == 'older' else S - 大
    w = a值 if q.group('w') == m.group('a') else S - a值
    if w.denominator != 1 or w < 0:
        return None
    return (w, '四 和差（年齡）', f"和 {S}、差 {d}（{m.group('a')} {m.group('dir')}）→ {q.group('w')}＝{w}")

def 折扣反推(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 2:
        return None
    m = re.search('(?i)\\b(?:at|with|for) an? (?P<p>\\d+(?:\\.\\d+)?)(?:%| percent) (?:discount|off)\\b|\\b(?P<p2>\\d+(?:\\.\\d+)?)(?:%| percent) (?:discount|off)\\b', 全)
    paid = re.search('(?i)\\b(?:paid|pays|spent|spends) (?P<v>\\$\\d[\\d,]*(?:\\.\\d+)?)', 全)
    if not m or not paid or (not re.search('(?i)\\b(?:original|regular|full|initial) (?:price|cost)\\b|\\bcost (?:originally|before the discount)\\b', 問)):
        return None
    p = Fraction(m.group('p') or m.group('p2')) / 100
    if p >= 1:
        return None
    v = Fraction(paid.group('v')[1:].replace(',', '')) / (1 - p)
    return (v, '五 折扣反推', f"實付 {paid.group('v')}＝原價 ×（1 − {p}）→ 原價 {v}")
_名 = '[A-Z][a-z]+'

def 均分取部分(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 1:
        return None
    m = re.search('(?i)\\b(?:shared|divided|split) (?:equally|evenly) (?:between|among) (?P<ns>' + _名 + '(?:, ' + _名 + ')*,? and ' + _名 + ')\\b', 全)
    t = re.search('(?i)\\b(?:contains|contained|has|had|holds|held|of) (?P<n>' + _數 + ') (?P<x>[a-z]+)\\b', 全)
    if not m or not t:
        return None
    人 = re.findall(_名, m.group('ns'))
    if len(set(人)) != len(人) or len(人) < 2:
        return None
    q = re.search('(?i)^how many(?: (?P<x>[a-z]+))? did (?P<ns>' + _名 + '(?:(?:, ' + _名 + ')*,? and ' + _名 + ')?) (?:get|receive|have)\\b', 問)
    if not q:
        return None
    問人 = re.findall(_名, q.group('ns'))
    if not 問人 or any((p not in 人 for p in 問人)) or len(set(問人)) != len(問人):
        return None
    if q.group('x') and _單(q.group('x')) != _單(t.group('x')):
        return None
    n = _值(t.group('n'))
    v = n / len(人) * len(問人)
    if v.denominator != 1:
        return None
    return (v, '六 均分取部分', f'{n} 均分給 {len(人)} 人 → 每人 {n / len(人)}；{len(問人)} 人合計 {v}')

def 比例剩餘(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 2:
        return None
    m = re.search('(?i)\\b(?P<n>' + _數 + ') (?P<u>[A-Za-z]+)\\b.*?\\b(?P<p>' + _比 + ') (?:of (?:it|the [a-z ]+) )?(?:is|are|was|were|has been|have been) (?:already )?(?:busy|used|full|filled|taken|occupied|used up|in use)\\b', 全)
    if not m:
        m = re.search('(?i)\\b(?P<n>' + _數 + ') (?P<u>[A-Za-z]+)\\b[^.]*? has (?P<p>' + _比 + ') (?:already )?(?:used|full|filled|taken|occupied|in use)\\b', 全)
    if not m or not re.search('(?i)\\b(?:available|free|left|remaining|empty|unused)\\b', 問):
        return None
    u = m.group('u')
    if not re.search('(?i)\\b(?:' + re.escape(u) + '|' + re.escape(_單(u)) + ')\\b|\\bgigabytes?\\b|\\bmegabytes?\\b', 問) and (not re.search('(?i)how much', 問)):
        return None
    n, p = (_值(m.group('n')), _比值(m.group('p')))
    if p > 1:
        return None
    return (n * (1 - p), '七 比例剩餘', f'{n} {u} ×（1 − {p}）＝{n * (1 - p)}')
_升 = '(?:goes up|went up|increases|increased|rises|rose|grows|grew|gains|gained|appreciates|appreciated)'
_降 = '(?:goes down|went down|decreases|decreased|drops|dropped|falls|fell|loses|lost|depreciates|depreciated|declines|declined)'

def 線性變化(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 3:
        return None
    m = re.search('(?i)\\b(?P<dir>' + _升 + '|' + _降 + ')(?: in (?:value|price|worth))?(?: by)? (?P<r>\\$\\d[\\d,]*(?:\\.\\d+)?) (?:a|per|each|every) (?P<u>year|month|week|day)\\b', 全)
    b = re.search('(?i)\\b(?:bought (?:it|the [a-z]+|a [a-z]+) for|paid|was worth|is worth|was valued at|cost|costs|was priced at) (?P<b>\\$\\d[\\d,]*(?:\\.\\d+)?)', 全)
    q = re.search('(?i)\\bhow much (?:is|will) (?:it|the [a-z]+|his [a-z]+|her [a-z]+) (?:be )?worth (?:after|in) (?P<n>' + _數 + ') (?P<u>years?|months?|weeks?|days?)\\b', 問)
    if not (m and b and q) or _單(q.group('u')) != m.group('u').lower():
        return None
    R, B, n = (_錢或數(m.group('r')), _錢或數(b.group('b')), _值(q.group('n')))
    v = B + R * n if re.fullmatch(_升, m.group('dir'), re.I) else B - R * n
    return (v, '八 線性變化', f"起值 {B}，每 {m.group('u')} {m.group('dir')} {R} × {n} → {v}")

def 年齡時點(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 3:
        return None
    m = re.search('(?i)\\b(?P<a>[A-Z][a-z]+) was (?P<x>' + _數 + ')(?: years old)? when (?P<b>[A-Z][a-z]+) was (?P<y>' + _數 + ')(?: years old)?\\b', 全)
    q = re.search('(?i)^how old (?:will|would) (?P<w>[A-Z][a-z]+) be when (?P<o>[A-Z][a-z]+) (?:turns|is|becomes|will be) (?P<z>' + _數 + ')(?: years old)?\\?$', 問)
    if not (m and q) or m.group('a') == m.group('b') or {q.group('w'), q.group('o')} != {m.group('a'), m.group('b')}:
        return None
    x, y, z = (_值(m.group('x')), _值(m.group('y')), _值(q.group('z')))
    差 = x - y if q.group('w') == m.group('a') else y - x
    v = z + 差
    return (v, '九 年齡時點差', f"{m.group('a')} {x} 歲時 {m.group('b')} {y} 歲 → 年齡差不變；{q.group('o')} {z} 歲時 {q.group('w')}＝{v}")

def _錢分(s):
    s = s.strip().lower()
    if s.startswith('$'):
        return (Fraction(s[1:].replace(',', '')) * 100, '分')
    m = re.fullmatch('(' + _數 + ') cents?', s)
    if m:
        return (_值(m.group(1)), '分')
    m = re.fullmatch('(' + _數 + ') dollars?', s)
    if m:
        return (_值(m.group(1)) * 100, '分')
    m = re.fullmatch('(' + _數 + ')(?: [a-z]+)?', s)
    return (_值(m.group(1)), '個') if m else (None, None)

def 和差(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 2:
        return None
    錢 = '(?:\\$\\d[\\d,]*(?:\\.\\d+)?|' + _數 + ' (?:cents?|dollars?|[a-z]+))'
    t = re.search('(?i)\\b(?P<a>[A-Z][a-z]+) and (?P<b>[A-Z][a-z]+) (?:have|had|own|owned|collected|saved) (?:a total of )?(?P<t>' + 錢 + ') (?:between them|together|in total|altogether|combined)\\b', 全)
    d = re.search('(?i)\\b(?P<p>[A-Z][a-z]+) (?:has|had|owns|collected|saved) (?P<d>' + 錢 + ') (?P<dir>more|less|fewer)(?: [a-z]+)? than (?P<o>[A-Z][a-z]+)\\b', 全)
    q = re.search('(?i)^how (?:many|much)(?: (?P<u>cents|dollars|money|[a-z]+))? (?:does|did|do) (?P<w>[A-Z][a-z]+) (?:have|own|get|save|collect)\\b', 問)
    if not (t and d and q):
        return None
    名們 = {t.group('a'), t.group('b')}

    def 認(x):
        for y in 名們:
            if x == y or (len(x) >= 5 and len(y) >= 5 and (x[:5] == y[:5])):
                return y
        return None
    p, o, w = (認(d.group('p')), 認(d.group('o')), 認(q.group('w')))
    if not (p and o and w) or p == o:
        return None
    T, tu = _錢分(t.group('t'))
    D, du = _錢分(d.group('d'))
    if T is None or D is None or tu != du:
        return None
    if D > T:
        return None
    多 = d.group('dir').lower() == 'more'
    p值 = (T + D) / 2 if 多 else (T - D) / 2
    v = p值 if w == p else T - p值
    if tu == '分':
        u = (q.group('u') or '').lower()
        if u == 'cents':
            pass
        elif u in ('dollars', 'money', '') and 'cent' not in 問.lower():
            v = v / 100
        else:
            return None
    if v.denominator != 1 and tu != '分' or v < 0:
        return None
    return (v, '十 和差', f"{p}＋{o}＝{t.group('t')}，{p} 多 {d.group('d')}（{d.group('dir')}）→ {w}＝{v}")

def 多組每人(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    組 = []
    for m in re.finditer('(?i)\\b(?P<n>' + _數 + ') (?:other |more )?(?P<p>[a-z]+) (?:each (?P<v1>[a-z]+) (?P<a1>' + _數 + ') (?P<x1>[a-z]+)|(?:are |were )?(?P<v2>[a-z]+) (?P<a2>' + _數 + ') (?P<x2>[a-z]+) each)\\b', 全):
        組.append((_值(m.group('n')), m.group('p').lower(), _值(m.group('a1') or m.group('a2')), _單(m.group('x1') or m.group('x2'))))
    if len(組) < 2 or len({g[3] for g in 組}) != 1 or len(_數個(全)) != 2 * len(組):
        return None
    x = 組[0][3]
    if not re.search('(?i)\\bhow many (?:total )?' + re.escape(x) + 's?\\b.*\\b(?:total|in all|altogether|for sale|together)\\b|\\bhow many total ' + re.escape(x), 問):
        return None
    if len({g[1] for g in 組}) != len(組):
        return None
    v = sum((g[0] * g[2] for g in 組))
    return (v, '十一 多組每人量合計', '＋'.join((f'{g[0]} {g[1]}×{g[2]}' for g in 組)) + f'＝{v} {x}')

def 比例均分(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) != 3:
        return None
    t = re.search('(?i)\\b(?:raised|collected|has|had|earned|won|received|saved) (?P<t>\\$\\d[\\d,]*(?:\\.\\d+)?)', 全)
    p = re.search('(?i)\\b(?:donated|gave|gives|donates|sent|sends|split|divided|shared|spent) (?P<p>' + _比 + ')(?: of (?:it|the money|that|this))? (?:to|among|between) (?:an? |the )?(?:[a-z]+ ){0,3}(?:with|of|among) (?P<k>' + _數 + ') (?P<o>[a-z]+)\\b', 全)
    q = re.search('(?i)^how much(?: money)? (?:will|does|did|would) each (?P<o>[a-z]+) (?:receive|get)\\b', 問)
    if not (t and p and q) or _單(q.group('o')) != _單(p.group('o')):
        return None
    T, P, k = (_錢或數(t.group('t')), _比值(p.group('p')), _值(p.group('k')))
    if P > 1 or k == 0:
        return None
    return (T * P / k, '十二 比例再均分', f'{T} × {P} ÷ {k}＝{T * P / k}')

def 比率反推(句們):
    全 = ' '.join(句們)
    if len(_數個(全)) != 3:
        return None
    m = re.search('(?i)\\b(?:has|have|had|uses|use|used|needs|need|mixes|mix) (?P<a>' + _數 + ') (?P<x>[a-z]+ of [a-z]+|[a-z]+ [a-z]+s|[a-z]+) for every (?P<b>' + _數 + ') (?P<y>[a-z]+ of [a-z]+|[a-z]+ [a-z]+s|[a-z]+)\\b', 全)
    if not m:
        return None
    x, y = (m.group('x').lower(), m.group('y').lower())
    if x == y:
        return None
    問 = 句們[-1]
    名 = '(?:[a-z]+ of )?[a-z]+(?: [a-z]+)?'
    q = re.search('(?i)^how many (?P<w>' + 名 + ') (?:does|do|did|will) .+?\\b(?:if|when) (?:he|she|they|[A-Z][a-z]+) (?:has|have|had|uses|use|used) (?P<n>' + _數 + ') (?P<z>' + 名 + ')\\?$', 問)
    if not q:
        q = re.search('(?i)\\b(?:has|have|had|uses|use|used) (?P<n>' + _數 + ') (?P<z>' + 名 + ')\\b.*\\bhow many (?P<w>' + 名 + ') (?:does|do|did|will)\\b', 全[m.end():])
    if not q:
        return None
    w, z = (q.group('w').lower(), q.group('z').lower())
    a, b, n = (_值(m.group('a')), _值(m.group('b')), _值(q.group('n')))
    if z == x and w == y:
        v = n / a * b
    elif z == y and w == x:
        v = n / b * a
    else:
        return None
    if v.denominator != 1:
        return None
    return (v, '十五 比率反推', f'{a} {x} 對 {b} {y}；有 {n} {z} → {w} {v}')
_倍詞 = {**_R.值('運算·倍·字', '倍'), 'three times': 3, 'four times': 4, 'five times': 5, 'half': Fraction(1, 2)}

def 比較倍合計(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(re.sub('(?i)\\bthe two\\b', '', 全))) != 1:
        return None
    m = re.search('(?i)\\b(?P<a>[A-Z][a-z]+) (?P<v>[a-z]+) (?P<n>' + _量 + ')(?: (?P<u>[a-z]+))?, (?:which (?:was|is)|that (?:was|is)) (?P<k>' + _K字 + '|three times|four times|five times|half) as (?:far|much|many|long)(?: [a-z]+)? as (?P<b>[A-Z][a-z]+)(?: (?:did|does|[a-z]+ed))?\\b', 全)
    if not m or m.group('a') == m.group('b'):
        return None
    if not re.search('(?i)\\b(?:in total|altogether|combined|together|in all)\\b', 問) or not re.search('(?i)\\b(?:the two|both|they|' + re.escape(m.group('a')) + ' and ' + re.escape(m.group('b')) + '|' + re.escape(m.group('b')) + ' and ' + re.escape(m.group('a')) + ')\\b', 問):
        return None
    if m.group('u') and (not re.search('(?i)\\b' + re.escape(m.group('u')[:5]), 問)) and (not re.search('(?i)how much', 問)):
        return None
    n, k = (_錢或數(m.group('n')), Fraction(_倍詞[m.group('k').lower()]))
    v = n + n / k
    return (v, '十六 比較倍合計', f"{m.group('a')} {n}＝{k} × {m.group('b')} → {m.group('b')} {n / k}；合計 {v}")

def 都不是(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    q = re.search('(?i)\\bneither (?P<p>[a-z]+) nor (?P<q>[a-z]+)\\b', 問)
    if not q:
        return None
    t = re.search('(?i)\\b(?:there (?:are|were) |has |have |had |of the |out of (?:the )?)(?P<t>' + _數 + ') (?P<x>[a-z]+)\\b', 全)
    if not t:
        return None
    值們 = {}
    for p in (q.group('p'), q.group('q')):
        m = re.search('(?i)\\b(?P<n>' + _數 + ')(?: of (?:the|them|these) ?(?:[a-z]+)?)? (?:are|were|is|was) ' + re.escape(p) + '\\b', 全)
        if not m:
            return None
        值們[p] = _值(m.group('n'))
    if len(_數個(全)) != 3:
        return None
    T = _值(t.group('t'))
    v = T - sum(值們.values())
    return (v, '十七 都不是', f'整體 {T} − ' + ' − '.join((f'{k} {n}' for k, n in 值們.items())) + f'＝{v}')
_分母 = {'halves': 2, 'thirds': 3, 'fourths': 4, 'quarters': 4, 'fifths': 5, 'sixths': 6, 'sevenths': 7, 'eighths': 8, 'ninths': 9, 'tenths': 10}

def 剩比例(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) > 3:
        return None
    t = re.search('(?i)\\b(?:has|had|have|there (?:are|were)) (?P<t>\\d[\\d,]*|' + _數 + ') (?P<x>[a-z]+)\\b', 全)
    f = re.search('(?i)\\b(?:only )?(?P<a>' + _數 + ')[ -](?P<b>halves|thirds|fourths|quarters|fifths|sixths|sevenths|eighths|ninths|tenths) of (?:the|them|it)(?: [a-z]+)? (?:are|is|were|was) (?:left|remaining)\\b|\\b(?:only )?(?P<p>' + _比 + ') of (?:the|them|it)(?: [a-z]+)? (?:are|is|were|was) (?:left|remaining)\\b', 全)
    s = re.search('(?i)\\b(?:sold|gave away|lost|used|ate|donated|threw away|removed) some\\b', 全)
    q = re.search('(?i)^how many(?: [a-z]+)? (?:did|do|does|were|was) (?:they|he|she|[A-Z][a-z]+|the [a-z]+)? ?(?P<v>sell|sold|give away|lose|lost|use|used|eat|donate|throw away|remove|removed)\\b', 問)
    if not (t and f and s and q):
        return None
    T = _值(t.group('t'))
    p = Fraction(_值(f.group('a')), _分母[f.group('b').lower()]) if f.group('a') else _比值(f.group('p'))
    if p > 1:
        return None
    v = T * (1 - p)
    if v.denominator != 1:
        return None
    return (v, '十八 剩比例問移出', f'{T} × (1 − 剩 {p})＝移出 {v}')

def 剩比例問剩(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if len(_數個(全)) > 3 or not re.search('(?i)^how many(?: [a-z]+)? (?:are|were|is|was) (?:left|remaining)\\b', 問):
        return None
    t = re.search('(?i)\\b(?:has|had|have|there (?:are|were)) (?P<t>\\d[\\d,]*|' + _數 + ') (?P<x>[a-z]+)\\b', 全)
    f = re.search('(?i)\\b(?:only )?(?P<a>' + _數 + ')[ -](?P<b>halves|thirds|fourths|quarters|fifths|sixths|sevenths|eighths|ninths|tenths) of (?:the|them|it)(?: [a-z]+)? (?:are|is|were|was) (?:left|remaining)\\b', 全)
    s = re.search('(?i)\\b(?:sold|gave away|lost|used|ate|donated|threw away|removed) some\\b', 全)
    if not (t and f and s):
        return None
    p = Fraction(_值(f.group('a')), _分母[f.group('b').lower()])
    v = _值(t.group('t')) * p
    return (v, '十八b 剩比例問剩', f"{_值(t.group('t'))} × 剩 {p}＝{v}") if p <= 1 and v.denominator == 1 else None
_項 = '(?:[Tt]he |[Hh]er |[Hh]is |[Tt]heir )?(?P<i>[a-z]+(?: [a-z]+)?)'
_單位時 = '(?P<u>minutes?|hours?|seconds?|days?)'

def 各項合計(句們):
    問 = _問尾(句們[-1])
    q = re.search('(?i)^how many ' + _單位時 + '(?: in)? (?:total|in total|altogether|in all)?\\b.*\\b(?:everything|all of them|all|in total|altogether|total)\\b', 問)
    if not q or not re.search('(?i)\\b(?:everything|all (?:of )?(?:them|the [a-z]+)|in total|altogether|total)\\b', 問):
        return None
    U = _單(q.group('u'))
    值 = {}
    for s in 句們[:-1]:
        s0 = s.rstrip('.')
        m = re.fullmatch(_項 + ' (?:takes?|took|needs?|needed|lasts?|lasted) (?P<n>' + _數 + ') ' + _單位時 + '(?: to [a-z]+(?: [a-z]+)?)?', s0)
        if m:
            if _單(m.group('u')) != U:
                return None
            值[m.group('i').lower()] = _值(m.group('n'))
            continue
        m = re.fullmatch(_項 + ' (?:takes?|took|needs?|needed|lasts?|lasted) (?P<k>' + _K字 + '|three times|four times|half) as (?:long|much time) as (?:the |her |his |their )?(?P<j>[a-z]+(?: [a-z]+)?)(?: to [a-z]+(?: [a-z]+)?)?(?: do)?', s0)
        if m:
            j = m.group('j').lower()
            if j not in 值:
                return None
            值[m.group('i').lower()] = 值[j] * Fraction(_倍詞[m.group('k').lower()])
            continue
        m = re.fullmatch(_項 + ' (?:takes?|took|needs?|needed|lasts?|lasted) (?P<n>' + _數 + ') ' + _單位時 + ' (?P<d>less|more|longer|shorter)(?: time)?(?: to [a-z]+(?: [a-z]+)?)? than (?:the |her |his |their )?(?P<j>[a-z]+(?: [a-z]+)?)(?: to [a-z]+(?: [a-z]+)?)?(?: do)?', s0)
        if m:
            j = m.group('j').lower()
            if j not in 值 or _單(m.group('u')) != U:
                return None
            d = _值(m.group('n'))
            值[m.group('i').lower()] = 值[j] + d if m.group('d').lower() in ('more', 'longer') else 值[j] - d
            continue
        if re.search('\\d', s0) or (_數個(s0) and 值):
            return None
    if len(值) < 2 or any((v < 0 for v in 值.values())):
        return None
    v = sum(值.values())
    return (v, '十九 各項時長合計', '＋'.join((f'{k} {n}' for k, n in 值.items())) + f'＝{v} {U}')

def 連字單位(句們):
    全 = ' '.join(句們[:-1])
    問 = _問尾(句們[-1])
    組 = [(m.group('n'), m.group('k'), m.group('u').lower(), m.group('x')) for m in re.finditer('(?i)\\b(?P<n>' + _數 + ') (?P<k>\\d+(?:\\.\\d+)?)-(?P<u>[a-z]+) (?P<x>[a-z]+)\\b', 全)]
    if not 組 or len({g[2] for g in 組}) != 1:
        return None
    U = 組[0][2]
    if not re.search('(?i)^how (?:many|much) ' + re.escape(U) + 's?\\b', 問):
        return None
    if len(_數個(全.replace('-', ' '))) != 2 * len(組) or _數個(問):
        return None
    if re.search('(?i)\\b(?:each|per|every)\\b', 問):
        return None
    v = sum((_值(g[0]) * Fraction(g[1]) for g in 組))
    return (v, '二十 件數×連字號單位', '＋'.join((f'{g[0]}×{g[1]} {U}' for g in 組)) + f'＝{v}')

def 賣出利潤(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    if not re.search('(?i)^how much (?:will|would|is|was|did|does) (?:be )?(?:his|her|their|the) (?:total )?profit\\b|^how much (?:total )?profit (?:will|would|did|does)\\b', 問):
        return None
    錢 = '\\$(?P<{0}>\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)'
    b = re.search('(?i)\\bbought (?P<n>' + _數 + ') (?P<c>[a-z]+)(?: of (?P<x>[a-z]+(?: [a-z]+)?))?\\b', 全)
    s = re.search('(?i)\\bsells?(?: them)? (?:them )?(?:for|at) ' + 錢.format('p') + ' (?:each|apiece|per (?P<pu>[a-z]+(?: [a-z]+)?))', 全)
    e = re.search('(?i)\\beach (?P<c>[a-z]+) (?:has|contains|holds) (?P<m>' + _數 + ') (?P<x>[a-z]+(?: [a-z]+)?)\\b', 全)
    c = re.search('(?i)\\b(?:bought|paid|spent)(?: (?:the|all|all the) (?:' + _數 + ' )?[a-z]+)? (?:for )?' + 錢.format('c') + '(?! each| per| apiece)', 全)
    if not (b and s and c):
        return None
    n = _值(b.group('n'))
    件 = n
    數量 = len(_數個(re.sub('(?i)\\b(the|all the) ' + re.escape(b.group('n')) + ' ', '\\1 ', 全)))
    if e:
        if _單(e.group('c')) != _單(b.group('c')):
            return None
        件 = n * _值(e.group('m'))
        if 數量 != 4:
            return None
    elif 數量 != 3:
        return None
    p = Fraction(s.group('p').replace(',', '') if not s.group('p').startswith('.') else '0' + s.group('p'))
    C = Fraction(c.group('c').replace(',', ''))
    v = 件 * p - C
    return (v, '二一 賣出利潤', f'賣 {件} 件 × ${p} − 成本 ${C}＝{v}')
_一 = '(?:a|an|one|two|three|four|five|six|seven|eight|nine|ten|\\d+)'

def _品(片):
    片 = 片.strip().lower()
    m = re.fullmatch('(?P<n>' + _一 + ') (?:(?:cups?|pieces?|bowls?|slices?|glasses?|bottles?|plates?|bags?|boxes?|cans?|orders?|scoops?) of )?(?P<x>[a-z]+(?: [a-z]+)?)', 片)
    if not m:
        return None
    n = m.group('n')
    return (1 if n in ('a', 'an') else _值(n), _單(m.group('x').split()[-1]) if ' ' not in m.group('x') else m.group('x'))

def 點單合計(句們):
    全 = ' '.join(句們)
    問 = _問尾(句們[-1])
    q = re.search('(?i)^how much(?: money)? (?:did|do|does|will) (?P<s>[A-Z][a-z]+) and (?:her|his|their) (?:friends|family|kids|children) (?:need to |have to )?(?:pay|spend)\\b', 問)
    if not q:
        return None
    S = q.group('s')
    單 = {}
    for m in re.finditer('(?i)\\b(?P<it>' + _一 + ' (?:[a-z]+ of )?[a-z]+(?: [a-z]+)?) (?:is|costs?|was|are) \\$(?P<p>\\d+(?:\\.\\d+)?)', 全):
        x = _品(m.group('it'))
        if x:
            單[x[1]] = Fraction(m.group('p'))
    if len(單) < 2:
        return None
    o = re.search('(?i)\\b(?:' + S + '|[Ss]he|[Hh]e) (?:ordered|bought|got|had) (?P<l>[^.]+?)\\.', 全)
    if not o:
        return None

    def 解列(l):
        out = []
        for 片 in re.split(',? and |, ', l):
            x = _品(片)
            if not x or x[1] not in 單:
                return None
            out.append(x)
        return out
    自 = 解列(o.group('l'))
    f = re.search('(?i)\\b(?P<k>' + _一 + ') of (?:her|his) friends ordered the same(?:, but each of them also (?:bought|ordered|got|had) (?P<l>[^.]+?))?\\.', 全)
    if not 自 or not f:
        return None
    k = _值(f.group('k')) if f.group('k').lower() not in ('a', 'an') else 1
    加 = 解列(f.group('l')) if f.group('l') else []
    if 加 is None:
        return None
    一份 = sum((n * 單[x] for n, x in 自))
    v = 一份 * (1 + k) + k * sum((n * 單[x] for n, x in 加))
    return (v, '二二 點單合計', f'{S} 一份 {一份}；{k} 位朋友 the same → ×{1 + k}；each of them also ＋{k}×{sum((n * 單[x] for n, x in 加))} → {v}')
_算們 = (('比例移出', 比例移出), ('速率個數', 速率個數), ('比較合計', 比較合計), ('折扣反推', 折扣反推), ('均分部分', 均分取部分), ('比例剩餘', 比例剩餘), ('線性變化', 線性變化), ('年齡時點', 年齡時點), ('和差', 和差), ('多組每人', 多組每人), ('比例均分', 比例均分), ('比率反推', 比率反推), ('比較倍合計', 比較倍合計), ('都不是', 都不是), ('剩比例', 剩比例), ('各項合計', 各項合計), ('連字單位', 連字單位), ('利潤', 賣出利潤), ('點單', 點單合計), ('八十比例', lambda 句們: __import__('英文讀解_八十').算(句們)))

def 算(q):
    句們 = 切句(q)
    if not 句們 or (not 句們[-1].endswith('?') and (not re.match('(?i)^(?:calculate|find|determine|what)', 句們[-1]))):
        return None
    for 名, f in _算們:
        if _子(名):
            x = f(句們)
            if x and _乾(x[0]):
                return (x[0], x[1], x[2])
    return None

def 解(q):
    if not 開():
        return None
    try:
        x = 算(q)
    except Exception:
        return None
    if not x:
        return None
    from 英文讀解_六三 import _收
    r = _收(x[0], x[1], x[2])
    r['過程'] = [s.replace('讀英文六三', '讀英文六五') for s in r['過程']]
    return r
_旁 = '(?:[Hh]is|[Hh]er|[Tt]heir) (?:little |younger |older |big |baby )?(?:sister|brother|friend|mom|mother|dad|father|son|daughter|cousin|dog|cat|neighbor|wife|husband|aunt|uncle|grandma|grandpa)'
_耗 = '(?:ate|eats|drank|drinks|used|uses|lost|loses|broke|breaks|took|takes|threw away|throws away|spilled|spills)'

def 旁人守(q, r):
    if not _子('旁人') or r.get('status') != 'ok':
        return None
    句們 = 切句(q)
    if len(句們) < 2:
        return None
    問 = _問尾(句們[-1])
    mq = re.search('^[Hh]ow many (?P<x>[a-z]+) (?:does|did|do|will) (?P<p>[A-Z][a-z]+) (?:have|still have|have left|own)\\b', 問)
    if not mq or not re.search('\\b' + mq.group('p') + ' (?:has|had|have|owns|owned|bought|collected|got)\\b', ' '.join(句們[:-1])):
        return None
    p, x = (mq.group('p'), _單(mq.group('x')))
    for s in 句們[:-1]:
        m = re.match('^(?P<o>' + _旁 + '|[A-Z][a-z]+) ' + _耗 + ' (?P<n>' + _數 + ') (?P<x>[a-z]+)(?P<rest>[^.?!]*)', s)
        if not m or _單(m.group('x')) != x or m.group('o') == p:
            continue
        if re.match('(?i)^(?:he|she|they|it|there|the|a|an|each|every|if|then|later|now|having|after|before|when|while|yesterday|today)$', m.group('o')):
            continue
        if re.search('(?i)\\b(?:of them|of (?:his|her|their) |from (?:him|her|them|' + re.escape(p) + ')|' + re.escape(p) + "'s)\\b", m.group('rest') + ' ' + s):
            continue
        return _拒(r, f"{m.group('o')} {m.group('n')} {m.group('x')}：消耗的主體不是 {p}，物是不是 {p} 的沒說（of them／{p}'s／from him 才算）")
    return None

def 基準守(q, r):
    if not _子('基準') or r.get('status') != 'ok':
        return None
    全 = ' '.join(切句(q))
    for m in re.finditer('\\b(?P<p>[A-Z][a-z]+) (?:has|had|have|owns|collected|bought) (?:twice|three times|four times|half|\\d+ times|' + _數 + ' (?:more|fewer|less)) (?:as many |as much )?(?:[a-z]+ ){1,2}(?:as|than) (?P<z>(?:[a-z]+ )?[a-z]+)\\b', 全):
        z = m.group('z').split()
        頭 = re.escape(z[-1][:-1] if z[-1].endswith('s') else z[-1])
        if len(z) == 2:
            頭 = re.escape(z[0]) + ' ' + 頭
        主們 = set(re.findall('\\b([A-Z][a-z]+) (?:has|had|have|owns|collected|bought) ' + _數 + ' ' + 頭, 全))
        if m.group('p') not in 主們 and len(主們) >= 2:
            return _拒(r, f"{m.group('p')} 比較的基準 {m.group('z')} 有 {len(主們)} 個擁有者（{'、'.join(sorted(主們))}），沒說是誰的")
    return None

def 訂正(q, r):
    if not _子('訂正') or r.get('status') != 'ok' or r.get('value') is None:
        return None
    句們 = 切句(q)
    for f in (比較倍合計, 剩比例問剩):
        x = f(句們)
        if x and Fraction(str(r['value'])) != x[0]:
            from 英文讀解_六三 import _收
            n = _收(x[0], x[1], x[2])
            n['過程'] = [s.replace('讀英文六三', '讀英文六五') for s in n['過程']] + [f"（讀英文六五 訂正：主讀法原答 {r['value']}）"]
            return n
    return None

def 守(q, r):
    if not 開():
        return r
    for f in (存守, 旁人守, 基準守, 訂正):
        try:
            x = f(q, r)
        except Exception:
            x = None
        if x is not None:
            return x
    return r
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(存守(q, {'status': 'ok', 'value': 1, '過程': []}))
