# -*- coding: utf-8 -*-
import os
import re
import 題文正規
import sys
from fractions import Fraction
_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import 句子成分 as _句成
import 英文讀解_A1八七 as A87
中 = []

def 開():
    return os.environ.get('A1八八', '1') != '0' and '--不要A1八八' not in sys.argv

def _子(k):
    return 開() and os.environ.get(f'A1八八_{k}', '1') != '0'

class _拒(Exception):
    pass
_NUM = '\\d+(?:\\.\\d+)?'
_星期 = '(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday)'
_非名 = set('He She They It We I You The A An This That These Those There Then If When After Before Each Every His Her Their Its\nIn On At For But And So How What Which Who Of To By With From As Also Only Some All Both Last Next First Second Third'.split())
_倍詞 = '(?P<k>twice|double|half|(?P<kn>' + _NUM + ') times)'

def _k值(m):
    w = m.group('k').lower()
    if w in ('twice', 'double'):
        return (Fraction(2), 'twice' if w == 'twice' else 'double')
    if w == 'half':
        return (Fraction(1, 2), 'half')
    return (Fraction(m.group('kn')), m.group('kn'))

def _量們(s):
    out = []
    句們 = A87._句(s)
    pos = 0
    for 句號, 句 in enumerate(句們):
        起0 = s.find(句, pos)
        if 起0 < 0:
            raise _拒('切句後對不回原文位置')
        pos = 起0 + len(句)
        for m in re.finditer('(?<![\\w.$])(\\$)?(' + _NUM + ')(?![\\w.]*\\d)(?!%| ?percent| times\\b)', 句):
            if re.match('\\s*(?:times|percent)\\b', 句[m.end():]) or re.match(_差數後, 句[m.end():]):
                continue
            錢 = bool(m.group(1))
            字們 = A87._字化(句[m.end():])
            頭 = 'dollar' if 錢 else A87._片語(字們, 0)[0]
            if 頭 in ('dollar', 'dollars'):
                錢, 頭 = (True, 'dollar')
            子起 = max(句.rfind(',', 0, m.start()), 句.rfind(';', 0, m.start()))
            前文 = 句[子起 + 1 if 子起 >= 0 else 0:m.start()]
            切 = [x.end() for x in re.finditer(' and (?=(?:the |his |her |their )?[A-Za-z]+ [a-z]+ )', 前文) if re.search('\\d', 前文[:x.start()])]
            if 切:
                前文 = 前文[切[-1]:]
            主 = _主詞(前文) if 前文.strip() else _主詞(句[:m.start()])
            後文 = re.split('[,;]', 句[m.end():])[0]
            合句 = bool(re.search('(?i)\\b(?:altogether|in total|in all|together|combined|total|both)\\b', 前文 + 後文))
            if 合句 or len({w for w in re.findall('\\b([A-Z][a-z]+)\\b', 前文) if w not in _非名 and (not re.fullmatch(_星期, w))}) > 1:
                主 = '合:' + str(主)
            時 = re.findall(_星期, 句)
            out.append({'值': Fraction(m.group(2)), '錢': 錢, '頭': 頭, '句': 句號, '起': 起0 + m.start(), '迄': 起0 + m.end(), '主': 主, '時': 時[0] if len(時) == 1 else None, '前': 前文.lower()})
    return out

def _主詞(前文):
    名 = [m.group(1) for m in re.finditer("\\b([A-Z][a-z]+)(?:'s)?\\b", 前文) if not _句成.不是人名(m.group(1), _非名, 前文, m.start()) and (not re.fullmatch(_星期, m.group(1)))]
    if 名:
        return 名[0]
    m = re.match('(?i)^\\s*(?:if |and |then )?(?:the|a|an|each|his|her|their)\\s+((?:[a-z]+ ){0,2}?[a-z]+)\\s+(?:is|are|was|were|has|have|had|costs?|weighs?|holds?|takes?|took|sold|sells|makes?|made|produced?|produces|contains?|needs?|uses?)\\b', 前文)
    if m:
        return '物:' + A87._單(m.group(1).split()[-1])
    return None

def _物鍵(片語):
    w = [x for x in re.findall('[A-Za-z]+', 片語) if x.lower() not in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'our')]
    return A87._單(w[-1]) if w else None

def _現在關係帳(量們, 人, 單, 位置, s):
    import 英文讀解_相對量 as 相對
    前文 = s[:_句頭(s, 位置)].strip()
    if not 前文 or not 單:
        return None
    帳, 物, 末主, 報 = ({}, [None, None, set()], [None], [])
    for 句 in A87._句(前文):
        文 = 句.rstrip('.')
        起 = re.fullmatch('([A-Z][a-z]+) starts with (.+?) and ((?:' + 相對._動 + ')\\b.*)', 文)
        if 起:
            if not 相對._起帳(f'{起[1]} has {起[2]}', 帳, 物, 末主):
                return None
            文 = f'{起[1]} {起[3]}'
        elif 相對._起帳(文, 帳, 物, 末主) is not None:
            continue
        if 人.lower() not in 帳 or 相對._事件(文, 帳, 物, 末主, 報) is None:
            return None
    if not 物[0] or A87._單(物[0]) != 單 or 人.lower() not in 帳:
        return None
    基 = [q for q in 量們 if q['主'] == 人 and q['頭'] == 單 and (q['起'] < 位置) and re.search('\\b(?:starts with|has|had|holds|contains)\\s*$', q['前'])]
    if not 基:
        return None
    return dict(基[-1], 值=帳[人.lower()])

def _找(量們, ref, 單, 位置, s):
    if ref and re.search('(?i)\\b(?:other|another|rest|others)\\b', ref):
        return None
    現在 = re.fullmatch('([A-Z][a-z]+) (?:has|have) now', (ref or '').strip())
    if 現在:
        q = _現在關係帳(量們, 現在[1], 單, 位置, s)
        if q is None:
            raise _拒('比較的現在帳沒有讀全')
    else:
        q = _找0(量們, ref, 單, 位置)
    if q is None and _專名開():
        q = _他的(量們, ref, 單, 位置, s)
        if q is not None:
            return q
    if q is None and _事件開():
        q = _事件(量們, ref, 單, 位置, s)
        if q is not None:
            return q
    if q is None and _同指開():
        q = _同指(量們, ref, 單, 位置, s)
    if q is None or not ref or re.fullmatch('(?i)that|this|those|these|it|them', ref.strip()):
        return q
    句起 = max(_句頭(s, 位置), s.rfind(',', 0, 位置) + 1)
    前 = s[句起:位置]
    if q.get('前') and __import__('英文樣板_A1倍數表')._送出量47(q['前'], s[_句頭(s, 位置):位置]):
        return None
    主 = _主詞(前)
    if not 主 and re.match('(?i)^\\s*(?:and |if |then |but )?(?:he|she|they|it|we)\\b', 前):
        早 = [x for x in 量們 if x['起'] < 位置]
        主 = 早[-1]['主'] if 早 else None
    if 主 and str(q['主']).replace('合:', '') == 主:
        return None
    return q
_頻尾 = '(?i)\\s+(?:each|every|per|a|in a|in one) (?:day|week|month|year|hour|minute|night|morning|season)$'

def _他的(量們, ref, 單, 位置, s):
    ref = (ref or '').strip()
    m = re.fullmatch("(?:(?i:his|her)|(?P<名>[A-Z][a-z]+)'s)((?: [a-z][a-z'-]*){1,4})", ref)
    if not m:
        return None
    詞 = m.group(2).split()
    if any((re.fullmatch('[a-z]+s', w) and (not w.endswith(('ss', 'us', 'is'))) for w in 詞[:2])):
        return None
    if re.search("(?i)'s\\b|\\b(?:previous|prior|next|following|other|another|own)\\b|\\b" + _親稱 + '\\b|\\b(?:[a-z]+ed|sent|gave|got|made|did|does|has|had|is|was|are|were)\\b', ' '.join(詞)):
        return None
    if m.group('名'):
        P = m.group('名')
        if P in _非名:
            return None
    else:
        名們 = [x for x in re.findall("\\b([A-Z][a-z]+)(?:'s)?\\b", s[:位置]) if x not in _非名 and (not re.fullmatch(_星期, x)) and (x not in getattr(A87, '_非人大寫', ()))]
        if not 名們:
            return None
        P = 名們[-1]
    c = [q for q in 量們 if q['主'] == P and q['起'] < 位置 and (單 is None or q['頭'] == 單 or (單 == 'dollar' and q['錢']))]
    return c[0] if len(c) == 1 else None

def _同指開():
    return 開() and os.environ.get('A1八八_同指', '1') not in ('0', '', 'false', 'False')
_同指擋 = re.compile('(?i)\\b(?:each|per|every|apiece|a piece|total|altogether|in all|combined|together)\\b|%|\\bpercent\\b')
_同類表 = {'treat': {'cookie', 'brownie', 'cupcake', 'muffin', 'candy', 'cake', 'pie', 'donut', 'doughnut', 'cracker', 'biscuit', 'lollipop'}, 'vehicle': {'car', 'truck', 'bus', 'van', 'motorcycle', 'bike', 'bicycle', 'scooter', 'jeep', 'taxi'}, 'fruit': set(A87._上位表['fruit']) - {'fruit'}, 'animal': set(A87._上位表['animal']) - {'animal', 'pet'}, 'flower': set(A87._上位表['flower']) - {'flower'}, 'toy': {'doll', 'car', 'ball', 'puzzle', 'robot', 'block', 'teddy', 'kite', 'yo-yo', 'figure'}}
_上位字 = {'treat': 'treat', 'snack': 'treat', 'dessert': 'treat', 'sweet': 'treat', 'vehicle': 'vehicle', 'fruit': 'fruit', 'animal': 'animal', 'creature': 'animal', 'flower': 'flower', 'bloom': 'flower', 'toy': 'toy'}

def _上位名(u):
    return _上位字.get(A87._單(u)) if u else None

def _可數(q):
    h = q['頭']
    return not q['錢'] and h and (h not in A87._時) and (h not in A87._長度) and (h not in A87._量詞) and (h not in A87._名停) and (h not in {'pound', 'ounce', 'gallon', 'liter', 'kg', 'gram', 'kilogram', 'cent', 'degree', 'time', 'percent'}) and (re.fullmatch('[a-z][a-z-]+', h) is not None)

def _同指(量們, ref, 單, 位置, s):
    r = (ref or '').strip()
    r = re.sub('(?i)\\s+(?:did|does|do|has|had|have|is|are|was|were|can|could|will|would)\\b.*$', '', r)
    if r and re.search(_星期, r):
        return None
    if 單 and _上位名(單) and (not any((q['頭'] == 單 for q in 量們))):
        群 = _上位名(單)
        mp = re.fullmatch("(?:his |her |their )?([A-Z][a-z]+)(?:'s)?", r)
        if mp and mp.group(1) not in _非名:
            c = [q for q in 量們 if q['主'] == mp.group(1) and (not q['錢'])]
        elif not r or re.fullmatch('(?i)that|this|it', r):
            c = [q for q in 量們 if q['起'] < 位置 and (not q['錢'])][-1:]
        else:
            c = None
        if c is not None:
            if len(c) == 1 and c[0]['頭'] in _同類表[群] and (not str(c[0]['主']).startswith('合:')):
                return c[0]
            return None
    mv = re.match('(?i)\\s*(?:he|she|they|we|(?:his|her|their) [a-z]+)\\s+(?:had |has |have |is |was |were |did |does |do )?([a-z]{3,})\\b', s[位置:][(re.search('(?i)\\b(?:than|as|amount|number)\\b', s[位置:位置 + 60]) or re.match('', '')).end():])
    if r and mv and re.match('(?i)^(?:he|she|they|we|his|her|their)\\b', r) and re.search('(?i)\\b(?:than|as|amount|number)\\b', s[位置:位置 + 60]):
        動 = mv.group(1).lower()
        if re.search('(?i)\\bsome (?:money|of|[a-z]+s)\\b', s):
            return None
        if 動 in A87._名停 and 動 not in ('bought', 'sold', 'made', 'spent', 'paid', 'earned', 'gave', 'got', 'saved', 'used', 'ate', 'took', 'sent'):
            return None
        句起 = _句頭(s, 位置)
        c = [q for q in 量們 if not (位置 <= q['起'] < 位置 + 80 and _句頭(s, q['起']) == 句起) and re.search('\\b' + re.escape(動) + '\\b', q['前']) and (單 is None or q['頭'] == 單 or (單 == 'dollar' and q['錢'])) and (not str(q['主']).startswith('合:'))]
        return c[0] if len(c) == 1 else None
    if r and re.match('(?i)^(?:he|she|they|it|him|her|them|that|this|those|these)\\b', r):
        return None
    if r and re.match('(?:his |her |their )?[A-Z][a-z]+', r) and (re.match('(?:his |her |their )?([A-Z][a-z]+)', r).group(1) not in _非名):
        return None
    頭 = _物鍵(r) if r else None
    if 頭 and any((q['頭'] == 頭 or q['主'] == '物:' + 頭 for q in 量們)):
        return None
    句們 = A87._句(s)
    關號 = None
    acc = 0
    for i, t in enumerate(句們):
        k = s.find(t, acc)
        if k <= 位置 < k + len(t) + 1:
            關號 = i
            break
        acc = k + len(t) if k >= 0 else acc
    if r:
        片 = re.sub('(?i)^(?:the|a|an|his|her|their|its)\\s+', '', r).lower()
        if len(片.split()) >= 2 or (頭 and 頭 not in A87._名停):
            含 = [i for i, t in enumerate(句們) if i != 關號 and re.search('(?i)\\b' + re.escape(片) + '\\b', t)]
            if len(含) == 1 and (not _同指擋.search(re.split('[,;]', 句們[含[0]] + ',')[0] if re.search('\\d', re.split('[,;]', 句們[含[0]])[0]) else 句們[含[0]])):
                c = [q for q in 量們 if q['句'] == 含[0] and (not str(q['主']).startswith('合:'))]
                if 單 is not None:
                    c = [q for q in c if q['頭'] == 單 or (單 == 'dollar' and q['錢'])]
                if len(c) == 1 and re.search('(?i)\\b(?:and|or|with)\\b', s[s.find(句們[含[0]]):c[0]['起']] if s.find(句們[含[0]]) >= 0 else ' and '):
                    return None
                if len(c) == 1:
                    k0 = s.find(句們[含[0]])
                    mm = re.search('(?i)\\b' + re.escape(片) + '\\b', 句們[含[0]])
                    if k0 < 0 or not mm or k0 + mm.start() > c[0]['起']:
                        return None
                if len(c) == 1:
                    return dict(c[0], 吃尾=True)
                return None
    if 頭 is None and 單 is None:
        return None
    for w in (頭, 單):
        if w and any((q['頭'] == w for q in 量們)):
            return None
    if 單 and (單 in A87._時 or 單 in A87._長度 or 單 == 'dollar'):
        return None
    前 = [q for q in 量們 if q['起'] < 位置 and _可數(q)]
    if len({q['頭'] for q in 前}) != 1 or len(前) != 1 or str(前[0]['主']).startswith('合:'):
        return None
    if 關號 is not None and _同指擋.search(句們[前[0]['句']] if 前[0]['句'] < len(句們) else ''):
        return None
    if 頭 is not None:
        群 = _上位名(頭) or _上位名(單)
        if not 群 or 前[0]['頭'] not in _同類表[群]:
            return None
    return 前[0]

def _事件開():
    return 開() and os.environ.get('A1八八_事件', '1') not in ('0', '', 'false', 'False')
_代名 = {'he', 'she', 'they', 'we', 'i', 'you'}
_助動 = {'had', 'has', 'have', 'did', 'does', 'do', 'was', 'were', 'is', 'are', 'will', 'would', 'could', 'can', 'already', 'also', 'originally', 'initially', 'usually', 'just', 'actually', 'still', 'only'}
_擁 = {'have', 'has', 'had', 'own', 'owns', 'owned', 'keep', 'keeps', 'kept', 'hold', 'holds', 'held'}
_時鍵式 = re.compile("(?i)\\b(?:(?:the )?(?P<序>first|second|third|fourth|fifth|previous|last|next|following|other|this) (?P<段>day|week|month|year|night|morning|afternoon|evening|hour|game|round|trip|time|visit|session|half|season|semester|quarter)|(?P<星>Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|January|February|March|April|May|June|July|August|September|October|November|December|yesterday|today|tonight|tomorrow|breakfast|lunch(?:time)?|dinner|noon|midnight|morning|afternoon|evening)|(?P<鐘>\\d{1,2}(?::\\d\\d)? ?(?:am|pm|a\\.m\\.|p\\.m\\.|o'clock)))\\b")

def _時鍵們(t):
    out = set()
    for m in _時鍵式.finditer(t):
        if m.group('段'):
            序 = m.group('序').lower()
            out.add(('previous' if 序 == 'last' else 序) + ' ' + m.group('段').lower())
        elif m.group('星'):
            out.add(m.group('星').lower().replace('lunchtime', 'lunch'))
        else:
            out.add(re.sub('[^0-9apm:]', '', m.group('鐘').lower().replace("o'clock", '')))
    return out

def _動幹(w):
    w = w.lower()
    return A87._幹(_過去.get(w, w))

def _事件(量們, ref, 單, 位置, s):
    r = (ref or '').strip()
    if not r or re.fullmatch('(?i)that|this|those|these|it|them', r):
        return None
    k = s.find(r, 位置)
    if k < 0:
        return None
    m尾 = re.search('[,.;?!]', s[k:])
    R = s[k:k + m尾.start()] if m尾 else s[k:]
    字 = R.split()
    while 字 and 字[0].lower() in ('the', 'his', 'her', 'their', 'its', 'a', 'an'):
        字.pop(0)
    if len(字) >= 2 and 字[0].lower() in ('number', 'amount') and (字[1].lower() == 'of'):
        字 = 字[2:]
    人 = None
    i人 = None
    for i, w in enumerate(字):
        if w.lower() in ('that', 'which', 'who'):
            continue
        if w.lower() in ('on', 'in', 'at', 'during', 'last', 'the', 'this') or _時鍵們(w):
            break
        if w.lower() in _代名 or (re.fullmatch('[A-Z][a-z]+', w) and w not in _非名 and (w not in A87._非人大寫)):
            人, i人 = (w, i)
            break
    物字 = [w for w in 字[:i人 if i人 is not None else 0] if w.lower() not in ('that', 'which', 'who')]
    動 = None
    if i人 is not None:
        後 = 字[i人 + 1:]
        while 後 and 後[0].lower() in _助動 and (len(後) > 1) and re.fullmatch('[a-z]+', 後[1]) and (後[1].lower() not in ('on', 'in', 'at', 'last')):
            後.pop(0)
        if 後 and re.fullmatch('[a-z]+', 後[0]) and (後[0] not in ('on', 'in', 'at', 'to', 'and', 'last', 'this', 'the')):
            動 = 後[0].lower()
    if i人 is None and 字 and (字[0].lower() not in ('on', 'in', 'at', 'during', 'last')):
        return None
    時 = _時鍵們(R)
    if not 動 and (not 時) or len(時) > 1:
        return None
    if 動 in _擁 and (not 時) and (not 物字):
        return None
    代 = bool(人 and 人.lower() in _代名)
    if 代:
        人 = None
    物 = A87._單(物字[-1]) if 物字 else None
    關子 = _子句(s, 位置)
    關子起 = s.find(關子, max(0, 位置 - len(關子)))
    c = _槽配(量們, s, 人, 代, 動, 時, 物, 單, (關子起, 關子起 + len(關子)) if 關子起 >= 0 else (位置, 位置))
    return c[0] if len(c) == 1 else None
_移轉式 = re.compile('(?i)\\b(?:give|gives|gave|given|take|takes|took|lose|loses|lost|buy|buys|bought|sell|sells|sold|find|finds|found|receive[sd]?|get|gets|got|eat|eats|ate|spend|spends|spent|add|adds|added|use|uses|used|donate[sd]?|share[sd]?|trade[sd]?|break|broke)\\b')

def _先行名(前文):
    名們 = [w for w in re.findall('\\b([A-Z][a-z]+)\\b', 前文) if w not in _非名 and w not in A87._非人大寫 and (not re.fullmatch(_星期, w))]
    return 名們[-1] if 名們 else None

def _槽配(量們, s, 人, 代, 動, 時, 物, 單, 排):
    擁 = 動 in _擁 if 動 else False
    if 單 == 'money':
        單 = 'dollar'
    c = []
    for q in 量們:
        if 排[0] <= q['起'] < 排[1]:
            continue
        if str(q['主']).startswith('合:'):
            continue
        if 物:
            後字 = [A87._單(w) for w in re.findall('[A-Za-z]+', s[q['迄']:q['迄'] + 40])[:4]]
            if not (q['頭'] == 物 or q['主'] == '物:' + 物 or 物 in 後字):
                continue
        elif 單 is not None and (not (q['頭'] == 單 or (單 == 'dollar' and q['錢']))):
            continue
        子 = _子句(s, q['起'], q['迄'])
        子起 = s.find(子, max(0, q['起'] - len(子)))
        if 人:
            if q['主'] and (not str(q['主']).startswith('物:')) and (q['主'] != 人):
                continue
            if not q['主'] and (not 代) and (人 not in 子):
                mp = re.search('(?i)\\b(he|she|they)\\b', s[max(0, 子起):q['起']])
                if not mp or _先行名(s[:max(0, 子起) + mp.start()]) != 人:
                    continue
        前 = s[子起:q['起']] if 子起 >= 0 else q['前']
        if 子起 > 0 and (not re.search('[a-z]{3,}', re.sub('(?i)\\b(?:and|then|also|but|or)\\b', '', 前))):
            句起 = _句頭(s, q['起'])
            前 = s[max(句起, s.rfind(',', 句起, 子起 - 1) + 1, s.rfind(' and ', 句起, 子起 - 1) + 5 if s.rfind(' and ', 句起, 子起 - 1) >= 0 else 句起):子起]
        if 動:
            前幹 = {_動幹(w) for w in re.findall('[a-z]+', 前.lower())}
            if 擁:
                if not 前幹 & {_動幹(w) for w in _擁}:
                    continue
                a, b = sorted((q['迄'], 排[0]))
                if _移轉式.search(s[a:b]) or re.search('(?i)\\b(?:now|after|afterwards|then|later|left|remaining)\\b', s[排[0]:排[1]]) or re.search('(?i)\\bsome\\b', s):
                    continue
            elif _動幹(動) not in 前幹:
                continue
        if 時:
            句 = A87._句(s)[q['句']]
            q時 = _時鍵們(子) or _時鍵們(句)
            if not 時 & q時 or (len(_時鍵們(句)) > 1 and (not 時 & _時鍵們(子))):
                continue
        c.append(q)
    return c
_問槽 = re.compile('(?i)\\bhow (?:many|much)(?: (?P<u>[a-z]+(?: [a-z]+)?))? (?:did|does|do|was|were|is|are|will|would|can|could|has|have|had) (?P<p>[A-Z][a-z]+|he|she|they|it|we|I|you) (?:(?:already|also|actually) )?(?P<v>[a-z]+)\\b')

def _快照(t):
    句們 = A87._句(t)
    問 = 句們[-1]
    Tq = _時鍵們(問)
    if not Tq or _合問.search(問) or re.search('(?i)\\b(?:more|less|fewer|left|each|difference|average|per|than|remain|change|after|before|now)\\b', 問):
        return None
    m = _問槽.search(問)
    if not m:
        return None
    人, 動 = (m.group('p'), m.group('v').lower())
    代 = 人.lower() in _代名
    問起 = t.rfind(問)
    if 代:
        人 = None
    u = (m.group('u') or '').strip()
    錢 = bool(re.match('(?i)money|dollars?\\b', u)) or (not u and re.search('(?i)how much', 問) is not None)
    物 = None if 錢 or not u else A87._單(u.split()[-1])
    量們 = _量們(t)
    c = _槽配(量們, t, 人, 代, 動, Tq, 物, 'dollar' if 錢 else None, (問起, len(t) + 1))
    if len(c) != 1:
        return None
    if 錢 != c[0]['錢']:
        return None
    for x in 量們:
        if x is c[0] or x['起'] >= 問起 or re.match("(?i)\\s*(?::\\d\\d)?\\s*(?:am|pm|a\\.m\\.|p\\.m\\.|o'clock)\\b", t[x['迄']:]):
            continue
        x時 = _時鍵們(_子句(t, x['起'], x['迄'])) or _時鍵們(A87._句(t)[x['句']])
        if x時 & Tq or (x['句'] == c[0]['句'] and (not x時)):
            return None
    return c[0]['值']
_時片式 = re.compile('(?i)(?:,\\s*)?\\b(?:on|in|at|during|for)? ?(?:the )?(?:(?:first|second|third|fourth|fifth|previous|last|next|following|this) (?:day|week|month|year|night|morning|afternoon|evening|hour)|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|morning|afternoon|evening|yesterday|today)\\b,?')

def _去時(t):
    句們 = A87._句(t)
    問 = 句們[-1]
    if not _合問.search(問) or _時鍵們(問):
        return None
    身 = []
    for x in 句們[:-1]:
        if re.search('\\d', x) and re.search('(?i)\\b(?:has|have|had|is|are|was|were|there)\\b', x):
            return None
        y = _時片式.sub(' ', x)
        y = re.sub('\\s+', ' ', y).strip(' ,')
        y = re.sub('^([a-z])', lambda m: m.group(1).upper(), y)
        身.append(y if y.endswith(('.', '!')) else y + '.')
    return ' '.join(身 + [問])

def _找0(量們, ref, 單, 位置):
    ref = (ref or '').strip()
    ref = re.sub('(?i)\\s+(?:did|does|do|has|had|have|is|are|was|were|can|could|will|would)\\b.*$', lambda m: m.group(0) if re.search(_星期, m.group(0)) else '', ref)
    if _專名開():
        ref = re.sub(_頻尾, '', ref)

    def 合單(q):
        if 單 is None:
            return True
        if 單 == 'dollar':
            return q['錢']
        return q['頭'] == 單 or (q['頭'] and 單 and A87._上位(A87._U(q['頭'])) and (A87._上位(A87._U(q['頭'])) == A87._上位(A87._U(單))))
    if not ref or re.fullmatch('(?i)that|this|those|these|it|them', ref):
        前 = [q for q in 量們 if q['起'] < 位置 and 合單(q)]
        if not 前 or str(前[-1]['主']).startswith('合:'):
            return None
        return 前[-1]
    t = re.search(_星期, ref)
    if t:
        c = [q for q in 量們 if q['時'] == t.group(0) and 合單(q)]
        return c[0] if len(c) == 1 else None
    m = re.fullmatch("(?:his |her |their )?([A-Z][a-z]+)(?:'s)?(?: [a-z]+)?", ref)
    if m and m.group(1) not in _非名:
        c = [q for q in 量們 if q['主'] == m.group(1) and 合單(q)]
        return c[0] if len(c) == 1 else None
    if re.match('(?i)^(?:he|she|they|it|him|her|them)\\b', ref):
        return None
    頭 = _物鍵(ref)
    if not 頭:
        return None
    c = [q for q in 量們 if (q['頭'] == 頭 or q['主'] == '物:' + 頭) and q['起'] != 位置]
    if 單 is not None and 單 != 頭:
        c = [q for q in c if 合單(q) or q['主'] == '物:' + 頭]
    return c[0] if len(c) == 1 else None

def _寫(q, v, 單=None):
    if v.denominator != 1 and (v * 100).denominator != 1:
        raise _拒('關係量不是兩位小數')
    vs = str(int(v)) if v.denominator == 1 else str(float(v))
    if q['錢'] or 單 == 'dollar':
        return '$' + vs
    if v.denominator != 1 and q['頭'] not in A87._時 | A87._長度 | {'pound', 'ounce', 'gallon', 'cup', 'mile', 'kilogram', 'liter'}:
        raise _拒('物件數算出來不是整數')
    return vs
_擋 = re.compile('(?i), (?:who|which|whose)\\b|\\b(?:twice|half|times|more|fewer|less)\\b[^.?]*\\band\\b[^.?]*\\b(?:combined|put together)\\b|\\b(?:\\d+(?:\\.\\d+)? (?:[a-z]+ )?(?:more|less|fewer) than (?:twice|double|half|\\d+(?:\\.\\d+)? times)|(?:more|less|fewer) than (?:twice|double|half|\\d+(?:\\.\\d+)? times)|times (?:more|less|faster|slower|older|younger|bigger|larger|longer|smaller|higher|cheaper)|as (?:fast|quickly|slowly|old|young)|years? old|\\bage\\b|twice (?:a|an|per|every|each|daily|weekly)\\b|half (?:an?|of an?) (?:hour|day|week|month|year|mile|dozen|pound|gallon|cup)|half(?:-| )(?:price|off)|half as (?:fast|quickly)|ratio|average)')
_比 = '(?:many|much|long|far|tall|heavy|expensive|wide|deep)'
_界 = '(?=[,.;?]| and\\b| on\\b| in\\b| at\\b| to\\b| for\\b| during\\b| per\\b| each\\b| every\\b|$)'
_倍式們 = [('as', re.compile('(?i)\\b' + _倍詞 + ' as ' + _比 + "(?P<u>(?: [a-z][a-z'-]*){0,3}?)? as (?P<t>(?:his |her |their |the |a |an )?[A-Za-z][a-z'-]*(?:'s)?(?: [a-z][a-z'-]*){0,2}?)(?= (?:did|does|do|has|had|have|is|are|was|were|can|could|will|would)\\b|[,.;?]| and\\b| on\\b| in\\b| at\\b| to\\b|$)(?P<尾>(?: (?:did|does|do|has|had|have|is|are|was|were|can|could|will|would)(?: [a-z]+)??(?: on " + _星期 + ')?)?)')), ('of', re.compile('(?i)\\b' + _倍詞 + " (?:the )?(?:number|amount|price|cost|size|weight|distance)(?: of)? (?P<t>(?:his |her |their |the |a |an )?[A-Za-z][a-z'-]*(?:'s)?(?: [a-z][a-z'-]*){0,2}?)(?=[,.;?]| and\\b|$)(?P<尾>)(?P<u>)")), ('that', re.compile('(?i)\\b' + _倍詞 + " (?:that|this)(?: (?:many|much|long|far|amount|number|distance))?(?P<u>(?: [a-z][a-z'-]*){0,2}?)" + _界 + '(?P<t>)(?P<尾>)')), ('prev', re.compile('(?i)\\b' + _倍詞 + ' as ' + _比 + "(?P<u>(?: [a-z][a-z'-]*){0,2}?)" + _界 + '(?! as\\b)(?P<t>)(?P<尾>)')), ('poss', re.compile('\\b(?i:' + _倍詞 + ") (?P<t>[A-Z][a-z]+'s [a-z]+(?: [a-z]+){0,2}?)(?=[,.;?]| and\\b|$)(?P<尾>)(?P<u>)")), ('事', re.compile('(?i)\\b' + _倍詞 + ' (?:as ' + _比 + "(?P<u>(?: [a-z][a-z'-]*){0,3}?)? as|(?:the )?(?:number|amount) of) (?P<t>(?:(?:the|his|her|their) )?(?:[a-z][a-z'-]* ){0,2}?(?:(?:that|which) )?(?:he|she|they|we|I|you|[A-Z][a-z]+)(?: (?:had|has|have|did|does|do|was|were|is|are|already|also|originally|usually))? [a-z]+(?: [A-Za-z0-9'-]+){0,4}?)(?=[,.;?]| and\\b| but\\b| so\\b|$)(?P<尾>)"))]
_差數後 = "\\s+(?:[a-z][a-z'-]* ){0,2}(?:more|fewer|less)\\b(?: [a-z][a-z'-]*){0,2} than\\b"
_差式 = re.compile('(?i)(?<![\\w.])(?P<錢>\\$)?(?P<n>' + _NUM + ")(?P<u>(?: [a-z][a-z'-]*){0,2}?) (?P<d>more|fewer|less)(?P<u2>(?: [a-z][a-z'-]*){0,2}?) than (?P<t>(?:his |her |their |the |a |an )?[A-Za-z][a-z'-]*(?:'s)?(?: [a-z][a-z'-]*){0,2}?)(?= (?:did|does|do|has|had|have|is|are|was|were|can|could|will|would)\\b|[,.;?]| and\\b| on\\b| in\\b| at\\b| to\\b|$)(?P<尾>(?: (?:did|does|do|has|had|have|is|are|was|were|can|could|will|would)(?:(?<=has) now|(?<=have) now|(?: [a-z]+)??)(?: on " + _星期 + ')?)?)')
_分詞 = '(?P<p>(?P<pn>' + _NUM + ')%|half|one-half|a third|one-third|a quarter|one-quarter|a fourth|one-fourth|(?P<fa>\\d+)/(?P<fb>\\d+))'
_百式 = re.compile('(?i)\\b' + _分詞 + " of (?P<t>(?:the |his |her |their |its )[a-z][a-z'-]*(?: [a-z][a-z'-]*){0,2}?)(?=[,.;?]| and\\b| are\\b| were\\b| is\\b| was\\b| have\\b| had\\b| will\\b| would\\b|$)")
_虛詞 = A87._名停 | A87._虛 | {'how', 'many', 'much', 'what', 'total', 'number', 'amount', 'some', 'there'}

def _分值(m):
    w = m.group('p').lower()
    if m.group('pn'):
        return Fraction(m.group('pn')) / 100
    if m.group('fa'):
        return Fraction(int(m.group('fa')), int(m.group('fb')))
    return {'half': Fraction(1, 2), 'one-half': Fraction(1, 2), 'a third': Fraction(1, 3), 'one-third': Fraction(1, 3), 'a quarter': Fraction(1, 4), 'one-quarter': Fraction(1, 4), 'a fourth': Fraction(1, 4), 'one-fourth': Fraction(1, 4)}[w]

def _詞(t):
    return {A87._幹(A87._單(w)) for w in re.findall('[A-Za-z]+', t) if w.lower() not in _虛詞 and len(w) > 1}

def _子句(s, a, b=None):
    b = a if b is None else b
    左 = max((s.rfind(x, 0, a) + len(x) if s.rfind(x, 0, a) >= 0 else 0 for x in ('. ', '? ', '! ', ',', ';', ' and ')))
    右們 = [s.find(x, b) for x in ('. ', '?', '!', ',', ';', ' and ')]
    右 = min([x for x in 右們 if x >= 0] or [len(s)])
    return s[左:右]

def _子頭(s, 句起, 位置):
    a, b = (s.rfind(',', 句起, 位置), s.rfind(' and ', 句起, 位置))
    return max(a + 1 if a >= 0 else 句起, b + 5 if b >= 0 else 句起, 句起)

def _句頭(s, 位置):
    return max([x + 2 for x in (s.rfind('. ', 0, 位置), s.rfind('? ', 0, 位置), s.rfind('! ', 0, 位置)) if x >= 0] + [0])

def _主詞詞(s, 位置):
    句起 = _句頭(s, 位置)
    m = re.match('(?i)^(.*?\\b(?:has|have|had|is|are|was|were|[a-z]{3,}s|[a-z]{2,}ed))\\b', s[句起:位置])
    return _詞(m.group(1)) if m else set()

def _基片(s, q):
    return s[q['起']:min(len(s), q['迄'] + 14)]

def _一步(s):
    量們 = _量們(s)
    if _子('倍'):
        式們 = [x for x in _倍式們 if x[0] == '事'] + [x for x in _倍式們 if x[0] != '事'] if _事件開() else _倍式們
        for 名, rx in 式們:
            if 名 == 'poss' and (not _專名開()) or (名 == '事' and (not _事件開())):
                continue
            for m in rx.finditer(s):
                k, k字 = _k值(m)
                u = (m.group('u') or '').strip()
                if u and re.match('(?i)^(?:as|that|than|the|many|much)\\b', u):
                    continue
                單 = A87._單(u.split()[-1]) if u else None
                if 單 in ('time',):
                    單 = None
                ref = None if 名 == 'prev' else 'that' if 名 == 'that' else (m.group('t') + (m.group('尾') or '')).strip()
                q = _事件(量們, ref, 單, m.start(), s) if 名 == '事' else _找(量們, ref, 單, m.start(), s)
                if q is not None:
                    v = k * q['值']
                    文 = _寫(q, v, 'dollar' if q['錢'] else None)
                    新 = 文 if 文.startswith('$') else f'{文} {(u if u else _複(q, s))}'
                    if _專名開() and m.group('t'):
                        mf = re.search(_頻尾, m.group('t'))
                        if mf:
                            新 += mf.group(0)
                    尾 = m.end()
                    if q.get('吃尾'):
                        mw = re.match(' (?:on|in|at|from|by|near|of) (?:the |a |an )?[a-z]+(?: [a-z]+)?(?=[,.;?]| and\\b|$)', s[尾:])
                        尾 += mw.end() if mw else 0
                    t = s[:m.start()] + 新 + s[尾:]
                    邊 = {'種': '倍', '說': f"{m.group(0)} → {k字}×{q['值']}（{_基片(s, q).strip()}）＝{新}", '基片': _基片(s, q), '新詞': _詞(_子句(t, m.start(), m.start() + len(新))), '基詞': _詞(_子句(s, q['起'], q['迄'])), '基主詞': _主詞詞(s, q['起']), '新片': t[m.start():m.start() + len(新) + 8]}
                    if 名 == '事':
                        邊['事'] = True
                    return (t, 邊)
                if 名 == 'as':
                    句起 = _句頭(s, m.start())
                    子起 = _子頭(s, 句起, m.start())
                    前 = s[子起:m.start()]
                    mt = re.fullmatch('\\s*(?:If |if )?([A-Z][a-z]+) ((?:[a-z]+ ){1,3})', 前)
                    T = m.group('t').strip()
                    if mt and mt.group(1) not in _非名 and re.fullmatch('[A-Z][a-z]+', T) and (T not in _非名) and (not [x for x in 量們 if x['主'] == T]) and (m.group('尾').strip() == ''):
                        c = [x for x in 量們 if x['主'] == mt.group(1) and (單 is None or x['頭'] == 單)]
                        if len(c) == 1:
                            q = c[0]
                            v = q['值'] / k
                            文 = _寫(q, v)
                            新句 = f'{T} {mt.group(2).strip()} {文}' + ('' if 文.startswith('$') else ' ' + (u or _複(q, s)))
                            t = s[:子起] + (' ' if 子起 > 句起 else '') + 新句 + s[m.end():]
                            邊 = {'種': '反', '說': f"{s[子起:m.end()].strip()} → 反向 {T}＝{q['值']}÷{k字}＝{新句}", '基片': _基片(s, q), '新詞': _詞(新句), '基詞': _詞(_子句(s, q['起'], q['迄'])), '基主詞': _主詞詞(s, q['起']), '新片': 新句}
                            return (t, 邊)
    if _子('差'):
        for m in _差式.finditer(s):
            n = Fraction(m.group('n'))
            號 = 1 if m.group('d').lower() == 'more' else -1
            u = (m.group('u') or m.group('u2') or '').strip()
            if m.group('u') and m.group('u2'):
                continue
            單 = 'dollar' if m.group('錢') else A87._單(u.split()[-1]) if u else None
            ref = (m.group('t') + (m.group('尾') or '')).strip()
            q = _找(量們, ref, 單, m.start(), s)
            if q is not None:
                if bool(m.group('錢')) != q['錢']:
                    continue
                v = q['值'] + 號 * n
                if v <= 0:
                    raise _拒('差關係算出非正')
                文 = _寫(q, v)
                新 = 文 if 文.startswith('$') else f'{文} {(u if u else _複(q, s))}'
                t = s[:m.start()] + 新 + s[m.end():]
                return (t, {'種': '差', '說': f"{m.group(0)} → {q['值']}{('+' if 號 > 0 else '−')}{n}＝{新}", '基片': _基片(s, q), '新詞': _詞(_子句(t, m.start(), m.start() + len(新))), '基詞': _詞(_子句(s, q['起'], q['迄'])), '基主詞': _主詞詞(s, q['起']), '新片': t[m.start():m.start() + len(新) + 8]})
            句起 = _句頭(s, m.start())
            子起 = _子頭(s, 句起, m.start())
            mt = re.fullmatch('\\s*(?:If |if )?([A-Z][a-z]+) ((?:[a-z]+ ){1,3})', s[子起:m.start()])
            T = m.group('t').strip()
            if mt and mt.group(1) not in _非名 and re.fullmatch('[A-Z][a-z]+', T) and (T not in _非名) and (not [x for x in 量們 if x['主'] == T]) and (not (m.group('尾') or '').strip()):
                c = [x for x in 量們 if x['主'] == mt.group(1) and (單 is None or x['頭'] == 單 or (單 == 'dollar' and x['錢']))]
                if len(c) == 1:
                    q = c[0]
                    v = q['值'] - 號 * n
                    if v <= 0:
                        raise _拒('差關係反推非正')
                    文 = _寫(q, v)
                    新句 = f'{T} {mt.group(2).strip()} {文}' + ('' if 文.startswith('$') else ' ' + (u or _複(q, s)))
                    t = s[:子起] + (' ' if 子起 > 句起 else '') + 新句 + s[m.end():]
                    return (t, {'種': '反', '說': f"{s[子起:m.end()].strip()} → 反向 {T}＝{q['值']}{('−' if 號 > 0 else '+')}{n}＝{新句}", '基片': _基片(s, q), '新詞': _詞(新句), '基詞': _詞(_子句(s, q['起'], q['迄'])), '基主詞': _主詞詞(s, q['起']), '新片': 新句})
    if _子('百分'):
        for m in _百式.finditer(s):
            k = _分值(m)
            ref = m.group('t')
            q = _找(量們, ref, None, m.start(), s)
            if q is None or q['起'] > m.start():
                continue
            v = k * q['值']
            文 = _寫(q, v)
            名詞 = re.sub('(?i)^(?:the|his|her|their|its) ', '', ref)
            新 = 文 if 文.startswith('$') else f'{文} {名詞}'
            謂 = _子句(s, m.end())
            謂 = 謂[謂.find(m.group(0)) + len(m.group(0)):] if m.group(0) in 謂 else ''
            t = s[:m.start()] + 新 + s[m.end():]
            邊 = {'種': '分', '說': f"{m.group(0)} → {m.group('p')}×{q['值']}＝{新}", '基片': _基片(s, q), '新詞': _詞(_子句(t, m.start(), m.start() + len(新))), '基詞': _詞(_子句(s, q['起'], q['迄'])), '基主詞': _主詞詞(s, q['起']), '謂': _詞(謂)}
            return (t, 邊)
    return None

def _複(q, s):
    字 = A87._字化(s[q['迄']:])
    取 = []
    for w in 字:
        if not re.fullmatch("[A-Za-z][A-Za-z'-]*", w) or w.lower() in A87._名停:
            break
        取.append(w)
        if A87._單(w.lower()) == q['頭']:
            break
    return ' '.join(取) or (q['頭'] or '')
_殘 = re.compile('(?i)\\btwice\\b|\\bdouble\\b|\\bhalf\\b|\\btimes as\\b|\\btimes (?:that|the)\\b|%|\\bpercent\\b|\\bone-third\\b|\\ba third\\b|\\b\\d+/\\d+ of\\b|\\b(?:more|fewer|less)\\b[^.?,;]*\\bthan\\b')
_泛動 = set('have has had get got make made need spend spent cost pay paid earn take took buy bought use used be own collect save\nsee saw count total end wind'.split())
_過去 = {'caught': 'catch', 'ate': 'eat', 'ran': 'run', 'sold': 'sell', 'bought': 'buy', 'made': 'make', 'took': 'take', 'gave': 'give', 'got': 'get', 'spent': 'spend', 'drove': 'drive', 'wrote': 'write', 'swam': 'swim', 'rode': 'ride', 'found': 'find', 'saw': 'see', 'won': 'win', 'grew': 'grow', 'drank': 'drink', 'threw': 'throw', 'built': 'build', 'paid': 'pay', 'held': 'hold', 'kept': 'keep', 'brought': 'bring', 'flew': 'fly', 'read': 'read', 'picked': 'pick', 'baked': 'bake', 'sang': 'sing', 'dug': 'dig', 'fed': 'feed', 'lost': 'lose', 'met': 'meet', 'sent': 'send', 'taught': 'teach', 'told': 'tell', 'thought': 'think', 'wore': 'wear', 'drew': 'draw'}
_合問 = re.compile('(?i)\\b(?:in total|total|altogether|in all|combined|together|both|all|they|them|their|we|us)\\b')

def _百比開():
    return os.environ.get('A1八八_百比', '1') == '1'
_百P = '(?P<p>\\d+(?:\\.\\d+)?)\\s?(?:%|percent\\b)'
_比形 = '(?P<d>higher|lower|greater|larger|bigger|longer|shorter|taller|heavier|lighter|cheaper|smaller|more expensive|less expensive)'
_時位 = '(?:seconds?|minutes?|hours?|days?|weeks?|months?|years?|times|decades?|nights?|mornings?|evenings?)\\b'
_變動 = '(?P<v>increase[sd]?|rise[sn]?|rose|grow[sn]?|grew|go(?:es)? up|went up|gone up|jump(?:s|ed)?|drop(?:s|ped)?|fall(?:s|en)?|fell|decrease[sd]?|decline[sd]?|go(?:es)? down|went down|gone down|(?:is |was |were |are )?reduced|reduces?)'
_問變 = re.compile('(?i)\\b(?:original|originally|initial|initially|before|at first|start|started|percent|percentage|difference|more|less|fewer|than|lose|lost|gain(?:ed)?|increase[sd]?|decrease[sd]?|drop(?:ped)?|change[sd]?|save[sd]?|last year|total|altogether|combined|in all|both|together|sum|overall|years|months|weeks|days)\\b|%')

def _K寫(k):
    t = f'{float(k):.6f}'.rstrip('0').rstrip('.')
    return t if Fraction(t) == k else None

def _百比(s):
    原 = s
    try:
        s, 改1 = _百比較(s)
        s, 改2 = _百漲跌(s)
    except Exception:
        return (原, False)
    return (s, True) if 改1 or 改2 else (原, False)

def _百比較(s):
    改 = False
    for _ in range(6):
        m = re.search('(?i)(?<![\\w.])' + _百P + ' (?:' + _比形 + "|(?P<d2>more|fewer|less)(?P<u>(?: [a-z][a-z'-]*){0,3}?)) than ", s)
        if m:
            p = Fraction(m.group('p')) / 100
            d = (m.group('d') or m.group('d2')).lower()
            下 = d in ('fewer', 'less', 'lower', 'shorter', 'lighter', 'cheaper', 'smaller', 'less expensive')
            k = 1 - p if 下 else 1 + p
            if k <= 0:
                raise _拒('百比 倍數 ≤ 0')
            u = (m.group('u') or '').strip()
            if u and (len(u.split()) > 1 or u.endswith('s') or u in ('money', 'time', 'water', 'food', 'data')):
                新 = f"{_K寫(k)} times as {('many' if u.endswith('s') else 'much')} {u} as "
            else:
                新 = f'{_K寫(k)} times as much as '
            if _K寫(k) is None:
                raise _拒('百比 倍數不是有限小數')
            s = s[:m.start()] + 新 + s[m.end():]
            改 = True
            continue
        m = re.search('(?i)(?<![\\w.])' + _百P + " (?P<d>more|fewer|less)(?P<u>(?: [a-z][a-z'-]*){1,2}?)" + _界 + '(?! than\\b)', s)
        if m and (not re.match('\\s*than\\b', s[m.end():])) and m.group('u').strip().endswith('s'):
            p = Fraction(m.group('p')) / 100
            k = 1 + p if m.group('d').lower() == 'more' else 1 - p
            if k <= 0 or _K寫(k) is None:
                raise _拒('百比 倍數不收')
            s = s[:m.start()] + f"{_K寫(k)} times as many{m.group('u')}" + s[m.end():]
            改 = True
            continue
        break
    return (s, 改)

def _百漲跌(s):
    句們 = A87._句(s)
    if len(句們) < 2:
        return (s, False)
    問 = 句們[-1]
    身 = s[:len(s) - len(問)] if s.endswith(問) else None
    if 身 is None:
        return (s, False)
    改 = False
    上次 = [None, None]
    for _ in range(6):
        m = re.search('(?i)\\b' + _變動 + ' by ' + _百P + ' (?=to (?:\\$)?\\d)', 身)
        if m:
            if _專名開():
                身 = 身[:m.start()] + 'is now ' + re.sub('^to ', '', 身[m.end():])
            else:
                身 = 身[:m.start()] + m.group('v') + ' ' + 身[m.end():]
            改 = True
            continue
        m = re.search('(?i)\\b' + _變動 + '(?: in value)?(?: by)?(?: about| around| approximately| roughly)?(?P<又> another| an additional| a further| an extra)? ' + _百P + '(?! of\\b)', 身)
        m2 = re.search('(?i)\\b(?:an?|another) (?<![\\w.])' + _百P + ' (?P<v>raise|pay raise|increase|decrease|drop|reduction|cut|pay cut)\\b', 身)
        if m2 and (not m or m2.start() < m.start()):
            m = m2
        m3 = re.search('(?i)\\band (?:by )?(?P<又>another|a further|an additional|an extra) ' + _百P + '(?! of\\b)', 身) if 上次[0] else None
        if m3 and (not m or m3.start() < m.start()):
            m = m3
        if not m:
            break
        v = m.group('v').lower() if m.groupdict().get('v') else 上次[1]
        上 = bool(re.match('(?:increase|rise|rose|grow|grew|go(?:es)? up|went up|gone up|jump|raise|pay raise)', v))
        k = 1 + Fraction(m.group('p')) / 100 * (1 if 上 else -1)
        if k <= 0:
            raise _拒('漲跌 倍數 ≤ 0')
        句起 = max(身.rfind('. ', 0, m.start()), 身.rfind('? ', 0, m.start()), 身.rfind('! ', 0, m.start()))
        前句起 = max(身.rfind('. ', 0, max(句起, 0)), 身.rfind('? ', 0, max(句起, 0)), -1) if 句起 > 0 else -1
        窗 = 身[前句起 + 1:m.start()]
        候 = [x for x in re.finditer('(?<![\\w.,])(?P<錢>\\$)?(?P<n>\\d+(?:\\.\\d+)?)(?![\\d.,]*\\d)(?!\\s?(?:%|percent\\b))', 窗) if not re.match('\\s+(?:(?:more|full|whole|long|straight|consecutive) )?' + _時位, 窗[x.end():]) and (not re.match('\\s+times\\b', 窗[x.end():]))]
        if m.groupdict().get('又'):
            if 上次[0] is None:
                raise _拒('another 前面沒有漲跌')
            起, 迄 = 上次[0]
            候 = []
        elif not 候:
            raise _拒('漲跌 找不到被改的量')
        if 候 and v not in ('raise', 'pay raise'):
            種 = {bool(x.group('錢')) for x in 候}
            if len(候) > 1 and len(種) == 1:
                主 = re.findall('[a-z]+', 身[句起 + 1:m.start()].lower())
                對 = [x for x in 候 if any((w in 主 for w in re.findall('[a-z]+', re.split('[.?!,;]', 窗[x.end():x.end() + 25])[0].lower())[:2] if len(w) >= 4))]
                if len(對) != 1:
                    raise _拒('漲跌 被改的量不唯一')
                候 = 對
        if 候:
            b = 候[-1]
            起 = 前句起 + 1 + b.start('n')
            迄 = 前句起 + 1 + b.end('n')
        新值 = Fraction(身[起:迄]) * k
        t = _K寫(新值)
        if t is None:
            raise _拒('漲跌 新值不是有限小數')
        身 = 身[:起] + t + 身[迄:]
        差 = len(t) - (迄 - 起)
        ms, me = (m.start() + 差, m.end() + 差)
        if ms < 起:
            raise _拒('漲跌 被改的量在漲跌詞之後')
        身 = 身[:ms] + '\x00' + 身[me:]
        上次[:] = [(起, 起 + len(t)), v]
        改 = True
    if not 改:
        return (s, False)
    if '\x00' in 身:
        if _問變.search(問):
            raise _拒('問句問原值／漲跌量（狀態改變後的值才收）')
        新句 = []
        for 句 in A87._句(身):
            if '\x00' in 句:
                if re.search('\\d', re.sub('(?i)\\b\\d+(?:\\.\\d+)? (?!per\\b)(?:[a-z]+ )?' + _時位, '', 句.replace('\x00', ''))):
                    i = 句.index('\x00')
                    切 = [x.start() for x in re.finditer(',? and |, ', 句[:i])]
                    if _專名開() and 切 and (not re.search('\\d', 句[切[-1]:])) and re.search('\\d', 句[:切[-1]]):
                        新句.append(句[:切[-1]].rstrip(' ,') + '.')
                        continue
                    raise _拒('漲跌句裡還有別的數（刪句會丟資訊）')
                continue
            新句.append(句)
        身 = ' '.join(新句) + ' '
        if _專名開():
            問 = re.sub('(?i),? after (?:all )?(?:this|that|these|those)(?: (?:time|period|changes?|years?|months?|weeks?|days?))?(?=\\s*\\?)', '', 問)
    return (re.sub('\\s+', ' ', 身 + 問).strip(), True)

def _專名開():
    return 開() and os.environ.get('A1八八_專名', '1') not in ('0', '', 'false', 'False')
_親稱 = '(?:sister|brother|friend|best friend|mother|father|mom|dad|son|daughter|cousin|wife|husband|uncle|aunt|neighbou?r|grandmother|grandfather|grandma|grandpa|niece|nephew|boss|coworker|co-worker|classmate|roommate|partner|teammate|boyfriend|girlfriend|fiancée?|twin|sibling|colleague)'
_專字 = '[A-Z][A-Za-z]*(?:&[A-Z][A-Za-z]*)+|[A-Z][A-Za-z]*'

def _專名(s):
    s = re.sub('\\b(?:[Hh]is|[Hh]er|[Tt]heir|[Mm]y|[Oo]ur)(?: (?:older|younger|little|big|elder|baby|twin))? ' + _親稱 + ',? (?=[A-Z][a-z]+\\b)', '', s)
    s = re.sub('\\b([A-Z][a-z]+), (?:his|her|their) (?:older |younger |little |big )?' + _親稱 + ',', '\\1', s)
    停 = _非名 | A87._非人大寫 if hasattr(A87, '_非人大寫') else _非名

    def 換(m):
        字們 = re.findall('[A-Za-z&]+|\\bof\\b', m.group(0))
        前 = []
        while 字們 and (字們[0] in 停 or re.fullmatch(_星期, 字們[0])):
            前.append(字們.pop(0))
        大 = [w for w in 字們 if w != 'of']
        if not 字們 or 字們[-1] == 'of' or (len(大) < 2 and '&' not in ''.join(大)):
            return m.group(0)
        if any((w in 停 or re.fullmatch(_星期, w) for w in 大)):
            return m.group(0)
        合 = re.sub('[^A-Za-z]', '', ''.join(字們))
        return ' '.join(前 + [合[0].upper() + 合[1:].lower()])
    return re.sub("(?<![\\w&'])(?:" + _專字 + ')(?:(?: of| &)? (?:' + _專字 + '))*(?![\\w&])', 換, s)

def 改寫(q):
    s = A87._正規(q)
    if _專名開():
        s = _專名(s)
    百改 = False
    if _百比開():
        s, 百改 = _百比(s)
    if _擋.search(s):
        raise _拒('關係詞的說法本件不收（K 倍再加減／快慢／年齡／頻率…）')
    if not _殘.search(s) and (not (_專名開() and _倍式們[-1][1].search(s))):
        if 百改:
            return (s, [])
        raise _拒('題中沒有關係詞')
    邊們 = []
    for _ in range(6):
        r = _一步(s)
        if r is None:
            break
        s = re.sub('\\s+', ' ', r[0])
        邊們.append(r[1])
    if not 邊們:
        raise _拒('關係邊綁不到唯一的量')
    if _殘.search(s) or (_專名開() and _倍式們[-1][1].search(s)):
        raise _拒('改寫完還有沒解的關係詞')
    return (s, 邊們)

def _去基(s, 邊們, 去們):
    已 = set()
    for e in 去們:
        片 = e['基片']
        if 片 in 已:
            continue
        已.add(片)
        if s.count(片) != 1:
            if _專名開() and s.count(片) == 0 and any((x.startswith(片) or 片.startswith(x) for x in 已)):
                continue
            raise _拒(f'被指的量在改寫後的題文找不到唯一位置（{片.strip()}）')
        m = re.search('(?<![\\w.])(\\$)?' + _NUM, 片)
        if not m:
            raise _拒('被指的量片段裡沒有數')
        s = s.replace(片, 片[:m.start()] + ('some money' if m.group(1) else 'some') + 片[m.end():], 1)
    return s

def _計畫基(s, e):
    if os.environ.get('A1八八計畫基', '1') in ('0', 'false', 'False') or not e.get('基片'):
        return False
    try:
        import 英文讀解_實現性 as 實
        片 = 題文正規.切句(e['基片'], '舊單空白')[0]
        for 句 in A87._句(s):
            if 片 not in 句:
                continue
            類, 標, _v = 實.分類(句)
            if 類 != '未發生' or not 標:
                mb = re.search('(?i)\\b(?:had |has |have )?(?:budgeted|reserved|set aside money) (?:for|on)\\b', 句)
                if not mb:
                    return False
                標 = mb.group(0)
            m = re.search('(?<![\\w.])\\$?' + _NUM, e['基片'])
            段 = 實.意圖段(句, 標)
            return bool(m and m.group(0).lstrip('$') in 段)
    except Exception:
        return False
    return False

def 算(q, 詳=False):
    s, 邊們 = 改寫(q)
    問 = A87._句(s)[-1]
    問詞 = _詞(re.sub('(?i)^.*?\\b(?=how|what|calculate|find|determine)', '', 問))
    合 = bool(_合問.search(問))
    mv = re.search('(?i)\\b(?:can|could|did|does|do|will|would|should|must)\\s+(?:[A-Z][a-z]+|he|she|they|it|we|you|i|(?:the|his|her|their|each) [a-z]+)\\s+([a-z]+)\\b', 問)
    if mv and _事件開() and (mv.group(1).lower() in ('the', 'a', 'an', 'be')):
        mv = None
    if mv:
        動 = mv.group(1).lower()
        身 = {A87._幹(A87._單(w)) for w in re.findall('[a-z]+', ' '.join(A87._句(s)[:-1]).lower())}
        動 = _過去.get(動, 動)
        身 |= {A87._幹(_過去.get(w, w)) for w in re.findall('[a-z]+', ' '.join(A87._句(s)[:-1]).lower())}
        if 動 not in _泛動 and A87._幹(A87._單(動)) not in 身 and (not (A87._幹(動)[:4] and any((w.startswith(A87._幹(動)[:4]) for w in 身)))):
            raise _拒(f'問句動詞 {動} 題身沒有（問的可能是別件事）')
    if _事件開() and any((e.get('事') for e in 邊們)) and _時鍵們(問):
        快 = _快照(s)
        if 快 is not None:
            if 詳:
                print('改寫：', s)
            return (快, f"關係邊 {'；'.join((e['說'] for e in 邊們))}｜時點快照", s)
    去 = []
    for e in 邊們:
        if _計畫基(s, e):
            if 合 or re.search('(?i)\\b(?:plan|planned|plans|supposed|intended|expected|hoped|budget|budgeted|meant|wanted|going to)\\b', 問):
                raise _拒('被指的量是計畫（沒發生），問合計／問計畫這一版不收')
            去.append(e)
            continue
        if e['種'] == '分':
            if not e['謂'] & 問詞:
                raise _拒(f"部分量的謂語 {sorted(e['謂'])} 問句沒點到（問的可能是補集）")
            去.append(e)
            continue
        新, 基 = (e['新詞'] - e['基詞'], e['基詞'] - e['新詞'] - e.get('基主詞', set()))
        if 問詞 & 新 and (not 問詞 & 基) and (not 合):
            去.append(e)
        elif 問詞 & 基 and (not 問詞 & 新) and (not 合):
            raise _拒('問的是被指的量（關係用不到）')
    if any((e['種'] != '分' for e in 去)):
        去 = list(邊們)
        for e in 邊們:
            if e['種'] != '分' and (not e['新詞'] - e['基詞'] & 問詞) and e.get('新片'):
                去.append({'基片': e['新片']})
    t = _去基(s, 邊們, 去) if 去 else s
    句們 = A87._句(t)
    mc = re.match('(?i)^(?:if|given that) ([^,?]*\\d[^,?]*), ((?:how|what)\\b.*)$', 句們[-1])
    if mc and (not re.search('(?i)\\b(?:how|what)\\b', mc.group(1))):
        句們[-1:] = [mc.group(1)[0].upper() + mc.group(1)[1:] + '.', mc.group(2)[0].upper() + mc.group(2)[1:]]
        t = ' '.join(句們)
    if 去 and _專名開():
        句們0 = A87._句(t)
        留 = [x for x in 句們0[:-1] if re.search('\\d', x) or not re.search('(?i)\\bsome(?: money)?\\b', x) or (not A87._擋全.search(x))]
        if len(留) < len(句們0) - 1 and any((re.search('\\d', x) for x in 留)):
            t = ' '.join(留 + 句們0[-1:])
    if 詳:
        print('改寫：', s)
        if 去:
            print('去基：', t)
        for e in 邊們:
            print('  邊：', e['說'])
    import 帳守恆守門
    t, 矛盾 = 帳守恆守門.同帳合併(t)
    if 矛盾:
        raise _拒(矛盾)
    try:
        值, 說 = A87.算(t, 詳=詳, 准加=True)
    except A87._拒 as e:
        原因 = str(e)
        快 = _快照(s) if _事件開() and any((x.get('事') for x in 邊們)) else None
        說 = f'時點快照（DP 拒：{原因}）'
        if 快 is None and _事件開() and any((x.get('事') for x in 邊們)):
            t2 = _去時(t)
            if t2 and t2 != t:
                try:
                    快, 說2 = A87.算(t2, 詳=詳, 准加=True)
                    說 = f'去時點標籤後 DP 相加：{說2}'
                except A87._拒:
                    快 = None
        if 快 is None:
            raise _拒(f'DP：{原因}')
        值 = 快
    return (值, f"關係邊 {'；'.join((e['說'] for e in 邊們))}｜{說}", t)

def 解(q):
    if 中 or not 開():
        return None
    import 英文讀解_A1百十 as _A110
    try:
        x = _A110.屬性解(q) or _A110.換算解(q)
    except Exception:
        x = None
    if x is not None:
        值, 說 = x
        v = int(值) if 值.denominator == 1 else float(值)
        return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（{說}）', f'答：{v}']}
    try:
        值, 說, _s = 算(q)
    except _拒:
        try:
            x = _A110.範圍算(q)
        except Exception:
            x = None
        if x is None:
            return None
        值, 說 = x
    except Exception:
        return None
    v = int(值) if 值.denominator == 1 else float(值)
    return {'status': 'ok', '路由': '英文讀解', 'value': v, '推測': False, '過程': [f'（A1八八 關係量：{說}）', f'答：{v}']}

def 拒因(q):
    try:
        算(q)
        return None
    except (_拒, A87._拒) as e:
        return str(e)
    except Exception as e:
        return f'例外 {type(e).__name__}: {e}'
if __name__ == '__main__':
    for q in sys.argv[1:]:
        if not q.startswith('--'):
            try:
                print(算(q, 詳=True)[:2])
            except (_拒, A87._拒) as e:
                print('拒：', e)
