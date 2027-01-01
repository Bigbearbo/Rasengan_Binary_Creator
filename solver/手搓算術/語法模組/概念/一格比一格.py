# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import 數詞
import 螺旋語 as 語
import 補空格
from 事實種類 import 分不清, 題目沒說
from .試算_連乘 import 不乘
_n, _兩種合計 = ('\\d+(?:,\\d{3})*(?:\\.\\d+)?', re.compile('\\d+ [a-z]+ and [a-z ]+ (?:combined|altogether|together|in total|in all)\\b'))
_量詞 = '(?P<詞>many|much|long|far|tall|high|heavy|old|big|large|expensive)'

@lru_cache(None)
def _表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}

def 量什麼(動們) -> str:
    們 = {k for w in 動們 for k, 字 in _表().items() if k.startswith('量') and _根(w) in 字}
    return 們.pop() if len(們) == 1 else ''

@lru_cache(None)
def _小字() -> frozenset:
    from 讀者寫行 import 字表
    return frozenset({*字表()['虛字'], *(w for w in 字表()['代名詞'] if w.isascii()), *_表()['只說是量'], 'i', 'we', 'you', 'my', 'our', 'your', 'dollar', 's'} - {'next', 'last', 'later'})

@lru_cache(None)
def _根(w: str) -> str:
    from 一群分幾種 import _單
    from 詞網帳 import wn
    from .一列數 import _原形
    根 = _原形(w)
    if 根 != w and any((l.name() == w for s in wn.synsets(w, 'n') for l in s.lemmas())):
        根 = w
    return 根 if 根 != w else _單(w)

def _名(段: str) -> frozenset:
    段 = re.sub('(?i)\\bthis (?=(?:day|week|month|year|morning|afternoon|evening)\\b)', 'thisone ', 段.replace("'s", ' '))
    return frozenset((r for w in re.findall('[a-z]+', 段.lower()) if w not in _小字() and (r := _根(w)) not in _小字()))

@lru_cache(None)
def _倍式() -> str:
    字 = '|'.join(數詞.倍數詞)
    分 = '|'.join((w for w in 數詞.分母值 if w not in 數詞.倍數詞))
    個 = '|'.join(數詞.個)
    的數 = 'the (?:number|amount|price|cost|weight|height|length|size)(?: of)?'
    再 = '(?:(?P<再物>(?: (?!as\\b|again\\b|and\\b|or\\b|but\\b|in\\b|on\\b|at\\b|to\\b|for\\b|with\\b|from\\b)[a-z]+){0,2}) (?P<再>again))?'
    return f'(?:(?P<多少>{_n})(?: (?P<差單>(?!more|fewer|less)[a-z]+))? (?P<向>more|fewer|less)(?: (?P<差物>(?!than)[a-z]+))? than |(?P<加>{_n}) plus )?(?P<倍>{字}|(?:an?|one) (?:{分})|(?:{_n}|{個}) times) (?:(?:as {_量詞}|(?P<那麼>(?:that|this) (?:many|much|long|far|number|amount)(?: of [a-z]+)?)){再}|(?P<的數>{的數}))\\b'

class _格:
    份, 誰的 = (1, '')
    量 = ''
    來 = ''
    大家 = frozenset()

    def __init__(self, 名, 值, 物, 句, 一個, 動=frozenset(), 主=''):
        self.名, self.值, self.物, self.句, self.一個, self.動, self.主 = (名, 值, 物, 句, 一個, 動, 主)

def _找比(比: str, 格們: list, 近物: frozenset):
    if re.search('\\band\\b', 比):
        if not re.search('\\b(?:together|combined|altogether)\\b', 比) or len((段 := re.split(',? and |, ', 比))) != 2:
            raise 不乘('跟兩個一起比，沒說是不是加起來')
        甲, 乙 = (_找(_名(x), 格們, 近物) for x in 段)
        if 甲 is 乙:
            raise 不乘('兩個是同一個')
        return _格(甲.名 & 乙.名, 甲.值 + 乙.值, 甲.物, 甲.句, False)
    比 = re.sub('(?i)\\b(?:at first|to begin with|(?:in|at) the (?:beginning|start))\\b', ' ', 比)
    早 = {'before', 'already', 'now', 'currently', 'originally', 'initially'}
    return _找(_名(比) - 早 or 近物, 格們, 近物)

def _找(名: frozenset, 格們: list, 近物: frozenset=frozenset()):
    if not 名:
        raise 不乘('沒說是哪一個量')
    有 = [g for g in 格們 if 名 <= g.名 and (g.大家 <= 名 or not g.大家 & 名)]
    if len(有) > 1 and 近物 and (近 := [g for g in 有 if 近物 <= g.名]):
        有 = 近
    if len(有) > 1 and 近物 and (len({g.句 for g in 有}) == 1) and all((近物 <= g.名 and g.值 is not None for g in 有)):
        return _格(frozenset.intersection(*(g.名 for g in 有)), sum((g.值 for g in 有)), 有[0].物, 有[0].句, False, 有[0].動, 有[0].主)
    if len(有) != 1:
        raise 不乘('對到好幾個量' if 有 else '說的那個量前面沒有')
    if 有[0].值 is None:
        raise 不乘('說的那一句沒讀懂')
    return 有[0]

def _說一個(文: str, 誰: str) -> bool:
    return bool(誰) and bool(re.search(f'(?i)\\b(?:an?|each|one|every|1) (?:[a-z]+ )?{誰}\\b', 文))

def _說數(句: str, k: int) -> list:
    import 基本
    行 = 基本.讀(句)
    詞們, 動們 = ({d['號']: d for d in 語.取欄(行, '詞')}, [d['原形'] for d in 語.取欄(行, '動')])
    數們 = sorted((d for d in 語.取欄(行, '數') if d['怎麼跟'] in ('幾個', '省略') and d['原字'].lower() not in 數詞.冠 and d['位'] and d['值'][:1].isdigit()), key=lambda d: int(d['位']))
    if any((d['原字'][:1].isdigit() for d in 數們)):
        數們 = [d for d in 數們 if not (d['原字'].lower() == 'one' and (句[:int(d['位'])].rstrip().lower().split() or [''])[-1] in ('on', 'in', 'at', 'for', 'during'))]
    if len(數們) != sum((c.isdigit() and (i == 0 or 句[i - 1] not in '0123456789.,/') for i, c in enumerate(句))):
        raise 不乘('有數不是說幾個')
    if len(數們) == 2 and 句.rstrip(' .').endswith(' each'):
        跟 = 詞們.get(數們[1]['跟'], {})
        一 = _格(_名(句), F(數們[1]['值']), '錢' if 跟.get('型別') == '錢' else _根(句[int(數們[1]['位']) + len(數們[1]['原字']):].split()[0].lower()), k, True, frozenset(), 句.split()[0])
        一.誰的 = _根(詞們.get(數們[0]['跟'], {}).get('原字', '').lower())
        一.份, 一.量 = (int(數們[0]['值']) if 數們[0]['值'].isdigit() else 1, 量什麼(動們))
        return [一]
    做的 = {d['號'] for d in 語.取欄(行, '動')}
    大家 = max((frozenset((_根(詞們[r['誰']]['原字'].lower()) for r in 語.取欄(行, '角') if r['號'] in 做的 and r['角色'] == 角 and (詞們.get(r['誰'], {}).get('型別') == '人'))) for 角 in ('主', '到')), key=len)
    出 = []
    for i, d in enumerate(數們):
        迄 = int(d['位']) + len(d['原字'])
        尾 = 句[迄:int(數們[i + 1]['位']) if i + 1 < len(數們) else len(句)]
        前 = 句[:int(數們[0]['位'])]
        跟 = 詞們.get(d['跟'], {})
        錢 = 跟.get('型別') == '錢'
        if i + 1 < len(數們) and 尾.split()[-1:] != ['and'] and (not 尾.rstrip().endswith(',')):
            raise 不乘('一句好幾個數，不是並排的')
        物 = '錢' if 錢 else _根(跟['原字'].lower()) if 跟.get('原字') else _根((尾.split() or [''])[0].strip('.,').lower())
        出.append(_格(_名(前 + ' ' + 尾), F(d['值']), 物, k, 錢 or any((x['原字'].lower() in ('a', 'an', 'one') for x in 語.取欄(行, '數'))), frozenset((_根(x['原形'].lower()) for x in 語.取欄(行, '動'))) - _小字(), 句.split()[0]))
    if len(出) == 1 and (排 := next((x['號們'].split('、') for x in 語.取欄(行, '並列') if len({詞們[h]['原形'] for h in x['號們'].split('、') if h in 詞們}) == 1), [])) and (len((種們 := (frozenset((_根(x['修'].lower()) for x in 語.取欄(行, '修') if x['號'] in 排)) - _小字()))) > 1):
        大家 = 種們
    for g in 出:
        g.量 = 量什麼(動們)
        g.大家 = 大家 if len(大家) > 1 and (not 句.rstrip(' .').endswith(' each')) and (' each ' not in 句) else frozenset()
    return 出

def _拆倍(句: str) -> tuple:
    們 = list(re.finditer(_倍式(), 句, re.I))
    前, 末 = (句[:們[0].start()], 句[們[-1].end():].strip(' .'))
    比, 段們 = (None, [])
    if 們[-1]['的數']:
        比, 末 = (末, '')
    elif (m := re.search('(?:^| )as (?P<比>.+)$', 末)):
        比, 末 = (m['比'], re.sub('(?:^| )as .+$', '', 末))
    for i, m in enumerate(們):
        段 = 句[m.end():們[i + 1].start()] if i + 1 < len(們) else 末
        if m['再物']:
            段 = f"{m['再物'].strip()} {段}"
        段們.append((m, re.sub('(?:,? and|,)\\s*$', '', 段).strip()))
    if any((re.search(f'(?<![\\w.]){_n}', x) for x in (前, 比 or '', *(d for _, d in 段們)))):
        raise 不乘('幾倍的句子還有別的數')
    if re.search('\\b(?:more|fewer|less|than|if)\\b', 前 + ' ' + (比 or '')):
        raise 不乘('幾倍的句子還在比別的')
    return (前, 段們, 比)

def _倍差(m) -> tuple:
    w = m['倍'].lower()
    詞 = w.split()
    倍 = F(數詞.倍數詞[w]) if w in 數詞.倍數詞 else F(數詞.個.get(詞[0], 1), 數詞.分母值[詞[1]]) if len(詞) == 2 and 詞[1] in 數詞.分母值 else F(數詞.個[詞[0]]) if len(詞) == 2 and 詞[0] in 數詞.個 else F(詞[0].replace(',', ''))
    if m['再']:
        倍 += 1
    if m['加']:
        return (倍, F(m['加'].replace(',', '')))
    return (倍, F(m['多少'].replace(',', '')) * (1 if m['向'].lower() == 'more' else -1) if m['多少'] else F(0))

def _怎麼來(倍差: tuple) -> str:
    return f'，跟那一格差 {倍差[0]}*' + (f"、{('加' if 倍差[1] > 0 else '減')} {abs(倍差[1])}" if 倍差[1] else '')

def _沒變過(比字: str, 比: _格, 格們: list, k: int) -> None:
    if 比.動 & _名(比字) or re.search('(?i)\\b(?:at first|to begin with|(?:in|at) the (?:beginning|start)|before|originally|initially)\\b', 比字):
        return
    for g in 格們:
        if 比.句 < g.句 < k and g.值 is not None and g.主 and (g.物 == 比.物) and (_根(g.主.lower()) in 比.名 or g.主.lower() in ('he', 'she', 'it', 'they', 'then', 'later')):
            raise 不乘('比的那個量中間變過')

def _做的不一樣(句: str, 前: str, 比字: str, 比: _格) -> bool:
    from 基本.查 import 動作類
    from 文法部件 import 動向
    向 = lambda 動們: {x for w in 動們 if (x := ('得' if 動作類(w) == '拿到' else 動向(w))) in ('得', '失')}
    import 接基本行
    甲, 乙 = (向((d['原形'] for d in 語.取欄(接基本行.基本行(句), '動') if d['位'] and int(d['位']) < len(前))), 向(比.動))
    return len(甲) == len(乙) == 1 and 甲 != 乙 and (not 比.動 & _名(比字))

def _說倍(句: str, k: int, 格們: list) -> list:
    前, 段們, 全比 = _拆倍(句)
    新 = []
    for m, 段 in 段們:
        段名, 倍差 = (_名(段), _倍差(m))
        名 = _名(前) | 段名
        if re.match('(?i)there (?:is|are|was|were)\\b', 前) and (處 := re.search('\\b(?:in|on|at) (?:the|a|an) [a-z ]+$', 全比 or '')):
            名 |= _名(處[0])
        if {'least', 'most', 'about', 'nearly', 'almost', 'roughly', 'around'} & {*re.findall('[a-z]+', 前.lower())[-2:]}:
            raise 不乘(題目沒說('只說大約、至少幾倍，不是剛好'))
        if 全比:
            try:
                比 = _找比(全比, 格們, 段名 or frozenset((w for w in _名(前) if any((w in g.名 for g in 格們)))))
                if 比.份 > 1 and (not _說一個(全比, 比.誰的)):
                    raise 不乘(題目沒說('跟一個比還是跟全部比，沒說'))
                _沒變過(全比, 比, 格們, k)
                if m['詞'] in ('many', 'much') and _做的不一樣(句, 前, 全比, 比):
                    raise 不乘(題目沒說('比的那個人做的是另一件事，這件事做了幾個沒說'))
            except 不乘 as e:
                if str(e) != '說的那個量前面沒有' or re.search('\\band\\b', 全比):
                    raise
                自己 = _找(名, 格們)
                新.append((_格(_名(全比) | 段名 | ({自己.物} if 自己.物 and 自己.物 != '錢' and (not m['的數']) else set()), (自己.值 - 倍差[1]) / 倍差[0], 自己.物, k, bool(re.search('\\ban?\\b', 全比.lower()))), 自己, m, 段))
                新[-1][0].來 = _怎麼來(倍差)
                continue
        else:
            if not 格們 or ((m['詞'] == 'many' or (m['那麼'] or '').endswith('many')) and 段名 and (not 段名 & 格們[-1].名)):
                raise 不乘('沒說是哪個的幾倍')
            比 = 格們[-1]
            if 比.值 is None or 比.句 not in (k, k - 1):
                raise 不乘('前一句沒說多少')
            if not m['那麼'] and len(格們) > 1 and ((另 := 格們[-2]).句 != 比.句) and (另.物 == 比.物) and (len(另.名 - 比.名) == len(比.名 - 另.名) == 1):
                raise 不乘(題目沒說('沒說是跟誰比'))
            if m['那麼'] and m['那麼'].endswith(('number', 'many')) and (len((上 := [g for g in 格們 if g.句 == 比.句])) > 1):
                if m['那麼'].endswith('many') and (not (段名 and (not 段名 & {g.物 for g in 上}))):
                    raise 不乘(題目沒說('那麼多說的是哪一種，沒說'))
                比 = _格(frozenset.intersection(*(g.名 for g in 上)), sum((g.值 for g in 上)), '', 比.句, False)
        if (量 := 量什麼(前.split()[-1:])) and 比.量 and (量 != 比.量):
            raise 不乘(題目沒說('前面說的和幾倍說的不是同一種量'))
        if m['詞'] == 'many' and 全比 and 段名 and 比.物 and (比.物 not in 段名 | _名(全比)):
            raise 不乘('比的那個數說的是別種東西')
        if not 名 or (名 <= 比.名 and m['的數'] is None):
            raise 不乘('分不出是哪一個量')
        if 比.物 and 比.物 != '錢' and (m['詞'] != 'many' or not 段名):
            名 |= {比.物}
        新.append((_格(名, 比.值 * 倍差[0] + 倍差[1], 比.物, k, 比.一個 or bool(re.search('\\ban?\\b', (前 + 段).lower()))), 比, m, 段))
        新[-1][0].量, 新[-1][0].來 = (比.量 or 量, _怎麼來(倍差))
    return 新

def _讀(前們: list, 全要讀懂: bool) -> tuple:
    格們, 買, 等, 倍們 = ([], [], [], [])
    for k, 句 in enumerate(前們, 1):
        淨 = {*re.findall('[a-z]+', re.sub(_倍式(), ' ', 句, flags=re.I).lower())}
        斷 = 淨 & _表()['會打斷']
        每個一樣 = 斷 == {'each'} and 句.rstrip(' .').endswith(' each') and any((re.search(_倍式(), x, re.I) for x in 前們[k:]))
        if 每個一樣:
            斷 = set()
        if 斷 and 全要讀懂:
            raise 不乘(f'有「{sorted(斷)[0]}」，可能不是單純的幾倍')
        if re.search(_倍式(), 句, re.I):
            try:
                新 = _說倍(句, k, 格們)
            except 不乘:
                if 等 or _拆倍(句)[2] is None:
                    raise
                等 = [(句, k)]
                continue
            格們 += [x[0] for x in 新]
            倍們.append((k, 新))
            continue
        if 全要讀懂 and any(('$' in x or 'dollar' in x for x in 前們)) and (m := re.fullmatch(f'(?P<主>.+?) (?P<動>[a-z]+) (?P<單>(?:{_n} [a-z ]+?)(?:(?:, | and |, and ){_n} [a-z ]+?)*)\\.', 句)) and (_根(m['動']) in _表()['買']):
            買 += [(_名(m['主']), _名(x[2]), int(x[1])) for x in re.finditer('(\\d+) ([a-z ]+?)(?=,| and |$)', m['單'])]
            continue
        try:
            if 斷 & {'more', 'fewer', 'less'}:
                raise 不乘('說的是差多少')
            說的 = _說數(句, k)
            if 每個一樣 and (not 說的[0].誰的):
                raise 不乘('有「each」，可能不是單純的幾倍')
            格們 += 說的
        except 不乘:
            if 全要讀懂:
                raise
            格們.append(_格(_名(句), None, '', k, False))
    for 句, k in 等:
        新 = _說倍(句, k, 格們)
        格們 += [x[0] for x in 新]
        倍們.append((k, 新))
    return (格們, 買, 倍們)

def _有幾個(前們: list, 格們: list) -> None:
    一個的 = [g for g in 格們 if g.一個 and g.份 == 1 and (g.值 is not None)]
    字 = frozenset().union(*(g.名 for g in 一個的))
    for h in 格們:
        對 = [g for g in 一個的 if h.值 is not None and h.物 and (h.物 != g.物) and (h.句 != g.句) and (h.物 in g.名) and (h.名 & 字 <= g.名) and _說一個(前們[g.句 - 1], h.物)]
        for g in 對:
            再說 = g.誰的 == h.物
            g.誰的, g.份 = (h.物, int(h.值) if len(對) == 1 and (not 再說) and (h.值.denominator == 1) else 0)

def _也算(名: frozenset, g) -> bool:
    from 大類小類 import 是一種
    少 = {*名} - {*g.名}
    return len(少) == 1 and bool(g.物) and 是一種(g.物, next(iter(少)))

def _問(問: str, 格們: list, 買: list, 身: list=()):
    字們 = {x for w in re.findall('[a-z]+', 問.lower()) for x in (w, _根(w))}
    if not re.match('(?i)(?:how|what)\\b', 問):
        raise 不乘('不是問多少')
    if re.match('(?i)how many (?:times|more|fewer)\\b|how much (?:more|less)\\b', 問):
        raise 不乘('問差多少、幾倍，歸別支')
    合 = bool(字們 & _表()['合起來'])
    名 = _名(re.sub('(?i)^how (?:long|far|tall|high|heavy|old|big|large|expensive)\\b', 'how', 問))
    數們 = [(int(m[1]), _根(m[2])) for m in re.finditer('(?<![\\w.$])(\\d+) (?:[a-z]+ ){0,1}?([a-z]+)\\b', 問.lower())]
    if len((人 := {w for w in re.findall('\\b[A-Z][a-z]+', ' '.join([*身, 問])) if w not in ('He', 'She', 'His', 'Her', 'They', 'It') and 補空格._性別(w)})) == 1 and (not any((_根(w.lower()) in g.名 for w in 人 for g in 格們 if 名 - {_根(w.lower())} <= g.名))):
        名 -= {_根(w.lower()) for w in 人}
    if any((g.份 == 0 for g in 格們)) and (not all((_說一個(問, g.誰的) for g in 格們 if g.份 == 0))) and (not 數們):
        raise 不乘(題目沒說('那幾個裡面各有幾個，沒說'))
    問錢 = bool(re.match('(?i)how much|what is the (?:total )?(?:cost|price)', 問)) and any((g.物 == '錢' for g in 格們))
    可 = [g for g in 格們 if (g.物 == '錢') == 問錢]
    if 買:
        if not 問錢 or len({主 for 主, _, _ in 買}) != 1 or (not 名 - _表()['付'] <= 買[0][0] | frozenset().union(*(x for _, x, _ in 買))) or 數們:
            raise 不乘('買了幾個，問的不是付多少')
        return (sum((n * _找(x, 可).值 for _, x, n in 買)), '買的加起來', True)
    名 -= {'pay', 'spend'} if 問錢 else set()
    群 = [(n, w) for n, w in 數們 if n >= 2 and sum((w in g.名 for g in 可)) == n]
    if len(群) == 1 and len(數們) == 1:
        w = 群[0][1]
        選 = [g for g in 可 if w in g.名]
        if len(選) != len(可) and (not all((名 <= g.名 | {w} for g in 選))) or not 名 <= frozenset().union(*(g.名 for g in 選)) | {w}:
            raise 不乘('問句有字不是每一格都有')
        return (sum((g.值 * g.份 for g in 選)), '那幾格加起來', True)
    幾項 = 1 + len(re.findall(',? and |, (?!and\\b)', 問.split(' if ')[0]))
    if 幾項 == 1:
        對 = [g for g in 可 if 名 <= g.名]
        if 合 and (not 數們):
            from 基本.查 import 字的用處
            對 = [g for g in 可 if (g in 對 or _也算(名, g)) and '叫種類的' not in 字的用處(str(g.物))]
            if len(對) < 2 or len(對) != len({g.名 for g in 對}):
                raise 不乘('合起來的是哪幾個不清楚')
            return (sum((g.值 * g.份 for g in 對)), '都加起來', True)
        g = _找(名, 可)
        if not 數們:
            if g.份 != 1 and (not _說一個(問, g.誰的)):
                return (g.值 * g.份, '每個一樣多，有好幾個', True)
            return (g.值, '那一格', False)
        if len(數們) == 1 and 數們[0][1] in g.名 and g.一個:
            return (g.值 * 數們[0][0], '一個的乘幾個', False)
        raise 不乘('問句的數不知道是什麼')
    中 = []
    for 組 in combinations(可, 幾項):
        各 = [frozenset((w for w in 名 if w in g.名 and sum((w in h.名 for h in 組)) == 1)) for g in 組]
        共 = frozenset((w for w in 名 if all((w in g.名 for g in 組))))
        if all(各) and 共.union(*各) == 名:
            中.append((組, 各))
    if len(中) != 1:
        raise 不乘('問的是哪幾個不清楚')
    組, 各 = 中[0]
    if 數們 and (len(數們) != 幾項 or not all((sum((w in x for _, w in 數們)) == 1 for x in 各)) or (not all((g.一個 for g in 組)))):
        raise 不乘('問句的數不知道是什麼')
    if 數們:
        return (sum((g.值 * next((n for n, w in 數們 if w in x)) for g, x in zip(組, 各))), '一個的乘幾個再加起來', True)
    return (sum((g.值 * (1 if _說一個(問, g.誰的) else g.份) for g in 組)), '那幾格加起來', True)

def _切開(題: str) -> tuple:
    if len(re.findall('(?i)\\bas (?:many|much)\\b[^.?]* as\\b', 題)) > 1 and re.search('(?i)\\b(?:now|then|after)\\b[^.?]*\\bas (?:many|much)\\b', 題):
        raise 不乘('加過以後又比一次')
    if re.search('(?i)\\bsome [a-z]+\\b[^?]*\\bnow\\b[^.?]*\\b(?:as (?:many|much)|the same (?:number|amount))\\b', 題):
        raise 不乘('動了幾個沒說')
    import 題文正規
    句們 = 題文正規.切句(_換數(題))
    if len(句們) < 2:
        raise 不乘('只有一句')
    *前們, 問 = 句們
    if (如 := re.match('(?i)if (.+?), ((?:how|what)\\b.+)', 問)):
        前們, 問 = ([*前們, 如[1][0].upper() + 如[1][1:] + '.'], 如[2][0].upper() + 如[2][1:])
    if not any((re.search(f'^.*\\b{動}\\b.*{_n} ', x) for x in 前們 for 動 in ('buys', 'bought', 'orders', 'ordered'))):
        問 = re.sub('^How much (?:will|does|did|would|must|should) .+? (?:pay|spend|have to pay|need to pay|cost) (?:for |on )?(?=\\d|an? |the |1 )(.+)\\?$', 'How much do \\1 cost?', 問)
    return ([y for x in 前們 for y in _拆半句(x)], 問)

def _拆半句(句: str) -> list:
    m = re.match(f"^(?P<頭>(?P<主>[^\\d$]*?)\\$?{_n}\\b.*),? (?:and|but|while|then) (?P<中>[^\\d$]*?)(?P<後>(?i:{_倍式().replace('?P<', '?P<_')}).*)$", 句)
    if not m or re.search(_倍式(), m['頭'], re.I) or ' as ' in m['主']:
        return [句]
    主, 中 = (m['主'], m['中'])
    if not 中.strip():
        中 = 主
    elif _像動作(中.strip().split()[0].lower()) and 主.strip():
        主詞 = []
        for w in 主.strip().split():
            if 主詞 and _像動作(w.lower()):
                break
            主詞.append(w)
        if 主詞 and (not _像動作(主詞[0].lower())):
            中 = f"{' '.join(主詞)} {中.strip()} "
    elif len(中.split()) <= 3 and re.match('(?:an?|the|[A-Z][a-z]+)\\b', 中) and (_根(主.split()[-1]) not in {_根(w) for w in 中.split()}) and (not _像動作(中.split()[-1])):
        中 = f'{中.strip()} {主.split()[-1]} ' if 主.split() else 中
    頭 = m['頭'].strip(' ,')
    if ', ' in 頭 and ' and ' not in 頭 and re.search(f', {_n} [a-z ]+$', 頭):
        頭 = ' and '.join(頭.rsplit(', ', 1))
    return [頭 + '.', 中[:1].upper() + 中[1:] + m['後']]

def _像動作(w: str) -> bool:
    import 詞形
    return w in ('is', 'are', 'was', 'were', 'has', 'had', 'have') or bool(re.search('(?:s|ed)$', w) and 詞形.動詞原形(w) not in (None, w)) or _根(w) in _表()['只說是量'] | _表()['付'] | _表()['買']

def _寫(v: F) -> str:
    return str(v) if v.denominator == 1 else f'{float(v):.10g}' if F(f'{float(v):.10g}') == v else ''

def 先換(題: str, 問一題=None) -> str:
    import 接基本行
    if 接基本行.中文題(題) or not re.search(_倍式(), _換數(題), re.I) or 答(題)[0] is not None:
        return ''
    try:
        if re.search('(?i)\\bhow old\\b[^?]*(?:\\bthen\\b|\\bwhen\\b[^?]*\\b(?:twice|half|times)\\b)', 題):
            return ''
        前們, 問 = _切開(題)
        _, _, 倍們 = _讀(前們, False)
        說過的 = [比 for _, 們 in 倍們 for 格, 比, _, _ in 們 if 比.值 > 0 and 比.句 != 格.句]
        新 = list(前們)
        for k, 們 in 倍們:
            句, 出 = (前們[k - 1], [])
            前, _, 全比 = _拆倍(句)
            if len({id(比) for _, 比, _, _ in 們}) and any((比.值 is None or 格.值 <= 0 or _兩種合計.search(前們[比.句 - 1]) for 格, 比, _, _ in 們)):
                return ''
            for 格, 比, m, 段 in 們:
                if not (數 := _寫(格.值)) or (m['的數'] and 比 not in 說過的) or (not 格.名 >= _名(前)):
                    return ''
                原 = 前們[比.句 - 1]
                if 比.句 != k and re.search('\\bthan\\b', 原):
                    return ''
                if not 比.物 and (什麼 := re.match('How many ([a-z]+)', 問)):
                    出.append(f'{數} {什麼[1]} {段}')
                    continue
                每 = re.search(f'{_n}(?: [a-z]+)? ((?:an?|per|each|every) [a-z]+)\\b', 原)
                單位 = re.search(f'{_n} ([a-z]+)', 原)
                if 比.物 == '錢':
                    數 = '$' + 數
                elif m['的數']:
                    數 = f'{數} {全比.split()[0]}' if m['的數'].lower().endswith(' of') else 數
                elif m['詞'] == 'many' and 段:
                    數 = 數
                elif 單位:
                    數 = f'{數} {單位[1]}' + (' old' if m['詞'] == 'old' else '') + (' of' if 段 and m['詞'] == 'much' and (not re.match('(?:with|in|on|at|to|for|by|from)\\b', 段)) else '')
                else:
                    return ''
                出.append(f'{數} {段}'.strip() + (f' {每[1]}' if 每 and 比.句 != k else f' {頭[0].lower()}' if (頭 := re.match('(?:Every|Each) [a-z]+(?=,? [A-Z])', 原)) and 句.split()[0] not in ('Every', 'Each') else ''))
            新[k - 1] = f"{前}{' and '.join(出)}".strip() + '.'
        換 = ' '.join([*新, 問])
        return '' if not 倍們 or re.search(_倍式(), 換, re.I) else 換
    except 不乘 as e:
        if e.args and isinstance(e.args[0], 題目沒說):
            raise 分不清(e.args[0]) from None
        return ''

def 自己交代完(行們: list) -> bool:
    return bool(行們)

def 答(題: str) -> tuple:
    import 接基本行
    if 接基本行.中文題(題) or not re.search(_倍式(), _換數(題), re.I):
        return (None, '沒有說幾倍', [])
    if re.search('(?i)\\bhow long (?:did|do|does|will) [^?]*\\b(?:walk|run|hike|drive|ride|swim|travel|jog|bike|cycle)\\b', 題) and 'long as' not in 題 and (not any(('時間' in __import__('文法部件').型別(w.lower().removesuffix('s')) for w in re.findall('[a-z]+', 題)))):
        return (None, 題目沒說('走了多久'), [])
    if re.search('(?i)\\b(?:old|age|ages)\\b', 題) and re.search('(?i)\\b(?:when|then|ago|later|from now|in \\w+ (?:more )?years?|(?:after|next|last) (?:\\w+ )?years?|will|turns?)\\b', 題):
        return (None, '問的是別的時候幾歲', [])
    try:
        前們, 問 = _切開(題)
        格們, 買, _ = _讀(前們, True)
        _有幾個(前們, 格們)
        值, 什麼, _ = _問(問, 格們, 買, 前們)
        if 值 <= 0:
            raise 不乘('算出來不是正的')
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    return (str(值), '', [*(語.行('幾次', g.句, '', g.值, ' '.join(sorted(g.名)) + g.來 + (f'，這樣的有 {g.份} 份' if g.份 > 1 else ''), '', g.物) for g in 格們), 語.行('幾次', '', '', '', '問的是', '', 什麼)])

def _換數(題: str) -> str:
    整 = {k: v for k, v in 數詞.整數詞(百=False, 打=False).items() if v > 1}
    題 = re.sub(f"(?i)(?<![\\w-])({'|'.join(sorted(整, key=len, reverse=True))})(?![\\w-])", lambda m: str(整[m[1].lower()]), 題)
    題 = re.sub('(?i)\\bthe same (?:number|amount) of ((?:[a-z]+ ){1,2})as\\b', '1 times as many \\1as', 題)
    題 = re.sub('; (?=[a-z])', '. ', 題)
    題 = re.sub('\\b(as (?:many|much)(?: [a-z]+)? as) (?:each|one|every) (?=[a-z]+\\b)', '\\1 a ', 題)
    題 = re.sub('\\b(\\d+) (more|less|fewer) than (\\d+)(?= [a-z]+)(?! (?:times|percent))', lambda m: str(int(m[3]) + (1 if m[2] == 'more' else -1) * int(m[1])) if m[2] == 'more' or int(m[3]) > int(m[1]) else m[0], 題)
    return re.sub('\\bone (?=[a-z]+ and \\d)|(?<=and )one (?=[a-z]+\\?)', '1 ', 題)
