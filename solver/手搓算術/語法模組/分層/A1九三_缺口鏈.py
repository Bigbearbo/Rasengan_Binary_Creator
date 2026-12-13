# -*- coding: utf-8 -*-
import itertools
import json
import re
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
MOD = HERE.parent
for _p in (MOD, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))
import 英文讀解_A1八七 as z
_U, _乘, _加, _可乘, _合理, _正名, _幹, _單 = (z._U, z._乘, z._加, z._可乘, z._合理, z._正名, z._幹, z._單)

def _參(名, 預=None):
    for i, x in enumerate(sys.argv):
        if x == 名 and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
        if x.startswith(名 + '='):
            return x.split('=', 1)[1]
    return 預
_擋序 = [('百分', '%|percent'), ('分數', '\\bhalf\\b|\\bhalves\\b|\\bquarter\\b|\\bthird\\b|\\bfourth\\b|\\bfifth\\b|\\bfraction\\b|\\d+/\\d+'), ('倍', '\\btwice\\b|\\bdouble|\\btriple|\\bthrice\\b|\\btimes (?:as|more|less|bigger|larger|longer|faster|older|the)\\b'), ('比較', '\\bmore\\b|\\bless\\b|\\bfewer\\b|\\bthan\\b'), ('剩其餘', '\\bremaining\\b|\\bthe rest\\b|\\bthe others?\\b|\\bof them\\b'), ('均分合計', '\\bsplit\\b|\\bequally\\b|\\bevenly\\b|\\btogether\\b|\\bcombined\\b|\\baverage\\b'), ('年齡', '\\bolder\\b|\\byounger\\b|\\byears? old\\b|\\bage\\b'), ('商業', '\\bprofit|\\bgain\\b|\\bdiscount|\\boff\\b|\\btax\\b|\\btip\\b|\\binterest\\b|\\bincrease|\\bdecrease'), ('序數時序', '\\bfirst\\b|\\bsecond half\\b|\\bnext\\b|\\bprevious\\b|\\blast (?:week|month|year|time|night|day)\\b')]
_倍詞 = [('\\bhalf(?: of)?\\b', '1/2'), ('\\ba third(?: of)?\\b', '1/3'), ('\\ba quarter(?: of)?\\b', '1/4'), ('\\btwice\\b', '2'), ('\\bdouble[ds]?\\b', '2'), ('\\btriple[ds]?\\b', '3'), ('\\bthrice\\b', '3'), ('\\bone[- ]third(?: of)?\\b', '1/3'), ('\\bone[- ]fourth(?: of)?\\b', '1/4'), ('\\bone[- ]fifth(?: of)?\\b', '1/5'), ('\\btwo[- ]thirds(?: of)?\\b', '2/3'), ('\\bthree[- ]quarters(?: of)?\\b', '3/4'), ('\\bthree[- ]fourths(?: of)?\\b', '3/4')]

class 卡(Exception):
    pass

def _DP(量們, 選們, 准加=False, 准減=False, 上限=4000):
    全 = 量們 + 選們
    n, k = (len(量們), len(選們))
    if n + k > 10:
        raise 卡('量太多')
    表 = {}
    基 = {x[1] for x in 量們}
    for i, x in enumerate(全):
        v, u, 說 = (x[0], x[1], x[2])
        鍵 = x[3] - {_幹(_單(kk)) for kk, _ in u} - {_幹(kk) for kk in z._時} - {_幹(kk) for kk in z._副詞期} - z._時段日 - z._星期 if len(x) > 3 else None
        表[1 << i] = {(u, v): (說, False, 鍵, '基' if i < n else '換')}
    for mask in range(1, 1 << n + k):
        if mask in 表:
            continue
        結 = {}
        sub = mask - 1 & mask
        while sub:
            a, b = (sub, mask ^ sub)
            if 表.get(a) and 表.get(b):
                for (u1, v1), (s1, p1, k1, t1) in 表[a].items():
                    for (u2, v2), (s2, p2, k2, t2) in 表[b].items():
                        uu = _加(u1, u2)
                        if uu is not None and a < b:
                            if k1 is not None and k2 is not None:
                                if k1 & k2 or 准加:
                                    結.setdefault((uu, v1 + v2), (f'({s1}+{s2})', True, k1 | k2, '+'))
                            elif k1 is None and k2 is None and ('換' not in (t1, t2)) or 准加:
                                結.setdefault((uu, v1 + v2), (f'({s1}+{s2})', True, None, '+c'))
                        if uu is not None and 准減 and (v1 > v2) and ('換' not in (t1, t2)):
                            結.setdefault((uu, v1 - v2), (f'({s1}-{s2})', True, None, '-'))
                        if a < b and _可乘(u1, u2):
                            u3 = _乘(u1, u2)
                            if _合理(u3) or (not u3 and 准減):
                                結.setdefault((u3, v1 * v2), (f'{s1}×{s2}', p1 or p2, None, '×'))
                        消 = _可乘(u1, _乘(frozenset(), u2, -1))
                        if v2 and (消 or not {x for x, y in u2 if y > 0} & {'dollar', 'cent'}):
                            u3 = _乘(u1, u2, -1)
                            if _合理(u3) and (消 or (u3 not in 基 and (not 准加))):
                                結.setdefault((u3, v1 / v2), (f'{s1}÷({s2})', p1 or p2, None, '÷'))
                        if len(結) > 上限:
                            raise 卡('組合太多')
            sub = sub - 1 & mask
        表[mask] = 結
    滿 = (1 << n) - 1
    出 = []
    for r in range(k + 1):
        for 選 in itertools.combinations(range(k), r):
            mask = 滿 | sum((1 << n + j for j in 選))
            for (u, v), (s, p, kk, t) in 表.get(mask, {}).items():
                if not 准加 and t in ('+', '基', '換'):
                    continue
                出.append((u, v, s, t))
    return 出

def _命中(出, 目標, 金):
    if 目標 is None:
        按單 = defaultdict(set)
        式 = {}
        for u, v, s, t in 出:
            if _合理(u):
                按單[u].add(v)
                式.setdefault((u, v), s)
        for u, vs in 按單.items():
            if vs == {金}:
                return ('中', f'[{z._印(u)}] ' + 式[u, 金])
        候 = [(len(vs), f'[{z._印(u)}] ' + 式[u, 金]) for u, vs in 按單.items() if 金 in vs]
        if 候:
            return ('多', min(候))
        return ('錯', None) if 按單 else ('無', None)
    vs = {}
    for u, v, s, t in 出:
        if u == 目標 or _正名(u) == _正名(目標):
            vs.setdefault(v, s)
    if not vs:
        return ('無', None)
    if set(vs) == {金}:
        return ('中', vs[金])
    if 金 in vs:
        return ('多', (len(vs), vs[金]))
    return ('錯', sorted((float(x) for x in vs))[:4])
_換補 = [('kilogram', 'gram', 1000), ('liter', 'milliliter', 1000), ('kilometer', 'meter', 1000), ('meter', 'centimeter', 100), ('foot', 'inch', 12), ('yard', 'foot', 3), ('yard', 'inch', 36), ('mile', 'foot', 5280), ('pound', 'ounce', 16), ('gallon', 'ounce', 128), ('gallon', 'quart', 4), ('quart', 'cup', 4), ('pint', 'cup', 2), ('cup', 'ounce', 8), ('dozen', 'item', 12), ('hour', 'second', 3600), ('day', 'hour', 24), ('day', 'minute', 1440), ('week', 'hour', 168), ('year', 'day', 365), ('month', 'day', 30), ('month', 'week', 4), ('dollar', 'cent', 100), ('ton', 'pound', 2000), ('decade', 'year', 10), ('century', 'year', 100), ('minute', 'second', 60), ('hour', 'minute', 60), ('week', 'day', 7), ('year', 'month', 12), ('year', 'week', 52)]
_縮 = {'kg': 'kilogram', 'g': 'gram', 'km': 'kilometer', 'm': 'meter', 'cm': 'centimeter', 'ml': 'milliliter', 'l': 'liter', 'litre': 'liter', 'kilo': 'kilogram', 'mm': 'millimeter', 'gm': 'gram'}

def _換表(量們, 目標, 補=False, 有星期=False):
    出現 = set()
    for x in 量們:
        出現 |= {k for k, _v in x[1]}
    if 目標:
        出現 |= {k for k, _v in 目標}
    選 = []
    表 = z._換算 + (_換補 if 補 else [])
    見 = set()
    for 大, 小, 倍 in 表:
        if (大, 小) == ('week', 'day') and 有星期:
            continue
        if 大 in 出現 and 小 in 出現 and ((大, 小) not in 見):
            見.add((大, 小))
            選.append((Fraction(倍), _U(小, 分母=(大,)), f'{倍}{小}/{大}'))
    return 選

def 鏈(q, 金, 詳=False):
    缺 = []
    s = z._正規(q)
    if z._擋全.search(s):
        類們 = []
        for mm in z._擋全.finditer(s):
            片 = s[mm.start():mm.end() + 8]
            if re.match('(?i)(?:first|second|third|fourth|fifth|next|previous|last)\\b(?! of)', 片):
                類們.append('序數時序')
                continue
            類們.append(next((名 for 名, p in _擋序 if re.match('(?i)(?:' + p + ')', 片)), '其他擋詞'))
        類 = next((x for x in 類們 if x not in ('序數時序', '其他擋詞')), 類們[0])
        缺.append('擋:' + 類)
    s = re.sub('(?i)\\b(\\d+/\\d+)(?:ths?|s)?(?: of)?\\b', '\\1 qqx', s)
    s = re.sub('(?i)(\\d+(?:\\.\\d+)?)\\s*(?:%|percent)(?: of)?', lambda m: f'{Fraction(m.group(1)) / 100} qqx ', s)
    for p, v in _倍詞:
        s = re.sub('(?i)' + p, f' {v} qqx ', s)
    s = re.sub('\\s+', ' ', s)
    句們 = z._句(s)
    if len(句們) < 2:
        raise 卡('句數不足')
    問 = 句們[-1]
    if not (問.endswith('?') or re.match('(?i)^(?:calculate|find|determine|compute|what)\\b', 問)):
        缺.append('所求:末句非問句')
    陳 = 句們[:-1]
    條 = []
    主 = 問
    m = re.match('(?i)^(?:if|given that|assuming) (.+?),? (?:then )?((?:how|what|calculate|find|determine)\\b.*)$', 主)
    if m:
        條.append(m.group(1))
        主 = m.group(2)
    m = re.match('(?i)^(.*?\\b(?:how|what)\\b.*?)(?:,)? (?:if|when|assuming) (.+?)\\??$', 主)
    if m:
        條.append(m.group(2))
        主 = m.group(1)
    m = re.match('(?i)^(.+?), ((?:how|what|calculate|find)\\b.*)$', 主)
    if m and re.search('\\d', m.group(1)):
        條.append(m.group(1))
        主 = m.group(2)
    if z._問擋.search(主):
        缺.append('所求:問擋(剩差比較)')
    求 = z._所求(主) or z._所求補(主, ' '.join(陳 + 條))
    if 求:
        目標, 吃, 時未定 = 求
    else:
        缺.append('所求:讀不出')
        目標, 吃, 時未定 = (None, '', False)
    餘 = 主
    for x in (吃 or '').split('|'):
        if x:
            餘 = 餘.replace(x, ' ', 1)
    if re.search('\\b\\d', 餘) and (not re.search('(?i)\\b(?:in|for|over|during|within|after) \\d', 餘)):
        缺.append('所求:帶數字')
    佔 = {}
    段們 = 陳 + 條 + [餘]
    for _ in range(6):
        try:
            量們 = _帳本無守(段們)
            break
        except z._拒 as e:
            因 = str(e)
            m = re.match('數字 (\\S+) 後面沒有物', 因)
            if not m:
                缺.append('帳本:' + re.sub('[\\d.$/]+', 'N', 因)[:16])
                raise 卡(缺)
            數 = m.group(1)
            放 = False
            for i, t in enumerate(段們):
                for mm in re.finditer('(?<![\\w.$/])' + re.escape(數) + '(?![\\w.]*\\d)(?!\\s+qq)', t):
                    後 = t[mm.end():mm.end() + 20].strip().lower()
                    w0 = (re.match("[a-z'-]+", 後) or [''])[0] if 後 else ''
                    if w0 == '' or w0 in z._名停 or (not re.fullmatch("[a-z][a-z'-]*", w0)):
                        名 = f'qq{chr(97 + len(佔))}'
                        類 = '次數' if w0 in ('times', 'time') else '差量' if w0 in ('more', 'less', 'fewer', 'extra') else '省名(句尾)' if w0 == '' else '子集(of)' if w0 in ('of', 'out') else '省名'
                        佔[名] = 類
                        段們[i] = t[:mm.end()] + ' ' + 名 + t[mm.end():]
                        放 = True
                        break
                if 放:
                    break
            if not 放:
                缺.append('帳本:數字後無物(找不到位)')
                raise 卡(缺)
    else:
        缺.append('帳本:佔位太多')
        raise 卡(缺)
    for 類 in sorted(set(佔.values())):
        缺.append('帳本:數字後無物-' + 類)
    if _同句率(量們):
        缺.append('帳本:同句率不定')
    if len(量們) > 8:
        缺.append('帳本:量太多')
        raise 卡(缺)
    數總 = len(re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?:/\\d+)?(?![\\w.]*\\d)', ' '.join(段們)))
    n吃 = sum((2 if ' for ' in x[2] and re.search('\\d.* for .*\\d', x[2]) else 1 for x in 量們 if not x[2].startswith(('for a', 'in a'))))
    if n吃 != 數總:
        缺.append('帳本:數字沒讀成量')
    if 時未定:
        時們 = {k for x in 量們 for k, v in x[1] if k in z._時}
        if len(時們) == 1:
            目標 = _U(時們.pop())
        else:
            缺.append('所求:how long 單位不定')
            目標 = None
    守 = ['守門:' + x for x in 守門們(陳, 條, 主, 餘, 量們, 目標)]
    有星期 = bool(re.search('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\\b|\\bweekdays?\\b|\\bweekends?\\b|\\bschool (?:week|day)s?\\b', s))
    單們 = {k for x in 量們 for k, v in x[1] if v > 0 and (not k.startswith('qq'))} | ({k for k, v in 目標 if v > 0} if 目標 else set())
    率們 = {x[1] for x in 量們 if any((v < 0 for _, v in x[1])) and (not any((k.startswith('qq') for k, _ in x[1])))}
    佔名 = sorted({k for x in 量們 for k, _ in x[1] if k.startswith('qq')})

    def 換佔(量們0, 指):
        出 = []
        for x in 量們0:
            u = x[1]
            for 名 in 佔名:
                if any((k == 名 for k, _ in u)):
                    d = dict(u)
                    e = d.pop(名)
                    u = _乘(frozenset(((k, v) for k, v in d.items())), 指[名], e)
            出.append([x[0], u, x[2]] + list(x[3:]))
        return 出
    候 = {}
    for 名 in 佔名:
        c = [frozenset()]
        if 名 != 'qqx':
            c += [_U(k) for k in sorted(單們)] + sorted(率們, key=str)
        候[名] = c[:9]
    組們 = list(itertools.product(*[候[n] for n in 佔名])) if 佔名 else [()]
    if len(組們) > 40:
        組們 = 組們[:40]

    def 試(變, 補換=False, 准加=False, 准減=False, 加常=None, 丟=None):
        最好 = ('無', None)
        if 丟 is not None:
            變 = [x for i, x in enumerate(變) if i != 丟]
        for 組 in 組們:
            指 = dict(zip(佔名, 組))
            qs = 換佔(變, 指)
            if 加常 is not None:
                qs = qs + [[Fraction(加常), frozenset(), f'常{加常}', frozenset({'#常'}), 99]]
            選 = _換表(qs, 目標, 補換, 有星期)
            if len(qs) + len(選) > 10:
                選 = 選[:max(0, 10 - len(qs))]
            try:
                出 = _DP(qs, 選, 准加, 准減)
            except 卡:
                continue
            r = _命中(出, 目標, 金)
            if r[0] == '中':
                return r
            if r[0] == '多' or (r[0] == '錯' and 最好[0] == '無'):
                最好 = r
        return 最好
    t0 = time.time()
    r = 試(量們)
    if r[0] == '中':
        return (缺 + 守, r[1])
    if r[0] == '多' and r[1][0] <= 3:
        return (缺 + ['對位:多路徑(含標答)'] + 守, f'（{r[1][0]} 值之一）{r[1][1]}')
    基結 = r

    def 變體(名, 量0):
        if 名 == '丟':
            for i in range(len(量0)):
                yield ([x for j, x in enumerate(量0) if j != i], f'丟 {量0[i][2]}')
        elif 名 == '重':
            for i in range(len(量0)):
                y = list(量0[i])
                y[2] = y[2] + "'"
                y[3] = frozenset(y[3]) | {'#重'}
                yield (量0 + [y], f'重用 {量0[i][2]}')
        elif 名 == '率':
            for i, x in enumerate(量0):
                if any((v < 0 for _, v in x[1])) or len(x[1]) != 1:
                    continue
                for d in sorted(單們 | {'day', 'week', 'hour'}):
                    if (d, 1) in x[1] or d.startswith('qq'):
                        continue
                    變 = [list(y) for y in 量0]
                    變[i][1] = _乘(x[1], _U(分母=(d,)))
                    yield (變, f'{x[2]}→/{d}')
        elif 名 == '常':
            for c in (2, 12, 7, 60, 100, 4, 24, 52, 10, 3, 1):
                yield (量0 + [[Fraction(c), frozenset(), f'常{c}', frozenset({'#常'}), 99]], f'常 {c}')
        else:
            yield (量0, '')
    旗 = {'換': dict(補換=True), '加減': dict(准加=True, 准減=True)}
    標名 = {'換': '缺單位換算', '加減': '需加減', '丟': '多餘量', '重': '量重用(指涉)', '率': '率漏分母', '常': '隱含常數'}
    放寬組 = [('換',), ('率',), ('加減',), ('丟',), ('重',), ('常',), ('加減', '丟'), ('加減', '重'), ('加減', '換'), ('加減', '常'), ('丟', '換'), ('率', '換'), ('加減', '率'), ('丟', '重'), ('加減', '丟', '重'), ('加減', '丟', '換'), ('加減', '重', '換')]
    for 組 in 放寬組:
        if time.time() - t0 > 30:
            缺.append('對位:超時')
            break
        f = {}
        for k in 組:
            f.update(旗.get(k, {}))
        量s = [(量們, '')]
        for k in 組:
            if k in 旗:
                continue
            量s = [(v2, (d0 + '；' + d2).strip('；')) for v0, d0 in 量s for v2, d2 in 變體(k, v0)]
            if len(量s) > 120:
                量s = 量s[:120]
        中了 = None
        for v0, d0 in 量s:
            r = 試(v0, **f)
            if r[0] == '多' and r[1][0] <= 3:
                r = ('中', f'（{r[1][0]} 值之一）{r[1][1]}')
            if r[0] == '中':
                中了 = f'{d0}：{r[1]}'
                break
            if time.time() - t0 > 30:
                break
        if 中了:
            缺.append('對位:' + '+'.join((標名[k] for k in 組)))
            return (缺 + 守, 中了)
    缺.append({'多': '對位:多路徑', '錯': '對位:錯值', '無': '對位:無路徑'}[基結[0]])
    raise 卡(缺)

def _帳本無守(段們):
    量們 = []
    for 句號, 句 in enumerate(段們):
        前物 = []
        句首每 = None
        for 子 in re.split('\\s*[,;:]\\s*|\\s+(?=\\band (?:if |then |each |every ))|\\s+(?=\\band (?!the |a |an |his |her |their |its )[a-z]+ \\$?\\d)', 句.rstrip('.!?')):
            子 = re.sub('(?i)^(?:and |then |if |so |but )+', '', 子.strip())
            m = re.match("(?i)^(?:each|every) ([a-z][a-z'-]*(?: [a-z][a-z'-]*){0,2}?)\\b(?= (?:of|is|are|was|were|has|had|have|costs?|weighs?|holds?|contains?|gives?|takes?|makes?|brews?|needs?|uses?|sells?|will|can|would|requires?|produces?|lays?|yields?|earns?|pays?|charges?|grows?|eats?)\\b)", 子)
            if m:
                頭, _ = z._片語(m.group(1).split(), 0)
                句首每 = 頭
            elif 句首每 and re.match('(?i)^(?:if )?(?:each|every)\\b', 子):
                句首每 = None
            for q in z._讀子句(子, 前物, 句首每 if m or 句首每 else None):
                q.append(句號)
                量們.append(q)
            if not m:
                句首每 = None
    return 量們

def _同句率(量們):
    for a in 量們:
        if len(a[1]) == 1 and next(iter(a[1]))[1] == 1:
            u = next(iter(a[1]))[0]
            for b in 量們:
                if b is not a and b[4] == a[4] and (dict(b[1]).get(u) == 1) and any((k in z._時 and v < 0 for k, v in b[1])) and (not a[2].startswith(('for a', 'in a'))):
                    return True
    return False

def 守門們(陳, 條, 主, 餘, 量們, 目標):
    出 = []
    人們 = set(re.findall('\\b([A-Z][a-z]+)\\b', ' '.join(陳))) - z._非人大寫
    問人 = set(re.findall('(?<!^)\\b([A-Z][a-z]+)\\b', 主.strip())) - {'How', 'What', 'If', 'I'} - z._非人大寫
    if 問人 and len(人們 - {'Each', 'Every', 'If', 'The', 'There', 'A', 'An', 'He', 'She', 'They', 'In', 'On', 'At', 'For', 'It'} - 問人) > 0:
        出.append('人名(問一人題有別人)')
    物們 = {k for x in 量們 for k, v in x[1] if v > 0 and k not in z._時 and (k not in ('dollar', 'cent')) and (not k.startswith('qq'))}
    問字 = {_單(w) for w in re.findall('[a-z]+', 主.lower())} - ({k for k, _ in 目標} if 目標 else set())
    if len(物們) >= 2 and 問字 & 物們:
        出.append('所求只點部分物')
    if re.search('(?i)\\b(?:today|yesterday|tomorrow|tonight|this morning|on (?:mon|tues|wednes|thurs|fri|satur|sun)day)\\b', 主):
        出.append('所求限定時段')
    if re.search('(?i)\\beach\\b', 餘):
        出.append('所求還有each')
    if re.search('(?i)\\bhow many [a-z ]*\\band\\b', 主):
        出.append('所求兩種物')
    for x in 量們:
        if x[2].endswith('[移]'):
            出.append('有移除量')
            break
    return 出

def main():
    import 取題
    入 = _參('--入', '__internal__/A1九二_分群_逐題.jsonl')
    標源 = _參('--標', '__internal__/A1八二_群表.jsonl')
    出 = _參('--出', '__internal__/A1九三_缺口鏈')
    只 = _參('--只')
    標 = {}
    for l in open(標源, encoding='utf-8'):
        d = json.loads(l)
        標[d['題號']] = d.get('標')
    題 = []
    for l in open(入, encoding='utf-8'):
        d = json.loads(l)
        號 = d['題號']
        if 號 == 'train-373' or not 號.startswith('train-') or 取題.是保留(號):
            continue
        if 只 and 號 not in 只.split(','):
            continue
        題.append(d)
    print(f'題 {len(題)}', flush=True)
    組 = Counter()
    組中 = Counter()
    例 = {}
    層數 = Counter()
    with open(出 + '_逐題.jsonl', 'w', encoding='utf-8') as f:
        for i, d in enumerate(題):
            q = d['題']
            try:
                金 = Fraction(str(標[d['題號']]).replace(',', ''))
            except Exception:
                continue
            t = time.time()
            try:
                缺, 式 = 鏈(q, 金)
                中 = True
            except 卡 as e:
                缺 = e.args[0] if isinstance(e.args[0], list) else [str(e.args[0])]
                式 = None
                中 = False
            except Exception as e:
                缺, 式, 中 = ([f'例外:{type(e).__name__}'], None, False)
            鍵 = tuple(缺[:3]) + (('…',) if len(缺) > 3 else ())
            組[鍵] += 1
            if 中:
                組中[鍵] += 1
            例.setdefault(鍵, d['題號'])
            層數[len(缺)] += 1
            f.write(json.dumps({'題號': d['題號'], '缺口': 缺, '中': 中, '式': 式, '秒': round(time.time() - t, 1), '題': q, '標': str(金)}, ensure_ascii=False) + '\n')
            f.flush()
            if 只:
                print(d['題號'], 缺, 中, 式)
            if i % 50 == 0:
                print(i, flush=True)
    行 = ['| 名次 | 缺口組合（前 3 層） | 題數 | 補完可達標答 | 例 |', '|---|---|---|---|---|']
    for n, (k, c) in enumerate(組.most_common(40), 1):
        行.append(f"| {n} | {' → '.join(k)} | {c} | {組中[k]} | {例[k]} |")
    行.append('')
    行.append('可達（補完整條鏈 DP 就答出標答）組合排行：')
    for k, c in 組中.most_common(20):
        行.append(f"- {' → '.join(k)}：{c}（全組 {組[k]}）｜例 {例[k]}")
    行.append('')
    行.append(f'缺口層數分布：{dict(sorted(層數.items()))}；可達 {sum(組中.values())}／{sum(組.values())}')
    Path(出 + '_表.md').write_text('\n'.join(行), encoding='utf-8')
    print('\n'.join(行))
if __name__ == '__main__':
    main()
