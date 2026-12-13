# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    return os.environ.get('英文讀解_六一均分', '1') != '0' and '--不要讀解_六一均分' not in sys.argv

def 二開():
    return os.environ.get('英文讀解_六一平分', '1') != '0' and '--不要讀解_六一平分' not in sys.argv
_數詞 = 'one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
_數 = '(?:\\d+|' + '|'.join(_數詞) + ')'
_有數 = re.compile('\\b' + _數 + '\\b|\\d', re.I)
from 英文讀解_每份 import _單, _乾淨
_問 = re.compile('^(?:If (?P<if>[^,?]+?),\\s*)?how many (?P<aux>will|would|does|did|do|can|could|should) each (?:of (?:the|his|her|their|these|those) )?(?P<y>[a-z]+) (?P<v>receive|get)\\b(?P<tail>[^?]*)\\?$', re.I)
_群 = re.compile('^(?:(?P<prep>In|At|On) (?P<loc>[^,]{2,40}?),? )?(?P<n>' + _數 + ') (?:of them )?are (?P<y>[a-z]+)(?: (?:who|that) (?P<rel>.+?))?[.!]?$', re.I)
_群二 = re.compile('^There (?:are|were) (?P<n>' + _數 + ') (?P<y>[a-z]+)(?P<rest>(?: (?:in|at|on) [^.!?]{2,40})?)[.!]?$', re.I)
_持 = re.compile("^(?P<s>(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+(?:'s [a-z]+)?|(?:The|His|Her) [a-z]+) (?P<h>has|had) (?P<m>" + _數 + ') (?P<x>(?:[a-z]+ )?[a-z]+s)(?P<k>,? and (?:she |he )?(?:wants|wanted|plans|planned|decides|decided) to keep (?P<kn>' + _數 + ')(?: (?:of them|(?:of the )?(?:[a-z]+ )?[a-z]+s))? for (?P<self>herself|himself|themselves))?[.!]?$')
_分配詞 = re.compile('\\b(?:share[sd]?|sharing|divide[sd]?|dividing|split|splits|distribute[sd]?|equally|evenly|each|every|per)\\b', re.I)

def 改寫(q):
    句 = [s.strip() for s in _句成.切句(q.strip(), '舊稱謂') if s.strip()]
    if len(句) < 2:
        return (q, [])
    m = _問.match(句[-1])
    if not m:
        return (q, [])
    前句 = 句[:-1]
    if m.group('if'):
        前句 = 前句 + [m.group('if')]
    前句 = [re.sub('^If ', '', s) for s in 前句]
    前句 = [s[:1].upper() + s[1:] for s in 前句]
    if any((_分配詞.search(s) for s in 前句)):
        return (q, [])
    y = _單(m.group('y'))
    群, 持 = ([], [])
    for i, s in enumerate(前句):
        g = _群.match(s)
        if g and _單(g.group('y')) == y and (not _有數.search((g.group('rel') or '') + ' ' + (g.group('loc') or ''))) and (' and ' not in (g.group('rel') or '')):
            群.append((i, g.group('n'), g.group('prep').lower() + ' ' + g.group('loc') if g.group('loc') else None, g.group('y')))
            continue
        g = _群二.match(s)
        if g and _單(g.group('y')) == y and (not _有數.search(g.group('rest') or '')):
            群.append((i, g.group('n'), (g.group('rest') or '').strip() or None, g.group('y')))
            continue
        h = _持.match(s)
        if h and _單(h.group('x').split()[-1]) != y:
            持.append((i, h))
            continue
        if _有數.search(s):
            return (q, [])
    if len(群) != 1 or len(持) != 1:
        return (q, [])
    gi, n, loc, ys = 群[0]
    hi, h = 持[0]
    x = h.group('x')
    if h.group('k'):
        x = x.split()[-1]
    新 = []
    for i, s in enumerate(前句):
        if i == gi:
            if h.group('k'):
                continue
            新.append(f'There are {n} {ys}' + (f' {loc}' if loc else '') + '.')
        elif i == hi:
            新.append(f"{h.group('s')} {h.group('h')} {h.group('m')} {x}.")
            if h.group('k'):
                新.append(f"{h.group('s')} keeps {h.group('kn')} {x} for {h.group('self')} and shares the rest equally among {n} {ys}.")
        else:
            新.append(s.rstrip('.!') + '.')
    新.append(f"How many {x} {m.group('aux').lower()} each {y} {m.group('v').lower()}{m.group('tail')}?")
    q2 = ' '.join(新)
    用 = [f'{n} are {ys} → 平分對象' + ('（先扣留下 ' + h.group('kn') + '）' if h.group('k') else '') + f'；問句補物名 {x}']
    return (q2, 用)
_問二 = re.compile('^(?:If (?P<if>[^,?]+?),\\s*)?how ma(?:n)?y (?:(?P<x>(?:[a-z]+ )?[a-z]+) )?(?P<aux>will|would|does|did|do|can|could|should) each(?: (?:of (?:them|us|(?:the|his|her|their) (?P<y1>[a-z]+))|(?P<y2>[a-z]+)))? (?:have|receive|get|eat|had|got)\\b(?P<tail>[^?]*)\\?$', re.I)
_平動 = '(?:share[sd]?|serve[sd]?|split|splits|distribute[sd]?|divide[sd]?)'
_平分句 = re.compile('\\b' + _平動 + '(?: (?:this|these|them|it|all|the (?:[a-z]+ )?[a-z]+|(?P<m2>' + _數 + ') (?P<x2>(?:[a-z]+ )?[a-z]+)))?(?: equally| evenly)? (?:among|between|to|with) (?:her |his |their |the |my |our )?(?P<n>' + _數 + ')(?: total)? (?P<y>[a-z]+)\\b', re.I)
_為群 = re.compile('\\b(?:made|baked|cooked|prepared|bought|grilled)\\s(?:[a-z]+ ){1,2}for (?P<n>' + _數 + ')(?=[.,]|$)', re.I)
_持二 = re.compile("(?:^|(?<=[.,] )|(?<=and ))(?P<s>(?:(?:Mr|Mrs|Ms|Dr)\\. )?[A-Z][a-z]+(?: [A-Z][a-z]+)?(?:'s [a-z]+)?|She|He|They|We|I) (?:also )?(?:has|had|have|made|baked|brewed|prepared|bought|collected|picked|cooked|got|ordered|grilled) (?P<m>" + _數 + ') (?P<x>(?:[A-Za-z]+ )?[A-Za-z]+s)\\b')
_扣 = re.compile('\\b(?:but |and )?(?:had to |has to )?(?:threw|throw|throws) away (?P<k>' + _數 + ')(?: [a-z]+)?\\b', re.I)
_人 = {'person', 'people', 'one', 'them', 'us', 'classmate', 'friend', 'guest', 'kid', 'child', 'student', 'member', 'boy', 'girl', 'sibling', 'cousin', 'neighbor'}
_代 = {'she', 'he', 'they', 'we', 'i'}

def _數值(t):
    t = t.lower()
    return int(t) if t.isdigit() else _數詞.index(t) + 1

def 改寫二(q):
    句 = [s.strip() for s in _句成.切句(q.strip(), '舊稱謂') if s.strip()]
    if not 句:
        return ([], [])
    m = _問二.match(句[-1])
    if not m or (len(句) < 2 and (not m.group('if'))):
        return ([], [])
    前 = [re.sub('^If ', '', s) for s in 句[:-1]] + ([m.group('if')] if m.group('if') else [])
    前 = [s for s in 前 if not re.fullmatch('(?:each|all) of them had the same number of [a-z ]+\\.?', s, re.I)]
    F = ' '.join((s.rstrip('.!') + '.' for s in 前))
    if re.search('\\b(?:most|more|less|fewer|least|unequal(?:ly)?|different|extra|twice|half|percent|each)\\b|%|\\$|\\d+/\\d+|\\d\\.\\d', F, re.I):
        return ([], [])
    平 = list(_平分句.finditer(F))
    為 = list(_為群.finditer(F))
    if len(平) + len(為) != 1:
        return ([], [])
    if 平:
        g = 平[0]
        n, ys = (g.group('n'), g.group('y'))
        if _單(ys) not in _人 and (not re.search('\\b(?:equally|evenly)\\b', F, re.I)):
            return ([], [])
    else:
        g = 為[0]
        n, ys = (g.group('n'), 'people')
    持 = [h for h in _持二.finditer(F)]
    if 平 and g.group('m2'):
        s0 = re.search('([A-Z][a-z]+|She|He|They|We|I) ' + _平動 + '\\b', F)
        if not s0 or 持:
            return ([], [])
        S, M, X = (s0.group(1), g.group('m2'), g.group('x2'))
    else:
        if len(持) != 1:
            return ([], [])
        S, M, X = (持[0].group('s'), 持[0].group('m'), 持[0].group('x'))
        分者 = re.search('\\b([A-Z][a-z]+) (?:also )?' + _平動 + '\\b', F)
        if 分者 and 分者.group(1) not in (S, 'She', 'He', 'They', 'We', 'I', 'If'):
            return ([], [])
    if not X.lower().endswith('s'):
        return ([], [])
    扣 = list(_扣.finditer(F))
    if len(扣) > 1:
        return ([], [])
    K = 扣[0].group('k') if 扣 else None
    數們 = sorted((_數值(t) for t in re.findall('\\b' + _數 + '\\b', F, re.I)))
    N = n
    if 數們 != sorted((_數值(t) for t in [M, N] + ([K] if K else []))):
        return ([], [])
    qx = m.group('x')
    if qx and _單(qx.split()[-1]) != _單(X.split()[-1]):
        return ([], [])
    qy = m.group('y1') or m.group('y2')
    if qy and _單(qy) != _單(ys) and (_單(qy) not in _人):
        return ([], [])
    if _單(ys) == _單(X.split()[-1]):
        return ([], [])
    y = _單(ys)
    if S.lower() in _代:
        P = S
    elif re.search('\\b(?:he|his|him|himself)\\b', q, re.I) and (not re.search('\\b(?:she|her|herself)\\b', q, re.I)):
        P = 'He'
    else:
        P = 'She'
    複 = S.lower() in ('they', 'we', 'i')
    有, 分, 丟 = ('have', 'share', 'throw') if 複 else ('has', 'shares', 'throws')
    問 = f'How many {X} will each {y} receive?'
    if K:
        候 = [f'{S} {有} {M} {X}. {S} {丟} away {K} {X} and {分} the rest equally among {N} {ys}. {問}', f'{S} {有} {M} {X}. {P} {丟} away {K} {X}. {P} {分} the rest equally among {N} {ys}. {問}']
    else:
        候 = [f'{S} {有} {M} {X}. {S} {分} them equally among {N} {ys}. {問}', f'{S} {有} {M} {X}. {P} {分} them equally among {N} {ys}. {問}']
    return (list(dict.fromkeys(候)), [f'明說平分 {M} {X} ÷ {N} {ys}' + (f'（先扣丟掉 {K}）' if K else '') + f'；問句補物名 {X}'])

def 解(q, 讀):
    q2, 用 = 改寫(q)
    if 用 and q2 != q:
        r = 讀(q2)
        if _乾淨(r):
            return dict(r, 過程=list(r['過程']) + [f"（讀英文六一 隱含均分：{'、'.join(用)}｜{q2[-200:]}）"])
        return None
    if not 二開():
        return None
    候, 用 = 改寫二(q)
    好 = []
    for q2 in 候:
        r = 讀(q2)
        if _乾淨(r):
            好.append((q2, r))
    if 好 and len({str(r['value']) for _, r in 好}) == 1:
        q2, r = 好[0]
        return dict(r, 過程=list(r['過程']) + [f"（讀英文六一 明說平分：{'、'.join(用)}｜{q2[-200:]}）"])
    return None

def 觸發(q):
    return bool(改寫(q)[1]) or (二開() and bool(改寫二(q)[1]))
if __name__ == '__main__':
    sys.path.insert(0, _HERE)
    import 英文讀解 as ER
    for q in sys.argv[1:]:
        if q.startswith('--'):
            continue
        print('改寫：', 改寫(q))
        r = 解(q, ER.解)
        print('答：', r and r['value'])
