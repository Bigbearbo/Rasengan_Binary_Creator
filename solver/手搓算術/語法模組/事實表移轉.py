# -*- coding: utf-8 -*-
import os
import re
from 句子成分 import 切句
_NAME = '[A-Z][a-z]+'
_COUNT = '[0-9]+'
_ITEM = '[a-z]+'
_QTY = '(?: (?P<qty>dozens?|score|pairs?|gross|packs?|box(?:es)?|bags?|cases?|cartons?|bundles?))?'
_OPENING = re.compile(f'(?P<owner>{_NAME}) (?:had|started with) (?P<count>{_COUNT}){_QTY}(?: of)? (?P<item>{_ITEM})\\.')
_GIVE = re.compile(f'(?P<owner>{_NAME}) (?:gave|handed) (?P<count>{_COUNT}){_QTY}(?: (?P<subset>of (?:these|those)))?(?: (?P<item>{_ITEM}))? to (?P<recipient>{_NAME})\\.')
_ASK = re.compile(f'How many (?P<item>{_ITEM}) does (?P<owner>{_NAME}) have left\\?')
_OPENING2 = re.compile(f'(?P<owner>{_NAME}) (?:had|started with) {_COUNT} (?P<item1>{_ITEM}) and {_COUNT} (?P<item2>{_ITEM})\\.')

def _值(m, 量名, 量行):
    from 常識 import 常識預設 as D
    詞, 件, _ = D.裸數單位(m['count'], m['qty'] or '')
    if 詞 is None:
        return f"{量名}={m['count']}"
    if 件 is None:
        return None
    詞 = 詞.rstrip('s') if 詞.endswith(('dozens', 'pairs')) else 詞
    已 = [l.split()[1] for l in 量行 if l.endswith(f'每 {詞} 幾件（常識預設 量詞）')]
    if 已:
        return f"{m['count']} * {已[0]}"
    k = f'k{len(量行) + 1}'
    量行.append(f'量 {k} = {件} ; 每 {詞} 幾件（常識預設 量詞）')
    return f"{m['count']} * {k}"

def 讀表(question):
    sentences = [re.sub('\\s+', ' ', clause).strip() for clause in 切句(question, 模式='句號')]
    if len(sentences) != 4:
        return None
    opening = _OPENING.fullmatch(sentences[0])
    first = _GIVE.fullmatch(sentences[1])
    second = _GIVE.fullmatch(sentences[2])
    ask = _ASK.fullmatch(sentences[3])
    兩物 = _OPENING2.fullmatch(sentences[0])
    if 兩物 and first and second and ask and (second['item'] is None) and (not second['subset']):
        return {'歧義': [兩物['item1'], 兩物['item2']], '表': None, '出處': None}
    if not all((opening, first, second, ask)):
        return None
    if first['subset'] or not first['item'] or (not (second['subset'] or second['item'] is None)):
        return None
    owner, item = (opening['owner'], opening['item'])
    if any((m['owner'] != owner for m in (first, second, ask))) or first['item'] != item or ask['item'] != item:
        return None
    if second['item'] not in (None, item):
        return None
    recipients = (first['recipient'], second['recipient'])
    if owner in recipients:
        return None
    量行 = []
    v們 = [_值(m, n, 量行) for m, n in ((opening, 'x1'), (first, 'x2'), (second, 'x3'))]
    if None in v們:
        return None
    people = {name: f'人{i}' for i, name in enumerate(dict.fromkeys((owner, *recipients)), 1)}
    lines = [*(f'名 {key} = {name} ; 人' for name, key in people.items()), __import__('事實旁路').名行('物1', item, '可數 不可分'), *量行, f't0 量(人1, 物1, {v們[0]})', f't1 移轉(人1 -> {people[recipients[0]]}, 物1, {v們[1]})', f't2 移轉(人1 -> {people[recipients[1]]}, 物1, {v們[2]})', '問 人1.物1 @ t2']
    return {'表': '\n'.join(lines), '出處': dict(zip(lines[-4:], sentences))}
來源名 = '移轉接頭'

def _判移(讀, q, 包例外=False):
    try:
        p = 讀(q)
    except Exception as ex:
        return {'結': '未轉', '表': None, '值': None, '拒因': f'讀表例外 {type(ex).__name__}', '出處': None}
    if not p:
        return {'結': '未轉', '表': None, '值': None, '拒因': None, '出處': None}
    if p.get('歧義'):
        return {'結': '歧義', '表': None, '值': None, '拒因': f"裸數指回的物不唯一：{'／'.join(p['歧義'])}", '出處': None}
    import 因果模擬 as CS
    try:
        r = CS.模擬(p['表'])[0]
    except Exception as ex:
        if not 包例外:
            raise
        return {'結': '已轉其他', '表': p['表'], '值': None, '拒因': str(ex), '出處': p['出處'], '判': '拒'}
    因 = str(r.get('拒因') or '')
    結 = '答' if r['判'] == '答' else '庫存矛盾' if r['判'] == '拒' and '是負的' in 因 and ('@' in 因) else '已轉其他'
    return {'結': 結, '表': p['表'], '值': r['值'], '拒因': r.get('拒因'), '出處': p['出處'], '判': r['判']}

def 判(q):
    return _判移(讀表, q)

def 吐(q):
    return __import__('事實表句型')._吐(判(q), q, 來源名)

def 開():
    return os.environ.get('事實表移轉_接主答', '1') in ('1', 'true', 'True')

def 守主答(q, r):
    if r.get('欄') not in ('主', '通報') or r.get('答') is None:
        return r
    j = 判(q)
    if j['結'] != '庫存矛盾' and 位置帳開():
        j2 = 判位置(q)
        if j2['結'] == '庫存矛盾':
            j = j2
    if j['結'] != '庫存矛盾':
        return r
    原 = r.get('答')
    r['欄'], r['答'] = ('拒', None)
    r['拒因'] = f"事實表移轉：庫存矛盾（{j['拒因']}）"
    步 = r.get('步驟')
    if isinstance(步, list):
        步.append(f"［事實表移轉］原答 {原} 改拒：{j['拒因']}")
    標 = r.get('標記')
    if isinstance(標, list):
        標.append('【庫存矛盾】')
    return r
位置來源名 = '位置帳'
_數字詞 = {w: i for i, w in enumerate('zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split())}
_分母詞 = {'half': 2, 'halves': 2, 'third': 3, 'thirds': 3, 'quarter': 4, 'quarters': 4, 'fourth': 4, 'fourths': 4, 'fifth': 5, 'fifths': 5, 'sixth': 6, 'sixths': 6, 'seventh': 7, 'sevenths': 7, 'eighth': 8, 'eighths': 8, 'ninth': 9, 'ninths': 9, 'tenth': 10, 'tenths': 10}
_N = '(?:\\d+|' + '|'.join(sorted(_數字詞, key=len, reverse=True)) + ')'
_FRAC = '(?:(?:a|an|one|two|three|four|five|six|seven|eight|nine|\\d+)[- ](?:' + '|'.join(_分母詞) + ')|half|a half|\\d+/\\d+|\\d+(?:\\.\\d+)?(?: ?%| percent))'
_物 = '[a-z]+(?: [a-z]+)?'
_處 = "(?:(?:the|a|an|her|his|their|its|[A-Z][a-z]+'s) )?[a-z]+(?: [a-z]+)?"
_觀 = '(?:sees|saw|watches|watched|notices|noticed|counts|counted|spots|spotted|observes|observed)'
_主 = '(?:[A-Z][a-z]+|She|He|They|I|We)'
_離開 = '(?:fl(?:y|ies|ew) (?:away|off|out)|leave|leaves|left|walk(?:s|ed)? (?:away|out|off)|go(?:es)? (?:home|away)|went (?:home|away)|r(?:u|a)ns? (?:away|off)|swim(?:s)? away|swam away|hop(?:s|ped)? (?:away|off)|get(?:s)? off|got off|crawl(?:s|ed)? away)'
_來到 = '(?:come|comes|came|arrive|arrives|arrived|join|joins|joined|land|lands|landed|fl(?:y|ies|ew) in)'
_拿走 = '(?:borrows|borrowed|takes away|took away|removes|removed|takes out|took out)'
_前置 = re.compile('^(?:(?:In|During) the (?:morning|afternoon|evening|night)|Then|Later|After that|After a while|Afterwards|Suddenly|Next|Soon)\\s*,?\\s*')
_期初_有 = re.compile(f'There (?:are|were|is) (?P<n>{_N}) (?P<item>{_物}) (?:in|on|at|inside) (?P<place>{_處})')
_期初_觀 = re.compile(f'(?P<obs>[A-Z][a-z]+) {_觀} (?P<n>{_N}) (?P<item>{_物}) (?:in|on|at|inside) (?P<place>{_處})')
_期初_主 = re.compile(f'(?P<owner>[A-Z][a-z]+) (?:has|had) (?P<n>{_N}) (?P<item>{_物})(?: (?:in|on|at) (?P<place>{_處}))?')
_期初_處 = re.compile(f'(?:The|A|An) (?P<place>[a-z]+(?: [a-z]+)?) (?:has|had) (?P<n>{_N}) (?P<item>{_物})')
_量詞 = f'(?P<amt>{_FRAC}|{_N})'
_他們 = '(?: of (?:them|those|these|the (?P<item2>{物})))?'.format(物=_物)
_離句 = re.compile(f'(?:{_主} {_觀} )?{_量詞}{_他們}(?: (?P<item>{_物}))?(?: then)? {_離開}(?: (?:from|out of|off) (?P<place>{_處}))?')
_來句 = re.compile(f'(?:{_主} {_觀} )?{_量詞}(?: more)?(?: (?P<item>{_物}))? {_來到}(?: (?:to|in|on|at|into) (?P<place>{_處}))?')
_留尾 = f'(?: (?:but|yet|and) (?:then )?(?P<stay>leaves|left|keeps|kept) (?:them|it|those|these) (?:in|at|on|inside) (?P<place2>{_處}))'
_帶尾 = '(?: and (?:then )?(?P<away>takes|took|carries|carried|brings|brought) (?:them|it) (?:home|away|out|with (?:him|her|them)))'
_拿句 = re.compile(f'(?P<actor>{_主}) (?P<verb>{_拿走}) {_量詞}{_他們}(?: (?P<item>{_物}))?(?: (?:from|out of|off) (?P<place>{_處}))?(?:{_留尾}|{_帶尾})?')
_問處 = re.compile(f'How many (?:(?P<item>{_物}) )?(?:are|were|is) (?:left|remaining|still there|still)(?: (?:in|on|at|inside) (?P<place>{_處}))?(?: now)?\\?')
_問剩 = re.compile(f'How many (?:(?P<item>{_物}) )?(?:remain|are left)(?: (?:in|on|at) (?P<place>{_處}))?\\?')
_問主 = re.compile(f'How many (?P<item>{_物}) does (?P<owner>[A-Z][a-z]+) have(?: left| now)?\\?')

def _單(w):
    w = (w or '').strip().lower()
    for 尾, 換 in (('ies', 'y'), ('ches', 'ch'), ('shes', 'sh'), ('sses', 'ss'), ('xes', 'x'), ('s', '')):
        if w.endswith(尾) and len(w) > len(尾) + 1:
            return w[:-len(尾)] + 換
    return w

def _處名(p):
    return re.sub('^(?:the|a|an|her|his|their|its) ', '', (p or '').strip())

def _數(s):
    s = s.strip().lower()
    return str(_數字詞[s]) if s in _數字詞 else s if s.isdigit() else None

def _分(s):
    s = s.strip().lower()
    if s in ('half', 'a half'):
        return '1/2'
    if re.fullmatch('\\d+/\\d+', s):
        return s
    m = re.fullmatch('(\\d+(?:\\.\\d+)?) ?(?:%|percent)', s)
    if m:
        return f'{m.group(1)}%'
    m = re.fullmatch('(a|an|one|two|three|four|five|six|seven|eight|nine|\\d+)[- ](\\w+)', s)
    if m and m.group(2) in _分母詞:
        分子 = 1 if m.group(1) in ('a', 'an') else int(_數(m.group(1)) or 0)
        return f'{分子}/{_分母詞[m.group(2)]}' if 分子 else None
    return None

def _比較網起值(句們, 物):
    try:
        import 因果模擬轉接 as TJ
        import 事實旁路 as FB
        import 英文樣板_A1四十七 as A47
    except Exception:
        return None
    q = ' '.join((s + '.' for s in 句們)) + f' How many {物} are there in total?'
    舊停, 舊旁, 舊註 = (TJ._停[0], list(FB.旁路), list(FB.改寫註))
    try:
        TJ._掛A47()
        TJ._停[0] = True
        FB.旁路.clear()
        A47.關係網通用(q)
        表們 = [d['表'] for d in FB.旁路 if d['來源'] == 'A1四十七:關係網通用']
    except Exception:
        表們 = []
    finally:
        TJ._停[0] = 舊停
        FB.旁路[:] = 舊旁
        FB.改寫註[:] = 舊註
    if len(set(表們)) != 1:
        return None
    行們 = 表們[0].splitlines()
    問 = [l for l in 行們 if l.startswith('問 ')]
    if len(問) != 1 or '@' in 問[0]:
        return None
    return ([l for l in 行們 if not l.startswith('問 ')], 問[0][2:].strip())

def 讀位置表(question):
    句們 = [re.sub('\\s+', ' ', c).strip().rstrip('.!').strip() for c in 切句(question, 模式='句號')]
    句們 = [s for s in 句們 if s]
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return None
    問句 = 句們[-1]
    mq = _問處.fullmatch(問句) or _問剩.fullmatch(問句)
    mo_q = _問主.fullmatch(問句)
    if not (mq or mo_q):
        return None
    事件們 = []
    k = len(句們) - 1
    while k > 0:
        s = _前置.sub('', 句們[k - 1])
        m = 種 = None
        for 種, pat in (('離', _離句), ('來', _來句), ('拿', _拿句)):
            m = pat.fullmatch(s) or (pat.fullmatch(s[:1].lower() + s[1:]) if 種 != '拿' else None)
            if m:
                break
        if not m:
            break
        事件們.insert(0, (種, m, 句們[k - 1]))
        k -= 1
    if not 事件們 or k == 0:
        return None
    期初句們 = 句們[:k]
    擁有, 前行, 物, 處 = (None, [], None, None)
    if len(期初句們) == 1:
        s = _前置.sub('', 期初句們[0])
        m = _期初_有.fullmatch(s) or _期初_觀.fullmatch(s) or _期初_處.fullmatch(s)
        mo = _期初_主.fullmatch(s) if not m else None
        if m:
            起值, 物, 處 = (_數(m['n']), _單(m['item']), _處名(m['place']))
        elif mo:
            起值, 物, 擁有 = (_數(mo['n']), _單(mo['item']), mo['owner'])
            處 = _處名(mo['place']) if mo['place'] else None
        else:
            return None
        if 起值 is None:
            return None
    else:
        if not mq or not mq['item'] or (not mq['place']):
            return None
        物, 處 = (_單(mq['item']), _處名(mq['place']))
        網 = _比較網起值(期初句們, mq['item'])
        if not 網:
            return None
        前行, 起值 = 網
    if mq:
        if mq['item'] and _單(mq['item']) != 物:
            return None
        if mq['place'] and (not 處 or _處名(mq['place']) != 處):
            return None
    elif 擁有 is None or mo_q['owner'] != 擁有 or _單(mo_q['item']) != 物:
        return None
    主 = '人1' if 擁有 else '處1'
    事行, 號, 末拍 = ([], 0, 0)
    for t, (種, m, 原) in enumerate(事件們, 1):
        it = m['item'] or (m['item2'] if 'item2' in m.re.groupindex else None)
        if it and _單(it) != 物:
            return None
        if m['place'] and (擁有 or not 處 or _處名(m['place']) != 處):
            return None
        if 種 == '拿' and (m['stay'] or m['away']) and (not 借用留原處開()):
            return None
        if 種 == '拿' and m['stay']:
            if 擁有 or not re.match('borrow', m['verb']) or (not 處) or (_處名(m['place2']) != 處):
                return None
            n = _數(m['amt']) if not _分(m['amt']) else None
            if n is None:
                return None
            事行.append(f'# t{t} {原}：借用＝移轉（屬於改變）{n} 個，物留在 處1 → 位置帳不動')
            continue
        if 擁有 and 種 != '離':
            return None
        分 = _分(m['amt'])
        if 分:
            if 種 == '來':
                return None
            值 = f'{分} * {主}.物1'
        else:
            n = _數(m['amt'])
            if n is None:
                return None
            號 += 1
            值 = f'y{號}={n}'
        末拍 = t
        if 擁有:
            事行.append(f't{t} 移轉({主} -> 外, 物1, {值})')
        else:
            事行.append(f"t{t} 移動({('外 -> 處1' if 種 == '來' else '處1 -> 外')}, 物1, {值})")
    lines = [*前行]
    lines.append(f'名 人1 = {擁有} ; 人' if 擁有 else f"名 處1 = {處 or '現場'} ; 位置")
    lines.append(__import__('事實旁路').名行('物1', 物, '可數 不可分'))
    lines.append(f"t0 量({主}, 物1, {(起值 if 前行 else 'y0=' + 起值)})")
    lines += 事行
    lines.append(f'問 {主}.物1 @ t{末拍}')
    return {'表': '\n'.join(lines), '出處': {'期初': 期初句們, '事件': [e[2] for e in 事件們], '問': 問句}}
_時單 = '(?P<u>hours?)'
_速 = '(?:MPH|mph|miles per hour|miles an hour|km/h|kilometers per hour|kilometers an hour)'
_跑 = '(?:run|walk|jog|bike|ride|swim|drive|hike|skate|cycle)'
_同路時 = re.compile(f'It takes (?P<p1>[A-Z][a-z]+) (?P<h1>{_N}) {_時單} to {_跑} (?P<r>(?:the|a) [a-z]+(?: [a-z]+)?)(?: (?:around|in|at|of|through) (?:the |a )?[a-z]+(?: [a-z]+)?)?,? and it takes (?P<p2>[A-Z][a-z]+) (?P<h2>{_N}) hours?')
_同路問 = re.compile(f'If (?P<p>[A-Z][a-z]+) {_跑}s? at (?:a speed of )?(?P<s>\\d+(?:\\.\\d+)?) {_速}, (?:what speed(?: \\(in {_速}\\))?|how fast(?: \\(in {_速}\\))?|at what speed(?: \\(in {_速}\\))?) does (?P<q>[A-Z][a-z]+) {_跑}(?: [a-z ]+)?\\?')

def 同路共長開():
    return os.environ.get('同路共長', '1') not in ('0', 'false', 'False')

def 讀同路表(question):
    if not 同路共長開():
        return None
    句們 = [re.sub('\\s+', ' ', c).strip().rstrip('.').strip() for c in 切句(question, 模式='句號')]
    句們 = [s for s in 句們 if s]
    if len(句們) != 2:
        return None
    m, mq = (_同路時.fullmatch(句們[0]), _同路問.fullmatch(句們[1]))
    if not m or not mq:
        return None
    人們 = [m['p1'], m['p2']]
    if 人們[0] == 人們[1] or {mq['p'], mq['q']} != set(人們):
        return None
    h = [_數(m['h1']), _數(m['h2'])]
    if None in h:
        return None
    給 = 人們.index(mq['p'])
    行 = [f"名 物1 = {_處名(m['r'])} ; 路線", f'名 人1 = {人們[0]} ; 人', f'名 人2 = {人們[1]} ; 人', '量 d1 = ? ; 路線長度（同一條路線，兩人移動的距離相同）', f'量 h1 = {h[0]} ; {人們[0]} 跑一趟的時間 hours', f'量 h2 = {h[1]} ; {人們[1]} 跑一趟的時間 hours', f"量 v{給 + 1} = {mq['s']} ; {人們[給]} 的速率（每小時）", f'量 v{2 - 給} = ? ; {人們[1 - 給]} 的速率（每小時）', 't0 比較(d1, h1, 距離, 倍 v1)', 't0 比較(d1, h2, 距離, 倍 v2)', f'問 v{2 - 給}']
    return {'表': '\n'.join(行), '出處': {'時間': 句們[0], '問': 句們[1]}}

def 借用留原處開():
    return os.environ.get('借用留原處', '1') not in ('0', 'false', 'False')

def 位置帳開():
    return os.environ.get('位置帳', '1') in ('1', 'true', 'True')

def 判位置(q):
    return _判移(lambda x: 讀位置表(x) or 讀同路表(x), q, 包例外=True)

def 吐位置(q):
    return __import__('事實表句型')._吐(判位置(q), q, 位置來源名)

def 補主答(q, r):
    import 事實表句型 as 句
    return 句._補(q, r, 判位置, 位置來源名, '［位置帳］狀態帳（移動＝位置改變）', '【位置帳】')
