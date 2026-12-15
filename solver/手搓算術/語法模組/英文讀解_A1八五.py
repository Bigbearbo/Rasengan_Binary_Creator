# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
中 = []

def 開():
    return os.environ.get('A1八五', '1') != '0' and '--不要A1八五' not in sys.argv

def _允許():
    return os.environ.get('A1八五', '1') != '0' and '--不要A1八五' not in sys.argv

def _子(k):
    return _允許() and os.environ.get(f'A1八五_{k}', '1') != '0'
_數詞 = '(?:\\d[\\d,]*(?:\\.\\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|hundred)'
_停 = set('a an the of in on at by with from to for into and or but if when while then so is are was were be been has have had do does did\nhis her their its our my your he she they it we i who which that this these those each every all some any no not'.split())

def _數們(s):
    return sorted(re.findall('(?<![\\w.])(\\d+(?:[.,]\\d+)?(?:/\\d+)?)(?![\\w.]*\\d)', s))

def _實詞(s):
    return {w for w in re.findall('[a-z]{4,}', s.lower()) if w not in _停}

def _句們(s):
    return [x for x in _句成.切句(s.strip()) if x]
_動詞 = '(?:has|had|have|is|was|are|were|gets|got|makes|made|buys|bought|sells|sold|eats|ate|runs|ran|walks|walked|reads|read|earns|earned|weighs|weighed|costs|cost|spends|spent|scores|scored|collects|collected|loses|lost|finds|found|needs|needed|wants|wanted|saves|saved|gives|gave|takes|took|picks|picked|plants|planted|bakes|baked|drinks|drank|uses|used|sees|saw|produces|produced|lays|laid|holds|held|contains|contained|grows|grew|catches|caught|receives|received|sold|raises|raised)'
_所有格 = re.compile("(?:(?<=^)|(?<=[.?!] )|(?<=\\bIf )|(?<=\\band )|(?<=\\bdoes )|(?<=\\bdid )|(?<=\\bwhen )|(?<=, ))([A-Z][a-z]+)(?:'s|’s) ([a-z]+(?: [a-z]+)?)(?= " + _動詞 + '\\b)')
_非實體 = set('own first second last next other new old only same whole entire best favorite favourite'.split())

def 所有格(q):
    換 = {}
    for m in _所有格.finditer(q):
        名, 詞 = (m.group(1), m.group(2).split())
        if any((w in _非實體 or w in _停 for w in 詞)):
            continue
        if re.search('[^s]s$|^(?:children|men|women|people|feet|teeth|mice|geese)$', 詞[-1]):
            continue
        整 = m.group(0)
        換[整] = 名 + ''.join(詞)
    if not 換:
        return q
    for 整, 新 in sorted(換.items(), key=lambda kv: -len(kv[0])):
        新 = 新[0].upper() + 新[1:]
        q = re.sub('(?<![A-Za-z])' + re.escape(整) + '(?![A-Za-z])', 新, q)
        q = re.sub('(?<![A-Za-z])' + re.escape(整.replace("'s", '’s')) + '(?![A-Za-z])', 新, q)
    return q
_容詞 = 'litter|set|box|bag|bunch|pack|package|basket|bundle|group|collection|flock|herd|carton|crate|jar|batch|tray|stack|pile|swarm|school|pod|brood|team|class|row|case|bottle'
_有動 = '(?:has|had|have|bought|buys|ordered|orders|received|receives|got|gets|owns|owned|picked|picks|collected|collects|found|finds)'
_容of = re.compile('\\b(' + _有動 + ') (?:a|an|one) (' + _容詞 + ') of (' + _數詞 + ' [A-Za-z])')
_容with = re.compile('\\b(' + _有動 + ') (?:a|an|one) (garden|house|farm|shelf|bookshelf|tank|yard|field|pond|zoo|store|shop|bowl|basket|box|bag|jar) with (' + _數詞 + ' [A-Za-z])')

def 容器(q):
    out = q
    for pat in (_容of, _容with):
        for m in list(pat.finditer(out)):
            容 = m.group(2)
            新 = out[:m.start()] + m.group(1) + ' ' + m.group(3) + out[m.end():]
            if re.search('\\b' + 容 + '(?:es|s)?\\b', 新, re.I):
                continue
            out = 新
    return out
_用途 = re.compile("\\s+for (?:the|a|an|his|her|their|my|our|your|its|[A-Z][a-z]+(?:'s|’s)) (?P<t>[a-z][a-z' -]*?)(?=[,.;?!]| and | but | so |$)")
_不收尾 = re.compile('\\b(?:first|second|third|last|next|rest|remaining|every|each|all|whole|entire|day|days|week|weeks|month|months|year|years|hour|hours|minute|minutes|night|nights|weekend|summer|winter|morning|afternoon|evening|semester|season|term|dozen|piece|pound|kilogram|ounce|gallon|liter|item|pair|sale price|price|discount)\\b')
_價動 = re.compile('\\b(?:charges?|charged|costs?|paid|pays?|pay|sells?|sold|spends?|spent|buys?|bought|earns?|earned|makes?|made)\\s+(?:him|her|them|me|us)?\\s*\\$?\\d|\\bsold\\b.*\\bfor\\b')

def 用途(q):
    ss = _句們(q)
    變 = False
    for i, s in enumerate(ss):
        if '$' in s and re.search('\\bfor\\s+\\$', s):
            continue
        for m in list(_用途.finditer(s)):
            尾 = m.group('t')
            if re.search('\\d', 尾) or _不收尾.search(尾):
                continue
            if len(尾.split()) > 6:
                continue
            前 = s[:m.start()]
            if not re.search('\\d|\\b(?:a|an|some|several|many) ', 前):
                continue
            if re.search('\\b(?:charges?|charged|costs?|sells?|sold|pays?|paid|worth|priced?)\\b', 前):
                continue
            新 = s[:m.start()] + s[m.end():]
            rest = ' '.join(ss[:i] + [新] + ss[i + 1:])
            if _實詞(尾) & _實詞(rest):
                continue
            ss[i] = 新
            s = 新
            變 = True
            break
    return ' '.join(ss) if 變 else q
_被動 = re.compile('\\b(?P<s>[A-Z][A-Za-z]+) (?:was|were|is|are) (?:divided|split|cut|separated|broken|organized|arranged) (?:up )?into (?P<n>' + _數詞 + ') (?P<u>(?:equal )?[a-z]+s)\\b')

def 被動(q):
    return _被動.sub(lambda m: f"{m.group('s')} has {m.group('n')} {m.group('u')}", q)
_件 = (('所有格', 所有格), ('被動', 被動), ('容器', 容器), ('用途', 用途))

def 改寫(q):
    s = re.sub('[’‘]', "'", q).strip()
    t = s
    for 名, f in _件:
        if _子(名):
            try:
                t = f(t)
            except Exception:
                pass
    if t == s or _數們(t) != _數們(s):
        return q
    return t

def 解(q, 讀):
    if 中 or not 開():
        return None
    try:
        if __import__('英文樣板_使用者規則一')._替人買己物(q.lower()):
            return None
    except Exception:
        pass
    try:
        t = 改寫(q)
    except Exception:
        return None
    if t == q:
        return None
    中.append(1)
    try:
        r = 讀(t)
    except Exception:
        r = None
    finally:
        中.pop()
    if not r or r.get('status') != 'ok' or r.get('推測') or (r.get('value') is None):
        return None
    值 = r['value']
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': ['（A1八五 單純句改寫：' + t[:120] + '）', f'答：{值}']}
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            print(改寫(q))
