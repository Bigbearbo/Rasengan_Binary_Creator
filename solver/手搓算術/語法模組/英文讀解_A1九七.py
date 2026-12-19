# -*- coding: utf-8 -*-
import os
import re
import sys
_名們 = ('罐', '全類', '分項', '單項', '總稱', '期次', '率提出', '反向率', '件數帳', '補述', '省略比', '帳主')

def 開(名=None):
    if os.environ.get('A1九七', '1') == '0' or '--不要A1九七' in sys.argv:
        return False
    if 名 is None:
        return True
    return os.environ.get('A1九七_' + 名, '1') != '0' and '--不要A1九七_' + 名 not in sys.argv
_罐 = {'can'}

def 罐頭(字們, i):
    if not 開('罐'):
        return None
    if i + 1 < len(字們) and 字們[i].lower() in _罐 and (字們[i + 1].lower() == 'of'):
        return (字們[i].lower(), i + 1)
    return None

def 罐問字(主l):
    if not 開('罐'):
        return set()
    return {w for w in _罐 if re.search('\\b(?:the|these|those|all the|his|her|their) ' + w + 's\\b', 主l)}
_項 = '(\\d+) ([a-z][a-z-]*)'

def 單項改寫(q):
    if not 開('單項'):
        return None
    句們 = 題文正規.切句(q.strip(), '舊')
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    m = re.search('(?i)\\bhow many ([a-z][a-z-]*)', 問)
    if not m:
        return None
    問物 = m.group(1).lower().rstrip('s')
    改 = 0
    新們 = []
    for 句 in 句們[:-1]:
        mm = re.search('(?i)' + _項 + '((?:, ' + _項 + ')*,? and ' + _項 + ')', 句)
        if mm:
            項們 = re.findall('(?i)' + _項, mm.group(0))
            中 = [(n, x) for n, x in 項們 if x.split()[-1].lower().rstrip('s') == 問物]
            if len(項們) >= 2 and len(中) == 1:
                句 = 句[:mm.start()] + f'{中[0][0]} {中[0][1]}' + 句[mm.end():]
                改 += 1
                留項 = 項們
        新們.append(句)
    if 改 != 1 or len(re.findall('(?i)\\b(?:' + '|'.join((re.escape(x.rstrip('s')) for _n, x in 留項)) + ')s?\\b', 問)) != 1:
        return None
    新 = ' '.join(新們 + [問])
    新 = re.sub('(?i)\\b(\\d+ [a-z-]+) in an? (day|week|month|year|hour)\\b', '\\1 a \\2', 新)
    return 期次(新)

def 解單項(q, DP):
    新 = 單項改寫(q)
    if not 新:
        return None
    r = DP(新)
    return (r[0], f'單項改寫：{新}｜{r[2]}') if r[0] is not None else None

def 全類(問, 身):
    if not 開('全類'):
        return False
    import 英文讀解_A1九六 as _96
    return _96.全部合計(問, 身)
from fractions import Fraction
import 規則語言 as _R
import 題文正規
_K字 = _R.編譯('運算·倍·字', 位置='倍數.A1九七.四字')
_倍值 = _R.值('運算·倍·字', '倍')
_問擋 = re.compile('(?i)\\b(?:each|per|average|mean|than|left|remain(?:s|ing)?|more|fewer|less|rate|ratio|percent|first|last|most|least|only|never|except|second|third)\\b|%')
_時段 = '(?:on (?:mon|tues|wednes|thurs|fri|satur|sun)day|in the (?:morning|afternoon|evening)|at night|yesterday|today|last (?:week|month|year|night)|this (?:week|month|year))'

def _A81():
    import 英文讀解_A1八一 as z81
    return z81

def 期次(新):
    if not 開('期次') or not 新:
        return 新
    次們 = list(re.finditer('(?i)\\b(if (?:he|she|they|[A-Z][a-z]+) [a-z]+) (\\d+) times (?:a|per|each|every) week\\b', 新))
    if len(次們) != 1 or len(re.findall('(?i)\\btimes (?:a|per|each|every) (?:week|month|year)\\b', 新)) != 1:
        return 新
    if not re.search('(?i)\\b\\d+ [a-z-]+ (?:a|per|each|every) day\\b', 新):
        return 新
    if re.search('(?i)\\b(?:for|in|over|during|within)(?: the (?:next|following))? \\d+ (?:day|week|month|year)s?\\b', 新):
        return 新
    句們 = 題文正規.切句(新.strip(), '舊')
    問 = 句們[-1]
    mh = re.search('(?i)\\bhow (?:many|much)\\b', 問)
    if not mh or _問擋.search(問[mh.start():]) or _A81()._子集.search(問[mh.start():]):
        return 新
    m = 次們[0]
    return 新[:m.start()] + f'{m.group(1)} for {m.group(2)} days' + 新[m.end():]

def 總稱改寫(q):
    if not 開('總稱'):
        return None
    z81 = _A81()
    s = z81._正規(q)
    句們 = z81._句(s)
    if len(句們) < 2 or not 句們[-1].endswith('?'):
        return None
    問 = 句們[-1]
    mh = re.search('(?i)\\bhow (?:many|much)\\b', 問)
    if not mh:
        return None
    問尾 = 問[mh.start():]
    if _問擋.search(問尾) or z81._子集.search(問尾):
        return None
    mq = re.match('(?i)how (?:many|much) (?:total |different )?([a-z]+)\\b', 問尾)
    if not mq:
        return None
    Y字 = mq.group(1).lower()
    Y = z81._單(Y字)
    if Y in z81._不名 or Y in ('money', 'time', 'one'):
        return None
    候 = []
    for i, t in enumerate(句們[:-1]):
        m = z81._清單句.match(t.rstrip('.!'))
        if m:
            項 = z81._項們(m.group('清單'))
            if 項 and len(項) >= 2:
                候.append((i, m, 項))
    if len(候) != 1:
        return None
    i, m, 項 = 候[0]
    名們 = {x for _n, x in 項}
    if Y in 名們 or len(名們) != len(項):
        return None
    清字 = {w.lower()[:4] for w in re.findall('\\b[a-z]{4,}\\b', 句們[i][:m.start('清單')])} - {w[:4] for w in z81._虛字}
    問字 = {w.lower()[:4] for w in re.findall('\\b[a-z]{4,}\\b', 問尾)} - {w[:4] for w in z81._虛字}
    if not 清字 & 問字:
        return None
    合 = sum((Fraction(n) for n, _x in 項))
    if 合.denominator != 1:
        return None
    句 = 句們[i]
    句們[i] = 句[:m.start('清單')] + f'{int(合)} {Y字}' + 句[m.end('清單'):]
    新 = ' '.join(句們)
    新 = re.sub('(?i)\\b(\\d+ [a-z-]+) in an? (day|week|month|year|hour)\\b', '\\1 a \\2', 新)
    return 期次(新)

def _DP讀(t):
    import 英文讀解_A1八七 as z87
    import 英文讀解_A1八八 as z88
    import 英文讀解_A1八九 as z89
    import 英文讀解_A1九十 as z90
    import 英文讀解_A1九一 as z91
    import 英文讀解_A1九三 as z93
    import 英文讀解_A1九四 as z94
    for z in (z87, z88, z89, z90, z91, z93, z94):
        try:
            r = z.解(t)
        except Exception:
            r = None
        if r and r.get('status') == 'ok' and (not r.get('推測')):
            return r
    return None

def _子讀(t):
    if 開('無數守門'):
        for 句 in 題文正規.切句(t.strip(), '舊')[:-1]:
            if not re.search('\\d', 句) and re.search('(?i)(?<!twice )(?<!thrice )(?<!double )(?<!triple )(?<!half )(?<!times )\\b(?:as many|as much)\\b|\\bsame (?:number|amount)\\b', 句):
                return None
    return _DP讀(t) or 件數帳(t)
_減動 = re.compile('(?i)\\b(?:gave|gives?|give|lost|loses?|lose|ate|eats?|eaten|sold|sells?|spent|spends?|used|uses?|broke|breaks?|threw|throws?|left|remain\\w*|returned|donated|shared|dropped|missing|away|lent|paid|pays?)\\b')
_帳擋 = re.compile('(?i)%|\\$|/|\\b(?:each|every|per|half|third|quarter|percent|average|rest|dozen|instead|if|would|could|should)\\b')
_人 = '(?:(?:[Hh]is|[Hh]er|[Tt]heir) (?:friend|cousin|brother|sister|mother|father|mom|dad|son|daughter|aunt|uncle|grandma|grandpa|neighbor|classmate|teacher|wife|husband)(?: [A-Z][a-z]+)?|[A-Z][a-z]+|[Hh]e|[Ss]he)'
_非人 = {'there', 'it', 'this', 'that', 'the', 'a', 'an', 'on', 'in', 'at', 'with', 'then', 'and', 'also', 'how', 'if', 'each', 'every', 'after', 'before', 'when', 'while', 'during', 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday'}
_副詞 = {'later', 'finally', 'next', 'afterward', 'afterwards', 'meanwhile', 'first', 'second', 'third', 'now', 'today', 'tomorrow', 'yesterday', 'earlier', 'soon', 'eventually', 'lastly', 'initially', 'once', 'since', 'so', 'but', 'however', 'also'}

def _人名(p):
    m = re.search('([A-Z][a-z]+)$', p)
    if m and ' ' in p:
        return m.group(1).lower()
    return p.lower()

def 件數帳(t):
    if not 開('件數帳'):
        return None
    import 英文讀解_A1八十 as z80
    s = z80._正規(t)
    句們 = z80._句(s)
    if len(句們) < 2:
        return None
    if 開('若關係'):
        mi = re.match('(?i)^if ((?:[A-Z][a-z]+|he|she|his [a-z]+(?: [A-Z][a-z]+)?|her [a-z]+(?: [A-Z][a-z]+)?) [^,?]*\\bthan\\b[^,?]*),\\s*(how many\\b[^?]*\\?)$', 句們[-1].strip())
        if mi and (not re.search('(?i)\\b(?:would|could|should|had|were)\\b', mi.group(1))):
            句們 = 句們[:-1] + [mi.group(1)[0].upper() + mi.group(1)[1:] + '.', mi.group(2)[0].upper() + mi.group(2)[1:]]
            s = ' '.join(句們)
    問 = 句們[-1].strip()
    if not 問.endswith('?') or _帳擋.search(s):
        return None
    問剩 = bool(re.search('(?i)\\b(?:left|remain(?:s|ing)?)\\b', 問)) or (bool(re.search('(?i)\\bare there\\b', 問)) and bool(re.search('(?i)\\b(?:remaining|left)\\b', ' '.join(句們[:-1]))))
    if _減動.search(問) and (not 問剩):
        return None
    mq = re.match('(?i)^how many ((?:[a-z]+ ){0,2}?[a-z]+) (are|is|did|does|do|will|would|can|could|were|was|has|have|had)\\b(.*)\\?$', 問)
    if not mq:
        return None
    X片 = mq.group(1).lower().split()
    X = z80._單(X片[-1])
    if X in ('more', 'fewer', 'less', 'time', 'day', 'week', 'hour', 'minute', 'dollar'):
        return None
    Xa = '(?:' + '|'.join((re.escape(w) for w in sorted({X, z80._複(X), X + 's'}, key=len, reverse=True))) + ')'
    修 = '(?:' + re.escape(' '.join(X片[:-1])) + ' )?' if len(X片) > 1 else ''
    Xp = 修 + Xa
    if 開('若關係'):
        Xp = Xp + '(?: of [a-z]+)?'
    事, 邊, 主序 = ([], [], [])
    前主 = None
    for 句 in 句們[:-1]:
        句 = 句.strip().rstrip('.!')
        for c in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+(?=(?:\\d|on |in |at |then |he |she |his |her |[A-Z]))', 句):
            c = re.sub('(?i)^(?:then|and|with|also|so) ', '', c.strip())
            if not c:
                continue
            數 = z80._數們(c)
            if not 數 and (not re.search('(?i)\\b' + _K字 + ' as many\\b', c)) and (not (開('省略比') and re.search('(?i)\\b' + _K字 + ' as (?:many|much)\\b', c))):
                if re.search('(?i)\\b(?:more|fewer|less|than|times)\\b', c):
                    return None
                if _減動.search(re.sub('(?i)\\b(?:remain\\w*|left)\\b', '', c)):
                    return None
                if 開('無數守門') and (re.search('(?i)\\b(?:as many|as much|same number|same amount|the same)\\b', c) or (re.search('(?i)\\b(?:a|an|another|some|several|few|more|many|much)\\s+(?:[a-z]+\\s+)?' + Xa + '(?=$|[^\\w ]| (?:of|for|to|from|at|on|in|with|and|too|as well)\\b)', c) and (not re.search('(?i)\\b(?:remaining|left|rest)\\b', c)))):
                    return None
                mm = re.match('^(' + _人 + ')\\b', c)
                if mm and mm.group(1).lower() not in _非人 and (mm.group(1).lower() not in ('he', 'she')) and (not (開('帳主') and mm.group(1).lower() in _副詞)):
                    前主 = _人名(mm.group(1))
                continue
            tq = re.search('(?i)' + _時段, c)
            tq = tq.group(0).lower() if tq else ''
            c2 = re.sub('(?i),?\\s*' + _時段 + ',?', ' ', c).strip()
            c2 = re.sub('\\s+', ' ', c2)
            mm = re.match('^(' + _人 + ')\\b', c2)
            轉入 = False
            關子 = 開('帳主') and 前主 and re.search('(?i)\\b\\d+ (?:more |additional |extra )?' + Xp + ' (?:that |which )?(?:he|she) (?:also )?[a-z]+s?\\b', c2)
            if 關子 and mm and (mm.group(1).lower() not in _非人) and (mm.group(1).lower() not in ('he', 'she')) and (_人名(mm.group(1)) != 前主):
                主, 轉入 = (前主, True)
            elif mm and mm.group(1).lower() not in _非人:
                p = mm.group(1)
                主 = 前主 if p.lower() in ('he', 'she') else _人名(p)
            elif re.match('^\\d', c2):
                主 = 前主
            elif 開('帳主') and 前主 and re.search('(?i)\\b\\d+ (?:more |additional |extra )?' + Xp + ' (?:that |which )?(?:he|she) (?:also )?[a-z]+s?\\b', c2):
                主 = 前主
                轉入 = True
            else:
                return None
            if not 主:
                return None

            def _T(tt):
                tt = tt.strip()
                m2 = re.match('^(' + _人 + ')(?: [a-z]+)?$', tt)
                if not m2 or m2.group(1).lower() in _非人:
                    return None
                if m2.group(1).lower() in ('he', 'she', 'him', 'her'):
                    for p in reversed(主序):
                        if p != 主:
                            return p
                    return None
                return _人名(m2.group(1))
            K = '(?P<k>' + _K字 + '|(?P<kn>\\d+) times)'
            m = re.search('(?i)\\b(?P<n>\\d+) (?:' + Xp + ' )?(?P<d>more|fewer|less) (?:' + Xp + ' )?than ' + K + ' as many (?:' + Xp + ' )?as (?P<t>.+)$', c2)
            用 = 0
            if m:
                k = _倍值.get(m.group('k').lower()) or Fraction(m.group('kn'))
                T = _T(m.group('t'))
                n = Fraction(m.group('n')) * (1 if m.group('d').lower() == 'more' else -1)
                邊.append((主, T, Fraction(k), n))
                用 = 1 + (1 if m.group('kn') else 0)
            else:
                m = re.search('(?i)\\b' + K + ' as many (?:' + Xp + ' )?as (?P<t>.+)$', c2)
                m省 = 開('省略比') and re.search('(?i)\\b' + K + ' as (?:many|much)(?: ' + Xp + ')?(?: as)?$', c2)
                if m省 and (not m):
                    k = _倍值.get(m省.group('k').lower()) or Fraction(m省.group('kn'))
                    tq們 = [x.lower() for x in re.findall('(?i)' + _時段, c)]
                    if re.search('(?i)\\bas$', c2):
                        if len(tq們) != 2:
                            return None
                        基 = [e for e in 事 if e[1] == tq們[1] and (e[0] == 主 or len({x[0] for x in 事}) == 1)]
                    else:
                        基 = 事[-1:] if len({x[0] for x in 事}) == 1 else []
                    if len(基) != 1 or 基[0][3] or 基[0][2] <= 0:
                        return None
                    事.append((主, tq, 基[0][2] * Fraction(k), False))
                    用 = 1 if m省.group('kn') else 0
                elif m:
                    k = _倍值.get(m.group('k').lower()) or Fraction(m.group('kn'))
                    邊.append((主, _T(m.group('t')), Fraction(k), Fraction(0)))
                    用 = 1 if m.group('kn') else 0
                else:
                    m = re.search('(?i)\\b(?P<n>\\d+) (?:' + Xp + ' )?(?P<d>more|fewer|less) (?:' + Xp + ' )?than (?P<t>.+)$', c2)
                    if m and re.search('(?i)\\b' + Xa + '\\b', c2):
                        n = Fraction(m.group('n')) * (1 if m.group('d').lower() == 'more' else -1)
                        邊.append((主, _T(m.group('t')), Fraction(1), n))
                        用 = 1
                    else:
                        if re.search('(?i)\\bthan\\b|\\btimes\\b', c2):
                            return None
                        m = re.search('(?i)\\b(?P<n>\\d+) (?P<加>(?:more|additional|extra|another) )?' + Xp + '\\b', c2)
                        if not m:
                            return None
                        if re.search('(?i)\\b(?:fewer|less)\\b', c2):
                            return None
                        if m.group('加') and (not any((e[0] == 主 for e in 事))):
                            return None
                        減 = bool(_減動.search(c2[:m.start()])) and (not 轉入)
                        if 減 and (m.group('加') or not 問剩 or (not any((e[0] == 主 for e in 事)))):
                            return None
                        事.append((主, tq, Fraction(m.group('n')) * (-1 if 減 else 1), bool(m.group('加')) or 減))
                        用 = 1
            if 邊 and 邊[-1][1] is None:
                return None
            if 用 != len(數):
                return None
            if 主 not in 主序:
                主序.append(主)
            前主 = 主
    if not 事:
        return None
    值 = {}
    for p, _tq, n, _加 in 事:
        值[p] = 值.get(p, 0) + n
    for _ in range(len(邊) + 2):
        for a, b, k, n in 邊:
            if b in 值 and a not in 值:
                值[a] = 值[b] * k + n
            elif a in 值 and b not in 值 and (a not in {e[0] for e in 事}):
                值[b] = (值[a] - n) / k
    for a, b, k, n in 邊:
        if a not in 值 or b not in 值 or 值[a] != 值[b] * k + n:
            return None
        if a in {e[0] for e in 事}:
            return None
    if any((v <= 0 or v.denominator != 1 for v in 值.values())):
        return None
    尾 = mq.group(3)
    qtq = re.search('(?i)' + _時段, 問)
    合 = re.search('(?i)\\b(?:total|altogether|in all|together|combined|they|them|both|all)\\b', 問)
    名們 = [w.lower() for w in re.findall('\\b([A-Z][a-z]+)\\b', 問[1:]) if w.lower() not in _非人]
    有減 = any((e[2] < 0 for e in 事))
    if 問剩 != 有減:
        return None
    if 問剩:
        if qtq or 邊 or len(值) != 1:
            return None
        v = next(iter(值.values()))
        說 = '剩'
    elif qtq:
        if 邊 or any((e[3] for e in 事)) or len(值) != 1 or 合:
            return None
        取 = [e[2] for e in 事 if e[1] == qtq.group(0).lower()]
        if not 取:
            return None
        v = sum(取)
        說 = f'時段子集 {qtq.group(0)}'
    elif 合:
        if 名們:
            if not set(名們) <= set(值):
                return None
            v = sum((值[p] for p in set(名們)))
        else:
            v = sum(值.values())
        說 = '合計'
    else:
        if 名們:
            if len(set(名們)) != 1 or 名們[0] not in 值:
                return None
            v = 值[名們[0]]
        elif len(值) == 1 and re.search('(?i)\\b(?:he|she)\\b', 尾):
            v = next(iter(值.values()))
        else:
            return None
        說 = '單人'
    if v <= 0 or v.denominator != 1:
        return None
    帳 = '；'.join((f'{p}={int(x)}' for p, x in 值.items()))
    return {'status': 'ok', '路由': '英文讀解', 'value': int(v), '推測': False, '過程': [f'（A1九七 件數帳：{帳}；{說} {X} {int(v)}）', f'答：{int(v)}']}

def 率提出(q):
    if not 開('率提出'):
        return None
    import 英文讀解_A1八十 as z80
    x = z80.算(q, _子讀)
    return x

def 反向率(q):
    if not 開('反向率'):
        return None
    import 英文讀解_A1八二 as z82
    q = re.sub('(?i)\\b(?:will|would|can|could|may) (produces?|makes?|yields?|fills?|weighs?|equals?)\\b', '\\1', q)
    return z82.算(q, _子讀)

def 補述(q):
    if not 開('補述'):
        return None
    import 英文讀解_A1八十 as z80
    主 = sys.modules.get('英文讀解')
    if 主 is None or not hasattr(主, '解'):
        return None
    x = z80.補述(q, 主.解)
    if not x:
        return None
    r, 新 = x
    return (Fraction(str(r['value'])), f"補述改寫：{新}｜{'；'.join((str(y) for y in r.get('過程', [])[1:3]))}")

def 算(q):
    if not 開():
        return None
    for 名, 改 in (('單項', 單項改寫), ('總稱', 總稱改寫)):
        try:
            新 = 改(q)
        except Exception:
            新 = None
        if 新:
            r = _DP讀(新)
            if r:
                return (Fraction(str(r['value'])), (r.get('過程') or [''])[0], 名, 新)
    for 名, f in (('率提出', 率提出), ('反向率', 反向率), ('補述', 補述)):
        try:
            x = f(q)
        except Exception:
            x = None
        if x:
            return (Fraction(x[0]), x[1], 名, q)
    return None
