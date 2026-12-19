# -*- coding: utf-8 -*-
import os
import re
import 拆解前處理 as _拆層
import sys
from fractions import Fraction
import 英文樣板_A1三十五 as A35
import 英文樣板_A1三十六 as A36
正規, _句, _單數 = (A35.正規, A35._句, A35._單數)
_sp, _R, _解一 = (A36._sp, A36._R, A36._解一)
_參快取 = []

def 開():
    if '--不要A1倍數表' in sys.argv:
        return False
    if '--要A1倍數表' in sys.argv:
        return True
    e = os.environ.get('A1倍數表')
    if e in ('0', '1'):
        return e == '1'
    if not _參快取:
        try:
            from pathlib import Path
            sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / '團隊系統'))
            import 團隊參數
            _參快取.append(bool(int(團隊參數.get('A1倍數表_開', 0))))
        except Exception:
            _參快取.append(False)
    return _參快取[0]
import 規則語言 as _規語
import 題文正規
_K詞 = {**_規語.值('運算·倍·字', '倍'), 'half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'one half': Fraction(1, 2), 'one-third': Fraction(1, 3), 'one third': Fraction(1, 3), 'a third': Fraction(1, 3), 'one-fourth': Fraction(1, 4), 'one fourth': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'one quarter': Fraction(1, 4), 'a quarter': Fraction(1, 4), 'two-thirds': Fraction(2, 3), 'two thirds': Fraction(2, 3), 'three-fourths': Fraction(3, 4), 'three fourths': Fraction(3, 4), 'three-quarters': Fraction(3, 4), 'three quarters': Fraction(3, 4)}
_倍跡 = '(?i)\\b(?:\\d+(?:\\.\\d+)? times|times|twice|double[sd]?|triple[sd]?|thrice|quadruple[sd]?|half|halves|(?:[a-z]+-)?(?:thirds?|fourths?|fifths?|quarters?|sixths?|eighths?|tenths?))\\b'
_親 = '(?:sister|brother|mother|father|mom|dad|son|daughter|friend|wife|husband|cousin|uncle|aunt|grandma|grandpa|grandmother|grandfather|neighbor|boss|teacher|dog|cat|pet|parents?|kids?|children|child|team|class|family)'
_K = '(?:\\d+(?:\\.\\d+)? times|' + '|'.join(sorted((re.escape(k) for k in _K詞), key=len, reverse=True)) + ')'
_比 = '(?:more|less|fewer|larger|smaller|bigger|longer|shorter|taller|older|younger|heavier|lighter|greater|higher|lower)'
_正向 = {'more', 'larger', 'bigger', 'longer', 'taller', 'older', 'heavier', 'greater', 'higher'}
_K後 = f"(?= (?:as (?:many|much|long|big|large|fast|far|tall|old|heavy)\\b|{_比}\\b|the\\b|what\\b|that (?:much|many|long|amount|number|size)\\b|[A-Z][a-z]+'s\\b))"
_數 = '\\$?(\\d+(?:\\.\\d+)?)'
_停名 = {'If', 'On', 'The', 'A', 'An', 'And', 'Then', 'There', 'In', 'At', 'How', 'What', 'After', 'Every', 'First', 'Today', 'She', 'He', 'They', 'It', 'His', 'Her', 'Their', 'Its', 'This', 'That', 'Each', 'When', 'But', 'So', 'Also', 'Find', 'Calculate', 'Mr', 'Mrs', 'Ms', 'Dr', 'I', 'My', 'We', 'Our', 'Island', 'Last', 'Next', 'Yesterday', 'Tomorrow', 'Tonight', 'While', 'During', 'For', 'However', 'Because', 'Since', 'Before', 'Later', 'Now', "Today's", 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'}
_時段 = '\\b(?:on (monday|tuesday|wednesday|thursday|friday|saturday|sunday)|in the (morning|afternoon|evening)|(?:at|during the) (night)|(last|this|next) (week|month|year)|(yesterday|today))\\b'
_停詞 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'of', 'on', 'in', 'at', 'to', 'for', 'my', 'our', 's', 'that', 'can', 'could', 'has', 'have', 'had', 'is', 'are', 'was', 'were', 'be', 'made', 'make', 'making', 'by', 'friend', 'will', 'does', 'did', 'do', 'also', 'only', 'currently', 'now', 'there', 'both', 'two', 'total', 'and'}
_代 = {'he', 'she', 'they', 'him', 'her', 'it', 'his', 'their'}
_動 = '(?:has|have|had|is|are|was|were|can|could|will|would|takes?|took|costs?|cost|sells?|sold|reads?|read|throws?|threw|scored|scores?|earns?|earned|makes?|made|drank|drinks?|collects?|collected|owns?|owned|produces?|produced|buys?|bought|weighs?|weighed|holds?|held|gets?|got|eats?|ate|picks?|picked|bakes?|baked|ran|runs?|walks?|walked|swims?|swam|saves?|saved|spends?|spent|grows?|grew|needs?|needed|writes?|wrote|wins?|won|catches|caught|plants?|planted)'

def _詞(片):
    片 = re.sub("'s\\b", '', 片)
    out = []
    for w in re.findall('[A-Za-z]+', 片):
        w = w.lower()
        if w in _停詞:
            continue
        out.append(_單數(w))
    return frozenset(out)

class _表:

    def __init__(self):
        self.提 = []
        self.式 = []
        self.用 = 0
        self.前 = None
        self.人 = None
        self.過 = []
        self.單 = []
        self.改 = {}

    def 提到(self, 詞, 種):
        self.提.append((詞, 種))
        return len(self.提) - 1

def _名(片):
    for m in re.finditer('\\b([A-Z][a-z]+)\\b', 片):
        if m.group(1) not in _停名:
            return m.group(1)
    return None

def _時(片):
    m = re.search(_時段, 片.lower())
    if not m:
        return None
    return frozenset((w for w in m.groups() if w))

def _物(片, 表, 端):
    片 = 片.strip(' ,.')
    t = _時(片)
    if t:
        return 表.提到(t, '時段')
    n = _名(片)
    if n:
        if re.search(f"\\b{n}'s (?:[a-z]+ )?{_親}\\b", 片):
            return None
        if 端 == '左':
            表.人 = n
        return 表.提到(frozenset([n.lower()]), '人')
    if 端 == '左':
        m = re.match(f'(?i)^(?:and |then |but )?(he|she|they|it)\\b', 片)
        if m:
            return None if 表.人 is None else 表.提到(frozenset([表.人.lower()]), '人')
        m = re.match(f"(?i)^(?:and |then |but )?((?:the|his|her|their|a|an) (?:[a-z]+ ){{0,5}}?[a-z]+?)(?:'s [a-z]+)? {_動}\\b", 片)
    else:
        m = re.match("(?i)^((?:the|his|her|their|a|an) [a-z' ]+?)(?:,? who\\b.*| (?:has|have|had|is|are|was|were|can|could|does|did|do|to [a-z]+|on [a-z]+|in [a-z]+))?$", 片)
    if not m:
        return None
    詞 = _詞(m.group(1))
    if not 詞 or 詞 & _代:
        return None
    return 表.提到(詞, '片語')

def _右片(後):
    後 = 後.strip(' ,.')
    if re.match('(?i)as (?:many|much|long|big|large|fast|far|tall|old|heavy)\\b', 後) and (not re.search('.\\bas\\b', 後[3:])) and (not _名(後)):
        return ''
    for 樣 in ('\\bas\\b(?!.*\\bas\\b) (.+)$', '\\bthan (.+)$', '\\b(?:that|of|by) ((?:[A-Z]|the |his |her |their ).*)$'):
        m = re.search(樣, 後)
        if m:
            return m.group(1)
    n = _名(後)
    if n:
        return 後[後.index(n):]
    return ''

def _讀子句(子, 表):
    子 = re.sub('(?i)^(?:if|and|then|but|so) ', '', 子.strip(' ,.?'))
    m = re.search(f'(?i)\\ba total of {_數} ([a-z ]+?) and ([a-z ]+?)(?: combined| together| altogether)?$', 子) or re.search(f'(?i)\\b{_數} ([a-z]+(?: [a-z]+)?) and ([a-z]+(?: [a-z]+)?) (?:combined|together|altogether|in total)$', 子)
    if m:
        a, b = (表.提到(_詞(m.group(2)), '品項'), 表.提到(_詞(m.group(3)), '品項'))
        表.式.append((a, ('和', [a, b], Fraction(m.group(1)))))
        表.用 += 1
        return True
    m = re.search(f'(?:(?:(?<=\\s)|^){_數}(?: [a-z]+){{0,2}}? ({_比}) (?:[a-z]+ ){{0,2}}?than )?({_K}){_K後}', 子)
    if m and m.group(3):
        k字 = m.group(3).lower()
        k = Fraction(k字.split()[0]) if k字.endswith('times') else Fraction(_K詞[k字])
        差 = Fraction(0)
        if m.group(1):
            差 = Fraction(m.group(1)) * (1 if m.group(2).lower() in _正向 else -1)
            表.用 += 1
        表.用 += 1 if k字.endswith('times') else 0
        前, 後 = (子[:m.start()], 子[m.end():])
        if re.search(_倍跡 + '|\\d', 後.split(', who')[0]) or re.search(_倍跡, 前) or re.search(f'(?i)^ {_比}\\b', 後):
            return False
        mi = re.match('(?i) as (?:many|much) ([a-z]+(?: (?!(?:for|in|at|on|to|from|with|that|which)\\b)[a-z]+(?<!ing))?)(?: [a-z ]*?)? as ([a-z]+(?: [a-z]+)?)$', 後)
        if mi and mi.group(2)[0].islower() and (not _名(後.replace(mi.group(1), '').replace(mi.group(2), ''))) and (not re.match('(?i)(?:the|his|her|their|a|an|that|those|what) ', mi.group(2))):
            l, r = (表.提到(_詞(mi.group(1)), '品項'), 表.提到(_詞(mi.group(2)), '品項'))
            表.式.append((l, ('倍', k, r, 差)))
            表.前 = l
            return True
        mi = re.match(' as (?:many|much) ([a-z]+(?: [a-z]+)?)$', 後)
        mp = re.search(f'\\b{_數} ([a-z]+(?: [a-z]+)?) and$', 前.strip())
        if mi and mp:
            p = 表.提到(_詞(mp.group(2)), '品項')
            表.式.append((p, ('值', Fraction(mp.group(1)))))
            表.用 += 1
            l = 表.提到(_詞(mi.group(1)), '品項')
            表.式.append((l, ('倍', k, p, 差)))
            表.前 = l
            return True
        右 = _右片(後)
        mw = re.search(',? who (?:\\w+ ){0,2}?' + _數 + '\\b.*$', 右)
        右值 = None
        if mw:
            右值 = Fraction(mw.group(1))
            右 = 右[:mw.start()]
            表.用 += 1
        t = None if 右 else _時(後)
        if t:
            l = 表.提到(t, '時段')
        else:
            l = _物(前, 表, '左')
        if l is None:
            return False
        if 右:
            r = _物(右, 表, '右')
        else:
            r = 表.前
            if r is not None:
                r = 表.提到(表.提[r][0], 表.提[r][1])
        if r is None:
            return False
        if 右值 is not None:
            表.式.append((r, ('值', 右值)))
        表.式.append((l, ('倍', k, r, 差)))
        表.前 = l
        return True
    if re.search(_倍跡, 子):
        return False
    m = re.search(f'(?:(?<=\\s)|^){_數}(?: [a-z]+){{0,2}}? ({_比})\\b(.*?)\\bthan (.+)$', 子)
    if m and (not re.search(f'\\b{_K}\\b', m.group(3))):
        差 = Fraction(m.group(1)) * (1 if m.group(2).lower() in _正向 else -1)
        前 = 子[:m.start()]
        中 = m.group(3).strip()
        右 = m.group(4)
        if 中 and re.fullmatch('(?i)[a-z]+(?: [a-z]+)?', 中) and re.fullmatch('(?i)[a-z]+(?: [a-z]+)?', 右.strip()) and (not re.match('(?i)(?:the|his|her|their|a|an) ', 右.strip())) and (not re.match('(?:pieces?|time|minutes?|hours?)\\b', 中)) and (not _名(右)):
            l, r = (表.提到(_詞(中), '品項'), 表.提到(_詞(右), '品項'))
        else:
            l = _物(前, 表, '左')
            r = _物(右, 表, '右')
        if l is None or r is None:
            return False
        表.式.append((l, ('倍', Fraction(1), r, 差)))
        表.用 += 1
        表.前 = l
        return True
    數們 = re.findall('(?<![\\w.])\\$?\\d+(?:\\.\\d+)?(?![\\w.]*\\d)', 子)
    if len(數們) != 1:
        return False
    v = Fraction(數們[0].lstrip('$'))
    mn = re.search(f"(?<![\\w.])(\\$?){re.escape(數們[0].lstrip('$'))}(?: ([a-z]+(?: [a-z]+)?))?", 子)
    前 = 子[:mn.start()]
    if not re.search(f'(?i)(?:^|\\b)(?:[a-z]+ ){{0,1}}(?:{_動}|[a-z]{{3,}}(?:s|ed))(?: (?:only|about|exactly|also|in|up|out|away|at))?(?: a total of)? $', 前) and (not re.search('(?i)\\b(?:is|was|are|were) $', 前)):
        return False
    單 = '$' if mn.group(1) else _單數(mn.group(2).split()[0].lower()) if mn.group(2) else None
    t = _時(子)
    品 = [i for i, (詞, 種) in enumerate(表.提) if 種 == '品項']
    名們 = [x for x in re.findall('\\b([A-Z][a-z]+)\\b', 前) if x not in _停名]
    if 品 and mn.group(2):
        詞 = _詞(mn.group(2))
        l = 表.提到(詞, '品項')
        單 = None
    elif t:
        l = 表.提到(t, '時段')
        if 表.人 is None:
            表.人 = _名(子)
    elif len(名們) >= 2 and re.search('\\band\\b', 前):
        號們 = [表.提到(frozenset([x.lower()]), '人') for x in 名們]
        表.式.append((號們[0], ('和', 號們, v)))
        表.用 += 1
        表.單.append(單)
        return True
    elif re.match('(?i)(?:they|we) ', 前) and re.search('(?i)\\b(?:combined|together|altogether|in total|in all)\\b|\\ba total of\\b', 子):
        表.式.append((None, ('和全', v)))
        表.用 += 1
        表.單.append(單)
        return True
    else:
        l = _物(前 + ' has', 表, '左')
        if l is not None and mn.group(2) and (not mn.group(1)):
            表.改[l] = _詞(mn.group(2))
    if l is None:
        return False
    表.單.append(單)
    表.式.append((l, ('值', v)))
    表.用 += 1
    表.前 = l
    return True

def _歸(表):
    詞們 = [詞 for 詞, _ in 表.提]
    異 = list(dict.fromkeys(詞們))
    共 = frozenset.intersection(*異) if len(異) > 1 else frozenset()
    鍵 = [w - 共 for w in 詞們]
    if any((not k for k in 鍵)):
        return (None, None)
    物 = []
    號 = []
    for k in 鍵:
        合 = [i for i, o in enumerate(物) if o == k]
        if not 合:
            合 = [i for i, o in enumerate(物) if o < k or k < o]
        if len(合) > 1:
            return (None, None)
        if 合:
            號.append(合[0])
            if 物[合[0]] < k:
                物[合[0]] = 物[合[0]]
        else:
            物.append(k)
            號.append(len(物) - 1)
    return (物, 號, 共)

def _問物(問, 物, 共):
    低 = 問.lower()
    詞位 = {}
    for m in re.finditer('[a-z]+', 低):
        詞位.setdefault(_單數(m.group(0)), m.start())
        詞位.setdefault(m.group(0), m.start())
    out = []
    for i, o in enumerate(物):
        if all((w in 詞位 for w in o)):
            out.append((max((詞位[w] for w in o)), i))
    return [i for _, i in sorted(out)]

def 倍數表(q):
    if not re.search('(?i)\\b(?:times|twice|double|triple|thrice|quadruple|half|thirds?|quarters?|fourths?)\\b', q):
        return None
    s = 正規(q)
    句 = _句(s)
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    if not re.search(f'(?i)\\b{_K}\\b', s):
        return None
    問 = 句[-1]
    事 = 句[:-1]
    mc = re.fullmatch('(?i)if (.+?), ((?:how|what|at what|find)\\b.+)', 問)
    if mc:
        事 = 事 + [mc.group(1)]
        問 = mc.group(2)
    mc = re.fullmatch('(?i)((?:how|what|at what)\\b.+?) if (.+?)\\?', 問)
    if mc:
        事 = 事 + [mc.group(2)]
        問 = mc.group(1) + '?'
    if re.search('(?i)\\bif\\b', 問):
        return None
    速 = '(?i)\\b(?:miles?|km|kilometers?|feet|meters?|mph) (?:per|an|a) (?:hour|minute|second)\\b'
    陳 = re.sub(速, 'speed-unit', ' '.join(事))
    問2 = re.sub(速, 'speed-unit', 問)
    if re.search('(?i)%|\\bpercent|\\b(?:per|each|every|apiece|average|ratio)\\b|\\ba (?:day|week|month|year|minute|hour)\\b|\\bin a row\\b', 陳):
        return None
    if re.search('(?i)\\b(?:gave|gives?|took|takes?|stole|lost|loses|ate|eats|donated|lent|borrowed|received|found|returned)\\b', 陳):
        return None
    if __import__('英文樣板_A1三十一')._移出47(事):
        return None
    if re.search("(?i)\\b(?:difference|each|per|average|left|remain\\w*|change|delete|need\\w*|still|after|now|spend|spent|cost of|times|percent\\w*|ratio|share|give|gave|lose|lost|week|month|day|year|every|apiece|remaining|other|or|either|only|except|without|half|twice|double|not|didn't|don't|doesn't)\\b|%", 問2):
        return None
    表 = _表()
    宣 = None
    for st in 事:
        st = st.strip().rstrip('.?!')
        m = re.fullmatch('(?i)there (?:are|were) (\\d+) ([a-z]+)(?: of [a-z]+)?(?: in the [a-z]+)?', st)
        if m:
            宣 = int(m.group(1))
            表.用 += 1
            continue
        if not re.search('\\d', st) and (not re.search(_倍跡, st)) and (not re.search('(?i)\\b(?:more|less|fewer|than)\\b', st)):
            if re.search('(?i)\\b(?:tied?|ties|draws?|drawn)\\b|\\bsome [a-z]+ (?:ended|end|were|was|are|is|did|went|concluded)\\b', st):
                return None
            n = _名(st)
            if n and 表.人 is None:
                表.人 = n
            continue
        子們, 起 = ([], 0)
        for mm in re.finditer("(?i),? and (?=(?:he|she|they|[A-Z][a-z]+(?: [A-Z][a-z]+)?|the [a-z]+ [a-z]+)(?:'s [a-z]+)? (?:has|have|had|is|was|can|sold|read)\\b)|,? but |\\. |; ", st):
            if re.search('\\d', st[起:mm.start()]) or re.search(_倍跡, st[起:mm.start()]):
                子們.append(st[起:mm.start()])
                起 = mm.end()
        子們.append(st[起:])
        for 子 in 子們:
            if not 子.strip():
                continue
            if not re.search('\\d', 子) and (not re.search(_倍跡, 子)):
                if re.search('(?i)\\b(?:times|more|less|fewer|than|tied?|ties|draws?|drawn)\\b', 子):
                    return None
                continue
            if not _讀子句(子, 表):
                return None
    if not 表.式 or not 表.提:
        return None
    if os.environ.get('讀英文三十三物名') not in ('0', 'false', 'False') and re.search('(?i)\\bthe number of [a-z ]+? (?:both|all|the two|the three) [a-z]+ (?:have|had|has|own|owned)\\b', 陳):
        return None
    if any((種 == '品項' for _, 種 in 表.提)):
        for i, 詞 in 表.改.items():
            表.提[i] = (詞, '品項')
        表.單 = []
    if len({x for x in 表.單 if x}) > 1:
        return None
    關名 = {_單數(w) for g in re.findall("\\b(?:[Aa]s (?:many|much)|the number of) ([a-z]+(?: [a-z]+)?)\\b(?!')", 陳) for w in g.split()} - {'time', 'money', 'on', 'in', 'at', 'as', 'that', 'the', 'for', 'to', 'from', 'with', 'a', 'an', 'each', 'per', 'every', 'of', 'his', 'her', 'their', 'she', 'he', 'they', 'it', 'this', 'last', 'next', 'yesterday', 'today', 'during', 'and', 'but'}
    已單 = {x for x in 表.單 if x and x != '$'}
    已詞 = {_單數(w) for g in re.findall('(?i)\\d+(?:\\.\\d+)? ((?:[a-z]+ ?){1,3})', 陳) for w in g.lower().split()}
    if 關名 and 已單 and (not 關名 & (已單 | 已詞)):
        return None
    mu = re.search('(?i)\\bin (feet|foot|inch(?:es)?|yards?|meters?|centimeters?|cm|km|kilometers?|miles?|hours?|minutes?|seconds?|days?|weeks?|months?|years?|dollars?|cents?|pounds?|ounces?|kg|kilograms?|grams?|liters?|gallons?|quarts?|cups?|dozens?)\\b', 問)
    if mu and (not re.search(f'(?i)\\b{mu.group(1)[:3]}', 陳)) and (not re.match('(?i) per\\b', 問[mu.end():])):
        return None
    種們 = {種 for _, 種 in 表.提}
    if ('時段' in 種們 or '品項' in 種們) and len(種們) > 1:
        return None
    r = _歸(表)
    if r[0] is None:
        return None
    物, 號, 共 = r
    sp = _sp()
    var = [sp.Symbol('v%d' % i) for i in range(len(物))]
    eqs = []
    過 = []
    名 = [' '.join(sorted(o)) for o in 物]
    已知物 = set()
    for l, e in 表.式:
        if e[0] == '和全':
            eqs.append(sp.Eq(sum(var), _R(e[1])))
            過.append(f"合計：{' + '.join(名)} = {e[1]}")
            continue
        L = var[號[l]]
        if e[0] == '值':
            已知物.add(號[l])
            eqs.append(sp.Eq(L, _R(e[1])))
            過.append(f'已知：{名[號[l]]} ＝ {e[1]}')
        elif e[0] == '倍':
            _, k, rr, 差 = e
            if 號[rr] == 號[l]:
                return None
            eqs.append(sp.Eq(L, _R(k) * var[號[rr]] + _R(差)))
            ks = '' if k == 1 else f'{k}×'
            ds = '' if 差 == 0 else f'＋{差}' if 差 > 0 else f'−{-差}'
            過.append(f'關係：{名[號[l]]} = {ks}{名[號[rr]]}{ds}')
        else:
            eqs.append(sp.Eq(sum((var[號[i]] for i in e[1])), _R(e[2])))
            過.append(f"合計：{' + '.join((名[號[i]] for i in e[1]))} = {e[2]}")
    if 宣 is not None and 宣 != len(物):
        return None
    低 = 問.lower()
    mh = re.match('(?i)how many ([a-z]+)', 問)
    if mh and mh.group(1).lower() not in ('more', 'fewer', 'total', 'times', 'does', 'did', 'do', 'are', 'is', 'were', 'was', 'will', 'can') and (not re.search(f'(?i)\\b{_單數(mh.group(1).lower())[:5]}', ' '.join(事))):
        return None
    點 = _問物(問, 物, 共)
    目 = None
    mp = re.search(f'(?i)\\bpay for {_數} ([a-z ]+?)\\?$', 問)
    if mp:
        if len(點) != 1:
            return None
        目 = _R(Fraction(mp.group(1))) * var[點[0]]
        表.用 += 1
        過.append(f'所求：{mp.group(1)} × {名[點[0]]}')
    elif re.search('\\bhow (?:many|much) (?:more|fewer|less)\\b', 低):
        if re.search('\\b(?:than|compared to|compared with)\\b', 低):
            if len(點) != 2:
                return None
            a, b = 點
        elif len(點) == 1 and len(物) == 2:
            a, b = (點[0], 1 - 點[0])
        else:
            return None
        if re.search('\\b(?:fewer|less)\\b', 低):
            a, b = (b, a)
        目 = var[a] - var[b]
        過.append(f'所求：{名[a]} − {名[b]}')
    elif re.search('\\b(?:total|altogether|combined|in all|together|both|in the (?:two|\\d+) [a-z]+|from the [a-z]+ until)\\b', 低):
        mn = re.search('\\bthe (\\d+) [a-z]+s\\b', 低)
        if mn:
            if int(mn.group(1)) != len(物):
                return None
            表.用 += 1
        if len(點) not in (0, len(物)) and (not re.search('\\b(?:both|the two|the \\d+|until)\\b', 低)):
            return None
        if re.search('\\b(?:both|the two)\\b', 低) and len(物) != 2:
            return None
        目 = sum(var)
        過.append('所求：' + ' ＋ '.join(名) + '（全部加總）')
    else:
        if len(點) != 1 or 點[0] in 已知物:
            return None
        目 = var[點[0]]
        過.append(f'所求：{名[點[0]]}')
    if 表.用 != len(A35._數(s)):
        return None
    v = _解一(eqs, 目, var)
    if v is None or v <= 0:
        return None
    if re.search('\\bhow many\\b', 低) and v.denominator != 1:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': ['A1倍數表 關係表：' + '；'.join((f'{名[i]}' for i in range(len(物))))] + 過 + [f'答：{v}']}
_接K詞 = {**_規語.值('運算·倍·字', '倍', 位置='倍數.A1倍數表.接K詞'), 'half': Fraction(1, 2), 'a third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one-third': Fraction(1, 3), 'one-quarter': Fraction(1, 4)}
_接K = '(?:(\\d+(?:\\.\\d+)?) times|(' + '|'.join(sorted(map(re.escape, _接K詞), key=len, reverse=True)) + '))'
_接停 = {'the', 'a', 'an', 'he', 'she', 'they', 'it', 'did', 'does', 'do', 'on', 'in', 'at', 'his', 'her', 'their', 'is', 'was', 'are', 'were', 'has', 'had', 'have', 'of', 'for', 'to', 'as', 'that', 'this', 'each', 'one', 'him', 'them'}

def _接k(m, i):
    return Fraction(m.group(i)) if m.group(i) else Fraction(_接K詞[m.group(i + 1).lower()])

def _接數們(s):
    return [(m.group(1) or '', Fraction(m.group(2)), m.end()) for m in re.finditer('(\\$)?(?<![\\w.])(\\d+(?:\\.\\d+)?)(?![\\d.])', s)]

def _接單位(s, end):
    m = re.match(' ([a-z]+(?: [a-z]+)?)', s[end:])
    out = []
    for x in m.group(1).split() if m else []:
        if x in ('each', 'per', 'and', 'a', 'an', 'the', 'on', 'in', 'for', 'to', 'of', 'every', 'at'):
            break
        out.append(x)
    return ' '.join(out)

def _接字(n):
    n = Fraction(n)
    return str(n.numerator) if n.denominator == 1 else str(float(n))

def 倍數改寫(q):
    try:
        import 英文拆接 as EJ
        t = EJ.數字詞(q)
    except Exception:
        t = q
    t = re.sub('\\s+', ' ', t).strip()
    過 = []
    for _ in range(4):
        句 = [s for s in 題文正規.切句(t, '舊') if s]
        改 = False
        for i, s in enumerate(句):
            m = re.fullmatch('(?P<S>[A-Z][a-z]+) (?P<v>earns|makes|gets|saves|charges|weighs|reads|runs|walks|swims|eats|sells|collects) ' + _接K + ' (?:what|as much as|as many as) (?P<T>[A-Z][a-z]+)(?: does| did| do)?\\.', s)
            if m and m.group('S') != m.group('T') and (m.group('S') not in _停名) and (m.group('T') not in _停名) and ('--不要A1倍數表七十' not in sys.argv):
                k = _接k(m, 3)
                候 = []
                for j, s2 in enumerate(句):
                    if j == i:
                        continue
                    for mt in re.finditer('(?:\\b[Ii]f )?\\b' + m.group('T') + ' ' + m.group('v') + ' (\\$?)(\\d+(?:\\.\\d+)?)((?: [a-z]+){0,3})(?=[,.?])', s2):
                        候.append((j, mt))
                if len(候) != 1 or len(_接數們(候[0][1].group(0))) != 1:
                    return None
                j, mt = 候[0]
                v = k * Fraction(mt.group(2))
                句[i] = f"{m.group('S')} {m.group('v')} {mt.group(1)}{_接字(v)}{mt.group(3)}."
                過.append(f"倍數：{m.group('S')} ＝ {k}×{m.group('T')} ＝ {k}×{mt.group(1)}{mt.group(2)} ＝ {_接字(v)}（{m.group(0).rstrip('.')}）")
                問句 = 句[-1]
                if not re.search(f"\\b{m.group('T')}\\b", 問句 if j != len(句) - 1 else 問句[mt.end():]):
                    s2 = 句[j]
                    if mt.group(0).lower().startswith('if ') and s2[mt.end():].startswith(', '):
                        rest = s2[mt.end() + 2:]
                        句[j] = s2[:mt.start()] + rest[:1].upper() + rest[1:]
                    elif mt.start() == 0 and s2[mt.end():] in ('.', '!'):
                        句[j] = ''
                改 = True
                break
            m = re.fullmatch('(?i)this is (?:exactly |just )?' + _接K + '(?: times)? the number of ([a-z]+(?: [a-z]+)?) (he|she|they) ([a-z]+)\\.', s)
            if m and i > 0:
                ns = _接數們(句[i - 1])
                if len(ns) != 1:
                    return None
                k = _接k(m, 1)
                v = ns[0][1] / k
                句[i] = f'{m.group(4).capitalize()} {m.group(5)} {_接字(v)} {m.group(3)}.'
                過.append(f'倍數：{m.group(3)} ＝ {_接字(ns[0][1])}÷{k} ＝ {_接字(v)}')
                改 = True
                break
            for m in re.finditer('(?i)\\b' + _接K + ' as (?:much|many)(?P<x>(?: [a-z]+){0,2}?)(?P<ref> as [^,.?;]+?)?(?=[,.?;]| which\\b| that\\b| and\\b| each\\b)', s):
                k = _接k(m, 1)
                if m.group('ref'):
                    鍵 = [w for w in re.findall('[a-z]+', m.group('ref').lower())[1:] if w not in _接停]
                    if not 鍵:
                        return None
                    候 = []
                    for j, s2 in enumerate(句):
                        for 段 in re.split(',? and |, but |; |, (?=if\\b)', s2 if j != i else s2[:m.start()]):
                            if all((re.search(f'\\b{w}', 段.lower()) for w in 鍵)) and len(_接數們(段)) == 1:
                                if j != i and _送出量47(段, s):
                                    continue
                                前段 = s2[:s2.find(段)]
                                if re.search('(?i)\\band $', 前段) and (not _接數們(前段)):
                                    return None
                                候.append((j == i, 段, j))
                    if len(候) > 1 and sum((x[0] for x in 候)) == 1:
                        候 = [x for x in 候 if x[0]]
                    if len(候) != 1:
                        return None
                    ref = 候[0][1]
                    if re.search('(?i)\\bcost (?:her|him|them|me|us)\\b', m.group('ref')) and '--不要A1倍數表七十二' not in sys.argv:
                        mc = re.fullmatch('(?i)the ((?:[a-z]+ ){0,2}[a-z]+) costs? (\\$?\\d+(?:\\.\\d+)?(?: dollars?)?)\\.?', 候[0][1].strip())
                        if mc:
                            ms = re.match('([A-Z][a-z]+) ', s)
                            if not ms or ms.group(1) in _停名 or 候[0][0] or (候[0][1].strip().rstrip('.') != 句[候[0][2]].strip().rstrip('.')):
                                return None
                            物 = mc.group(1).lower()
                            if any((re.search(f'(?i)\\b(?:buy|buys|bought|purchas\\w*|pays?|paid)\\b[^.?!]*\\b{re.escape(物.split()[-1])}', x) for jj, x in enumerate(句) if jj != 候[0][2])):
                                return None
                            句[候[0][2]] = f'{ms.group(1)} spent {mc.group(2)} on the {物}.'
                            過.append(f'倍數參照：{候[0][1].strip()} ＋ cost {ms.group(1)} → {句[候[0][2]]}（付了這筆錢）')
                else:
                    ref = s[:m.start()]
                    if not _接數們(ref) and i > 0:
                        ref = 句[i - 1]
                ns = _接數們(ref)
                if len(ns) != 1:
                    return None
                if re.match(' (?:an?|per) (?:hour|day|week|month|minute)', s[m.end():]):
                    return None
                錢, n, end = ns[0]
                if re.search('(?i)\\b(?:more|less|fewer|than|times|twice|thrice|half|total|together|combined|altogether|in all|both)\\b', ref):
                    return None
                if re.search('(?i)\\band\\b', ref[:end]):
                    return None
                參單 = _接單位(ref, end)
                if re.match('(?i)(?:dozens?|scores?|pairs?|packs?|boxes|box|bags?|cases?|crates?|cartons?)\\b', 參單):
                    return None
                if re.search('(?i)\\bwhile\\b', s):
                    return None
                _時字 = '\\b(yesterday|today|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|morning|afternoon|evening|night)\\b'
                問時 = set(re.findall(_時字, 句[-1].lower()))
                本時 = set(re.findall(_時字, s.lower()))
                if 問時 & set(re.findall('[a-z]+', ref.lower())) and 本時 and (not 問時 & 本時):
                    return None
                if m.group('x').strip() and 參單 and (not {_單數(w) for w in m.group('x').lower().split()} & {_單數(w) for w in 參單.lower().split()}):
                    return None
                單 = m.group('x').strip() or 參單
                v = k * n
                句[i] = s[:m.start()] + f'{錢}{_接字(v)}' + (f' {單}' if 單 and (not 錢) else '') + s[m.end():]
                過.append(f"倍數：{單 or '錢'} ＝ {k}×{_接字(n)} ＝ {_接字(v)}（{m.group(0)}）")
                改 = True
                break
            if 改:
                break
        if not 改:
            break
        t = ' '.join((x for x in 句 if x))
    if not 過:
        return None
    if re.search('(?i)\\bcents?\\b', t):
        return None
    if re.search('(?i)\\bas (?:many|much)\\b|\\btimes\\b|\\btwice\\b|\\bthrice\\b|\\bhalf\\b|\\bdouble|\\btriple', t):
        return None
    return (t, 過)

def 倍數接比率(q):
    x = 倍數改寫(q)
    if not x:
        return None
    t, 過 = x
    import 英文讀解_比率表 as B
    r = B.試(t)
    if not r:
        return None
    r = dict(r)
    r['過程'] = [f'A1倍數表 改寫後交比率表：{t}'] + 過 + list(r.get('過程') or [])
    return r
_讀中 = []
_送出動 = 'gives?|gave|given|giving|sends?|sent|lends?|lent|loses?|lost|spends?|spent|sells?|sold|eats?|ate|eaten|donates?|donated|hands?|handed|pass(?:es)?|passed|throws?|threw|thrown|drops?|dropped|uses?|used|parts? with|parted with|gives? away|gave away|takes? away|took away|shares?|shared|trades?|traded|returns?|returned|pays?|paid|breaks?|broke|broken'

def _送出量47(段, 倍句):
    if __import__('引擎請求開關').取('讀英文四七倍數送出') in (False, 0, '0', 'false'):
        return False
    if not re.search(f'(?i)\\b(?:{_送出動})\\b', 段):
        return False
    return not re.search(f'(?i)\\b(?:{_送出動})\\b', 倍句)

def 倍數接讀解(q):
    if _讀中:
        return None
    x = 倍數改寫(q)
    if not x:
        return None
    t, 過 = x
    import 英文讀解 as ER
    _讀中.append(1)
    try:
        r = ER.解(t)
    finally:
        _讀中.pop()
    if not r or r.get('status') != 'ok' or r.get('推測') or (r.get('value') is None):
        return None
    try:
        if Fraction(str(r['value'])) <= 0:
            return None
    except Exception:
        return None
    r = dict(r)
    r['過程'] = [f'A1倍數表 改寫後交英文讀解：{t}'] + 過 + list(r.get('過程') or [])
    return r
_組K = '(?:(\\d+(?:\\.\\d+)?) times|(' + '|'.join(sorted(map(re.escape, _接K詞), key=len, reverse=True)) + '))'
_組量 = '(\\d+(?:\\.\\d+)?|an?|one|each|the|every)'
_組名 = '((?:[a-z]+ ){0,3}?[a-z]+?)'

def _組n(x):
    return Fraction(1) if x.lower() in ('a', 'an', 'one', 'each', 'the', 'every') else Fraction(x)

def _組件(片):
    ws = [w for w in re.findall('[a-z]+', 片.lower()) if w not in ('of', 'pair', 'pairs')] or re.findall('[a-z]+', 片.lower())
    if not ws:
        return None
    return (_單數(ws[-1]), frozenset(ws[:-1]))

def _組表(旁, 名, 單, eqs, var, 組, 剩):
    if len(單) != 1:
        return None
    u = next(iter(單))
    碼 = {var[i]: ('格', f'物{i + 1}', '屬1') for i in range(len(var))}
    關 = [旁.關係行(e.lhs - e.rhs, 碼, 't0', '屬1', 先=next(iter(e.lhs.free_symbols), None)) for e in eqs]
    if any((r is None or r[0] != '行' for r in 關)):
        return None
    import 事實表句型 as 句
    return 句.組成合計表('A1倍數表 倍數組合（樣板旁路，求解前吐表）', 名, ['dollar' if u == '$' else u], 組, 關係行=[r[1] for r in 關], 剩=剩, 每件需要=u != '$')
_組時 = '(?:seconds?|minutes?|hours?|days?|weeks?)'
_組單時 = re.compile(f'(?i)\\bcan [a-z]+ (?:a|an|one) [a-z]+(?: [a-z]+)? in \\d+(?:\\.\\d+)? {_組時}\\b')

def 種類屬性時開():
    return os.environ.get('種類屬性時', '1') not in ('0', 'false', 'False')

def _組模擬(名, 單, eqs, var, 組):
    import 事實旁路 as 旁
    import 事實表句型 as 句
    try:
        return 句.模擬值(_組表(旁, 名, 單, eqs, var, 組, None))
    except Exception:
        return None

def 倍數組合(q):
    單時 = 種類屬性時開() and bool(_組單時.search(q))
    if not 單時 and (not re.search('(?i)\\b(?:times|twice|double|triple|thrice|half|third|quarter)\\b|\\bas much as\\b', q)):
        return None
    try:
        import 英文拆接 as EJ
        t = EJ.數字詞(q)
    except Exception:
        t = q
    t = re.sub('\\s+', ' ', t).strip()
    if not 單時 and (not re.search(f'(?i)\\b{_接K}\\b|\\bas much as\\b', t)):
        return None
    if re.search('(?i)%|\\bpercent|\\bdiscount|\\btax\\b|\\btip\\b|\\boff\\b|\\bper\\b|\\ba (?:day|week|month|year|hour|minute)\\b|\\bcents?\\b|\\bevery\\b|\\bdozen|\\bmore than\\b|\\bless than\\b|\\bfewer\\b', t):
        return None
    句 = [s for s in 題文正規.切句(t, '舊') if s]
    if len(句) < 2 or not 句[-1].endswith('?'):
        return None
    問 = 句[-1]
    件 = []
    式 = []
    用 = [0]
    單 = set()
    前 = [None]

    def 號(片):
        k = _組件(片)
        if k is None:
            return None
        for i, (h, m) in enumerate(件):
            if h == k[0]:
                if m == k[1] or m <= k[1] or k[1] <= m:
                    return i
                return -1
        件.append(k)
        return len(件) - 1

    def 讀(子):
        子 = 子.strip(' ,.')
        子 = re.sub('(?i)^(?:in|at) (?:a|an|the) [a-z]+(?: [a-z]+)?, ', '', 子)
        子 = re.sub('(?i)^(?:and|but|while) ', '', 子)
        m = re.fullmatch(f'(?i){_組量} {_組名} (?:costs?|is|are|was|were|sells? for|sold for|is priced at|are priced at)? ?\\$(\\d+(?:\\.\\d+)?)(?: each| apiece)?', 子)
        if m:
            i = 號(m.group(2))
            if i is None or i < 0:
                return False
            n = _組n(m.group(1))
            用[0] += m.group(1)[0].isdigit() + 1
            式.append(([(n, i)], Fraction(m.group(3))))
            單.add('$')
            前[0] = i
            return True
        m = re.fullmatch(f'(?i){_組量} {_組名} (?:costs?|cost|is|are|was|were)(?: {_組K})? as much as {_組量} {_組名}', 子)
        if m:
            i, j = (號(m.group(2)), 號(m.group(6)))
            if i is None or j is None or i < 0 or (j < 0) or (i == j):
                return False
            k = Fraction(1) if not (m.group(3) or m.group(4)) else Fraction(m.group(3)) if m.group(3) else Fraction(_接K詞[m.group(4).lower()])
            用[0] += m.group(1)[0].isdigit() + m.group(5)[0].isdigit() + bool(m.group(3))
            式.append(([(_組n(m.group(1)), i)], [(k * _組n(m.group(5)), j)]))
            前[0] = i
            return True
        m = re.fullmatch(f'(?i){_組量} {_組名} (?:costs? |is |are )?{_組K} as much', 子)
        if m and 前[0] is not None:
            i = 號(m.group(2))
            if i is None or i < 0 or i == 前[0] or m.group(1)[0].isdigit():
                return False
            k = Fraction(m.group(3)) if m.group(3) else Fraction(_接K詞[m.group(4).lower()])
            用[0] += bool(m.group(3))
            式.append(([(Fraction(1), i)], [(k, 前[0])]))
            前[0] = i
            return True
        m = re.fullmatch(f'(?i)(?:it )?(?:takes|requires|needs) (\\d+) ([a-z]+) to ([a-z]+) {_組量} {_組名}', 子)
        if m:
            i = 號(m.group(5))
            if i is None or i < 0:
                return False
            用[0] += 1 + m.group(4)[0].isdigit()
            式.append(([(_組n(m.group(4)), i)], Fraction(m.group(1))))
            單.add(_單數(m.group(2).lower()))
            前[0] = i
            return True
        m = re.fullmatch(f'(?i)(?:it takes )?{_組K} as many ([a-z]+) to ([a-z]+) {_組量} {_組名}', 子)
        if m and 前[0] is not None:
            i = 號(m.group(6))
            if i is None or i < 0 or i == 前[0] or m.group(5)[0].isdigit() or (_單數(m.group(3).lower()) not in 單):
                return False
            k = Fraction(m.group(1)) if m.group(1) else Fraction(_接K詞[m.group(2).lower()])
            用[0] += bool(m.group(1))
            式.append(([(Fraction(1), i)], [(k, 前[0])]))
            前[0] = i
            return True
        if 單時:
            m = re.fullmatch(f'(?i)(?:[A-Z][a-z]+|he|she|they|it) can ([a-z]+) {_組量} {_組名} in (\\d+(?:\\.\\d+)?) ({_組時})', 子)
            m2 = None if m else re.fullmatch(f'(?i){_組量} {_組名} in (\\d+(?:\\.\\d+)?) ({_組時})', 子)
            if m2 and 前[0] is not None and 動[0]:
                m = m2
            if m:
                g = m.groups()[-4:] if m is not m2 else m.groups()
                i = 號(g[1])
                if i is None or i < 0 or g[0][0].isdigit():
                    return False
                if m is not m2:
                    動[0] = m.group(1).lower()
                用[0] += 1
                式.append(([(_組n(g[0]), i)], Fraction(g[2])))
                單.add(_單數(g[3].lower()))
                前[0] = i
                return True
        return False
    動 = [None]
    for s in 句[:-1]:
        s = s.strip().rstrip('.!')
        s = re.sub('(?i)^(?:in|at) (?:a|an|the) [a-z]+(?: [a-z]+)?, ', '', s)
        for 子 in re.split(',? and (?=(?:it takes |twice |\\d|an? |one ))|, (?=an? )|; ', s):
            if not 子.strip():
                continue
            if not 讀(子):
                return None
    if not 式 or len(單) != 1:
        return None
    低 = 問.lower()
    if re.search('\\b(?:each|per|average|more|difference|left over|except|without|not)\\b', 低):
        return None
    m = re.search(f'(?i)\\b(?:buy|buys|bought|purchase|cost(?: of)?|for|to [a-z]+|lift|get) ((?:{_組量} {_組名}, )*{_組量} {_組名},? and {_組量} {_組名})(?=[,?])', 問)
    if not m:
        return None
    組 = []
    for p in re.split(',? and |, ', m.group(1)):
        mm = re.fullmatch(f'(?i){_組量} {_組名}', p.strip())
        if not mm:
            return None
        i = 號(mm.group(2))
        if i is None or i < 0 or i >= len(件) or any((i == x[1] for x in 組)):
            return None
        組.append((_組n(mm.group(1)), i))
        用[0] += mm.group(1)[0].isdigit()
    if len(件) > len({i for _, i in 組}) and len(件) - len({i for _, i in 組}) > 0:
        pass
    剩 = None
    mv = re.search('\\$(\\d+(?:\\.\\d+)?)', 問)
    if mv:
        if not re.search('\\b(?:left|remain\\w*|change|back)\\b', 低) or len(re.findall('\\$\\d', 問)) != 1:
            return None
        剩 = Fraction(mv.group(1))
        用[0] += 1
        if '$' not in 單:
            return None
    elif re.search('\\b(?:left|remain\\w*|change|back)\\b', 低):
        return None
    if re.match('(?i)how much\\b', 問.split(', ')[-1] if ', how' in 問.lower() else 問):
        if '$' not in 單:
            return None
    elif 單時 and re.match('(?i)how long\\b', 問) and (單 <= {'second', 'minute', 'hour', 'day', 'week'}):
        pass
    else:
        mh = re.search('(?i)\\bhow many ([a-z]+)', 問)
        if not mh or _單數(mh.group(1).lower()) not in 單:
            return None
    if 動[0] and (not re.search(f'(?i)\\b{re.escape(動[0])}\\b', 問)):
        return None
    if 用[0] != len(A35._數(t)):
        return None
    sp = _sp()
    var = [sp.Symbol('w%d' % i) for i in range(len(件))]
    eqs = []
    過 = []
    名 = [' '.join(sorted(m)) + (' ' if m else '') + h for h, m in 件]
    for L, R in 式:
        左 = sum((_R(c) * var[i] for c, i in L))
        右 = _R(R) if isinstance(R, Fraction) else sum((_R(c) * var[i] for c, i in R))
        eqs.append(sp.Eq(左, 右))
        ls = ' + '.join((f"{('' if c == 1 else f'{c}×')}{名[i]}" for c, i in L))
        rs = str(R) if isinstance(R, Fraction) else ' + '.join((f"{('' if c == 1 else f'{c}×')}{名[i]}" for c, i in R))
        過.append(f'關係：{ls} ＝ {rs}')
    if os.environ.get('種類屬性', '1') != '0':
        A36._旁(q, 'A1倍數表:倍數組合', lambda 旁: _組表(旁, 名, 單, eqs, var, 組, 剩))
    v = _組模擬(名, 單, eqs, var, 組)
    if v is None or v <= 0:
        return None
    過.append('組合：' + ' ＋ '.join((f'{c}×{名[i]}' for c, i in 組)) + f' ＝ {v}')
    if 剩 is not None:
        v = 剩 - v
        if v < 0:
            return None
        過.append(f'剩：{剩} − 組合 ＝ {v}')
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': ['A1倍數表 倍數組合：' + '；'.join(名)] + 過 + [f'答：{v}']}
_帳流入 = 'found|finds|bought|buys|purchased|purchases|received|receives|got|gets|earned|earns|collected|collects|picked|picks|won|wins|baked|bakes|made|makes'
_帳流出 = 'gave|gives|sold|sells|lost|loses|spent|spends|ate|eats|donated|donates|used|uses|paid|pays|invested|invests'
_帳給入 = 'gave|gives|sent|sends|handed|hands|bought|buys|brought|brings'
_帳拿走 = 'took|takes|stole|steals|ate|eats|chewed up|chews up|destroyed|destroys'
_帳倍變 = {'doubles': 2, 'doubled': 2, 'triples': 3, 'tripled': 3, 'quadruples': 4, 'quadrupled': 4}
_帳原形 = {'lost': 'lose', 'loses': 'lose', 'gave': 'give', 'gives': 'give', 'received': 'give', 'receives': 'give', 'sent': 'send', 'sends': 'send', 'bought': 'buy', 'buys': 'buy', 'sold': 'sell', 'sells': 'sell', 'spent': 'spend', 'spends': 'spend', 'cost': 'spend', 'costs': 'spend', 'found': 'find', 'finds': 'find', 'ate': 'eat', 'eats': 'eat', 'took': 'take', 'takes': 'take', 'picked': 'pick', 'picks': 'pick', 'collected': 'collect', 'collects': 'collect', 'got': 'get', 'gets': 'get', 'earned': 'earn', 'earns': 'earn', 'made': 'make', 'makes': 'make', 'baked': 'bake', 'bakes': 'bake'}
_帳停 = {'the', 'a', 'an', 'of', 'she', 'he', 'they', 'her', 'his', 'him', 'them', 'their', 'it', 'that', 'did', 'does', 'do', 'had', 'has', 'have', 'was', 'is', 'at', 'on', 'in', 'to', 'for', 'from', 'with', 'as', 'many', 'much', 'number', 'amount', 'what', 'own', 'own', 's', 'i', 'me', 'my', 'times', 'twice', 'half'}
_帳時 = '(?:on (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)|(?:at|in|during|after|by) (?:the )?(?:breakfast|lunch|lunchtime|dinner|morning|afternoon|evening|night)|(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday) (?:morning|afternoon|evening|night)|later that day|over the year|then|afterward|afterwards|later|finally|next)'

def _帳頭(np):
    w = [x for x in re.findall('[a-z]+', np.lower()) if x not in ('more', 'new', 'another', 'extra', 'of', 'the')]
    if not w:
        return None
    if ' of ' in np.lower() and re.match('(?i)\\s*(?:cans?|bags?|boxes|box|bottles?|pieces?|packs?|jars?|cups?)\\b', np):
        return _單數(re.match('(?i)\\s*([a-z]+)', np).group(1))
    return _單數(w[-1])

def _帳k(字):
    字 = 字.lower().strip()
    if re.fullmatch('\\d+(?:\\.\\d+)?', 字):
        return Fraction(字)
    if re.fullmatch('\\d+/\\d+', 字):
        return Fraction(字)
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) times', 字)
    if m:
        return Fraction(m.group(1))
    return _K詞.get(字) or _接K詞.get(字)
_帳K字 = '(?:\\d+(?:\\.\\d+)? times|\\d+/\\d+|' + '|'.join(sorted(map(re.escape, set(_K詞) | set(_接K詞)), key=len, reverse=True)) + ')'

def 倍數接帳本(q):
    if '--不要A1倍數表七十一' in sys.argv:
        return None
    t = 正規(re.sub('\\s+', ' ', q).strip())
    t = re.sub('(?i)\\b(\\d+) dozen\\b', lambda m: str(int(m.group(1)) * 12), t)
    t = re.sub('(\\d),(\\d{3})\\b', '\\1\\2', t)
    if re.search(f'(?i)%|\\bpercent|\\bcents?\\b|\\beach\\b|\\bper\\b|\\bevery\\b|\\bthan\\b(?! {_帳K字} (?:their|his|her) current\\b)', t):
        return None
    句 = [s.strip() for s in 題文正規.切句(t, '舊') if s.strip()]
    if len(句) < 2 or not (句[-1].endswith('?') or re.match('(?i)(?:if .+?, )?calculate the total number of [a-z]+ in .+ now\\.$', 句[-1])):
        return None
    問 = 句[-1]
    陳 = 句[:-1]
    mi = re.match('(?i)^(if .+?), ((?:how|what|calculate).+)$', 問)
    if mi:
        陳.append(mi.group(1) + '.')
        問 = mi.group(2)
    問 = 問[0].upper() + 問[1:]
    差 = False
    物 = None
    主名 = None
    m = re.fullmatch('(?i)how (?:many|much) (?P<x>(?:[a-z]+ ){0,3}?[a-z]+?)?\\s*(?:(?:are|is) left with (?:him|her|them)|(?:does|did|do|will|would) (?P<s>[A-Z][a-z]+|he|she|they) (?:now )?(?:have|has)(?: left| now| in the end| at the end| left now| for the [a-z]+)?(?: (?:left )?after [a-z ]+)?|did (?P<s2>[A-Z][a-z]+|he|she|they) end (?:the day|up) with)\\?', 問)
    if m:
        物 = m.group('x')
        主名 = m.group('s') or m.group('s2')
    else:
        m = re.fullmatch('(?i)how much profit would (?P<s>[A-Z][a-z]+|he|she|they) make(?: (?:by )?selling (?:it|them))?\\?', 問)
        if m:
            差, 物, 主名 = (True, 'money', m.group('s'))
        else:
            m = re.fullmatch('(?i)how many additional (?P<x>[a-z]+) do (?P<s>they|[A-Z][a-z]+) need\\?', 問)
            if m:
                差, 物, 主名 = (True, m.group('x'), m.group('s'))
            else:
                m = re.fullmatch('(?i)(?:calculate|what is|find) the total number of (?P<x>[a-z]+) in (?:the )?[a-z]+(?: [A-Z][a-z]+)? now[.?]', 問)
                if not m:
                    return None
                物 = m.group('x')
    錢 = 物 is None and 問.lower().startswith('how much') or (物 or '').lower() in ('money', 'dollars', 'dollar')
    if 物 is None and (not 錢) and (not 問.lower().startswith('how many')):
        return None
    物頭 = 'dollar' if 錢 else _帳頭(物) if 物 else None
    _帳同[0] = None if 錢 else 物
    首 = re.match("([A-Z][a-z]+)(?:'s)? ", 陳[0])
    主 = 主名 if 主名 and 主名[0].isupper() and (主名.lower() not in ('he', 'she', 'they')) else 首.group(1) if 首 else None
    if not 主 or 主 in _停名:
        主 = 'Zzq'
    主l = 主.lower()
    主RX = f'(?:{主}|he|she|they|him|her|them)'
    行 = []
    事 = []
    起 = None
    過 = []

    def 量(文, 動):
        文 = 文.strip()
        文 = re.sub('(?i)^(?:(?:his|her|their) (?:own )?collection of|a (?:new )?(?:bag|box|pack|jar) (?:with|of)|another|an extra|a further)\\s+', '', 文)
        文 = re.sub("(?i)\\s+(?:between [a-z' ]+(?: and [A-Za-z' ]+)?|to (?:her|his|their) (?:best )?[a-z]+(?: [A-Z][a-z]+)?|to [A-Z][a-z]+|as a gift)$", '', 文)
        文 = re.sub('(?i)\\s+(?:to|from|at|on|in|into|for|while|between|during|as a gift)\\b(?! (?:she|he|they|her|him|the [a-z]+ (?:she|he)) ).*$', '', 文) if not re.search('(?i)\\b(?:times|twice|thrice|half|that amount|the number|the amount|as much)\\b', 文) else 文
        mt = re.fullmatch(f'(?i)(?:(\\d+(?:\\.\\d+)?) plus )?({_帳K字}) the number of ([a-z]+) (?:{主}|she|he|they) (?:had|has) (?:before|at first|originally|to start)', 文)
        if mt:
            k = _帳k(mt.group(2))
            if k is None or (物頭 and (not 錢) and (_帳頭(mt.group(3)) != 物頭)):
                return None
            式 = f'mul({k}, have(主, {物頭}, ?, start))'
            return ('式', f'add({mt.group(1)}, {式})' if mt.group(1) else 式, (1 if mt.group(1) else 0) + (1 if re.match('\\d', mt.group(2)) else 0))
        mt = re.fullmatch(f'(?i)({_帳K字}) that(?: amount| many| much)?(?: of ([a-z]+(?: [a-z]+)?))?', 文)
        if mt:
            k = _帳k(mt.group(1))
            if k is None or (mt.group(2) and 物頭 and (not 錢) and (_帳頭(mt.group(2)) != 物頭) and (not _同物(mt.group(2)))):
                return None
            候 = [e for e in 事 if e[3] is not None][-1:]
            if not 候:
                return None
            return ('數', k * 候[0][3], 1 if re.match('\\d', mt.group(1)) else 0)
        m = re.fullmatch('(?i)\\$?(\\d+(?:\\.\\d+)?)(?: more)?(?: ([a-z]+(?: [a-z]+){0,3}))?', 文)
        if m:
            if m.group(2) and 物頭 and (not 錢) and (_帳頭(m.group(2)) != 物頭) and (not _同物(m.group(2))):
                return None
            return ('數', Fraction(m.group(1)), 1)
        m = re.fullmatch(f'(?i)({_帳K字}) (?:of )?(?:(?:her|his|their|the) (?:remaining )?([a-z]+(?: [a-z]+)?)|what (?:is|was) left|the remaining(?: [a-z]+)?|the rest|the amount(?: of ([a-z]+(?: [a-z]+)?))? (?:she|he|they) (?:had|has) left)', 文)
        if m:
            k = _帳k(m.group(1))
            n名 = m.group(2) or m.group(3)
            if k is None or (not 0 < k < 1 and (not m.group(3))):
                return None
            if n名 and 物頭 and (not 錢) and (_帳頭(n名) != 物頭) and (not _同物(n名)):
                return None
            return ('餘', k, 1 if re.match('\\d', m.group(1)) else 0)
        m = re.fullmatch(f'(?i)({_帳K字})(?: (?:as many|as much)(?: ([a-z]+(?: [a-z]+)?))? as| the (?:number|amount)(?: of ([a-z]+(?: [a-z]+)?))?(?: that)?) (.+)', 文)
        if not m:
            return None
        k = _帳k(m.group(1))
        n名 = m.group(2) or m.group(3)
        if k is None:
            return None
        if n名 and 物頭 and (not 錢) and (_帳頭(n名) != 物頭) and (not _同物(n名)):
            return None
        參 = m.group(4) or ''
        if True:
            if re.search('(?i)\\b(?:has|have|had)\\b(?! (?:lost|given|sold|spent|received|found|bought))', 參) or re.search(f'(?i)\\b{_帳K字}\\b', 參):
                return None
            字 = [w for w in re.findall('[a-z]+', 參.lower()) if w not in _帳停 and w != 主l]
            動字 = [w for w in 字 if w in _帳原形]
            名字 = [w for w in 字 if w not in _帳原形]
            if len(動字) > 1:
                return None
            候 = []
            for e in 事:
                if e[3] is None:
                    continue
                文e = (e[1] + ' ' + e[2]).lower()
                if 動字 and _帳原形[動字[0]] != e[0] and (not {_帳原形[動字[0]], e[0]} <= {'give', 'send'}):
                    continue
                if 動字 and 動字[0] in ('received', 'receives') and (e[0] not in ('give', 'send')):
                    continue
                if all((re.search(f'\\b{re.escape(w[:5])}', 文e) for w in 名字)):
                    候.append(e)
            if not 動字 and (not 名字):
                return None
        if len(候) != 1:
            return None
        return ('數', k * 候[0][3], 1 if re.match('\\d', m.group(1)) else 0)
    動們 = '|'.join((_帳流入, _帳流出, _帳給入, _帳拿走, 'felt|came|comes|went|goes|had|has|realized|discovered|saw|decided|falls|fell'))
    前主 = None
    有倍 = []
    for s in 陳:
        s = _拆層.剩分省略(s.rstrip('.!').strip())
        片 = re.split(",? and then |, then |, but |,? while |; |,? and (?=(?:he|she|they|then)\\b)|,? and (?=(?:[A-Z][a-z]+(?:'s [a-z]+)?|(?:her|his|their) (?:best )?[a-z]+(?: [A-Z][a-z]+)?) (?:also |then )?(?:" + 動們 + ')\\b)|,? and (?=(?:' + 動們 + ')\\b)', s)
        for 子 in 片:
            子 = 子.strip()
            if re.match(f'(?:{動們})\\b', 子) and 前主:
                子 = 前主 + ' ' + 子
            ms = re.match("((?:[A-Z][a-z]+'s [a-z]+|(?:[Hh]er|[Hh]is|[Tt]heir) (?:best )?[a-z]+(?: [A-Z][a-z]+)?|[A-Z][a-z]+|[Ss]he|[Hh]e|[Tt]hey)) ", 子)
            if ms and ms.group(1) not in _停名 | {'Then', 'Later', 'Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'}:
                前主 = ms.group(1)
            時 = ''
            while True:
                mt = re.match(f'(?i)^({_帳時}|sunday morning|on a [a-z-]+ trip[^,]*),?\\s+', 子)
                if not mt:
                    break
                時 += ' ' + mt.group(1)
                子 = 子[mt.end():]
            mt2 = re.search(f'(?i)\\b({_帳時})\\b', 子)
            if mt2:
                時 += ' ' + mt2.group(1)
            子 = re.sub('(?i)^(?:(?:she|he|they|[A-Z][a-z]+) )?(?:afterward |later |then )?(?:realized|discovered|noticed|found out|saw) that ', '', 子)
            子 = re.sub('(?i)^(?:she|he|they) (?:goes|went|came|comes|go) (?:back |by )?(?:to [a-z ]+? )?and ', '', 子)
            子 = re.sub('(?i)^([A-Z][a-z]+) (?:felt bad|came back|comes by|then goes|went back),? and ', '\\1 ', 子)
            子 = re.sub('(?i)^(?:if|then) ', '', 子)
            數們 = re.findall('\\d+(?:\\.\\d+)?(?:/\\d+)?', 子)
            倍有 = re.search(f'(?i)\\b(?:{_帳K字}|doubles?|doubled|triples?|tripled|quadruple[sd]?|increased by)\\b', 子)
            if not 數們 and (not 倍有):
                continue
            if 倍有:
                有倍.append(子)
            m = re.fullmatch(f'(?i)(?:there (?:were|was|are) |{主RX} (?:has|had|have|started(?: the day)? with|starts with|was given|received) )(?:a (?:box|bag|jar|collection) of )?\\$?(\\d+(?:\\.\\d+)?)(?: ([a-z]+(?: [a-z]+){{0,3}}?))?(?: (?:left )?(?:in|on|at|that|as|for|under|of)\\b.*| left| initially| at the start| at first| to start| originally)?', 子)
            if m and 起 is None and (not 事) and (not re.search('(?i)\\b(?:has|had|have)\\b.*\\b(?:lost|given|sold|spent)\\b', 子)):
                if m.group(2) and 物頭 and (not 錢) and (_帳頭(m.group(2)) != 物頭) and (not _同物(m.group(2))):
                    return None
                if len(數們) != 1:
                    return None
                起 = Fraction(m.group(1))
                過.append(f'起點 {起}（{子}）')
                continue
            m = re.fullmatch(f'(?i)(?:{主RX} had|there (?:were|was)) \\$?(\\d+(?:\\.\\d+)?)(?: ([a-z]+(?: [a-z]+)?))? (?:at the start|at first|in the beginning|initially|originally|to start)', 子) or re.fullmatch(f"{主}'s ([a-z]+) is (\\d+(?:\\.\\d+)?) [a-z]+ (?:long|tall|high)()", 子)
            if m and m.lastindex == 3 and (m.group(3) == ''):
                if not 物頭 or _帳頭(m.group(1)) != 物頭 or 起 is not None:
                    return None
                起 = Fraction(m.group(2))
                過.append(f'起點 {起}（{子}）')
                continue
            if m and 起 is None:
                if m.group(2) and 物頭 and (not 錢) and (_帳頭(m.group(2)) != 物頭) and (not _同物(m.group(2))):
                    return None
                起 = Fraction(m.group(1))
                過.append(f'起點 {起}（{子}）')
                continue
            m = re.fullmatch("(?i)(?:.*?,? )?(?:which|it|this|that|[a-z]+'s [a-z]+) (?:then )?(doubles|doubled|triples|tripled|quadruples|quadrupled)(?: in value| (?:his|her|its|their) [a-z]+)?", 子)
            if m and len(數們) <= 1:
                前 = 子[:m.start(1)]
                if 數們:
                    mb = re.fullmatch(f'(?i){主RX} (?:buys|bought) (?:a|an) [a-z ]+? for \\$?(\\d+(?:\\.\\d+)?),?(?: which)?(?: then)? ', 前)
                    if not mb or 起 is not None or 事:
                        return None
                    起 = Fraction(mb.group(1))
                    過.append(f'起點 {起}（{前.strip()}）')
                k = _帳倍變[m.group(1).lower()]
                行.append(f"change(主, {物頭 or 'x'}, mul({k - 1}, remaining)).")
                事.append(('mult', 時, 子, None))
                過.append(f'倍數變化：此刻 ×{k}（{m.group(0)}）')
                continue
            m = re.fullmatch(f'(?i)(?:.*? )?has increased by ({_帳K字}) the number (?:initially|originally|at first)(?: in [a-z ]+)?', 子)
            if m and (not 數們[1:]) and (not re.match('\\d', 子[:m.start(1)] or 'x')):
                k = _帳k(m.group(1))
                if k is None:
                    return None
                行.append(f"change(主, {物頭 or 'x'}, mul({k}, have(主, {物頭 or 'x'}, ?, start))).")
                事.append(('mult', 時, 子, None))
                過.append(f'倍數變化：加 起點×{k}（{m.group(0)}）')
                continue
            m = re.fullmatch(f'(?i)(?:.*? )?so that (?:they|{主RX}) will have (\\d+(?:\\.\\d+)?) more than ({_帳K字}) (?:their|his|her) current number(?: of (?:their |his |her )?[a-z]+)?', 子)
            if m:
                k = _帳k(m.group(2))
                if k is None:
                    return None
                行.append(f"change(主, {物頭 or 'x'}, add(mul({k - 1}, remaining), {m.group(1)})).")
                事.append(('mult', 時, 子, None))
                過.append(f'倍數變化：末＝{k}×此刻＋{m.group(1)}（{m.group(0)}）')
                continue
            m = re.fullmatch(f'(?i)(?:they|{主RX}|the [a-z]+) (?:has|have) (\\d+(?:\\.\\d+)?)(?: [a-z]+)? now', 子)
            if m and 起 is None and (not 事) or (m and 起 is None and all((e[0] == 'mult' for e in 事))):
                起 = Fraction(m.group(1))
                過.append(f'起點 {起}（{子}）')
                continue
            m = re.fullmatch(f'(?i)(?:{主RX} )?(?:[a-z ]+? )?(?:a|an|the) ([a-z]+(?: [a-z]+)?) that costs? (?:her|him|them) \\$?(\\d+(?:\\.\\d+)?)', 子)
            if m and 錢 and (len(數們) == 1):
                v = Fraction(m.group(2))
                行.append(f'change(主, dollar, -{v}).')
                事.append(('spend', 時, 子, v))
                過.append(f'流出 −{v}（{子}）')
                continue
            m = re.fullmatch(f"(?i)((?:[A-Z][a-z]+'s [a-z]+|(?:her|his|their) (?:[a-z]+ )?[a-z]+|[A-Z][a-z]+)) (?:also )?({_帳給入}) ({主}|her|him|them) (.+)", 子)
            if m and m.group(1).lower() != 主l and (m.group(1).lower() not in ('she', 'he', 'they')):
                r = 量(m.group(4), m.group(2))
                if not r or r[0] not in ('數', '式') or r[2] != len(數們):
                    return None
                v = r[1]
                行.append(f"change(主, {物頭 or 'x'}, {v}).")
                if r[0] == '式':
                    v = None
                事.append((_帳原形.get(m.group(2).lower(), 'give'), 時, f'{m.group(1)} {m.group(2)} {主}', v))
                過.append(f'流入 +{v}（{子}）')
                continue
            m = re.fullmatch(f"(?i)((?:[A-Z][a-z]+'s [a-z]+|(?:her|his|their) [a-z]+|[A-Z][a-z]+)) (?:had |has )?({_帳拿走}) (\\d+(?:\\.\\d+)?)(?: of the [a-z]+| ([a-z]+(?: [a-z]+){{0,3}}?))?(?: from {主RX})?", 子)
            if m and m.group(1).lower() != 主l and (len(數們) == 1) and re.search(f'(?i)from {主RX}$| of the [a-z]+$', 子):
                if m.group(4) and 物頭 and (not 錢) and (_帳頭(m.group(4)) != 物頭) and (not _同物(m.group(4))):
                    return None
                v = Fraction(m.group(3))
                行.append(f"change(主, {物頭 or 'x'}, -{v}).")
                事.append((_帳原形.get(m.group(2).split()[0].lower(), 'take'), 時, 子, v))
                過.append(f'流出 −{v}（{子}）')
                continue
            m = re.fullmatch(f'(?i)(?:{主RX}) (?:also |then |only |had |has |have |accidentally )*(?:went back and |goes and )?({_帳流入}|{_帳流出}|receives|received)\\b(.*)', 子)
            if not m:
                return None
            動 = m.group(1).lower()
            餘 = m.group(2).strip()
            收 = ''
            mr = re.match('(?i)((?:(?:her|his|their) (?:best )?[a-z]+(?: [A-Z][a-z]+)?|[A-Z][a-z]+)) (?=\\$?\\d|' + _帳K字 + '\\b)', 餘)
            if mr and re.fullmatch(_帳流出, 動):
                收 = mr.group(1)
                餘 = 餘[mr.end():]
            mr2 = re.search('(?i) to ((?:her|his|their) [a-z]+(?: [A-Z][a-z]+)?|[A-Z][a-z]+)\\b', 餘)
            if mr2:
                收 = 收 or mr2.group(1)
            r = 量(餘, 動)
            if not r:
                return None
            出 = bool(re.fullmatch(_帳流出, 動)) and 動 not in ('received', 'receives')
            if r[0] == '餘':
                k = r[1]
                if r[2] != len(數們):
                    return None
                if re.search('(?i)\\bof (?:her|his|their) (?!remaining)', 餘) and any((e[3] is None for e in 事)):
                    return None
                行.append(f"change(主, {物頭 or 'x'}, mul({('-' if 出 else '')}{k}, remaining)).")
                事.append((_帳原形.get(動, 動), 時, f'{子} {收}', None))
                過.append(f"流{('出' if 出 else '入')} {k}×此刻（{子}）")
                continue
            if r[2] != len(數們):
                return None
            v = r[1]
            行.append(f"change(主, {物頭 or 'x'}, {('-' if 出 else '')}{v}).")
            事.append((_帳原形.get(動, 動), 時, f'{子} {收}', v))
            過.append(f"流{('出' if 出 else '入')} {('−' if 出 else '+')}{v}（{子}）")
    if not 行 or 物頭 is None:
        return None
    if not 有倍:
        return None
    if 起 is None and (not re.match('(?i)(?:find|found|bought|buy|collect|pick|bake|make|get|earn|win)', 事[0][0])):
        return None
    物鍵 = 物頭 or 'x'
    卡 = [f'have(主, {物鍵}, {(起 if 起 is not None else 0)}, start).'] + 行 + [f'ask(have(主, {物鍵}, ?, end)).']
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from 分層 import 守恆帳本 as H
    r = H.答(卡)
    if r.get('status') != 'ok':
        return None
    try:
        v = Fraction(str(r['value']))
    except Exception:
        return None
    if 差:
        v = v - (起 or 0)
    if v <= 0 or (not 錢 and v.denominator != 1):
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': [f"A1倍數表 倍數接帳本（守恆帳本卡：{' '.join(卡)}）"] + 過 + ([f'末 − 起 ＝ {v}'] if 差 else []) + [f'答：{v}']}

def _同物(np):
    try:
        import 英文樣板_A1四十七 as A47
        return False if not _帳同[0] else A47._同物(np, _帳同[0])
    except Exception:
        return False
_帳同 = [None]
族們 = (('倍數表', 倍數表), ('倍數接比率', 倍數接比率), ('倍數組合', 倍數組合), ('倍數接讀解', 倍數接讀解), ('倍數接帳本', 倍數接帳本))
觸發詞 = {'倍數表': {'double', 'fourth', 'fourths', 'half', 'quadruple', 'quarter', 'quarters', 'third', 'thirds', 'thrice', 'times', 'triple', 'twice'}}

def 試(q):
    if not 開():
        return None
    for 名, f in 族們:
        if f'--不要A1倍數表{名}' in sys.argv:
            continue
        if 名 in ('倍數組合', '倍數接讀解') and '--不要A1倍數表七十' in sys.argv:
            continue
        try:
            r = f(q)
        except Exception:
            r = None
        if r is not None:
            return (名, r)
    return None
if __name__ == '__main__':
    os.environ['A1倍數表'] = '1'
    for x in sys.argv[1:]:
        if not x.startswith('--'):
            print(試(x))
