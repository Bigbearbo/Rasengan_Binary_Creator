# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '圖量對接.json').read_text(encoding='utf-8'))
_快: dict = {}
_冪屬 = {1: '周長', 2: '面積', 3: '體積'}
_屬冪 = {'面積': 2, '表面積': 2, '體積': 3}
_件數 = {'正方形': 1, '正方體': 1, '長方形': 2, '長方體': 3}

class 不懂(Exception):
    pass

def _式(鍵: str):
    if 鍵 not in _快:
        import 每句出事實 as M
        片 = dict(_表['片'])
        片['分'] = '(?:' + M._分片.replace('(?P<f>', '(?:') + ')'
        片['屬'] = '(?:' + '|'.join(sorted(map(re.escape, _表['屬']), key=len, reverse=True)) + ')'

        def 展(s):
            while (新 := re.sub('\\{([^{}\\d][^{}]*)\\}', lambda m: 片[m[1]], s)) != s:
                s = 新
            return re.compile(s, re.I)
        值 = _表[鍵]
        _快[鍵] = [(x[0], 展(x[1])) if isinstance(x, list) else 展(x) for x in 值] if isinstance(值, list) else 展(值)
    return _快[鍵]

def _群(m, *名們):
    d = m.groupdict()
    return next((d[n] for n in 名們 if d.get(n)), None)

def _幹(w: str) -> str:
    import 詞形
    return 詞形.動詞原形(w) or 詞形.幹(w) or w

def _單數(w: str) -> str:
    import 詞形
    return 詞形.幹(w) or w

def _字們(s: str) -> set:
    return {_幹(w) for w in re.findall('[a-z]+', (s or '').lower())}

def _單位(字: str) -> tuple:
    import 單位換算
    m = re.fullmatch('(?i)(?:(square|cubic) )?([a-z]+)', 字.strip())
    if not m:
        raise 不懂(f'單位 {字}')
    冪, w = ({'square': 2, 'cubic': 3}.get((m[1] or '').lower(), 1), 單位換算.數後單位(m[2]))
    u = 單位換算.單位(w)
    種 = '' if u is None else '長' if str(u.dim).startswith('長度') else '容' if str(u.dim).startswith('容量') else '時' if str(u.dim).startswith('時') else ''
    if not 種:
        if 冪 > 1:
            raise 不懂(f'單位 {字}')
        return ('件', _單數(w.lower()), 1)
    return (種, w.lower() if len(w) > 2 else w, 冪)

def _倍(從: tuple, 到: tuple) -> F | None:
    import 單位換算
    if 從[0] != 到[0] or 從[2] != 到[2]:
        return None
    if 從[1] == 到[1]:
        return F(1)
    r = None if 從[0] == '件' else 單位換算.倍(從[1], 到[1])
    return None if r is None else F(r) ** 從[2]

def 幾倍(從: str, 到: str) -> F | None:
    import 單位換算
    try:
        甲, 乙 = (_單位(從), _單位(到))
        if (甲[0], 甲[2], 乙[0]) != ('長', 3, '容'):
            return _倍(甲, 乙)
        邊, 升 = (單位換算.倍(甲[1], 'centimeter'), 單位換算.倍('milliliter', 乙[1]))
        return None if None in (邊, 升) else F(邊) ** 3 * F(升)
    except 不懂:
        return None

def _量(文: str) -> tuple:
    m = re.fullmatch('(?i)(\\d+/\\d+|\\d+(?:\\.\\d+)?)[ -](.+)', 文.strip())
    if not m:
        raise 不懂(f'量 {文}')
    return (F(m[1]), _單位(m[2]))

def _寫數(x: F) -> str:
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if x.denominator == 1 or d != 1:
        return str(x)
    return format(float(x), '.12f').rstrip('0')

class _題:

    def __init__(self):
        self.圖們, self.磚, self.率們, self.流們 = ([], None, [], [])
        self.價們 = []
        self.部分, self.折, self.繞, self.倒, self.價字, self.字 = ([], [], False, None, set(), set())

    def 名(self, 文: str, 新=False) -> dict:
        文 = 文.strip().lower()
        if 文 == 'it':
            return self.唯一()
        字 = 文.split()
        冠 = 字.pop(0) if 字 and 字[0] in _表['冠'] else None
        g = {'頭': None, '名': '', '形': None, '給': {}, '滿': None, '邊和': None, 'K': None}
        名 = []
        while 字:
            兩 = ' '.join(字[:2])
            if 兩 in _表['形'] and (not 名):
                if g['形']:
                    raise 不懂('兩個形狀')
                g['形'], 字 = (_表['形'][兩], 字[2:])
                名後 = 兩
                continue
            w = 字.pop(0)
            if w == 'empty':
                g['滿'] = F(0)
            elif re.fullmatch('\\d+(?:\\.\\d+)?-(?:liter|gallon|milliliter)', w):
                g['給']['體積'] = _量(w)
            elif w in _表['形']:
                if g['形'] or 名:
                    raise 不懂('兩個形狀')
                g['形'], 名後 = (_表['形'][w], w)
            elif w in _表['修飾'] and 字:
                continue
            elif w == 'box' and g['形'] in ('正方體', '長方體', '長方形') and (not 字):
                名.append(w)
            elif w in _表['不是物'] or not w.isalpha():
                raise 不懂(f'名稱裡有 {w}')
            else:
                名.append(w)
        if len(名) > 2 or (not 名 and (not (g['形'] and 名後 in _表['形單獨']))):
            raise 不懂(f'名稱 {文}')
        if 名:
            g['名'], g['頭'] = (' '.join(名), _單數(名[-1]))
        if 新:
            return g
        同 = [x for x in self.圖們 if (g['頭'] is None or x['頭'] is None or x['頭'] == g['頭']) and (g['形'] is None or x['形'] in (None, g['形'])) and (not (g['頭'] is None and x['形'] is None))]
        if len(同) > 1:
            raise 不懂('指不出哪一個')
        if 同 and (冠 not in ('a', 'an') or (同[0]['頭'] == g['頭'] and (not 同[0]['給']) and (not g['形']))):
            舊 = 同[0]
            for k in ('頭', '名', '形'):
                舊[k] = 舊[k] or g[k]
            if g['滿'] is not None:
                self.記滿(舊, g['滿'])
            for k, v in g['給'].items():
                self.給(舊, k, v)
            return 舊
        if self.圖們:
            raise 不懂('第二個圖形')
        self.圖們.append(g)
        return g

    def 唯一(self) -> dict:
        if len(self.圖們) != 1:
            raise 不懂('it 指不出')
        return self.圖們[0]

    @staticmethod
    def 給(g: dict, 屬: str, 量: tuple):
        if 屬 == '長' and g['形'] in ('正方形', '正方體'):
            屬 = '邊'
        if 屬 in g['給'] and g['給'][屬] != 量:
            raise 不懂('同一個量兩個數')
        種, _, 冪 = 量[1]
        if 種 == '容' and 屬 != '體積' or (種 == '長' and 冪 != _屬冪.get(屬, 1)) or 種 not in ('長', '容') or (量[0] <= 0):
            raise 不懂('量綱不合')
        g['給'][屬] = 量

    @staticmethod
    def 記滿(g: dict, f: F):
        if g['滿'] is not None or not 0 <= f <= 1:
            raise 不懂('裝多滿說了兩次')
        g['滿'] = f

def _性(文: str, g: dict):
    文 = re.sub('(?i)^(?:internal |inside |inner |interior )?dimensions (?:of |are )?', '', re.sub('(?i)^(?:the |its )?(?=(?:internal |inside |inner |interior )?dimensions\\b)', '', 文.strip()))
    數長 = (_表['片']['數'], _表['片']['長'])
    if re.fullmatch(f"(?i){數長[0]} (?:(?:square|cubic) {數長[1]}|{_表['片']['容']})(?: of (?:land|space|ground))?", 文):
        n, u = _量(re.sub(' of [a-z]+$', '', 文))
        return _題.給(g, '體積' if u[0] == '容' else _冪屬[u[2]], (n, u))
    if (m := re.fullmatch(f'(?i)({數長[0]})(?: ({數長[1]}))? by ({數長[0]})(?: ({數長[1]}))?(?: by ({數長[0]}))? ({數長[1]})(?P<面> tall| high| deep)?', 文)):
        數們 = [(m[1], m[2] or m[6]), *([(m[3], m[4] or m[6]), (m[5], m[6])] if m[5] else [(m[3], m[4] or m[6])])]
        if m[4] and (not m[5]):
            raise 不懂('尺寸寫法')
        if g['形'] in ('正方形',):
            if len(數們) != 2 or 數們[0] != 數們[1]:
                raise 不懂('正方形兩邊不同')
            數們 = 數們[:1]
        elif g['形'] == '正方體' or len(數們) != (3 if g['形'] == '長方體' else len(數們)):
            raise 不懂('尺寸寫法')
        for 屬, (n, u) in zip(('邊',) if len(數們) == 1 else ('長', '寬', '高'), 數們):
            _題.給(g, 屬, (F(n), _單位(u)))
        return
    文 = re.sub(',? and (?:an? |the |its )?|, (?:an? |the |its )?', '｜', 文)
    for 段 in 文.split('｜'):
        段 = re.sub('(?i)^(?:an? |the |its |whose )', '', 段.strip())
        量式 = _快.setdefault('量式', re.compile(re.sub('\\{(\\S+?)\\}', lambda m: _表['片'][m[1]], re.sub('\\{(\\S+?)\\}', lambda m: _表['片'][m[1]], _表['片']['量'])), re.I))
        m = re.fullmatch(f'(?i)(?P<屬>[a-z ]+?)(?: of| is| are| measures?| measuring)? (?:exactly )?(?P<量>{量式.pattern})(?: long| each| in length)?', 段)
        if m and m['屬'].lower() in _表['屬']:
            _題.給(g, _表['屬'][m['屬'].lower()], _量(m['量']))
            continue
        m = re.fullmatch(f'(?i)(?:exactly )?(?P<量>{量式.pattern}) (?P<形容>[a-z ]+)', 段)
        if m and m['形容'].lower() in _表['形容']:
            _題.給(g, _表['形容'][m['形容'].lower()], _量(m['量']))
            continue
        if (m := re.fullmatch(f'(?i)sides (?P<量>{量式.pattern}) long', 段)):
            _題.給(g, '邊', _量(m['量']))
            continue
        raise 不懂(f'圖形性質 {段}')
_問中: list[str] = []

def _問一(題: str) -> F | None:
    import 共用線
    import 指揮前置
    共用線._深[0] += 1
    _問中.append(題)
    try:
        r = 指揮前置._事實表答一(題)
    finally:
        共用線._深[0] -= 1
        _問中.pop()
    return F(str(r['答'])) if r.get('判') == '答' and re.fullmatch('\\d+(?:[./]\\d+)?', str(r.get('答'))) else None

def _圖答(g: dict, 求: str, 單: tuple) -> F:
    給 = dict(g['給'])
    if (g['形'] == '長方形' or (g['形'] is None and g['頭'] in _表['平面物'])) and set(給) in ({'長', '高'}, {'寬', '高'}):
        給 = {'長': 給.get('長') or 給['寬'], '寬': 給['高']}
    形 = '長方體' if g['形'] in ('長方形', None) and '高' in 給 and ('長' in 給) else '長方形' if g['形'] is None and set(給) == {'長', '寬'} else g['形']
    if 求 in 給 and len(給) + bool(g['邊和']) == 1:
        if (k := _倍(給[求][1], 單)) is not None:
            return 給[求][0] * k
        raise 不懂('單位換不了')
    if 形 not in _件數 or len(給) + bool(g['邊和']) != _件數[形]:
        raise 不懂('圖形給的量不夠')
    名 = _表['英'][形]

    def 句(給們):
        段 = [f"a{('n' if _表['英屬'][k][0] == 'a' else '')} {_表['英屬'][k]} of {_寫數(n)} {('square ' if u[2] == 2 else 'cubic ' if u[2] == 3 else '')}{_全名(u)}" for k, (n, u) in 給們.items()]
        return f"A {名} has {(段[0] if len(段) == 1 else ' and '.join(段) if len(段) == 2 else ', '.join(段[:-1]) + ', and ' + 段[-1])}."
    身 = f"The total length of {g['邊和'][0]} sides of a {名} is {_寫數(g['邊和'][1][0])} {_全名(g['邊和'][1][1])}." if g['邊和'] else 句(給)
    冪 = 'square ' if 單[2] == 2 else 'cubic ' if 單[2] == 3 else ''
    問 = lambda 屬: f"What is the {_表['英屬'][屬]} of the {名} in {(冪 if 屬 == 求 else '')}{_全名(單 if 屬 == 求 or 單[0] == '長' else next(iter(給.values()))[1])}?"
    得 = _問一(f'{身} {問(求)}')
    if 得 is None and 形 == '正方體' and (求 != '邊'):
        邊單 = ('長', (單 if 單[0] == '長' else next(iter(給.values()))[1])[1], 1)
        邊 = _問一(f"{身} {問('邊')}")
        得 = None if 邊 is None else _問一(f"{句({'邊': (邊, 邊單)})} {問(求)}")
    if 得 is None or 得 <= 0:
        raise 不懂('圖形答不出')
    return 得

def _顯單(u: tuple) -> str:
    if u[0] == '件':
        return u[1] if u[1].endswith('s') else u[1] + 's'
    return {1: '', 2: 'square ', 3: 'cubic '}[u[2]] + _全名(u)

def _全名(u: tuple) -> str:
    import 單位換算
    w = u[1]
    x = 單位換算.單位(w)
    名 = next((n for n in (x.english if x else ()) if len(n) > 2), w) if x else w
    return {'foot': 'feet', 'inch': 'inches'}.get(名, 名 if 名.endswith('s') or 名 == 'feet' else 名 + 's')

def _分值(文: str) -> F:
    import 每句出事實 as M
    f = M._分值(文.strip().lower())
    if f is None or not 0 < f <= 1:
        raise 不懂('分數')
    return f

def _可物(文: str, 可=()) -> str:
    if any((w in _表['不是物'] and w not in 可 for w in (文 or '').lower().split())):
        raise 不懂(f'物裡有 {文}')
    return 文 or ''

def _流(文: str) -> tuple:
    m = re.fullmatch(f"(?i)({_表['片']['數']}) ({_表['片']['容']})(?: of [a-z]+)? (?:per|a|an|each|every) ({_表['片']['時']})", 文)
    return (F(m[1]), _單位(m[2]), _單位(m[3]))

def _記句(種: str, m, 題: _題, 句: str):
    d = m.groupdict()
    圖名 = _群(m, '圖', '圖二', '圖三')
    if 種 == '數邊':
        g = 題.名(圖名) if 圖名 else 題.唯一()
        if g['形'] != '正方形' or not 1 < int(d['k']) <= 4 or g['邊和'] or g['給']:
            raise 不懂('幾條邊的和')
        n, u = _量(d['量'])
        if u[0] != '長' or u[2] != 1:
            raise 不懂('量綱不合')
        g['邊和'] = (d['k'], (n, u))
    elif 種 == '有形':
        g = 題.名(圖名)
        if d.get('形'):
            形 = _表['形'][d['形'].lower()]
            if g['形'] not in (None, 形):
                raise 不懂('兩個形狀')
            g['形'] = 形
    elif 種 == '滿':
        題.記滿(題.名(圖名), F(0) if (d.get('空') or '').lower() == 'empty' else F(1) if d.get('空') else _分值(d['分']))
    elif 種 == '部分':
        if 圖名:
            題.名(圖名)
        題.唯一()
        題.部分.append((_分值(d['分']) if d.get('分') else None, _字們(_可物(re.sub('(?i)\\b(?:with|by)\\b', ' ', d['做']), {'path', 'border'})) - set(_表['虛字']), 句))
    elif 種 == '圖':
        g = 題.名(圖名) if 圖名 else 題.唯一()
        if d.get('性'):
            _性(d['性'], g)
        elif d.get('屬'):
            _題.給(g, _表['屬'][d['屬'].lower()] if d['屬'].lower() not in ('side', 'edge') else '邊', _量(d['量']))
        else:
            n, u = _量(d['量'])
            _題.給(g, '體積' if u[0] == '容' else _冪屬[u[2]], (n, u))
    elif 種 in ('價', '件價'):
        錢 = F(re.search(_表['片']['數'], d['錢'])[0])
        做 = ' '.join((_可物(re.sub('(?i)\\b(?:of|the|to|for)\\b', ' ', d[k])) for k in ('做', '做二') if d.get(k)))
        題.率們.append((錢, ('錢', 'dollar', 1), F(d.get('底') or 1), _單位(d['單'] if 種 == '價' else d['做']), 句))
        題.價字 |= _字們(做)
        題.價們.append((_字們(做) - set(_表['虛字']), 題.率們[-1], bool(re.search(_式('圍'), 句))))
        if re.search(_式('圍'), 句):
            題.繞 = True
    elif 種 == '速':
        if d.get('路'):
            if not any(((p := 式.fullmatch(d['路'].strip())) for 式 in _式('繞'))):
                raise 不懂('走的不是一圈')
            if p.groupdict().get('圖'):
                題.名(p['圖'])
            題.繞 = True
        _可物(d['誰'])
        題.率們.append((F(d['數']), _單位(d['單']), F(1), _單位(d['時']), 句))
    elif 種 in ('鋪', '裝'):
        if 圖名:
            題.名(圖名)
        if d['做'].lower() != 'box':
            _可物(d['做'])
        題.率們.append((F(d['數']), _單位(d['單']), F(1), ('件', _單數(d['做'].lower()), 1), 句))
    elif 種 == '工':
        _可物(d['誰'])
        題.率們.append((F(d['數']), _單位(d['單']), F(1), _單位(d['時']), 句))
        題.價字 |= {_幹(d['做'].lower())}
    elif 種 == '磚':
        if 題.磚:
            raise 不懂('兩種磚')
        g = 題.名(re.sub('(?i)(?:each|every|one|1) ', '', d['圖']), 新=True)
        if d.get('形'):
            g['形'] = _表['形'][_單數(d['形'].lower())]
        if g['形'] not in ('正方形', '長方形') or not g['頭'] or d['圖'].lower().split()[0] == 'one' or any((g['頭'] == x['頭'] for x in 題.圖們)):
            raise 不懂('磚的形狀')
        _性(d['性'], g)
        if d.get('蓋'):
            題.名(d['蓋'])
        題.磚 = g
    elif 種 == '倒':
        題.率們.append((F(d['數']), _單位(d['單']), F(1), ('件', _單數(d['做'].lower()), 1), 句))
        題.倒 = _單數(d['做'].lower())
    elif 種 == '倒空':
        題.倒 = _單數(d['做'].lower())
    elif 種 in ('入', '出', '入出', '出入'):
        if 圖名:
            題.名(圖名)
        if d.get('液'):
            _可物(d['液'])
        for 向, 文 in zip({'入': (1,), '出': (-1,), '入出': (1, -1), '出入': (-1, 1)}[種], (d['率'], d.get('率二'))):
            題.流們.append((向, *_流(文)))
    elif 種 == '折':
        題.折.append(F(d['百']) / 100)
_飾句 = re.compile('(?i)(?P<圖>(?:an?|the) (?:(?!of\\b)[a-z0-9-]+ ){0,4}?[a-z]+),? (?P<連>with|whose|that has|which has|having|that is|which is|measuring|that covers|which covers|covering|that measures|of(?= \\d)|(?=\\d)) ?(?P<性>.*?\\d.*?)(?P<後>,? (?:is|are|will) .+)?$')

def _讀句(句: str, 題: _題):
    import copy
    候, 因 = ([], None)
    for 種, 式 in _式('句型'):
        if (m := 式.fullmatch(句)):
            試 = copy.deepcopy(題)
            try:
                _記句(種, m, 試, 句)
                候.append(試)
                break
            except 不懂 as e:
                因 = e
    for 起 in [] if 候 else re.finditer('(?i)\\b(?:an?|the) ', 句):
        m = _飾句.fullmatch(句, 起.start())
        if not m:
            continue
        前 = 句[:起.start()] + m['圖']
        主 = 前 + (re.sub('^,', '', m['後']) if m['後'] else '')
        試 = copy.deepcopy(題)
        try:
            if m['後'] or 起.start():
                _讀句(主, 試)
            g = 試.名(re.sub('(?i)^an? ', 'the ', m['圖']))
            _性(m['性'], g)
        except 不懂 as e:
            因 = 因 or e
            continue
        候.append(試)
        break
    for m in [] if 候 else re.finditer('(?i),? (?:but|and|while)(?: also| then)? ', 句):
        試 = copy.deepcopy(題)
        try:
            _讀句(句[:m.start()], 試)
            後 = 句[m.end():]
            if re.match('(?i)(?:is|has|loses|gains|holds|can hold|receives|leaks|drains|measures|covers) ', 後):
                if not re.match('(?i)it\\b', 句) and (試.唯一()['頭'] or '') not in _字們(句[:m.start()]) | {_單數(w) for w in re.findall('[a-z]+', 句[:m.start()].lower())}:
                    continue
                後 = 'it ' + 後
            _讀句(後, 試)
            候.append(試)
            break
        except 不懂:
            continue
    if not 候:
        raise 因 or 不懂(f'讀不懂：{句}')
    題.__dict__.update(候[0].__dict__)

def _圖量(題: _題, 單: tuple, 要: dict) -> F:
    g = 題.唯一()
    if 單[0] == '容' or 單[2] == 3:
        全 = _圖答(g, '體積', 單)
        if 要['液'] == '滿':
            if g['滿'] is None or g['滿'] == 1:
                raise 不懂('現在裝多滿沒說')
            return 全 * (1 - g['滿'])
        if 要['液'] == '空':
            if not g['滿']:
                raise 不懂('現在裝多滿沒說')
            return 全 * g['滿']
        raise 不懂('體積要做什麼沒說')
    if g['滿'] is not None or 要['液']:
        raise 不懂('裝多滿沒用到')
    if 單[2] == 1:
        if not (題.繞 or 要['繞']) or 題.部分:
            raise 不懂('不知道是不是一圈')
        return _圖答(g, '周長', 單)
    if g['形'] in ('正方體', '長方體') or ('高' in g['給'] and g['頭'] not in _表['平面物']) or ('高' in g['給'] and set(g['給']) not in ({'長', '高'}, {'寬', '高'})):
        raise 不懂('立體的哪個面積沒說')
    值 = _圖答(g, '面積', 單)
    return 值 * _哪部分(題, 要) if 題.部分 else 值

def _哪部分(題: _題, 要: dict) -> F:
    餘們 = [x for x in 題.部分 if x[0] is None]
    if len(題.部分) - len(餘們) != 1 or len(餘們) > 1:
        raise 不懂('好幾塊')
    f, 做, _ = next((x for x in 題.部分 if x[0] is not None))
    if 餘們:
        說 = 要['字'] if 要['塗'] else 題.價字
        中 = [x for x in 題.部分 if x[1] & 說]
        if len(中) != 1:
            raise 不懂('標價的不知道是哪一塊')
        f, 做 = (1 - f if 中[0][0] is None else f, 中[0][1])
    題.部分 = []
    說 = 要['字'] if 要['塗'] else 題.價字
    if not 做 & 說 or (要['塗'] and (not 說 - set(_表['虛字']) <= 做)):
        raise 不懂('標價的不是那一塊')
    if 要['全']:
        raise 不懂('問的是整塊')
    return f

def _求(單: tuple, 率們: list, 題: _題, 要: dict, 末=None) -> F:
    if not 率們:
        return (末 or _圖量)(題, 單, 要)
    得 = []
    for i, (a, 甲, b, 乙, _) in enumerate(率們):
        for 此, 彼, 比 in ((甲, 乙, a / b), (乙, 甲, b / a)):
            if (k := _倍(此, 單)) is None:
                continue
            另 = _求(彼, 率們[:i] + 率們[i + 1:], 題, 要, 末)
            if 彼[0] == '件' and 另.denominator != 1:
                raise 不懂('件數不是整數')
            得.append(另 * 比 * k)
    if len(得) != 1:
        raise 不懂('接不起來')
    return 得[0]

def _合流(題: _題, 向: int):
    if not 題.流們:
        return
    _, _, 容, 時 = 題.流們[0]
    淨 = F(0)
    for s, n, u, t in 題.流們:
        a, b = (_倍(u, 容), _倍(t, 時))
        if a is None or b is None:
            raise 不懂('流量單位不同')
        淨 += s * n * a / b
    if 淨 * 向 <= 0:
        raise 不懂('淨流量方向不對')
    題.率們.append((abs(淨), 容, F(1), 時, '淨流量'))
    題.流們 = []

def _問(句: str, 題: _題) -> tuple:
    if (m := re.fullmatch('(?i)if (.+?), ((?:how|what) .+)', 句)):
        題.字 |= _字們(m[1])
        _讀句(m[1], 題)
        句 = m[2]
    if (m := re.fullmatch('(?i)((?:walk|runn?|jogg?|cycl|rid|mov|travell?)ing) (.+?), (how .+)', 句)):
        _讀句(f'someone {_幹(m[1].lower())}s {m[2]}', 題)
        句 = m[3]
    if not 題.圖們 and (m := re.fullmatch('(?i)(?P<前>.+ )(?P<圖>an? (?:(?!of\\b)[a-z0-9-]+ ){0,4}?[a-z]+) (?:with|that has|having|measuring|whose|that covers|covering|of(?= \\d)) (?P<性>.*\\d.*)', 句)):
        _性(m['性'], 題.名(m['圖']))
        句 = m['前'] + re.sub('(?i)^an? ', 'the ', m['圖'])
    for 種, 式 in _式('問型'):
        if (m := 式.fullmatch(句)):
            break
    else:
        raise 不懂('問句')
    d = m.groupdict()
    if (圖名 := _群(m, '圖', '圖二', '圖問')):
        if 種 == '屬面' and 圖名.lower() in ('the sides', 'the four sides'):
            題.唯一()
        elif not re.fullmatch('(?i)(?:the|its) (?:(?:entire|whole|total) )?(?:area|surface)', 圖名):
            題.名(圖名)
    要 = {'繞': False, '液': None, '字': set(), '塗': False, '全': bool(re.search('\\b(?:entire|whole)\\b', 句))}
    if 題.磚:
        u = ('長', next(iter(題.磚['給'].values()))[1][1], 2)
        題.率們.append((_圖答(題.磚, '面積', u), u, F(1), ('件', 題.磚['頭'], 1), '磚'))
    if 題.折 and (種 != '錢' or len(題.折) != 1):
        raise 不懂('折扣沒用到')
    if 種 == '現':
        g = 題.唯一()
        if 題.率們 or 題.流們 or 題.倒 or 題.部分 or (g['滿'] is None):
            raise 不懂('裝多滿沒說')
        return (_圖答(g, '體積', _單位(d['單'])) * g['滿'], '體積×裝多滿', _顯單(_單位(d['單'])))
    if 種 in ('屬', '屬面', '屬周', '屬體', '塗'):
        if 題.率們 or 題.流們 or 題.倒:
            raise 不懂('有率沒用到')
        求 = {'屬面': '面積', '屬周': '周長', '屬體': '體積', '塗': '面積'}.get(種) or _表['屬'][d['屬'].lower()]
        g = 題.唯一()
        if g['滿'] is not None or bool(題.部分) != (種 == '塗'):
            raise 不懂('裝多滿／部分沒用到')
        if g['形'] in ('正方體', '長方體') and 求 == '面積':
            raise 不懂('立體的哪個面積沒說')
        基 = next(iter([*g['給'].values(), *([g['邊和'][1]] if g['邊和'] else [])]), None)
        if 基 is None:
            raise 不懂('圖形沒有數')
        單 = _單位(d['單']) if d.get('單') else ('長', 基[1][1], _屬冪.get(求, 1)) if 基[1][0] == '長' else 基[1]
        if 單[0] == '容' and 求 != '體積' or (單[0] == '長' and 單[2] != _屬冪.get(求, 1)):
            raise 不懂('問的量跟單位對不上')
        if not d.get('單') and len({v[1][1] for v in g['給'].values()}) > 1:
            raise 不懂('兩種單位，沒說用哪個')
        要['塗'], 要['字'] = (種 == '塗', _字們(d.get('做')))
        值 = _圖答(g, 求, 單)
        if 種 == '塗':
            值 *= _哪部分(題, 要)
        return (值, f'{求}', _顯單(單))
    倍 = F(1)
    if 種 == '圈':
        圈 = (d.get('圈') or d.get('次') or '1').lower().split()[0]
        倍 = F({'one': 1, 'a': 1, 'once': 1, 'twice': 2}.get(圈) or int(圈))
        要['繞'] = True
        的 = '時'
    elif 種 == '工':
        if _幹(d['做'].lower()) not in 題.價字:
            raise 不懂('問的不是那件工')
        的 = '時'
    elif 種 in ('滿', '空'):
        要['液'], 的 = (種, '時')
        _合流(題, 1 if 種 == '滿' else -1)
    elif 種 in ('件', '滿瓶'):
        的 = ('件', _單數(d['做'].lower()), 1)
        if 種 == '滿瓶' and (not 題.倒):
            raise 不懂('沒說倒進瓶子')
    else:
        的 = ('錢', 'dollar', 1)
        if len(題.價們) > 1 and len({x[1][3][0] for x in 題.價們}) == 1:
            問字 = _字們(句)
            中 = [x for x in 題.價們 if x[0] & 問字]
            if len(中) != 1 or 題.折 or 題.部分:
                raise 不懂('兩個價錢')
            題.率們 = [r for r in 題.率們 if r is 中[0][1] or all((r is not x[1] for x in 題.價們))]
            題.價字, 題.繞 = (set(中[0][0]), 中[0][2])
        字 = _字們(句)
        身 = 題.字 | set(_表['問白名單']) | {w for g in 題.圖們 for w in _字們(g['名'])}
        問物 = _字們(_群(m, '做')) - set(_表['問白名單']) - set(_表['虛字'])
        if not 問物 <= 身:
            raise 不懂('問的東西題裡沒說')
        名 = {w for g in 題.圖們 for w in _字們(g['名'])}
        if 問物 - 名 - 題.價字 - {w for x in 題.部分 for w in x[1]}:
            raise 不懂('問的不是標價的東西')
        要['繞'] = bool(_式('圍').search(句))
        del 字
    if 題.流們:
        raise 不懂('流量沒用到')
    if 題.倒:
        if 要['液'] or not isinstance(的, tuple) or 的[1] != 題.倒:
            raise 不懂('倒掉的水沒用到')
        要['液'] = '空'
    if 的 == '時':
        時們 = [x for r in 題.率們 for x in (r[1], r[3]) if x[0] == '時']
        if not 時們:
            raise 不懂('沒有每單位時間')
        的 = _單位(d['時']) if d.get('時') else 時們[0]
    if not 題.率們:
        raise 不懂('沒有率')
    值 = _求(的, 題.率們, 題, 要) * 倍
    if 題.部分:
        raise 不懂('部分沒用到')
    用 = '、'.join((f'{_寫數(a)} {甲[1]} 配 {_寫數(b)} {乙[1]}' for a, 甲, b, 乙, _ in 題.率們))
    if 題.折:
        值 *= 1 - 題.折[0]
    if 的[0] == '件' and 值.denominator != 1:
        if 種 != '滿瓶':
            raise 不懂('件數不是整數，題目沒說怎麼進位')
        值 = F(值.numerator // 值.denominator)
    return (值, f'{的[1]}（{用}）', _顯單(的))

def _整理(題: str) -> list[str]:
    import 單位換算
    import 題文正規
    數詞 = {'two': '2', 'three': '3', 'four': '4', 'five': '5', 'six': '6'}
    題 = 單位換算.速率全名(題)
    句們 = [s.strip() for s in 題文正規.切句(題)]
    出 = []
    for s in 句們:
        s = re.sub('[’`]', "'", s)
        s = re.sub('(?i)\\b(two|three|four|five|six)\\b(?=(?: equal)? (?:sides|edges|laps|times|of\\b))', lambda m: 數詞[m[1].lower()], s)
        s = re.sub('(?i)\\b(?:exactly|also)\\s+', '', s)
        出.append(re.sub('\\s+', ' ', s))
    return 出

def 讀(題文: str) -> tuple:
    句們 = _整理(題文)
    if 句們 and (m := re.fullmatch('(?i)(?:find|calculate|determine|compute|work out) ((?:the|its) .+?)\\.?', 句們[-1])):
        句們[-1] = f'What is {m[1]}?'
    if not 句們 or not 句們[-1].endswith('?') or any((s.endswith('?') for s in 句們[:-1])):
        raise 不懂('不是一個問句')
    題 = _題()
    for s in 句們[:-1]:
        s = s.rstrip('.! ')
        題.字 |= _字們(s)
        _讀句(s, 題)
    return _問(句們[-1].rstrip('? '), 題)

def 接(題文: str) -> dict | None:
    import 共用線
    if _問中:
        return None
    try:
        值, 說, 單 = 讀(題文)
    except 不懂:
        return None
    if 值 <= 0:
        return None
    return dict(共用線._成({}, 值, '圖量', f'圖形的量用單位接到 {說}'), 量單位=單)

def main(a):
    try:
        print(讀(' '.join(a)))
    except 不懂 as e:
        print('不接：', e)
if __name__ == '__main__':
    import sys
    main(sys.argv[1:])
