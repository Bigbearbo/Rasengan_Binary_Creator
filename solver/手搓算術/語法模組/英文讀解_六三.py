# -*- coding: utf-8 -*-
import os
import re
import sys
from fractions import Fraction

def 開():
    return os.environ.get('英文讀解_六三', '1') != '0' and '--不要讀解_六三' not in sys.argv

def _子(k):
    return os.environ.get(f'英文讀解_六三_{k}', '1') != '0' and f'--不要讀解_六三_{k}' not in sys.argv
_詞數 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_詞數.update({'thirty': 30, 'forty': 40, 'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90, 'hundred': 100})
_數 = '(?:\\d[\\d,]*(?:\\.\\d+)?|(?:' + '|'.join(sorted(_詞數, key=len, reverse=True)) + ')(?:-(?:one|two|three|four|five|six|seven|eight|nine))?)'

def _值(s):
    s = s.lower().replace(',', '').strip()
    if re.fullmatch('\\d+(?:\\.\\d+)?', s):
        return Fraction(s)
    if '-' in s:
        a, b = s.split('-', 1)
        return Fraction(_詞數[a] + _詞數[b])
    return Fraction(_詞數[s])

def _數們(t):
    t = re.sub('\\b\\d{1,2}:\\d{2}\\b', ' 時刻 ', t)
    return [m.group(0) for m in re.finditer('(?<![\\w.])' + _數 + '(?![\\w])', t, re.I)]

def _收(v, 名, 說):
    值 = int(v) if Fraction(v).denominator == 1 else float(v)
    return {'status': 'ok', '路由': '英文讀解', 'value': 值, '推測': False, '過程': [f'短句：（讀英文六三 {名}）{說}', f'答：{值}']}
_ie複 = {'cookies', 'movies', 'pies', 'brownies', 'calories', 'zombies', 'rookies', 'goalies', 'smoothies', 'selfies', 'ties', 'lies', 'hippies', 'veggies', 'aunties', 'magpies', 'genies', 'budgies'}

def _單(y):
    y = y.lower()
    if y in _ie複:
        return y[:-1]
    if y.endswith('ies') and len(y) > 4:
        return y[:-3] + 'y'
    if re.search('(?:ss|x|ch|sh)es$', y):
        return y[:-2]
    return y[:-1] if y.endswith('s') and (not y.endswith('ss')) else y
_保 = '\ue001'
_句號 = '\ue000'
_頭銜 = '(?:Mrs|Mr|Ms|Dr|St|Jr|Sr|Mt|Prof|Capt|Gen|Lt|Sgt)'

def 切句(q):
    try:
        from 共用前處理 import sentences
        return sentences(q)
    except Exception:
        return _切句備(q)

def _切句備(q):
    t = q.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('\ufeff', '')
    t = re.sub('\\s+', ' ', t).strip()
    t = re.sub('(?<=\\d)\\.(?=\\d)', _保, t)
    t = re.sub('\\b([apAP])\\.\\s?([mM])\\.', lambda m: m.group(1) + _保 + m.group(2) + _保, t)
    t = re.sub('\\b(' + _頭銜 + ')\\.(?= [A-Z])', '\\1' + _保, t)
    t = re.sub('([.?!])(?=\\s+[A-Z0-9\\"\'$(]|\\s*$)', lambda m: m.group(1) + _句號, t)
    t = re.sub('([apAP]' + _保 + '[mM]' + _保 + ')(?=\\s+[A-Z])', '\\1' + _句號, t)
    句們 = [x.strip() for x in t.split(_句號) if x.strip()]
    return [x.replace(_保, '.') for x in 句們]

def 標準化(q):
    out = []
    for s in 切句(q):
        s = re.sub('\\b(' + _頭銜 + ')\\.(?= [A-Z])', '\\1', s)
        s = re.sub('\\b([apAP])\\.\\s?([mM])\\.', lambda m: (m.group(1) + m.group(2)).lower(), s)
        if not re.search('[.?!]$', s):
            s += '.'
        out.append(s)
    return ' '.join(out)
_長度單位 = {'inch', 'foot', 'feet', 'centimeter', 'meter', 'millimeter', 'yard', 'mile', 'kilometer', 'cm', 'mm', 'm', 'ft', 'in'}
_實體句 = re.compile('^(?:A|An|The) (?P<np>(?:[a-z]+ ){0,2}[a-z]+) (?:has|had|have) (?P<n>' + _數 + ') (?P<x>[a-z]+)\\.?$')
_屬性句 = re.compile("^(?P<np>(?:(?:A|An|The) (?:[a-z]+ ){0,1}[a-z]+)|(?:[A-Z][a-z]+'s [a-z]+)) is (?P<n>" + _數 + ') (?P<u>[a-z]+) (?P<adj>long|tall|high|wide|deep)\\.?$')
外界 = '外界'
_概念表路 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '英文階梯', '概念表.jsonl')
_概念快 = []
_不規原 = {'took': 'take', 'taken': 'take', 'takes': 'take', 'gave': 'give', 'given': 'give', 'ate': 'eat', 'eaten': 'eat', 'spent': 'spend', 'bought': 'buy', 'paid': 'pay', 'lost': 'lose', 'made': 'make', 'grew': 'grow', 'grown': 'grow', 'shrank': 'shrink', 'shrunk': 'shrink', 'left': 'leave', 'came': 'come', 'sent': 'send', 'quit': 'quit', 'quits': 'quit', 'brought': 'bring', 'put': 'put', 'enrol': 'enroll', 'hired': 'hire', 'baked': 'bake', 'used': 'use', 'added': 'add', 'removed': 'remove', 'joined': 'join', 'enrolled': 'enroll', 'arrived': 'arrive', 'returned': 'return', 'gained': 'gain', 'increased': 'increase', 'decreased': 'decrease', 'handed': 'hand', 'dropped': 'drop', 'moved': 'move', 'signed': 'sign', 'expelled': 'expel', 'admitted': 'admit', 'recruited': 'recruit', 'accepted': 'accept', 'fired': 'fire', 'planned': 'plan', 'intended': 'intend', 'wanted': 'want', 'hoped': 'hope', 'promised': 'promise', 'sold': 'sell', 'found': 'find', 'threw': 'throw', 'thrown': 'throw', 'broke': 'break', 'broken': 'break', 'saved': 'save', 'earned': 'earn', 'discarded': 'discard', 'picked': 'pick', 'cracked': 'break', 'spoiled': 'break', 'rotted': 'break'}

def _概念表():
    if not _概念快:
        import json
        with open(_概念表路, encoding='utf-8') as f:
            _概念快.extend((json.loads(l) for l in f if l.strip()))
    return _概念快

def _原形(片語):
    w = 片語.lower().split()
    if not w:
        return ''
    v = w[0]
    if v in _不規原:
        v = _不規原[v]
    elif v.endswith('ies'):
        v = v[:-3] + 'y'
    elif re.search('(?:ss|sh|ch|x|o)es$', v):
        v = v[:-2]
    elif v.endswith('s') and (not v.endswith('ss')):
        v = v[:-1]
    elif v.endswith('ed'):
        v = v[:-1] if v[:-1] in {'arrive', 'move', 'remove', 'use', 'bake', 'hire', 'increase', 'decrease', 'come'} else v[:-2]
    return ' '.join([v] + w[1:])

def 查概念(片語, 環境=None):
    環境 = 環境 or {}
    原 = _原形(片語)
    頭 = 原.split()[0] if 原 else ''
    行們 = [d for d in _概念表() if d['概念'] not in ('模態', '時點') and (d['詞'] == 原 or d['詞'] == 頭 or 原.startswith(d['詞'] + ' ') or (片語.lower() in d.get('形', ())))]
    if any((d['詞'] == 原 for d in 行們)):
        行們 = [d for d in 行們 if d['詞'] == 原]
    out = []
    for d in 行們:
        c = d['條件']
        if '受詞是長度' in c and _單(環境.get('受詞單位') or '') not in _長度單位:
            continue
        if '不是長度單位' in c and _單(環境.get('受詞單位') or '') in _長度單位:
            continue
        if '捕到' in c and (not 環境.get('前文放回')):
            continue
        if d['詞'] == 'take' and d['概念'] == '移轉' and (not 環境.get('有from')):
            continue
        out.append(d)
    return out

def 被動方向(行們):
    號 = set()
    for d in 行們:
        s = d.get('槽位對應') or {}
        if d.get('概念') == '變化' and s.get('±值'):
            號.add('-' if '−' in s['±值'] else '+')
            continue
        if d.get('概念') != '移轉':
            return None
        給, 收 = (s.get('給方', ''), s.get('收方', ''))
        出 = 收.startswith('外界') or '被動沒主詞＝外界' in 收
        if 出 == 給.startswith('外界'):
            return None
        號.add('-' if 出 else '+')
    return 號.pop() if len(號) == 1 else None

def _原語(動, 主, 受=None, 環境=None):

    def 填(槽):
        if 槽.startswith('外界'):
            return 外界
        if 槽.startswith('原處') or 槽.startswith('家'):
            return 槽[:2] if 槽.startswith('原處') else '家'
        if 槽.startswith('主詞') or 槽.startswith('群體'):
            return 主
        return 受 if 受 is not None else 主
    事們 = []
    for d in 查概念(動, 環境):
        槽 = d['槽位對應']
        if d['概念'] == '移轉':
            甲, 乙 = (填(槽['給方']), 填(槽['收方']))
            if 動.lower().startswith(('taken', 'removed')) and 甲 == 乙:
                乙 = 外界
            事們.append(('移轉', 甲, 乙))
        elif d['概念'] == '變化':
            事們.append(('變化-' if '−' in 槽.get('±值', '') else '變化+', 主, d.get('細類')))
    if not 事們:
        return None
    if len({_得失(e, 主) for e in 事們}) > 1:
        return None
    return 事們[0]

def _得失(事件, 帳主):
    種, 甲, 乙 = 事件
    if 種 == '移轉':
        if 乙 == 帳主 and 甲 != 帳主:
            return 1
        if 甲 == 帳主 and 乙 != 帳主:
            return -1
        return None
    if 種 in ('變化+', '變化-'):
        return (1 if 種 == '變化+' else -1) if 甲 == 帳主 else None
    return None

def _寫原語(事件, 物, n):
    種, 甲, 乙 = 事件
    if 種 == '移轉':
        return f'移轉（{甲}，{乙}，{物}，{n}）'
    return f"變化（{甲}，{物}，{('+' if 種 == '變化+' else '−')}{n}）" + (f'〔{乙}〕' if 乙 else '')
_成員動 = 'join|joins|joined|enroll|enrolls|enrolled|enrol|arrive|arrives|arrived|come|comes|came|signed up|sign up|hired|recruited|admitted|accepted|added|taken from|taken out of|removed from|leave|leaves|left|quit|quits|dropped out|drop out|drops out|transferred out|moved away|move away|removed|fired|expelled'
_自身動 = 'gains|gained|gain|loses|lost|lose|increases|increased|decreases|decreased|grows|grew|shrinks|shrank'

def _事件(子句, E, X, 記=None):
    s = 子句.strip().rstrip('.')
    六四 = os.environ.get('英文讀解_六四', '1') != '0'
    成員動 = _成員動 + ('|sold|broke|broken|cracked|spoiled|rotted|thrown away|thrown out|discarded|found' if 六四 else '')
    自身動 = _自身動 + ('|sold|sells|found|finds|threw away|throws away|threw out|discarded|discards|picked up|picks up' if 六四 else '')
    m = re.match('^(?P<n>' + _數 + ') (?:new |more |additional |extra |of the )?(?P<x>[a-z]+) (?:(?:are|were|is|was|get|got|have been|has been) )?(?P<v>' + 成員動 + ')(?: (?:the|this|that) (?P<e>(?:[a-z]+ ){0,2}[a-z]+))?$', s, re.I)
    if m and _單(m.group('x')) == _單(X) and (not m.group('e') or m.group('e').lower() == E.lower()):
        ev = _原語(m.group('v').lower(), E)
    else:
        m = re.match('^(?:it|they|the ' + re.escape(E) + ') (?P<v>' + 自身動 + ') (?P<n>' + _數 + ') (?:new |more |additional )?(?P<x>[a-z]+)$', s, re.I)
        if not (m and _單(m.group('x')) == _單(X)):
            return None
        ev = _原語(m.group('v').lower(), E)
    號 = _得失(ev, E) if ev else None
    if 號 is None:
        return None
    if 記 is not None:
        記.append(_寫原語(ev, X, m.group('n')))
    return f"The {E} {('gains' if 號 > 0 else 'loses')} {m.group('n')} {X}"

def _二三(身, 問, 用們):
    if not 身:
        return None
    if re.search('(?i)\\b(?:returned|released|put back|threw back|let go)\\b', ' '.join(身 + [問])):
        return None
    m = _實體句.match(身[0])
    if m:
        E, X = (m.group('np'), m.group('x'))
        新身 = [f"The {E} has {m.group('n')} {X}."]
        事們 = list(身[1:])
        qm = re.match('^If (?P<c>[^,]+), (?P<q>.+)$', 問)
        if qm:
            事們.append(qm.group('c'))
            問 = qm.group('q')[0].upper() + qm.group('q')[1:]
        if not 事們:
            return None
        記 = []
        for c in 事們:
            e = _事件(c, E, X, 記)
            if e is None:
                return None
            新身.append(e + '.')
        用們.append('原語 ' + '；'.join(記))
        pm = re.match('^How many (?:total |more )?(?P<x>[a-z]+) (?:are there|are|will there be|would there be|does (?:it|the ' + re.escape(E) + ') have(?: now)?|will (?:it|the ' + re.escape(E) + ') have)(?: (?:in|on|at) (?:the ' + re.escape(E) + '|it))?(?: now| in total| altogether| in all)?\\?$', 問, re.I)
        if not pm or _單(pm.group('x')) != _單(X):
            return None
        用們 += ['二 名詞虛化', '三 增減']
        return 新身 + [f'How many {X} does the {E} have now?']
    m = _屬性句.match(身[0])
    if m:
        np_, u, adj = (m.group('np'), m.group('u'), m.group('adj'))
        np2 = np_ if "'" in np_ else 'the ' + np_.split(' ', 1)[1]
        事們 = list(身[1:])
        qm = re.match('^If (?P<c>[^,]+), (?P<q>.+)$', 問)
        if qm:
            事們.append(qm.group('c'))
            問 = qm.group('q')[0].upper() + qm.group('q')[1:]
        if len(事們) != 1:
            return None
        head = np_.split()[-1]
        em = re.match('^(?:(?:her|his|its|their|the) ' + re.escape(head) + '|it|' + re.escape(np_) + ') (?P<v>grows|grew|grow|shrinks|shrank|shrink) (?P<n>' + _數 + ') (?P<more>more )?(?P<u>[a-z]+)\\.?$', 事們[0].strip(), re.I)
        if not em:
            return None
        u2 = em.group('u')
        if _單(u) != _單(u2):
            if _單(u) in _長度單位 or not em.group('more') or _單(u2) not in _長度單位:
                return None
            用們.append(f'三 單位錨定（{u}→{u2}：more 指同一量）')
            u = u2
        ev = _原語(em.group('v').lower(), np2, 環境={'受詞單位': u})
        v3 = 'grows' if _得失(ev, np2) == 1 else 'shrinks'
        用們.append('原語 ' + _寫原語(ev, u, em.group('n')))
        pm = re.match('^How ' + adj + ' (?:will|would|is) (?:it|' + re.escape(np2) + '|(?:her|his|its|their) ' + re.escape(head) + ') (?:be|be now|now)\\?$', 問, re.I)
        if not pm:
            return None
        用們 += ['二 名詞虛化', '三 增減']
        NP = np2[0].upper() + np2[1:]
        return [f"{NP} is {m.group('n')} {u} {adj}.", f"{NP} {v3} {em.group('n')} {u}.", f'How {adj} is {np2} now?']
    return None
_星期 = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

def _四(身, 問, 用們):
    新, 用 = ([], False)
    for s in 身:
        m = re.match('^(?P<h>.+? (?P<n>' + _數 + ') (?:[a-z]+ ){0,2}[a-z]+) on (?:every|each) day (?:that|which) (?:starts|begins|start|begin) with (?:the )?letters? (?P<L>[A-Z](?:(?:,| and| or|,? and|,? or) [A-Z])*)\\.?$', s)
        if m:
            字 = set(re.findall('\\b[A-Z]\\b', m.group('L')))
            k = sum((1 for d in _星期 if d[0] in 字))
            if k == 0 or 'week' not in 問.lower():
                return None
            s = re.sub('\\b' + re.escape(m.group('n')) + '\\b', str(_值(m.group('n')) * k), m.group('h'), count=1) + ' each week.'
            用們.append(f"四 星期表（字首 {'／'.join(sorted(字))}＝{k} 天）")
            用 = True
        else:
            m2 = re.match('^(?P<h>.+? (?P<n>' + _數 + ') (?:[a-z]+ ){0,2}[a-z]+) (?:on every weekday|every weekday|on weekdays)\\.?$', s)
            m3 = re.match('^(?P<h>.+? (?P<n>' + _數 + ') (?:[a-z]+ ){0,2}[a-z]+) (?:on weekends|every weekend day|on each weekend day)\\.?$', s)
            mm = m2 or m3
            if mm and 'week' in 問.lower():
                k = 5 if m2 else 2
                s = re.sub('\\b' + re.escape(mm.group('n')) + '\\b', str(_值(mm.group('n')) * k), mm.group('h'), count=1) + ' each week.'
                用們.append(f"四 星期表（{('平日 5' if m2 else '週末 2')} 天）")
                用 = True
            else:
                s2 = re.sub('\\b(' + _數 + ' (?:[a-z]+ ){0,2}[a-z]+) on every (day|week|month|hour|year)\\b', '\\1 each \\2', s)
                if s2 != s:
                    用們.append('四 on every U → each U')
                    s, 用 = (s2, True)
        新.append(s)
    return 新 if 用 else None

def _動作A(身, 問):
    m = None
    for s in 身:
        m = re.match('^(?P<s>[A-Z][a-z]+(?: [A-Z][a-z]+)?) (?P<v>[a-z]+s) ' + _數 + ' (?:[a-z]+ ){0,2}[a-z]+ (?:each|every|per|a) [a-z]+\\.?$', s)
        if m:
            break
    if not m:
        return None
    v = m.group('v')
    根 = v[:-1]
    if not re.search('\\b' + re.escape(根) + '\\b', 問):
        return None
    return ([x.replace(' ' + v + ' ', ' makes ') for x in 身], re.sub('\\b' + re.escape(根) + '\\b', 'make', 問))
_時刻式 = re.compile("\\b(?P<h>\\d{1,2}):(?P<m>\\d{2})(?:\\s*(?P<ap>[ap])\\.?\\s?m\\b\\.?)?|\\b(?P<h2>\\d{1,2})\\s*(?:(?P<ap2>[ap])\\.?\\s?m\\b\\.?|o'clock)|\\b(?P<nm>noon|midnight)\\b", re.I)

def _時刻(m):
    if m.group('nm'):
        return (12 * 60 if m.group('nm').lower() == 'noon' else 0, 'a')
    if m.group('h') is not None:
        h, mi, ap = (int(m.group('h')), int(m.group('m')), m.group('ap'))
    else:
        h, mi, ap = (int(m.group('h2')), 0, m.group('ap2'))
    if ap:
        ap = ap.lower()
        h = h % 12 + (12 if ap == 'p' else 0)
    return (h * 60 + mi, ap)

def _寫時(t, ap):
    t %= 24 * 60
    h, mi = divmod(t, 60)
    if ap:
        return f"{h % 12 or 12}:{mi:02d} {('p.m.' if h >= 12 else 'a.m.')}"
    return f'{h % 12 or 12}:{mi:02d}'
_時長式 = re.compile('\\b(?P<hn>' + _數 + '|an?)(?P<half> and a half)? hours?(?: and (?P<mn>' + _數 + ') minutes?)?|\\bhalf an hour\\b|\\b(?P<mo>' + _數 + ') minutes?\\b', re.I)

def _時長(s):
    tot, 有 = (0, False)
    for m in _時長式.finditer(s):
        有 = True
        if m.group(0).lower() == 'half an hour':
            tot += 30
        elif m.group('mo'):
            tot += int(_值(m.group('mo')))
        else:
            hn = m.group('hn').lower()
            tot += 60 * (1 if hn in ('a', 'an') else int(_值(hn))) + (30 if m.group('half') else 0) + (int(_值(m.group('mn'))) if m.group('mn') else 0)
    return tot if 有 else None

def _五(句們):
    if len(句們) < 2:
        return None
    問 = 句們[-1]
    全 = ' '.join(句們)
    時們 = list(_時刻式.finditer(全))
    if len(時們) != 1:
        return None
    t0, ap = _時刻(時們[0])
    if re.search('(?i)^what time (?:does|did|will|would) .+? (?:end|finish|be over|get out|stop|close|arrive|be done|be finished)\\?$', 問):
        起 = [s for s in 句們[:-1] if re.search('(?i)\\b(?:begins?|began|starts?|started|opens?|opened|leaves|left|departs?|departed)\\b(?: [a-z]+){0,3} at\\b', s) and _時刻式.search(s)]
        長 = [s for s in 句們[:-1] if re.search('(?i)\\b(?:lasts?|lasted|takes?|took|runs?|ran|is|was)\\b(?: for)? ', s) and _時長(s) and (not _時刻式.search(s))]
        if len(起) == 1 and len(長) == 1:
            d = _時長(長[0])
            return (_寫時(t0 + d, ap), f'開始 {_寫時(t0, ap)} ＋ 時長 {d} 分 → {_寫時(t0 + d, ap)}')
    qm = re.search('(?i)^If .+? (?:at|by) .+?, what time (?:should|must|does|do|will|would) (?:he|she|they|I|we|you|[A-Z][a-z]+) (?:put|start|begin|leave|get|set|turn|go)\\b', 問)
    if qm and _時刻式.search(問):
        長 = [s for s in 句們[:-1] if re.search('(?i)\\b(?:takes?|took|needs?|lasts?)\\b', s) and _時長(s)]
        if len(長) == 1 and len(句們) == 2:
            d = _時長(長[0])
            return (_寫時(t0 - d, ap), f'目標 {_寫時(t0, ap)} − 需要 {d} 分 → {_寫時(t0 - d, ap)}')
    return None
_序 = {w: i + 1 for i, w in enumerate('first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth'.split())}
_序寫 = {v: k for k, v in _序.items()}
_序前後 = '(?:in front of|ahead of|before|behind|after)'
_序格 = '(?:spots?|places?|people|persons|spaces?|positions?|kids)'
_序前 = ('in front of', 'ahead of', 'before')
if os.environ.get('量概念_順位', '1') != '0':
    try:
        import 規則語言 as _規語六
        _序 = {w: int(v) for w, v in _規語六.值('量·順位·序詞', '序').items()} or _序
        _序寫 = {v: k for k, v in _序.items()}
        _序前後 = _規語六.編譯('量·順位·前後')
        _序格 = _規語六.編譯('量·順位·格')
        _序前 = tuple((w for w, v in _規語六.值('量·順位·前後', '正負').items() if str(v) == '-1')) or _序前
    except Exception:
        pass

def _序值(s):
    s = s.lower()
    if s in _序:
        return _序[s]
    m = re.fullmatch('(\\d+)(?:st|nd|rd|th)', s)
    return int(m.group(1)) if m else None

def _六排(句們):
    if len(句們) < 3:
        return None
    位 = {}
    最近 = None
    for s in 句們[:-1]:
        m = re.match('^(?P<p>[A-Z][a-z]+) is (?:the )?(?P<o>[a-z]+|\\d+(?:st|nd|rd|th))(?: person| one| kid)? in (?:the )?line\\.?$', s)
        if m and _序值(m.group('o')):
            位[m.group('p')] = _序值(m.group('o'))
            最近 = m.group('p')
            continue
        m = re.match('^(?P<p>[A-Z][a-z]+) (?:is|stands|stood|was) (?P<n>' + _數 + ') ' + _序格 + ' (?P<d>' + _序前後 + ') (?P<r>her|him|[A-Z][a-z]+)\\.?$', s)
        if m:
            r = 最近 if m.group('r') in ('her', 'him') else m.group('r')
            if r not in 位:
                return None
            n = int(_值(m.group('n')))
            位[m.group('p')] = 位[r] + (-n if m.group('d').lower() in _序前 else n)
            最近 = m.group('p')
            continue
        return None
    問 = 句們[-1]
    m = re.match('^What (?:place|position|spot)(?: in (?:the )?line)? is (?P<p>[A-Z][a-z]+)(?: in (?:the )?line)?\\?$', 問)
    if m and m.group('p') in 位 and (位[m.group('p')] >= 1):
        k = 位[m.group('p')]
        return ('通報', _序寫.get(k, f'{k}th'), f"順位：{'、'.join((f'{p} 第 {v}' for p, v in 位.items()))}")
    m = re.match('^How many (?:people|persons|kids|children|students) are (?:standing )?(?:in front of|ahead of) (?P<p>[A-Z][a-z]+)(?: in (?:the )?line)?\\?$', 問)
    if m and m.group('p') in 位 and (位[m.group('p')] >= 1):
        return ('數', Fraction(位[m.group('p')] - 1), f"{m.group('p')} 第 {位[m.group('p')]} → 前面 {位[m.group('p')] - 1} 人")
    return None
_幣 = {'penny': 1, 'pennies': 1, 'nickel': 5, 'nickels': 5, 'dime': 10, 'dimes': 10, 'quarter': 25, 'quarters': 25, 'half-dollar': 50, 'half-dollars': 50, 'half dollar': 50, 'half dollars': 50}
_幣式 = '(?:half[- ]dollars?|pennies|penny|nickels?|dimes?|quarters?)'
try:
    import 英文讀解_七六錢幣 as _幣76
    _幣, _幣式 = (dict(_幣76.面額), _幣76._幣)
except Exception:
    pass

def _金額(s):
    out = [(Fraction(('0' + m.group(1) if m.group(1).startswith('.') else m.group(1)).replace(',', '')) * 100, m.group(0)) for m in re.finditer('\\$(\\d[\\d,]*(?:\\.\\d+)?|\\.\\d+)', s)]
    out += [(_值(m.group(1)), m.group(0)) for m in re.finditer('\\b(' + _數 + ') cents?\\b', s, re.I)]
    return out

def _最少(分, 面們):
    分 = int(分)
    INF = 10 ** 9
    best = [0] + [INF] * 分
    for a in range(1, 分 + 1):
        for c in 面們:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a] = best[a - c] + 1
    return None if best[分] >= INF else best[分]

def _六錢(句們):
    全 = ' '.join(句們)
    問 = 句們[-1]
    if re.search('(?i)\\bhow (?:many )?coins\\b', 問) and re.search('(?i)\\b(?:minimi[sz](?:ed|ation|e)|fewest|least|minimum|smallest number)\\b', 全):
        錢 = _金額(全)
        if len(錢) == 2 and re.search('(?i)\\bchange\\b', 全) and re.search('(?i)\\bpays?\\b|\\bpaid\\b|\\bgives?\\b|\\bhands?\\b', 全) and (len(_數們(re.sub('\\$\\.\\d+', ' ', 全))) == 2 - sum((1 for _, w in 錢 if w.startswith('$.')))):
            分 = max((v for v, _ in 錢)) - min((v for v, _ in 錢))
        elif len({v for v, _ in 錢}) != 1 or len(_數們(全)) != 1:
            return None
        else:
            分 = 錢[0][0]
        if 分.denominator != 1 or 分 <= 0 or 分 > 10000:
            return None
        提 = {_幣[w.lower().replace('-', ' ').replace('half dollar', 'half-dollar')] if w.lower().replace('-', ' ') not in _幣 else _幣[w.lower().replace('-', ' ')] for w in re.findall(_幣式, 全, re.I)}
        面們 = sorted(提) if 提 else [1, 5, 10, 25]
        k = _最少(分, 面們)
        if k is None:
            return None
        return ('數', Fraction(k), f"coins＝錢幣上位詞（面額 {'／'.join(map(str, 面們))} 分）；{分} 分最少 {k} 枚")
    m = re.match('(?i)^How many (?P<c>' + _幣式 + ') (?:equal|equals|make|make up|are (?:there )?in|are worth|is|are|do you need (?:to make|for)|would (?:it take|you need) (?:to make)?)\\s*(?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?|' + _數 + ' cents?)\\??$', 問)
    if m:
        面 = _幣[m.group('c').lower().replace('-', ' ') if m.group('c').lower().replace('-', ' ') in _幣 else m.group('c').lower()]
        for s in 句們[:-1]:
            sm = re.match('(?i)^(?:A|An|One|Each) (?P<c>' + _幣式 + ') (?:equals|is worth|is|is equal to) (?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?|' + _數 + ' cents?)\\.?$', s)
            if not sm or _金額(sm.group('a'))[0][0] != 面:
                return None
        a = _金額(m.group('a'))[0][0]
        v = a / 面
        if v.denominator != 1:
            return None
        return ('數', v, f"{m.group('c')}＝{面} 分；{a} 分 ÷ {面}＝{v}")
    持 = list(re.finditer('\\b(?P<n>' + _數 + '|a|an) (?P<c>' + _幣式 + ')\\b', ' '.join(句們[:-1]), re.I))
    if not 持 or len(句們) != 2:
        return None
    身 = 句們[0]
    if not re.match('^(?:[A-Z][a-z]+|I|He|She|They|We|You) (?:has|have|had|found|finds|got|gets|saved)\\b', 身):
        return None
    if len(_數們(身)) != sum((1 for x in 持 if x.group('n').lower() not in ('a', 'an'))):
        return None
    if os.environ.get('量概念_錢幣', '1') != '0' and _數們(問):
        return None
    合 = sum(((1 if x.group('n').lower() in ('a', 'an') else _值(x.group('n'))) * _幣[x.group('c').lower().replace('-', ' ') if x.group('c').lower().replace('-', ' ') in _幣 else x.group('c').lower()] for x in 持))
    if re.search('(?i)\\benough\\b', 問):
        價 = _金額(問)
        if len(價) != 1:
            return None
        ok = 合 >= 價[0][0]
        return ('通報', 'yes' if ok else 'no', f"錢幣合計 {合} 分 {('≥' if ok else '<')} 價錢 {價[0][0]} 分")
    if re.search('(?i)^how many cents\\b|\\bin cents\\?$', 問):
        return ('數', 合, f'錢幣合計 {合} 分')
    if re.search('(?i)\\bhow many dollars\\b|\\bin dollars\\?$', 問):
        return ('數', 合 / 100, f'錢幣合計 {合} 分＝{合 / 100} 元')
    return None

def _七逆(句們):
    問 = 句們[-1]
    if not re.search('(?i)\\bwhat (?:number|was the number) (?:did|do|does) (?:I|you|he|she|they|we|[A-Z][a-z]+) (?:put in|put into|start with|begin with|think of|pick|choose|enter)|\\bwhat (?:was|is) the (?:original|starting|first) number', 問):
        return None
    身 = ' '.join(句們[:-1])
    式 = re.compile('\\b(?P<op>added|adds|add|subtracted|subtracts|subtract|took away|takes away|multiplied (?:it |that |the number )?by|multiplies (?:it |that |the number )?by|divided (?:it |that |the number )?by|divides (?:it |that |the number )?by|doubled|doubles|tripled|triples|halved|halves)(?: (?P<n>' + _數 + '))?', re.I)
    步 = []
    for m in 式.finditer(身):
        op = m.group('op').lower().split()[0]
        if op in ('doubled', 'doubles'):
            步.append(('×', Fraction(2)))
        elif op in ('tripled', 'triples'):
            步.append(('×', Fraction(3)))
        elif op in ('halved', 'halves'):
            步.append(('÷', Fraction(2)))
        elif m.group('n') is None:
            return None
        else:
            n = _值(m.group('n'))
            步.append(({'add': '+', 'added': '+', 'adds': '+', 'subtracted': '-', 'subtracts': '-', 'subtract': '-', 'took': '-', 'takes': '-', 'multiplied': '×', 'multiplies': '×', 'divided': '÷', 'divides': '÷'}[op], n))
    出 = list(re.finditer('(?i)\\b(?:the number |the result |a |number )?(?P<n>' + _數 + ') (?:came|comes|come) out|\\b(?:the )?(?:result|output|answer) (?:is|was) (?P<n2>' + _數 + ')|\\b(?:got|gets|ended up with|ends up with) (?P<n3>' + _數 + ')\\b', 身))
    if not 步 or len(出) != 1:
        return None
    o = 出[0]
    y = _值(o.group('n') or o.group('n2') or o.group('n3'))
    if len(_數們(身)) != len([1 for m in 式.finditer(身) if m.group('n')]) + 1:
        return None
    x = y
    for op, n in reversed(步):
        x = {'+': x - n, '-': x + n, '×': x / n, '÷': x * n}[op]
    說 = '倒推：' + str(y) + ''.join((f" { {'+': '−', '-': '＋', '×': '÷', '÷': '×'}[op]} {n}" for op, n in reversed(步))) + f'＝{x}'
    return (x, '七 逆運算鏈', 說)

def _八期限(句們):
    問 = 句們[-1]
    m = re.search('(?i)^how many (?P<u>days|weeks|hours|minutes|months) (?:did|has|have|had) (?:[A-Za-z]+ ){1,2}(?:spend|spent|used?|taken|take|passed)\\b|^how many (?P<u2>days|weeks|hours|minutes|months) (?:have|had) passed', 問)
    if not m:
        return None
    u = (m.group('u') or m.group('u2')).lower()
    身 = ' '.join(句們[:-1])
    if len(_數們(身)) != 2:
        return None
    限 = re.search('(?i)\\b(?:in|within) (?P<n>' + _數 + ') ' + u + '\\b|\\bhas (?P<n2>' + _數 + ') ' + u + ' to\\b', 身)
    剩 = re.search('(?i)\\b(?P<n>' + _數 + ') ' + u + ' (?:are |is )?left\\b|\\bthere (?:are|is) (?P<n2>' + _數 + ') ' + u + ' left\\b', 身)
    if not 限 or not 剩:
        return None
    a, b = (_值(限.group('n') or 限.group('n2')), _值(剩.group('n') or 剩.group('n2')))
    if b > a:
        return None
    return (a - b, '八 期限剩餘', f'期限 {a} {u}，還剩 {b}（left＝沒用掉的期限，不是流出）→ 用掉 {a - b}')

def _十視角(句們):
    問 = 句們[-1]
    if not re.search('(?i)\\bhow much (?:money )?(?:was|is|will be|does .+? have|did .+? have) (?:left|remaining)\\b|\\bhow much money (?:was|is) left\\b', 問):
        return None
    身 = 句們[:-1]
    主角 = '主角'
    事們 = []
    for s in 身:
        m = re.search('(?i)\\b(?:her|his|their) (?P<g>mom|mother|dad|father|grandma|grandmother|grandpa|grandfather|aunt|uncle|brother|sister|parents?) (?P<v>gave|gives|handed|hands|sent|sends) (?:her|him|them) (?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?)', s)
        if m:
            if len(_金額(s)) != 1:
                return None
            事們.append((_原語(m.group('v').lower(), m.group('g').lower(), 主角), _金額(m.group('a'))[0][0]))
            continue
        m = re.search('(?i)\\b(?:she|he|they|[A-Z][a-z]+) (?P<v>bought|buys|spent|spends|paid|pays)\\b[^$]*?(?:worth |for |on |)(?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?)', s)
        if m:
            if len(_金額(s)) != 1:
                return None
            事們.append((_原語(m.group('v').lower(), 主角), _金額(m.group('a'))[0][0]))
            continue
        if _數們(s):
            return None
    給們 = [(e, a) for e, a in 事們 if e[0] == '移轉']
    if len(給們) != 1 or len(事們) < 2:
        return None
    錨 = _金額(問)
    if any((v != 給們[0][1] for v, _ in 錨)):
        return None
    帳 = Fraction(0)
    for e, a in 事們:
        號 = _得失(e, 主角)
        if 號 is None:
            return None
        帳 += 號 * a
    v = 帳 / 100
    if v < 0:
        return None
    return (v, '十 gave 的視角', '；'.join((_寫原語(e, '$', a / 100) for e, a in 事們)) + f'（帳主＝主角，得失由移動兩端推）→ 剩 ${v}')

def _十一折扣(句們):
    問 = 句們[-1]
    if not re.search('(?i)\\bhow much (?:did|does|will|do) .+? (?:actually )?(?:spend|pay)\\b', 問):
        return None
    全 = ' '.join(句們)
    if '%' in 全 or 'percent' in 全.lower():
        return None
    d = re.search('(?i)\\bdiscount of (?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?)|(?P<a2>\\$\\d[\\d,]*(?:\\.\\d+)?) (?:discount|off)\\b', 全)
    p = re.search('(?i)\\b(?:originally|regularly|normally|usually) (?:cost|costs|priced at|sold for|sells for) (?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?)|\\b(?:original|regular|full) price (?:is|was|of) (?P<a2>\\$\\d[\\d,]*(?:\\.\\d+)?)', 全)
    if not d or not p or len(_金額(全)) != 2:
        return None
    D, P = (_金額(d.group('a') or d.group('a2'))[0][0], _金額(p.group('a') or p.group('a2'))[0][0])
    if D > P:
        return None
    return ((P - D) / 100, '十一 折扣', f'原價 ${P / 100} − 折扣 ${D / 100}＝實付 ${(P - D) / 100}')

def _十二需求(句們):
    問 = 句們[-1]
    m = re.search('(?i)\\bhow (?:much|many) more (?:(?P<x>[a-z]+) )?(?:does|do|did|will|would) .+? need\\b', 問)
    if not m:
        return None
    全 = ' '.join(句們)
    if len(_數們(全)) != 2:
        return None
    要 = re.search('(?i)\\b(?:wants?|wanted|needs?|needed|plans?|planned|is going) to use (?P<n>' + _數 + ') (?P<u>[a-z]+)|\\bneeds? (?P<n2>' + _數 + ') (?P<u2>[a-z]+)', 全)
    有 = re.search('(?i)\\b(?:still )?(?:has|have|had) (?P<n>' + _數 + ') (?P<u>[a-z]+)(?: of [a-z]+)? (?:left|remaining|already)|\\balready (?:has|have|had) (?P<n2>' + _數 + ') (?P<u2>[a-z]+)', 全)
    if not 要 or not 有:
        return None
    a, u1 = (_值(要.group('n') or 要.group('n2')), _單(要.group('u') or 要.group('u2')))
    b, u2 = (_值(有.group('n') or 有.group('n2')), _單(有.group('u') or 有.group('u2')))
    if u1 != u2 or b > a:
        return None
    return (a - b, '十二 需求差', f'要用 {a} {u1}，已有 {b} → 還要 {a - b}')

def _十三反推(句們):
    問 = 句們[-1]
    全 = ' '.join(句們)
    if not re.search('(?i)\\bhow many (?:people|members|students|players|workers|kids|children|persons) (?:are|were|will be) (?:working together|together|in all|altogether|in total|there in all)|\\bhow many .+? (?:in all|altogether|in total|together)\\?$', 問):
        return None
    m = re.search('(?i)\\b(?:is composed of|consists of|is made up of|has|had|have) (?P<n>' + _數 + ') (?P<x>people|members|students|players|workers|kids|children|persons)\\b.*?\\b(?:they|it|which) (?:has|have|had) (?P<k>' + _數 + ') (?P<d>more|fewer|less) (?:people|members|students|players|workers|kids|children|persons) than (?:the other|another) (?:group|team|class|club)\\b', 全)
    if not m or len(_數們(全)) != 2:
        return None
    n, k = (_值(m.group('n')), _值(m.group('k')))
    另 = n - k if m.group('d').lower() == 'more' else n + k
    if 另 < 0:
        return None
    return (n + 另, '十三 比較反推加合計', f"這組 {n}（composed of＝has），比另一組 {m.group('d')} {k} → 另一組 {另}；合計 {n + 另}")

def _十四N個(句們):
    問 = 句們[-1]
    if not re.search('(?i)\\b(?:all of them|altogether|in all|in total|total)\\b', 問) or not re.match('(?i)^how (?:much|many)\\b', 問):
        return None
    n句 = [(i, re.search('(?i)\\b(?P<n>' + _數 + ') of them\\b', s)) for i, s in enumerate(句們[:-1])]
    n句 = [(i, m) for i, m in n句 if m]
    e句 = [(i, re.search('(?i)^each of them (?:[a-z]+ed|spent|paid|bought|got|ran|made|ate|sold|read|wrote|drew|took|gave|brought|won|caught|swam|rode|drove|grew|found) (?:(?:a total of|about|exactly) )?(?P<a>\\$\\d[\\d,]*(?:\\.\\d+)?|' + _數 + ')\\b', s)) for i, s in enumerate(句們[:-1])]
    e句 = [(i, m) for i, m in e句 if m]
    if len(n句) != 1 or len(e句) != 1 or e句[0][0] <= n句[0][0]:
        return None
    for i, s in enumerate(句們[:-1]):
        if i in (n句[0][0], e句[0][0]):
            if len(_數們(s)) != 1:
                return None
            continue
        if _數們(s) and (not re.match('(?i)^(?:' + _數 + ') (?:days?|weeks?|months?|years?|hours?) (?:has|have|had) passed\\.?$', s)):
            return None
    n = _值(n句[0][1].group('n'))
    a = e句[0][1].group('a')
    av = _金額(a)[0][0] / 100 if a.startswith('$') else _值(a)
    return (n * av, '十四 N of them 計數', f'{n} of them × each {av}＝{n * av}（背景時段句不參與）')

def _計畫式():
    alt = []
    for d in _概念表():
        if d['概念'] != '模態' or d['槽位對應'].get('模態') != '計畫':
            continue
        w = d['詞'][:-3] if d['詞'].endswith(' to') else d['詞']
        if w.startswith('was '):
            alt.append('(?:was|were|is|are) ' + re.escape(w[4:]))
        else:
            v = _原形(w)
            alt.append('(?:' + '|'.join(map(re.escape, {v, v + 's', v + 'ed', v + 'd' if v.endswith('e') else v + 'ed', v + 'ning' if v.endswith('n') else v + 'ing', w})) + ')')
    return '(?:' + '|'.join(sorted(alt, key=len, reverse=True)) + ')'
_計畫動 = _計畫式()
_計畫子 = re.compile("(?i)\\b(?P<neg>did not |didn't |does not |doesn't )?" + _計畫動 + ' to (?P<v>[a-z]+) (?P<n>' + _數 + ') (?:more |extra |additional )?(?P<x>[a-z]+)')

def 計畫分離(q):
    句們 = 切句(q)
    for s in 句們[:-1]:
        m = re.search('(?i)\\b(?:might|may|could) (?:have )?(?P<v>[a-z]+) (?:' + _數 + ' )?(?:more |extra |additional )?(?P<x>[a-z]+)', s)
        if m and _子('模態窄'):
            m2 = re.search('(?i)\\b(?:could|can) (?:only )?(?P<v>[a-z]+)\\b', s)
            if re.match('(?i)^could (?:only )?(?:hold|carry|fit|contain|seat|store|load|accommodate)\\b', m2.group(0) if m2 else '') or (m2 and re.search('(?i)\\b(?:at a time|at once|in one (?:load|trip|go))\\b', s) and (not re.search('(?i)\\b(?:might|may)\\b', s))):
                m = None
            elif m2 and re.search('(?i)\\bwould\\b', 句們[-1]) and re.search('(?i)\\b' + re.escape(m2.group('v')[:4]) + '[a-z]*\\b', 句們[-1]) and (not re.search('(?i)\\b(?:might|may)\\b', s)):
                m = None
        if m and (re.search(_數, s) or m.group('x')) and re.search('(?i)\\b' + re.escape(_單(m.group('x'))), 句們[-1]):
            return (q, ['模態：可能'], f'「{s}」是可能（might／may／could），不是已發生 → 不進帳；這個量影響所求 → 拒')
        m = re.search('(?i)\\b(?:an unknown|an unspecified|some unknown|an unclear) (?:number|amount|quantity) of (?:more |extra |additional )?(?P<x>[a-z]+)', s)
        if m and re.search('(?i)\\b' + re.escape(_單(m.group('x'))[:5]), 句們[-1]):
            return (q, ['模態：未知量'], f'「{s}」事件量未知 → 不進帳；這個量影響所求 → 拒')
    if len(句們) < 2 or not any((_計畫子.search(s) or re.search("(?i)\\bbut (?:she |he |they |it )?(?:did not|didn't|never) [a-z]+ any\\b", s) for s in 句們[:-1])):
        return (q, [], None)
    新, 用 = ([], [])
    計畫們 = []
    身全 = ' '.join(句們[:-1])
    未知 = re.search("(?i)\\b(?:it is|it's|it was) (?:unknown|not known|unclear|not clear) how many\\b|\\b(?:no one|nobody) knows how many\\b|\\b(?:we|i|you|they) (?:do not|don't|did not|didn't) know how many\\b|\\bhow many [^.]*\\b(?:is|was|remains) (?:unknown|unclear|not known)\\b", 身全)
    for i, s in enumerate(句們[:-1]):
        m = _計畫子.search(s)
        if not m:
            新.append(s)
            continue
        X = _單(m.group('x'))
        if 未知:
            return (q, ['計畫量實際未知'], f"計畫({m.group('v')} {m.group('n')} {m.group('x')})不入帳，實際做了多少題目說未知 → 拒")
        零 = re.match('(?i)^(?P<s>.+?) ' + _計畫動 + ' to (?P<v>[a-z]+) ' + _數 + " (?:more |extra |additional )?[a-z]+,? but (?:(?:she|he|they|it|[A-Z][a-z]+) )?(?:did not|didn't|never) (?P<v2>[a-z]+) any(?: more)?(?: (?P<x2>[a-z]+))?\\.?$", s)
        if 零 and _原形(零.group('v2')) == _原形(零.group('v')) and (not 零.group('x2') or _單(零.group('x2')) == X) and (not m.group('neg')):
            用.append(f"計畫({m.group('v')} {m.group('n')} {m.group('x')}) 不入帳；同句 but did not {零.group('v2')} any more＝實際 0（明確為零）")
            continue
        X = _單(m.group('x'))
        實 = re.match('(?i)^(?P<s>.+?) ' + ("(?:did not |didn't |does not |doesn't )?" + _計畫動) + ' to [a-z]+ ' + _數 + ' (?:more |extra |additional )?[a-z]+,? (?:and (?:later |then |instead )?|but (?:then |instead |later )?(?:(?:she|he|they|it|[A-Z][a-z]+) )?|,? ?(?:then|instead) )(?:actually |only |just )?(?P<v2>[a-z]+) (?:exactly |only |just )?(?P<n2>' + _數 + ') (?P<more>more |extra |additional )?(?P<x2>[a-z]+)(?: anyway| instead| in the end)?\\.?$', s)
        if 實 and _單(實.group('x2')) == X:
            新.append(f"{實.group('s')} {實.group('v2')} {實.group('n2')} {實.group('more') or ''}{實.group('x2')}.".replace('  ', ' '))
            用.append(f"計畫({m.group('v')} {m.group('n')} {m.group('x')}) 不入帳、實際 {實.group('v2')} {實.group('n2')} 入帳")
            continue
        if re.match('(?i)^(?:she|he|they|it|[A-Z][a-z]+(?: [A-Z][a-z]+)?) ' + _計畫動 + ' to [a-z]+ ' + _數 + ' (?:more |extra |additional )?[a-z]+(?: for [a-z ]+)?\\.?$', s) and (not m.group('neg')):
            計畫們.append((i, X, m))
            新.append(s)
            continue
        return (q, [], None)
    if 計畫們:
        身 = ' '.join(句們[:-1])
        if re.search("(?i)\\b(?:it is|it's|it was) (?:unknown|not known|unclear|not clear) how many\\b|\\b(?:no one|nobody) knows how many\\b|\\b(?:we|i|you|they) (?:do not|don't|did not|didn't) know how many\\b|\\bhow many [^.]*\\b(?:is|was|remains) (?:unknown|unclear|not known)\\b", 身):
            return (q, ['計畫量實際未知'], '計畫(' + '、'.join((f"{m.group('v')} {m.group('n')} {m.group('x')}" for _, _, m in 計畫們)) + ')不入帳，實際做了多少題目說未知 → 拒')
        有實 = []
        for i, X, m in 計畫們:
            for j, s in enumerate(句們[:-1]):
                if j != i and re.search('(?i)\\b(?:actually|really|only|in the end|finally|later)\\b[^.]*\\b' + _數 + ' (?:more |extra )?' + re.escape(m.group('x')[:-1]), s):
                    有實.append(i)
        if not 有實:
            return (q, [], None)
        新 = [s for k, s in enumerate(句們[:-1]) if k not in 有實]
        用.append('計畫句刪（另有實際量）')
    out = []
    for s in 新:
        s2 = re.sub("(?i),? but (?:she |he |they |it )?(?:did not|didn't|never) [a-z]+ any(?: more)?(?: [a-z]+)?\\.?$", '.', s)
        if s2 != s and re.search(_數, s2):
            用.append('否定子句（did not V any）不入帳')
        out.append(s2)
    if not 用:
        return (q, [], None)
    return (' '.join(out + [句們[-1]]), 用, None)

def 計畫守(q, r, 讀):
    try:
        q2, 用, 拒 = 計畫分離(q)
    except Exception:
        return None
    if 拒:
        return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': '【缺量：模態】' + 拒, '過程': list(r.get('過程', [])) + [f'沒答：{拒}（讀英文六三 計畫不入帳）']}
    if not 用 or q2 == q:
        return None
    句們 = 切句(q)
    問 = 句們[-1]
    主 = re.match('^([A-Z][a-z]+)\\b', 句們[0])
    問人 = re.search('\\b(?:does|do|did|will|would|is|was) ([A-Z][a-z]+)\\b', 問)
    if 問人 and (not 主 or 問人.group(1) != 主.group(1)):
        return None
    if re.search('(?i)\\b(?:left|now|remaining)\\b\\s+\\S', 問.rstrip('?').strip() + ' ?') and (not re.search('(?i)\\b(?:left|now|remaining)\\??$', 問.strip())):
        return None
    r2 = 讀(q2)
    if _乾淨(r2):
        return dict(r2, 過程=list(r2['過程']) + [f"（讀英文六三 計畫不入帳：{'、'.join(用)}｜{q2[-200:]}）"])
    if r.get('status') == 'ok':
        return {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '拒因': '計畫量和實際量同題，只帶實際量重讀讀不出', '過程': list(r.get('過程', [])) + [f"沒答：原答 {r.get('value')} 可能把計畫量入帳；只帶實際量重讀讀不出（讀英文六三 計畫不入帳｜{q2[-160:]}）"]}
    return None

def 改寫(q):
    用們 = []
    原 = re.sub('\\s+', ' ', q).strip()
    句們 = 切句(q)
    if len(句們) < 2:
        return (q, [])
    std = 標準化(q) if _子('句號') else 原
    if std != 原:
        用們.append('一 句號標準化')
    句們 = 切句(std)
    身, 問 = (句們[:-1], 句們[-1])
    if _子('名詞') and _子('增減'):
        x = _二三(身, 問, 用們)
        if x:
            return (' '.join(x), 用們)
    if _子('動作'):
        x = _四(身, 問, 用們)
        if x:
            return (' '.join(x + [問]), 用們)
    import 英文讀解_六四 as 六四
    x = 六四.改寫(句們)
    if x:
        return (' '.join(x[0]), 用們 + [x[1]])
    return (std, 用們) if 用們 else (q, [])

def _乾淨(r):
    return r.get('status') == 'ok' and (not r.get('推測')) and (r.get('value') is not None) and (Fraction(str(r['value'])) >= 0) and (not any(('主答欄晉升' in str(x) or ('【未用' in str(x) and '【未用：份數】' not in str(x)) or '【推測】' in str(x) or ('【丟失】' in str(x)) for x in r.get('過程', ()))))
_算們 = (('逆鏈', _七逆), ('期限', _八期限), ('視角', _十視角), ('折扣', _十一折扣), ('需求', _十二需求), ('反推', _十三反推), ('N個', _十四N個))

def 算(q):
    句們 = 切句(q)
    if not 句們 or not 句們[-1].endswith('?'):
        return None
    import 英文讀解_六四 as 六四
    x = 六四.算(句們)
    if x and x[0] == '拒':
        return None
    if x:
        return x
    for 名, f in _算們:
        if _子(名):
            x = f(句們)
            if x:
                return ('數', x[0], x[1], x[2])
    if _子('錢幣'):
        x = _六錢(句們)
        if x:
            return (x[0], x[1], '六 錢幣上位詞', x[2])
    if _子('排序'):
        x = _六排(句們)
        if x:
            return (x[0], x[1], '六 排序順位', x[2])
    if _子('時間'):
        x = _五(句們)
        if x:
            return ('通報', x[0], '五 時間概念', x[1])
    return None

def 觸發(q):
    try:
        return bool(改寫(q)[1]) or 算(q) is not None
    except Exception:
        return False

def _商鏈角色(q):
    from 句子成分 import 切句 as 分句
    parts = 分句(q)
    if len(parts) != 2:
        return None
    premise, request = (part.strip() for part in parts)
    target = re.fullmatch('(?:what (?:is|was) the (?P<direct>number|dividend|divisor|quotient)|(?:find|determine|solve for) the (?P<simple>number|dividend|divisor|quotient)|(?:figure out|work out|determine|find out) what the (?P<embedded>number|dividend|divisor|quotient) (?:is|was))[.?]?', request, re.I)
    if not target:
        return None
    stem = re.fullmatch(f'(?P<subject>.+),\\s*(?:then )?(?:you|we) (?:get|obtain|end up with) (?P<value>{_數})\\.', premise, re.I)
    if not stem:
        return None
    operations = re.split('\\s+(?:and then|and|then)\\s+', stem['subject'].strip(), maxsplit=1, flags=re.I)
    if len(operations) != 2:
        return None
    term = f'(?:{_數}|a (?:certain )?number)'
    divide = re.fullmatch(f'(?:when|if) (?:you|we) divide (?P<dividend>{term}) by (?P<divisor>{term})', operations[0], re.I)
    if not divide:
        return None
    unknown = [role for role in ('dividend', 'divisor') if re.fullmatch('a (?:certain )?number', divide[role], re.I)]
    if len(unknown) != 1:
        return None
    asked = next((word.lower() for word in target.groups() if word))
    if asked not in ('number', 'quotient', unknown[0]):
        return None
    ref = '(?:the (?:quotient(?: of it)?|result of (?:the|this) division))'
    change = re.fullmatch(f'(?:add (?P<add>{_數}) to {ref}|subtract (?P<sub>{_數}) from {ref}|multiply {ref} by (?P<mul>{_數})|divide {ref} by (?P<div>{_數}))', operations[1], re.I)
    if not change:
        return None
    op, operand_text = next(((name, text) for name, text in change.groupdict().items() if text is not None))
    numbers = (divide['dividend'], divide['divisor'], operand_text, stem['value'])
    if any((',' in text and (not re.fullmatch('\\d{1,3}(?:,\\d{3})+(?:\\.\\d+)?', text)) for text in numbers)):
        return None
    p_start = q.find(premise)
    q_start = q.find(request, p_start + len(premise))
    if p_start < 0 or q_start < 0:
        return None
    source = ((p_start, p_start + len(premise), premise), (q_start, q_start + len(request), request))
    return (divide, unknown[0], asked, op, _值(operand_text), _值(stem['value']), source)

def _商鏈逆推(q):
    roles = _商鏈角色(q)
    if roles is None:
        return None
    from 分層.底層 import 世界
    terms, unknown, asked, op, operand, outcome, source = roles
    world = 世界()
    x = world.未知數(unknown)
    dividend, divisor = [x if role == unknown else _值(terms[role]) for role in ('dividend', 'divisor')]
    try:
        quotient = world.除(dividend, divisor)
        if op == 'add':
            output = world.和([quotient, operand])
        elif op == 'sub':
            output = world.差(quotient, operand)
        elif op == 'mul':
            output = world.乘(quotient, operand)
        else:
            output = world.除(quotient, operand)
        world.設(output, outcome)
        progress = world.解詳(quotient)
        answer = world.解詳(quotient if asked == 'quotient' else x)
        if progress['狀態'] != '唯一' or answer['狀態'] != '唯一' or answer['待決乘積']:
            return None
    except ValueError:
        return None
    value = Fraction(answer['值'])
    amount = progress['值']
    label = '商' if asked == 'quotient' else {'dividend': '被除數', 'divisor': '除數'}[unknown]
    symbol = {'add': '+', 'sub': '−', 'mul': '×', 'div': '÷'}[op]
    return {'status': 'ok', '路由': '英文讀解', 'value': value, '推測': False, '過程': [f'短句 [{source[0][0]}:{source[0][1]}]：{source[0][2]}', f'所求原句 [{source[1][0]}:{source[1][1]}]：{source[1][2]}', f"［商與運算角色］{terms['dividend']} ÷ {terms['divisor']}＝商；商 {symbol} {operand}＝{outcome}", f'［底層反推］商＝{amount}；{label}＝{value}', f'答：{value}']}

def 解(q, 讀, r0=None):
    original = _原解(q, 讀, r0)
    if original is not None:
        return original
    if _子('商鏈角色') and re.search('\\bquotient\\b|\\bresult of (?:the|this) division\\b', q, re.I):
        return _商鏈逆推(q)
    return None

def _原解(q, 讀, r0=None):
    try:
        x = 算(q)
    except Exception:
        x = None
    if x and x[0] == '數':
        v = Fraction(x[1])
        if v < 0:
            return None
        return _收(v, x[2], x[3])
    if x and x[0] == '通報':
        r = dict(r0 or {'status': 'refuse', '路由': '英文讀解', 'value': None, '推測': False, '過程': []})
        r['通報答'] = x[1]
        r['拒因'] = f"答案是{('時刻' if '時間' in x[2] else '文字')}「{x[1]}」，判分器只比數值，不進主答欄（讀英文六三 {x[2]}）"
        r['過程'] = list(r.get('過程', [])) + [f'短句：【通報答】{x[1]}（讀英文六三 {x[2]}：{x[3]}）']
        return r
    try:
        q2, 用 = 改寫(q)
    except Exception:
        return None
    if not 用 or q2 == q:
        return None
    r = 讀(q2)
    if not _乾淨(r) and _子('動作'):
        句們 = 切句(q2)
        y = _動作A(句們[:-1], 句們[-1])
        if y:
            r = 讀(' '.join(y[0] + [y[1]]))
            用 = 用 + ['四 動作A（動詞→makes）']
    if _乾淨(r):
        return dict(r, 過程=list(r['過程']) + [f"（讀英文六三 零件：{'、'.join(用)}｜{q2[-200:]}）"])
    return None
if __name__ == '__main__':
    for q in sys.argv[1:]:
        print(切句(q))
        print(改寫(q))
        print(算(q))
