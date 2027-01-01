# -*- coding: utf-8 -*-
import os
import re
import 題文正規
from fractions import Fraction
_錢名 = {'dollar', 'money', 'cash', 'cost', 'price', 'bill', 'salary', 'earnings', 'earning', 'pay', 'payment', 'expense', 'income', 'profit', 'revenue', 'budget', 'fee', 'wage', 'worth', 'savings', 'rent', 'fare', 'tip', 'charge', 'sales', 'debt', 'allowance', 'spending', 'buck', 'change', 'value', 'amount of money', 'total cost', 'loss', 'discount', 'tax', 'interest', 'commission', 'bonus', 'refund', 'deposit'}
_錢動 = '(?:cost|costs|spend|spent|spends|pay|pays|paid|earn|earns|earned|make|makes|made|save|saves|saved|charge|charges|charged|owe|owes|owed|receive|receives|received|get paid|lose|loses|lost|collect|collects|collected|raise|raises|raised|donate|donates|donated|profit|need to pay|have left|left|remain|give|gives|gave|sell|sells|sold|budget|invest|invests|invested|tip|tips|tipped|be worth|worth)'
_時間 = {'second', 'minute', 'hour', 'day', 'week', 'month', 'year', 'decade', 'century'}
_距離 = {'mile', 'kilometer', 'meter', 'foot', 'feet', 'inch', 'yard', 'centimeter', 'km', 'm', 'cm', 'ft'}
_純數 = re.compile('\\bhow many times\\b|\\bwhat (?:is the )?(?:ratio|fraction|proportion)\\b|\\bwhat fraction\\b|\\bratio of\\b|\\bhow many times (?:more|larger|bigger|greater)\\b|\\bwhat number\\b|\\bwhich number\\b|\\bwhat is the (?:value of|sum of the digits)\\b|\\bwhat is \\d|\\bwhat is x\\b', re.I)
_同義 = {'$': 'dollar', 'usd': 'dollar', 'buck': 'dollar', 'money': 'dollar', 'cash': 'dollar', 'dollars': 'dollar', '¢': 'cent', '%': 'percent', 'percentage': 'percent', 'pct': 'percent', 'per cent': 'percent', 'hr': 'hour', 'hrs': 'hour', 'h': 'hour', 'min': 'minute', 'mins': 'minute', 'sec': 'second', 'secs': 'second', 'yr': 'year', 'yrs': 'year', 'year old': 'year', 'years old': 'year', 'kid': 'child', 'children': 'child', 'lb': 'pound', 'lbs': 'pound', 'oz': 'ounce', 'ft': 'foot', 'feet': 'foot', 'km': 'kilometer', 'kg': 'kilogram', 'g': 'gram', 'mi': 'mile', 'in': 'inch', 'l': 'liter', 'litre': 'liter', 'ml': 'milliliter', 'person': 'people', 'persons': 'people'}
_虛 = {'the', 'a', 'an', 'his', 'her', 'their', 'its', 'my', 'your', 'our', 'those', 'these', 'this', 'that', 'all', 'of', 'total', 'combined', 'overall', 'final', 'new', 'current', 'entire', 'whole', 'full', 'original', 'number', 'many', 'much', 'more', 'fewer', 'less', 'different', 'each', 'every', 'additional', 'extra', 'other', 'remaining', 'left', 'in', 'altogether'}
_停 = set('do does did is are was were be been being will would can could should shall must may might has have had\n in on at to for from by with into onto than if when after before during while since until left does there their they he she it\n we you i him her them his its our your my this that these those each per of altogether total now still remain remaining\n need needs needed make makes made get gets got take takes took go goes went come came buy buys bought sell sells sold\n pay pays paid spend spends spent use uses used give gives gave receive have has eat eats ate collect collects collected\n does did will so as and or but'.split())

def 開():
    try:
        import 引擎請求開關 as _請求
        v = _請求.取('答案單位')
    except Exception:
        v = os.environ.get('答案單位')
    return str(v) not in ('0', 'False', 'false')

def _字表():
    return 題文正規.載()['答案單位']

def _速率寫法(u):
    表 = _字表()
    u = 表['速率縮寫'].get(u, u)
    if u.count('/') != 1:
        return None
    import 單位換算
    出 = []
    for x in u.split('/'):
        單 = 單位換算.單位(x)
        名 = 表['速率字母'].get(x) or (單.english[0] if 單 and 單.english else None)
        if not 名:
            return None
        出.append(名)
    return f'{_複(出[0])} per {出[1]}'

def _並列物(文):
    m = re.match('((?:[a-z][a-z-]*,? ){1,8}?and [a-z][a-z-]*(?: [a-z][a-z-]*)?)', 文.lower())
    if not m:
        return None
    項 = [x.strip() for x in re.split(',\\s*(?:and\\s+)?|\\s+and\\s+', m[1]) if x.strip()]
    出 = []
    for i, x in enumerate(項):
        字 = x.split()
        if i == len(項) - 1 and len(字) == 2 and (_單(字[0]) != 字[0]):
            字 = 字[:1]
        if not 字 or any((w in _停 or w in _動 for w in 字)) or _單(字[-1]) == 字[-1]:
            return None
        出.append(' '.join(字))
    if len(出) < 2:
        return None
    return ' and '.join(出) if len(出) == 2 else ', '.join(出[:-1]) + ', and ' + 出[-1]

def 單的(w):
    return _單(w)

def _單(w):
    try:
        import 英文讀解_問句單位 as Q
        return Q.單(w)
    except Exception:
        w = w.lower()
        return w[:-1] if len(w) > 3 and w.endswith('s') and (not w.endswith('ss')) else w
_只複數 = {'tongs', 'scissors', 'pants', 'trousers', 'jeans', 'shorts', 'glasses', 'goggles', 'pliers', 'tweezers', 'binoculars', 'clothes', 'leggings', 'pajamas', 'shears', 'tights'}

def 只寫複數(字: str) -> bool:
    return 字.lower() in _只複數

def _複(w):
    if not w or w in ('people', 'money', 'percent', 'children', 'feet') or w.endswith(('ware', 'ing', 'fish', 'sheep', 'deer')):
        return w
    if ' of ' in w:
        a, b = w.split(' of ', 1)
        return _複(a) + ' of ' + b
    if ' ' in w:
        a, b = w.rsplit(' ', 1)
        return a + ' ' + _複(b)
    if w == 'child':
        return 'children'
    if w in ('foot',):
        return 'feet'
    if w in _只複數 or (w.endswith('s') and (not w.endswith(('ss', 'us', 'is'))) and (_單(w) != w)):
        return w
    if re.search('[^aeiou]y$', w):
        return w[:-1] + 'ies'
    if re.search('(?:s|x|z|ch|sh)$', w):
        return w + 'es'
    return w + 's'

def _問句(題):
    句們 = 題文正規.切句(題, '縮寫合併')
    問 = [s for s in 句們 if '?' in s]
    if 問:
        return 問[-1]
    return 句們[-1] if 句們 else 題
_動 = set('play plays live lives work works attend attends ride rides read reads watch watches like likes love loves want wants\n remain remains stay stays fit fits sit sits stand stands run runs walk walks swim swims fly flies drive drives win wins lose loses\n cost costs weigh weighs hold holds contain contains wear wears own owns study studies voted vote say says think thinks know knows\n see sees find finds keep keeps put puts bring brings carry carries fall falls grow grows live die dies pass passes fail fails\n does did'.split())
_非ed = {'red', 'bed', 'shed', 'sled', 'seed', 'feed', 'reed', 'speed', 'bread', 'thread', 'head', 'lead', 'sped', 'weed', 'hundred'}

def _會當動詞(字) -> bool:
    from 詞網帳 import wn
    return bool(wn.synsets(字, 'v'))

def _名詞片語(字們):
    out = []
    while 字們 and 字們[0].lower() in ('total', 'more', 'fewer', 'less', 'additional', 'extra', 'different', 'other'):
        字們 = 字們[1:]
    for i, w in enumerate(字們):
        lw = w.lower()
        if not out and lw == 'play':
            return None
        if lw == 'of' and out and (i + 1 < len(字們)) and (字們[i + 1].lower() not in _停 | {'them', 'the', 'his', 'her', 'their'}):
            out.append('of')
            continue
        if lw in _停 or not re.fullmatch("[a-z][a-z\\-']*|\\$", lw):
            break
        if out and _單(out[-1]) != out[-1] and (lw in _字表()['片語停詞'] or lw.endswith('ly')):
            break
        if out and _單(out[-1]) != out[-1] and (i + 1 < len(字們)) and (字們[i + 1].lower() in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'my')) and _會當動詞(lw):
            break
        if out and (lw in _動 or (lw.endswith('ed') and lw not in _非ed) or lw.endswith('ing')):
            break
        out.append(lw)
    while out and out[0] in ('more', 'fewer', 'less', 'total', 'additional', 'extra', 'different', 'other', 'whole', 'full', 'complete', 'times'):
        if out[0] == 'times':
            return None
        out = out[1:]
    while out and out[-1] in ('of',):
        out = out[:-1]
    return ' '.join(out) or None

def _每(問):
    m = re.search('\\b(?:per|each|every|(?<!\\bin )(?<!\\bfor )(?<!\\bover )(?:a|an))\\s+(?!few\\b|lot\\b|total\\b|bit\\b|half\\b|week\\b(?=s))([a-z][a-z\\-]*)\\s*(?:\\?|$|,|\\b(?:cost|costs|sell|sold|earn|make|pay)\\b)', 問.lower())
    if m and m.group(1) not in _停:
        return _單(m.group(1))
    m = re.search('\\b(?:per|for each|for every|each)\\s+([a-z][a-z\\-]*)\\b', 問.lower())
    if m and m.group(1) not in _停 | {'of', 'one', 'person', 'them'}:
        return _單(m.group(1))
    return None

def 問句單位(題):
    出 = _問句單位(題)
    if str(出.get('單位') or '').startswith('dollars') and re.search('(?i)\\bcents?\\b', 題) and (not re.search('(?i)\\$|\\bdollars?\\b|\\bbucks?\\b|percent', 題)):
        return {**出, '單位': 出['單位'].replace('dollars', 'cents', 1)}
    return 出

def _問句單位(題):
    問 = _問句(題)
    q = 問.lower()
    if _純數.search(q):
        return {'單位': None, '型': '純數', '狀態': '不適用'}
    u = re.search('\\bin ([a-z]+/[a-z]+|' + '|'.join(_字表()['速率縮寫']) + ')\\s*(?:\\?|\\.|,|$)', q)
    寫 = _速率寫法(u.group(1)) if u else None
    if 寫:
        return {'單位': 寫, '型': '率', '狀態': '定'}
    u = re.search('\\bin ((?:square |cubic )?[a-z]+(?: per [a-z]+)?)\\s*(?:\\?|,|$)', q)
    if u and (_單(u.group(1).split()[-1]) in _時間 | _距離 | {'dollar', 'cent', 'percent', 'pound', 'ounce', 'kilogram', 'gram', 'liter', 'gallon', 'cup', 'milliliter', 'ton', 'quart', 'pint'} or ' per ' in u.group(1)):
        型 = '率' if ' per ' in u.group(1) else '錢' if 'dollar' in u.group(1) or 'cent' in u.group(1) else '量'
        return {'單位': u.group(1), '型': 型, '狀態': '定'}
    m = re.search('\\bhow many of (?:them|these|those|the [a-z]+) (?:are|were|will be)\\s+(.*)', 問, re.I)
    if m:
        np = _名詞片語(re.findall("[A-Za-z][A-Za-z\\-']*", m.group(1)))
        if np:
            return {'單位': np, '型': '物', '狀態': '定'}
    if re.search('\\bwhat percent(?:age)?\\b|\\bhow many percent\\b|\\bby what percent|\\bwhat is the percent|\\bas a percent(?:age)?\\b|\\bin percent(?:age)?s?\\b|\\bpercentage of\\b', q):
        return {'單位': 'percent', '型': '百分比', '狀態': '定'}
    if re.search("\\bhow old\\b|\\bwhat (?:is|was|will be) (?:the |his |her |their |[a-z]+'s )?(?:combined |total |average )?ages?\\b|\\bage of\\b|'s age\\b", q):
        return {'單位': 'years', '型': '年齡', '狀態': '定'}
    m = re.search('\\bhow many\\s+(.*)', 問, re.I)
    if m:
        字 = re.findall("\\$|[A-Za-z][A-Za-z\\-']*", m.group(1))
        np = _並列物(m.group(1)) or _名詞片語(字)
        if not np:
            return {'單位': None, '型': '物', '狀態': '未定' if not re.search('\\bhow many times\\b', q) else '不適用'}
        頭 = _單(np.split(' of ')[0].split()[-1])
        型 = '錢' if 頭 in ('dollar', 'cent', '$') else '時間' if 頭 in _時間 else '距離' if 頭 in _距離 else '物'
        每 = _每(q[m.end(0) - len(m.group(1)):]) if re.search('\\b(?:per|each|every)\\b', q) and 型 != '物' else None
        if 每 and 每 != 頭:
            return {'單位': f'{np} per {每}', '型': '率', '狀態': '定'}
        return {'單位': np, '型': 型, '狀態': '定'}
    if re.search('\\bhow much\\b', q):
        m = re.search('\\bhow much\\s+(?:more\\s+|less\\s+|extra\\s+|in\\s+total\\s+)?([a-z][a-z\\-]*)', q)
        名 = m.group(1) if m else None
        if 名 in ('money', 'cash', 'change', 'profit', 'revenue', 'income', 'interest', 'tax', 'rent', 'tip', 'tips') or (名 not in _停 and 名 and (_單(名) in _錢名)):
            每 = _每(q[m.end(0):])
            return {'單位': f'dollars per {每}', '型': '率', '狀態': '定'} if 每 else {'單位': 'dollars', '型': '錢', '狀態': '定'}
        if 名 == 'time':
            u = re.search('\\bin (seconds|minutes|hours|days|weeks|months|years)\\b', q)
            return {'單位': u.group(1), '型': '時間', '狀態': '定'} if u else {'單位': None, '型': '時間', '狀態': '未定'}
        if 名 and 名 not in _停:
            u = re.search('\\bin ([a-z]+)\\s*\\??$', q)
            if u and _單(u.group(1)) not in _停:
                return {'單位': u.group(1), '型': '量', '狀態': '定'}
            return {'單位': None, '型': '量', '狀態': '未定'}
        if re.search('\\b' + _錢動 + '\\b', q) or '$' in 題 or re.search('\\bdollars?\\b|\\bcents?\\b', 題, re.I):
            尾 = q[re.search('\\bhow much\\b', q).start():]
            if re.search('\\bweigh|\\bheavy\\b', 尾) or (re.search('\\bpounds?\\b|\\bkilograms?\\b|\\bounces?\\b', 尾) and (not re.search('\\b(?:cost|costs|pay|paid|spend|spent|charge|charged)\\b', 尾))):
                return {'單位': None, '型': '重量', '狀態': '未定'}
            每 = _每(q)
            if 每 and (not re.search('\\b(?:altogether|in total|total)\\b', q)):
                return {'單位': f'dollars per {每}', '型': '率', '狀態': '定'}
            if 'cent' in q and 'dollar' not in q:
                return {'單位': 'cents', '型': '錢', '狀態': '定'}
            return {'單位': 'dollars', '型': '錢', '狀態': '定'}
        return {'單位': None, '型': '量', '狀態': '未定'}
    if re.search('\\bhow long\\b', q):
        u = re.search('\\b(?:in|how many) (seconds|minutes|hours|days|weeks|months|years|inches|feet|meters|centimeters|miles)\\b', q)
        if u:
            return {'單位': u.group(1), '型': '時間' if _單(u.group(1)) in _時間 else '距離', '狀態': '定'}
        return {'單位': None, '型': '時間', '狀態': '未定'}
    if re.search('\\bhow far\\b', q):
        u = re.search('\\bin (miles|kilometers|meters|feet|yards)\\b', q)
        return {'單位': u.group(1), '型': '距離', '狀態': '定'} if u else {'單位': None, '型': '距離', '狀態': '未定'}
    _冠 = "(?:the |his |her |their |its |[a-z]+'s |[a-z]+' )?(?:total |combined |average |new |final |current |starting |initial |original |overall |monthly |weekly |daily |yearly |annual |minimum |maximum |least |greatest |smallest |largest )*"
    if re.search("\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine|compute) " + _冠 + '(?:cost|price|amount of money|amount (?:did|does|will|do|must|should) [a-z ]*?(?:pay|spend|earn|cost|owe|save)|profit|bill|salary|income|revenue|earnings|budget|fee|loss|savings|expenses?|wages?|pay|payment|change)\\b', q) or (re.search("\\b(?:what(?:'s| is| was| will be| would be)|calculate|find|determine) " + _冠 + '(?:amount|value|sum)\\b', q) and re.search('\\$|\\bdollars?\\b', 題, re.I)):
        每 = _每(q)
        return {'單位': f'dollars per {每}', '型': '率', '狀態': '定'} if 每 else {'單位': 'dollars', '型': '錢', '狀態': '定'}
    m = re.search("\\b(?:what(?:'s| is| was| will be)|calculate|find|determine) " + _冠 + '(?:number|amount|count) of (.*)', q)
    if m:
        np = _名詞片語(re.findall("[A-Za-z][A-Za-z\\-']*", m.group(1)))
        if np:
            頭 = _單(np.split()[-1])
            return {'單位': np, '型': '時間' if 頭 in _時間 else '物', '狀態': '定'}
    m = re.search('\\bwhat (?:is|was|are|were|will)\\b[^?]*\\bin ([a-z]+)\\s*\\?', q)
    if m and _單(m.group(1)) != m.group(1):
        import 數詞
        數 = '(?:\\d|\\b(?:' + '|'.join(sorted(數詞.整數詞(), key=len, reverse=True)) + '))'
        if re.search(數 + '\\s+(?:[a-z]+\\s+)?' + m.group(1) + '\\b', 題.lower()):
            return {'單位': m.group(1), '型': '物', '狀態': '定'}
    return {'單位': None, '型': '其他', '狀態': '未定'}
_所求RE = re.compile('^所求：@?(\\S+) 的 ([a-z][a-z\\- ]*?)(?:（|$|\\s*$)')
_帳物RE = (re.compile('^所求：.*?(?:\\S+ 的 |現在的 )([a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)(?=[（＝= ]|$)'), re.compile('^所求：(pieces of [a-z]+)'), re.compile('^短句：起點 (?:\\d[\\d,./]* )?([a-z][a-z\\-]*(?: [a-z][a-z\\-]*)?)(?=（|＝)'), re.compile('^短句：\\d+ [a-z]+×\\d+ ([a-z][a-z\\-]*)'), re.compile('^短句：.*?\\S+ 有 ([a-z][a-z\\-]*)：s\\d+ ='))

def _單位化(n, 標, 源):
    if n in _錢名 or n in ('dollar', '$', '現金'):
        基 = 'dollars'
    else:
        基 = _複(n)
    if 標['型'] == '率' and 標['單位'] and (' per ' in 標['單位']) and 同(基, 標['單位'].split(' per ')[0]):
        return (標['單位'], 源)
    return (基, 源)

def _帳物(r):
    物們, 物 = (set(), None)
    for s in (r or {}).get('步驟') or []:
        s = str(s)
        if s.startswith(('短句：起點 現金', '短句：起點（收入）')):
            物們.add('現金')
            continue
        for R in _帳物RE:
            m = R.match(s)
            if m:
                名 = m.group(1).strip()
                if 名 and 名.split()[-1] not in _停 and (名 not in _虛) and (名.split()[-1] not in ('some', 'all', 'rest')):
                    物們.add(_單(名.split()[-1]))
                    物 = 名
                break
    if len(物們) != 1:
        return None
    return '現金' if 物們 == {'現金'} else 物

def 答單位(題, r=None, 標=None):
    標 = 標 or 問句單位(題)
    for s in (r or {}).get('步驟') or []:
        m = _所求RE.match(str(s))
        if m:
            名 = m.group(2).strip()
            if not 名 or 名 in _停:
                break
            n = _單(名.split(' of ')[0]) + ' of ' + 名.split(' of ', 1)[1] if ' of ' in 名 else _單(名)
            return _單位化(n, 標, '所求')
    for s in (r or {}).get('步驟') or []:
        m = re.match('^所求物：([a-z][a-z\\-]*)(?=（|$)', str(s))
        if m:
            return _單位化(_單(m.group(1)), 標, '所求')
    名 = _帳物(r)
    if 名:
        n = _單(名.split(' of ')[0]) + ' of ' + 名.split(' of ', 1)[1] if ' of ' in 名 else ' '.join(名.split()[:-1] + [_單(名.split()[-1])])
        return _單位化(n, 標, '帳本')
    return (標['單位'], '問句')

def _正(u):
    u = (u or '').lower().strip().replace('$', ' $ ').strip()
    u = re.sub('\\s+', ' ', u)
    if u in _同義:
        return _同義[u]
    ws = [w for w in u.split() if w not in _虛]
    if not ws:
        return u
    s = ' '.join((_單(w) if i == len(ws) - 1 else w for i, w in enumerate(ws)))
    s = _同義.get(s, s)
    尾 = s.split()[-1]
    尾 = _同義.get(尾, 尾)
    if 尾 in _錢名:
        return 'dollar'
    return ' '.join(s.split()[:-1] + [尾])

def 同(a, b):
    if a is None or b is None:
        return a is None and b is None
    pa, pb = ([x.strip() for x in a.split(' per ', 1)], [x.strip() for x in b.split(' per ', 1)])
    if len(pa) != len(pb):
        return False
    for x, y in zip(pa, pb):
        nx, ny = (_正(x), _正(y))
        if nx == ny:
            continue
        tx, ty = (set(re.split(' of |\\s', nx)), set(re.split(' of |\\s', ny)))
        hx, hy = (nx.split(' of ')[-1].split()[-1], ny.split(' of ')[-1].split()[-1])
        hx0, hy0 = (nx.split(' of ')[0].split()[-1], ny.split(' of ')[0].split()[-1])
        if (hx == hy or hx0 == hy0 or hx == hy0 or (hx0 == hy)) and (tx <= ty or ty <= tx):
            continue
        return False
    return True

def 合成(值, 單位):
    if 值 is None:
        return None
    try:
        f = Fraction(str(值))
        s = str(f.numerator) if f.denominator == 1 else f'{float(f):.6g}'
    except (ValueError, ZeroDivisionError):
        s, f = (str(值), None)
    if not 單位:
        return s
    if f == 1:
        基, *每 = 單位.split(' per ', 1)
        if 基 not in ('dollars', 'percent'):
            基 = 基.rsplit(' ', 1)[0] + ' ' + _單(基.rsplit(' ', 1)[-1]) if ' ' in 基 else _單(基)
        else:
            基 = 'dollar' if 基 == 'dollars' else 基
        單位 = 基 + (' per ' + 每[0] if 每 else '')
    return f'{s} {單位}'

def 加(題, r):
    if r.get('答') is None:
        return r
    標 = 問句單位(題)
    u, 源 = 答單位(題, r, 標)
    r['單位'], r['單位來源'] = (u, 源)
    r['答顯示'] = 合成(r['答'], u)
    return r

def 判(題, r, 判分):
    if 判分 != '對':
        return None
    標 = 問句單位(題)
    if 標['狀態'] == '不適用':
        return '不適用'
    if 標['狀態'] == '未定':
        return '未定'
    u = r.get('單位') if '單位' in r else 答單位(題, r, 標)[0]
    if not u:
        return '漏寫'
    return '對' if 同(u, 標['單位']) else '錯'

def 彙總(紀錄們):
    import collections
    c = collections.Counter((x.get('單位判') for x in 紀錄們 if x.get('單位判')))
    n = sum(c.values())
    行 = f"數字對 {n}，其中單位也對 {c['對']}；單位錯 {c['錯']}、漏寫 {c['漏寫']}、標答未定 {c['未定']}、不適用（純數）{c['不適用']}"
    清單 = [x for x in 紀錄們 if x.get('單位判') == '錯']
    return (行, 清單)
if __name__ == '__main__':
    for 題, 期 in (('A crate holds 24 oranges. Noah adds 15 more oranges to the crate. How many oranges are in the crate now?', 'oranges'), ('Tom buys 3 crafts for 36 dollars. How much does each craft cost?', 'dollars per craft'), ('Tom buys 3 crafts for 12 dollars each. How much does he spend?', 'dollars'), ('How many more pieces of candy does Ann have than Bob?', 'pieces of candy'), ('How many times as many apples does Ann have?', None), ('How many students join the music club?', 'students'), ('How many birds leave the tree?', 'birds'), ('How many cards fill a box?', 'cards'), ('How many music club students are there?', 'music club students'), ('How many glasses of the red juice are left?', 'glasses'), ('Sam ran 3 miles in 30 minutes. How long, in minutes, will it take to run 5 miles?', 'minutes'), ('How much money does she have left?', 'dollars'), ('How many hours does he work per week?', 'hours per week')):
        print(問句單位(題), '期', 期)
    print(同('dollars', '$'), 同('dollars', 'dollars per craft'), 同('oranges', 'orange'), 同('hrs', 'hours'), 同('red marbles', 'marbles'), 同('red marbles', 'blue marbles'), 合成(12, 'dollars per craft'), 合成(1, 'oranges'))
