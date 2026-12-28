# -*- coding: utf-8 -*-
import json
import os
import re
import sys
from fractions import Fraction
import 數詞 as _數詞表
HERE = os.path.dirname(os.path.abspath(__file__))
表檔 = os.path.join(HERE, '英文階梯', '說法表.jsonl')
_NUMW = {**_數詞表.一到(12), 'fifteen': 15, 'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50, 'hundred': 100}
_NUM = '(?:\\d+(?:,\\d{3})*(?:\\.\\d+)?|' + '|'.join(_NUMW) + ')'
_倍 = {'half': Fraction(1, 2), 'twice': Fraction(2), 'double': Fraction(2), 'triple': Fraction(3), 'a third': Fraction(1, 3), 'one third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'three times': Fraction(3), 'four times': Fraction(4), 'two times': Fraction(2), 'five times': Fraction(5)}
_KRX = '(?:' + '|'.join(sorted(_倍, key=len, reverse=True)) + '|\\d+ times)'
_槽 = {'S': '(?P<S>[A-Z][a-z]+)', 'T': '(?P<T>[A-Z][a-z]+)', 'N': f'(?P<N>{_NUM})', 'X': '(?P<X>[a-z]+(?: [a-z]+)?)', 'K': f'(?P<K>{_KRX})', 'V': '(?P<V>has|have|had)'}

def _值(s):
    s = s.lower().replace(',', '')
    return Fraction(_NUMW[s]) if s in _NUMW else Fraction(s)

def _k(s):
    s = s.lower()
    if s in _倍:
        return _倍[s]
    m = re.fullmatch('(\\d+) times', s)
    return Fraction(int(m.group(1))) if m else None

def _開(x):
    return '--不要A1三十三樣板' not in sys.argv and f'--不要A1三十三{x}' not in sys.argv

def _ok(v, 過程):
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': list(過程) + [f'答：{v}']}
_深 = [0]

def _問(q):
    import 英文讀解 as ER
    _深[0] += 1
    try:
        r = ER.解(q)
    finally:
        _深[0] -= 1
    return r

def _句們(q):
    return [s for s in 題文正規.切句(q.strip(), '舊') if s]

def 載表():
    import 引擎規則資料 as 版
    if 版.現用() is not None:
        return 版.快取('A1.載表', lambda: [d for d in 版.逐列(版.說法) if d.get('線') == 'A1'])
    if not hasattr(載表, '快'):
        out = []
        if os.path.exists(表檔):
            for l in open(表檔, encoding='utf-8'):
                if l.strip():
                    d = json.loads(l)
                    if d.get('線') == 'A1':
                        out.append(d)
        載表.快 = out
    return 載表.快

def _式(說法):
    rx = re.escape(說法)
    for k, v in _槽.items():
        rx = rx.replace(re.escape('{' + k + '}'), v)
    return rx

def _改寫(q):
    if not _開('說法改寫'):
        return (q, [])
    句 = _句們(q)
    改 = []
    for row in 載表():
        if row.get('類') != '改寫':
            continue
        rx = _式(row['說法'])
        for i, s in enumerate(句):
            m = re.fullmatch(rx, s, flags=0)
            if m:
                新 = row['改寫'].format(**m.groupdict())
                句[i] = 新
                改.append(f"說法表〔{row['族']}〕：{s} → {新}（動作 {row['動作']}）")
    return (' '.join(句) if 改 else q, 改)
_需句 = re.compile(f'^(?P<S>[A-Z][a-z]+) (?:needs|requires) (?P<N>{_NUM}) (?P<X>[a-z]+(?: [a-z]+)?)(?: (?:for|to) [^.]*)?\\.$')
_需問 = re.compile('^How many more (?P<X>[a-z]+(?: [a-z]+)?) does (?P<S>[A-Z][a-z]+) (?:still )?need(?: (?:for|to) [^?]*)?\\?$')
_式差問 = re.compile(f"^How many (?P<d>more|fewer|less) (?P<X>[a-z]+(?: [a-z]+)?) does (?P<S>[A-Z][a-z]+) have than (?P<K>{_KRX}) (?:the (?:number|amount) of (?P<X2>[a-z]+(?: [a-z]+)?) (?P<T>[A-Z][a-z]+) has|of (?P<T2>[A-Z][a-z]+)'s (?P<X3>[a-z]+(?: [a-z]+)?)|(?:what|as many as) (?P<T3>[A-Z][a-z]+) has)\\?$")
_詞數 = dict(_NUMW, **{'thirteen': 13, 'fourteen': 14, 'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'zero': 0})
_數RX = '(?:\\$?\\d+(?:,\\d{3})*(?:\\.\\d+)?|\\b(?:' + '|'.join(_詞數) + ')\\b)'
_前綴 = {'k': 1000, 'kilo': 1000}

def _單位(w):
    w = w.lower().strip().rstrip('.,')
    if w in ('$', 'dollar', 'dollars', 'money', 'usd'):
        return 'usd'
    if w in ('cent', 'cents', '¢'):
        return 'cent'
    if re.fullmatch('(?:kw/h|kwh|kw-h|kilowatt[- ]hours?|kilowatts? per hour)', w):
        return 'kwh'
    if re.fullmatch('watts?(?:[- ]hours?)?', w):
        return 'wh'
    路 = os.path.join(HERE, '單位')
    sys.path[:] = [路, *(p for p in sys.path if p != 路)]
    import 表 as _T
    return _T.singular(w)

def _數值(s):
    s = s.lower().replace('$', '').replace(',', '')
    return Fraction(_詞數[s]) if s in _詞數 else Fraction(s)

def _常識(鍵):
    try:
        from 常識 import 常識預設 as D
        return D.詞常識(鍵)
    except Exception:
        return None
_量說法 = [(f'(?P<N>{_數RX}) (?P<X>[a-z]+) with (?P<M>{_數RX}) (?P<Y>[a-z]+) each', '有N個X各M個Y'), (f'every time [^,.]+, (?:he|she|they|[A-Z][a-z]+) [a-z]+ (?P<N>{_數RX}) (?P<X>[a-z]+)(?: of [a-z]+)?', '每次'), (f'\\beach (?P<Y>[a-z]+) (?:can )?(?:has|have|holds?|contains?|fits?) (?P<N>{_數RX}) (?P<X>[a-z]+)', '每容器'), (f'(?:^|(?<=\\. ))(?:he|she|they|[A-Z][a-z]+) (?:buys|bought|has|had|owns|gets|got) (?P<N>{_數RX}) (?P<X>[a-z]+)(?: of [a-z]+(?: [a-z]+)?)?(?=[.,])', '個數'), (f'takes? (?:[a-z]+ )?(?P<N>{_數RX}) (?P<U>minutes?|hours?|days?|seconds?) to [a-z]+ (?:one|a|an|each) (?P<Y>[a-z]+)', '每Y費時'), (f'(?P<N>{_數RX}) (?P<X>watts?) (?:of (?:electricity|power) )?(?:per|an|a|each) (?P<U>hour)', '瓦時率'), (f'(?P<N>{_數RX}) ?(?P<X>cents?|dollars?)? (?:per|a|an|each|every) (?P<U>kw/h|kwh|kilowatt[- ]hour|[a-z]+)', '率'), (f'(?P<V>[a-z]+) (?P<N>{_數RX}) times (?:a|an|per|each|every) (?P<U>[a-z]+)', '次率'), (f'for (?:the |a total of )?(?P<N>{_數RX}) (?P<U>minutes?|hours?|days?|weeks?|months?|years?)\\b(?! (?:a|an|per|each|every) )', '時段'), (f'for (?P<A>a|an|one) (?P<U>minute|hour|day|week|month|year)\\b', '時段一')]

def _除人(c):
    d = c.copy()
    d['person'] = d.get('person', 0) - 1
    return d

def _讀量們(全):
    import collections
    s = 全
    out = []
    每人 = bool(re.search('\\b(?:they each|each person|each guest|per person|each of them)\\b', 全, flags=re.I))
    for rx, 類 in _量說法:
        while True:
            m = re.search(rx, s, flags=re.I)
            if not m:
                break
            g = m.groupdict()
            if 類 == '每次':
                X = _單位(g['X'])
                out.append({'名': f"{X}/time={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({X: 1, 'time': -1})]})
            elif 類 == '每容器':
                X, Y = (_單位(g['X']), _單位(g['Y']))
                out.append({'名': f"{X}/{Y}={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({X: 1, Y: -1})]})
            elif 類 == '個數':
                X = _單位(g['X'])
                out.append({'名': f"{X}={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({X: 1})]})
            elif 類 == '有N個X各M個Y':
                X, Y = (_單位(g['X']), _單位(g['Y']))
                out.append({'名': f"{X}={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({X: 1})]})
                out.append({'名': f"{Y}/{X}={g['M']}", '值': _數值(g['M']), 'alts': [collections.Counter({Y: 1, X: -1})]})
            elif 類 == '每Y費時':
                U, Y = (_單位(g['U']), _單位(g['Y']))
                out.append({'名': f"{U}/{Y}={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({U: 1, Y: -1})]})
            elif 類 == '瓦時率':
                out.append({'名': f"wh/hour={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({'wh': 1, 'hour': -1})]})
            elif 類 == '率':
                n = g['N']
                if g.get('X'):
                    X = _單位(g['X'])
                elif n.startswith('$'):
                    X = 'usd'
                else:
                    return None
                U = _單位(g['U'])
                if U in ('person', 'people'):
                    U = 'person'
                c = collections.Counter({X: 1, U: -1})
                out.append({'名': f'{X}/{U}={n}', '值': _數值(n), 'alts': [c]})
            elif 類 == '次率':
                事 = _常識('事件名:' + g['V'].lower()) or {'值': 'time'}
                U = _單位(g['U'])
                c = collections.Counter({事['值']: 1, U: -1})
                alts = [c] + ([_除人(c)] if 每人 else [])
                out.append({'名': f"{事['值']}/{U}={g['N']}", '值': _數值(g['N']), 'alts': alts})
            elif 類 == '時段':
                U = _單位(g['U'])
                out.append({'名': f"{U}={g['N']}", '值': _數值(g['N']), 'alts': [collections.Counter({U: 1})]})
            elif 類 == '時段一':
                U = _單位(g['U'])
                out.append({'名': f'{U}=1', '值': Fraction(1), 'alts': [collections.Counter({U: 1})], '可選': True})
            s = s[:m.start()] + ' ◇ ' + s[m.end():]
    return (out, s)

def _物率(s, 每人):
    import collections
    out = []
    while True:
        m = re.search(f'(?P<N>{_數RX}) (?P<X>[a-z]+) (?:per|a|an|each|every) (?P<U>[a-z]+)', s, flags=re.I)
        if not m:
            break
        X, U = (_單位(m.group('X')), _單位(m.group('U')))
        c = collections.Counter({X: 1, U: -1})
        out.append({'名': f"{X}/{U}={m.group('N')}", '值': _數值(m.group('N')), 'alts': [c] + ([_除人(c)] if 每人 and U != 'person' else [])})
        s = s[:m.start()] + ' ◇ ' + s[m.end():]
    return (out, s)
_人數式 = re.compile('\\b(?P<S>[A-Z][a-z]+) invites (?P<L>[^.]*?) (?:to|over to|for) ')

def _人數(全, s):
    import collections
    m = _人數式.search(s)
    if not m:
        return (None, s)
    if not re.search(f"\\b{m.group('S')} and (?:his|her|their) guests\\b", 全):
        return (None, s)
    n = 1
    名 = [m.group('S')]
    for 項 in re.split(',? and |, ', m.group('L')):
        項 = 項.strip()
        mm = re.fullmatch(f'(?:his |her )?(?P<N>{_數RX})? ?(?P<W>[a-z]+)', 項)
        if not mm:
            return (False, s)
        if mm.group('N'):
            n += _數值(mm.group('N'))
            名.append(項)
        else:
            row = _常識('人數:' + mm.group('W'))
            if not row:
                return (False, s)
            n += row['值']
            名.append(f"{項}（常識：{row['值']}）")
    q = {'名': f"person={n}（{'＋'.join(名)}）", '值': Fraction(n), 'alts': [collections.Counter({'person': 1})]}
    s = s[:m.start()] + ' ◇ ' + s[m.end():]
    s = re.sub(f"\\b{m.group('S')} and (?:his|her|their) guests\\b", '◇', s)
    return (q, s)
_所求RX = [('\\bhow many (?P<X>[a-z]+)', None), ("\\b(?:calculate|find|what is|what's) the total (?:amount of money|cost|earnings)\\b", 'usd'), ('\\bhow much money\\b', 'usd')]
_排除 = re.compile('\\b(?:more|less|fewer|left|remain\\w*|than|average|differen\\w*|percent|half|twice|each other|after|before|now|already|still|change)\\b|%', re.I)
_移動 = '(?:takes? away|took away|removes?|removed|takes? out|took out|sells?|sold|gives? away|gave away|eats?|ate)'
_花 = '(?:spent|spends|used|uses|gave away|gives away|lost|loses|donated|donates|ate|eats|sold|sells)'
族們 = ()
觸發詞 = {'年齡時間軸': {'age', 'ages', 'old'}, '清單單價合計': {'pay', 'spend', 'what is the total cost of'}, '容器移出帳': {'there '}}

def _問屬性沒出現64(q):
    import os
    if os.environ.get('A1六十四') == '0':
        return False
    句 = 題文正規.切句(q.strip(), '舊')
    if len(句) < 2:
        return False
    形 = {'lift': 'lift', 'carry': 'carr', 'jump': 'jump', 'run': 'r[au]n', 'swim': 'sw[iau]m', 'throw': 'thr[eo]w', 'kick': 'kick', 'climb': 'climb', 'weigh': 'weigh'}
    mv = re.search('(?i)\\b(?:can|could) (?:[A-Z][a-z]+|he|she|they|the [a-z]+) (lift|carry|jump|run|swim|throw|kick|climb)\\b|\\bdoes (?:[A-Z][a-z]+|he|she) (weigh)\\b', 句[-1])
    if not mv:
        return False
    v = (mv.group(1) or mv.group(2)).lower()
    return not re.search(f'(?i)\\b{形[v]}', ' '.join(句[:-1]))

def 試(q):
    if _深[0]:
        return None
    if _問屬性沒出現64(q):
        return None
    try:
        import 英文樣板_A1五十五 as _A55
        _b = _A55.兩本帳(q)
        if _b == '拒':
            return None
        if isinstance(_b, dict):
            return _出口67(q, 'A1六十五:兩本帳', _b)
        _g = _A55.所有權守門(q)
    except Exception:
        _g = None
    if _g == '拒':
        return None
    if isinstance(_g, dict):
        return _出口67(q, 'A1六十四:封閉集合', _g)
    try:
        q2, 改 = _改寫(q)
    except Exception:
        q2, 改 = (q, [])
    for 名, f in 族們:
        try:
            r = f(q) if 名 == '說法改寫' else f(q2)
        except Exception:
            r = None
        if r is not None:
            if 改 and 名 != '說法改寫':
                r = dict(r, 過程=改 + list(r['過程']))
            return _出口67(q, 名, r)
    try:
        import 英文樣板_A1三十四 as A34
        a = A34.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1三十四:' + a[0], a[1])
    try:
        import 英文樣板_A1三十五 as A35
        a = A35.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1三十五:' + a[0], a[1])
    try:
        import 英文樣板_A1三十六 as A36
        a = A36.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1三十六:' + a[0], a[1])
    try:
        import 英文樣板_A1三十七 as A37
        a = A37.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1三十七:' + a[0], a[1])
    try:
        import 英文樣板_A1三十八 as A38
        a = A38.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1三十八:' + a[0], a[1])
    try:
        import 英文樣板_A1三十九 as A39
        a = A39.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1三十九:' + a[0], a[1])
    try:
        import 英文樣板_A1四十 as A40
        a = A40.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十:' + a[0], a[1])
    try:
        import 英文樣板_A1四十一 as A41
        a = A41.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十一:' + a[0], a[1])
    try:
        import 英文樣板_A1四十二 as A42
        a = A42.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十二:' + a[0], a[1])
    try:
        import 英文樣板_A1四十三 as A43
        a = A43.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十三:' + a[0], a[1])
    try:
        import 英文樣板_A1四十四 as A44
        a = A44.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十四:' + a[0], a[1])
    try:
        import 英文樣板_A1四十五 as A45
        a = A45.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十五:' + a[0], a[1])
    try:
        import 英文樣板_A1四十六 as A46
        a = A46.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十六:' + a[0], a[1])
    try:
        import 英文樣板_A1四十七 as A47
        a = A47.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1四十七:' + a[0], a[1])
    try:
        import 英文樣板_A1倍數表 as A68
        a = A68.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1倍數表:' + a[0], a[1])
    try:
        import 英文樣板_A1時點錨 as A73
        a = A73.試(q)
    except Exception:
        a = None
    if a:
        return _出口67(q, 'A1時點錨:' + a[0], a[1])
    return None
from 英文樣板_A1二九 import _出口67
import 題文正規
if __name__ == '__main__':
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
