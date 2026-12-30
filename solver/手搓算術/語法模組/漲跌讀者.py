# -*- coding: utf-8 -*-
import json
import re
from functools import lru_cache
from pathlib import Path
import 詞形
from 基本 import 查 as _基本查
from 讀者寫行 import 一句, 少
_專 = '(?:(?:[Tt]he|[Aa]n?|[Hh]is|[Hh]er|[Tt]heir|[Tt]his|[Ee]ach) )'
_停 = '(?!(?:and|or|of|the|a|an|is|was|are|were|for|with|by|in|on|at|than|per|price|cost|now|then|over|under|if|that|which|who|not|never|do|does|did|will|would|could|can|may|might|should|has|had|have|number|change|amount|total)\\b)'
_東 = f'(?:(?P<代>[Ii]t\\b)|(?P<專>{_專})?(?P<物>{_停}(?!it\\b)[a-z][A-Za-z-]*(?: {_停}[a-z][A-Za-z-]*){{0,2}}?))'
_價 = '(?:price|cost|bill|value)'
_率 = '(?:\\d+(?:\\.\\d+)?(?:%| percent)|\\d+/\\d+|(?:five|ten|fifteen|(?:twen|thir|for|fif|six|seven|eigh|nine)ty(?:-[a-z]+)?) percent|half)'
_錢 = '(?:\\$ ?[\\d.,]+\\d|\\$\\d|(?:x|[\\d.,]*\\d) (?:dollars?|cents?))'
_尾 = '(?P<何時>(?: (?:(?:in|during) (?:the |a )?(?:[a-z0-9]+ )?(?:month|week|year|sale)|(?:in|on) [A-Z][a-z]+|last (?:month|week|year)|this (?:month|week|year)))?)'

@lru_cache(maxsize=1)
def _賣動式() -> str:
    形 = {'retails for', 'retail for', 'retailed for', 'was priced at', 'is priced at'}
    登 = json.loads((Path(__file__).with_name('基本') / '登記.json').read_text(encoding='utf-8'))
    賣 = _基本查.動作是('賣')
    付 = _基本查.動作是('付錢')
    自 = set(登.get('東西自己會的動詞', []))
    for w in 登.get('說要多少的動詞', []):
        if not isinstance(w, str) or not w.isascii():
            continue
        變 = {w, *(詞形.動詞變化(w) or {}).values()}
        if w in 付 and w in 自:
            形.update((f for f in 變 if f and (not f.endswith('ing'))))
        elif w in 賣:
            形.update((f'{f} for' for f in 變 if f and (not f.endswith('ing'))))
    return '(?:' + '|'.join(sorted(map(re.escape, 形), key=len, reverse=True)) + ')'

@lru_cache(maxsize=1)
def _表() -> dict:
    return json.loads(Path(__file__).with_name('漲跌讀者.json').read_text(encoding='utf-8'))

def _向(動: str) -> str:
    頭, _, 後 = 動.lower().partition(' ')
    原 = ((詞形.查動詞(頭) or {}).get('原形') or 頭) + (' ' + 後 if 後 else '')
    return '多成' if 原 in _表()['漲'] else '少成' if 原 in _表()['跌'] else ''

def _或(名: str) -> str:
    return '|'.join(sorted(map(re.escape, _表()[名]), key=len, reverse=True))

@lru_cache(maxsize=1)
def _被動頭() -> str:
    頭們 = set()
    for 片 in _表()['漲'] + _表()['跌']:
        原 = 片.split()[0]
        變 = 詞形.動詞變化(原) or {}
        for k in ('過', '分'):
            if 變.get(k):
                頭們.add(變[k])
        頭們.add(原)
    return '|'.join(sorted(map(re.escape, 頭們), key=len, reverse=True))

@lru_cache(maxsize=1)
def _變名式() -> str:
    名們 = {w for w in _表()['漲名'] + _表()['跌名'] if w != 'off'} | {'sale', 'change', 'price change'}
    return '(?:' + '|'.join(sorted(map(re.escape, 名們), key=len, reverse=True)) + ')s?'

@lru_cache(maxsize=1)
def _折詞式() -> str:
    名們 = _表()['漲名'] + _表()['跌名']
    名 = '|'.join(sorted(map(re.escape, 名們), key=len, reverse=True))
    return f"(?P<率>{_率}|{_錢.replace(') (', ')[- ](')})[- ](?P<折>{名})"

@lru_cache(maxsize=1)
def _快篩式() -> re.Pattern:
    名們 = [w for w in _表()['漲名'] + _表()['跌名'] if w != 'off']
    名 = '|'.join(sorted(map(re.escape, 名們), key=len, reverse=True))
    return re.compile(f'(?i)price|cost|bill|value|\\boff\\b|\\b(?:{名}|{_被動頭()})\\b')

def _向名(折: str) -> str:
    return '多成' if 折.lower() in _表()['漲名'] else '少成'

def _寫變(筆, 物, 向, 起, 迄, 折=False, 又=()):
    d = next((d for d in 筆.數 if 起 <= d.位 < 迄 and d.值 not in (None, 'x')), None)
    if d is None:
        return False
    字 = 筆.句[起:迄]
    if re.search('%|percent|half|^\\d+/\\d+$', 字.strip()):
        筆.寫('變價', 物, 向, d, 角色=向, 性質='打折' if 折 else '', 依=又)
    elif re.search('\\$|dollar|cent', 字):
        筆.寫('變價', 物, '差', 少(d) if 向 == '少成' else d, 角色='差', 依=又)
        筆.用到('錢', 起, 迄)
    else:
        return False
    return True

def _交兩邊(筆, 說, 起, 迄, 物):
    if 物 and 起 <= 物[0] < 迄:
        筆.用到(說, 起, 物[0])
        筆.用到(說, 物[1], 迄)
    else:
        筆.用到(說, 起, 迄)

def _物格(筆, m, 起=0):
    if m.groupdict().get('物'):
        return 筆.名(起 + m.start('物'), 起 + m.end('物'))
    if m.groupdict().get('代'):
        return 筆.空('東西', 起 + m.start('代'), m['代'])
    return 筆.空('東西')

def _讀漲跌(筆, 句) -> list:
    動 = '(?P<動>(?!another\\b|by\\b|an?\\b|then\\b)[a-z]+(?: up| down)?)'
    被 = _被動頭()
    m = re.match(f"(?:(?:[Tt]hen|[Nn]ext|[Ll]ater|[Aa]fter that),? )?(?P<頭>(?:The|the|Its|its) {_價}(?: of {_東.replace('代', '代一')})?(?= )|(?:The|the|A|a|His|her|Her|his) (?P<物二>[a-z]+(?: [a-z]+)?)'s {_價}|{_東.replace('專', '專三').replace('物', '物三')}(?= (?:is|was) (?:then )?(?:{被})\\b))(?P<助> (?:is|was|has|had)(?: been)?)?(?: then)? {動}(?: in price)?(?: by)? (?P<量>{_率}|{_錢}){_尾}", 句)
    if not m or not _向(m['動']):
        return []
    格 = next((k for k in ('物', '物二', '物三') if m[k]), None)
    物 = 筆.名(*m.span(格)) if 格 else _物格(筆, m)
    向 = _向(m['動'])
    if not _寫變(筆, 物, 向, *m.span('量')):
        return []
    位 = m.end()
    _交兩邊(筆, '價錢', *m.span('頭'), m.span(格) if 格 else None)
    筆.用到('漲跌', m.start('動'), m.end('動'))
    筆.用到('時候', *m.span('何時'))
    while (n := re.match(f'(?:,? and|,? but|,)?(?: then)?(?: later)?(?: (?P<助>is|was))?(?: {動})?(?: by)?(?P<又>(?: another| a further| an additional)?) (?P<量>{_率}|{_錢}){_尾}', 筆.句[位:])):
        if n['動'] and (not _向(n['動'])) or (not n['動'] and (not n['又'])):
            return []
        向 = _向(n['動']) if n['動'] else 向
        if not _寫變(筆, 物, 向, 位 + n.start('量'), 位 + n.end('量'), 又=[d for d in 筆.數 if 位 + n.start('又') <= d.位 < 位 + n.end('又')]):
            return []
        if n['動']:
            筆.用到('漲跌', 位 + n.start('動'), 位 + n.end('動'))
        筆.用到('又', 位 + n.start('又'), 位 + n.end('又'))
        筆.用到('時候', 位 + n.start('何時'), 位 + n.end('何時'))
        位 += n.end()
    return 筆.行們 if re.fullmatch('[.!]?', 筆.句[位:]) else []

def _讀起訖(筆, 句) -> list:
    from fractions import Fraction
    動非 = '(?:(?!from\\b|to\\b|by\\b|in\\b)[a-z]+(?: up| down)?)'
    動 = f'(?P<動>{動非})'
    數 = '(?:\\$ ?[\\d.,]*\\d|[\\d.,]*\\d(?: (?:dollars?|cents?))?)'
    m = re.match(f"(?:(?:[Tt]hen|[Nn]ext|[Ll]ater|[Aa]fter that),? )?(?P<頭>(?:The|the|Its|its) {_價}(?: of {_東.replace('代', '代一')})?(?= )|(?:The|the|A|a|His|her|Her|his) (?P<物二>[a-z]+(?: [a-z]+)?)'s {_價}|{_東.replace('專', '專三').replace('物', '物三').replace('代', '代三')}(?= {動非} in {_價}\\b))(?P<助> (?:has|had))? {動}(?: in {_價})? from (?P<原>{數}) to (?P<現>{數})(?P<尾單> (?:dollars?|cents?))?{_尾}$", 句)
    if not m or not (向 := _向(m['動'])):
        return []
    d原 = next((d for d in 筆.數 if m.start('原') <= d.位 < m.end('原') and d.值 not in (None, 'x')), None)
    d現 = next((d for d in 筆.數 if m.start('現') <= d.位 < m.end('現') and d.值 not in (None, 'x')), None)
    if d原 is None or d現 is None:
        return []
    try:
        v原, v現 = (Fraction(str(d原.值)), Fraction(str(d現.值)))
    except Exception:
        return []

    def _抓幣(段: str, 尾: str) -> str:
        if '$' in 段:
            return 'dollar'
        if (u := re.search('([a-z]+)$', 段.strip().lower())):
            return u[1]
        if (u := re.search('([a-z]+)$', (尾 or '').strip().lower())):
            return u[1]
        return ''
    u原, u現 = (_抓幣(m['原'], m['尾單']), _抓幣(m['現'], m['尾單']))
    v原比 = v原
    if u原 and u現 and (u原 != u現):
        import 換成問的單位
        倍 = 換成問的單位.倍(u原, u現)
        if 倍 is None:
            return []
        v原比 = v原 * 倍
    if v原比 == v現:
        return []
    if 向 == '多成' and v現 < v原比 or (向 == '少成' and v現 > v原比):
        return []
    格 = next((k for k in ('物', '物二', '物三') if m[k]), None)
    物 = 筆.名(*m.span(格)) if 格 else _物格(筆, m)
    筆.寫('價', 物, d原, 角色='價錢', 性質={'那時': '原'})
    筆.寫('變價', 物, '差', 筆.空('數'), 角色='差')
    筆.寫('價', 物, d現, 角色='價錢', 性質={'那時': '現'})
    _交兩邊(筆, '價錢', *m.span('頭'), m.span(格) if 格 else None)
    筆.用到('漲跌', m.start('動'), m.end('動'))
    筆.用到('錢', *m.span('原'))
    筆.用到('錢', *m.span('現'))
    if m['尾單']:
        筆.用到('錢', *m.span('尾單'))
    筆.用到('時候', *m.span('何時'))
    return 筆.行們

def _讀打折(筆, 句) -> list:
    折, 頭, 賣 = (_折詞式(), '(?:(?:Today|Now|Currently|This week|During the sale),? )?', _賣動式())
    式 = [f"(?P<前>{頭}{_東} (?:is|are|was|were) (?:now )?(?:on sale )?(?:for |at |with )?(?:a |an )?){折}(?P<後>(?: (?:the|its) (?:{_或('原來')}) {_價})?(?: today| now)?)$", f'(?P<前>There (?:is|was) an? ){折}(?P<後>(?: (?:on|for) {_東})?)$', f'(?P<前>(?:(?:The|A|An) [a-z]+(?: [a-z]+)?|[A-Z][a-z]+|He|She|They) (?:gives?|gave|offers?|offered|gets?|got|receives?|received|applies|applied|has|had) (?:[A-Z][a-z]+ |him |her |them )?an? ){折}(?P<後>(?: (?:on|for) {_東})?)$', f'(?P<前>An? ){折}(?P<後>(?: (?:on|for) {_東})? (?:is|was) (?:applied|given|offered|taken))$']
    for r in 式:
        if (m := re.match(r, 句)):
            向 = _向名(m['折'])
            if not _寫變(筆, _物格(筆, m), 向, *m.span('率'), 折=向 == '少成'):
                return []
            for g in ('前', '折', '後'):
                _交兩邊(筆, '打折', *m.span(g), m.span('物') if m['物'] else None)
            return 筆.行們
    m = re.match(f'After an? {折}, (?:the price of )?{_東} (?P<動>{賣}|is|was)(?P<今> now)? (?P<量>{_錢})$', 句) or re.match(f'{_東} (?P<動>{賣})(?P<今> now)? (?P<量>{_錢}) after an? {折}$', 句)
    if m:
        物 = _物格(筆, m)
        if not _寫變(筆, 物, (向 := _向名(m['折'])), *m.span('率'), 折=向 == '少成'):
            return []
        筆.用到('打折', *m.span('折'))
        前 = re.search('\\b[Aa]fter\\b', 句)
        筆.用到('時候', *前.span())
        return _寫價(筆, 物, m, '現')
    m = re.match(f'(?:The {_價} of )?{_東} (?P<動>{賣}|is|was) (?P<量>{_錢}) (?P<時>before) an? {折}$', 句) or re.match(f'The {_價} of {_東} (?P<時>after|before) an? {折} (?P<動>is|was) (?P<量>{_錢})$', 句)
    if m:
        物 = _物格(筆, m)
        if m.start('量') < m.start('率'):
            _寫價(筆, 物, m, '原' if m['時'] == 'before' else '現')
        if not _寫變(筆, 物, (向 := _向名(m['折'])), *m.span('率'), 折=向 == '少成'):
            return []
        if m.start('量') > m.start('率'):
            _寫價(筆, 物, m, '原' if m['時'] == 'before' else '現')
        筆.用到('打折', *m.span('折'))
        筆.用到('時候', *m.span('時'))
        筆.用到('價錢', 0, m.start('代') if m['代'] else m.start('物'))
        return 筆.行們
    return []

def 原來還是現在(何: str) -> str:
    return '起初' if 何 in _表()['原來時'] else '現在' if 何 in _表()['現在時'] else ''

def _前後(何: str) -> str:
    何 = 何.strip().lower()
    if 何 in _表()['原來時'] or 何 in _表()['現在時']:
        return '原' if 何 in _表()['原來時'] else '現'
    前 = '前' if 何.startswith('before') else '後'
    名 = 何.split()[-1]
    if 名.endswith('s') or re.search('\\b(?:both|all|these|those)\\b', 何):
        return '原' if 前 == '前' else '現'
    return ('漲' if 名 in _表()['漲名'] else '跌' if 名 != 'change' else '變') + 前

def _寫價(筆, 物, m, 那時) -> list:
    d = next((d for d in 筆.數 if m.start('量') <= d.位 < m.end('量') and d.值 is not None), None)
    if d is None:
        return []
    筆.寫('價', 物, d, 角色='價錢', 性質={'那時': 那時} if 那時 else '')
    筆.用到('價錢', *m.span('動'))
    筆.用到('錢', *m.span('量'))
    return 筆.行們

def _讀原價(筆, 句) -> list:
    變名, 賣 = (_變名式(), _賣動式())
    m = re.match(f"(?P<頭>(?:The|Its) (?P<哪>{_或('原來')}|{_或('現在')})? ?{_價}(?: of {_東})?(?P<今> now)?(?P<前後> (?:before|after) (?:the|this|that|these|those|both|all the|all) {變名})?) (?P<動>is|was) (?P<量>{_錢}|x)$", 句)
    if m:
        if not m['哪'] and (not m['前後']) and (m['量'] != 'x') and (m['動'] == 'is'):
            return []
        if m['哪'] and m['前後']:
            return []
        if m['物'] and any((m.start('物') <= d.位 < m.end('物') and str(d.值) != '1' for d in 筆.數)):
            return []
        那時 = _前後(m['前後']) if m['前後'] else '原' if m['哪'] in _表()['原來'] else '現' if m['哪'] or m['今'] else '過' if m['動'] == 'was' and m['量'] == 'x' else ''
        物 = _物格(筆, m)
        筆.用到('價錢', m.start('頭'), m.start('物') if m['物'] else m.end('頭'))
        筆.用到('價錢', *m.span('今'))
        筆.用到('時候', *m.span('前後'))
        if m['前後']:
            筆.用到('時候', m.start('前後') + 1, m.start('前後') + 1 + len(m['前後'].split()[0]))
        if m['今']:
            筆.用到('時候', m.end('今') - 3, m.end('今'))
        return _寫價(筆, 物, m, 那時)
    m = re.match(f"{_東} (?P<動>is|was) (?P<今>{_或('現在時')}|{_或('原來時')}) (?P<量>{_錢})$", 句)
    if m:
        筆.用到('時候', *m.span('今'))
        return _寫價(筆, _物格(筆, m), m, _前後(m['今']))
    時 = f"{_或('原來時')}|{_或('現在時')}|(?:before|after) (?:the|this|that|these|those|both|all the|all) {變名}"
    m = re.match(f'(?:(?P<時前>(?i:{時})), )?{_東}(?: (?P<時甲>{時}))? (?P<動>{賣}) (?P<量>{_錢})(?: (?P<時乙>{時}))?$', 句)
    if m:
        中 = [k for k in ('時前', '時甲', '時乙') if m[k]]
        if len(中) == 1:
            筆.用到('時候', *m.span(中[0]))
            return _寫價(筆, _物格(筆, m), m, _前後(m[中[0]]))
    return []

def 讀(句: str) -> list:
    淨 = 句.rstrip('.! ')
    if re.search("(?i)\\b(?:not|never|if|unless|would|could|might|should|every|each|per)\\b|n't\\b|(?-i:\\bmay\\b)", 淨) or not _快篩式().search(淨):
        return []
    for 讀法 in (_讀漲跌, _讀起訖, _讀打折, _讀原價):
        if (r := 讀法(一句(句, '漲跌讀者'), 淨)):
            return r
    return []
讀.__name__ = '漲跌讀者'
