# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
from fractions import Fraction
import 題文正規

def 開():
    return os.environ.get('英文讀解_五四問句', '1') != '0' and '--不要讀解_五四問句' not in sys.argv

def _子(名):
    return 開() and f'--不要讀解_五四{名}' not in sys.argv
_數詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_數詞.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100})
_數RE = '(?:\\$?\\d[\\d,]*(?:\\.\\d+)?|' + '|'.join(sorted(_數詞, key=len, reverse=True)) + ')(?:-(?:one|two|three|four|five|six|seven|eight|nine))?'
_長 = '(?:miles?|kilometers?|kilometres?|km|meters?|metres?|feet|foot|yards?|inches|inch|centimeters?|cm)'
_重 = '(?:pounds?|kilograms?|kg|grams?|ounces?|tons?)'
_容量 = '(?:liters?|litres?|gallons?|milliliters?|ml|quarts?|pints?)'
_時長 = '(?:hours?|minutes?|seconds?|days?|weeks?)'
_維 = {'distance': _長, 'length': _長, 'weight': _重, 'mass': _重, 'volume': _容量, 'capacity': _容量, 'time': _時長, 'duration': _時長}

def _值(s):
    s = s.lower().replace('$', '').replace(',', '')
    if '-' in s:
        a, b = s.split('-', 1)
        return Fraction(_數詞[a] + _數詞[b])
    if s in _數詞:
        return Fraction(_數詞[s])
    return Fraction(s)

def _動原(w):
    w = w.lower()
    try:
        from nltk.corpus import wordnet as wn
        b = wn.morphy(w, wn.VERB)
        if b:
            return b
    except Exception:
        pass
    try:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '工具'))
        import 句型改寫 as JX
        反 = {v: k for k, v in JX.不規則過去.items()}
        if w in 反:
            return 反[w]
    except Exception:
        pass
    for 尾, 換 in (('ied', 'y'), ('lled', 'l'), ('ed', 'e'), ('ed', ''), ('es', ''), ('s', '')):
        if w.endswith(尾) and len(w) - len(尾) >= 3:
            return w[:-len(尾)] + 換
    return w

def _切(q):
    句們 = 題文正規.切句(q.strip(), '舊前瞻錢數')
    return (句們[:-1], 句們[-1] if 句們 else '')

def _首大(s):
    return s[:1].upper() + s[1:] if s else s

def _外提(身, 問):
    m = re.match('^If (.+),\\s*(?:then\\s+)?((?:[Hh]ow|[Ww]hat|[Ww]hich|[Ff]ind|[Cc]alculate)\\b[^,]*\\?)\\s*$', 問)
    if not m or not re.search(_數RE, m.group(1), re.I):
        return None
    S = m.group(1).strip()
    if re.search("\\b(?:would|could|might)\\b|\\bnot\\b|n't\\b|\\bnever\\b", S):
        return None
    return (身 + [_首大(S) + '.'], _首大(m.group(2)))
_主 = '(?P<s>he|she|they|we|I|you|it|[A-Z][a-z]+(?: and [A-Z][a-z]+)?|the [a-z]+(?: [a-z]+)?|his [a-z]+|her [a-z]+|their [a-z]+)'

def _倒裝(子句):
    m = re.match(_主 + ' (?P<v>[a-z]+)(?P<r>(?: [^?]*)?)$', 子句)
    if not m:
        return None
    v = m.group('v')
    if v in ('is', 'are', 'was', 'were', 'has', 'have', 'had', 'will', 'would', 'can', 'could', 'did', 'do', 'does'):
        return None
    原 = _動原(v)
    if 原 == v:
        助 = 'do'
    elif v in (原 + 's', 原 + 'es') or (原.endswith('y') and v == 原[:-1] + 'ies'):
        助 = 'does'
    else:
        助 = 'did'
    return (助, m.group('s'), 原, m.group('r').strip())

def _總量(身, 問):
    q = 問.strip()
    m = re.match('^What (?:is|was) the total (?:value|worth) of ((?:all )?(?:(?:his|her|their|the|my|our) )?[^?]+?)(?: combined| altogether| together)?\\?$', q)
    if m:
        return (身, f'How much are {m.group(1)} worth in all?')
    名 = {s.split()[0] for s in 身 if re.match('[A-Z][a-z]+ [a-z]', s)} - {'The', 'A', 'An', 'There', 'It', 'Each', 'Every', 'If', 'When', 'Then'}
    if len(名) == 1:
        q = re.sub('^(What (?:is|was|will be) the (?:total |final |overall )?[a-z]+ )([a-z]+ed)\\?$', f'\\g<1>{next(iter(名))} \\2?', q)
    m = re.match(f"^What (?:is|was|will be) the (?:total |final |overall )?({'|'.join(_維)}) (?:that |which )?(.+?)\\?$", q)
    if m:
        單們 = {re.sub('s$', '', u.lower()) for u in re.findall('\\b\\d[\\d,.]* (' + _維[m.group(1)] + ')\\b', ' '.join(身), re.I)}
        單們 = {'foot' if u == 'feet' else 'inch' if u == 'inche' else u for u in 單們}
        if len(單們) != 1:
            return None
        u = next(iter(單們))
        U = {'foot': 'feet', 'inch': 'inches', 'km': 'km', 'cm': 'cm', 'kg': 'kg'}.get(u, u + 's')
        倒 = _倒裝(m.group(2))
        if not 倒:
            return None
        助, s, v, r = 倒
        return (身, f"How many {U} {助} {s} {v}{(' ' + r if r else '')} in all?")
    m = re.match('^(?:What is|What was|Find|Calculate) the total number of ([a-z]+(?: [a-z]+)?) (?:that |which |who )?(.+?)\\?$', q)
    if m and (not re.match('(?:is|are|was|were|in|on|at|of)\\b', m.group(2))):
        倒 = _倒裝(m.group(2))
        if not 倒:
            return None
        助, s, v, r = 倒
        return (身, f"How many {m.group(1)} {助} {s} {v}{(' ' + r if r else '')} in all?")
    try:
        import 英文讀解_比率表 as _比
        q2 = _比._正問(q[:1].lower() + q[1:])
        if re.match('(?:What|Find|Calculate|Determine|Compute|Work out)\\b', q) and q2 != q[:1].lower() + q[1:] and re.match('how (?:many|much) ', q2):
            return (身, _首大(q2))
    except Exception:
        pass
    return None
_容 = '(?:bottles?|cans?|boxes|box|bags?|packs?|packets?|cartons?|jars?|cups?|glasses|glass|pieces?|bunches|bunch|baskets?|crates?|sets?|pairs?|slices?)'

def _身物(身):
    try:
        import 英文讀解_比率表 as _比
        鍵 = _比.原形
    except Exception:
        return None
    out = []
    for m in re.finditer('(?<![\\w$.])(' + _數RE + ')(?![\\w.])', ' '.join(身), re.I):
        後 = ' '.join(身)[m.end():]
        mm = re.match(' (?:' + _容 + ' of )?(?:(?:more|new|other|extra|different|small|big|large|red|blue|green|yellow|white|black) )?([a-z]+)\\b', 後)
        if not mm or mm.group(1) in ('of', 'more', 'and', 'times', 'percent', 'more', 'less', 'than', 'each', 'per', 'minutes', 'hours', 'days', 'dollars', 'cents', 'years', 'weeks', 'months'):
            return None
        out.append((mm.group(1), 鍵(mm.group(1))))
    return out

def _尾巴(身, 問):
    q = 問
    m = re.match('^How many total ([a-z]+(?: [a-z]+)?) ((?:are|were|is|was|do|does|did|will|would|can|could|has|have|had)\\b[^?]*)\\?$', q)
    if m and (not re.search('\\b(?:in total|in all|altogether)\\b', m.group(2))):
        q = f'How many {m.group(1)} {m.group(2)} in total?'
    m = re.match('^How many (?=(?:were|are|was|is|did|do|does|will|would|can|could|has|have|had)\\b)', q)
    if m:
        物 = _身物(身)
        if 物 and len({k for _, k in 物}) == 1:
            字 = next((w for w, _ in 物 if w.endswith('s')), 物[0][0])
            q = f'How many {字} ' + q[m.end():]
    q2 = re.sub('(?<!\\bin )(?<!\\bthe )\\btotal\\?$', 'in total?', q)
    q2 = re.sub('\\b(give|gave|giving|distribute|distributed|hand|handed|send|sent|donate|donated) to (?:them )?all\\?$', '\\1 in all?', q2)
    return (身, q2) if q2 != 問 else None

def 改寫(q, 單外提=None):
    if 單外提 is None:
        單外提 = '--要讀解_五四單外提' in sys.argv or os.environ.get('英文讀解_五四單外提') == '1'
    身, 問 = _切(q)
    if not 問.endswith('?'):
        return (q, [])
    用 = []
    for 名, f in (('外提', _外提), ('總量', _總量), ('尾巴', _尾巴)):
        if not _子(名):
            continue
        x = f(身, 問)
        if x:
            身, 問 = x
            用.append(名)
    if not 用 or (用 == ['外提'] and (not 單外提)):
        return (q, [])
    return (' '.join(身 + [問]), 用)
_段對 = [('(?:during the day|in the daytime|by day|during the daytime)', '(?:at night|during the night|in the night|at nighttime|by night)'), ('(?:indoors|inside)', '(?:outdoors|outside)')]

def _段(s):
    for i, (a, b) in enumerate(_段對):
        ha, hb = (re.search('\\b' + a + '\\b', s), re.search('\\b' + b + '\\b', s))
        if ha and hb:
            return '兩'
        if ha:
            return (i, 0)
        if hb:
            return (i, 1)
    return None
_段字 = '|'.join((a + '|' + b for a, b in _段對))

def _受(s):
    s = re.sub('\\b(?:' + _段字 + ')\\b', ' ', s.lower())
    s = re.sub('\\b(?:the|a|an|his|her|their|its|only|just|exactly|about|another|total|of|over|nearly|almost|already|also|again)\\b', ' ', s)
    s = ' '.join(s.split())
    return None if s in ('', 'it', 'them', 'one', 'that', 'this') else s
_非人 = {'he', 'she', 'they', 'it', 'we', 'i', 'you', 'there', 'the', 'a', 'an', 'if', 'then', 'his', 'her', 'their', 'this', 'that', 'later', 'now', 'on', 'in', 'at', 'during', 'after', 'before', 'today', 'yesterday', 'last', 'every', 'each'}

def _主詞(句):
    w = re.match('\\s*([A-Za-z]+)', 句)
    if not w or _句成.不是人名(w.group(1).lower(), _非人, 句, w.start(1)) or (not w.group(1)[0].isupper()):
        return None
    return w.group(1)

def 部分(q):
    if not _子('部分'):
        return None
    q1, _ = 改寫(q, 單外提=True) if _子('外提') else (q, [])
    身, 問 = _切(q1)
    m = re.match('^How many ([a-z]+) (?:did|does|do|will|would|has|have) (\\S+(?: [A-Z][a-z]+)?) ([a-z]+)\\b(.*)\\?$', 問)
    if not m:
        return None
    名, 動 = (m.group(1), _動原(m.group(3)))
    問段 = _段(m.group(4))
    if 問段 == '兩':
        return None
    總問 = re.search('\\b(?:in all|in total|altogether|total|combined)\\b', m.group(4)) is not None
    筆, 受們, 主們 = ([], [], set())
    數總 = 0
    for 句 in 身:
        數總 += len(re.findall('(?<![\\w$])' + _數RE + '(?![\\w])', 句, re.I))
        for 子 in re.split(',? and (?=[a-z]*\\s*' + _數RE + '\\b)|, (?=' + _數RE + '\\b)', 句, flags=re.I):
            mm = re.search('(?<![\\w$])(' + _數RE + ') ((?:[a-z]+ ){0,2}?)' + 名 + '\\b', 子, re.I)
            if not mm:
                continue
            前 = 子[:mm.start()]
            動位 = [w for w in re.finditer('[a-z]+', 前.lower()) if _動原(w.group(0)) == 動]
            if 動位:
                受們.append(_受(前[動位[-1].end():]))
            elif not (筆 and 子 is not 句 and re.match('\\s*' + _數RE + '\\b', 子, re.I)):
                continue
            段 = _段(子)
            if 段 == '兩':
                return None
            筆.append((_值(mm.group(1)), 段, 子.strip()))
            主們.add(_主詞(句))
    if not 筆 or len(筆) != 數總:
        return None
    主們.add(_主詞(m.group(2)))
    if len(主們 - {None}) > 1:
        return None
    受們.append(_受(re.sub('\\b(?:in all|in total|altogether|total|combined)\\b', '', m.group(4))))
    if len({x for x in 受們 if x}) > 1:
        return None
    有段 = [x for x in 筆 if x[1]]
    無段 = [x for x in 筆 if not x[1]]
    過程 = [f"短句：{s}（{v}{('' if not d else '，段 ' + str(d))}）" for v, d, s in 筆]
    if 問段:
        同 = [x for x in 有段 if x[1] == 問段]
        對邊 = [x for x in 有段 if x[1][0] == 問段[0] and x[1][1] != 問段[1]]
        if len(同) == 1 and len(對邊) == 1 and (not 無段):
            v, 式 = (同[0][0], f'只取問的那段 {同[0][0]}')
        elif not 同 and len(無段) == 1 and (len(對邊) == 1) and (len(有段) == 1):
            v, 式 = (無段[0][0] - 對邊[0][0], f'整體 {無段[0][0]} − 另一段 {對邊[0][0]}')
        else:
            return None
    else:
        if 無段 or len(有段) != 2 or 有段[0][1][0] != 有段[1][1][0] or (有段[0][1][1] == 有段[1][1][1]):
            return None
        if not 總問 and (not re.search('\\bin (?:a|one|the) (?:day|whole day)\\b', m.group(4))):
            return None
        v, 式 = (有段[0][0] + 有段[1][0], f'兩段加總 {有段[0][0]} + {有段[1][0]}')
    if v < 0:
        return None
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '拒因': '', '過程': 過程 + [f'所求：{式}', f'答：{v}', '（讀英文五四 部分與整體）']}
