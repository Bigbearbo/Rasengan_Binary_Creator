# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction
from 英文讀解_六三 import 切句, _數, _值, _單, _數們
from 英文讀解_六五 import _分詞

def 開():
    return os.environ.get('英文讀解_六六', '1') != '0' and '--不要讀解_六六' not in sys.argv

def _子(k):
    return 開() and os.environ.get(f'英文讀解_六六_{k}', '1') != '0'
_分66 = dict(_分詞)
_分66.update({'a sixth': Fraction(1, 6), 'one-sixth': Fraction(1, 6), 'a tenth': Fraction(1, 10), 'one-tenth': Fraction(1, 10), 'three-tenths': Fraction(3, 10), 'a third of': Fraction(1, 3)})
_分66.pop('a third of', None)
_比66 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+(?:ths|st|nd|rd|th|s)?|' + '|'.join(sorted(map(re.escape, _分66), key=len, reverse=True)) + ')'

def _比值66(s):
    s = s.lower().strip()
    m = re.fullmatch('(\\d+(?:\\.\\d+)?)(?:%| percent)', s)
    if m:
        return Fraction(m.group(1)) / 100
    m = re.fullmatch('(\\d+)/(\\d+)(?:ths|st|nd|rd|th|s)?', s)
    if m:
        return Fraction(int(m.group(1)), int(m.group(2)))
    return _分66.get(s)
_停 = set('a an the of to in on at for from by with and or but so is are was were be been being have has had do does did will would can could\nshould must may might it its they them their these those this that there here he she his her him we our you your i my me who whom which what\nhow many much more most some any all each every one ones also only just then than as if when after before into out up down over about\ntotal number amount people person class calculate find determine both either neither not never no outside without get gets\n'.split())
_否 = re.compile("(?i)\\b(?:not|never|outside|without|neither)\\b|n't\\b")
_原形 = {'won': 'win', 'got': 'get', 'ate': 'eat', 'gave': 'give', 'sold': 'sell', 'took': 'take', 'went': 'go', 'going': 'go'}

def _詞(s):
    out = set()
    for w in re.findall('[a-z]+', s.lower().replace("n't", ' not')):
        w = _原形.get(w, w)
        if w in _停 or len(w) < 3:
            continue
        w = re.sub('(?:ing|ed|es|s)$', '', w) if len(w) > 4 else w
        out.add(w)
    return out

def _段們(句們):
    段 = []
    for s in 句們:
        for x in re.split('(?i)\\s*;\\s*|,\\s*(?:and then |and |but |while |then )?|\\s+(?:and|but|while)\\s+(?=(?:' + _比66 + ')\\b)', s):
            x = x.strip(' .')
            if x:
                段.append(x)
    return 段
_剩 = re.compile('(?i)\\b(?:left|remain|remains|remaining|still|finish|leftover)\\b')
_指 = '(?: (?:of )?(?P<ref>them|it|these|those|this|the (?:remaining|rest|remainder)\\b(?: [a-z]+)?|the [a-z]+(?: [a-z]+)?))?'

def 比例鏈(句們):
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    if not re.match('(?i)^(?:how many|how much|calculate|find|what is the (?:total )?number)', 問) or re.search('(?i)\\bif\\b', 問):
        return None
    if _數們(問) or re.search('(?i)' + _比66, 問) or re.search('(?i)\\b(?:than|difference|percent|percentage|fraction|each|per|average)\\b', 問):
        return None
    身 = ' '.join(句們[:-1])
    比們 = list(re.finditer('(?i)\\b' + _比66 + '(?![\\w/])', 身))
    剩文 = re.sub('(?i)\\b' + _比66 + '(?![\\w/])', ' P ', 身)
    if len(比們) < 2 or len(_數們(剩文)) != 1:
        return None
    段們 = _段們(句們[:-1])
    i0 = next((i for i, x in enumerate(段們) if _數們(re.sub('(?i)\\b' + _比66 + '(?![\\w/])', ' P ', x))), None)
    if i0 is None or re.search('(?i)\\b' + _比66 + '(?![\\w/])', 段們[i0]):
        return None
    m = re.search('(?i)(?P<d>\\$)?(?P<n>' + _數 + ')\\b(?: (?:(?:new|different|old|young|small|large|big|little|red|blue|green|white|black|baby|female|male|other|[a-z]+-[a-z]+) ){0,2}(?P<u>[a-z]+))?', 段們[i0])
    if not m or any((re.search('(?i)\\b' + _比66, x) for x in 段們[:i0])):
        return None
    N = _值(m.group('n'))
    X = 'dollar' if m.group('d') else _單(m.group('u') or '')
    if not X:
        return None
    if X in ('dollar', 'money') and (not m.group('d')):
        X = 'dollar'
    if X != 'dollar' and (X in {'to', 'for', 'of', 'in', 'on', 'at', 'and', 'by', 'from', 'with', 'is', 'are', 'was', 'were', 'per', 'each'} or len(X) < 3):
        return None
    身文 = ' '.join(句們[:-1])
    for nm in re.findall('(?<!^)\\b([A-Z][a-z]+)\\b', 問):
        if nm not in ('I',) and (not re.search('\\b' + nm + '\\b', 身文)):
            return None
    mq = re.match('(?i)^how (?:many|much) (?:(?:[a-z-]+) ){0,3}?(?P<h>[a-z]+s|money)\\b', 問)
    if mq:
        h = _單(mq.group('h').lower())
        if not (h == X or (h == 'money' and X == 'dollar') or re.search('(?i)\\b' + re.escape(h), 身文)):
            return None
    根 = {'值': N, '詞': set(), '父': None}
    節 = []
    最後子 = None
    餘池 = None
    依序 = True
    範圍 = False
    rest段 = set()
    for x in 段們[i0 + 1:]:
        pm = re.search('(?i)\\b(?P<p>' + _比66 + ')(?![\\w/])' + _指, x)
        if not pm:
            if _數們(x):
                return None
            if re.match('(?i)^(?:of|among) (?:those|these|them)\\b', x):
                範圍 = True
                continue
            rm = re.search('(?i)\\bthe (?:rest|remainder|remaining)\\b(?: of (?:the |them)(?:[a-z]+)?)?(?P<v>.*)$', x)
            if rm:
                rest段 |= _詞(rm.group('v'))
            continue
        if len(re.findall('(?i)\\b' + _比66 + '(?![\\w/])', x)) != 1:
            return None
        if re.search('(?i)\\bthe (?:rest|remainder)\\b', x[pm.end():]):
            return None
        p = _比值66(pm.group('p'))
        if p is None or p > 1:
            return None
        ref = (pm.group('ref') or '').lower()
        if re.match('the (?:remaining|rest|remainder)\\b', ref):
            if 最後子 is None or 餘池 is None:
                return None
            尾詞 = ref.split()[2:]
            if 尾詞 and _單(尾詞[-1]) not in (X, 'one') and (not (X == 'dollar' and 尾詞[-1] in ('money', 'amount', 'cash'))):
                return None
            父 = {'值': 餘池, '詞': set(), '父': None}
        elif ref in ('these', 'those', 'this') or (ref == 'them' and 範圍):
            父 = 根 if 最後子 is None else 最後子
        elif ref in ('them', 'it') or ref.startswith('the '):
            if 最後子 is None:
                if ref.startswith('the '):
                    if not any((_單(h) in (X, 'class', 'group', 'total', 'amount', 'money', 'whole') or re.search('(?i)\\b' + re.escape(_單(h)), 段們[i0]) for h in ref.split()[1:])):
                        return None
                父 = 根
            else:
                mods = _詞(ref[4:]) - {X, _單(X)} if ref.startswith('the ') else set()
                if mods and mods <= 最後子['詞']:
                    父 = 最後子
                else:
                    return None
        else:
            if 最後子 is not None:
                return None
            父 = 根
        if 父 is 最後子 and 父 is not None:
            依序 = False
        值 = 父['值'] * p
        己 = _詞(x[:pm.start()] + ' ' + x[pm.end():]) - {X, _單(X)}
        子 = {'值': 值, '父': 父, '詞': 己 | 父['詞'], '否': bool(_否.search(x)), '文': x}
        餘池 = 父['值'] - 值 if 父 is 根 or re.match('the (?:remaining|rest|remainder)\\b', ref) else None
        節.append(子)
        最後子 = 子
        範圍 = False
    if len(節) != len(比們) or len(節) < 2:
        return None
    問詞 = _詞(問) - {X, _單(X)}
    if _剩.search(問) or (rest段 and 問詞 and (問詞 <= rest段)):
        if not 依序 or 餘池 is None:
            return None
        v, 說 = (餘池, '最後剩下')
    else:
        if not 問詞:
            return None
        分 = [(len(問詞 & z['詞']), k) for k, z in enumerate(節)]
        best = max((s for s, _ in 分))
        if best == 0:
            return None
        候 = [k for s, k in 分 if s == best]
        z = 節[候[-1]]
        for j in 候[:-1]:
            a = z
            while a is not None and a is not 節[j]:
                a = a.get('父')
            if a is None:
                return None
        if len(問詞 - z['詞']) > 1:
            return None
        if bool(_否.search(問)) != z['否']:
            v, 說 = (z['父']['值'] - z['值'], f"父池 − 「{z['文'][:40]}」（問句反義）")
        else:
            v, 說 = (z['值'], f"對上「{z['文'][:40]}」")
    if v < 0 or Fraction(v).denominator != 1:
        return None
    return (v, '一 比例鏈', f'母量 {N} {X}，{len(節)} 段比例；{說}＝{v}')
_減價 = re.compile('(?i)\\b(?:off|discount|discounted|sale|cheaper|coupon|reduced|reduction|markdown|marked down|cut|cuts|lowered|lowers|slashed)\\b')
_加價 = re.compile('(?i)\\b(?:tax|taxes|tip|tips|gratuity|service (?:fee|charge)|fee|surcharge|markup|mark up|profit|interest)\\b')
_比純 = '(?:\\d+(?:\\.\\d+)?(?:%| percent))'
_值減 = re.compile('(?i)\\b(?:dropped|drops|decreased|decreases|fell|falls|declined|declines|depreciated|depreciates|went down|goes down)\\b')
_值增 = re.compile('(?i)\\b(?:increased|increases|rose|rises|grew|grows|appreciated|appreciates|went up|goes up|raised|raises)\\b')

def 調價(句們):
    全 = ' '.join(句們)
    問 = 句們[-1]
    問尾 = re.split('(?i),\\s*(?=how|what)', 問)[-1]
    問尾 = re.sub('(?i),? (?:including|with|after) (?:the )?(?:sales )?(?:tax|taxes|tip)\\b', '', 問尾)
    問尾 = re.sub('(?i),? (?:after|with) (?:the |a )?(?:\\d+(?:\\.\\d+)?% )?discount\\b|,? at the (?:discounted|sale|reduced|new) price\\b', '', 問尾)
    問付 = bool(re.search('(?i)\\b(?:pay|paid|spend|spent)\\b', 問尾))
    if not re.search('(?i)\\b(?:pay|paid|spend|spent|cost|costs|price|total|charge|charged|worth|value)\\b', 問尾) or re.search('(?i)\\b(?:save|saved|savings|change|left|take[- ]home|each|per|apiece|tip|tax|discount|percent|than|difference|profit)\\b', 問尾):
        return None
    比們 = list(re.finditer('(?i)\\b' + _比純, 全))
    if not 比們:
        return None
    if re.search('(?i)\\b(?:original|originally|regular|normal|before|full price)\\b', 問尾) or re.search('(?i)\\bthan\\b', 全) or (問付 and re.search('(?i)\\b(?:paid|pays|spent|spends|spend|pay)\\b[^.,]{0,20}\\$', 全)) or re.search('(?i)\\b(?:dozens?|half|couple|pairs|several|both|some|few)\\b', 全):
        return None
    剩 = re.sub('(?i)\\b' + _比純, ' P ', 全)
    錢們 = re.findall('\\$\\s?(\\d[\\d,]*(?:\\.\\d+)?)', 剩)
    數們 = _數們(re.sub('\\$\\s?\\d[\\d,]*(?:\\.\\d+)?', ' M ', 剩))
    if len(錢們) != 1 or len(數們) > 1:
        return None
    P = Fraction(錢們[0].replace(',', ''))
    件 = 1
    if 數們:
        if not re.search('(?i)\\$\\s?\\d[\\d,]*(?:\\.\\d+)?\\s*(?:each|apiece|a piece|per [a-z]+|for each)\\b|\\beach (?:cost|costs|is|are|sell)', 全) and (not re.search('(?i)\\b(?:buys?|bought|purchases?|purchased|pays? for|paid for|orders?|ordered)\\s+(?:\\d+|two|three|four|five|six|seven|eight|nine|ten)\\s+[a-z]+s\\b', 全)):
            return None
        件 = _值(數們[0])
    v = P * 件
    加池 = None
    for m in 比們:
        頭 = max(全.rfind('.', 0, m.start()), 全.rfind(',', 0, m.start()), 全.rfind(' and ', 0, m.start()))
        尾候 = [i for i in (全.find('.', m.end()), 全.find(',', m.end()), 全.find(' and ', m.end())) if i >= 0]
        段 = 全[頭 + 1:min(尾候) if 尾候 else len(全)]
        減, 加 = (bool(_減價.search(段)), bool(_加價.search(段)))
        值減, 值增 = (bool(_值減.search(段)), bool(_值增.search(段)))
        if 減 + 加 + 值減 + 值增 != 1:
            return None
        p = _比值66(m.group(0))
        if p is None or (p > 1 and (減 or 值減)):
            return None
        if 值減 or 值增:
            v = v * (1 - p) if 值減 else v * (1 + p)
            加池 = None
        elif 減:
            v = v * (1 - p)
            加池 = None
        else:
            if 加池 is None:
                加池 = v
            v = v + 加池 * p
    if v < 0:
        return None
    v2 = Fraction(round(v * 100), 100)
    if v2 != v:
        return None
    return (v, '二 調價', f'原價 {P}×{件}，照順序套 {len(比們)} 個百分比（折扣乘 1−p、稅／小費加在同一底）＝{v}')

def 多組比例(句們):
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    if not re.match('(?i)^(?:how many|calculate|find|what is the total number)', 問) or re.search('(?i)\\b(?:if|than|each|per|percent|average|difference)\\b', 問):
        return None
    if _數們(問) or re.search('(?i)\\b' + _比66, 問):
        return None
    身 = ' '.join(句們[:-1])
    比們 = list(re.finditer('(?i)\\b(?P<p>' + _比66 + ')(?![\\w/]) (?:of )?(?:the )?(?P<g>(?:[a-z-]+ ){0,2}?[a-z-]+s)\\b', 身))
    if len(比們) < 2:
        return None
    剩 = re.sub('(?i)\\b' + _比66 + '(?![\\w/])', ' P ', 身)
    數們 = list(re.finditer('(?i)(?<![\\w.$])(?P<n>' + _數 + ') (?P<g>(?:[a-z-]+ ){0,2}?[a-z-]+s)\\b', 剩))
    if len(數們) != len(比們) or len(_數們(剩)) != len(數們):
        return None
    組 = []
    for m in 數們:
        w = [_單(x) for x in re.split('[\\s-]+', m.group('g').lower()) if x not in ('of', 'the')]
        組.append({'N': _值(m.group('n')), '詞': set(w), '用': False})
    總 = Fraction(0)
    述詞 = set()
    否們 = set()
    共 = set.intersection(*(g['詞'] for g in 組))
    for pm in 比們:
        w = {_單(x) for x in re.split('[\\s-]+', pm.group('g').lower()) if x not in ('of', 'the')}
        中 = [g for g in 組 if g['詞'] - 共 & w and (not g['用'])]
        if len(中) != 1:
            return None
        g = 中[0]
        g['用'] = True
        p = _比值66(re.sub('(?i)(?<=\\d)(?:ths|st|nd|rd|th|s)$', '', pm.group('p')))
        if p is None or p > 1:
            return None
        g['p'] = p
        s = next((x for x in 句們[:-1] if pm.group(0) in x))
        述詞 |= _詞(s)
        否們.add(bool(_否.search(s)))
    if not all((g['用'] for g in 組)) or len(否們) != 1:
        return None
    組詞 = set().union(*(g['詞'] for g in 組))
    組詞 = 組詞 | _詞(' '.join(組詞)) | _詞(' '.join((m.group('g') for m in 數們)))
    問單 = {_單(x) for x in re.findall('[a-z]+', 問.lower())} | _詞(問)
    點名 = [g for g in 組 if 問單 & g['詞'] - 共]
    if 0 < len(點名) < len(組):
        return None
    問述 = _詞(問) - 組詞 - {'total', 'all'}
    述詞 = 述詞 - 組詞
    if not 問述 & 述詞:
        return None
    反 = bool(_否.search(問)) != 否們.pop()
    for g in 組:
        總 += g['N'] - g['N'] * g['p'] if 反 else g['N'] * g['p']
    if 總 < 0 or Fraction(總).denominator != 1:
        return None
    return (總, '三 多組比例', f"{len(組)} 組 × 各自比例{('（問句反義取補數）' if 反 else '')}＝{總}")

def 分割其餘(句們):
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    if not re.match('(?i)^(?:how many|calculate|find|what is the (?:total )?number)', 問) or re.search('(?i)\\b(?:than|each|per|percent|percentage|fraction|if)\\b', 問):
        return None
    if _數們(問) or re.search('(?i)\\b' + _比66, 問):
        return None
    身 = ' '.join(句們[:-1])
    if re.search('(?i)\\b(?:remaining|remainder|those who|those that|among|of those|of these [a-z]+ (?:who|that))\\b', 身):
        return None
    段們 = _段們(句們[:-1])
    i0 = next((i for i, x in enumerate(段們) if _數們(x) or re.search('(?i)\\b' + _比66 + '(?![\\w/])', x)), None)
    if i0 is None or re.search('(?i)\\b' + _比66 + '(?![\\w/])', 段們[i0]) or len(_數們(段們[i0])) != 1:
        return None
    m = re.search('(?i)(?P<n>' + _數 + ')\\b(?: (?:(?:new|different|old|young|small|large|big|little|other|[a-z]+-[a-z]+) ){0,2}(?P<u>[a-z]+))?', 段們[i0])
    if not m or not m.group('u'):
        return None
    N, X = (_值(m.group('n')), _單(m.group('u')))
    部 = []
    部述 = []
    rest詞 = None
    _虛 = {'a', 'an', 'the', 'of', 'them', 'these', 'those', 'they', 'are', 'is', 'was', 'were', 'and', 'rest', 'p', 'x'}

    def 述(s):
        集 = {w for w in re.findall('[a-z]+', re.sub('(?i)\\b' + _比66 + '(?![\\w/])', ' ', s.lower())) if w not in _虛 and (not re.fullmatch(_數, w)) and (_單(w) != X)}
        if re.match('(?i)^\\s*(?:(?:of )?(?:them|these [a-z]+|the [a-z]+) )?(?:are|is|were|was)\\b', s):
            集.add('＝是')
        return 集
    for x in 段們[i0 + 1:]:
        if re.search('(?i)\\bthe rest\\b', x):
            if _數們(x) or re.search('(?i)\\b' + _比66 + '(?![\\w/])', x) or rest詞 is not None:
                return None
            rest詞 = _詞(re.sub('(?i)^.*?\\bthe rest\\b(?: of (?:them|the [a-z]+))?', '', x)) - {X}
            rest述 = 述(re.sub('(?i)^.*?\\bthe rest\\b(?: of (?:them|the [a-z]+))?', '', x))
            continue
        if rest詞 is not None:
            return None
        if re.search('(?i)\\b(?:twice|thrice|times|as many|as much|than|double|triple)\\b', x):
            return None
        pm = re.search('(?i)\\b(?P<p>' + _比66 + ')(?![\\w/])(?: (?:of )?(?P<ref>them|these(?: [a-z]+)?|the [a-z]+))?', x)
        ns = _數們(re.sub('(?i)\\b' + _比66 + '(?![\\w/])', ' P ', x))
        if pm and (not ns):
            ref = (pm.group('ref') or '').lower()
            if ref.startswith('the ') and _單(ref.split()[-1]) not in (X, 'class', 'group', 'total'):
                return None
            if ref.startswith('these ') and _單(ref.split()[-1]) != X:
                return None
            p = _比值66(pm.group('p'))
            if p is None or p > 1:
                return None
            部.append(N * p)
            部述.append(述(x[pm.end():]))
        elif ns and (not pm) and (len(ns) == 1):
            cm = re.search('(?i)(?<![\\w$.])(?P<n>' + _數 + ')(?: of (?:them|these(?: [a-z]+)?|the [a-z]+)| (?P<u>[a-z]+))?\\b', x)
            if not cm:
                return None
            if cm.group('u') and _單(cm.group('u')) != X:
                return None
            部.append(_值(cm.group('n')))
            部述.append(述(x[cm.end():]))
        elif ns or pm:
            return None
    if not 部 or rest詞 is None or (not rest詞):
        return None
    if any((not s & rest述 for s in 部述)):
        return None
    問詞 = _詞(問) - {X, _單(X)}
    背景 = _詞(' '.join(段們[:i0 + 1]))
    if not 問詞 & rest詞 or not 問詞 <= rest詞 | 背景:
        return None
    v = N - sum(部)
    if v < 0 or Fraction(v).denominator != 1:
        return None
    return (v, '四 分割其餘', f'母量 {N} {X} − {len(部)} 個部分（都指母量）＝{v}')
_算們 = (('比例鏈', 比例鏈), ('調價', 調價), ('多組比例', 多組比例), ('分割其餘', 分割其餘))

def 算(q):
    句們 = 切句(q)
    if not 句們 or (not 句們[-1].endswith('?') and (not re.match('(?i)^(?:calculate|find|determine|what)', 句們[-1]))):
        return None
    m = re.match('(?i)^if (?P<c>[^?]+?), (?P<q>(?:how|what|calculate|find|determine)\\b.*)$', 句們[-1])
    if m:
        句們 = 句們[:-1] + [m.group('c')[0].upper() + m.group('c')[1:] + '.', m.group('q')[0].upper() + m.group('q')[1:]]
    for 名, f in _算們:
        if _子(名):
            x = f(句們)
            if x and x[0] is not None and (x[0] >= 0):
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
    r['過程'] = [s.replace('讀英文六三', '讀英文六六') for s in r['過程']]
    return r
