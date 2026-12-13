# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 句子成分 as _句成
import 單位換算
import 英文讀解_A1八七 as z
import 規則語言 as _R
import 引擎等價快取 as 快
_拒 = z._拒
_N = '\\d+(?:\\.\\d+)?'

def 開(名=None):
    if os.environ.get('A1百一', '1') == '0' or '--不要A1百一' in sys.argv:
        return False
    if 名 is None:
        return True
    return os.environ.get('A1百一_' + 名, '1') != '0' and '--不要A1百一_' + 名 not in sys.argv
_事件名 = {'time', 'round', 'lap', 'trip', 'visit', 'session', 'loop', 'circuit', 'ride', 'run', 'game', 'class', 'lesson', 'swim', 'walk', 'flight', 'journey', 'practice', 'turn', 'attempt', 'shift', 'workout', 'jog', 'hike', 'drive', 'tour', 'match'}
_期 = '(?:day|week|month|year|weekend|night|morning|evening)'
_停 = {'the', 'a', 'an', 'to', 'of', 'and', 'his', 'her', 'their', 'its', 'for', 'on', 'in', 'at', 'by', 'with', 'from', 'that', 'this', 'they', 'he', 'she', 'it', 'then', 'was', 'were', 'is', 'are', 'be', 'been', 'did', 'does', 'do', 'will', 'would', 'able', 'start', 'off', 'decided', 'fully', 'around', 'over', 'each', 'every', 'times', 'time', 'once', 'twice', 'more', 'went', 'go', 'goes', 'came', 'come', 'complete', 'completed', 'day', 'week', 'there', 'when', 'after', 'before', 'about', 'all', 'total', 'how', 'many', 'much', 'what', 'calculate', 'find', 'spent', 'spend', 'minutes', 'hours', 'minute', 'hour', 'per', 'cost', 'costs', 'trip', 'trips', 'son', 'sons'}
_次後 = '(?=\\s*(?:$|[,.;!?]|(?:a|per|every|each) ' + _期 + '\\b|(?:on|in|at|during|that|this|over|today|yesterday|last|before|after|so far|already|altogether|in total|total|again|throughout|around|through|while|when|until|with|without|and|but|then|each|every|all)\\b))'
_倍擋 = re.compile('(?i)\\b(?:twice|thrice|\\d+ times) (?:as|the|that|his|her|their|its|what|more|less|longer|shorter|faster|slower|bigger|larger|smaller|higher|older|younger|heavier|farther|further|greater|lower|cheaper|quicker|louder|stronger)\\b|\\btimes (?:as|the|more)\\b')
_問擋 = re.compile('(?i)\\b(?:more|less|fewer|than|left|remain\\w*|difference|differ|average|mean|percent\\w*|ratio|fraction|half|rate|faster|slower|longer|shorter|if)\\b|%')

def _單(w):
    import 英文讀解_A1八十 as z80
    return z80._單(w)

def _實(t):
    return {w.lower()[:5] for w in re.findall("[A-Za-z][A-Za-z'-]*", t) if w.lower() not in _停 and len(w) >= 3}

def _正句(q):
    import 英文讀解_A1八十 as z80
    s = z80._正規(q)
    return [x.strip() for x in z80._句(s)]

def _子句們(句):
    句 = 句.strip().rstrip('.!')
    return [c.strip() for c in re.split(',\\s*(?:and\\s+|but\\s+|then\\s+)?|\\s+(?:and|but)\\s+(?=(?:the|his|her|their|he|she|they|then|on|in|at|once|twice|thrice|[A-Z][a-z]+)\\b|\\d)', 句) if c and c.strip()]

def _數(c):
    return re.findall('(?<![\\w.])\\$?(' + _N + ')(?![\\w.]*\\d)', c)
_率一 = re.compile('(?i)^(?:it )?(?:takes|took|will take|would take) (?P<s>.+?) (?P<n>' + _N + ') (?P<u>seconds?|minutes?|hours?) to (?P<vp>.+)$')
_率二 = re.compile('(?i)^(?P<s>[A-Z][a-z]+|he|she|they|it) (?:takes|took|needs|needed) (?P<n>' + _N + ') (?P<u>seconds?|minutes?|hours?) to (?P<vp>.+)$')
_率錢 = re.compile('(?i)^it (?:costs|cost|will cost) \\$(?P<n>' + _N + ') to (?P<vp>.+)$')
_率名 = re.compile('(?i)^(?:each|every|one|a|an) (?P<ev>[a-z]+) (?:is|was|takes|took|lasts|lasted|costs|cost|covers|covered) (?:about |around )?(?P<錢>\\$)?(?P<n>' + _N + ')(?: (?P<u>[a-z]+))?(?: (?:long|each|in length))?$')

def _找率(句們):
    候 = []
    for i, 句 in enumerate(句們):
        t = 句.strip().rstrip('.!')
        if len(_數(t)) != 1:
            continue
        for p in (_率一, _率二):
            m = p.match(t)
            if m:
                候.append((i, Fraction(m.group('n')), _單(m.group('u')), _實(m.group('vp')), None))
                break
        else:
            m = _率錢.match(t)
            if m:
                候.append((i, Fraction(m.group('n')), 'dollar', _實(m.group('vp')), None))
                continue
            m = _率名.match(t)
            if m and _單(m.group('ev')) in _事件名 and (m.group('錢') or m.group('u')):
                ev = _單(m.group('ev'))
                u = 'dollar' if m.group('錢') else _單(m.group('u'))
                候.append((i, Fraction(m.group('n')), u, {ev[:5]}, ev))
    return 候[0] if len(候) == 1 else None

def _次數(c, 事件名們):
    if _倍擋.search(c) or re.search('(?i)\\bthan\\b', c):
        raise _拒('次數子句有倍數／than')
    找 = []
    for m in re.finditer('(?i)(?<!at )\\b(?P<w>' + _R.編譯('週期·次數·字') + '|(?P<n>' + _N + ') times)\\b' + _次後, c):
        if m.group('w').lower() == 'once' and m.start() == 0:
            continue
        k = _R.值('週期·次數·字', '次').get(m.group('w').lower()) or Fraction(m.group('n'))
        找.append((m.start(), m.end(), Fraction(k), 1 if m.group('n') else 0, False))
    名式 = '|'.join(sorted({re.escape(w) for e in 事件名們 - {'time'} for w in (e, e + 's', e + 'es')}, key=len, reverse=True))
    for m in re.finditer('(?i)\\b(?P<n>' + _N + ') (?:more |additional |extra |full |complete )?(?:' + 名式 + ')\\b', c):
        找.append((m.start(), m.end(), Fraction(m.group('n')), 1, True))
    if not 找:
        return None
    if len(找) != 1:
        raise _拒('一句兩個次數')
    s, e, k, 用, 名 = 找[0]
    尾 = c[e:]
    mf = re.match('(?i)\\s*(?:a|per|every|each) (?P<p>day|week|month|year)s?(?: for (?P<w>' + _N + ') (?P<p2>day|week|month|year)s?)?', 尾)
    if mf:
        if not mf.group('w') or mf.group('p').lower() != mf.group('p2').lower():
            raise _拒('頻率沒有期數')
        k *= Fraction(mf.group('w'))
        用 += 1
    return (k, 用, 名)

def _主詞(c):
    m = re.match('(?i)^(?:on [a-z]+day,? |when [^,]+, )?(?:the |his |her |their |my )?(?P<s>(?:[a-z]+ ){0,1}[a-z]+?) (?:then |also |only )?(?P<v>went|ran|rode|swam|came|made|did|took|drove|flew|walked|visited|played|[a-z]+ed|[a-z]+s)\\b', c)
    return m.group('s').lower() if m else None

def _帳(句們, 略, 事件名們, 相關, 原數個數=None):
    總 = Fraction(0)
    列 = []
    for i, 句 in enumerate(句們):
        if i in 略:
            continue
        前關 = False
        for c in _子句們(句):
            數 = _數(c)
            x = _次數(c, 事件名們)
            if x is None:
                if 數:
                    raise _拒(f'帶數子句讀不出次數：{c}')
                continue
            k, 用, 名 = x
            if 用 != len(數):
                raise _拒(f'次數子句有別的數：{c}')
            短 = len(re.findall('[A-Za-z]+', re.sub('(?i)\\b(?:once|twice|thrice|\\d+(?:\\.\\d+)? times)\\b', '', c))) <= 4
            if not 名 and (not _實(c) & 相關) and (not (前關 and 短)):
                raise _拒(f'次數子句和事件無關：{c}')
            前關 = True
            總 += k
            列.append((_主詞(c), k))
            if 原數個數 is not None:
                原數個數.append(用)
    if not 列:
        raise _拒('沒有次數子句')
    return (總, 列)

def _人名們(t):
    return {m.group(1) for m in re.finditer('\\b([A-Z][a-z]+)\\b', t) if not _句成.不是人名(m.group(1), _百一非名, t, m.start())}
_百一非名 = {'On', 'In', 'At', 'The', 'When', 'If', 'He', 'She', 'They', 'It', 'Then', 'Each', 'Every', 'After', 'Before', 'During', 'Calculate', 'Find', 'What', 'How', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday', 'His', 'Her', 'Their', 'This', 'That', 'There', 'Over', 'So'}

def _總量(q):
    句們 = _正句(q)
    if len(句們) < 3:
        raise _拒('句太少')
    問 = 句們[-1]
    if not re.match('(?i)^(?:how|what|calculate|find|determine)\\b', 問):
        raise _拒('沒有問句')
    if _問擋.search(問) or re.search('(?i)\\b(?:each|per|every|a|one) (?:' + _期 + '|time|trip|round|lap)\\b', 問):
        raise _拒('問句有比較／剩／每')
    率 = _找率(句們[:-1])
    if not 率:
        raise _拒('每次的量不是恰一句')
    i, n, u, 實, ev = 率
    if u in ('second', 'minute', 'hour'):
        mu = re.search('(?i)\\bin (seconds|minutes|hours)\\b|\\bhow many (seconds|minutes|hours)\\b', 問)
        if mu:
            qu = _單(mu.group(1) or mu.group(2))
        elif re.search('(?i)\\b(?:how long|how much time|total time|the time)\\b', 問):
            qu = u
        else:
            raise _拒('問句不問時間')
        因 = 單位換算.倍(u, qu)
        if qu not in ('second', 'minute', 'hour') or 因 is None:
            raise _拒('問句時間單位')
    elif u == 'dollar':
        if not re.search('(?i)\\b(?:how much|money|cost|spend|spent|pay|paid|dollars?)\\b', 問):
            raise _拒('問句不問錢')
        因 = Fraction(1)
    else:
        if not re.search('(?i)\\b(?:' + re.escape(u) + '|' + re.escape(u) + 's|' + re.escape(u) + 'es)\\b', 問):
            raise _拒('問句不問每次量的單位')
        因 = Fraction(1)
    mq = re.search('(?i)\\bhow many ([a-z]+)', 問)
    if mq and _單(mq.group(1)) not in (u, 'second', 'minute', 'hour', 'dollar'):
        raise _拒('問句問別的物')
    事件名們 = set(_事件名) | ({ev} if ev else set())
    相關 = set(實) | ({ev[:5]} if ev else set())
    當題 = 快.當題()
    原數個數 = [] if 當題 else None
    總, 列 = _帳(句們[:-1], {i}, 事件名們, 相關, 原數個數)
    名們 = _人名們(' '.join(句們[:-1]))
    問名 = _人名們(問)
    if len({s for s, _k in 列 if s}) > 1 and 問名 and (not re.search('(?i)\\b(?:total|altogether|in all|combined|together|both|all)\\b', 問)):
        raise _拒('多個主詞、問句點名')
    if 問名 - 名們:
        raise _拒('問句人名題身沒有')
    方案 = 舊 = None
    if 原數個數 == [1, 1] and 因 == 1:
        綁定 = (i, u, ev, tuple(sorted(實)), tuple((s for s, _ in 列)))
        方案 = 當題.立案帳本(q, 'A1百一次數總量-v1', (n, *[k for _, k in 列]), 綁定, 快.每次乘次數和)
        舊 = 當題.取(方案) if 方案 else None
        if 舊 is not None and 舊[0] != 方案.算式:
            舊 = None
    v = 方案.驗算(舊[0]) if 舊 is not None else 總 * n * 因
    if v <= 0:
        raise _拒('值不為正')
    說 = f"次數帳：每次 {n} {u} × 次數 {總}（{'＋'.join((str(k) for _s, k in 列))}）"
    if 方案 and (v * 100).denominator == 1:
        當題.觀察(方案, f'（A1九五 百一：{說}）', v, 舊, 快.每次乘次數和)
    return (v, 說, '總量')
_每問 = re.compile('(?i)\\b(?:cost|price|paid|pay|spend|spent) (?:per|for each|of each|each) (?P<ev>[a-z]+)(?P<尾>[^?.]*)|\\bhow much (?:did|does|was|is|will) (?:each|every|one|a single) (?P<ev2>[a-z]+)(?P<尾2>[^?.]*?) cost\\b')

def _每次(q):
    句們 = _正句(q)
    if len(句們) < 3:
        raise _拒('句太少')
    問 = 句們[-1]
    m = _每問.search(問)
    if not m:
        raise _拒('問句不是每次多少錢')
    if re.search('(?i)\\b(?:more|less|than|left|average|difference|if)\\b', 問):
        raise _拒('問句有比較')
    ev = _單(m.group('ev') or m.group('ev2'))
    if ev not in _事件名:
        raise _拒('每問不是事件')
    相關 = _實(m.group('尾') or m.group('尾2') or '') | {ev[:5]}
    錢 = []
    略 = set()
    for i, 句 in enumerate(句們[:-1]):
        if '$' not in 句:
            continue
        if len(_數(句)) not in (1, 2):
            raise _拒('錢句數太多')
        略.add(i)
        錢.append((i, 句))
    if len(錢) != 1:
        raise _拒('錢句不是恰一句')
    i, 句 = 錢[0]
    t = 句.rstrip('.!')
    全 = ' '.join(句們[:-1])
    m1 = re.search('(?i)\\b(?P<k>' + _N + ') [a-z]+(?: [a-z]+)? (?:at|for) \\$(?P<p>' + _N + ') each\\b', t)
    m2 = re.search('(?i)\\$(?P<p>' + _N + ') (?:each|apiece|per (?:person|child|son|daughter|kid|pass|ticket))\\b', t)
    if m1 and len(_數(t)) == 2:
        總錢 = Fraction(m1.group('k')) * Fraction(m1.group('p'))
        群 = None
    elif m2 and len(_數(t)) == 1:
        mg = re.search('(?i)\\b(?:for|to) each of (?:the|his|her|their|my) (?:(?P<k>' + _N + ') )?(?P<g>[a-z]+s)\\b', 全)
        if not mg:
            raise _拒('$P each 沒有 each of 群')
        if mg.group('k'):
            raise _拒('群有寫數（另走主讀法）')
        群 = mg.group('g')
        總錢 = None
        p = Fraction(m2.group('p'))
    elif len(_數(t)) == 1 and (not re.search('(?i)\\b(?:each|per|apiece|every)\\b', t)):
        總錢 = Fraction(_數(t)[0])
        群 = None
    else:
        raise _拒('錢句讀不出')
    總, 列 = _帳(句們[:-1], 略, set(_事件名), 相關)
    if 群 is not None:
        主們 = {s for s, _k in 列}
        if None in 主們 or len(主們) < 2 or len(主們) != len(列):
            raise _拒('群人數讀不出')
        總錢 = p * len(主們)
    v = 總錢 / 總
    if v <= 0 or (v * 100).denominator != 1:
        raise _拒('值不是兩位小數')
    return (v, f"次數帳：總錢 {總錢} ÷ 次數 {總}（{'＋'.join((str(k) for _s, k in 列))}）", '每次')
_星期 = ('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
_月 = ('january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december')
_重述式 = re.compile('(?i),?\\s*\\b(?:during|in|over|across|for|on|within) (?:all )?(?:these|those|the|the past|the last|the first) (?P<n>\\d+) (?P<p>days|nights|months)\\b,?')

def _重述(q):
    句們 = _正句(q)
    if len(句們) < 2:
        raise _拒('句太少')
    問 = 句們[-1]
    ms = list(_重述式.finditer(問))
    if len(ms) != 1:
        raise _拒('問句沒有重述期數')
    m = ms[0]
    n = int(m.group('n'))
    身 = ' '.join(句們[:-1])
    名表 = _月 if m.group('p').lower() == 'months' else _星期
    點 = {w for w in re.findall('[a-z]+', 身.lower()) if w in 名表}
    if m.group('p').lower() != 'months':
        點 |= {w for w in re.findall('(?i)\\b(yesterday|today|tomorrow)\\b', 身.lower())}
    if len(點) != n or n < 2:
        raise _拒(f'題身點名期數 {len(點)} ≠ {n}')
    if str(n) in _數(身):
        raise _拒('期數在題身另有出現')
    if re.search('(?i)\\b(?:each|every|per|a) (?:day|night|month)\\b', 身):
        raise _拒('題身有每期率（期數不是重述）')
    新問 = (問[:m.start()] + (' ' if m.start() and 問[m.start() - 1] != ' ' else '') + 問[m.end():].lstrip()).replace(' ?', '?')
    新問 = re.sub('\\s+', ' ', 新問).strip()
    新 = ' '.join(句們[:-1] + [新問])
    主 = sys.modules.get('英文讀解')
    if 主 is None or not hasattr(主, '解'):
        raise _拒('主讀法沒載入')
    try:
        r = 主.解(新)
    except Exception as e:
        raise _拒(f'主讀法例外 {type(e).__name__}')
    if not r or r.get('status') != 'ok' or r.get('推測'):
        raise _拒('拿掉重述後主讀法仍拒')
    return (Fraction(str(r['value'])), f"重述期數：拿掉「{m.group(0).strip(' ,')}」重讀｜{'；'.join((str(x) for x in (r.get('過程') or [])[:2]))}", '重述')

def 算(q):
    if not 開():
        raise _拒('A1百一 關')
    因 = []
    for 名, f in (('總量', _總量), ('每次', _每次), ('重述', _重述)):
        if not 開(名):
            continue
        try:
            v, 說, 名2 = f(q)
            return (v, 說, 名2, q)
        except _拒 as e:
            因.append(f'{名}：{e}')
    raise _拒('｜'.join(因) or '沒有讀法')
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if not a.startswith('--'):
            try:
                print(算(a)[:3])
            except _拒 as e:
                print('拒：', e)
