# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '量升降句'

def _選(xs) -> str:
    return '(?:' + '|'.join(sorted(xs, key=len, reverse=True)) + ')'

def _原(w: str) -> str:
    import 詞形
    w = w.lower()
    return 'be' if w in ('is', 'are', 'was', 'were', 'been') else 詞形.動詞原形(w) or w

def _動詞片語(詞們: list, 表名: str):
    if not 詞們:
        return None
    首 = {詞們[0].lower(), _原(詞們[0])}
    for v in sorted(_表[表名], key=len, reverse=True):
        p = v.split()
        if p[0] in 首 and [w.lower() for w in 詞們[1:len(p)]] == p[1:]:
            return (v, len(p))
    return None
_冠 = '(?:the|a|an|his|her|their|its|my|our|this|that|each|one)'
_飾 = '(?:[a-z-]+ ){0,3}?'
_主 = "(?:(?:the|a|an|this|his|her) )?[A-Za-z][a-z.]*(?: [A-Za-z][a-z]*(?:'s)?(?= [a-z])| [A-Za-z][a-z]*){0,4}"
_斷 = '\\b(?:in|at|on|by|to|from|and|or|than|not|if|when|for|with|was|were|is|are|had|has|that|this|it|he|she|they|the|did|does|cost|will|would|be)\\b'

def _去冠(s: str) -> str:
    return re.sub('(?i)^' + _冠 + ' ', '', (s or '').strip()).lower()
_代 = ('he', 'she', 'it', 'they')

def _淨主(左: str):
    左 = 左.strip()
    m = re.match("(.+?) ((?:at|in|on|from|of) (?:the |a )?[A-Za-z][A-Za-z' 0-9]*)$", 左)
    店 = ''
    if m and (not m[2].startswith('of ')):
        左, 店 = (m[1], m[2])
    if 左.lower() in _代:
        return (None, 店)
    淨 = _去冠(左)
    if not re.fullmatch(_主, 左) or re.search(_斷, 淨) or set(淨.split()) <= set(_表['時詞']) or (淨 in _代):
        return False
    return (淨, 店)

def _量片語(s: str, 任名: bool=False):
    s = s.strip()
    if re.fullmatch('(?i)it|this', s):
        return {'代': True}
    頭 = '[a-z]+' if 任名 else _選(_表['量名'])
    n = re.fullmatch(f'(?i)(?:the |its |their )?(?P<f>{_飾})number of (?P<x>[a-z]+(?: [a-z]+){{0,3}}?)(?: (?:in|at|on|of) (?P<o>{_主}))?', s)
    if n and (not re.search(_斷, n['x'])) and (not re.search(_斷, _去冠(n['o']))):
        名 = 'number of ' + n['x'].lower()
        return {'名': _表['同量名'].get(名, 名), '主': _去冠(n['o']) or None, '飾': (n['f'] or '').strip().lower()}
    if re.fullmatch('(?i)(?:that|this|the|its) number', s):
        return {'名': 'number', '主': None, '飾': ''}
    m = re.fullmatch(f"(?P<o>{_主})(?:'s|(?<=s)') (?P<f>{_飾})(?P<h>{頭})(?: (?:in|at|on|for) [A-Za-z' ]+)?", s, re.I) or re.fullmatch(f'(?:{_冠} )?(?P<f>{_飾})(?P<h>{頭})(?: (?:of|for|in|at|on) (?P<o>{_主}))?', s, re.I)
    if not m or m['h'].lower() == 'number':
        return None
    f, h, o = ((m['f'] or '').strip().lower(), m['h'].lower(), m['o'] or '')
    if h not in _表['量名'] and re.search(_斷, h) or re.search(_斷 + '|\\bof\\b', f) or re.search(_斷, _去冠(o)) or (h in ('it', 'he', 'she', 'they', 'we', 'you', 'i')):
        return None
    主, 時 = (_去冠(o) or None, None)
    if 主 and set(主.split()) <= set(_表['時詞']):
        if "'" not in s:
            return None
        主, 時 = (None, o.lower())
    時字 = [w for w in f.split() if w in _表['時詞']]
    if 時字:
        時 = ' '.join(時字)
    f = ' '.join((w for w in f.split() if w not in 時字 and w not in _表['略飾']))
    if f and f.split()[0] in set(_表['略頭']) - {'first', 'last', 'next', 'late', 'early', 'one'}:
        return None
    if 主 in ('he', 'she', 'it', 'they', 'his', 'her'):
        主 = None
    return {'名': _表['同量名'].get(h, h), '主': 主, '飾': f, '時': 時}

def _換號(s: str):
    import 每句出事實 as M
    數們, 段們, 時 = ([], [(a, b, 新, True) for a, b, 新 in _點名們(s)], set())
    for k, x in enumerate(M._數們(s)):
        數們.append(x)
        if any((a <= x[0] < b for a, b, _, 點 in 段們 if 點)):
            時.add(k)
        else:
            段們.append((x[0], x[1], f'#{k}', False))
    出, 尾 = ('', 0)
    for a, b, 新, _ in sorted(段們):
        if a >= 尾:
            出, 尾 = (出 + s[尾:a] + 新, b)
    return (出 + s[尾:], 數們, 時)
_殼 = "(?:(?:the|a|an|its|his|her|their|[a-z]+ [a-z]+'s|[a-z]+'s) )?(?:[a-z]+ ){0,5}of "

def _值(段: str, 數們):
    段 = 段.strip()
    m = re.match(f'(?i){_殼}(?=#)', 段)
    if m:
        if set(re.findall('[a-z]+', m[0].lower())) & set(_表['略禁']):
            return None
        段 = 段[m.end():]
    m = re.fullmatch(f"(?i)(?:{_選(_表['加註'])} )?#(\\d+)(?: ?(%)| (percent|per cent)|(?: (?:(?:more|additional|extra) )?(?P<u>[a-z]+)(?: (?:celsius|fahrenheit|high|tall|deep|long|wide|above zero))?(?: (?:per|a|an|each|every) (?P<p>[a-z]+))?)?)", 段)
    if not m:
        return None
    k, u = (int(m[1]), (m['u'] or '').lower())
    if u in _表['非單位']:
        return None
    x = 數們[k]
    if not u and (not (m[2] or m[3])) and ('$' not in x[3]) and ('.' not in x[3]) and (0 < x[2] < 1):
        return None
    return {'k': k, '單': _單(u) if u else 'dollar' if '$' in x[3] else None, '每': m['p'], '百': bool(m[2] or m[3])}

def _單(u: str) -> str:
    import 每句出事實 as M
    x = M._幹(u.lower())
    return {'feet': 'foot', 'inches': 'inch', 'people': 'person'}.get(x, x)

def _值略(段: str, 數們):
    詞 = 段.strip().split(' ')
    for j in range(len(詞), 0, -1):
        if (j == len(詞) or _可略(' '.join(詞[j:]))) and (v := _值(' '.join(詞[:j]), 數們)):
            return v
    return None

def _介詞格(尾: str, 數們, 裸可: bool=True):
    介 = {w: 格 for 格 in ('差', '到', '從') for w in _表[格]}
    段 = [x for x in re.split(f'\\s*\\b({_選(介)})\\b\\s*', 尾.strip()) if x is not None]
    出 = {}
    if 段 and 段[0].strip():
        v = _值(段[0], 數們)
        if not v or not 裸可 or (not (v['單'] or v['百'])):
            return None
        出['差'] = v
    for 介詞, x in zip(段[1::2], 段[2::2]):
        v = _值略(x, 數們)
        格 = 介[介詞.lower()]
        if not v or 格 in 出 or (v['百'] and 格 != '差'):
            return None
        出[格] = v
    return 出 or None

def _可略(段: str) -> bool:
    return _可略本(re.sub('(?i)\\b(in|during|by|through|last|this|next|that|each|every|before|after|until|since)( the)? fall\\b', '\\1\\2 autumn', 段))

def _可略本(段: str) -> bool:
    字 = re.findall('[a-z]+', re.sub('\\bMay\\b', 'April', 段).lower())
    if not 字:
        return True
    if '#' in 段 or not re.match(f"(?i){_選(_表['略頭'])}\\b", 段.strip()) or set(字) & set(_表['略禁']):
        return False
    return not _有變(段)

def _有變(段: str) -> bool:
    詞 = re.findall('[A-Za-z]+', 段)
    return any((_動詞片語(詞[i:], 表) for i in range(len(詞)) for 表 in ('升', '降', '使升', '使降', '變字'))) or bool(set((w.lower() for w in 詞)) & set(_表['名詞升'] + _表['名詞降']) - set(_表['時詞']))

def _有得失(s: str) -> bool:
    if not re.search('\\d', s) and (not _換號(s)[1]):
        return False
    詞 = {_原(w) for w in re.findall('[a-z]+', s.lower())}
    動 = {p.split()[0] for 項 in _表['得失'] for p in 項['得'] + 項['失']} | set(_表['來去']['來'] + _表['來去']['去'])
    位 = {w for 項 in _表['得失'] for w in 項['單位']} | set(_表['來去']['物'])
    if 詞 & 動 and re.search('%|\\bpercent\\b', s) and 詞 & {項['量'] for 項 in _表['得失']} | 詞 & {a + 'er' for a in _表['形容量']}:
        return True
    return bool(詞 & 動) and bool({_單(w) for w in re.findall('[a-z]+', s.lower())} & 位)

def _點名們(s: str) -> list:
    import 數詞
    整 = 數詞.整數詞(百=False, 打=False)
    號 = f'(?:\\d+|{_選(整)})'
    n = lambda w: w if w.isdigit() else str(整[w.lower()])
    出 = []
    for 式, 換 in (('\\b(?:in|of|from|to|by|since|during|before|after) (?P<x>(?P<n>(?:19|20)\\d\\d))\\b(?! [a-z]+s\\b)(?![,.]\\d)', lambda m: 'yr' + m['n']), (f'\\b(?P<x>(?P<n>{號})(?::00)? ?(?P<p>[ap])\\.?m\\b\\.?)', lambda m: f"clock{n(m['n'])}{m['p'].lower()}m"), (f"\\b(?P<x>(?P<w>{_選(_表['回合字'])}) (?P<n>{號}))\\b", lambda m: m['w'].lower() + n(m['n'])), (f"\\b(?P<x>(?P<n>{_選(_表['序字'])}) (?P<w>{_選(_表['回合字'])}))\\b", lambda m: m['w'].lower() + str(_表['序字'][m['n'].lower()])), (f"\\b(?:after|at) (?P<x>(?P<n>{號}) (?P<w>{_選(_表['時段位'])})s?)\\b(?! ago| later)", lambda m: m['w'].lower() + n(m['n']))):
        for m in re.finditer(式, s, re.I):
            if not any((a < m.end('x') and m.start('x') < b for a, b, _ in 出)):
                出.append((m.start('x'), m.end('x'), 換(m)))
    return 出

def _點名(s: str) -> str:
    for a, b, 新 in sorted(_點名們(s), reverse=True):
        s = s[:a] + 新 + s[b:]
    return s

def _時段去(s: str):
    用 = set()
    位 = _選(_表['時段位']) + 's?'
    for 式 in (f'(?i)^#(\\d+) (?:[a-z]+ )?{位},', f'(?i)\\b(?:over|in|during|within|after) (?:the (?:next|past|last|following|first) |the )?#(\\d+) (?:[a-z]+ )?{位}\\b,?', f'(?i)(?<!\\w)#(\\d+) {位} (?:ago|later|earlier)\\b,?', "(?i)\\b(?:at|by|before|after|around) #(\\d+)(?: ?[ap]\\.?m\\b\\.?| o'clock),?"):
        while (m := re.search(式, s)):
            用.add(int(m[1]))
            代 = ' at first ' if re.search('(?i)\\bago\\b', m[0]) else ' '
            s = re.sub('\\s+', ' ', s[:m.start()] + 代 + s[m.end():]).strip()
    return (s, 用)

def _標(s: str):
    標 = None
    for 名, 表 in (('現', '現在'), ('初', '最初')):
        m = re.search(f'(?i),? ?\\b{_選(_表[表])}\\b(?! of\\b),?', s)
        if m:
            標, s = (名, re.sub('\\s+', ' ', s[:m.start()] + ' ' + s[m.end():]).strip())
    if re.match('(?i)before\\b', s) and ',' in s:
        標 = '初'
    return (s, 標)

def _剝讀(s: str, 數們, 前主):
    s = re.sub('\\s+', ' ', s.strip().rstrip('.?!,;').strip())
    s = re.sub('(?i)^(?:and|but|so|then)\\b,? ', '', s)
    s, 標 = _標(s)
    詞 = s.split(' ')
    n = len(詞)
    頭們 = [i for i in range(0, min(n, 16)) if i == 0 or _可略(' '.join(詞[:i]).rstrip(','))]
    尾們 = [j for j in range(n, max(0, n - 14), -1) if j == n or _可略(' '.join(詞[j:]))]
    for i, j in sorted(((i, j) for i in 頭們 for j in 尾們 if i < j), key=lambda x: x[0] + n - x[1]):
        段 = ' '.join(詞[i:j]).strip(' ,')
        r = _讀子句(段, 數們, 前主) if 段 else None
        if r:
            return dict(r, 標=r.get('標') or 標, 略=[x for x in (' '.join(詞[:i]).strip(' ,'), ' '.join(詞[j:]).strip(' ,')) if x])
    return None

def _升降(詞: list, 數們, 主=None):
    while 詞 and 詞[0].lower() in ('has', 'have', 'had', 'then', 'also', 'later', 'again', 'suddenly', 'quickly', 'slowly'):
        詞 = 詞[1:]
    被 = bool(詞) and _原(詞[0]) == 'be'
    if 被:
        詞 = 詞[1:]
        if 詞 and 詞[0].lower() in ('been', 'then', 'later'):
            詞 = 詞[1:]
    for 向, 表名 in ((1, '使升'), (-1, '使降')) if 被 else ((1, '升'), (-1, '降')):
        v = _動詞片語(詞, 表名)
        if v:
            格 = _介詞格(' '.join(詞[v[1]:]), 數們)
            return dict(格, 型='變', 向=向) if 格 else None
    v = None if 被 else _動詞片語(詞, '兩端動')
    格 = v and _介詞格(' '.join(詞[v[1]:]), 數們, 裸可=False)
    if 格 and set(格) == {'從', '到'} and (數們[格['從']['k']][2] != 數們[格['到']['k']][2]):
        return dict(格, 型='變', 向=1 if 數們[格['到']['k']][2] > 數們[格['從']['k']][2] else -1)
    return None

def _得失(s: str, 詞: list, 數們, 前主):
    來 = _表['來去']
    m = re.fullmatch(f"(?i)(?P<v>#\\d+)(?: {_選(來['飾'])})? (?P<x>{_選(來['物'])})(?:s|ren)? (?:had )?(?P<動>[a-z]+)(?: (?:the|this|that) (?:[a-z]+ )?(?:club|group|team|choir|band|class|gym))?", s)
    if m:
        向 = 1 if _原(m['動']) in 來['來'] else -1 if _原(m['動']) in 來['去'] else 0
        return {'型': '變', '向': 向, '差': {'k': int(m['v'][1:]), '單': 'member', '每': None, '百': False}, '量': {'名': 來['算作'], '主': None, '飾': ''}, '來去': True} if 向 else None
    for i in range(0, min(len(詞), 11)):
        左 = ' '.join(詞[:i])
        右 = [w for w in 詞[i:]]
        while 右 and 右[0].lower() in ('then', 'also', 'has', 'had', 'later'):
            右 = 右[1:]
        for 項 in _表['得失']:
            for 向, 動們 in ((1, 項['得']), (-1, 項['失'])):
                for p in 動們:
                    p = p.split()
                    if not 右 or _原(右[0]) != p[0] or [w.lower() for w in 右[1:len(p)]] != p[1:]:
                        continue
                    尾 = ' '.join(右[len(p):])
                    b = re.fullmatch(f"(?i)(#\\d+ ?(?:%|percent)) (?:of (?:its|his|her|their) (?:[a-z]+ )?{項['量']}|{_選([a for a, n in _表['形容量'].items() if n == 項['量']] or ['-'])}er)", 尾)
                    v = _值(b[1] if b else re.sub('(?i) taller$', '', 尾), 數們)
                    if not v or v['每'] or v['百'] != bool(b) or (not b and v['單'] not in 項['單位']):
                        continue
                    if 左.lower() == 'after':
                        return {'型': '變', '向': 向, '差': v, '量': {'後文': True, '名': '', '飾': ''}, '得失': True}
                    if 左.lower() in ('before', 'when', 'once'):
                        return None
                    if 左.lower() in ('', 'the'):
                        return {'型': '變', '向': 向, '差': v, '量': dict(前主 or {'後文': True, '名': '', '飾': ''}), '得失': True, '動': ' '.join(右[:len(p)])}
                    主 = _淨主(左)
                    if not 主:
                        return None
                    return {'型': '變', '向': 向, '差': v, '量': {'名': 項['量'], '主': 主[0], '飾': ''}, '店': 主[1], '得失': True, '動': ' '.join(右[:len(p)]), '代人': 左.lower() in ('he', 'she')}
    return None

def _刻(q):
    if not q or q.get('代') or (not q['飾']):
        return (q, None)
    標, 留 = (None, [])
    for w in q['飾'].split():
        if w in _表['舊'] and w not in ('first', 'regular'):
            標 = '初'
        elif w in _表['新'] or (w.endswith(('ed', 'en')) and any((_動詞片語([w], 表) for 表 in ('升', '降', '使升', '使降')))):
            標 = '現'
        else:
            留.append(w)
    return (dict(q, 飾=' '.join(留)), 標)

def _讀子句(s: str, 數們, 前主):
    r = _讀子句本(s, 數們, 前主)
    if not r:
        return None
    q, 標 = _刻(r['量'])
    if r['型'] == '變':
        return None if 標 == '初' else dict(r, 量=q)
    return dict(r, 量=q, 標=標 or r.get('標'))

def _讀子句本(s: str, 數們, 前主):
    詞 = s.split()
    if not 詞:
        return None
    m = re.fullmatch('(?i)(?:after|with|following) an? (?P<v>#\\d+(?: ?%| [a-z]+)?) (?P<n>[a-z]+)', s)
    向 = m and (1 if m['n'].lower() in _表['名詞升'] else -1 if m['n'].lower() in _表['名詞降'] else 0)
    if 向 and (v := _值(m['v'], 數們)):
        return {'型': '變', '向': 向, '差': v, '量': {'後文': True, '飾': '', '名': ''}}
    m = re.fullmatch('(?i)after ((?:[a-z]+ing)(?: (?:up|down))? .+)', s)
    if m and (r := _升降(m[1].split(), 數們)):
        return dict(r, 量={'後文': True, '飾': '', '名': ''})
    if (m := re.fullmatch('(?i)(?:after |by |then )?([a-z]+ing .+)', s)):
        g = _得失(m[1], m[1].split(), 數們, None) or _升降(m[1].split(), 數們)
        if g:
            return dict(g, 量={'後文': True, '名': '', '飾': ''})
    g = _得失(s, 詞, 數們, 前主)
    if g:
        return g
    r = _升降(詞, 數們)
    if r:
        return dict(r, 量=前主) if 前主 else None
    if _原(詞[0]) in ('reach', 'stand') and 前主 and (v := _值(re.sub('(?i)^at ', '', ' '.join(詞[1:])), 數們)) and (not v['百']):
        return {'型': '態', '值': v, '量': 前主, '現式': True}
    m = re.fullmatch(f"(?i){_選(_表['結果動'])} (?P<q>.+?) (?:(?:down|up|back) )?(?:to )?(?P<v>#.+)", s)
    if m:
        q, v = (_量片語(m['q']), _值(m['v'], 數們))
        return {'型': '態', '值': v, '量': q, '現式': True} if q and v and (not v['百']) else None
    m = re.fullmatch(f'(?i)there (?P<b>is|was|are|were) (?P<v>#\\d+) (?P<x>members|residents)(?: (?:in|at) (?P<o>{_主}))?', s)
    if m:
        return {'型': '態', '值': {'k': int(m['v'][1:]), '單': _單(m['x']), '每': None, '百': False}, '量': {'名': _表['帶數']['物'][m['x'].lower()], '主': _去冠(m['o']) or None, '飾': ''}, '現式': m['b'].lower() in ('is', 'are')}
    m = re.fullmatch('(?i)there (?:is|was|has been|were) an? (.+)', s)
    if m:
        t = re.fullmatch('(?P<n>[a-z]+) of (?P<v>#\\d+.*?) (?:in|to) (?P<q>.+)', m[1], re.I)
        向 = t and (1 if t['n'].lower() in _表['名詞升'] else -1 if t['n'].lower() in _表['名詞降'] else 0)
        if 向 and (v := _值(t['v'], 數們)) and (q := _量片語(t['q'])):
            return {'型': '變', '向': 向, '差': v, '量': q}
        return None
    for i in range(0, min(len(詞), 12)):
        左, 右 = (' '.join(詞[:i]), 詞[i:])
        r = _升降(右, 數們) if i else None
        if r:
            去 = [w for w in 右 if w.lower() not in ('has', 'have', 'had', 'then', 'also', 'later')]
            專 = any((_動詞片語(去, 表) and _動詞片語(去, 表)[0] in _表['專動'] for 表 in ('升', '降')))
            q = _量片語(左, 任名=專)
            單 = next((r[格]['單'] for 格 in ('從', '到', '差') if 格 in r and r[格]['單']), None)
            if not q and 單 and (單 + 's' in ('members', 'residents')) and re.fullmatch(_主, 左) and (not re.search(_斷, _去冠(左))):
                名 = f'number of {單}s'
                q = {'名': _表['同量名'].get(名, 名), '主': _去冠(左), '飾': ''}
            return dict(r, 量=q) if q else None
        for 向, 表名 in ((1, '使升'), (-1, '使降')):
            v = _動詞片語(右, 表名)
            if not v or _有變(左) or re.search('#|\\b(?:not|never|if|when|and|or)\\b', 左, re.I):
                continue
            尾 = ' '.join(右[v[1]:])
            for m in re.finditer(f"\\b{_選(_表['差'] + _表['到'] + _表['從'])}\\b", 尾, re.I):
                q, 格 = (_量片語(尾[:m.start()]), _介詞格(尾[m.start():], 數們, 裸可=False))
                if q and 格:
                    return dict(格, 型='變', 向=向, 量=q)
        for 動們, 現式 in () if not i else ((_表['起值動'], False), (_表['現值動'], None)):
            for p in 動們:
                p = p.split()
                if _原(右[0]) != p[0] or [w.lower() for w in 右[1:len(p)]] != p[1:]:
                    continue
                v = _值(re.sub(f"(?i)^(?:(?:the|this|that|last) {_選(_表['時詞'])} )?(?:at|with) ", '', ' '.join(右[len(p):])), 數們)
                q = _量片語(左)
                if v and q and (not v['百']):
                    return {'型': '態', '值': v, '量': q, '現式': 右[0].lower() in ('is', 'are', 'stands', 'reached', 'reaches') if 現式 is None else False, '標': '初' if 現式 is False else None}
        for p, 量 in _表['動詞量'].items():
            p = p.split()
            if i and _原(右[0]) == p[0] and ([w.lower() for w in 右[1:len(p)]] == p[1:]):
                v, 主 = (_值(' '.join(右[len(p):]), 數們), _淨主(左))
                if v and (not v['百']) and 主:
                    return {'型': '態', '值': v, '量': {'名': 量, '主': 主[0], '飾': ''}, '現式': 右[0].lower().endswith('s'), '店': 主[1]}
        for p in _表['帶數']['動'] if i else ():
            p = p.split()
            中 = '' if len(p) == 1 else '(?:[A-Za-z]+ ){0,8}' + p[1] + ' '
            if _原(右[0]) != p[0] or not (m := re.fullmatch(f"(?i){中}(?P<v>#\\d+) (?:[a-z]+ )?(?P<x>{_選(_表['帶數']['物'])})(?: (?:at|in|on) .*)?", ' '.join(右[1:]))) or (not (主 := _淨主(re.sub('(?i) had$', '', 左)))):
                continue
            末 = p[0] in _表['帶數']['末動']
            return {'型': '態', '值': {'k': int(m['v'][1:]), '單': _單(m['x']), '每': None, '百': False}, '量': {'名': _表['帶數']['物'][m['x'].lower()], '主': 主[0], '飾': ''}, '店': 主[1], '代人': 左.lower() in ('he', 'she'), '現式': 末 or 右[0].lower() in ('have', 'has'), '標': '現' if 末 else '初' if len(p) > 1 else None}
        if i and _原(右[0]) in _表['形容動'] and (m := re.fullmatch(f"(?i)(?P<v>#\\d+ [a-z]+) (?P<a>{_選(_表['形容量'])})", ' '.join(右[1:]))) and (主 := _淨主(左)) and (v := _值(m['v'], 數們)):
            return {'型': '態', '值': v, '量': {'名': _表['形容量'][m['a'].lower()], '主': 主[0], '飾': ''}, '店': 主[1], '現式': 右[0].lower() in ('is', 'are')}
    m = re.fullmatch(f"(?i)(?P<左>[^#]+?) (?:a|an) (?P<q>{_飾}{_選(_表['量名'])}) of (?P<v>#.+)", s)
    if m and (not _有變(m['左'])) and (not set(re.findall('[a-z]+', m['左'].lower())) & set(_表['略禁'])):
        q, v = (_量片語(m['q']), _值(m['v'], 數們))
        if q and v and (not v['百']):
            h = re.fullmatch(f'({_主}) (?:had|has|got|earned)', m['左'])
            if h and (not q['主']) and (not re.search(_斷, _去冠(h[1]))):
                q = dict(q, 主=_去冠(h[1]))
            return {'型': '態', '值': v, '量': q, '現式': False}
    m = re.fullmatch(f"(?i)[^#]+? (?:pays|paid|pay) (?P<v>#\\d+(?: [a-z]+)?) (?:in|for) (?P<q>{_飾}{_選(_表['量名'])})", s)
    if m and (q := _量片語(m['q'])) and (v := _值(m['v'], 數們)):
        return {'型': '態', '值': v, '量': q, '現式': False}
    return None

def _子句們(s: str, 數們, 前主):
    片 = [x for x in re.split('(;|,|\\b(?:and|but|so)\\b)', s.strip().rstrip('.?!')) if x.strip()]
    出, 首略, 待, i = ([], [], [], 0)
    while i < len(片):
        for j in range(i + 1, len(片) + 1):
            段 = re.sub('\\s+', ' ', ' '.join(片[i:j])).strip(' ,;').replace(' ,', ',')
            if re.fullmatch('(?i)(?:and|but|so)?', 段):
                break
            r = _剝讀(段, 數們, {'代': True, '同句': True} if 出 else 前主)
            if not r and 出 and 出[-1].get('動') and re.match('(?i)(?:and )?#', 段):
                r = _剝讀(出[-1]['動'] + ' ' + re.sub('(?i)^and ', '', 段), 數們, {'代': True, '同句': True})
            if r:
                出.append(dict(r, 文=段, 略=待 + r['略']))
                待 = []
                break
        else:
            j, 段 = (i + 1, re.sub('\\s+', ' ', 片[i]).strip(' ,;'))
            淨 = re.sub('(?i)^(?:and|but|so) ', '', 段)
            if '#' in 段 or not _可略(淨):
                return None
            (待 if 出 else 首略).append(淨)
        i = j
    for x, y in reversed(list(zip(出, 出[1:]))):
        if x['量'].get('後文'):
            x['量'] = y['量']
            if y['型'] == '態':
                y['標'] = '現'
    if 出 and 待:
        出[-1]['略'] = 出[-1]['略'] + 待
    if 出 and 首略:
        for x in 出[1:]:
            if x['略']:
                break
            x['略'] = list(首略)
        出[0]['略'] = 首略 + 出[0]['略']
        if 出[0]['型'] == '態' and re.match('(?i)before\\b', 首略[0]):
            出[0]['標'] = '初'
    return 出 or None

def _讀問句(問: str, 單們=()):
    return _讀問句本(re.sub('(?i)\\b(?:right|just|immediately|shortly) (?=after\\b|before\\b)', '', 問), 單們)

def _讀問句本(問: str, 單們=()):
    s = re.sub('\\s+', ' ', _點名(問).strip().rstrip('?').strip())
    出 = {'單': None, '合': False, '時': None, '側': None}
    for u in sorted(單們, key=len, reverse=True):
        頭 = re.escape(u.split(' per ')[0])
        複 = {'foot': 'feet', 'inch': 'inches', 'person': 'people'}.get(u.split(' per ')[0], 頭 + 's?')
        尾 = ' per ' + re.escape(u.split(' per ')[1]) if ' per ' in u else ''
        m = re.search(f'(?i),? in (?:{複}|{頭})(?: (?:celsius|fahrenheit))?{尾}\\b', s)
        if m:
            s = (s[:m.start()] + s[m.end():]).strip()
            break
    合 = re.search(f"(?i),? {_選(_表['合計'])}$", s)
    if 合:
        s, 出['合'] = (s[:合.start()], True)
    if (m := re.fullmatch(f"(?i)how many (?:more )?(?P<u>[a-z]+) (?:(?P<a>{_選(_表['形容量'])})er |more )?(?:did|was|were|does|is) (?P<o>{_主}?)(?: (?P<v>weigh|have))? (?P<t>(?:at|in|on|after|by) .+?) than (?P<t2>(?:at|in|on|before|after) .+)", s)):
        物, 主 = (m['u'].lower(), _淨主(m['o']))
        名 = _表['形容量'].get((m['a'] or '').lower()) or ('weight' if (m['v'] or '').lower() == 'weigh' else _表['帶數']['物'].get(物))
        if 名 and 主:
            return dict(出, 問='差', 量={'名': 名, '主': 主[0], '飾': ''}, 單=物, 時=m['t'], 時2=m['t2'])
    幾 = '(?P<w>how much|how many (?P<u>[a-z]+)(?: (?:celsius|fahrenheit))?(?: per [a-z]+)?|what percent(?:age)?)'
    m = re.fullmatch(f'(?i)(?:by )?{幾} (?P<be>did|does|has|have|was|were|is|are) (?P<r>.+)', s)
    if m and (r := _問變(m, 出)):
        return r
    m = re.fullmatch('(?i)what (?:is|was) the (?P<f>total |percent |percentage )?(?P<n>[a-z]+) in (?P<q>.+)', s)
    if m and (q := _量片語(m['q'], 任名=True)):
        n = m['n'].lower()
        d = 1 if n in _表['名詞升'] else -1 if n in _表['名詞降'] else 0 if n in _表['中性'] else None
        if d is not None:
            f = (m['f'] or '').strip().lower()
            return dict(出, 問='百分' if f.startswith('percent') else '變', 向=d, 量=q, 合=f == 'total' or 出['合'])
    if 出['合']:
        return None
    if re.match('(?i)by ', s) or 'percent' in s.lower():
        return None
    return _問態(s, 出)

def _問變(m, 出):
    詞, 被 = (m['r'].split(' '), m['be'].lower() in ('was', 'were', 'is', 'are'))
    if m['u'] and (not 被):
        for 項 in _表['得失']:
            for d, 動們 in ((1, 項['得']), (-1, 項['失'])):
                for p in 動們 if _單(m['u']) in 項['單位'] else ():
                    h = re.fullmatch(f'(?i)(?P<o>{_主}) {p}(?: (?P<尾>.+))?', m['r'])
                    主 = h and _淨主(h['o'])
                    if 主 and (not h['尾'] or re.fullmatch(_選(_表['合計']), h['尾'], re.I)):
                        return dict(出, 問='變', 向=d, 量={'名': 項['量'], '主': 主[0], '飾': ''}, 單=m['u'], 合=出['合'] or bool(h['尾']))
    for i in range(1, len(詞)):
        for d, 表名 in ((1, '使升'), (-1, '使降')) if 被 else ((1, '升'), (-1, '降'), (0, '中性')):
            v = _動詞片語(詞[i:], 表名)
            if not v:
                continue
            q, 尾 = (_量片語(' '.join(詞[:i]), 任名=v[0] in _表['專動'] + _表['中性']), ' '.join(詞[i + v[1]:]))
            尾 = re.sub('(?i)^by\\b ?', '', 尾)
            if q and (not q.get('代')) and (not 尾 or _可略(尾) or (re.match('(?i)from ', 尾) and (not _有變(尾)) and ('#' not in 尾))):
                return dict(出, 問='百分' if 'percent' in m['w'].lower() else '變', 向=d, 量=q, 單=m['u'], 時=尾 or None)
    return None

def _問態(s: str, 出):
    s, 標 = _標(s)
    新, 舊 = (_選(_表['新']), _選(_表['舊']))
    詞 = s.split(' ')
    for j in range(len(詞), 2, -1):
        身, 尾 = (' '.join(詞[:j]), ' '.join(詞[j:]))
        if 尾 and (not re.match(f"(?i)(?:{_選(_表['略頭'])}|the (?:day|night|week|month|year))\\b", 尾)):
            continue
        if set(re.findall('[a-z]+', re.sub('\\bMay\\b', 'April', 尾).lower())) & set(_表['略禁']) - {'per'} - {'half'} or '#' in 尾:
            continue
        q = be = u = 側 = None
        形 = re.fullmatch(f"(?i)how (?:many (?P<u>[a-z]+) )?(?P<a>{_選(_表['形容量'])}) (?P<be>is|are|was|were|will) (?P<o>{_主})(?: be)?", 身)
        if 形 and (not _量片語(形['o'])):
            主 = _去冠(形['o'])
            q, be, u = ({'名': _表['形容量'][形['a'].lower()], '主': None if 主 in _代 else 主, '飾': ''}, 形['be'].lower(), 形['u'])
        elif (m := re.fullmatch('(?i)(?:what|how much|how high|how tall|how long|how heavy|how many (?P<u>[a-z]+)) (?P<be>is|was|were|are|will) (?P<q>.+?)(?: be)?', 身)):
            片, be, u = (m['q'], m['be'].lower(), m['u'])
            if (a := re.search(f'(?i)\\b(?P<x>{新}|{舊}) ', 片)):
                側, 片 = ('前' if re.fullmatch(舊, a['x'], re.I) else '後', 片[:a.start()] + 片[a.end():])
            q = _量片語(片)
            if not q and u and (p := re.fullmatch(f'(?i)(?:there )?(?:in|at|on) (?P<o>{_主})|there|(?P<adj>[a-z]+)', 片)):
                q = {'名': 'number of ' + u.lower(), '主': _去冠(p['o']) or None, '飾': '', '數物': u.lower()}
                u = None
        elif (m := re.fullmatch(f'(?i)how many (?P<u>[a-z]+) (?:lived?|attended|visited|belonged) (?:in |to |at )?(?P<o>{_主})', 身)):
            q, be = ({'名': 'number of ' + m['u'].lower(), '主': _去冠(m['o']), '飾': '', '數物': m['u'].lower()}, 'did')
        elif (m := re.fullmatch(f'(?i)(?:what|how (?:much|many (?P<u>[a-z]+))) (?:does|did|do|will) (?P<o>{_主}) (?P<v>cost|weigh|have)', 身)):
            if m['v'].lower() in _表['動詞量']:
                q, u = ({'名': _表['動詞量'][m['v'].lower()], '主': _去冠(m['o']), '飾': ''}, m['u'])
                if q['主'] in ('it', 'he', 'she', 'they'):
                    q = None
            elif m['u']:
                物 = _表['帶數']['物'].get(m['u'].lower())
                q = {'名': 物, '主': _去冠(m['o']), '飾': ''} if 物 else {'名': 'number of ' + m['u'].lower(), '主': _去冠(m['o']), '飾': '', '數物': m['u'].lower()}
                if q['主'] in _代:
                    q['主'] = None
            be = 'do' if re.search('(?i)^(?:what|how \\S+(?: \\S+)?) do(?:es)? ', 身) else 'did'
        if not q or q.get('代') or re.search(_斷, q['主'] or ''):
            continue
        尾 = 尾 or q.get('時') or ''
        側2 = {'現': '後', '初': '前'}.get(標)
        if 側 and 側2 and (側 != 側2):
            return None
        if not (側 or 側2 or 尾 or (be in ('is', 'are', 'will', 'do'))):
            continue
        return dict(出, 問='態', 量=q, 單=u, 時=尾 or None, 側=側 or 側2)
    return None

def _同主(a, b) -> bool:
    if a == b:
        return True
    if not a or not b:
        return False
    x, y = (a.split(), b.split())
    短, 長 = (x, y) if len(x) <= len(y) else (y, x)
    return set(短) <= set(長) and (短[-1] == 長[-1] or ' of ' in f' {長} ' or 短[-1] in 長)

def _認量(q, 已: list, 前主鍵):
    if q.get('代'):
        return 前主鍵 if 前主鍵 and (len(已) == 1 or q.get('同句')) else '歧義'
    同 = [k for k in 已 if k[0] == q['名'] or (q['名'] == 'number' and k[0].startswith('number of ')) or (q.get('數物') and (k[0] == 'number of ' + q['數物'] or k[0].startswith('number of ' + q['數物'] + ' ') or (_表['問數'].get(q['數物']) and k[0] in _表['問數'][q['數物']])))]
    飾 = set(q['飾'].split())
    同 = [k for k in 同 if not 飾 or not k[2] or 飾 <= set(k[2].split()) or (飾 >= set(k[2].split()))]
    if not q['主'] and 飾:
        主同 = [k for k in 已 if k[0] == q['名'] and k[1] and _同主(k[1], q['飾'])]
        if len(主同) == 1:
            return 主同[0]
    if q['主']:
        準 = [k for k in 同 if _同主(k[1], q['主'])]
        if 準:
            return 準[0] if len(準) == 1 else '歧義'
        if len(同) == 1 and 同[0][1] and (q['主'] in _表['泛主']) and (q['主'] != 'team' or 同[0][1].endswith('s')):
            return 同[0]
        空 = [k for k in 同 if k[1] is None]
        return '補主' if len(同) == 1 and 空 else None
    if len(同) > 1 and 飾:
        同 = [k for k in 同 if k[2]] or 同
    return 同[0] if len(同) == 1 else '歧義' if 同 else None

def _詞集(s: str) -> set:
    虛 = {'the', 'a', 'an', 'in', 'on', 'of', 'at', 'by', 'after', 'before', 'that', 'those', 'these', 'this', 'end', 'during', 'over', 'it', 'its', 'and', 'as', 'when', 'once', 'for', 'from', 'to', 'was', 'were', 'is', 'had', 'last'} - {'last', 'this'}
    return {w for w in re.findall('[a-z]+[0-9]*[a-z]*', s.lower()) if w not in 虛}
_規劃快: dict = {}

def _補頭(句們: tuple, 原文: str) -> tuple:
    if not 原文:
        return (句們, (0,) * len(句們))
    文, 低, 位, 出, 移 = (原文, 原文.lower(), 0, [], [])
    for 句 in 句們:
        核 = 句.strip().rstrip('.?!').lower()
        i = 低.find(核, 位)
        頭 = 文[位:i] if i >= 0 else ''
        頭 = re.split('(?<=[.!?;])\\s+', 頭)[-1].strip(' ,;')
        頭 = re.sub('(?i)^(?:and|but|so)\\b[ ,]*', '', 頭)
        if i >= 0 and 頭 and re.match('[A-Za-z]', 頭) and (_可略(_點名(頭)) or re.match('(?i)(?:after|when|once)$', 頭)) and (len(頭.split()) <= 14):
            新 = 頭 + ('' if re.fullmatch('(?i)after|when|once', 頭) else ',') + ' ' + 句
            出.append(新)
            移.append(len(新) - len(句))
        else:
            出.append(句)
            移.append(0)
        if i >= 0:
            位 = i + len(核)
    問 = re.split('(?<=[.!?])\\s+', 文.strip())[-1]
    if 出 and 問 != 出[-1] and 問.lower().startswith(句們[-1].strip().rstrip('?').lower()):
        出[-1], 移[-1] = (問, 0)
    return (tuple(出), tuple(移))

def _規劃(句們: tuple):
    if 句們 not in _規劃快:
        _規劃快.clear()
        _規劃快[句們] = _規劃本(句們)
    return _規劃快[句們]

def _規劃本(句們: tuple):
    if len(句們) < 2 or not any((_有變(s) or _有得失(s) for s in 句們[:-1])):
        return None
    表, 已, 前主鍵, 件, 待後 = ({}, [], None, [], [])
    未讀 = []
    for i, 句 in enumerate(句們[:-1]):
        文, 數們, 點數 = _換號(句)
        文, 時數 = _時段去(文)
        時數 |= 點數
        構們 = _子句們(文, 數們, {'代': True} if 前主鍵 else None)
        if 構們 and {r[格]['k'] for r in 構們 for 格 in _格 if 格 in r} | 時數 != set(range(len(數們))):
            構們 = None
        if not 構們:
            未讀.append(句)
            continue
        if any((r['量'].get('後文') for r in 構們)) or 待後:
            if all((r['量'].get('後文') for r in 構們)):
                待後 = 待後 + 構們
                表[i] = {'構': 構們, '數': 數們, '時數': 時數}
                continue
            if any((r['量'].get('後文') for r in 構們)):
                return None
            for x in 待後:
                x['量'] = dict(構們[0]['量'])
            k = _認量(構們[0]['量'], 已, 前主鍵)
            if k in ('歧義', '補主') or (k is None and 構們[0]['量'].get('代')):
                return None
            if k is None:
                q = 構們[0]['量']
                k = (q['名'], q['主'], q['飾'])
                已.append(k)
            for x in 待後:
                x['鍵'] = 前主鍵 = k
                件.append((i - 1, x))
            待後 = []
        for r in 構們:
            q = r['量']
            k = _認量(q, 已, 前主鍵)
            if k == '歧義':
                return None
            if k in (None, '補主'):
                if k == '補主':
                    k = next((x for x in 已 if x[0] == q['名'] and x[1] is None))
                else:
                    k = (q['名'], q['主'], q['飾'])
                    已.append(k)
            r['鍵'] = 前主鍵 = k
            件.append((i, r))
        表[i] = {'構': 構們, '數': 數們, '時數': 時數}
    if 待後 or not any((r['型'] == '變' for _, r in 件)):
        return None
    名們 = {w for k in 已 for w in k[0].split()} - {'of', 'number'}
    位們 = {w for 項 in _表['得失'] if any((k[0] == 項['量'] for k in 已)) for w in 項['單位']} | ({'member'} if any(('members' in k[0] for k in 已)) else set())
    if any((set(map(_單, re.findall('[a-z]+', 句.lower()))) & 位們 for 句 in 未讀)):
        return None
    if any((r.get('代人') for _, r in 件)):
        import 句子成分
        主們 = {w for k in 已 for w in (k[1] or '').split()}
        if any((句子成分.是人名(w) and _原(w) == w.lower() and (w.lower() not in _表['量名']) and (w.lower() not in 主們) for 句 in 句們[:-1] for w in re.findall('(?:^|\\band |\\bwhile |\\b(?:[Hh]is|[Hh]er) [a-z]+ )([A-Z][a-z]+)(?= (?:[a-z]+ed|had|has|won|is|was|got|and|joined)\\b)', 句))):
            return None
    if any((r.get('得失') and set(re.findall('[a-z]+', ' '.join(r['略']).lower())) & {w for k in 已 if k != r['鍵'] for w in (k[1] or '').split()} for _, r in 件)):
        return None
    for 句 in 未讀:
        講 = set(re.findall('[a-z]+', 句.lower())) & (名們 | {'it'})
        if 講 and (_有變(句) or (講 - {'it'} and re.search('\\d', 句))):
            return None
    略句 = {i for i, 句 in enumerate(句們[:-1]) if i not in 表 and (not re.search('\\d', 句)) and (not _換號(句)[1]) and (not _有變(句)) and (not set(re.findall('[a-z]+', 句.lower())) & set(_表['影響字'] + _表['略禁'] + ['it']) - {'every', 'each'}) and (not set(re.findall('[a-z]+', 句.lower())) & 名們)}
    單們 = {_全單(r[格]) for _, r in 件 for 格 in _格 if 格 in r and r[格]['單']}
    問 = _讀問句(句們[-1], 單們)
    if not 問:
        return None
    鍵 = _認量(問['量'], 已, None)
    if 鍵 in (None, '歧義'):
        return None
    if 鍵 == '補主':
        鍵 = next((x for x in 已 if x[0] == 問['量']['名'] and x[1] is None))
    本 = [r for _, r in 件 if r['鍵'] == 鍵]
    if any((r['型'] == '態' and r['標'] == '現' and any((x['型'] == '變' for x in 本[i + 1:])) for i, r in enumerate(本))):
        return None
    單 = {r[格]['單'] for r in 本 for 格 in _格 if 格 in r and (not r[格]['百']) and r[格]['單']}
    態每 = {r[格]['每'] for r in 本 for 格 in ('值', '到', '從') if 格 in r}
    if len(單) > 1 or len(態每 - {None}) > 1 or any((r['差']['每'] and r['差']['每'] not in 態每 for r in 本 if '差' in r)):
        return None
    if 問['單'] and 單 and (_單(問['單']) not in 單):
        return None
    if len({p for r in 本 for p in _地們(r['略'] + [r.get('店') or ''])}) > 1:
        return None
    if any((r['型'] == '態' and any((x['型'] == '變' for x in 本[i + 1:])) and re.search('(?i)\\b(?:at|by) the end of\\b', ' '.join([r['文'], *r['略']])) for i, r in enumerate(本))):
        return None
    過 = set(_表['先後字']['過去'])
    昔 = [bool(過 & set(re.findall('[a-z]+', ' '.join(r['略']).lower()))) for r in 本 if r['型'] == '變']
    if any((not a and b for a, b in zip(昔, 昔[1:]))):
        return None
    序 = [n for r in 本 for n, 字 in enumerate(_表['先後字'].values()) if set(re.findall('[a-z]+', ' '.join(r['略']).lower())) & set(字)]
    if any((a > b for a, b in zip(序, 序[1:]))) or (any((re.search('(?i)\\bfrom [a-z]+ to [a-z]+', x) for r in 本 for x in r['略'])) and len(本) > 1):
        return None
    管 = _表['別人管']
    問 = dict(問, 鍵=鍵, 句=句們[-1])
    if 問['問'] in ('態', '差'):
        點 = _定點(問, 本)
        if 點 is None:
            return None
        問['點'] = 點
        if 問['問'] == '差':
            問['點2'] = _定點(dict(問, 時=問['時2']), 本)
            if 問['點2'] is None:
                return None
    return {'句': 表, '問': 問, '略句': 略句, '單': {k: next((r[格]['單'] for _, r in 件 if r['鍵'] == k for 格 in _格 if 格 in r and r[格]['單']), None) for k in 已}}
_格 = ('差', '到', '從', '值')

def _全單(v) -> str:
    return v['單'] + (f" per {v['每']}" if v['每'] else '')

def _地們(略: list) -> set:
    出 = set()
    for x in 略:
        m = re.match('(?i)(?:at|in|near) (.+)', x)
        if m and (not _詞集(m[1]) & set(_表['時詞'])) and (not re.search(f"(?i)[a-z]\\d|\\b{_選(_表['回合字'])}\\b", m[1])):
            出.add(m[1].lower())
    return 出

def _兩端(r) -> tuple:
    起, 訖 = (set(), set())
    for x in [*r['略'], r['文']]:
        for m in re.finditer('(?i)\\b(?:between ([^#,]+?) and|from ([^#,]+?) to) ([^#,]+)', x):
            起 |= _詞集(m[1] or m[2])
            訖 |= _詞集(m[3])
    if '從' in r and '到' in r:
        for m in re.finditer("(?i)\\b(from|to) (?:[a-z' ]*?of )?#\\d+(.*?)(?=\\b(?:from|to) (?:[a-z' ]*?of )?#|$)", r['文']):
            if m[1].lower() == 'from':
                起 |= _詞集(m[2])
            else:
                訖 |= _詞集(m[2])
    return (起 - 訖, 訖 - 起)

def _定點(問, 本):
    變 = [i for i, r in enumerate(本) if r['型'] == '變']
    if not 變:
        return None
    時, 側 = (問['時'], 問['側'])
    末 = (len(本) - 1, '後')
    首 = (0, '前')
    if 時 and re.fullmatch(_選(_表['問末']), 時, re.I):
        時, 側 = (None, 側 or '後')
    if not 時:
        return 首 if 側 == '前' else 末
    前 = re.match('(?i)before\\b', 時) is not None or re.search('(?i)\\bbefore$', 時) is not None
    if 側 == '後' and 前 or (側 == '前' and re.match('(?i)after\\b', 時)):
        return None
    if 側 == '前':
        return 首
    m = re.fullmatch(f"(?i)(?:before|after) (?:(?:the|this|that|its) (?P<n>{_選([*_表['名詞升'], *_表['名詞降'], *_表['中性']])})|(?:it|the [a-z ]+?) (?P<v>[a-z]+(?: up| down)?))(?P<尾> (?:in|on|at|during) .+)?", 時)
    向 = None
    if m:
        n = (m['n'] or '').lower()
        向 = 1 if n in _表['名詞升'] else -1 if n in _表['名詞降'] else 0 if n in _表['中性'] else None
        for d, 表名 in ((1, '升'), (-1, '降'), (1, '使升'), (-1, '使降'), (0, '中性')):
            if m['v'] and 向 is None and _動詞片語(m['v'].split(), 表名):
                向 = d
        if 向 is None and m['v']:
            m = None
    if 向 is not None and m:
        同 = [i for i in 變 if (not 向 or 本[i]['向'] == 向) and (not m['尾'] or _詞集(m['尾']) <= _詞集(' '.join([本[i]['文'], *本[i]['略']])))]
        return (同[0], '前' if 前 else '後') if len(同) == 1 else None
    集 = _詞集(時)
    對 = [i for i, r in enumerate(本) if 集 and 集 <= _詞集(' '.join([r['文'], *r['略']]))]
    if len(對) == 1:
        i = 對[0]
        if 本[i]['型'] == '態' and 變 and (i < 變[0]) and re.match('(?i)(?:at|by|in) the (?:very )?end of\\b', 時):
            return 末
        if 本[i]['型'] == '態' and 變 and (i < 變[0]) and re.match('(?i)(?:in |by )?this\\b|today\\b', 時) and re.search('(?i)\\b(?:is|are|do|does)\\b', 問['句']) and re.search('(?i)\\b(?:was|were|had)\\b', 本[i]['文']):
            return 末
        起, 訖 = _兩端(本[i])
        if 集 & 起:
            return (i, '前') if not 集 & 訖 and (not re.match('(?i)after\\b', 時)) else None
        介 = {m[1].lower() for x in [本[i]['文'], *本[i]['略']] for m in re.finditer('(?i)\\b(before|after)\\b([^,;]*)', x) if _詞集(m[2]) & 集}
        問介 = re.match('(?i)(before|after)\\b', 時)
        if 問介 and 介 and (介 != {問介[1].lower()}):
            if 問介[1].lower() == 'after':
                return 末 if len(變) == 1 and 變[0] == i + 1 == len(本) - 1 else None
            return (i, '前')
        if 介 == {'before'} and (not 問介):
            return None
        return (i, '前' if 前 and 介 != {'before'} else '後')
    if 對 or (側 == '後' and len(變) > 1):
        return 末 if 側 == '後' and (not 前) else None
    if len(變) == 1 and re.match('(?i)before\\b|the (?:night|day|week|month|year) before', 時):
        return (變[0], '前')
    if len(變) == 1 and 變[0] == len(本) - 1 and re.match('(?i)(?:in |by )?(?:this|next)\\b|today\\b|tonight\\b', 時):
        return (變[0], '後')
    if len(變) == 1 and re.match('(?i)after\\b|at the end\\b|(?:the )?next\\b|by the end\\b', 時):
        return (變[0], '後')
    if 側 == '後':
        return 末
    return None

def _新量(讀者, 頭: str, 值=None, 可負=False) -> str:
    n = 讀者.簿.新量名(頭)
    讀者.簿.量名[n] = 值
    if 可負:
        讀者.簿.量註[n] = '可負'
    return n

def _寫(讀者, 句號, 事, 角色: str):
    import 教材
    事 = (事[0], f'UD{句號}.{len(讀者.簿.事實) + 1}', *事[1:])
    讀者.簿.事實.append(事)
    讀者.簿.行角色[事[1]] = f'角色={角色} 句{句號}'
    教材.註(讀者.簿, 事[1], _名)
    return 事[1]

def _記數(讀者, 句號, 數們, v, 格: str, 角色: str):
    x = 數們[v['k']]
    讀者.簿.數格[句號, x[0]] = {'格': 格, '值': x[2], '文': x[3], '主': '*', '物': v['單'] or 'unit', '角色': 角色}

def _態們(表, 鍵) -> list:
    return 表.查('升降', ('量', 鍵), '態')

def _寫句(讀者, 句號: int, 案) -> str | None:
    import 子表
    表, 簿 = (子表.取(讀者.簿), 讀者.簿)
    for k in sorted(案.get('時數') or ()):
        x = 案['數'][k]
        簿.數格[句號, x[0]] = {'格': '時段', '值': x[2], '文': x[3], '主': '*', '物': '時段', '角色': '升降經過的時間'}
    for r in 案['構']:
        鍵, 體, 數們 = (r['鍵'], ('量', r['鍵']), 案['數'])
        負 = 鍵[0] in _表['可負']
        前們 = _態們(表, 鍵)
        值 = lambda v: 數們[v['k']][2]
        if r['型'] == '態':
            事們 = 表.查('升降', 體, '變')
            v = r['值']
            if r['標'] == '初' and 前們:
                if 簿.量名.get(前們[0]['量號']) is not None:
                    return '不歸：起始值說了兩次'
                簿.量名[前們[0]['量號']] = 值(v)
                _記數(讀者, 句號, 數們, v, 前們[0]['量號'], '升降起始')
                表.記('升降', 體, '件', 前們[0]['量號'], 句號, 註=前們[0]['量號'])
                continue
            if 事們 and 簿.量名.get(前們[-1]['量號']) is None and (r['現式'] or r['標'] == '現' or r.get('接') or any((re.match('(?i)(?:at|by) the end\\b|after that\\b', x) for x in r['略']))):
                簿.量名[前們[-1]['量號']] = 值(v)
                _記數(讀者, 句號, 數們, v, 前們[-1]['量號'], '升降現值')
                表.記('升降', 體, '件', 前們[-1]['量號'], 句號, 註=前們[-1]['量號'])
                continue
            if 前們:
                return '不歸：同一個量說了兩個值，沒說哪個先'
            s = _新量(讀者, '態', 值(v), 負)
            表.記('升降', 體, '態', s, 句號)
            _記數(讀者, 句號, 數們, v, s, '升降起始')
            表.記('升降', 體, '件', s, 句號, 註=s)
            continue
        物 = 簿.物號(案['單'].get(鍵) or 'unit')
        if 前們:
            前 = 前們[-1]['量號']
            if '從' in r:
                if 簿.量名.get(前) not in (None, 值(r['從'])):
                    return '【規則守門】升降句的 from 跟前面說的值不一樣'
                簿.量名[前] = 值(r['從'])
        else:
            前 = _新量(讀者, '態', 值(r['從']) if '從' in r else None, 負)
            表.記('升降', 體, '態', 前, 句號)
        if '從' in r:
            _記數(讀者, 句號, 數們, r['從'], 前, '升降起始')
        後 = _新量(讀者, '態', 值(r['到']) if '到' in r else None, 負)
        差 = r.get('差')
        變 = _新量(讀者, '變', 值(差) if 差 and (not 差['百']) else None)
        讀者.t += 1
        整, 部 = (後, 前) if r['向'] > 0 else (前, 後)
        _寫(讀者, 句號, ('加總', 讀者.t, 整, [部, 變]), '升' if r['向'] > 0 else '降')
        if 差 and 差['百']:
            _寫(讀者, 句號, ('比較', 讀者.t, 變, 前, 物, '倍', 值(差) / 100), '升降百分')
        if 差:
            _記數(讀者, 句號, 數們, 差, 變, '升降差')
        if '到' in r:
            _記數(讀者, 句號, 數們, r['到'], 後, '升降到')
        表.記('升降', 體, '態', 後, 句號)
        表.記('升降', 體, '件', 後, 句號, 註=前)
        表.記('升降', 體, '變', 變, 句號, 註={'向': r['向'], '前': 前})
    return None

def _選問(讀者, 案):

    def 選(問句: str):
        import 子表
        表, 簿, 問 = (子表.取(讀者.簿), 讀者.簿, 案['問'])
        if not 案['問']:
            return None
        態, 變 = (_態們(表, 問['鍵']), 表.查('升降', ('量', 問['鍵']), '變'))
        if not 態:
            return None
        件們 = 表.查('升降', ('量', 問['鍵']), '件')

        def 哪個(點):
            第, 側 = 點
            if len(件們) <= 第:
                return None
            if 第 == len(件們) - 1 and 側 == '後':
                return 態[-1]['量號']
            if 第 == 0 and 側 == '前':
                return 態[0]['量號']
            return 件們[第]['量號'] if 側 == '後' else 件們[第]['註']
        if 問['問'] == '態':
            x = 哪個(問['點'])
            return ('量', x) if x else None
        if 問['問'] == '差':
            甲, 乙 = (哪個(問['點']), 哪個(問['點2']))
            if not 甲 or not 乙 or 甲 == 乙:
                return None
            差 = _新量(讀者, '差')
            _寫(讀者, len(讀者.句們) - 1, ('加總', 讀者.t, 甲, [乙, 差]), '兩刻相差')
            return ('量', 差)
        if not 變 or any((問['向'] and x['註']['向'] != 問['向'] for x in 變)) or len({x['註']['向'] for x in 變}) > 1:
            return '【規則守門】問升了（降了）多少，跟題目說的方向不同，或有升有降'
        總 = 變[0]['量號']
        if len(變) > 1:
            總 = _新量(讀者, '總變')
            _寫(讀者, len(讀者.句們) - 1, ('加總', 讀者.t, 總, [x['量號'] for x in 變]), '升降合計')
        if 問['時'] and len(變) > 1 and (not re.fullmatch(_選(_表['問末']), 問['時'], re.I)):
            return '不歸'
        if 問['問'] == '百分':
            if len(變) > 1:
                return '【規則守門】連續升降問百分比，沒說以哪個為底'
            百, 比 = (_新量(讀者, '百'), _新量(讀者, '百分比'))
            物 = 簿.物號('unit')
            _寫(讀者, len(讀者.句們) - 1, ('比較', 讀者.t, 百, 總, 物, '倍', F(100)), '升降百分')
            底 = 簿.量名.get(變[0]['註']['前'])
            if not 底:
                return '【規則守門】問升降百分之幾，原來是多少沒說'
            _寫(讀者, len(讀者.句們) - 1, ('比較', 讀者.t, 百, 比, 物, '倍', 底), '升降百分')
            總 = 比
        return ('量', 總)
    return 選

def _序號段(讀者, 句號: int, 句: str, 句們: tuple):
    t = _表['序號段']
    if len(句們) != 2:
        return '不歸'
    數們 = [(m.start(), m.end(), F(m[0]), m[0]) for m in re.finditer('\\b\\d+\\b(?![.,/:]\\d)', 句)]
    if len(數們) != 2:
        return '不歸'
    文 = 句[:數們[0][0]] + '#0' + 句[數們[0][1]:數們[1][0]] + '#1' + 句[數們[1][1]:]
    位, 動 = (_選(t['單位']), '(?P<v>(?!from\\b)[a-z]+)')
    m = re.fullmatch(f'(?i)(?P<o>{_主}) {動} (?:from )?(?:the )?(?P<u>{位})s? #0 (?:to|through) (?:(?P<u2>{位}) )?#1', 文.strip().rstrip('.'))
    q = re.fullmatch(f'(?i)how many (?P<u>{位})s (?:did|does|has|have) (?P<o>{_主}) (?P<v>[a-z]+)(?: in (?:all|total)| altogether)?', 句們[-1].strip().rstrip('?'))
    if not m or not q or _原(m['v']) not in t['動'] or (_原(q['v']) != _原(m['v'])) or (len({x.lower() for x in (m['u'], m['u2'] or m['u'], q['u'])}) > 1):
        return '不歸'
    if q['o'].lower() not in ('he', 'she', 'they') and _去冠(q['o']) != _去冠(m['o']):
        return '不歸'
    簿 = 讀者.簿
    起, 訖 = (數們[0][2], 數們[1][2])
    物 = {'k': 0, '單': m['u'].lower()}
    甲, 乙, 距, 一, 數 = (_新量(讀者, '起號', 起), _新量(讀者, '訖號', 訖), _新量(讀者, '距'), _新量(讀者, '含頭', F(1)), _新量(讀者, '個數'))
    _寫(讀者, 句號, ('加總', 讀者.t, 乙, [甲, 距]), '序號段')
    _寫(讀者, 句號, ('加總', 讀者.t, 數, [距, 一]), '序號段頭尾都算')
    _記數(讀者, 句號, 數們, 物, 甲, '序號起')
    _記數(讀者, 句號, 數們, dict(物, k=1), 乙, '序號訖')
    讀者.教材問標 = [{'來源': _名, '優先': True, '選': lambda 問句: ('量', 數)}, *[x for x in getattr(讀者, '教材問標', None) or [] if x.get('來源') != _名]]
    return None

def _沒說多少(句: str, 句們: tuple) -> bool:
    問 = _讀問句(句們[-1], ('degree', 'dollar'))
    if not 問 or 問['問'] != '態' or 問['側'] == '前' or re.search('\\d', 句) or _換號(句)[1]:
        return False
    詞 = 句.strip().rstrip('.').split()
    for i in range(1, len(詞)):
        q = _量片語(' '.join(詞[:i]))
        if q and any(((v := _動詞片語(詞[i:], 表名)) and (len(詞) == i + v[1] or _可略(' '.join(詞[i + v[1]:]))) for 表名 in ('升', '降'))):
            return bool(q.get('代') and 問['量']['名'] in ' '.join(句們[:-1]).lower()) or q.get('名') == 問['量']['名']
    return False

def 讀(讀者, 句號: int, 句: str):
    句們 = tuple(getattr(讀者, '句們', None) or ())
    if not 句們 or 句號 >= len(句們) - 1:
        return '不歸'
    if re.search('(?i)(?:^|[.!?,;] (?:and )?)(?:earlier|previously|prior to that|before that|before then)\\b[^,.]*,', ' '.join([getattr(讀者, '原文', '') or '', *句們[:-1]]).replace(句們[-1], '')):
        return '不歸'
    原句們 = 句們
    句們, 移 = _補頭(句們, getattr(讀者, '原文', '') or '')
    案 = _規劃(句們)
    if not 案 and 句們 != 原句們:
        句們, 移 = (原句們, (0,) * len(原句們))
        案 = _規劃(句們)
    if not 案:
        if _有變(句) and _沒說多少(句, 句們):
            return '【規則守門】只說升了（降了），沒說多少'
        return _序號段(讀者, 句號, 句, 句們)
    if 句號 in 案['略句']:
        return None
    if 句號 not in 案['句']:
        return '不歸'
    此 = 案['句'][句號]
    if re.search('(?i)\\b(?:after|when|once) [^.?!]*, ' + re.escape(句.strip().rstrip('.')), getattr(讀者, '原文', '') or ''):
        此 = dict(此, 構=[dict(r, 接=True) for r in 此['構']])
    因 = _寫句(讀者, 句號, dict(此, 單=案['單'], 數=[(x[0] - 移[句號], *x[1:]) for x in 此['數']]))
    if 因:
        return 因
    標們 = [x for x in getattr(讀者, '教材問標', None) or [] if x.get('來源') != _名]
    讀者.教材問標 = [{'來源': _名, '優先': True, '選': _選問(讀者, 案)}, *標們]
    return None
