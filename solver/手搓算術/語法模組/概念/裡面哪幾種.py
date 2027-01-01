# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本 import 查
from 詞形 import 單 as _單

@lru_cache(1)
def _表() -> dict:
    return {k: [x.split() for x in v] for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

def _開頭(字們: list, 哪種: str) -> int:
    return max((len(x) for x in _表()[哪種] if 字們[:len(x)] == x), default=0)

def _切字(文: str) -> list:
    出 = []
    for w in 文.replace('—', ' , ').replace('–', ' , ').split():
        後 = []
        while w and w[-1] in ',;:.)':
            後.insert(0, w[-1])
            w = w[:-1]
        if w[:1] == '(':
            出.append('(')
            w = w[1:]
        頭, 橫, 尾 = w.partition('-')
        出 += ([頭, '-', *([尾] if 尾 else [])] if 橫 and _是數(頭) else [w] if w else []) + 後
    return 出

def _是數(字: str) -> bool:
    return 字.replace('.', '', 1).isdigit()

def _是多(字: str) -> bool:
    return _單(字) != 字

def _接(字們: list) -> str:
    文 = ' '.join(字們)
    for 標 in ',;:.)':
        文 = 文.replace(f' {標}', 標)
    return 文.replace('( ', '(').replace(' - ', '-').strip(' ,;:')

def _分項(字們: list) -> list:
    出, 裡 = ([[]], 0)
    for w in 字們:
        裡 += (w == '(') - (w == ')')
        if not 裡 and w in ('and', 'or', ','):
            出.append([])
        else:
            出[-1].append(w)
    return [x for x in 出 if x]

def _一種(字們: list, 物: str):
    if len(字們) == 3 and 字們[2] in ('long', 'each'):
        字們 = 字們[:2]
    if len(字們) >= 3 and _是數(字們[0]) and (字們[1] == '-'):
        後 = 字們[3:]
        if [_單(字們[2]), 後] == [_單(物), []]:
            return None
        return ('', 字們[0], 字們[2]) if not 後 or (len(後) == 1 and (後[0] == 物 or [_單(後[0])] in _表()['說大小的字'])) else None
    if len(字們) in (2, 4) and _是數(字們[0]) and 字們[1].isalpha() and (len(字們) == 2 or (字們[2] in 查.用處的字('每一個', '一個') and _單(物) == 字們[3])):
        return ('', 字們[0], 字們[1])
    幾 = next((i for i, w in enumerate(字們) if _是數(w)), None)
    if 幾 is None:
        return (_接(字們), None, '') if all((w.replace('-', '').isalpha() for w in 字們)) and len(字們) <= 3 else None
    名, 值, 後 = (字們[:幾 - 1], 字們[幾], [w for w in 字們[幾 + 1:] if w not in (')', 'each')])
    if not 名 or len(後) != 1 or (not 後[0].isalpha()) or (not all((w.replace('-', '').isalpha() for w in 名))) or (字們[幾 - 1] != '(' and (not _開頭(字們[幾 - 1:], '一個有多少'))):
        return None
    return (_接(名), 值, 後[0])

def _一個多少(名: str, 值: str, 單位: str, 物: str) -> str:
    import 單位換算
    *前, 末 = 名.split()
    整 = ' '.join([*前, _單(末)] if _是多(末) else [名, _單(物)])
    u = 單位換算.單位(單位)
    return f"Each {整} {('is worth' if u and u.dim == 單位換算.單位('cent').dim or _單(單位) == 'point' else 'has')} {值} {單位}."

def _一共(字們: list) -> tuple:
    尾 = len(字們)
    for x in _表()['一共的尾巴']:
        if 字們[尾 - len(x):尾] == x:
            尾 -= len(x)
            break
    明說 = 尾 < len(字們)
    if 尾 < 3 or not _是數(字們[尾 - 2]) or (not 字們[尾 - 1].isalpha()):
        return (len(字們), '')
    for 起 in range(max(0, 尾 - 8), 尾 - 2):
        n = _開頭(字們[起:], '一共多少')
        if n and 起 + n == 尾 - 2 and (明說 or n > 1 or 'total' in 字們[起]):
            return (起, f'There are {字們[尾 - 2]} {字們[尾 - 1]} in total.')
    return (len(字們), '')

def _幾種(字們: list, 物: str) -> list:
    while 字們 and [字們[0]] in _表()['只有這幾種']:
        字們 = 字們[1:]
    項們 = _分項(字們)
    if len(項們) == 2 and 項們[0][0] == 'some' and (項們[1][:1] == ['the']) and (len(項們[1]) > 2):
        項們 = [[*['x'], *項們[0][1:]], ['x', *項們[1][2:]]]
        種們 = [_一種(x, 物) for x in 項們]
        種們 = [('', *k[1:]) if k and k[1] else None for k in 種們]
    else:
        種們 = [_一種(x, 物) for x in 項們]
    if len(種們) < 2 or not all(種們) or len({bool(k[0]) for k in 種們}) != 1 or (len({k[1] is None for k in 種們}) != 1):
        return []
    if not 種們[0][0]:
        if len({_單(k[2]) for k in 種們}) != 1 or len({k[1] for k in 種們}) != len(種們) or any((_單(k[2]) == _單(物) for k in 種們)):
            return []
        return [f"They are {' and '.join((f'{v}-{_單(u)} {物}' for _, v, u in 種們))}."]
    if 種們[0][1] is None:
        return [f"They are {' and '.join((k[0] for k in 種們))}."] if all((_是多(k[0].split()[-1]) for k in 種們)) else []
    列 = [f"They are {' and '.join((k[0] for k in 種們))}."] if all((_是多(k[0]) and ' ' not in k[0] for k in 種們)) else []
    return 列 + [_一個多少(*k, 物) for k in 種們]

def _有幾個(句: str) -> tuple:
    import 接基本行
    行 = 接基本行.基本行(句)
    詞 = {d['號']: d for d in 語.取欄(行, '詞') if d['位']}
    數 = [n for n in 語.取欄(行, '數') if n['位'] and n['原字'].lower() not in 查.用處的字('一個') and (n['跟'] in 詞)]
    if not 數 or 數[0]['怎麼跟'] not in ('幾個', '合起來') or (not _是數(數[0]['值'])) or (詞[數[0]['跟']]['單複'] != '多'):
        return ()
    d = 詞[數[0]['跟']]
    return (int(d['位']) + len(d['原字']), d['原字'])

def _有的別的(句: str) -> list:
    字 = _切字(句)
    if 字[:3] != ['Some', 'of', 'the'] or len(字) < 8 or (not _是數(字[3])) or (字.count('are') != 2) or ('and' not in 字):
        return []
    甲, 接 = (字.index('are'), len(字) - 1 - 字[::-1].index('and'))
    後 = 字[接 + 1:]
    乙 = 後.index('are') if 'are' in 後 else 0
    if not 甲 < 接 or 後[:1] != ['the'] or len(後) < 4 or (後[1] not in 查.用處的字('其餘')) or (not _是數(後[2])) or (乙 not in (3, 4)) or (乙 == 4 and 後[3] not in 字[4:甲]) or any((_是數(w) for w in [*字[4:接], *後[3:]])):
        return []
    return [f'There are {_接(字[3:甲])}.', f"{後[2]} are {_接(後[乙 + 1:]).rstrip('.')}.", f'The rest are {_接(字[甲 + 1:接])}.']

def 拆(句: str) -> list:
    if not 句.isascii() and '—' not in 句 and ('é' not in 句) or not 句.endswith('.') or 句.count('.') > 1:
        return []
    if (換好 := (_有的別的(句) or _全都是(句) or _坐幾個(句) or _一樣一個(句))):
        return 換好
    if not (有 := _有幾個(句)):
        return []
    迄, 物 = 有
    後 = _切字(句[迄:-1])
    止, 共 = _一共(後)
    if (滿 := next((i for i in range(len(後)) if _開頭(後[i:], '坐滿了') == len(後) - i > 0), 0)) and (共們 := _一共([w for w in 後[:滿] if w != ',']))[0] == 0 and 共們[1]:
        return [句[:迄] + '.', 共們[1]]
    身 = 後[:止]
    while 身 and 身[-1] in (',', ';'):
        身 = 身[:-1]
    for i, w in enumerate(身):
        if (n := _開頭(身[i:], '沒有別的')):
            if len(身) - i - n > 1:
                return []
            身 = 身[:i]
            break
    while 身 and 身[-1] in (',', ';'):
        身 = 身[:-1]
    頭 = 句[:迄]
    if 後[:1] == ['('] and all((種們 := [_一種(x, 物) for x in _分項([物, *身])])) and (len(種們) > 1) and all((名 and 值 for 名, 值, _ in 種們)):
        return [f"{頭[:-len(物)]}{' and '.join((k[0] for k in 種們))}.", *(_一個多少(*k, 物) for k in 種們), *([共] if 共 else [])]
    for i in range(min(len(身), 6)):
        標 = 身[i] in (',', ':', ';')
        n = 1 if 標 else _開頭(身[i:], '由什麼組成')
        if not n or any((_是數(w) for w in 身[:i])):
            continue
        if 標 and (m := _開頭(身[i + 1:], '由什麼組成')):
            n += m
        段 = 身[i + n:]
        前 = 頭 + (' ' + _接(身[:i]) if i else '') + '.'
        if (種 := _幾種(段, 物)) and (共 or 'Each' in 種[-1] or '-' in 種[0] or (標 and [段[0]] in _表()['只有這幾種'])):
            return [前, *種, *([共] if 共 else [])]
        if 標 and (not 共) and (分 := _有的幾個(段)):
            return [前, *分]
    return []

def _全都是(句: str) -> list:
    字 = _切字(句)[:-1]
    if 字.count('are') != 1 or len(字) < 7 or (not _是數(字[1])) or ([字[0]] not in (['All'], ['The'])):
        return []
    i = 字.index('are')
    全 = 字[0] == 'All' or 字[i + 1] == 'all'
    種 = 字[i + 1 + (字[i + 1] == 'all'):]
    if not 全 or len(種) != 3 or 種[1] != 'and' or (not (_是多(種[0]) and _是多(種[2]))) or any((_是數(w) for w in 字[2:])):
        return []
    return [f'There are {_接(字[1:i])}.', f'They are {_接(種)}.']

def _坐幾個(句: str) -> list:
    字 = _切字(句)[:-1]
    if 字.count('seat') != 2 or 字.count('and') != 1:
        return []
    出 = []
    for 半 in (字[:字.index('and')], 字[字.index('and') + 1:]):
        i = 半.index('seat') if 'seat' in 半 else 0
        if not 1 <= i <= 2 or len(半) != i + 3 or (not _是多(半[i - 1])) or (not _是數(半[i + 1])) or (i == 2 and [半[0].lower()] in [['the'], ['these'], ['both'], ['all']]) or _是數(半[0]):
            return []
        出.append(f"Each {' '.join([*半[:i - 1], _單(半[i - 1])]).lower()} seats {半[i + 1]} {半[i + 2]}.")
    return 出

def _一樣一個(句: str) -> list:
    字 = _切字(句)[:-1]
    if 字[2:4] != ['consists', 'of'] or 字[0] not in ('A', 'An', 'Each', 'Every'):
        return []
    項們 = _分項(字[4:])
    if len(項們) < 2 or any((len(x) not in (2, 3) or x[0].lower() not in 查.用處的字('一個') | {'one'} or (not all((w.isalpha() for w in x))) or _是多(x[-1]) for x in 項們)):
        return []
    列 = [f"one {' '.join(x[1:])}" for x in 項們]
    return [f"{字[0]} {字[1]} has {', '.join(列[:-1])} and {列[-1]}."]

def _有的幾個(段: list) -> list:
    項們 = _分項(段)
    if len(項們) != 2 or any((len(x) != 2 or not x[1].isalpha() for x in 項們)):
        return []
    幾, 有的 = ([x for x in 項們 if _是數(x[0])], [x for x in 項們 if x[0] == 'some'])
    return [f'{幾[0][0]} are {幾[0][1]}.', f'The rest are {有的[0][1]}.'] if len(幾) == len(有的) == 1 else []

def _幾個一包(題: str) -> str:
    字 = _切字(題)
    包們 = {(字[i + 1], 字[i + 3]) for i in range(len(字) - 3) if _是數(字[i]) and 字[i + 2] == 'of' and _是多(字[i + 1]) and _是多(字[i + 3])}
    for 包, 裡 in 包們:
        幾們 = {字[i] for i in range(len(字) - 2) if _是數(字[i]) and 字[i + 1:i + 3] == ['-', 包]}
        for 幾 in 幾們 if len(幾們) > 1 else ():
            題 = 題.replace(f' {幾}-{包}', f' {幾}-{_單(裡)} {包}')
    return 題

def 照題(題: str) -> str:
    import 題文正規
    題 = _幾個一包(題)
    *身, 問 = 題文正規.切句(題) or ['']
    新 = [y for 句 in 身 for y in 拆(句) or [句]]
    return ' '.join([*新, 問]) if 新 != 身 else 題
