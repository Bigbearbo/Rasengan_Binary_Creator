# -*- coding: utf-8 -*-
from __future__ import annotations
import os
import re
import sys
螺旋宣告 = {'名': '並列攤平', '檔': '句法讀題\\並列攤平.py', '階': 1, '參數': '並列攤平_開', '關閉': '--不要並列攤平', '環境變數': '並列攤平'}

def 開():
    if '--不要並列攤平' in sys.argv:
        return False
    e = os.environ.get('並列攤平')
    if e in ('0', '1'):
        return e == '1'
    try:
        sys.path.insert(0, '__internal__/團隊系統')
        import 團隊參數
        return bool(int(團隊參數.get('並列攤平_開', 0)))
    except Exception:
        return False
_NUMW = 'one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|a dozen|dozen|a couple of|half a|half'
_AMT = re.compile('^(?:\\$?\\d[\\d,]*(?:\\.\\d+)?%?|(?:a|an)\\b|(?:' + _NUMW + ')\\b)', re.I)
_STOP = re.compile('\\b(together|total|combined|altogether|both|in all|each other|between|ratio|than|if|unless|whenever|respectively|same|rest|remaining|left|more|less|fewer|twice|thrice|times)\\b', re.I)
_SUBJ = "(?:[A-Z][a-z]+(?:'s)?(?: [A-Z][a-z]+)?|He|She|They|I|We)"
_V1 = '(?:buys?|bought|purchases?|purchased|orders?|ordered|sells?|sold|takes?|took|taking|gives?|gave|picks?|picked|collects?|collected|gets?|got|finds?|found|catches?|caught|decides? to (?:buy|get|order|purchase)|decided to (?:buy|get|order|purchase))'
_HEAD = re.compile('^(?P<subj>' + _SUBJ + ')\\s+(?P<verb>(?:also |then |just )?' + _V1 + ')\\s+(?P<rest>.+?)\\s*(?P<end>[.!]?)$')
_CLAUSE = re.compile('^(?P<a>(?P<s1>' + _SUBJ + ')\\s+(?P<v1>[a-z]+)\\b.+?)\\s*,?\\s+and\\s+(?P<b>(?P<s2>' + _SUBJ + ')\\s+(?P<v2>[a-z]+)\\b.+?)\\s*(?P<end>[.!]?)$')
_VERBISH = re.compile('\\b(is|are|was|were|has|have|had|ate|eat|eats|gave|give|gives|sold|sell|sells|spent|spend|spends|bought|buy|buys|took|take|takes|lost|lose|loses|found|find|finds|made|make|makes|decides?|decided|wants?|wanted|splits?|plans?|then|so|because|but|while|after|before|when)\\b', re.I)
_PRON = {'he', 'she', 'they', 'i', 'we'}

def _切項(rest):
    parts = re.split(',?\\s+and\\s+|,\\s+(?=\\S)', rest)
    return [p.strip() for p in parts if p.strip()]
_介 = {'on', 'in', 'at', 'for', 'during', 'of', 'to', 'from', 'by', 'with', 'more', 'each', 'per', 'a', 'an', 'the', 'after', 'before'}

def _缺名詞(p):
    w = re.sub('^(?:\\$?\\d[\\d,]*(?:\\.\\d+)?%?|(?:a|an)|(?:' + _NUMW + '))\\s*', '', p, flags=re.I).split()
    return not w or w[0].lower() in _介

def _項改(p):
    m = re.match('^(?:a|an)\\s+\\$(\\d[\\d,]*(?:\\.\\d+)?)\\s+(.+)$', p, re.I)
    if m:
        return f'1 {m.group(2)} for ${m.group(1)}'
    m = re.match('^(?:a|an)\\s+(.+)$', p, re.I)
    if m:
        return '1 ' + m.group(1)
    return p

def 攤(s):
    s = str(s).strip()
    if not s or s.endswith('?') or _STOP.search(s):
        return None
    ms = re.match('^(?P<h>[^,]*?),? so (?P<p>he|she|they) (?P<t>(?:decides?|decided) to (?:buy|get|order|purchase) .+)$', s)
    if ms and (not re.search('\\d', ms.group('h'))):
        sub = 攤(ms.group('p').capitalize() + ' ' + ms.group('t'))
        if sub:
            return [ms.group('h').rstrip(' .,') + '.'] + sub
    m = _HEAD.match(s)
    if m and ('and' in s.split() or ',' in s):
        項們 = _切項(m.group('rest'))
        if len(項們) >= 2 and all((_AMT.match(p) for p in 項們)) and (not any((len(p.split()) > 12 for p in 項們))):
            if not any((_VERBISH.search(p) for p in 項們)) and (not any((_缺名詞(p) for p in 項們))):
                價 = [bool(re.search('\\$\\s?\\d[\\d,.]*\\s*(?:each|a|per|apiece)?\\b|\\bat\\s+\\$|\\bfor\\s+\\$', p)) or bool(re.match('^(?:a|an)\\s+\\$\\d', p, re.I)) for p in 項們]
                if all(價) or not any(價):
                    vb = m.group('verb')
                    vb = re.sub('decides? to (?:buy|get|order|purchase)', 'buys', vb)
                    vb = re.sub('decided to (?:buy|get|order|purchase)', 'bought', vb)
                    pre = m.group('subj') + ' ' + vb
                    return [f'{pre} {_項改(p)}.' for p in 項們]
    m = _CLAUSE.match(s)
    if m and m.group('s2').lower() not in _PRON | {m.group('s1').lower()}:
        a, b = (m.group('a'), m.group('b'))
        if re.search('\\d', a) and re.search('\\d', b) and (m.group('v1').lower() not in ('and', 'or')) and (m.group('v2').lower() not in ('and', 'or', 'is', 'are', 'was', 'were', 'has', 'have', 'had')):
            return [a.rstrip(' ,.') + '.', b.rstrip(' ,.') + '.']
    return None
攤出集 = set()

def 展(atoms):
    out = []
    for a in atoms:
        r = 攤(a)
        if r:
            攤出集.update(r)
        out += r if r else [a]
    return out
