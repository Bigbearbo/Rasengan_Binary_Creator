# -*- coding: utf-8 -*-
import collections
import re
import sys
from fractions import Fraction as F
from 分層 import 兩層組式 as Z, 中間量展開 as M, 問句共用 as QC
呼, _切 = (Z.呼, Z._切)
合計說法 = ('in total', 'total', 'altogether', 'all together', 'combined', 'together', 'in all', 'overall', 'sum of', 'both', 'all of them', 'all three', 'all four', 'all five', 'in the end', 'all the')
反向說法 = ('more than', 'less than', 'fewer', 'how much more', 'how many more', 'how much less', 'how many fewer', 'difference', ' left', 'left?', 'remain', 'rest of', 'the rest', 'each', ' per ', 'every', 'average', 'mean', 'percent', '%', 'times as', 'twice', 'half', 'ratio', 'longer', 'shorter', 'older', 'younger', 'faster', 'slower', 'how long', 'how far', 'how fast', 'how old', 'what time', 'what fraction', 'what percentage', 'profit', 'change', 'save', 'saved', 'if ', 'instead', 'lose', 'lost')
_標 = [('缺', '\\b(short|missing|still need|not yet|yet to|still not|need(?:s)? (?:\\w+ )?more|(?:more|additional|extra) (?:\\w+ ){0,3}(?:need|needs|needed|must|have to|has to))\\b'), ('差多', '\\b(how (?:many|much) more|more \\w+ than|more than|difference|compared|additional|extra|longer|older|taller|heavier|further|exceed|exceeds|above|outnumber)\\b'), ('差少', '\\b(how (?:many|much) (?:fewer|less)|fewer|less than|shorter|younger|lighter)\\b'), ('最多', '\\b(most|largest|biggest|highest|greatest)\\b'), ('最少', '\\b(fewest|least|smallest|lowest)\\b'), ('剩', '\\b(left|left over|leftover|remain|remains|remained|remaining|still (?:have|has|had)|uneaten|unused|not (?:being )?(?:eaten|used)|rest of)\\b'), ('找錢', '\\b(change back|get back|in change|of change|as change|change (?:will|does|did|do|would|is|was)|(?:receive|get|gets) (?:\\w+ ){0,2}change|change (?:\\w+ ){0,2}(?:gets?|receives?))\\b'), ('平均', '\\b(average|mean|on average)\\b'), ('每', '\\b(each|per|every|apiece|weekly|daily|monthly|yearly|hourly|one (?:hour|day|week|minute|month|year|night|trip|person)|an? (?:hour|day|week|month|year|night)(?! or))\\b'), ('時長', '\\b(how long|how much (?:longer|shorter)|how (?:much|many) time|amount of time|total time|how many (?:hours|minutes|days|weeks|months|years|seconds)|(?:time|duration) (?:does|will|did|is|was)|duration)\\b'), ('花', '\\b(spend|spends|spent|spending|cost|costs|pay|pays|paid|payment|hand(?:ed|s)? over|price|buy \\w+ (?:\\w+ )?for|money (?:\\w+ ){0,3}(?:need|needed|needs) (?:(?:in order )?to (?:buy|bring|pay|purchase)|for))\\b'), ('存', '\\b(save|saves|saved|saving|savings)\\b'), ('賺', '\\b(earn|earns|earned|profit|sales|income|revenue|money (?:\\w+ ){0,3}(?:make|made|makes)|(?:make|made|makes) (?:\\w+ ){0,2}money)\\b'), ('比例', '\\b(percent|percentage|%|fraction|ratio|times as)\\b'), ('除外', '\\b(excluding|except|not counting|not including|other than|only one of)\\b'), ('已', '\\b(already|so far)\\b'), ('前', '\\b(before)\\b'), ('得', '\\b(won|win|wins|gain|gained)\\b'), ('失', '\\b(lost|lose|loses|losing|delete|deleted|deletes|remove|removed)\\b')]
_標式 = [(n, re.compile(p)) for n, p in _標]
_問詞 = QC.問詞
_錢詞 = QC.錢詞式

def 問句形狀(句):
    s = QC.問句段(句, _問詞)
    s = re.sub('\\b(?:the |what )?(?:total )?(?:number|amount|count) of\\b', ' how many ', s)
    s = re.sub('\\s+', ' ', s)
    標 = set()
    for n, r in _標式:
        if r.search(s):
            標.add(n)
    if re.search("\\b(not|n't|never)\\b", re.sub(_標式[0][1], ' ', re.sub(_標式[5][1], ' ', s))):
        標.add('否')
    if '缺' in 標:
        標.discard('差多')
    if '找錢' in 標:
        標 -= {'花', '剩'}
    if '時長' in 標 and (not _錢詞.search(s)):
        標.discard('花')
    if '差少' in 標 and '最少' in 標:
        標.discard('差少')
    return tuple(sorted(標)) or ('量',)
群體主人, 成員行, 事件名 = (QC.群體主人, QC.成員行, QC.事件名)

class 拒(Exception):
    pass
讀其餘行 = '--不要A1其餘行' not in sys.argv
前提段 = '--不要C二一前提段' not in sys.argv
成員數核對 = '--不要C二一成員數核對' not in sys.argv
A3二九 = '--不要A3二九合計名單' not in sys.argv
_現在標 = {'現在', 'now', 'current', 'currently', 'today', 'present'}

def _主(t):
    return str(t[0]).strip().lower()

def _標(t):
    return str(t[3]).strip().lower() if len(t) > 3 and (not isinstance(t[3], 呼)) else '-'

def _字在(w, 句):
    return re.search('(?<![A-Za-z])' + re.escape(w) + '(?![A-Za-z])', 句, re.I)

def 親屬主(o, 句, 主們):
    for m in re.finditer("\\b([A-Za-z]+)[’']s\\s+(?:\\w+\\s+){0,1}" + re.escape(o) + '\\b', 句, re.I):
        p = m.group(1).lower()
        if p != o and (p in 主們 or m.group(1)[:1].isupper()):
            return p
    return None

def _方程成員(原, Q, U, 主們):

    def 走(x):
        if not isinstance(x, 呼):
            return None
        if x.名 == Q.名 and len(x) >= 3 and (not isinstance(x[0], 呼)) and (not isinstance(x[1], 呼)) and (str(x[2]).strip() in ('?', '？')) and M._字頭同族(Z.單數(x[1]), U):
            o = str(x[0]).strip().lower()
            if o not in 主們 and o not in 群體主人:
                return o
        for a in x:
            r = 走(a)
            if r:
                return r
        return None
    for t, _ in 原:
        if t.名 == 'equation':
            r = 走(t)
            if r:
                return r
    return None

def _名單篩(候, 尾們, Q, 問, 點名, 原, U, 名用到):
    交代 = []
    標們 = collections.defaultdict(set)
    for t in 候:
        標們[_主(t)].add(_標(t))
    if any((len(v) > 1 for v in 標們.values())):
        q標 = _標(Q)
        留 = [t for t in 候 if _標(t) == q標 or (q標 in _現在標 and _標(t) in _現在標)]
        if q標 in ('-', '—', '') or len(留) < 2 or len({_主(t) for t in 留}) != len(留):
            raise 拒('問句合計：同一個主人有好幾個時點的量，所求時點對不上（起始值和現值分不出）')
        候 = 留
    主們 = {_主(t) for t in 候}
    for t in list(候):
        o = _主(t)
        if not re.search(',| and ', o):
            continue
        部 = {p.strip() for p in re.split(',| and ', o) if p.strip()}
        別 = 主們 - {o}
        if 部 <= 別:
            候 = [c for c in 候 if c is not t]
            交代.append(t)
        elif 部 & 別:
            raise 拒(f'問句合計：有一份是幾個人合起來（{o}），跟各份重疊')
    主們 = {_主(t) for t in 候}
    缺 = _方程成員(原, Q, U, 主們)
    if 缺:
        raise 拒(f'問句合計：{缺} 只在 equation 行裡，要先解出來（交方程反推）')
    段 = QC.問句段(問)
    點 = {n for n in 點名 & 主們 if _字在(n, 段)}
    ql = str(問 or '').lower()

    def _被用(t):
        n = '/'.join((x for x in M._鍵(t) if x))
        return any((n in 名用到.get('/'.join((x for x in M._鍵(c) if x)), []) for c in 候 if c is not t))
    for t in list(候):
        o = _主(t)
        句 = _句(尾們.get(id(t), ''))
        親 = 親屬主(o, 句, 主們)
        if o in 點名 or _字在(o, ql):
            continue
        if len(點) < 2:
            if 親:
                raise 拒(f'問句合計：{o} 是 {親} 的親屬（{句[:40]}），問句沒說算不算在內')
            continue
        if sum((1 for n in 點 if _字在(n, 句))) >= 2:
            候 = [c for c in 候 if c is not t]
            交代.append(t)
        elif not 親 and (not _被用(t)) and (m := _字在(o, 句)) and m.group(0)[:1].isupper():
            候 = [c for c in 候 if c is not t]
            交代.append(t)
        else:
            raise 拒(f'問句合計：{o} 沒被問句點名，也分不出是干擾還是總額')
    return (候, 交代)
_數字詞 = {'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10}
_人詞 = {'person', 'people', 'member', 'kid', 'child', 'children', 'friend', 'student', 'sibling', 'brother', 'sister'}

def _前提段說法(問, 原):
    if not 前提段 or not re.search('\\bif\\b', str(問 or '').lower()):
        return None
    q = re.sub('\\s+', ' ', str(問)).strip()
    有行 = any((t.名 not in ('ask', '參考算法') and len(t) >= 3 and isinstance(t[2], 呼) and (re.sub('\\s+', ' ', _句(尾)).strip() == q) for t, 尾 in 原))
    if not 有行:
        return None
    類, 說 = 問句說法(QC.問句段(問))
    return (類, 說) if 類 == '合計' else None

def _成員數行(t, 問, n候):
    if not 成員數核對 or len(t) < 3 or Z.單數(str(t[1]).strip().lower()) not in _人詞:
        return False
    主 = Z.單數(str(t[0]).strip().lower())
    if 主 not in _人詞 and 主 not in 群體主人:
        return False
    try:
        n = F(str(Z.數值(t[2])))
    except Exception:
        return False
    if n != n候:
        return False
    段 = QC.問句段(問)
    for m in re.finditer('\\ball (\\d+|' + '|'.join(_數字詞) + ')\\b|\\b(\\d+|' + '|'.join(_數字詞) + ') (?:people|persons|members|kids|children|friends|students|siblings)\\b', 段):
        w = m.group(1) or m.group(2)
        if F(_數字詞.get(w, w) if w in _數字詞 else int(w)) == n:
            return True
    return False

def 問句說法(句):
    s = ' ' + re.sub('\\s+', ' ', str(句 or '').lower()) + ' '
    for w in 反向說法:
        if w in s:
            return ('反向', w.strip())
    for w in 合計說法:
        if re.search('(?<![a-z])' + re.escape(w) + '(?![a-z])', s):
            return ('合計', w)
    if re.search('\\bhow (many|much)\\b', s):
        return ('一般', 'how many／how much')
    return (None, '')
_行, _常識, _句 = (QC.卡行解析, QC.常識行, QC.取問句)

def 答(lines):
    try:
        import 說式
        from 說式 import 數 as _N
        範圍 = 說式.開
    except ImportError:
        範圍 = False
    if not 範圍:
        return QC.包答(_答, 拒, '問句合計：', lines)
    _N.推出行開始(lines)
    try:
        return QC.包答(_答, 拒, '問句合計：', lines)
    finally:
        _N.推出行結束()

def _答(lines):
    原 = _行(lines)
    asks = [(t, 尾) for t, 尾 in 原 if t.名 == 'ask']
    if len(asks) != 1 or len(asks[0][0]) != 1 or (not isinstance(asks[0][0][0], 呼)):
        raise 拒('問句合計：所求不是一個 P(主, 物, ?)')
    Q, Q尾 = (asks[0][0][0], asks[0][1])
    if len(Q) < 3 or isinstance(Q[0], 呼) or isinstance(Q[1], 呼) or (str(Q[2]).strip() not in ('?', '？')):
        raise 拒('問句合計：所求不是一個 P(主, 物, ?)')
    if str(Q[0]).strip().lower() not in 群體主人:
        raise 拒('問句合計：所求有指定主人（不是各人合起來）')
    問 = _句(Q尾)
    類, 說 = 問句說法(問)
    if 類 == '反向':
        前 = _前提段說法(問, 原)
        if 前:
            類, 說 = 前
    if 類 not in ('合計', '一般'):
        raise 拒(f"問句合計：問句不是合計說法（{說 or '沒有 how many／total'}）")
    點名 = {w.lower() for w in re.findall('\\b[A-Z][a-z]+\\b', 問)[1:] if w not in ('I',)}
    if any((t.名 in 事件名 for t, _ in 原)):
        raise 拒('問句合計：卡上有事件行（帳本的事，不是合計）')
    if any((t.名 in 成員行 for t, _ in 原)):
        raise 拒('問句合計：卡上有成員／分組行（誰算在裡面要看那一行，L01C group 形）')
    if 讀其餘行 and any((t.名 == 'rest' for t, _ in 原)):
        raise 拒('問句合計：卡上有 rest 行（各行是全部／部分的分組，不是並列的份）')
    U = Z.單數(Q[1])
    l2, 記 = M.展開(lines)
    名用到 = {r['名']: r['用到'] for r in 記}
    事 = [(t, 尾) for t, 尾 in _行(l2) if t.名 not in ('ask', '參考算法') and len(t) >= 3 and (not isinstance(t[0], 呼)) and (not isinstance(t[1], 呼))]
    候, 未算 = ([], [])
    for t, 尾 in 事:
        if t.名 != Q.名 or not M._字頭同族(Z.單數(t[1]), U) or _常識(尾):
            continue
        if str(t[0]).strip().lower() in 群體主人:
            raise 拒('問句合計：卡上已經有一行是合計（' + Z._印(t)[:50] + '）')
        (候 if Z.是數(t[2]) else 未算).append(t)
    if 未算:
        raise 拒('問句合計：同物的行還有沒算成數的（' + Z._印(未算[0])[:60] + '）')
    交代 = []
    if A3二九 and len(候) >= 2:
        候, 交代 = _名單篩(候, {id(t): 尾 for t, 尾 in 事}, Q, 問, 點名, 原, U, 名用到)
    if len(候) < 2:
        raise 拒('問句合計：同物的行不到兩行')
    主們 = {str(t[0]).strip().lower() for t in 候}
    if len(點名 & 主們) == 1 and len(點名) == 1:
        raise 拒(f'問句合計：問句只點名一個有份的人（{next(iter(點名))}），問的是他那一份')
    扣字 = ('cover', 'discount', ' off', 'refund', 'return', 'back', 'less than', 'minus', 'except', 'instead', 'lost', 'lose', ' gave', ' give', ' gives', ' given', 'donate', ' sold', ' spent', ' ate', ' used')
    for t, 尾 in 事:
        if t in 候 and any((w in ' ' + _句(尾).lower() for w in 扣字)):
            raise 拒('問句合計：有一份的原句是扣掉的說法（' + Z._印(t)[:40] + '）')
    鍵們 = [M._鍵(t) for t in 候]
    if len(set(鍵們)) != len(鍵們):
        raise 拒('問句合計：有兩行同主人、同物、同標（分不出是不是同一份）')
    名們 = ['/'.join((x for x in k if x)) for k in 鍵們]
    互引 = any((n2 in 名用到.get(n1, []) for n1 in 名們 for n2 in 名們 if n1 != n2))
    if 互引 and len({Z.單數(t[1]) for t in 候}) > 1:
        raise 拒('問句合計：同族的行互相引用、物名不一樣（分不出哪份是材料）')
    用, 待 = (set(), ['/'.join((x for x in k if x)) for k in 鍵們])
    while 待:
        n = 待.pop()
        if n not in 用:
            用.add(n)
            待 += 名用到.get(n, [])
    用 |= {'/'.join((x for x in M._鍵(t) if x)) for t in 交代}
    for t, 尾 in 事:
        if _常識(尾):
            continue
        原值 = t[2]
        if not (Z.是數(原值) or isinstance(原值, 呼)):
            continue
        n = '/'.join((x for x in M._鍵(t) if x))
        if n not in 用 and _成員數行(t, 問, len(候)):
            continue
        if n not in 用:
            raise 拒(f'問句合計：有事實沒用到（{n}）')
    v = sum((F(str(Z.數值(t[2]))) for t in 候), F(0))
    if v <= 0:
        raise 拒('問句合計：合起來不是正數')
    式 = 'add(' + ', '.join((Z._印(t) for t in 候)) + ')'
    r = {'status': 'ok', 'value': str(v.numerator) if v.denominator == 1 else f'{v.numerator}/{v.denominator}', '式': 式, '問句說法': f'{類}：{說}', '加': [Z._印(t) for t in 候]}
    return _說交(r, lines, 候, l2)

def _說交(r, lines, 候, l2):
    try:
        import 說式
        if not 說式.開:
            return r
        from 說式 import 數 as _N
    except ImportError:
        return r
    原行 = {}
    for l in list(lines) + list(l2):
        s = str(l).strip()
        try:
            t0 = Z._切(s[:Z.T.J._body_end(s)])
        except Exception:
            continue
        if isinstance(t0, 呼):
            原行.setdefault(Z._印(t0), s)
    v = F(0)
    for t in 候:
        行 = 原行.get(Z._印(t))
        v = v + (_N.數值(_N.句字(str(t[2]).strip(), 行)) if 行 else F(str(Z.數值(t[2]))))
    return _N.交(r, [str(l) for l in list(lines) + list(l2)], v)
