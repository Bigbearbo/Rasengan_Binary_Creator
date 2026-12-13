# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 英文讀解_A1八七 as z
import 引擎等價快取 as 快
_拒 = z._拒
_N = '\\d+(?:\\.\\d+)?'

def 開(名=None):
    if os.environ.get('A1百', '1') == '0' or '--不要A1百' in sys.argv:
        return False
    if 名 is None:
        return True
    return os.environ.get('A1百_' + 名, '1') != '0' and '--不要A1百_' + 名 not in sys.argv
_冠 = {'the', 'a', 'an', 'its', 'his', 'her', 'their', 'this', 'that', 'these', 'those', 'one', 'each'}
_虛 = _冠 | {'with', 'no', 'of', 'in', 'on', 'at', 'for', 'to', 'from', 'which', 'who', 'made', 'called'}
_屬性 = '(?:size|height|weight|length|width|amount|cost|price|value|number|volume|capacity|distance|area|depth|mass)'
_形 = '(?:big|large|tall|high|heavy|long|wide|deep|expensive|far|old)'
_比較 = {'more': 1, 'less': -1, 'fewer': -1, 'taller': 1, 'shorter': -1, 'heavier': 1, 'lighter': -1, 'longer': 1, 'higher': 1, 'lower': -1, 'bigger': 1, 'larger': 1, 'smaller': -1, 'wider': 1, 'narrower': -1, 'deeper': 1}
_動 = '(?:is|was|are|were|will be|would be|takes?|took|weighs?|weighed|grows?|grew|costs?|has|had|holds?|held|contains?|contained|measures?|measured|needs?|needed|requires?|required|uses?|used|stands?|stood|lasts?|lasted|reach(?:es|ed)?|sells? for|sold for|goes|went|runs?|ran|travels?|traveled|travelled|covers?|covered|produces?|produced|makes?|made|gets?|got|scores?|scored|earns?|earned|carr(?:y|ies|ied)|stor(?:e|es|ed)|fits?|has to be|should be|looks?(?: like it is)?|seems? to be)'
_長 = z._長度
_重 = {'pound', 'ounce', 'kilogram', 'gram', 'ton'}
_時 = z._時

def _字(t):
    return [w.lower() for w in re.findall("[A-Za-z][A-Za-z'-]*", t)]

def _鍵(np):
    ws = _字(np)
    前 = []
    for w in ws:
        if w in ('with', 'of', 'that', 'which', 'who', 'in', 'on', 'at', 'for', 'from', 'called'):
            break
        前.append(w)
    頭 = z._單(前[-1]) if 前 else None
    實 = frozenset((z._單(w) for w in ws if w not in _虛))
    return (實, 頭)

def _值(t):
    return Fraction(t)

def _k(w):
    w = w.lower().strip()
    if w in ('twice', 'double'):
        return Fraction(2)
    if w in ('triple', 'thrice'):
        return Fraction(3)
    if w == 'half':
        return Fraction(1, 2)
    m = re.fullmatch('(' + _N + ')(?: times|%| percent)', w)
    if not m:
        return None
    v = Fraction(m.group(1))
    return v / 100 if not w.endswith('times') else v
_主 = re.compile("(?i)^(?:if |then |and |while |but |so |also )*(?P<np>(?:the|a|an) (?:[a-z][a-z'-]* ){0,5}?[a-z][a-z'-]*)\\s+(?P<v>" + _動 + ')\\b(?P<rest>.*)$')
_K = '(?P<k>twice|double|triple|thrice|half|' + _N + ' times|' + _N + '%|' + _N + ' percent)'
_關屬 = re.compile('(?i)^\\s*(?:to |up to |about |roughly |approximately )?' + _K + ' (?:of )?(?:the|its) ' + _屬性 + '(?: of)? (?P<r>.+)$')
_關形 = re.compile('(?i)^\\s*(?:to |about )?' + _K + ' as (?:' + _形 + '|much(?: [a-z]+)?|many(?: [a-z]+){0,2}) as (?P<r>.+)$')
_關差 = re.compile('(?i)^\\s*(?P<錢>\\$)?(?P<n>' + _N + ')(?P<u>(?: [a-z]+){0,2}?) (?P<d>' + '|'.join(_比較) + ')(?: [a-z]+){0,2}? than (?P<r>.+)$')
_值式 = re.compile('(?i)^\\s*(?:to |up to |about |a total of |only |exactly )?(?P<錢>\\$)?(?P<n>' + _N + ")(?P<後>(?: [A-Za-z][a-z'-]*)*)\\s*$")
_關字 = re.compile('(?i)\\b(?:times|twice|double|triple|half|than|percent\\w*|third|quarter|fourth|ratio|fraction)\\b|%')
_問擋 = re.compile('(?i)\\b(?:more|less|fewer|difference|differ|than|each|per|average|left|remain\\w*|percent\\w*|ratio|fraction|compared?|proportion|taller|shorter|longer|heavier|lighter|bigger|smaller|still|except|other|rest)\\b|%')
_合字 = re.compile('(?i)\\b(?:total|totally|altogether|in all|combined|together|both|all)\\b')

def _去尾(r):
    r = r.strip().rstrip('.!?').strip()
    r = re.sub('(?i)\\s+(?:is|was|are|were|does|did|do|has|had|have|weighs?|takes?|grew|grows?|costs?)\\s*$', '', r)
    r = re.sub('(?i)\\s+(?:is|was|does|did)\\s+(?:tall|high|long|heavy|big|large)\\s*$', '', r)
    return r.strip()

def _子句們(句):
    句 = 句.strip().rstrip('.!')
    return [c.strip() for c in re.split(',\\s*(?:and\\s+|while\\s+|but\\s+)?|;\\s*|\\s+and\\s+(?=(?:the|a|an)\\s)|\\s+while\\s+(?=(?:the|a|an)\\s)', 句) if c.strip()]

def _單位(後):
    字們 = z._字化(後)
    if not 字們:
        return (None, None)
    頭, j = z._片語(字們, 0)
    if 頭 is None:
        return (None, None)
    物 = None
    if j + 1 < len(字們) and 字們[j].lower() == 'of':
        物, _ = z._片語(字們, j + 1)
    return (頭, 物)

def _實體(q):
    if not 開('實體'):
        raise _拒('實體帳關')
    s = z._正規(q)
    句們 = z._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問 = 句們[-1].strip()
    身 = 句們[:-1]
    m = re.match('(?i)^(?:if|given that) ([^,?]+),\\s*((?:how|what)\\b.*)$', 問)
    if m:
        身 = 身 + [m.group(1)]
        問 = m.group(2)
    if not re.match('(?i)^(?:how|what)\\b', 問) and (not re.search('(?i)\\b(?:how|what)\\b', 問)):
        raise _拒('問句讀不出')
    if _問擋.search(問):
        raise _拒('問句有 比較／每／剩 提示')
    實們 = {}
    事 = {}
    邊 = []
    計數 = []
    for 句 in 身:
        for c in _子句們(句):
            mm = _主.match(c)
            if not mm:
                if re.search('\\d', c):
                    ns = re.findall('(?<![\\w.$])(' + _N + ") ([a-z][a-z'-]*)", c)
                    if len(ns) == 1 and len(re.findall('\\d+(?:\\.\\d+)?', c)) == 1 and (not _關字.search(c)) and ('$' not in c):
                        計數.append((Fraction(ns[0][0]), z._單(ns[0][1].lower())))
                        continue
                    raise _拒(f'帶數子句讀不懂：{c}')
                if _關字.search(c):
                    raise _拒(f'關係詞子句沒主詞：{c}')
                continue
            np, rest = (mm.group('np'), mm.group('rest'))
            鍵, 頭 = _鍵(np)
            if not 鍵 or not 頭 or 頭 in _冠:
                raise _拒(f'主詞讀不出：{np}')
            if not re.search('\\d', rest) and (not re.search('(?i)\\b(?:twice|double|triple|thrice|half)\\b', rest)):
                if _關字.search(rest):
                    raise _拒(f'關係詞沒數：{c}')
                continue
            實們.setdefault(鍵, {'頭': 頭, '名': np})
            m1 = _關屬.match(rest) or _關形.match(rest)
            if m1:
                k = _k(m1.group('k'))
                if k is None:
                    raise _拒('倍數讀不出')
                邊.append((鍵, _去尾(m1.group('r')), k, Fraction(0), None))
                continue
            m2 = _關差.match(rest)
            if m2:
                號 = _比較[m2.group('d').lower()]
                u = m2.group('u').strip()
                邊.append((鍵, _去尾(m2.group('r')), Fraction(1), 號 * _值(m2.group('n')), 'dollar' if m2.group('錢') else z._單(u.split()[-1]) if u else None))
                continue
            m3 = _值式.match(rest)
            if m3 and (not _關字.search(rest)):
                if m3.group('錢'):
                    單, 物 = ('dollar', None)
                else:
                    單, 物 = _單位(m3.group('後'))
                    if 單 is None:
                        raise _拒(f'事實量沒寫單位：{c}')
                if 鍵 in 事:
                    raise _拒('同一實體兩個事實量')
                事[鍵] = (_值(m3.group('n')), 單, 物)
                continue
            raise _拒(f'帶數子句讀不懂：{c}')
    if not 邊:
        raise _拒('沒有關係邊（不是回指題）')
    邊頭 = {實們[e[0]]['頭'] for e in 邊}
    for k in list(事):
        if 實們[k]['頭'] not in 邊頭 and 事[k][1] in 邊頭 and (len(邊頭) == 1) and (not any((e[0] == k for e in 邊))):
            計數.append((事.pop(k)[0], next(iter(邊頭))))
            實們.pop(k, None)
    if not 事:
        raise _拒('沒有事實量')
    頭們 = {v['頭'] for v in 實們.values()}
    if len(頭們) != 1:
        raise _拒(f'實體中心詞不一 {sorted(頭們)}')
    頭 = 頭們.pop()

    def 找(r):
        rk, rh = _鍵(r)
        if not rk or rh != 頭 or re.match('(?i)^(?:it|its|that|this|them|those|one)\\b', r):
            return None
        c = [k for k in 實們 if rk <= k]
        if len(c) != 1:
            c2 = [k for k in 實們 if k <= rk]
            c = c if len(c) > 1 else c2
        if len(c) == 1:
            return c[0]
        if not c and re.match('(?i)^(?:the|a|an) ', r):
            實們[rk] = {'頭': rh, '名': r}
            return rk
        return None
    邊2 = []
    for a, r, k, n, u in 邊:
        b = 找(r)
        if b is None or b == a:
            raise _拒(f'回指不到唯一實體：{r}')
        邊2.append((a, b, k, n, u))
    值 = {k: v[0] for k, v in 事.items()}
    單們 = {v[1] for v in 事.values()}
    if len(單們) != 1:
        raise _拒(f'事實量單位不一 {sorted(單們)}')
    單 = next(iter(單們))
    物們 = {v[2] for v in 事.values() if v[2]}
    當題 = 快.當題()
    方案 = 舊 = None
    if 當題 and len(事) == 1 and (len(實們) == 2) and (len(邊2) == 1) and (not 計數):
        子, 母, 倍, 差, 單位提示 = 邊2[0]
        if 母 in 事 and 子 not in 事 and (差 == 0) and (單位提示 is None):
            綁定 = (tuple(sorted(母)), tuple(sorted(子)), 單, tuple(sorted(物們)))
            方案 = 當題.立案帳本(q, 'A1百實體單邊-v1', (值[母], 倍), 綁定, 快.兩槽乘法)
            舊 = 當題.取(方案) if 方案 else None
            if 舊 is not None and 舊[0] == 方案.算式:
                值[子] = 方案.驗算(舊[0])
            else:
                舊 = None
    if 舊 is None:
        for _ in range(len(邊2) + 2):
            for a, b, k, n, u in 邊2:
                if u and u != 單 and (u != 'time'):
                    raise _拒(f'差量單位 {u} 和事實單位 {單} 不同')
                if b in 值 and a not in 值:
                    值[a] = 值[b] * k + n
                elif a in 值 and b not in 值 and (a in 事):
                    值[b] = (值[a] - n) / k
    for a, b, k, n, u in 邊2:
        if a not in 值 or b not in 值 or 值[a] != 值[b] * k + n:
            raise _拒('關係邊解不完或矛盾')
    if set(值) != set(實們):
        raise _拒('有實體沒有值')
    if any((v <= 0 for v in 值.values())):
        raise _拒('值非正')
    ql = 問.lower()
    mu = re.search('(?i)\\bhow many ([a-z]+)', 問)
    mi = re.search('(?i)\\bin (?!total\\b|all\\b)([a-z]+)\\s*\\??$', 問) or re.search('(?i), in ([a-z]+),', 問)
    if mu and z._單(mu.group(1).lower()) not in (單, 頭):
        raise _拒(f'問 how many {mu.group(1)} 和單位 {單} 不同')
    if mu and z._單(mu.group(1).lower()) == 頭 and (單 != 頭):
        raise _拒('問實體個數')
    if mi and z._單(mi.group(1).lower()) != 單:
        raise _拒(f'問句 in {mi.group(1)} 和單位 {單} 不同（要換算，本件不做）')
    if re.search('(?i)\\bhow (?:tall|high|long|far|wide|deep)\\b', 問) and 單 not in _長:
        raise _拒('問長度但單位不是長度')
    if re.search('(?i)\\bhow heavy\\b|\\bweigh', 問) and 單 not in _重:
        raise _拒('問重量但單位不是重量')
    mh = re.search('(?i)\\bhow much ([a-z]+)', 問)
    if mh:
        w = z._單(mh.group(1).lower())
        if w in ('money',) and 單 != 'dollar':
            raise _拒('問錢但單位不是錢')
        if w not in ('money', 'is', 'was', 'does', 'did', 'do', 'will', 'would', 'are', 'were', 'in', 'time') and w not in 物們 | {單}:
            raise _拒(f'問 how much {w}，題中物對不上')
    if not (mu or mi or mh or re.search('(?i)\\bhow (?:tall|high|long|far|wide|deep|heavy)\\b|\\bwhat (?:is|was|will be)\\b', 問)):
        raise _拒('問句單位讀不出')
    點 = [k for k in 實們 if k <= frozenset((z._單(w) for w in _字(問)))]
    合 = bool(_合字.search(問))
    if 合:
        if 點 and (not re.search('(?i)\\b(?:both|all)\\b', 問)):
            raise _拒('合計問句又點名實體')
        for n, h in 計數:
            if h != 頭 or n != len(實們):
                raise _拒(f'計數句 {n} {h} 和實體數 {len(實們)} 不符')
        if len(實們) < 2:
            raise _拒('合計只有一個實體')
        v = sum(值.values())
        說 = '合計'
    else:
        if any((h != 頭 or n != len(實們) for n, h in 計數)):
            raise _拒('計數句和實體對不上')
        點 = [k for k in 點 if not any((k < k2 for k2 in 點))]
        if len(點) != 1:
            raise _拒('問句點名實體不唯一')
        v = 值[點[0]]
        說 = '點名 ' + 實們[點[0]]['名']
        if os.environ.get('讀英文十六問句件數', '1') != '0':
            問數 = list(re.finditer('(?<![\\w.$])(\\d+(?:\\.\\d+)?) ([a-z]+)', 問))
            名字 = _字(實們[點[0]]['名'])
            if 問數:
                件頭 = 名字[1] if len(名字) > 1 and 名字[0].lower() in ('a', 'an', 'one') else None
                if len(問數) != 1 or 件頭 is None or z._單(問數[0].group(2).lower()) != z._單(件頭.lower()):
                    raise _拒('問句有數沒用到')
                n = Fraction(問數[0].group(1))
                v = v * n
                說 += f' × 問句件數 {問數[0].group(1)}'
    數們 = re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?', ' '.join(身))
    數詞 = len(re.findall('(?i)(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?= times|%| percent)', ' '.join(身)))
    差數 = sum((1 for e in 邊 if e[3] != 0))
    if len(數們) != len(事) + len(計數) + 數詞 + 差數:
        raise _拒(f'有數字沒用到（{len(數們)} 個數，用 {len(事) + len(計數) + 數詞 + 差數}）')
    if 單 not in {'dollar', 'cent'} | _時 | _長 | _重 | {'gallon', 'cup', 'liter', 'quart', 'pint', 'mile'} and v.denominator != 1:
        raise _拒('物件數不是整數')
    if (v * 100).denominator != 1:
        raise _拒('答不是兩位小數')
    帳 = '；'.join((f"{實們[k]['名']}={值[k]}" for k in 實們))
    說 = f'實體帳 {帳}；{說} {單}'
    if 方案 and (not 合) and (點 == [子]):
        當題.觀察(方案, f'（A1九五 百：{說}）', v, 舊)
    return (v, 說, '實體帳')
_人 = '(?P<p>[A-Z][a-z]+)'
_吃 = '(?P<v>[a-z]+(?:s|ed)?|ate|ran|drank|caught|bought|sold|made|got|took|read|wrote|picked|found|baked|grew)'

def _人物(q):
    if not 開('人物'):
        raise _拒('人物帳關')
    s = z._正規(q)
    句們 = z._句(s)
    if len(句們) < 2:
        raise _拒('句數不足')
    問 = 句們[-1].strip()
    身 = 句們[:-1]
    m = re.match('(?i)^(?:if|given that) ([^,?]+),\\s*((?:how|what)\\b.*)$', 問)
    if m:
        身 = 身 + [m.group(1)]
        問 = m.group(2)
    if _問擋.search(re.sub('(?i)\\btotal\\b', '', 問)):
        raise _拒('問句有 比較／每／剩 提示')
    件 = {}
    邊 = []
    率 = {}

    def 物(w):
        return z._單(re.sub('[\\s-]', '', w.lower()))
    for 句 in 身:
        for c in _子句們(句):
            if not re.search('\\d|\\btwice\\b|\\bdouble\\b|\\btriple\\b|\\bhalf\\b', c):
                if _關字.search(c):
                    raise _拒(f'關係詞沒數：{c}')
                continue
            mr = re.match('(?i)^(?:a|an|each|one|every) ([a-z]+(?:[ -][a-z]+)?) (?:weighs|costs|is|has|contains|holds|takes) (?P<錢>\\$)?(?P<n>' + _N + ')(?: ([a-z]+))?(?: each)?$', c)
            if mr:
                單 = 'dollar' if mr.group('錢') else z._單(mr.group(4).lower()) if mr.group(4) else None
                if not 單:
                    raise _拒(f'每件屬性沒單位：{c}')
                率[物(mr.group(1))] = (_值(mr.group('n')), 單)
                continue
            m1 = re.match('^(?:If |if )?' + _人 + ' ' + _吃 + ' (?P<n>' + _N + ') (?P<d>more|fewer|less) (?P<x>[a-z]+(?:[ -][a-z]+)?) than (?P<q>[A-Z][a-z]+) [a-z]+ (?P<y>[a-z]+(?:[ -][a-z]+)?)$', c)
            m2 = re.match('^(?:If |if )?' + _人 + ' ' + _吃 + ' (?P<k>twice|double|triple|(?P<kn>' + _N + ') times) as many (?P<x>[a-z]+(?:[ -][a-z]+)?) as (?:the number of (?P<y1>[a-z]+(?:[ -][a-z]+)??) (?:[a-z]+ )?by (?P<q1>[A-Z][a-z]+)|(?P<q2>[A-Z][a-z]+) (?:[a-z]+ )(?P<y2>[a-z]+(?:[ -][a-z]+)?))$', c)
            m3 = re.match('^(?:If |if )?' + _人 + ' ' + _吃 + ' (?P<n>' + _N + ') (?P<x>[a-z]+(?:[ -][a-z]+)?)$', c)
            if m1:
                號 = 1 if m1.group('d') == 'more' else -1
                邊.append(((m1.group('p'), 物(m1.group('x'))), (m1.group('q'), 物(m1.group('y'))), Fraction(1), 號 * _值(m1.group('n'))))
            elif m2:
                k = _k(m2.group('k')) if not m2.group('kn') else _值(m2.group('kn'))
                y = m2.group('y1') or m2.group('y2')
                qn = m2.group('q1') or m2.group('q2')
                邊.append(((m2.group('p'), 物(m2.group('x'))), (qn, 物(y)), k, Fraction(0)))
            elif m3:
                鍵 = (m3.group('p'), 物(m3.group('x')))
                if 鍵 in 件:
                    raise _拒('同人同物兩個事實')
                件[鍵] = _值(m3.group('n'))
            else:
                raise _拒(f'帶數子句讀不懂：{c}')
    if not 邊 or not any((a[1] != b[1] for a, b, _k2, _n in 邊)):
        raise _拒('沒有跨物關係邊（交件數帳）')
    值 = dict(件)
    for _ in range(len(邊) + 2):
        for a, b, k, n in 邊:
            if b in 值 and a not in 值:
                值[a] = 值[b] * k + n
            elif a in 值 and b not in 值 and (a in 件):
                值[b] = (值[a] - n) / k
    for a, b, k, n in 邊:
        if a not in 值 or b not in 值 or 值[a] != 值[b] * k + n:
            raise _拒('關係邊解不完或矛盾')
    if any((v <= 0 or v.denominator != 1 for v in 值.values())):
        raise _拒('件數非正整數')
    mw = re.search('(?i)\\b(?:total )?(weight|cost|price) of (?:the |all the )?([a-z]+(?:[ -][a-z]+)??) (?:that )?([A-Z][a-z]+) [a-z]+\\b', 問)
    mc = re.search('(?i)\\bhow many ([a-z]+(?:[ -][a-z]+)?) (?:did|does|will|would) ([A-Z][a-z]+) [a-z]+\\b', 問)
    if mw:
        鍵 = (mw.group(3), 物(mw.group(2)))
        if 鍵 not in 值 or 鍵[1] not in 率:
            raise _拒('問句的人／物帳上沒有')
        r, 單 = 率[鍵[1]]
        if (mw.group(1).lower() == 'weight') != (單 in _重):
            raise _拒('問的屬性和每件屬性單位不合')
        if len(率) < 1:
            raise _拒('沒有每件屬性')
        v = 值[鍵] * r
        說 = f'{鍵[0]} 的 {鍵[1]} {值[鍵]}×{r} {單}'
    elif mc:
        if 率:
            raise _拒('有每件屬性卻問件數')
        鍵 = (mc.group(2), 物(mc.group(1)))
        if 鍵 not in 值:
            raise _拒('問句的人／物帳上沒有')
        v = 值[鍵]
        說 = f'{鍵[0]} 的 {鍵[1]}'
    else:
        raise _拒('問句讀不出（人物帳）')
    數們 = re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?', ' '.join(身))
    用 = len(件) + sum((1 for e in 邊 if e[3] != 0)) + len(re.findall('(?<![\\w.])\\d+(?:\\.\\d+)? times', ' '.join(身))) + len(率)
    if len(數們) != 用:
        raise _拒(f'有數字沒用到（{len(數們)} 個數，用 {用}）')
    if (v * 100).denominator != 1:
        raise _拒('答不是兩位小數')
    帳 = '；'.join((f'{p}.{x}={int(n)}' for (p, x), n in 值.items()))
    return (v, f'人物帳 {帳}；{說}', '人物帳')

def 算(q):
    if not 開():
        raise _拒('A1百 關')
    因 = []
    for f in (_實體, _人物):
        try:
            v, 說, 名 = f(q)
        except _拒 as e:
            因.append(str(e))
            continue
        return (v, 說, 名, q)
    raise _拒('百：' + '｜'.join(因))
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            try:
                print(算(a))
            except _拒 as e:
                print('拒：', e)
