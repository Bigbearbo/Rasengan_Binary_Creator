# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 數詞
import 螺旋語 as 語
from 事實種類 import 題目沒說
from .一列數第幾個 import 日, 月
from .一列數 import _命令
from .試算_連乘 import 不乘, 切成
_數 = '\\d+(?:,\\d{3})*(?:\\.\\d+)?(?:/\\d+)?'
_最多 = 1000

@lru_cache(None)
def _表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if k != '說明'}

def _值(字: str) -> F:
    return F(字.replace(',', ''))

def _字們(段: str) -> list:
    return re.findall('[a-z]+', 段.lower())

@lru_cache(None)
def _是格子(字: str) -> bool:
    import 文法部件
    return 字 in _表()['有號的'] or (字.capitalize() not in 日 + 月 and '時間' in 文法部件.型別(字))

def _單(字: str) -> str:
    return 字.lower().removesuffix('s')

def 有規律(文: str) -> bool:
    return bool(_表()['規律'] & {*_字們(文)})

def 怎麼變(列: list):
    差 = [b - a for a, b in zip(列, 列[1:])]
    if len(列) < 3:
        return None
    if len({*差}) == 1:
        return (lambda 前: 前[-1] + 差[0], f'每次加 {差[0]}')
    if all(列) and len({b / a for a, b in zip(列, 列[1:])}) == 1:
        倍 = 列[1] / 列[0]
        return (lambda 前: 前[-1] * 倍, f'每次乘 {倍}')
    二 = {b - a for a, b in zip(差, 差[1:])}
    if len(列) >= 4 and len(二) == 1:
        多 = 二.pop()
        return (lambda 前: 前[-1] + (前[-1] - 前[-2]) + 多, f'加的數每次多 {多}')
    if len(列) >= 5 and all((c == a + b for a, b, c in zip(列, 列[1:], 列[2:]))):
        return (lambda 前: 前[-1] + 前[-2], '前兩個加起來')
    return None

def _一步(段: str):
    import 文法部件
    from .一列數的動作 import _共用
    低 = 段.lower().strip(' .')
    字們 = _字們(低)
    每 = re.search('\\b(?:each|every) (?:(?:next|following|new|additional|other|successive|later) )?([a-z]+)', 低) or re.search('\\bthe (?:next|following) ([a-z]+)', 低)
    跟前 = bool(_表()['跟前一個比'] & {*字們} or (每 and 每[1] == 'time'))
    if 每 and (not re.search('\\b(?:than|as|by)\\b', 低)) and re.search('\\d.*\\b(?:to|on|onto|into) $', 低[:每.start()]):
        return None
    if not 每 or (not 跟前 and (not re.search(f'\\bby \\$?{_數}|\\b(?:doubl|tripl|halv)(?:es?|ed)\\b', 低))):
        return None
    if not re.search('\\b(?:than|as|by)\\b', 低) and '人' in 文法部件.型別(每[1]):
        return None
    if 每[0].startswith('the ') and (not re.search('\\b(?:than|as|by)\\b', 低)):
        import 接基本行
        import 螺旋語 as 語
        if {d['原形'] for d in 語.取欄(接基本行.基本行(段), '動')} - {'have', 'be', 'contain', 'hold'}:
            return None
    if (m := re.search('\\bthan\\b(.*)|\\bas (?:many|much|long|far|tall|high)\\b(?: [a-z]+)*? as\\b(.*)', 低)):
        比 = {*_字們(m[1] or m[2] or '')}
        if not 比 & (_表()['跟前一個比'] | {'one'}) or 比 & {'first', 'same'} | 比 & {x.lower() for x in 日 + 月}:
            return None
    數們 = re.findall(f'(?<![\\w.]){_數}', 低)
    共 = _共用()
    比大, 比小 = (_表()['比較大'] & {*字們}, _表()['比較小'] & {*字們})
    if (m := re.search(f"\\b({'|'.join(數詞.倍數詞)}|({_數}) times) (?:as|the|that)\\b", 低)):
        倍 = _值(m[2]) if m[2] else F(數詞.倍數詞[m[1]])
        if 比大 | 比小 or len(數們) != bool(m[2]):
            return None
        return (lambda 前: 前[-1] * 倍, f'每次乘 {倍}', _單(每[1]), 跟前)
    倍字 = [w for w in 字們 if w in 共['倍'] or w.removesuffix('s') in 共['倍'] or w.removesuffix('d') in 共['倍']]
    if 倍字 and (not 數們) and (len(倍字) == 1) and (not 比大 | 比小):
        倍 = 共['倍'].get(倍字[0]) or 共['倍'].get(倍字[0].removesuffix('s')) or 共['倍'].get(倍字[0].removesuffix('d'))
        return (lambda 前: 前[-1] * 倍, f'每次乘 {倍}', _單(每[1]), 跟前) if 倍 else None
    if len(數們) != 1 or 倍字:
        return None
    from .一列數 import _原形
    原 = {_原形(w) for w in 字們}
    漲 = bool(比大) or bool(原 & 共['漲']) or bool(re.search('\\b(?:goes|go|went|going) up\\b', 低))
    跌 = bool(比小) or bool(原 & 共['跌']) or bool(re.search('\\b(?:goes|go|went|going) down\\b', 低))
    if 漲 == 跌 or not (比大 | 比小 or re.search(f'\\bby \\$?{_數}', 低)) or re.search(f'{_數} ?(?:%|percent)', 低):
        return None
    差 = _值(數們[0]) * (1 if 漲 else -1)
    return (lambda 前: 前[-1] + 差, f'每次加 {差}', _單(每[1]), 跟前)

def 說一步(文: str) -> bool:
    import 題文正規
    return any((_一步(s) for s in 題文正規.切句(文)))

def _名(段: str) -> list:
    出 = [(m.start(), '日', 日.index(m[0])) for m in re.finditer('|'.join(日), 段)]
    出 += [(m.start(), '月', 月.index(m[0])) for m in re.finditer('\\b(?:' + '|'.join(月) + ')\\b', 段)]
    出 += [(m.start(), '第', 數詞.第幾字.index(m[1].lower())) for m in re.finditer('\\b(' + '|'.join(filter(None, 數詞.第幾字)) + ')\\b(?! \\d)', 段, re.I)]
    出 += [(m.start(), '第', int(m[1])) for m in re.finditer('\\b(\\d+)(?:st|nd|rd|th)\\b', 段)]
    出 += [(m.start(), '第', int(m[2])) for m in re.finditer('\\b([a-z]+) (\\d+)\\b', 段, re.I) if _是格子(m[1].lower())]
    return sorted(出)

def _挖掉(段: str) -> str:
    段 = re.sub('\\b\\d+(?:st|nd|rd|th)\\b', '', 段)
    return re.sub('(?i)\\b([a-z]+) \\d+\\b', lambda m: m[1] if _是格子(m[1].lower()) else m[0], 段)

def _挖數(段: str) -> str:
    return re.sub(f'(?<![\\w.]){_數}(?![\\w])', '', 段)

def _頭幾格(文: str) -> tuple:
    from .一列數 import _串
    from .一列數第幾個 import _格名
    淨 = _挖掉(文)
    if len((們 := list(_串.finditer(淨)))) == 1 and (not re.search('\\d', 淨[:們[0].start()] + 淨[們[0].end():].replace('20-', ''))):
        列 = [_值(x) for x in re.findall(_數, 們[0][0])]
        名, _ = _格名(文, len(列))
        頭 = ('日', 日.index(名[0])) if 名 and 名[0] in 日 else ('月', 月.index(名[0])) if 名 and 名[0] in 月 else ('第', 1)
        return (列, 頭)
    名們 = [x for x in _名(文)]
    數們 = [(m.start(), _值(m[0])) for m in re.finditer(f'(?<![\\w.]){_數}(?![\\w])', 淨)]
    if len(名們) == len(數們) >= 3 and len({x[1] for x in 名們}) == 1:
        種 = 名們[0][1]
        圈 = {'日': 7, '月': 12}.get(種, 10 ** 6)
        if all(((b[2] - a[2]) % 圈 == 1 for a, b in zip(名們, 名們[1:]))) and 名們[0][2] == (名們[0][2] if 圈 < 100 else 1):
            混 = sorted([(p, '名') for p, _, _ in 名們] + [(p, '數') for p, _ in 數們])
            if all((a[1] != b[1] for a, b in zip(混[::2], 混[1::2]))) and len({混[k][1] for k in range(0, len(混), 2)}) == 1:
                return ([v for _, v in 數們], (種, 名們[0][2]))
    return ([], None)

def _第幾格(名: tuple, 頭: tuple, 有幾格: int) -> int:
    _, 種, 號 = 名
    if 種 == '第':
        return 號 - 1
    if 種 != 頭[0]:
        raise 不乘('問的那一格跟前面說的不是同一種')
    return (號 - 頭[1]) % {'日': 7, '月': 12}[種]

def _幾格(句們: list, 問: str, 叫: str) -> int | None:
    整 = 數詞.整數詞(百=False, 打=False)
    出 = {int(m[1]) if m[1].isdigit() else 整[m[1]] for s in [*句們, 問] for m in re.finditer(f"\\b(\\d+|{'|'.join(整)})(?: (?:[a-z]+ )??{叫}s|-{叫})\\b", _挖掉(s).lower())} if 叫 and 叫 != 'time' else set()
    if len(出) > 1:
        raise 不乘('說了兩個不一樣的格數')
    return 出.pop() if 出 else None

def _說的是總共(頭句: str, 叫: str, 幾格) -> bool:
    import 文法部件
    低 = 頭句.lower()
    return bool(re.search('\\bin all\\b|\\b(?:total|altogether|combined)\\b', 低)) or ({*文法部件.型別(叫)} != {'時間'} and (not re.search(f'\\b{叫}\\b(?!s)', re.sub(f'\\d+[- ]{叫}\\b', '', 低)))) or (幾格 is not None and bool(re.search(f'\\b{幾格}[- ](?:[a-z]+ )??{叫}s?\\b', 低)))

def _倒推第一格(總: F, 變, 幾格, 叫: str, 有錢: bool) -> F:
    if 幾格 is None:
        raise 不乘(題目沒說(f'題目只說全部是 {總}，沒說有幾個 {叫}'))
    if not 0 < 幾格 <= _最多:
        raise 不乘('排不到那一格')

    def 合(a: F) -> F:
        出 = [a]
        while len(出) < 幾格:
            出.append(變(出))
        return sum(出)
    底 = 合(F(0))
    a = (總 - 底) / (合(F(1)) - 底)
    出 = [a]
    while len(出) < 幾格:
        出.append(變(出))
    if (a * (100 if 有錢 else 1)).denominator != 1 or any((x <= 0 for x in 出)):
        raise 不乘(題目沒說(f'{總} 照這樣排，分不出 {幾格} 個 {叫}'))
    return a

def _問(問: str, 列: list, 變, 頭: tuple, 幾格, 有串: bool):
    字 = {*_字們(問)}
    if not 字 & {'how', 'what', 'which', *_命令()}:
        raise 不乘('沒有問多少')
    合 = 字 & {'altogether', 'total', 'combined', 'together', 'sum'} or re.search('\\bin all\\b', 問)
    比 = 字 & {'more', 'fewer', 'less', 'difference'}

    def 排到(n: int) -> list:
        if not 0 < n <= _最多:
            raise 不乘('排不到那一格')
        出 = list(列)
        while len(出) < n:
            出.append(變(出))
        if any((x < 0 for x in 出[:n])):
            raise 不乘('排到後面變成負的')
        return 出[:n]
    名們 = _名(問)
    if re.search('(?i)\\bnext (?:' + '|'.join(日 + 月) + ')\\b', 問) or (re.search('\\b(?:which|what|when)\\b[^?]*\\b(?:day|week|month|row|year|level)\\b(?=[^?]*\\b(?:will|does|did|has|have|is)\\b)', 問.lower()) and 字 & {'which', 'when'}):
        raise 不乘('問的是哪一格，還不會')
    首 = re.search('\\bfirst (\\d+|[a-z]+) [a-z]+s\\b', 問.lower())
    if 合:
        if len(名們) and (not 首):
            if len(名們) == 2 and re.search('\\bfrom\\b[^?]*\\b(?:to|through)\\b', 問.lower()):
                甲, 乙 = (_第幾格(x, 頭, len(列)) for x in 名們)
                if 甲 > 乙:
                    raise 不乘('從後面到前面')
                return (sum(排到(乙 + 1)[甲:]), '一段合起來')
            if not re.search('\\b(?:by|through|after|until)\\b', 問.lower()):
                if len(名們) > 1 or not re.search('\\b(?:in|on|at|for|during)\\b', 問.lower()):
                    raise 不乘('合起來又點名哪一格')
                return (排到(_第幾格(名們[0], 頭, len(列)) + 1)[-1], '那一格')
            return (sum(排到(_第幾格(名們[0], 頭, len(列)) + 1)), '合起來')
        if 幾格 is None or 'next' in 字:
            raise 不乘('合起來到第幾格沒說')
        return (sum(排到(幾格)), '合起來')
    格 = [_第幾格(x, 頭, len(列)) + 1 for x in 名們]
    if 'next' in 字:
        if not 有串 or re.search('\\bnext (?:\\d+|two|three|four|five)\\b', 問.lower()):
            raise 不乘('下一格是哪一格不清楚')
        格.append(len(列) + 1)
    if 字 & {'last', 'top', 'final'} and 幾格 and (not 有串):
        格.append(幾格)
    if len(格) == 2 and 比:
        甲, 乙 = (排到(k)[-1] for k in 格)
        差 = 甲 - 乙 if 比 & {'more'} else 乙 - 甲 if 比 & {'fewer', 'less'} else abs(甲 - 乙)
        if 差 < 0:
            raise 不乘('問的方向跟大小相反')
        return (差, '兩格差多少')
    if len(格) == 1 and (not 比):
        return (排到(格[0])[-1], f'第 {格[0]} 格')
    if not 格 and (not 比) and 幾格 and (not 有串) and (not 字 & {'each', 'every', 'after', 'last', 'bottom', 'top'}):
        return (sum(排到(幾格)), '合起來')
    raise 不乘('問的是哪一格不清楚')

def 自己交代完(行們: list) -> bool:
    return bool(行們)

def 答(題: str) -> tuple:
    if not re.search('(?i)\\b(?:each|every|per|next|following)\\b', 題) and (not 有規律(題)):
        return (None, '不是照規律的', [])
    try:
        整 = 數詞.整數詞(百=False, 打=False)
        式 = '|'.join(sorted(整, key=len, reverse=True))
        題 = re.sub(f'(?i)\\b([a-z]+) ({式})\\b(?! [a-z]+s\\b)', lambda m: f'{m[1]} {整[m[2].lower()]}' if _是格子(m[1].lower()) else m[0], re.sub('\\bper (day|week|month|year|row|night)\\b(?=[^.?]*\\bthan\\b)', 'each \\1', 題))
        題 = 題 if 有規律(題) else re.sub(f'(?i)(?<![\\w-])({式}) (?=[a-z]+)(?!of\\b|in\\b|after\\b)', lambda m: m[0] if m[1].lower() == 'one' else f'{整[m[1].lower()]} ', 題)
        題 = re.sub(f'(?i)\\b({式})-(?=[a-z]+\\b)(?!(?:{式})\\b)', lambda m: f'{整[m[1].lower()]}-', 題)
        句, _ = 切成(題)
        文 = ' '.join(句)
        if _表()['會打斷'] & {*_字們(文)}:
            raise 不乘('有字會打斷這個規律')
        問, 前 = (句[-1], [x for s in 句[:-1] for x in re.split(',? and (?=(?:(?:it|he|she) )?(?:each|every|the next|goes|went|increases|increased|decreases|decreased|grows|grew|doubles|doubled|triples|tripled)\\b)', s)])
        if 有規律(文) and (not any((_一步(s) for s in 前))):
            if not 前:
                列, 頭 = _頭幾格(問)
                問 = re.sub(f'(?:(?:, |,? and )?{_數}){{3,}}', '', 問)
            else:
                列, 頭 = _頭幾格(' '.join((s for s in 前 if not (有規律(s) and (not re.search('\\d', s))))))
            if not 列:
                return (None, '沒有一串數', [])
            if not (規 := 怎麼變(列)):
                raise 不乘(題目沒說('前面幾格看不出是什麼規律'))
            叫 = next((_單(w) for w in _字們(問) if _是格子(_單(w))), '')
            v, 什麼 = _問(問, 列, 規[0], 頭, _幾格([], 問, 叫), True)
            行 = [語.行('幾次', 1, len(列), ' '.join(map(str, 列)), '前面幾格', '', '')]
        else:
            步們 = [(k, s, 步) for k, s in enumerate(前) if (步 := _一步(s))]
            if len(步們) != 1:
                return (None, '沒有說一格一格怎麼變', [])
            k, 句步, 規 = 步們[0]
            叫 = 規[2]
            別 = [_挖掉(s) for i, s in enumerate(前) if i != k]
            if 叫 != 'time':
                別 = [re.sub(f'\\b\\d+(?: (?:[a-z]+ )??{叫}s|[- ]{叫})\\b', 叫, s.lower()) for s in 別]
            共 = []
            if len((有 := [i for i, s in enumerate(別) if re.search(f'(?<![\\w.]){_數}(?![\\w])', s)])) == 2 and len((第一 := [i for i in 有 if [x[1:] for x in _名(別[i])] == [('第', 1)]])) == 1 and _說的是總共(別[(全 := next((i for i in 有 if i != 第一[0])))], 叫, None):
                共 = [_值(x) for x in re.findall(f'(?<![\\w.]){_數}(?![\\w])', 別[全])]
                別[全] = _挖數(別[全])
            頭們 = [_值(x) for s in 別 for x in re.findall(f'(?<![\\w.]){_數}(?![\\w])', s)]
            if len(頭們) != 1:
                raise 不乘('排頭是多少不清楚')
            名們 = [x for i, s in enumerate(前) if i != k for x in _名(s)]
            if len(名們) > 1 or (名們 and 名們[0][1] == '第' and (名們[0][2] != 1)):
                raise 不乘('說的不是第一格')
            if not 名們 and (not 規[3]) and (not 有規律(文)):
                raise 不乘('排頭是哪一格沒說')
            頭 = (名們[0][1], 名們[0][2]) if 名們 else ('第', 1)
            幾 = _幾格(前, 問, 叫)
            if not 名們 and 規[3] and (not 有規律(文)) and (叫 != 'time') and _說的是總共(next((s for i, s in enumerate(前) if i != k and re.search(f'(?<![\\w.]){_數}(?![\\w])', 別[i - (i > k)]))), 叫, 幾):
                共 = 頭們[:1]
                頭們 = [_倒推第一格(頭們[0], 規[0], 幾, 叫, '$' in 文)]
            v, 什麼 = _問(問, 頭們, 規[0], 頭, 幾, False)
            行 = [語.行('幾次', 1, '', 頭們[0], '排頭', '', ''), *([語.行('幾次', '', '', 幾, '共幾格', '', '')] if 幾 else []), *(語.行('幾次', '', '', x, '全部', '', '') for x in 共)]
    except 不乘 as e:
        return (None, e.args[0] if e.args and isinstance(e.args[0], 題目沒說) else str(e), [])
    return (str(v), '', [*行, 語.行('幾次', '', '', 規[1].split()[-1].lstrip('-'), '一步', '', 規[1].replace(' ', '·')), 語.行('幾次', '', '', '', '問的是', '', 什麼)])

def 照中文(題: str) -> str:
    中 = json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))['中文']
    們 = lambda k: '|'.join(sorted(map(re.escape, 中[k]), key=len, reverse=True))
    段們 = [x.strip() for x in re.split('[，。；！？]', 題) if x.strip()]
    *身, 問 = 段們
    文, 數 = ('，'.join(身), re.findall('\\d+', 題))
    if (m := re.search(f"每(?:往[上下後]|過|多)?一?({們('格')})(?:就|都|會)?(?:比[^\\d，]{{1,6}})?(多|少) ?(\\d+)", 文)):
        頭 = [x for x in 身 if re.search(f'(?:最[下上前]面|第)一?{m[1]}[^\\d]*\\d+', x) or re.search(f'第一{m[1]}', x)]
        幾 = re.findall(f'(\\d+) ?{m[1]}', 文)
        if len(頭) != 1 or len(幾) != 1 or len(數) != 3 or (not re.search(們('全部'), 問)) or (len((起 := re.findall('\\d+', 頭[0]))) != 1):
            return 題
        return f"A pyramid has {起[0]} blocks in the bottom row. Each row above has {m[3]} {('more' if m[2] == '多' else 'fewer')} blocks. There are {幾[0]} rows. How many blocks are there?"
    if not re.search(們('規律'), 題) or len(數) < 3 or re.search('\\d', 問):
        return 題
    日子 = 中['一格一格']
    說過 = [日子.index(w) for w in re.findall(們('一格一格'), 文)]
    問到 = [日子.index(w) for w in re.findall(們('一格一格'), 問)]
    下一個 = re.search(們('下一格'), 問) and (not 問到) or (len(問到) == 1 and len(說過) == len(數) and (說過 == list(range(說過[0], 說過[0] + len(說過)))) and (問到[0] == 說過[-1] + 1))
    return f"What is the next number in the pattern: {', '.join(數)}?" if 下一個 else 題
