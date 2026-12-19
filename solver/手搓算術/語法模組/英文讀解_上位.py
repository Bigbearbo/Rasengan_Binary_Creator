# -*- coding: utf-8 -*-
import os
import re
import 句子成分 as _句成
import sys
import 題文正規
_HERE = os.path.dirname(os.path.abspath(__file__))

def 開():
    return os.environ.get('英文讀解_五五上位', '1') != '0' and '--不要讀解_五五上位' not in sys.argv
_集快 = {}

def _集():
    if 'S' not in _集快:
        try:
            p = os.path.join(_HERE, '常識')
            if p not in sys.path:
                sys.path.insert(0, p)
            import 集合 as S
            _集快['S'] = S
        except Exception:
            _集快['S'] = None
    return _集快['S']
_數詞 = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred'.split()
_數RE = '(?:\\d[\\d,]*(?:\\.\\d+)?|(?:' + '|'.join(sorted(_數詞, key=len, reverse=True)) + ')(?:-(?:one|two|three|four|five|six|seven|eight|nine))?)'
_停 = set('to of and or from at in on for with each per that which who were was are is be been has have had will would can could\nthan more less left the a an his her their its my our your this these those but so if then as by into onto out up down off over\nunder while when after before every all some any times percent dollars dollar cents cent minutes minute hours hour days day weeks\nweek months month years year inches inch feet foot meters miles pounds liters gallons cups he she they it we i you there'.split())
_量詞 = '(?:pieces?|items?|kinds?|types?|sorts?)'
_助 = set('did does do are is were was has have had will would can could should must shall may might she i'.split())
_錢 = re.compile('\\$|\\bcents?\\b|\\bdollars?\\b', re.I)

def _切(q):
    句們 = 題文正規.切句(q.strip(), '舊前瞻錢數')
    身, 末 = (' '.join(句們[:-1]), 句們[-1] if 句們 else '')
    m = re.match('^(If\\b.+?,\\s*(?:then\\s+)?)((?:[Hh]ow|[Ww]hat)\\b[^,]*\\?)$', 末)
    if m:
        return ((身 + ' ' + m.group(1)).strip(), m.group(2)[:1].upper() + m.group(2)[1:])
    return (身, 末)

def _接(身, 問):
    if re.search(',\\s*(?:then\\s*)?$', 身):
        return 身 + (' ' if not 身.endswith(' ') else '') + 問[:1].lower() + 問[1:]
    return 身 + ' ' + 問

def _問物(問):
    m = re.match('^(?:How many|What is the total number of|What was the total number of|What is the number of|Find the total number of)\\s+(?:total\\s+)?(' + _量詞 + '\\s+of\\s+)?([a-z]+)\\b((?:\\s+[a-z]+)?)', 問, re.I)
    if not m:
        return None
    x, 下 = (m.group(2).lower(), m.group(3).strip().lower())
    if x in _停 or x in _助 or x in ('more', 'fewer', 'times', 'total', 'different', 'other', 'extra', 'new', 'old', 'much'):
        return None
    if 下 and 下 not in _停 and (下 not in _助):
        return None
    S = _集()
    if S is None:
        return None
    return (m.group(2), S.正(x), m.group(1) or '')

def _身名詞(身):
    out = []
    for m in re.finditer('(?<![\\w$.])' + _數RE + '(?![\\w.])\\s+(?:' + _量詞 + '\\s+of\\s+)?', 身, re.I):
        i = m.end()
        字們 = []
        for w in re.finditer("[A-Za-z][a-z'-]*", 身[i:]):
            if w.start() != (字們[-1].end() + 1 if 字們 else 0) or w.group(0).lower() in _停 or len(字們) >= 3:
                break
            字們.append(w)
        if not 字們:
            continue
        out.append((i, i + 字們[-1].end(), 身[i:i + 字們[-1].end()]))
    return out
_比 = re.compile('\\b(?:times|twice|thrice|half|as (?:many|much)|ratio|percent|more than|fewer than|less than)\\b|%|\\d:\\d', re.I)
_非名 = set('If There The A An In On At After Before Then When While Now Later Today Yesterday This That These Those Each Every Some All How What Since During Finally First Next Last Christmas Mr Mrs Ms Dr'.split())

def _主人(身, a):
    前 = re.split('[.!?;]', 身[:a])[-1]
    人 = [m.group(0) for m in re.finditer('\\b[A-Z][a-z]+\\b', 前) if not _句成.不是人名(m.group(0), _非名, 前, m.start())]
    return 人[-1] if 人 else None

def _屬(a, x):
    S = _集()
    try:
        r = S.屬於(a, x)
        return r.get('值') == 1
    except Exception:
        return False

def 改寫(q):
    身, 問 = _切(q)
    if not 身 or not 問.endswith('?'):
        return (q, None, False)
    p = _問物(問)
    if not p:
        return (q, None, False)
    x原, x, 量 = p
    if x in ('coin', 'bill', 'money', 'dollar', 'cent') and _錢.search(身):
        return (q, None, False)
    if _比.search(身):
        return (q, None, False)
    S = _集()
    名們 = _身名詞(身)
    if not 名們:
        return (q, None, False)
    for m in re.finditer('(?<![\\w$.])' + _數RE + '(?![\\w.])', 身, re.I):
        後 = 身[m.end():]
        if re.match('\\s+of (?:them|these|those|it|the|his|her|their)\\b', 後):
            continue
        if not re.match('\\s+[A-Za-z]', 後):
            return (q, None, False)
    if len({_主人(身, a) for a, _, _ in 名們} - {None}) > 1:
        return (q, None, False)
    換 = []
    成員數 = 0
    全成員 = True
    for a, b, 原 in 名們:
        n = S.正(原.lower())
        ws = n.split()
        if n == x:
            return (q, None, False)
        if len(ws) > 1 and ws[-1] == x:
            換.append((a, b, 原, '修飾'))
            continue
        if _屬(n, x) or (len(ws) > 1 and _屬(ws[-1], x)):
            換.append((a, b, 原, '成員'))
            成員數 += 1
            continue
        全成員 = False
    if 成員數 == 0:
        return (q, None, False)
    新 = 身
    for a, b, 原, 種 in sorted(換, reverse=True):
        前 = 新[:a]
        已量 = bool(re.search(_量詞 + '\\s+of\\s+$', 前, re.I))
        字 = x原 if 已量 or not 量 else 量 + x原
        新 = 前 + 字 + 新[b:]
    for _, _, 原, 種 in 換:
        if 種 == '成員' and re.search('[a-z]s$', 原):
            新 = re.sub('\\bthe ' + re.escape(原) + '\\b', 'the ' + x原, 新)
    說明 = '、'.join((f"{原}→{x原}（{('去修飾' if 種 == '修飾' else '屬於 ' + x)}）" for _, _, 原, 種 in 換))
    return (_接(新, 問), 說明, 全成員)

def 補總(q):
    身, 問 = _切(q)
    if re.search('\\b(?:in all|in total|total|altogether|combined|left|now|remain|remaining|still|each|more|less|fewer)\\b', 問, re.I):
        return None
    return _接(身, re.sub('\\?$', ' in all?', 問)).strip()
