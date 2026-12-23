# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
import 單位換算
_詞 = json.loads((Path(__file__).resolve().parent / '圖形事實.json').read_text(encoding='utf-8'))

class 不懂(Exception):
    pass

class 條件不夠(Exception):
    pass

def _數字詞表():
    import 數詞
    return [w for w, v in 數詞.整數詞(百=True, 打=True).items() if v and w != 'one']
_數字詞 = _數字詞表()

def _或(詞們) -> str:
    return '(?:' + '|'.join((re.escape(w) for w in sorted(詞們, key=len, reverse=True))) + ')'
_長 = '(?:(?:kilo|centi|milli)?met(?:er|re)s?|feet|foot|yards?|inch(?:es)?|cm|mm|km|m|ft)'
_數 = '\\d+(?:\\.\\d+)?'
_串 = re.compile(f'\\b(?P<a>{_數})(?:[ -](?P<u1>{_長}))? (?:by|x|×) (?P<b>{_數})(?:[ -](?P<u2>{_長}))?(?: (?:by|x|×) (?P<c>{_數}))?[ -](?P<u>{_長})\\b', re.I)
_一量 = re.compile(f'\\b(?P<n>{_數})[ -](?P<冪>(?:square|cubic|sq)[ -])?(?P<u>{_長})\\b', re.I)
_後角 = re.compile(f"^ (?P<w>{_或(_詞['角色在後'])})\\b", re.I)
_前角 = re.compile(f"\\b(?P<w>{_或(_詞['角色在前'])})(?: of (?:the|a|an|this|its) (?:[a-z-]+ ){{0,2}}[a-z]+(?= (?:is|measures)))?(?: (?:of|is|are|was|equal to|measures?|measuring|that is|that are))* (?:exactly )?$", re.I)
_換算句 = re.compile(f'(?i)^(?:use |note(?: that)?:? |remember(?: that)? |hint: )?\\(?1,?000 cubic (?:centimeters|cm)(?: of water)? (?:=|equals?|is|are|make) (?:1|one|a) (?:liter|l)\\)?$|^(?:use |note(?: that)?:? |remember(?: that)? )?\\(?(?:1|one) (?:liter|l) (?:=|equals?|is) 1,?000 cubic (?:centimeters|cm)\\)?$')
_冠 = "(?:the|a|an|this|that|its|one|each|his|her|their|[A-Z][a-z]+'s)"

def _單(u: str) -> str:
    x = 單位換算.單位(單位換算.數後單位(u))
    if not x:
        raise 不懂(f'單位 {u}')
    return x.english[0]

def _名單(w: str) -> str:
    import 詞形
    return 詞形.幹(w.lower()) or w.lower()

class _圖:

    def __init__(self):
        self.主 = None
        self.主量, self.塊量, self.門們, self.佔們 = ({}, {}, [], [])
        self.塊名, self.佔名, self.餘名, self.環 = (set(), set(), None, None)
        self.方 = False
        self.單 = None

    def 換(self, n: str, u: str, 冪=1) -> F:
        u = _單(u)
        self.單 = self.單 or u
        k = 單位換算.倍(u, self.單)
        if k is None:
            raise 不懂('單位換不了')
        return F(n) * F(k) ** 冪

    @staticmethod
    def 記(量: dict, 角: str, v: F):
        if 角 in 量 or v <= 0:
            raise 不懂(f'{角} 說了兩次')
        量[角] = v

def _主詞(句: str) -> str | None:
    m = re.match(f"(?i)^(?:the (?:{_或(_詞['角色在前'])}|base|floor|bottom|inside) of )?{_冠} ((?:[a-z-]+ )*?[a-z]+)(?= (?:is|are|was|has|have|measures|with|that|which|takes|took|covers?|occup\\w+|inside|in|on|of|\\d+|sits|lies|goes|around|holds?|contains?|needs|will|whose)\\b)", 句)
    return m[1].lower() if m else None

def _種(名: str | None, 圖: _圖) -> str:
    if not 名:
        return '主'
    頭 = 名.split()[-1]
    if 頭 in _詞['液']:
        return '水'
    if 頭 in _詞['缺口']:
        return '缺口'
    if 圖.主 and _名單(頭) == _名單(圖.主):
        return '主'
    if 頭 in _詞['小塊'] and (頭.endswith('s') or 圖.主):
        return '小塊'
    return '別'

def _讀句(句: str, 圖: _圖):
    s = 句.strip().rstrip('.!?')
    if _換算句.match(s):
        return
    if (m := re.match(f'(?i)^the (?:rest|remainder|remaining (?:area|part|space))(?: of (?:the|it) ?[a-z]*)? is (?:covered (?:with|by|in) |planted with |used for |all |just )?([a-z]+)$', s)):
        圖.餘名 = _名單(m[1])
        return
    if (m := re.match(f'(?i)^(?:each|every) ([a-z]+) is (?:cut into )?a ({_數})[ -]({_長}) square$|^(?:each|every) ([a-z]+) is a square (?:with|that has) sides of ({_數}) ({_長})$', s)):
        圖.塊名.add(_名單(m[1] or m[4]))
        圖.記(圖.塊量, '邊', 圖.換(m[2] or m[5], m[3] or m[6]))
        return
    if 圖.主 and _有(_詞['環物'], s) and _有(_詞['環'], s):
        量們 = list(_一量.finditer(s))
        if len(量們) != 1 or 量們[0]['冪'] or 圖.環 or re.search('(?i)\\binside\\b|\\bhalf\\b|\\bsides?\\b|\\beach\\b|\\bgate\\b', s) or (not re.search('(?i)^(?: |-)?(?:wide|(?:path|walkway|sidewalk|border|frame|strip|track|deck)\\b| (?:path|walkway|sidewalk|border|frame|strip|track|deck)\\b)', s[量們[0].end():].strip() and s[量們[0].end():]) and (not re.search('(?i)width of $', s[:量們[0].start()]))):
            raise 不懂('圍一圈的寬')
        圖.環 = 圖.換(量們[0]['n'], 量們[0]['u'])
        圖.佔名.add(_名單(re.search(f"(?i)\\b{_或(_詞['環物'])}\\b", s)[0]))
        return
    if re.search(_詞['不接'], re.sub(_或(_詞['剩']), '', re.sub('(?i),? with(?:out| no) (?:any )?(?:waste|gaps|overlaps?)|\\b(?:completely|exactly)\\b', '', s)), re.I):
        raise 不懂('有別的關係')
    s = re.sub('(?i),? with(?:out| no) (?:any )?(?:waste|gaps|overlaps?)', '', s)
    s = re.sub("(?i)^((?:the|a|an) [a-z ]+?|[A-Z][a-z]+)'s (?=(?:base|floor|bottom)\\b)", 'The ', s)
    主詞 = _主詞(s)
    占 = []
    首種 = _種(主詞, 圖)
    if 主詞 and 主詞.split()[-1] in ('it', 'base', 'floor', 'bottom', *_詞['角色在前']):
        首種, 主詞 = ('主', None)

    def 認主(名):
        nonlocal 首種
        if 圖.主 is None:
            圖.主 = (名 or 主詞 or 'shape').split()[-1]
            首種 = '主'

    def 誰(起: int, 止: int) -> tuple:
        if (m := re.match('-?(?: (?:wide|long|high|tall|deep))? ((?:[a-z]+ ){0,2}?)([a-z]+)\\b', s[止:])):
            for w in (*m[1].split(), m[2]):
                if w in _詞['液'] and re.match('-| ', s[止:]) and ('of' not in m[1]):
                    return ('水', w)
                if w in _詞['缺口']:
                    return ('缺口', w)
                if w in _詞['小塊']:
                    return ('小塊', w)
                if w in ('on', 'by', 'and', 'in', 'of', 'at', 'to', 'for', 'inside', 'with', 'around', 'from', 'long', 'wide', 'high', 'deep', 'tall'):
                    break
        近 = [(m.start(), m[0].lower()) for m in re.finditer('[A-Za-z]+', s[:起]) if m[0].lower() in {*_詞['液'], *_詞['缺口'], *_詞['小塊']} and (not re.search('(?i)\\brectangular $', s[:m.start()]))]
        for 位, w in reversed(近):
            if w in ('square', 'piece') and (not re.search('(?i)(?:into|each|every|a|small) $', s[:位])):
                continue
            if w == 'piece' or (位 == re.match(f'(?i)(?:{_冠} )?', s).end() and _種(w, 圖) == '主'):
                continue
            return (_種(w, 圖), w)
        return (首種, 主詞)
    for m in _串.finditer(s):
        種, 名 = 誰(m.start(), m.end())
        占.append(m.span())
        a, b = (圖.換(m['a'], m['u1'] or m['u']), 圖.換(m['b'], m['u2'] or m['u']))
        if 種 == '小塊':
            if a != b or m['c']:
                raise 不懂('小塊不是正方形')
            圖.記(圖.塊量, '邊', a)
            continue
        if 種 in ('缺口',) or (種 == '別' and 圖.主):
            raise 不懂('第二個長方形')
        if 種 != '水':
            認主(名)
        圖.記(圖.主量, '長', a)
        圖.記(圖.主量, '寬', b)
        if m['c']:
            圖.記(圖.主量, '高', 圖.換(m['c'], m['u']))
    for m in _一量.finditer(s):
        if any((a <= m.start() < b for a, b in 占)):
            continue
        占.append(m.span())
        種, 名 = 誰(m.start(), m.end())
        if m['冪']:
            if m['冪'].lower().startswith('cubic'):
                raise 不懂('體積是給的')
            if 首種 == '主' and 圖.主 and (not re.search('(?i)\\b(?:flower|garden|pool|pond|path|shed|patio|bed)\\b', s[m.end():])):
                raise 不懂('主角自己的面積')
            if not 圖.主 or not re.search(f"(?i)\\b{_或(_詞['佔'])}\\b", s):
                raise 不懂('面積是誰的')
            圖.佔們.append(圖.換(m['n'], m['u'], 2))
            圖.佔名.add(_名單((主詞 or 'it').split()[-1]))
            continue
        後, 前 = (_後角.match(s[m.end():]), _前角.search(s[:m.start()]))
        角 = _詞['角色在後'][後['w'].lower()] if 後 else _詞['角色在前'][前['w'].lower()] if 前 else None
        v = 圖.換(m['n'], m['u'])
        if 種 == '缺口':
            if 角 not in (None, '寬'):
                raise 不懂('門的別的尺寸')
            圖.門們.append(v)
        elif 種 == '小塊':
            if 角 not in (None, '邊'):
                raise 不懂('小塊不是正方形')
            圖.記(圖.塊量, '邊', v)
        elif 種 == '水' or (角 == '高' and re.search(f"(?i)\\b{_或(_詞['液'])}\\b", s) and (not re.search('(?i)\\b(?:tank|aquarium|pool|container) (?:is|that is) $', s[:m.start()]))):
            if 角 != '高':
                raise 不懂('水只有深度')
            圖.記(圖.主量, '水深', v)
        elif 角 is None or (種 == '別' and 圖.主):
            raise 不懂('不知道是誰的什麼')
        elif 角 == '邊':
            認主(名)
            圖.記(圖.主量, '長', v)
            圖.記(圖.主量, '寬', v)
            if not re.search('(?i)\\bsquare\\b', 句):
                raise 不懂('不是正方形')
        else:
            認主(名)
            圖.記(圖.主量, 角, v)
    餘 = ''.join((c if not any((a <= i < b for a, b in 占)) else ' ' for i, c in enumerate(s)))
    if re.search('\\d', 餘) or re.search(f'(?i)\\b{_或(_數字詞)}\\b(?! (?:on|in|of) )', re.sub('(?i)^one |\\b(?:the|a) one\\b', '', 餘)) or (re.search('(?i)\\beach\\b(?! (?:side|edge)\\b)', 餘) and (not re.search(f"(?i)\\b{_或(['squares', 'tiles', 'pieces'])}\\b", 餘))):
        raise 不懂('有數沒讀')

def _有(詞們, s: str) -> bool:
    return bool(re.search(f'(?i)\\b{_或(詞們)}\\b', s))

def _表(圖: _圖, 問: str) -> tuple:
    import 份與整體
    量, z = (圖.主量, 份與整體.帳())
    用 = set()

    def 給(角):
        if 角 not in 量:
            raise 不懂(f'沒說{角}')
        用.add(角)
        return 量[角]
    問單 = re.search(f'(?i)\\b(?:(?P<冪>square|cubic) )?(?P<u>{_長})\\b', 問)
    單 = _單(問單['u']) if 問單 else 圖.單
    k = 單位換算.倍(圖.單, 單)
    if k is None:
        raise 不懂('問的單位換不了')
    k = F(k)

    def 面():
        長 = z.新('length')
        z.等於(長, 給('長') * k)
        面積 = z.新('area')
        z.倍於(面積, 長, 給('寬') * k)
        return 面積
    升 = re.search('(?i)\\b(liters?|litres?|milliliters?)\\b', 問)
    for w in re.findall('(?i)\\b(?:in|many) ([a-z]+)\\b', 問):
        x = 單位換算.單位(單位換算.數後單位(w))
        if x is not None and str(x.dim).startswith('容量') and (not re.match('(?i)(?:milli)?lit(?:er|re)s?$', w)):
            raise 不懂(f'長寬高換不成 {w}')
    if 升:
        k = F(單位換算.倍(圖.單, 'centimeter'))
        if 量.get('高', 0) > 量.get('水深', 0) > 0:
            用.add('高')
        體 = z.新('volume')
        滿 = '水深' not in 量 and re.search('(?i)\\b(?:volume|capacity|hold)\\b', 問)
        z.倍於(體, 面(), 給('高' if 滿 else '水深') * k)
        答 = z.新('liters')
        z.倍於(體, 答, 1 if 升[1].lower().startswith('milli') else 1000)
        單位 = 'milliliters' if 升[1].lower().startswith('milli') else 'liters'
    elif _有(_詞['問體積'], 問) or (問單 and (問單['冪'] or '').lower() == 'cubic'):
        if not (圖.主 in _詞['容器'] or (圖.主 or '').endswith('box') or 圖.方):
            raise 不懂('不知道是不是長方體')
        答 = z.新('volume')
        z.倍於(答, 面(), 給('高') * k)
        單位 = f'cubic {_複(單)}'
    elif _有(_詞['圍'], 問):
        長, 寬, 半, 周 = (z.新('length'), z.新('width'), z.新('two sides'), z.新('perimeter'))
        z.等於(長, 給('長') * k)
        z.等於(寬, 給('寬') * k)
        z.加總(半, [長, 寬])
        z.倍於(周, 半, 2)
        答 = 周
        if 圖.門們:
            門 = [z.新('gate') for _ in 圖.門們]
            for v, n in zip(門, 圖.門們):
                z.等於(v, n * k)
            答 = z.新('fence')
            z.加總(周, [*門, 答])
        單位, 圖.門們 = (_複(單), [])
    elif 圖.環:
        甲, 內 = (z.新('outer length'), 面())
        w = 圖.環 * k
        z.加總(甲, [*(z.新('side') for _ in range(2)), z.新('inner')])
        for (_, v, *_r), x in zip([('', v) for v in z.行[-1][2]], (w, w, 給('長') * k)):
            z.等於(v, x)
        外, 答 = (z.新('outer area'), z.新('path area'))
        z.倍於(外, 甲, 給('寬') * k + 2 * w)
        z.加總(外, [內, 答])
        if not re.search('(?i)\\barea\\b|\\bsquare\\b', 問) or not any((re.search(f'(?i)\\b{x}s?\\b', 問) for x in 圖.佔名)) or re.search('(?i)\\band\\b|\\btogether\\b|\\bincluding\\b|\\bwith\\b', 問):
            raise 不懂('沒問那條路')
        單位, 圖.環 = (f'square {_複(單)}', None)
    elif 圖.塊名 and (m := re.search('(?i)\\bhow many ([a-z]+)\\b', 問)) and (_名單(m[1]) in 圖.塊名) or (m := re.search('(?i)\\bhow many ([^?]*?)\\b' + _或([w for w in _詞['小塊'] if w.endswith('s')]) + '\\b', 問)):
        邊 = 圖.塊量.pop('邊', None)
        if 邊 is None or 給('長') % 邊 or 給('寬') % 邊:
            raise 不懂('切不整齊')
        排, 全 = (z.新('one piece'), 面())
        z.等於(排, (邊 * k) ** 2)
        答 = z.新('pieces')
        z.倍於(全, 答, (邊 * k) ** 2)
        單位 = (re.search(_或([w for w in _詞['小塊'] if w.endswith('s')]) + '\\b', 問, re.I) or [m[1]])[0].lower()
    elif 圖.佔們 and (_有(_詞['剩'], 問) or (圖.餘名 and re.search(f'(?i)\\b{圖.餘名}\\w*\\b', 問)) or any((re.search(f'(?i)\\bnot (?:the |a |part of the )?{x}\\b', 問) for x in 圖.佔名))) and (re.search('(?i)\\barea\\b', 問) or (問單 and (問單['冪'] or '').lower() == 'square')):
        佔 = [z.新('used') for _ in 圖.佔們]
        for v, n in zip(佔, 圖.佔們):
            z.等於(v, n * k * k)
        答 = z.新('rest')
        z.加總(面(), [*佔, 答])
        單位, 圖.佔們 = (f'square {_複(單)}', [])
    else:
        raise 不懂('問的不是這裡會的')
    if set(量) - 用 or 圖.塊量 or 圖.門們 or 圖.佔們 or 圖.環:
        raise 不懂('有量沒用到')
    return (z, 答, 單位)

def _複(u: str) -> str:
    x = 單位換算.單位(u)
    return x.english[1] if x and len(x.english) > 1 else u + 's'

def 讀(題: str):
    import 題文正規
    題 = re.sub('(?<=\\d),(?=\\d{3}\\b)', '', re.sub('\\s+', ' ', 題.strip()))
    句們 = [s.strip() for s in 題文正規.切句(題) if s.strip()]
    if 句們 and _換算句.match(句們[-1].rstrip('.')):
        句們.pop()
    if not 句們:
        raise 不懂('空')
    問 = 句們.pop()
    if (m := re.match('(?i)^(?:find|calculate|determine|work out) (.+?)\\.?$', 問)):
        問 = f'What is {m[1]}?'
    if not 問.endswith('?') or any((s.endswith('?') for s in 句們)):
        raise 不懂('不是一個問句')
    if (m := re.match(f'(?i)^(what is the (?:total )?(?:volume|capacity)(?: in [a-z ]+)?|how many [a-z ]+? are in) (?:of )?((?:a|the) [a-z ]+?),? (?:that is|that are|which is|that measures|measuring|with|that has|whose) (.*\\d.*)\\?$', 問)):
        句們.append(f"{m[2]} {('has' if re.search('(?i)^an? ', m[3]) else 'is')} {re.sub('(?i)^dimensions (?:of |are )?', '', m[3])}.")
        問 = 'What is its volume?' if not re.search('(?i)liter|cubic', m[1]) else m[1] + '?'
    if (m := re.match('(?i)^(how much .+?) if (it is .+)\\?$', 問)):
        句們.append(m[2] + '.')
        問 = m[1] + '?'
        if (m := re.search('\\b(?:a|the) ([a-z]+) (?:take|takes)\\b', 問)):
            句們[-1] = f'The {m[1]} {句們[-1][3:]}'
    圖 = _圖()
    圖.方 = bool(re.search('(?i)\\brectang', 題))
    if _有(_詞['圍'], 問) and any((not re.search('\\d', s) and re.search(_詞['不用圍'], s, re.I) for s in 句們)):
        raise 條件不夠('有一邊不用圍，沒說是哪一邊')
    for s in 句們:
        _讀句(s, 圖)
    問數 = _串.search(問) or _一量.search(問)
    if 問數:
        if not re.search('(?i)\\b' + _或(_詞['小塊']) + '\\b', 問[問數.end():][:12]):
            raise 不懂('問句的數')
        _讀句(問[問數.start():], 圖)
    if 圖.佔名:
        問字 = re.sub(f'(?i)\\bnot (?:the |a |part of the )?{_或(圖.佔名)}\\b', 'uncovered', 問)
    else:
        問字 = 問
    問餘 = _一量.sub('', _串.sub('', 問))
    if re.search('\\d', 問餘) or re.search(f'(?i)\\b{_或(_數字詞)}\\b', 問餘):
        raise 不懂('問句還有別的數')
    if re.search(_詞['不接'], re.sub(_或(_詞['剩']), '', re.sub('(?i)\\btotal (?=volume|area)', '', 問字)), re.I):
        raise 不懂('問句有別的關係')
    if not {'長', '寬'} <= set(圖.主量):
        raise 不懂('沒有長寬')
    if '高' in 圖.主量 and '水深' not in 圖.主量 and (not _有(_詞['問體積'], 問)) and ('cubic' not in 問.lower()) and (not re.search('(?i)\\b(?:capacity|hold)\\b.*|liters', 問)):
        raise 不懂('多了高')
    if _有(_詞['圍'], 問):
        全圍 = ' '.join(句們 + [問])
        if re.search(_詞['部分圍'], 全圍, re.I):
            raise 條件不夠('只圍一部分，沒說圍了多少')
        if re.search(_詞['單邊圍'], 全圍, re.I):
            if re.search('\\b(?:along|on) (?:one|1|a) side\\b', 全圍, re.I):
                raise 條件不夠('只圍一邊，沒說是長邊還是短邊')
            raise 不懂('只圍特定邊，不是整圈周長')
        for s in 句們 + [問]:
            if _有(_詞['圍'], s) or 'around' in s.lower():
                for m in re.finditer('(?i)\\baround (?:the|a|an|this|that) (?:(?:whole|entire|rectangular|square|rest of the) )?([a-z]+)\\b', s):
                    標 = _名單(m[1])
                    if 圖.主 and 標 != 圖.主 and (標 not in _詞['圍整詞']):
                        raise 條件不夠(f'圍的是裡面的 {m[1]}，不是主角 {圖.主} 本身')
    return _表(圖, 問)

def 接(題: str, 因們: list | None=None) -> dict | None:
    if not re.search(_長, 題):
        return None
    try:
        z, 答, 單位 = 讀(題)
    except 條件不夠 as e:
        return {'判': '拒', '答': None, '因': f'【圖形事實】{e}', '表': '', '來源': '圖形事實', '類': '守門', '單位': None}
    except 不懂 as e:
        if 因們 is not None:
            因們.append(str(e))
        return None
    import 份與整體
    import 共用線
    import 因果模擬
    表, _ = 份與整體.表文(z, 答)
    表 = 表.replace(' ; 可數 不可分', ' ; 物') + '\n# 題給的量都讀進來了：' + ' '.join(re.findall(_數, 題.replace(',', '')))
    果 = 因果模擬.模擬(表)[0]
    if 果['判'] != '答' or F(str(果['值'])) <= 0:
        return None
    return {'判': '答', '答': 共用線._寫(F(str(果['值']))), '因': '', '表': 表, '來源': '圖形事實', '類': '答', '共用線': '圖形事實', '單位': None, '量單位': 單位}
if __name__ == '__main__':
    import sys
    for 題 in sys.argv[1:]:
        因 = []
        r = 接(題, 因)
        print(題, '\n→', (r or {}).get('答'), (r or {}).get('量單位'), 因)
        if r:
            print(r['表'])
