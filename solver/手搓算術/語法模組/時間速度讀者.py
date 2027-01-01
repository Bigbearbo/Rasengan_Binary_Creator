# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形
from 讀者寫行 import 一句
_表 = json.loads(Path(__file__).with_name('時間速度讀者.json').read_text(encoding='utf-8'))

def 是在做工(動們) -> bool:
    return bool(動們) and set(動們) <= {*_表['在做工']}

def 做出通稱(動: str) -> bool:
    return 動 in _表['做出東西的通稱']

def 端(原形: str, 小字們=(), 有到=False) -> str:
    if any((f'{原形} {x}' in _表['出發的說法'] for x in 小字們)):
        return '起'
    if 有到 and 原形 in _表['到了才是結束']:
        return '止'
    return '起' if 原形 in _表['開始'] else '止' if 原形 in _表['結束'] else '無'

def 說多久(原形: str) -> bool:
    return 原形 in {'be', *_表['持續']}
_N = '(?:\\d[\\d,]*(?:\\.\\d+)?(?:/\\d+)?|x|half an?|an?|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|[a-z]+teen|(?:twen|thir|for|fif|six|seven|eigh|nine)ty(?:-[a-z]+)?)'
_L = '(?:kilomet(?:er|re)s?|centimet(?:er|re)s?|met(?:er|re)s?|km|cm|m|miles?|yards?|feet|foot|ft)'
_T = '(?:seconds?|minutes?|mins?|hours?|hrs?|h|days?|nights?|weeks?)'
_每 = '(?: ?/ ?| (?:per|every|each|an?) )'
_式 = [('速', f'\\b(?P<n>{_N}) ?(?P<u>{_L}){_每}(?P<t>{_T})\\b'), ('速', f'\\b(?P<n>{_N}) (?P<u>mph|kph)(?P<t>)\\b'), ('鐘', '\\b(?P<n>\\d{1,2}(?::\\d\\d)?) ?(?P<u>[ap]\\.?m)\\b|\\b(?P<n2>noon|midnight)\\b'), ('率', f'\\b(?P<n>{_N}) (?:more |new |dozen |an? )?(?P<u>(?!(?:hour|minute|day|night|time|second|week)s?\\b)(?:[a-z]+ (?!(?:per|every|each|an?|of|in|for|after|to|at|on|from)\\b))?[a-z]+)(?: of (?P<o>[a-z]+))?(?:,? (?:per|every|each|an?) )(?P<t>{_T})\\b'), ('時', f'\\b(?P<n>{_N})[ -](?P<u>{_T})\\b(?! (?:child|person|machine|tank|worker|bus|train|car|box|bell|light)\\b)'), ('距', f'\\b(?P<n>{_N}) ?(?P<u>{_L})\\b')]
_標 = {'速': '\ue001', '鐘': '\ue002', '率': '\ue003', '時': '\ue004', '距': '\ue005'}
_接 = re.compile(',? (?:and then|then|and|but|before)(?= (?:(?:he|she|it|they|the [a-z]+|then) )?(?:[a-z]+s|[a-z]+ed|rode|ran|went|swam|drove|took|at|for|an?|\\d+)\\b| [\\ue001-\\ue005])|; |,? while (?=(?:an?|the|another) )|,? and (?=another [\\ue005])', re.I)

@lru_cache(None)
def _形(w):
    return frozenset({w} | {x for x in 詞形.動詞變化(w).values() if x})

@lru_cache(None)
def _是走(字):
    from 詞網帳 import wn
    原 = 詞形.動詞原形(字)
    return bool(原) and 原 not in _表['不是走'] and any((h.name() == 'travel.v.01' for s in wn.synsets(原, 'v')[:2] for p in s.hypernym_paths() for h in p))

@lru_cache(None)
def _只是名詞(字):
    import 詞形通用
    性們 = {性 for 性, _, _ in 詞形通用.讀法們(字)}
    return 'n' in 性們 and 'v' not in 性們

def _找動(遮, 起, 迄, 類們):
    for m in re.finditer('[A-Za-z]+', 遮[起:迄]):
        if re.search('(?i)\\b(?:the|next|last|first) (?:next |last |first )?$', 遮[起:起 + m.start()]) and m[0].lower() in ('stop', 'rest'):
            continue
        if re.search('(?i)\\b(?:with no|without(?: an?| any)?|no) $', 遮[起:起 + m.start()]) and m[0].lower() in _表['停']:
            continue
        for 類 in 類們:
            if any((m[0].lower() in _形(w) for w in _表[類])):
                return (起 + m.start(), 起 + m.end(), 類)
    return None

def 熄了(句, 主) -> bool:
    import 文法部件
    字 = re.findall('[A-Za-z]+', getattr(主, '字', '') or ' '.join(句.split()[:2]))
    人稱 = 文法部件.字表()['格']['主']
    return bool(字) and (not 字[-1][0].isupper()) and (字[0].lower() not in 人稱) and ('人' not in (文法部件.型別(字[-1].lower()) or ()))

class _讀:

    def __init__(self, 句):
        self.句, self.筆 = (句, 一句(句, '時間速度讀者'))
        self.數 = {d.位: d for d in self.筆.數}
        self.用, self.空號, self.件們 = (set(), {}, [])
        遮 = 句
        for 名, 式 in _式:
            for m in re.finditer(式, 遮, re.I):
                self.件們.append((m.start(), m.end(), 名, {k: (m.start(k), m.end(k)) for k, v in m.groupdict().items() if v}))
                遮 = 遮[:m.start()] + _標[名] * (m.end() - m.start()) + 遮[m.end():]
        鐘們 = [(a, b, d) for a, b, nm, d in self.件們 if nm == '鐘' and 'u' in d]
        if len(鐘們) == 1:
            a0, b0, d0 = 鐘們[0]
            h0 = int(句[d0['n'][0]:d0['n'][1]].split(':')[0])
            for m in re.finditer('\\bat (?P<n>\\d{1,2}(?::\\d\\d)?)(?=[.,;?!]|$)', 遮[b0:]):
                st, ed = (b0 + m.start('n'), b0 + m.end('n'))
                h1 = int(m['n'].split(':')[0])
                if h0 < h1 < 12 and _找動(遮, b0, b0 + m.start(), ['結束']):
                    self.件們.append((st, ed, '鐘', {'n': (st, ed), 'u': d0['u']}))
                    遮 = 遮[:st] + _標['鐘'] * (ed - st) + 遮[ed:]
                    break
        self.遮 = 遮

    def 詞(self, 位):
        return self.筆.名(*位)

    def 值(self, 位):
        d = self.數.get(位[0])
        self.用.add(位[0])
        return d if d else self.空('數', 位)

    def 空(self, 缺, 位=None, 新=False):
        鍵 = (缺, 位)
        if 新 or 鍵 not in self.空號:
            self.空號[鍵] = self.筆.空(缺, *((位[0], self.句[slice(*位)]) if 位 else ()))
        return self.空號[鍵]

    def 主(self, 起, 迄):
        兩 = re.match('(?:Then |then )?(?P<兩>[A-Z][a-z]+ and [A-Z][a-z]+)(?= [a-z\\ue001-\\ue005])', self.遮[起:迄])
        if 兩:
            return self.空('人', (起 + 兩.start('兩'), 起 + 兩.end('兩')))
        m = re.match("(?:(?:Then|After that,?|Next,?|Later,?|First,?|then|But|And|So|Also,?|Together) )*(?P<s>(?:(?:The|the|A|An|a|an|His|Her|Its|his|her|Another|another) )?(?P<h>(?:[A-Z][a-z]+'s )?(?:[a-z-]+ ){0,2}?[A-Za-z]+))(?= [a-z\\ue001-\\ue005])", self.遮[起:迄])
        if not m or m['s'].lower() in ('there', 'for', 'at', 'and', 'every', 'each', 'then'):
            return None
        位 = (起 + m.start('h'), 起 + m.end('h'))
        while (後 := re.match(' ([a-z]+)(?= [a-z])', self.遮[位[1]:迄])) and m['s'] != m['h'] and _只是名詞(後[1]):
            位 = (位[0], 位[1] + 後.end())
        代 = self.句[slice(*位)].lower()
        return self.空('人', 位) if 代 in ('he', 'she', 'they', 'both') else self.空('東西', 位) if 代 == 'it' else self.詞(位) if m['h'][:1].isupper() or m['s'] != m['h'] or 起 == 0 else None

    def 時(self, 事, p, 角):
        主, 動 = 事 if len(事) == 2 else ('無', *事)
        全 = tuple((self.筆.名(m.start() + 3, m.end()) for m in re.finditer('\\b[Ii]n all\\b(?=[ ?.,!]*$)', self.句) if m.start() + 3 not in self.用))
        全 += tuple((d for i, d in self.數.items() if d.字.lower() == 'another' and i + len('another ') == p['n'][0]))
        self.用 |= {d.位 for d in 全}
        self.筆.寫('做量', 主, 動.字, self.句[slice(*p['u'])].replace(' ', '·'), self.值(p['n']), 角色=角 + r合(self), 依=(動, self.詞(p['u']), *全))

    def 率(self, 事, p, 角):
        t = self.詞(p['t']) if 't' in p else self.詞(p['u'])
        物 = self.詞(p['u'])
        每們 = tuple((d for i, d in self.數.items() if d.值 is None and p['n'][1] <= i < p.get('t', p['u'])[0]))
        self.用 |= {d.位 for d in 每們}
        if self.句[slice(*p['n'])].lower() in ('a', 'an') and 物.字.lower().split()[:1] in (['few'], ['several'], ['some'], ['many']):
            return
        self.筆.寫('做率', 事[0], 事[1].字, 物.字.replace(' ', '·'), t.字, self.值(p['n']), 角色=角 + r合(self), 依=(事[1], 物, t, *每們))

def r合(r):
    if re.search('(?i)\\b(?:in total|in all|altogether|(?:whole|entire) [a-z]+)\\b', r.句):
        return '·合計'
    return '·合計·一起' if re.search('(?i)\\btogether\\b', r.句) else ''

def _又一個動作(r, 頭, m) -> bool:
    字 = re.match(' ?(?P<v>[a-z]+)', r.遮[m.end():])
    return bool(字) and bool(_找動(r.遮, m.end() + 字.start('v'), m.end() + 字.end('v'), ['結束'])) and (not re.search('\\bbetween\\b', r.遮[頭:m.start()]))

def _分段(r):
    出, 頭 = ([], 0)
    for m in _接.finditer(r.遮):
        if m.start() < 頭 or not re.search('[\\d\\ue001-\\ue005]', r.遮[頭:m.start()]) or (re.search('\\bbetween\\b[^,]*$|\\ue002$', r.遮[頭:m.start()]) and (not _又一個動作(r, 頭, m))) or (r.遮[m.start() - 1] == r.遮[m.end() + 1:m.end() + 2] == '\ue004' and 'then' not in m[0]) or (re.match(' ?[A-Z]', r.遮[m.end():]) and (not re.search('[\\ue001]$', r.遮[頭:m.start()]))):
            continue
        出.append((頭, m.start()))
        頭 = m.end()
        if m[0].strip().lower().endswith(('then', 'before')):
            頭 = m.start() + m[0].lower().rfind('then') if 'then' in m[0].lower() else 頭
    return 出 + [(頭, len(r.遮))]

def _一件(r, 起, 迄, 上主):
    件 = {k: [p for a, b, 名, p in r.件們 if 起 <= a < 迄 and 名 == k] for k in _標}
    遮 = r.遮[起:迄]
    本主 = r.主(起, 迄)
    主 = 本主 or 上主
    頭 = 起
    if 本主 is not None and (not isinstance(本主, str)):
        起 = max(起, 本主.位 + len(本主.字))
    遮 = r.遮[起:迄]
    if not any(件.values()) and (not re.search('(?i)\\b(?:returns?|returned|rests?|stops?|break)\\b', 遮)):
        return (主, False)
    接 = '·接著' if re.search('(?i)\\b(?:' + '|'.join(_表['接著']) + ')\\b', 遮) else ''
    形狀 = re.search('(?i)\\b(?:cut|decreases?|increases?|falls?|rises?|long|wide|high|tall|deep)\\b', 遮)
    走 = _找動(r.遮, 起, 迄, ['走'])
    if not 走 and (件['距'] or 件['速'] or 件['時']) and (隨 := _隨便動(r, 起, 迄)) and _是走(r.句[slice(*隨[:2])].lower()):
        走 = (*隨[:2], '走')
    續 = 上動(r) if 頭 and re.match(' ?(?:then )?(?:for |at |another )?[\\ue001-\\ue005]', 遮) else None
    if 續:
        接, 走 = ('·接著', 續 if 續[2] == '走' else None)
    if 件['距'] and (not 件['時']) and (not 件['速']) and (not 件['鐘']) and (not 走 or 形狀) or (形狀 and (not (件['速'] or 件['時'] or 件['鐘']))):
        return (主, False)
    停 = _找動(r.遮, 起, 迄, ['停'])
    if not 停 and (熄 := re.search('(?i)\\b(?:go|goes|went) out\\b', 遮)) and 熄了(r.句, 主):
        停 = (起 + 熄.start(), 起 + 熄.end(), '停')
        走 = None if 走 and 走[0] == 停[0] else 走
    if (m := re.search('(?i)(?:including|includes|with)(?: an?)? (?P<t>\\ue004+)[ -](?:[a-z]+ )?(?P<w>[a-z]+)', 遮)) and _找動(r.遮, 起 + m.start('w'), 起 + m.end('w'), ['停']) and (len(件['時']) + len(件['鐘']) // 2 == 2):
        動 = _找動(r.遮, 起, 起 + m.start(), ['走', '做', '持續'])
        事 = (主 or r.空('人'), r.詞(動[:2] if 動 else (起 + m.start('w'), 起 + m.end('w'))))
        中 = next((p for a, _, 名, p in r.件們 if a == 起 + m.start('t')))
        for p in 件['時']:
            r.時((事[0], r.詞((起 + m.start('w'), 起 + m.end('w')))) if p is 中 else 事, p, '其中停' if p is 中 else '連停')
        for i, p in enumerate(件['鐘']):
            _鐘(r, 事, p, '連停·' + ('起' if i == 0 else '止'))
        for p in 件['距']:
            r.時(事, p, '走')
        return (主, True)
    if 停 and (not (走 and 走[0] < 停[0])) and (not 件['速']) and (not 件['距']):
        if 件['鐘'] or len(件['時']) > 1:
            return (主, None)
        事 = (*([主] if 主 else []), r.詞(停[:2]))
        if not 件['時']:
            return (主, False)
        r.時(事, 件['時'][0], '停' + 接)
        return (主, True)
    if 件['鐘']:
        if re.search('(?i)\\b(?:mon|tues|wednes|thurs|fri|satur|sun)days?\\b|\\b(?:next|following|previous) (?:day|morning|evening|night)\\b|\\btomorrow\\b|\\byesterday\\b', r.句):
            return (主, None)
        動 = _找動(r.遮, 起, 迄, ['開始', '結束']) or _找動(r.遮, 起, 迄, ['走', '持續', '做'])
        兩 = len(件['鐘']) == 2 and re.search('(?i)\\ue002\\.? (?:to|until|till|and) [^\\ue002]*\\ue002', 遮)
        合 = len(件['時']) == 2 and re.search('\\ue004 (?:and |plus )?\\ue004', 遮)
        if not 動 or len(件['鐘']) > 2 or 件['速'] or 件['率'] or (len(件['時']) > (2 if 合 else 1)) or ((len(件['鐘']) == 2) != bool(兩)) or (not 兩 and 動[2] not in ('開始', '結束')):
            return (主, None)
        事 = (主 or r.空('人'), r.詞(動[:2]))
        for i, p in enumerate(件['鐘']):
            _鐘(r, 事, p, ('起' if i == 0 else '止') if 兩 else {'開始': '起', '結束': '止'}[動[2]])
        for i, p in enumerate(件['時']):
            r.時(事, p, '持續·加上' if i else '持續')
        for p in 件['距']:
            r.時(事, p, '走')
        return (主, True)
    if 件['率']:
        if len(件['率']) != 1 or 件['速'] or 件['距'] or (len(件['時']) > 1):
            return (主, None)
        p = 件['率'][0]
        液 = re.fullmatch(_液, r.句[slice(*p['u'])])
        進, 出 = (_找動(r.遮, 起, 迄, ['進', '液進'] if 液 else ['進']), _找動(r.遮, 起, 迄, ['出', '液出'] if 液 else ['出']))
        if re.search('(?i)\\b(?:flows?|pours?|pumps?) out\\b', 遮):
            進, 出 = (None, 進)
        動 = 進 or 出 or _找動(r.遮, 起, 迄, ['做', '走'])
        if not 動 and (not (動 := _隨便動(r, 起, p['n'][0]))):
            return (主, None)
        事 = (主 or r.空('人'), r.詞(動[:2]))
        r.率(事, p, '做')
        for q in 件['時']:
            r.時(事, q, '做')
        if bool(進) != bool(出):
            _流(r, 事, p, bool(進), 起, 迄, 主)
        return (主, True)
    if 件['速'] or (走 and (件['距'] or 件['時'])) or (件['距'] and 件['時']):
        兩人 = re.search('(?P<甲>[A-Z][a-z]+) (?P<a>[a-z]+) (?:at )?\\ue001+ and (?P<乙>[A-Z][a-z]+) (?P<b>[a-z]+) (?:at )?\\ue001+', r.遮[頭:迄])
        if len(件['速']) == 2 and 兩人:
            for 人, 動, p in (('甲', 'a', 件['速'][0]), ('乙', 'b', 件['速'][1])):
                r.率((r.詞(tuple((頭 + x for x in 兩人.span(人)))), r.詞(tuple((頭 + x for x in 兩人.span(動))))), p, '走')
            return (主, True)
        if any((len(件[k]) > 1 for k in ('速', '距', '時'))):
            return (主, None)
        動 = 走 or 續 or _隨便動(r, 起, 迄)
        if not 動:
            return (主, None)
        事 = (主 or r.空('人'), r.詞(動[:2]))
        回 = '·回程' if re.search('(?i)\\b(?:returns?|returned|back)\\b', r.遮[頭:迄]) and (not 件['距']) else ''
        for p in 件['速']:
            r.率(事, p, '走' + 接 + 回)
        for k in ('距', '時'):
            for p in 件[k]:
                r.時(事, p, '走' + 接 + 回)
        r.動 = 動
        return (主, True)
    if 件['時']:
        流 = None if 續 else _找動(r.遮, 頭, 迄, ['進', '出'])
        動 = 續 or _找動(r.遮, 起, 迄, ['持續']) or 流 or _找動(r.遮, 起, 迄, ['做'])
        if not 動 or len(件['時']) > 2 or (len(件['時']) == 2 and (not re.search('\\ue004 (?:and |plus )?\\ue004|\\ue004 in the morning and (?:for )?\\ue004', 遮))):
            return (主, None if 動 else False)
        合 = len(件['時']) == 2 and (not re.search('morning', 遮))
        r.動 = 動
        事 = (主 or r.空('東西'), r.詞(動[:2]))
        角 = '流' if 流 and 動[2] == '持續' or 動[2] in ('進', '出') else {'持續': '持續'}.get(動[2], '做')
        for i, p in enumerate(件['時']):
            r.時(事, p, 角 + ('·加上' if 合 and i else '·接著' if i else 接))
        return (主, True)
    return (主, False)

def 上動(r):
    return getattr(r, '動', None)

def _隨便動(r, 起, 迄):
    m = re.match('(?: ?(?:Then |then )?(?:He|She|It|They|he|she|it|they))? ?(?P<v>(?!then\\b)[a-z]+)\\b', r.遮[起:迄])
    return (起 + m.start('v'), 起 + m.end('v'), '做') if m else None

def _鐘(r, 事, p, 角):
    主, 動 = 事 if len(事) == 2 else ('無', *事)
    單 = r.詞(p['n2'] if 'n2' in p else p['u'])
    r.筆.寫('做量', 主, 動.字, 單.字, r.值(p['n2'] if 'n2' in p else p['n']), 角色='鐘點' + 角, 依=(動, 單))

def _流(r, 事, p, 進, 起, 迄, 主):
    容 = re.search('\\b(?:into|to|from|out of) (?:the|a|an|his|her|its) (?P<c>[a-z]+)\\b', r.遮[起:迄])
    液 = re.fullmatch(_液, r.句[slice(*p['u'])])
    if 容 and 液:
        器 = r.詞((起 + 容.start('c'), 起 + 容.end('c')))
    elif 主 is None:
        器 = r.空('人')
    elif 液 and (not isinstance(主, str)):
        器 = r.空('東西', (主.位, 主.位 + len(主.字)), 新=True)
    else:
        器 = 主
    物 = r.詞((p['u'][0], p['o'][1])) if 'o' in p else r.詞(p['u'])
    r.筆.寫('做流', 事[0], 事[1].字, 物, *(('外', 器) if 進 else (器, '外')), 角色='流進' if 進 else '流出', 依=(事[1],))
_液 = '(?i)(?:liter|litre|gallon|milliliter|millilitre|ml)s?'
_幾公升 = re.compile('(?P<n>\\d[\\d,.]*|x) (?P<u>(?:milli)?(?:liter|litre)s?|gallons?|ml)(?: of (?P<o>[a-z]+))?', re.I)

def _只說流了多少(r):
    m = _幾公升.search(r.句)
    if not m or r.件們 or len(r.筆.數) != 1:
        return []
    出的 = ['出', '液出']
    if m.start() == 0:
        動 = re.match(' (?P<v>[a-z]+)\\b', r.句[m.end():])
        動 = 動 and _找動(r.句, m.end() + 動.start('v'), m.end() + 動.end('v'), ['進', *出的])
        if not 動:
            return []
        主 = r.詞(m.span('o') if m['o'] else m.span('u'))
    else:
        主 = r.主(0, m.start())
        動 = _找動(r.遮, 0 if 主 is None or isinstance(主, str) else 主.位 + len(主.字), m.start(), ['進', '液進', *出的])
        if 主 is None or (isinstance(主, str) and (not re.match('(?i)(?:then )?it\\b', r.句))) or (not isinstance(主, str) and 主.字[:1].isupper()) or (not 動):
            return []
    p = {k: m.span(k) for k in ('n', 'u', 'o') if m[k]}
    r.時((主, r.詞(動[:2])), p, '做')
    進 = 動[2] in ('進', '液進') and (not re.search('(?i)\\b(?:out|away|from)\\b', r.句))
    _流(r, (主, r.詞(動[:2])), p, 進, 0, len(r.句), 主)
    return r.筆.行們

def _歸我(r):
    return any((名 != '距' for _, _, 名, _ in r.件們)) or (bool(r.件們) and bool(_找動(re.sub('(?i)\\bcovers? (?:a|the)\\b', lambda m: '#' * len(m[0]), r.遮), 0, len(r.遮), ['走'])))
_做幾個 = re.compile(f'(?P<s>(?:(?:The|the|A|An|a|an) )?(?P<h>[A-Za-z]+(?: (?!can\\b|could\\b|will\\b)[a-z]+)?))(?: (?:can|could|will))? (?P<v>[a-z]+) (?P<n>(?!an? ){_N}) (?P<u>[a-z]+)(?P<尾>(?: (?:in total|in all|altogether))?)(?: (?:in|for) (?P<n2>{_N}|one|each) (?P<u2>{_T}))?[.]?$')

def _只說做了幾個(r):
    m = _做幾個.match(r.句)
    if m and m['h'].lower() in ('this', 'that'):
        return []
    if not m or (' ' in m['h'] and (not _只是名詞(m['h'].split()[1]))) or (not _找動(r.句, *m.span('v'), ['做'])) or re.fullmatch(_T + '|' + _L, m['u'], re.I):
        return []
    位, 代 = (m.span('h'), m['h'].lower())
    主 = r.空('人', 位) if 代 in ('he', 'she', 'they') else r.空('東西', 位) if 代 == 'it' else r.詞(位)
    事 = (主, r.詞(m.span('v')))
    r.時(事, {'n': m.span('n'), 'u': m.span('u')}, '做')
    if m['n2']:
        r.時(事, {'n': m.span('n2'), 'u': m.span('u2')}, '做')
    return r.筆.行們
_場合 = re.compile("\\b(?i:along|to|from|into|out of|around|across|through|at|in|on|up|down|over|past|during) (?:(?i:the|his|her|its|their|a|an|this|that) (?:same )?(?:[a-z]+ )?(?P<甲>(?!(?:in|at|for|on|to|from|and|then|before|after|by|with|of|per|every|each|but|while|when|he|she|it|they|is|was)\\b)[a-z]+)|(?P<乙>school|work|home|town|church|class)|(?P<丙>[A-Z][a-z]+(?: [A-Z][a-z]+)?))\\b(?![-'’])")

def _是方向副詞(字: str) -> bool:
    from 基本.查 import 用處的字
    if 字 in 用處的字('順著流') | 用處的字('逆著流') | 用處的字('回來') | 用處的字('剩下來'):
        return False
    if 字 in 用處的字('東南西北') | 用處的字('去的那趟') | 用處的字('回來的那趟'):
        return True
    from 詞網帳 import wn
    return any((s.pos() == 'r' and any((k in s.definition().lower() for k in ('hill', 'incline', 'shore'))) for s in wn.synsets(字, 'r')[:3]))

def _收尾(r) -> list:
    句, 行 = (r.句, '\n'.join(r.筆.行們))
    蓋 = [False] * len(句)

    def 蓋住(a, b):
        蓋[a:b] = [True] * (b - a)
    文 = [(格, int(a), 字) for 格, a, 字 in re.findall('\\(文 (\\w+)@(\\d+) "([^"]*)"\\)', 行)]
    for a, 字 in [(a, 字) for _, a, 字 in 文] + [(int(a), 字) for 字, a in re.findall('(?m)^空｜[^｜]*｜[^｜]*｜([^｜]+)@(\\d+)｜', 行)]:
        蓋住(a, a + len(字))
    用到 = 蓋[:]
    for a, b, _, p in r.件們:
        if all((any(用到[x:y]) for k, (x, y) in p.items() if k in ('n', 'u', 'n2'))):
            蓋住(a, b)
    for 格, a, 字 in 文:
        if not _用件補被動與回程_ok(r) and (格 == '主' and re.fullmatch(_表['不當主語'], 字.lower().split()[0]) or (格 == '依' and (字.lower() in ('is', 'are', 'was', 'were', 'fewer') or 字.lower().startswith('fewer ') or re.match(' (?:is|are|was|were)\\b', 句[a + len(字):])))):
            return r.筆.不懂(字)
    if (每 := re.search(f'(?i)\\b{_T}(?: (?:per|every|each|an?|(?:\\w+ )?\\w+ (?:a|per|every|each)))? (?:per|every|each|an?) {_T}\\b|\\b{_T} (?:a|an|per|each|every) {_T}\\b', 句)):
        return r.筆.不懂(每[0])
    器 = {p for 格, p, _ in 文 if 格 in ('來', '去')}
    for m in re.finditer('(?i)\\b(?:into|to|from|out of) (?:(?:the|a|an|his|her|its) )?', 句):
        if m.end() in 器:
            蓋住(*m.span())
    鐘起 = sorted((a for a, _, nm, _ in r.件們 if nm == '鐘' and 蓋[a]))
    if len(鐘起) == 2:
        for m in re.finditer('(?i)\\bfrom\\s+', 句):
            if m.end() == 鐘起[0]:
                蓋住(*m.span())
        for m in re.finditer('(?i)\\b(?:to|until|till)\\s+', 句):
            if m.end() == 鐘起[1]:
                蓋住(*m.span())
    if any((' 鐘點' in x for x in r.筆.行們 if x.startswith('(源 '))):
        for m in re.finditer('(?i)\\b(?:with no|without(?: an?| any)?) (?P<w>[a-z]+)\\b', 句):
            if m['w'].lower() in _表['停'] or m['w'].lower().rstrip('s') in _表['停']:
                蓋住(*m.span())
    if any((' 走' in x for x in r.筆.行們 if x.startswith('(源 '))):
        if (m := re.search('(?i),?\\s*(?:and\\s+)?then\\s+(?P<w>[a-z]+)(?:[.]|$)', 句)):
            if m['w'].lower() in _表['停'] or m['w'].lower().rstrip('s') in _表['停']:
                蓋住(*m.span())
    if any((' 停' in x for x in r.筆.行們 if x.startswith('(源 '))):
        if (m := re.search('(?i)\\bto (?P<v>[a-z]+)(?:[.]|$)', 句)):
            if 詞形.動詞變化(m['v'].lower()):
                蓋住(*m.span())
    if any(('·回程' in x for x in r.筆.行們 if x.startswith('(源 '))):
        if (m := re.search('(?i)\\b(?:the )?same (?P<w>[a-z]+)\\b', 句)):
            if m['w'].lower() in ('distance', 'length') or '一條路' in __import__('基本.查', fromlist=['字的用處']).字的用處(m['w'].lower()):
                蓋住(*m.span())
    場 = [(m.start(), (m['甲'] or m['乙'] or m['丙']).lower()) for m in _場合.finditer(句) if not re.fullmatch('(?i)(?:pace|end|start|' + _表['可以不管'] + ')', m['甲'] or '') and (not any(蓋[m.start():m.end()])) and (not 蓋住(m.start(), m.end()))]
    if any((x.startswith('(源 ') and ' 停 ' in x for x in r.筆.行們)):
        from 詞網帳 import wn
        for m in re.finditer('(?i)\\bto ([a-z]+)[.]?$', 句):
            if not any(蓋[m.start():m.end()]) and wn.synsets(m[1].lower(), 'v'):
                蓋住(*m.span())
    if getattr(r, '蓋前', 0):
        蓋住(0, r.蓋前)
    if (gw := getattr(r, '蓋物', None)):
        蓋住(*gw)
    if any((' 走' in x for x in r.筆.行們 if x.startswith('(源 '))):
        for m in re.finditer('[A-Za-z]+', 句):
            if not any(蓋[m.start():m.end()]) and _是方向副詞(m[0].lower()):
                蓋住(m.start(), m.end())
    剩 = ''.join((' ' if c else x for x, c in zip(句, 蓋)))
    if (字 := re.findall("[A-Za-z0-9$%][A-Za-z0-9'’-]*", re.sub('(?i)' + _表['可以不管'], ' ', 剩))):
        if not _用件補被動與回程_ok(r):
            return r.筆.不懂(字[0])
    交們 = [m.span() for m in re.finditer("[A-Za-z]+(?:[-'’/][A-Za-z]+)*", 句) if not 用到[m.start()]]
    源們 = [i for i, x in enumerate(r.筆.行們) if x.startswith('(源 ')]
    位 = {i: [int(a) for a in re.findall('\\(文 \\w+@(\\d+) ', r.筆.行們[i])] for i in 源們}
    for p, 字 in 場:
        前 = [i for i in 源們 if min(位[i]) < p]
        尾 = max((min((x for x in 位[i] if x > min(位[i]))) if len(位[i]) > 1 else 位[i][0] for i in 前), default=0)
        for i in [i for i in 前 if (min((x for x in 位[i] if x > min(位[i]))) if len(位[i]) > 1 else 位[i][0]) == 尾] or 源們:
            r.筆.行們[i] = re.sub('^(\\(源 \\S+ \\S+ \\S+ \\S+)', lambda m: m[1] + '·地' + ('來回_' if re.search('(?i)\\band back\\b', 句) else '') + 字.replace(' ', '_'), r.筆.行們[i])
    for a, b in 交們:
        r.筆.用到('場合、虛字', a, b)
    return r.筆.行們

def _每天幾個(r) -> bool:
    return bool(re.search('(?i)\\b(?:per|every|each|an?) (?:day|night|week)\\b|/(?:day|week)\\b', re.sub('(?i)\\b(?:for|in|after|took|takes) an? (?:day|night|week)\\b', '', r.句)))

def _移轉讀(句) -> list:
    try:
        import 移轉讀者
    except ImportError:
        return []
    行們 = 移轉讀者.讀(句)
    return [] if any((x.startswith('不懂') for x in 行們)) else 行們
_每多久 = re.compile(f'(?i),? (?P<e>per|every|each|an?) (?:(?P<m>\\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty) )?(?P<t>{_T})\\b')
_做多久 = re.compile(f'(?i),? (?P<介>for|in|within) (?P<n>{_N}) (?P<u>{_T})\\b')
_句頭每 = re.compile(f'(?P<e>Every|Each) (?P<t>{_T}),? ')

def _全交(筆) -> list:
    寫了 = {i for a, 字 in re.findall('\\(文 \\w+@(\\d+) "([^"]*)"\\)', '\n'.join(筆.行們)) for i in range(int(a), int(a) + len(字))}
    寫了 |= {i for 字, a in re.findall('(?m)^空｜[^｜]*｜[^｜]*｜([^｜]+)@(\\d+)｜', '\n'.join(筆.行們)) for i in range(int(a), int(a) + len(字))}
    for m in re.finditer("[A-Za-z]+(?:[-'’][A-Za-z]+)*", 筆.句):
        if m.start() not in 寫了:
            筆.用到('整句的樣子', *m.span())
    return 筆.行們

def _有進出(句) -> list:
    if re.search(_液.replace('(?i)', '(?i)\\b'), 句) or re.match('(?i)(?:then |and |but )?it (?:takes|took|will take|would take)\\b', 句):
        return []
    頭, 簡 = (_句頭每.match(句), 句)
    久們 = list(_做多久.finditer(句))
    每們 = [頭] if 頭 else [m for m in _每多久.finditer(句) if not re.search('(?i)\\b(?:in|for|within|after|about|than|half)$', 句[:m.start()])]
    if len(每們) > 1 or len(久們) > 1 or (not 每們 and (not 久們 or 久們[0]['介'].lower() == 'for')):
        return []
    for m in sorted([*每們, *久們], key=lambda m: -m.start()):
        簡 = 簡[:m.start()] + 簡[m.end():]
    if 頭:
        簡 = 簡[:1].upper() + 簡[1:]
    能 = re.search(' (can|could|will)(?= [a-z]+ (?:\\d|x\\b|an? |one |two |three ))', 句)
    行們 = _移轉讀(re.sub(' (?:can|could|will)(?= )', '', 簡, count=1) if 能 else 簡)
    移 = [re.match('\\(移轉 1 沒說 (\\S+|"[^"]*") (\\S+|"[^"]*") ("[^"]*") ([\\d/x]+)\\)$', x) for x in 行們 if x.startswith('(') and (not x.startswith('(源'))]
    if len(移) != 1 or not 移[0]:
        return []
    來, 去, 物, 值 = 移[0].groups()
    動根 = next((x for x in 行們 if x.startswith('(源'))).split()[4]
    筆 = 一句(句, '時間速度讀者')
    每 = 每們[0] if 每們 else None
    n = [d for d in 筆.數 if d.值 == 值 and (not (每 and 每.start() <= d.位 < 每.end())) and (not any((b.start() <= d.位 < b.end() for b in 久們)))]
    動 = next((m for m in re.finditer('[a-z]+', 句) if 詞形.動詞原形(m[0]) == 動根 or m[0] == 動根), None)
    if len(n) != 1 or not 動 or '$' in 句 or re.fullmatch('(?i)dollars?|cents?', 物.strip('"')):
        return []
    空們 = {x.split('｜')[1]: x.split('｜') for x in 行們 if x.startswith('空｜')}

    def 格(x):
        if x == '外':
            return x
        if x in 空們:
            字, _, _ = 空們[x][3].rpartition('@')
            位 = next((m.start() for m in re.finditer(f'(?i)\\b{re.escape(字)}\\b', 句)), None) if 字 else None
            return 筆.空(空們[x][2], *((位, 句[位:位 + len(字)]) if 位 is not None else ()))
        位 = re.search(f'(?i)\\b{re.escape(x[1:-1])}(?!\\w)', 句)
        return 筆.名(*位.span()) if 位 else None

    def 位置(x):
        字 = 空們[x][3].rpartition('@')[0] if x in 空們 else x[1:-1]
        找到 = re.search(f'(?i)\\b{re.escape(字)}(?!\\w)', 句) if x != '外' and 字 else None
        return 找到.start() if 找到 else len(句)
    在前 = 位置(來) <= 位置(去)
    來, 去, 物 = (格(來), 格(去), 格(物))
    主 = 來 if 在前 else 去
    if None in (來, 去, 物) or 主 == '外' or isinstance(物, str):
        return []
    名 = lambda m, k: 筆.名(*m.span(k))
    動詞 = 筆.名(*動.span())
    from 每句出事實 import _材料耗用
    if 主 is 去 and _材料耗用(動詞.字, 詞形.幹(物.字.split()[-1].lower()) or 物.字.lower()):
        來, 去 = (去, 來)
    if 每:
        幾 = next((d for d in 筆.數 if 每.re is _每多久 and 每['m'] and (d.位 == 每.start('m'))), None)
        全, 時 = (tuple((d for d in 筆.數 if d.位 == 每.start('e'))), 名(每, 't'))
        筆.寫('做率', 主, 動詞.字, 物.字.replace(' ', '·'), 時.字, n[0], 角色='做', 性質={'每幾': 名(每, 'm')} if 幾 else '', 依=(動詞, 物, 時, *全))
    else:
        筆.寫('做量', 主, 動詞.字, 物.字.replace(' ', '·'), n[0], 角色='做', 依=(動詞, 物))
    for b in 久們:
        d = next((d for d in 筆.數 if d.位 == b.start('n')), None)
        筆.寫('做量', 主, 動詞.字, b['u'], d if d and d.值 else 筆.空('數', b.start('n'), b['n']), 角色='做', 依=(動詞, 名(b, 'u')))
    筆.寫('做流', 主, 動詞.字, 物, 來, 去, 角色='流進' if 主 is 去 else '流出', 依=(動詞,))
    for x in 行們:
        if x.startswith('用｜'):
            _, 說, 原, *_ = x.split('｜')
            字 = 原.rpartition('@')[0]
            if (m := re.search(f'(?<!\\w){re.escape(字)}(?!\\w)', 句)):
                筆.用到(說, *m.span())
    if 能:
        筆.用到('做得到', *能.span(1))
    for m in [每, *久們] if 每 else 久們:
        筆.用到('多久、每多久', *(m.span('介') if '介' in m.re.groupindex else m.span('e')))
    return 筆.行們

def 讀(句: str) -> list:
    from 概念 import 手上的時間
    if re.search(f' {_T} old\\b', 句):
        return []
    if 手上的時間.當東西(句):
        return []
    r = _讀(句)
    if '$' in 句 or any((名 == '率' and re.fullmatch('(?i)dollars?|cents?', 句[slice(*p['u'])]) for _, _, 名, p in r.件們)):
        return []
    if _表['每天幾個讓給率讀者'] and _每天幾個(r):
        return []
    if re.search(_表['跟誰比'], 句):
        return _整句式(r)
    if (行們 := _有進出(句)):
        return 行們
    if _整句式(r):
        return _全交(r.筆)
    行們 = _讀一句(r)
    if 行們 and (not 行們[0].startswith('不懂')) and (not r.件們) and _移轉讀(句):
        return []
    return _收尾(r) if 行們 and (not 行們[0].startswith('不懂')) else 行們
_誰 = "(?:(?:Then|And|But|Finally,?|After that,?) )?(?P<s>(?:(?i:the|a|an|his|her|its|their) )?(?P<h>[A-Za-z]+(?:'s)?(?: [a-z]+)??))(?: (?:can|could|will|is able to))? (?P<v>[a-z]+)"
_每幾 = re.compile(f'{_誰} (?P<n>{_N}) (?P<u>(?:[a-z-]+ )?[a-z-]+(?: of [a-z]+)?) (?P<e>every) (?P<m>\\d+|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty) (?P<t>{_T})(?: for (?P<m2>{_N}) (?P<t2>{_T}))?[.]?')
_每天幾時 = re.compile(f'{_誰} (?:for )?(?P<n>{_N}) (?P<u>(?:hours?|minutes?)) (?P<e>per|every|each|an?) (?P<t>day|week|night|hour)(?:(?:,| for|,? and)? (?P<週>{_N}) (?P<日>days) (?P<e2>per|every|each|a) (?P<t3>week))?(?: (?:for|on) (?P<m>{_N}) (?P<t2>{_T}))?[.]?')
_幾天共幾時 = re.compile(f'{_誰} (?P<n>x) (?P<u>hours|minutes) in (?P<m>{_N}) (?P<t2>days?|weeks?|nights?)[.]?')
_花主 = "(?:(?:Then|And|But|Finally,?|After that,?) )?(?P<s>(?P<二>[A-Z][a-z]+ and [A-Z][a-z]+)|(?:(?i:the|a|an|his|her|its|their) )?(?P<h>[A-Za-z]+(?:'s)?(?: [a-z]+)??)) (?:also |usually |typically )?(?P<花>spends?|spent|will spend)"
_花尾 = "(?P<v>[a-z]+ing)(?P<物>(?: (?!(?:and|or|but|while|which|that|who|before|after|than|as|when|if|then|every|each|per|times?|days?|hours?|minutes?|seconds?|weeks?|total|all|altogether|more|less|longer|half|twice|together|one|two|three|four|five|six|seven|eight|nine|ten)\\b)[a-z'’-]+){0,7}?)"
_花段 = f'(?P<n>{_N}) (?P<u>{_T})(?: (?P<e>per|a|an|every|each) (?P<t>day|night|week))? {_花尾}'
_花做 = re.compile(f'{_花主} {_花段}(?P<合> in total| in all| altogether)?(?: (?:in|for|over) (?P<m>{_N}) (?P<t2>{_T}))?[.]?')
_比了多久 = re.compile(f"{_誰} x [a-z ]+ than [A-Za-z' ]+ (?:in|for|over) (?P<m>{_N}) (?P<t2>{_T})[.]?")
_去某地 = re.compile(f'(?P<s>(?P<h>[A-Z][a-z]+|He|She|They)) (?P<v>leaves|left) (?:home|the house|his house|her house)(?: at (?P<n>\\d{{1,2}}(?::\\d\\d)?) ?(?P<u>[APap]\\.?[Mm]\\.?))? to (?:visit|go to|see|reach|get to) (?:the|a|an|his|her) (?P<地>(?:[a-z]+ )?[a-z]+)(?: that is)? (?P<n2>{_N}) (?P<u2>{_L}) away[.]?')
_離某地 = re.compile(f'(?P<s>(?:(?:The|the) )?(?P<h>[A-Za-z]+)) (?P<v>is|was) (?:now |still )?(?P<n>x) (?P<u>{_L}) (?:away )?from the (?P<地>(?:[a-z]+ )?[a-z]+)[.]?')
_那一趟 = re.compile('The (?P<合>total )?(?P<u>distance|speed)(?: (?:traveled|travelled|covered))? is (?P<n>x)(?: (?P<u2>(?!in\\b)[a-z]+))?[.]?')
_離家多久 = re.compile(f'(?P<s>(?P<h>[A-Z][a-z]+)) stops? (?P<n>x) (?P<u>{_T}) after leaving home (?P<v>[a-z]+ing)[.]?')
_多遠多久 = re.compile(f'{_誰} (?P<n>x) (?P<u>far|long|fast)(?P<合>(?: in total| in all| altogether)?)(?: in (?P<m>{_N}) (?P<t2>{_T}))?[.]?')
_人串 = '(?:(?P<代>him|her|them|me|us|you|it)|(?P<二>[A-Z][a-z]+ and [A-Z][a-z]+)|(?P<名>[A-Z][a-z]+)|(?:the|a|an|his|her|their|its) (?P<普>(?:[a-z]+ ){0,2}?[a-z]+))'
_花費 = re.compile(f"(?:Then |And |But )?[Ii]t (?:takes|took|will take|would take) (?:{_人串} )?(?P<n>{_N}) (?P<u>{_T}) (?:for {_人串.replace('?P<代>', '?P<代2>').replace('?P<名>', '?P<名2>').replace('?P<二>', '?P<二2>').replace('?P<普>', '?P<普2>')} )?to (?P<v>[a-z]+)(?: (?P<m>{_N}|each) (?P<o>(?:[a-z-]+ )?[a-z-]+(?: of [a-z]+)?)|{_花尾[_花尾.index('(?P<物>'):]})[.]?")

def _讀花費(r):
    if not (m := _花費.fullmatch(r.句)) or not _動詞嗎(m['v']) or m['v'] == 'be':
        return None
    位們 = [(k, m.span(k + 尾)) for 尾 in ('', '2') for k in ('代', '二', '名', '普') if m[k + 尾]]
    if len(位們) > 1:
        return None
    if m['o'] and (re.search(f'(?i)\\b(?:{_T}|more|fewer|less|times?|percent)\\b', m['o']) or not _像東西(m['o'])):
        return None
    if m['物'] and re.search('(?i)\\b(?:to|if|that|because|same|half|full|rest|another|again|back)\\b', m['物'][1:].partition(' ')[2] if m['物'].startswith(' to ') else m['物']):
        return None
    種, 位 = 位們[0] if 位們 else ('無', None)
    主 = r.空('人') if 種 == '無' else r.空('東西' if r.句[位[0]:位[1]] == 'it' else '人', 位) if 種 in ('代', '二') else r.詞(位)
    動 = r.詞(m.span('v'))
    走 = '走' if _找動(r.句, *m.span('v'), ['走']) or _是走(m['v']) else '做'
    if m['o']:
        r.時((主, 動), {'n': m.span('n'), 'u': m.span('u')}, 走)
        if m['m'] == 'each':
            r.用.add(m.start('m'))
            r.筆.寫('做量', 主, 動.字, m['o'].replace(' ', '·'), r.空('數', m.span('m')), 角色=走, 依=(動, r.詞(m.span('o'))))
        else:
            r.時((主, 動), {'n': m.span('m'), 'u': m.span('o')}, 走)
    else:
        物 = _做什麼(m['物'])
        r.時((主, 動), {'n': m.span('n'), 'u': m.span('u')}, 走 + '·花' + ('·事' + 物 if 物 else ''))
    return r.筆.行們

def _做什麼(字) -> str:
    return '_'.join((w for w in (字 or '').lower().split() if w not in ('the', 'a', 'an', 'his', 'her', 'their', 'its', 'some')))

def _整句式(r) -> list:
    句 = r.句

    def 誰(m):
        代, 位 = (m['h'].lower(), m.span('h'))
        if re.fullmatch(_表['不當主語'], 代.split()[0]) or _只是名詞(m['v']) or (' ' in 代 and (not _只是名詞(代.split()[1]))):
            return None
        return r.空('人', 位) if 代 in ('he', 'she', 'they', 'we', 'i', 'you') else r.空('東西', 位) if 代 == 'it' else r.詞(位)
    if re.search(_表['跟誰比'], 句):
        if (m := _比了多久.fullmatch(句)) and _動詞嗎(m['v']) and (主 := 誰(m)):
            r.時((主, r.詞(m.span('v'))), {'n': m.span('m'), 'u': m.span('t2')}, '做')
        return r.筆.行們
    if (行們 := _讀花費(r)) is not None:
        return 行們
    if (m := _每幾.fullmatch(句)) and (not re.search(f'(?i)\\b(?:{_T}|more|fewer|less|times?|additional|dollars?|percent)\\b', m['u'])) and _像東西(m['u']) and (主 := 誰(m)):
        幾 = r.值(m.span('m'))
        e = tuple((d for d in r.筆.數 if d.位 == m.start('e')))
        r.用 |= {d.位 for d in e}
        動, 物, 時 = (r.詞(m.span('v')), r.詞(m.span('u')), r.詞(m.span('t')))
        走 = '走' if re.fullmatch(_L, m['u']) else '做'
        r.筆.寫('做率', 主, 動.字, 物.字.replace(' ', '·'), 時.字, r.值(m.span('n')), 角色=走, 性質={'每幾': r.詞(m.span('m'))}, 依=(動, 物, 時, *e))
        if m['m2']:
            r.時((主, 動), {'n': m.span('m2'), 'u': m.span('t2')}, 走)
        return r.筆.行們
    if (m := _每天幾時.fullmatch(句)) and m['t'] != m['u'].rstrip('s') and (主 := 誰(m)):
        動, 單, 時 = (r.詞(m.span('v')), r.詞(m.span('u')), r.詞(m.span('t')))
        e = tuple((d for d in r.筆.數 if d.位 == m.start('e')))
        r.用 |= {d.位 for d in e}
        r.筆.寫('做率', 主, 動.字, 單.字, 時.字, r.值(m.span('n')), 角色='做', 依=(動, 單, 時, *e))
        if m['週']:
            if m['t'] not in ('day', 'night'):
                return []
            日, 週 = (r.詞(m.span('日')), r.詞(m.span('t3')))
            e = tuple((d for d in r.筆.數 if d.位 == m.start('e2')))
            r.用 |= {d.位 for d in e}
            r.筆.寫('做率', 主, 動.字, 日.字, 週.字, r.值(m.span('週')), 角色='做', 依=(動, 日, 週, *e))
        if m['m']:
            r.時((主, 動), {'n': m.span('m'), 'u': m.span('t2')}, '做')
        return r.筆.行們
    if (m := _花做.fullmatch(句)) and _動詞嗎(m['v']):
        return _寫花(r, m, 誰)
    if (m := _去某地.fullmatch(句)):
        主, 動 = (誰(m), r.詞(m.span('v')))
        if m['n']:
            _鐘(r, (主, 動), {'n': m.span('n'), 'u': m.span('u')}, '起')
        r.時((主, 動), {'n': m.span('n2'), 'u': m.span('u2')}, '目的·地' + m['地'].replace(' ', '_'))
        return r.筆.行們
    if (m := _離某地.fullmatch(句)) and (主 := 誰(m)):
        r.時((主, r.詞(m.span('v'))), {'n': m.span('n'), 'u': m.span('u')}, '還差·地' + m['地'].replace(' ', '_'))
        return r.筆.行們
    if (m := _離家多久.fullmatch(句)) and (主 := r.詞(m.span('h'))):
        r.時((主, r.詞(m.span('v'))), {'n': m.span('n'), 'u': m.span('u')}, '離家後')
        return r.筆.行們
    if (m := _那一趟.fullmatch(句)):
        名, 主 = (r.詞(m.span('u')), r.空('人'))
        if m['u'] == 'speed' and m['u2']:
            return []
        if m['u'] == 'speed':
            r.筆.寫('做率', 主, 名.字, 名.字, 名.字, r.值(m.span('n')), 角色='走', 依=(名,))
        else:
            單 = r.詞(m.span('u2')) if m['u2'] else 名
            r.筆.寫('做量', 主, 名.字, 單.字, r.值(m.span('n')), 角色='走' + ('·合計' if m['合'] else ''), 依=(名, 單) if m['u2'] else (名,))
        return r.筆.行們
    if (m := _多遠多久.fullmatch(句)) and m['u'] == 'fast':
        if m['合'] or m['m'] or (not _動詞嗎(m['v'])) or (not (主 := 誰(m))):
            return []
        動, 名 = (r.詞(m.span('v')), r.詞(m.span('u')))
        r.筆.寫('做率', 主, 動.字, 名.字, 名.字, r.值(m.span('n')), 角色='走', 依=(動, 名))
        return r.筆.行們
    if (m := _多遠多久.fullmatch(句)) and _動詞嗎(m['v']) and (主 := 誰(m)):
        r.時((主, r.詞(m.span('v'))), {'n': m.span('n'), 'u': m.span('u')}, '持續' if _找動(句, *m.span('v'), ['持續']) else '走' if _找動(句, *m.span('v'), ['走']) or _是走(m['v']) else '做')
        if m['m']:
            r.時((主, r.詞(m.span('v'))), {'n': m.span('m'), 'u': m.span('t2')}, '走')
        return r.筆.行們
    if (m := _幾天共幾時.fullmatch(句)) and (主 := 誰(m)):
        for n, u in (('n', 'u'), ('m', 't2')):
            r.時((主, r.詞(m.span('v'))), {'n': m.span(n), 'u': m.span(u)}, '做')
        return r.筆.行們
    return []

def _動詞嗎(字) -> bool:
    import 詞形通用
    return any((性 == 'v' for 性, _, _ in 詞形通用.讀法們(字)))

def _寫花(r, m, 誰) -> list:
    主 = r.空('人', m.span('二')) if m['二'] else 誰(m)
    if 主 is None or (m['物'] and (_是走(m['v']) or _找動(r.句, *m.span('v'), ['走'])) and re.match(' (?:to|from|into|home|at|in)\\b', m['物'])):
        return []
    if m['m'] and (not m['e']) and (m['n'] != 'x'):
        return []
    動, 單 = (r.詞(m.span('v')), r.詞(m.span('u')))
    物 = _做什麼(m['物'])
    角 = ('走' if _找動(r.句, *m.span('v'), ['走']) or _是走(m['v']) else '做') + '·花' + ('·事' + 物 if 物 else '') + ('·合計' if m['合'] else '')
    if m['e']:
        時 = r.詞(m.span('t'))
        e = tuple((d for d in r.筆.數 if d.位 == m.start('e')))
        r.用 |= {d.位 for d in e}
        r.筆.寫('做率', 主, 動.字, 單.字, 時.字, r.值(m.span('n')), 角色=角, 依=(動, 單, 時, *e))
    else:
        r.筆.寫('做量', 主, 動.字, 單.字, r.值(m.span('n')), 角色=角, 依=(動, 單))
    if m['m']:
        r.時((主, 動), {'n': m.span('m'), 'u': m.span('t2')}, 角)
    return r.筆.行們
_花們 = re.compile(f'(?P<頭>{_花主}) (?P<段們>.+?)[.]')

def 切花(句: str) -> list:
    if not (m := _花們.fullmatch(句)):
        return []
    段們 = re.split(', and (?:another )?|, (?:another )?| and (?:another )?(?=(?!another )\\S+ (?:minutes?|hours?|seconds?|days?)\\b)', m['段們'])
    if len(段們) < 2 or not all(((x := re.fullmatch(_花段, 段)) and _動詞嗎(x['v']) for 段 in 段們)):
        return []
    return [(f"{m['頭']} {段}.", []) for 段 in 段們]

def _像東西(字) -> bool:
    import 詞形通用
    頭 = 字.split(' of ')[0].split()[-1]
    return bool(re.fullmatch(_L, 頭)) or any((性 == 'n' for 性, _, _ in 詞形通用.讀法們(頭)))

def _用件補被動與回程_ok(r) -> bool:
    from 基本.查 import 字的用處
    種們 = {名 for _, _, 名, _ in r.件們}
    字們 = re.findall('[A-Za-z]+', r.句.lower())
    是系 = any((w in ('is', 'was') for w in 字們))
    是回 = any(({'回來的那趟', '自己就是回來'} & {*字的用處(w)} for w in 字們))
    return bool(r.筆.行們 and (種們 == {'速'} and 是回 and 是系 or (種們 == {'時'} and 是回 and (' x ' in r.句)) or (種們 == {'速', '時'} and ' throughout ' in r.句.lower()) or (種們 == {'距', '速'} and 是回) or (是系 and re.search('\\bby (?:an?|the) [a-z]+\\b', r.句, re.I) and (種們 in ({'距', '時'}, {'時', '速'})))))

def _用件補被動與回程(r):
    from 基本.查 import 字的用處
    句 = r.句
    if not r.件們:
        return None
    種們 = {名 for _, _, 名, _ in r.件們}
    件表 = {名: p for _, _, 名, p in r.件們}
    字們 = re.findall('[A-Za-z]+', 句.lower())
    是回程 = any(({'回來的那趟', '自己就是回來'} & {*字的用處(w)} for w in 字們))
    是系動詞 = any((w in ('is', 'was') for w in 字們))
    if 種們 == {'速', '時'} and (m := re.fullmatch('(?:An?|The) (?P<主>[a-z]+) maintains (?:a (?:steady |constant )?speed of )?\\ue001+ throughout (?:an?|the) \\ue004+ (?P<路>[a-z]+)[.]?', r.遮, re.I)):
        if __import__('概念.走一段', fromlist=['是路']).是路(m['路'].lower()):
            主 = r.詞(m.span('主'))
            動 = r.詞(re.search('\\bmaintains\\b', r.句, re.I).span())
            r.率((主, 動), 件表['速'], '走')
            r.時((主, 動), 件表['時'], '走')
            return r.筆.行們
    if 種們 == {'距', '速'} and (m := re.fullmatch('(?:An?|The) (?P<主>[a-z]+) (?P<動>returns?)(?: (?:uphill|downhill|home|back))? along the same \\ue005+ at \\ue001+[.]?', r.遮, re.I)):
        主 = r.詞(m.span('主'))
        動 = r.詞(m.span('動'))
        r.時((主, 動), 件表['距'], '走·回程')
        r.率((主, 動), 件表['速'], '走·回程')
        return r.筆.行們
    if 種們 == {'速'} and 是系動詞 and (m := re.fullmatch('On the way back,? (?:the|his|her|its|their) speed (?:is|was) \\ue001+[.]?', r.遮, re.I)):
        wm = re.search('\\bback\\b', r.句, re.I)
        主 = r.空('人', (0, 0))
        動 = r.詞(wm.span()) if wm else r.詞((0, 0))
        r.率((主, 動), 件表['速'], '走·回程')
        return r.筆.行們
    if 種們 == {'時'} and 是回程 and (m := re.fullmatch('The (?P<ret>[a-z]+) (?P<路>[a-z]+)(?: alone)? (?:takes|took|lasts|lasted|will take) (?P<n>x) (?P<u>[a-z]+)[.]?', 句, re.I)):
        if '回來的那趟' in 字的用處(m['ret'].lower()) or '自己就是回來' in 字的用處(m['ret'].lower()):
            主 = r.空('人', (0, 0))
            動 = r.詞(m.span('ret'))
            r.時((主, 動), 件表['時'], '走·回程')
            return r.筆.行們
    if 種們 == {'速'} and 是回程 and 是系動詞:
        rm = re.search('\\breturn\\b', 句, re.I)
        主 = r.空('人', (0, 0))
        動 = r.詞(rm.span()) if rm else r.詞((0, 0))
        r.率((主, 動), 件表['速'], '走·回程')
        return r.筆.行們
    if 是系動詞 and (bm := re.search('\\bby (?:an?|the) (?P<h>[a-z]+)\\b', 句, re.I)):
        主 = r.詞(bm.span('h'))
        vm = re.search('\\b([a-z]+) by\\b', 句, re.I)
        動 = r.詞(vm.span(1)) if vm else r.詞((0, 0))
        if 種們 == {'距', '時'}:
            r.時((主, 動), 件表['時'], '走')
            r.時((主, 動), 件表['距'], '走')
            return r.筆.行們
        if 種們 == {'時', '速'}:
            r.率((主, 動), 件表['速'], '走')
            r.時((主, 動), 件表['時'], '走')
            return r.筆.行們
    return None

def _讀一句(r) -> list:
    句 = r.句
    if (行們 := (_用件補被動與回程(r) or _只說做了幾個(r) or _只說流了多少(r))):
        return 行們
    if re.match('(?i)(?:every|each) ' + _T + '\\b', 句):
        return _每天開頭(r)
    停字 = re.search('(?i)\\b(?:returns?|returned|rests?|stops?|break)\\b', 句)
    if not _歸我(r):
        return []
    if (m := re.search(_表['不懂'], 句, re.I)):
        return r.筆.不懂(m[0])
    if (m := re.match('(?i)For (?P<t1>\\ue004+), at (?:(?:an?|the) (?:steady|constant|average) (?:speed of )?)?(?P<s1>\\ue001+), (?P<v>[a-z]+) (?:a|an|the) (?P<sub_>[A-Za-z]+)\\.?$', r.遮)) and _找動(r.遮, *m.span('v'), ['走']):
        s_p = next((q for a, _, nm, q in r.件們 if nm == '速' and a == m.start('s1')))
        t_p = next((q for a, _, nm, q in r.件們 if nm == '時' and a == m.start('t1')))
        主 = r.詞(m.span('sub_'))
        動 = r.詞(m.span('v'))
        r.率((主, 動), s_p, '走')
        r.時((主, 動), t_p, '走')
        好 = True
        r.蓋前 = m.start('v')
    elif (m := re.match(f'(?i)For (?P<t>\\ue004+),? (?P<後>.+)$', r.遮)):
        段 = [(m.start('後'), len(r.遮))]
        前 = r.件們_在(m.start('t')) if hasattr(r, '件們_在') else next((p for a, _, _, p in r.件們 if a == m.start('t')))
        主, 好 = _一件(r, *段[0], None)
        if 好:
            動 = 上動(r) or next((x for x in (_找動(r.遮, *段[0], ['進', '出', '做', '走']), _隨便動(r, 段[0][0], len(r.遮))) if x), None)
            角 = '走' if any((' 走' in x for x in r.筆.行們 if x.startswith('(源 '))) else '做'
            r.時((主 or r.空('人'), r.詞(動[:2])), 前, 角)
    elif (m := re.match('(?i)(?:(?P<分>[A-Za-z]+ing) )?at (?:(?:an?|the) (?:steady|constant|average) (?:speed of )?)?(?P<s1>\\ue001+)(?:, for (?P<t1>\\ue004+))?, (?P<後>.+)$', r.遮)) and (not m['分'] or _是走(m['分'].lower()) or _找動(r.遮, *m.span('分'), ['走'])):
        s_p = next((q for a, _, nm, q in r.件們 if nm == '速' and a == m.start('s1')))
        t_p = next((q for a, _, nm, q in r.件們 if nm == '時' and a == m.start('t1')), None) if m['t1'] else None
        inv = re.match('(?P<v>[a-z]+) (?:a|an|the) (?P<sub_>[A-Za-z]+)\\.?$', m['後'])
        if inv and _找動(r.遮, m.start('後') + inv.start('v'), m.start('後') + inv.end('v'), ['走']):
            主 = r.詞((m.start('後') + inv.start('sub_'), m.start('後') + inv.end('sub_')))
            動 = r.詞((m.start('後') + inv.start('v'), m.start('後') + inv.end('v')))
            r.率((主, 動), s_p, '走')
            if t_p:
                r.時((主, 動), t_p, '走')
            好 = True
            r.蓋前 = m.start('後')
        else:
            主, 好 = _一件(r, m.start('後'), len(r.遮), None)
            if 好:
                動 = _找動(r.遮, m.start('後'), len(r.遮), ['走', '做']) or _隨便動(r, m.start('後'), len(r.遮))
                if 動:
                    r.率((主 or r.空('人'), r.詞(動[:2])), s_p, '走')
                    if t_p:
                        r.時((主 or r.空('人'), r.詞(動[:2])), t_p, '走')
                    r.蓋前 = m.start('後')
            elif not t_p and (m2 := re.match('(?:a|an|the) (?P<sub_>[A-Za-z]+) (?P<v>[a-z]+)(?: (?:a|an|the) (?P<物>[a-z]+) of)?', m['後'])):
                後件 = [(nm, q) for a, _, nm, q in r.件們 if a >= m.start('後') and nm in ('距', '時')]
                if len(後件) == 1:
                    主 = r.詞((m.start('後') + m2.start('sub_'), m.start('後') + m2.end('sub_')))
                    動 = r.詞((m.start('後') + m2.start('v'), m.start('後') + m2.end('v')))
                    r.率((主, 動), s_p, '走')
                    r.時((主, 動), 後件[0][1], '走')
                    好 = True
                    r.蓋前 = m.start('後')
                    if m2['物']:
                        r.蓋物 = (m.start('後') + m2.start('物'), m.start('後') + m2.end('物'))
    elif (m := re.match('(?i)After (?:an? |the )?(?P<停>[a-z]+) of (?P<t>\\ue004+), (?P<後>.+)$', r.遮)) and (停 := _找動(r.遮, m.start('停'), m.end('停'), ['停'])):
        前 = next((p for a, _, _, p in r.件們 if a == m.start('t')))
        主, 好 = _一件(r, m.start('後'), len(r.遮), None)
        if 好:
            r.時((主 or r.空('人'), r.詞(停[:2])), 前, '停')
            r.蓋前 = m.start('後')
    else:
        段們, 主, 好們 = (_分段(r), None, [])
        for 起, 迄 in 段們:
            主, 好 = _一件(r, 起, 迄, 主)
            好們.append(好)
        好 = any(好們)
        if any((h is None for h in 好們)):
            好 = None
    if 好 and any((d.字.lower() in ('every', 'each') and d.位 not in r.用 for d in r.筆.數)):
        return r.筆.不懂(next((d.字 for d in r.筆.數 if d.字.lower() in ('every', 'each') and d.位 not in r.用)))
    if not 好 and 好 is not None and 停字 and (not any((名 != '距' for _, _, 名, _ in r.件們))):
        return []
    漏 = [d for d in r.筆.數 if d.位 not in r.用]
    if not 好 and (not r.筆.數) and all(('n2' in p for _, _, _, p in r.件們)):
        return []
    if not 好 or 漏:
        if not 好 and (not 漏) and (好 is False) and (not r.筆.數):
            return []
        自 = {p['n'][0] for _, _, _, p in r.件們 if 'n' in p}
        if not 好 or any((d.位 in 自 for d in 漏)) or re.search('\\d(?: and|,(?: and)?) \\d', 句):
            return r.筆.不懂((漏 or r.筆.數 or [r.詞(next(((a, b) for a, b, _, _ in r.件們), (0, len(句))))])[0].字)
    return r.筆.行們

def _每天開頭(r):
    句 = r.句
    m = re.match(f'(?i)(?P<e>every|each) (?P<t>{_T}),? (?P<s>(?:the |a )?(?P<h>[A-Za-z]+)) (?P<v>[a-z]+) (?P<n>{_N}) (?P<u>(?:[a-z]+ )??[a-z]+)(?= (?:to|from|into|for|in|on|at)\\b|[.]?$)(?: for (?P<n3>{_N}) (?P<u3>{_T}))?', 句)
    if not m:
        return r.筆.不懂((r.筆.數 or [r.詞((0, 5))])[-1].字) if len(r.筆.數) > 1 else []
    p = {k: m.span(k) for k in ('n', 'u', 't')}
    代 = m['h'].lower()
    主 = r.空('人', m.span('h')) if 代 in ('he', 'she', 'they') else r.空('東西', m.span('h')) if 代 == 'it' else r.詞(m.span('h'))
    事 = (主, r.詞(m.span('v')))
    e = r.數.get(m.start('e'))
    物 = r.詞(p['u'])
    r.用 |= {m.start('e')}
    r.筆.寫('做率', 事[0], 事[1].字, 物.字.replace(' ', '·'), r.句[slice(*p['t'])], r.值(p['n']), 角色='做', 依=(事[1], 物, r.詞(p['t']), *((e,) if e else ())))
    if m['n3']:
        r.時(事, {'n': m.span('n3'), 'u': m.span('u3')}, '做')
    類 = _找動(句, *m.span('v'), ['進', '出'])
    if 類:
        _流(r, 事, p, 類[2] == '進', *m.span(), 主)
    漏 = [d for d in r.筆.數 if d.位 not in r.用]
    return r.筆.不懂(漏[0].字) if 漏 else r.筆.行們
