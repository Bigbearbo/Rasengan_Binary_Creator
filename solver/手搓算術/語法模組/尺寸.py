# -*- coding: utf-8 -*-
import re
from fractions import Fraction
import 字組 as _字
_N = '(\\d[\\d,]*(?:\\.\\d+)?)'
_U = '(?:\\s*(?P<u{i}>millimeters?|centimeters?|meters?|kilometers?|inches|inch|feet|foot|yards?|miles?|mm|cm|m|km|in|ft|yd))'

def _數(s):
    return Fraction(s.replace(',', ''))

def _軸(w):
    w = w.lower()
    for 軸, 組 in (('長', '尺寸·長'), ('寬', '尺寸·寬'), ('高', '尺寸·高'), ('邊', '尺寸·邊')):
        if w in _字.字(組):
            return 軸
    return None

def _單位(u):
    u = (u or '').lower()
    表 = {'mm': 'millimeter', 'cm': 'centimeter', 'm': 'meter', 'km': 'kilometer', 'in': 'inch', 'inches': 'inch', 'ft': 'foot', 'feet': 'foot', 'yd': 'yard'}
    u = 表.get(u, u)
    return u[:-1] if u.endswith('s') and u not in ('inches',) else u

def _字式(組):
    return '(?:' + '|'.join(sorted(map(re.escape, _字.字(組)), key=len, reverse=True)) + ')'

def _物名(s):
    if re.match('(?i)\\s*(?:it|its)\\b', s):
        return None
    形 = _字式('尺寸·形容')
    m = re.search('(?i)\\b(?:a|an|the)\\s+(?P<形>' + 形 + "\\s+)?(?P<名>(?:[a-z\\-]+\\s+){0,2}?[a-z\\-]+?)(?=\\s+(?:is|was|has|have|had|measures|measured|are|with|that)\\b|'s\\b|\\s*,)", s)
    if not m:
        return None
    名 = m.group('名').lower().split()[-1]
    if 名 in _字.字('尺寸·長') + _字.字('尺寸·寬') + _字.字('尺寸·高') + _字.字('尺寸·邊') + ['dimensions', 'dimension']:
        m2 = re.search('(?i)\\bof\\s+(?:a|an|the)\\s+(?P<形>' + 形 + '\\s+)?(?P<名>(?:[a-z\\-]+\\s+){0,2}?[a-z\\-]+?)(?=\\s+(?:is|was|are|were|measures)\\b)', s)
        if not m2:
            return None
        m = m2
        名 = m.group('名').lower().split()[-1]
    return (名, (m.group('形') or '').strip().lower())

def _尺寸們(s):
    出 = []
    維 = '(?P<w>' + _字式('尺寸·長') + '|' + _字式('尺寸·寬') + '|' + _字式('尺寸·高') + ')'
    名維 = '(?P<w>' + '|'.join((_字式(g) for g in ('尺寸·長', '尺寸·寬', '尺寸·高', '尺寸·邊'))) + ')'
    式們 = ['\\b' + 名維 + '(?:\\s+of\\s+(?:a|an|the)\\s+[a-z\\- ]+?)?\\s+(?:is|was|of|measures|measuring|=)\\s+(?:about\\s+)?' + _N + _U.format(i=0) + '?', '\\b' + 名維 + '\\s+' + _N + _U.format(i=0) + '?', _N + _U.format(i=0) + '?\\s+(?:in\\s+)?' + 維 + '\\b']
    吃 = []

    def 疊(sp):
        return any((not (sp[1] <= a or sp[0] >= b) for a, b in 吃))
    for 式 in 式們:
        for m in re.finditer(式, s, re.I):
            if 疊(m.span()):
                continue
            n = next((g for g in m.groups() if g and re.fullmatch('\\d[\\d,]*(?:\\.\\d+)?', g)))
            出.append((_軸(m.group('w')), _數(n), _單位(m.group('u0')), m.span()))
            吃.append(m.span())
    m = re.search(_N + _U.format(i=1) + '?\\s+by\\s+' + _N + _U.format(i=2) + '?(?:\\s+by\\s+' + _N + _U.format(i=3) + '?)?', s, re.I)
    if m and (not 疊(m.span())):
        單 = _單位(m.group('u1') or m.group('u2') or m.group('u3'))
        for 軸, k in (('長', 1), ('寬', 3), ('高', 5)):
            if m.group(k):
                出.append((軸, _數(m.group(k)), 單, m.span()))
        吃.append(m.span())
    return (出, 吃)

def _問們(問句們):
    所 = _字式('尺寸·所求')
    出 = []
    for q in 問句們:
        if not re.match('(?i)\\s*(?:what|find|calculate|how)\\b', q):
            return None
        求們 = [w.lower() for w in re.findall('\\b(' + 所 + ')\\b', q, re.I)]
        if not 求們:
            return None
        if re.search('(?i)\\b(?:square (?:feet|meters|inches|yards|centimeters)|cubic|surface|in\\s+[a-z]+\\s*\\?|how many)\\b', q):
            return None
        m = re.search('(?i)\\bof\\s+(?:the|this|that)\\s+(?:[a-z\\-]+\\s+){0,2}?([a-z\\-]+)\\s*\\?', q)
        物 = m.group(1).lower() if m else None
        剩 = re.sub('(?i)\\b(?:what|is|are|was|the|its|their|it|and|of|find|calculate|this|that)\\b|' + 所 + '|\\?|,', ' ', q)
        if m:
            剩 = 剩.replace(m.group(1), ' ')
        if re.search('[A-Za-z0-9]', 剩.replace('-', ' ').replace('shaped', '').strip()) and (not m):
            return None
        出 += [(w, 物) for w in 求們]
    return 出 or None

def 讀(q):
    句們 = [s for s in re.split('(?<=[.?!])\\s+', q.strip()) if s.strip()]
    設, 問 = ([s for s in 句們 if not s.rstrip().endswith('?')], [s for s in 句們 if s.rstrip().endswith('?')])
    if not 設 or not 問 or any((s.rstrip().endswith('?') for s in 句們[:len(設)])):
        return None
    物們 = {}
    目前 = None
    for s in 設:
        名形 = _物名(s)
        尺, 吃 = _尺寸們(s)
        if 名形:
            目前 = 名形[0]
            物們.setdefault(目前, {'形': 名形[1], '尺': {}})
        if not 尺:
            return None
        if 目前 is None:
            return None
        for 軸, v, u, _ in 尺:
            if 軸 in 物們[目前]['尺']:
                return None
            物們[目前]['尺'][軸] = (v, u)
        for m in re.finditer('(?<![\\w.])\\d[\\d,]*(?:\\.\\d+)?(?![\\w])', s):
            if not any((a <= m.start() < b for a, b in 吃)):
                return None
    問們 = _問們(問)
    if not 問們 or not 物們:
        return None
    return (物們, 目前, 問們)

def 算(物, 求):
    尺 = {k: v for k, (v, u) in 物['尺'].items()}
    單們 = {u for v, u in 物['尺'].values() if u}
    if len(單們) > 1:
        return None
    形 = 物['形']
    s = 尺.get('邊')
    if s is not None and set(尺) != {'邊'}:
        return None
    if s is not None:
        正立方 = 形 in ('cube-shaped', 'cubic', 'cube') or 求 == 'volume'
        if 正立方 and 形 not in ('cube-shaped', 'cubic', 'cube'):
            return None
        L = W = s
        H = s if 正立方 else None
    else:
        if 形 in ('square', 'square-shaped') and ('長' in 尺) != ('寬' in 尺):
            L = W = 尺.get('長', 尺.get('寬'))
        else:
            L, W = (尺.get('長'), 尺.get('寬'))
        H = 尺.get('高')
    if 求 == 'area':
        return None if L is None or W is None or H is not None else L * W
    if 求 == 'perimeter':
        return None if L is None or W is None or H is not None else 2 * (L + W)
    if 求 == 'volume':
        return None if None in (L, W, H) else L * W * H
    return None
_長單 = '(?:millimet(?:er|re)s?|centimet(?:er|re)s?|met(?:er|re)s?|kilomet(?:er|re)s?|inch(?:es)?|feet|foot|yards?|miles?|mm|cm|m|km|in\\.|ft\\.?|yd\\.?)'
_單正 = {'mm': 'millimeter', 'cm': 'centimeter', 'm': 'meter', 'km': 'kilometer', 'in': 'inch', 'inches': 'inch', 'ft': 'foot', 'feet': 'foot', 'yd': 'yard'}

def _單位2(u):
    u = u.lower().rstrip('.').replace('metre', 'meter')
    u = _單正.get(u, u)
    return u[:-1] if u.endswith('s') else u

def 延伸解(q):
    句們 = [s for s in re.split('(?<=[.?!])\\s+(?=[A-Z])', q.strip()) if s.strip()]
    是問 = lambda s: s.rstrip().endswith('?') or re.match('(?i)\\s*(?:find|calculate|determine|compute|work out)\\b', s)
    設 = [s for s in 句們 if not 是問(s)]
    問 = [s for s in 句們 if 是問(s)]
    if not 設 or not 問 or 句們[-1] not in 問:
        return None
    身 = ' '.join(設)
    if re.search('(?i)\\b(?:circle|circular|radius|diameter|triangle|triangular|cylinder|sphere|than|twice|times|half|percent|cost|price|\\$|each costs?|per)\\b|%|\\$', 身 + ' ' + ' '.join(問)):
        return None
    if re.search('(?i)\\b(?:' + _字式('尺寸·所求') + ')\\b', 身):
        return None
    延 = []
    單們 = set()
    吃 = []
    for m in re.finditer('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?)(?:[- ]?)(' + _長單 + ')(?![a-z])', 身, re.I):
        延.append(Fraction(m.group(1).replace(',', '')))
        單們.add(_單位2(m.group(2)))
        吃.append(m.span())
    for m in re.finditer('(?<![\\w.])(\\d[\\d,]*(?:\\.\\d+)?)(?=\\s*(?:x|×|by)\\s*\\d)', 身, re.I):
        if not any((a <= m.start() < b for a, b in 吃)):
            延.append(Fraction(m.group(1).replace(',', '')))
            吃.append(m.span())
    for m in re.finditer('(?<![\\w.,/])\\d[\\d,]*(?:\\.\\d+)?(?![\\w,/])', 身):
        if not any((a <= m.start() < b for a, b in 吃)):
            return None
    if not 延 or len(單們) > 1 or len(延) > 3:
        return None
    低 = 身.lower()
    邊等 = bool(re.search('\\b(?:square|squared|cube|cubic|cube-shaped|each side|all sides|every side|each edge|all edges|every edge|edges?|equal sides|sides? (?:are|is) (?:all )?equal)\\b', 低))
    方底 = bool(re.search('\\bsquare (?:base|bottom|top|face|end|cross[- ]section)\\b', 低))
    答們, 說 = ([], [])
    所 = _字式('尺寸·所求')
    求們 = []
    for s in 問:
        m物 = re.search('(?i)\\bof\\s+(?:the|this|that|her|his|their)\\s+(?:[a-z\\-]+\\s+){0,2}?([a-z\\-]+)\\s*[?.]', s)
        if m物 and (not re.search('(?i)\\b' + re.escape(m物.group(1)) + '\\b', 身)):
            return None
        ws = [w.lower() for w in re.findall('\\b(' + 所 + ')\\b', s, re.I)]
        if not ws or re.search('(?i)\\b(?:square (?:feet|meters|inches|yards|centimeters)|cubic|surface|how many)\\b|\\bin\\s+[a-z]+\\s*\\?', s):
            return None
        求們 += ws
    for 求 in 求們:
        要 = 3 if 求 == 'volume' else 2
        d = list(延)
        if 方底 and len(d) == 2 and (要 == 3):
            d = [d[0], d[0], d[1]]
        elif len(d) == 1 and 邊等:
            d = d * 要
        if len(d) != 要:
            return None
        v = d[0] * d[1] * d[2] if 要 == 3 else d[0] * d[1] if 求 == 'area' else 2 * (d[0] + d[1])
        答們.append(v)
        說.append(f'{求}＝{v}')
    return {'值': 答們[0], '答們': 答們, '過程': [f"短句：（尺寸·沿軸延伸量）延伸量 {'、'.join((str(x) for x in 延))} {''.join(單們)}" + ('（邊相等）' if 邊等 else '') + ('（方底）' if 方底 else '') + f"；問 {'、'.join(求們)}", '關係：面積＝兩軸延伸量相乘、周長＝2×(兩軸和)、體積＝三軸相乘（叫長叫寬不影響）', '答：' + '、'.join((str(v) for v in 答們))]}

def 解(q):
    return _讀解(q) or 延伸解(q)

def _讀解(q):
    r = 讀(q)
    if not r:
        return None
    物們, 目前, 問們 = r
    答們, 說 = ([], [])
    for 求, 名 in 問們:
        if 名 is not None and 名 not in 物們:
            return None
        物 = 物們[名 or 目前]
        v = 算(物, 求)
        if v is None:
            return None
        答們.append(v)
        說.append(f'{求}＝{v}')
    敘 = '；'.join((f"{n}（{d['形'] or '長方'}）：" + '、'.join((f"{k} {v}{(' ' + u if u else '')}" for k, (v, u) in d['尺'].items())) for n, d in 物們.items()))
    過程 = [f'短句：（尺寸·概念積木）{敘}；問 ' + '、'.join((求 for 求, _ in 問們)), '關係：面積＝長×寬、周長＝2(長+寬)、體積＝長×寬×高']
    if len(答們) > 1:
        過程.append('多所求：' + '、'.join(說) + '（依問序全答）')
    過程.append('答：' + '、'.join((str(v) for v in 答們)))
    return {'值': 答們[0], '過程': 過程, '答們': 答們}
