# -*- coding: utf-8 -*-
from __future__ import annotations
import itertools
import json
import re
from fractions import Fraction as F
from functools import lru_cache
import 數詞
import 載入
import 螺旋語 as 語
from 基本 import 查
from . import 字條, 算機率
from .數之間 import 片們
我 = '每一種'

@lru_cache(None)
def 字() -> dict:
    return json.loads(載入.檔('概念/字表_每一種.json').read_text(encoding='utf-8'))

class _不懂(Exception):
    pass

@lru_cache(256)
def 都認得(題: str) -> bool:
    if not any((w in 題 for w in (*字()['機率'], *字()['結果']))) or not 題.endswith('?'):
        return False
    import 基本
    import 題文正規
    們 = [讀(x, 基本.讀(x)) for x in 題文正規.切句(題)]
    種 = {語.種類(r) for 行們 in 們 for r in 行們}
    return all(們) and '不懂' not in 種 and ('求每種' in 種) and bool(種 & {'丟抽', '標號', '格', '路'})

def 讀(句: str, 底: list) -> list:
    try:
        片 = _全部的字(句, 底)
        return _問(片) if any((p.值 == 'x' for p in 片)) else _標號(片) or _路(片) or _格(片) or _做(片, 底)
    except _不懂 as e:
        return [語.行('不懂', 我, str(e), '')]

def _全部的字(句: str, 底: list) -> list:
    片 = 片們(底)
    if not 片:
        return []
    蓋 = {k for p in 片 for k in range(p.位, p.位 + len(p.字))}
    原形 = {int(d['位']): d['原形'] for d in 語.取欄(底, '動') if d['位'] != ''}
    補 = [type(片[0])(m[0].lower(), 原形.get(m.start(), m[0].lower()), None, m.start(), '串') for m in re.finditer("[A-Za-z]+(?:n't)?|\\d+|,", 句) if m.start() not in 蓋 and m[0] not in ('s', 't')]
    return sorted((p for p in (*片, *補) if p.字 != '-'), key=lambda p: p.位)

def _數位(片) -> tuple:
    數 = [p for p in 片 if p.種 == '數' and p.值 != 'x']
    return (' '.join((str(p.值) for p in 數)), ' '.join((str(p.位) for p in 數)))

def _標號(片) -> list:
    數 = [p for p in 片 if p.種 == '數']
    i = next((i for i, (a, b, c) in enumerate(zip(片, 片[1:], 片[2:])) if a.種 == c.種 == '數' and b.字 in ('to', 'through') and i and (片[i - 1].原 in ('number', 'label', 'from'))), None)
    if i is None or len(數) > 3 or {p.原 for p in 片} & {*字()['抽'], *字()['做']}:
        return []
    從, 到 = (int(片[i].值), int(片[i + 2].值))
    if len(數) == 3 and next((p for p in 數 if p not in (片[i], 片[i + 2]))).值 != 到 - 從 + 1:
        raise _不懂('幾個跟編號對不上')
    return [語.行('標號', 從, 到, *_數位(片))]

def _做(片, 底) -> list:
    表, 出 = (字(), [])
    原 = {p.原 for p in 片}
    抽 = bool(原 & {*表['抽']})
    它 = next((表['做'][p.原] for p in 片 if p.原 in 表['做']), '') if {p.字 for p in 片} & 查.用處的字('做事的代名詞') and (not 原 & {*表['東西']}) else ''
    if not 抽 and (not (原 & {*表['做']} and (原 & {*表['東西']} or 它))):
        return []
    人 = {int(d['位']) for d in 語.取欄(底, '詞') if d['型別'] == '人' and d['原形'] not in 表['東西']} | {int(d['位']) for d in 語.取欄(底, '代')}
    if any((d['情形'] == '沒做' and d['原形'] not in 表['不是沒抽'] for d in 語.取欄(底, '動'))):
        raise _不懂('說的是沒有做')
    if 抽:
        return _抽(片, 底, 人)
    次, 用過 = (1, set())
    for i, p in enumerate(片):
        if p.種 == '數' and (i + 1 < len(片) and 片[i + 1].原 == 'time' or p.字 in ('once', 'twice')):
            次, 用過 = (int(p.值), {p.位})
    每 = [p for p in 片 if p.原 in ('each',)]
    待, 面 = (1, 6)
    for i, p in enumerate(片):
        if p.位 in 用過 or p.位 in 人 or p.原 in 表['做'] or (p.字 in ('a', 'an', 'the', 'is', 'are', 'and', 'time', 'times', 'be', 'each', 'then', 'at', 'same', 'together', ',')):
            continue
        if p.種 == '數' or p.字.isdigit():
            if i + 1 < len(片) and 片[i + 1].字 in ('sided', 'side', 'faced'):
                面 = int(p.值)
            else:
                待 = int(p.值)
        elif p.原 in 表['東西']:
            種 = 表['東西'][p.原]
            出.append(語.行('丟抽', 種, {'骰': 面, '幣': 2, '轉': ''}[種], '', 待 * 次, '', '', ''))
            待, 面 = (1, 6)
        elif p.字 not in 表['平常']:
            raise _不懂(f'{p.字} 沒讀懂，不知道是不是每一面都一樣')
    if 它 and (not 出) and (待 == 1):
        出.append(語.行('丟抽', 它, {'骰': 6, '幣': 2, '轉': ''}[它], '', 次, '', '', ''))
    if 次 > 1 and len(出) > 1 and (not 每):
        raise _不懂('做了好幾次的是哪一樣，沒說')
    數, 位 = _數位(片)
    return [語.改(出[0], 數=數, 位=位), *出[1:]] if 出 else []

def _抽(片, 底, 人) -> list:
    表 = 字()
    容器 = {int(d['位']) for d in 語.取欄(底, '詞') if d['型別'] == '容器'}
    放 = [k for k, p in enumerate(片) if p.原 in (*表['放回'], *表['放回的名']) or (p.原 == 'put' and any((q.字 == 'back' for q in 片[k:])))]
    否 = [k for k, p in enumerate(片) if p.字 in ('without', 'not', "n't")]
    怎 = '' if not 放 else '不放回' if 否 else '放回'
    幾, 名 = (0, '')
    for i, p in enumerate(片):
        前 = 片[i - 1] if i else None
        if p.種 != '詞' or p.位 in 人 | 容器 or p.原 in (*表['放回的名'], 'time', 'other', 'random'):
            continue
        if 名 and p.原 != 名:
            raise _不懂('抽的是哪一種東西，沒讀到')
        名 = p.原
        幾 += int(前.值) if 前 is not None and 前.種 == '數' else 0 if 前 is not None and 前.字 in ('the', 'first') else 1
    認 = {*表['抽'], *表['放回'], *表['放回的名'], 名, 'put', 'back', 'be', 'is', 'are', 'a', 'an', 'the', 'and', 'then', 'at', 'random', 'randomly', 'from', 'in', 'out', 'of', 'without', 'with', 'not', 'second', 'another', 'third', 'first', 'one', 'after', 'other', 'same', 'time', 'looking', 'look', 'by', 'it', 'into', ',', 'to', 'before', 'together', 'more'}
    if (沒 := [p.字 for p in 片 if p.種 != '數' and p.位 not in 人 | 容器 and (p.字 not in 認) and (p.原 not in 認)]):
        raise _不懂(f'抽的那句 {沒[0]} 沒讀懂')
    if not 幾 and (not 怎):
        return []
    return [語.行('丟抽', '抽', '', 名, 幾, 怎, *_數位(片))]

def _去冠(片) -> list:
    地名 = lambda q: q is None or q.字 in ('to', 'and', 'through', 'via', 'by', 'or', ',')
    return [p for p, q in zip(片, [*片[1:], None]) if p.字 != 'the' and (not (p.字 in 查.用處的字('一個') and p.種 != '數' and (not 地名(q))))]

def _路(片) -> list:
    片 = _去冠(片)
    出, i, 沒用 = ([], 0, [])
    while i < len(片):
        段 = 片[i:i + 6]
        if len(段) == 6 and 段[0].種 == '數' and (段[1].原 in 字()['路']) and (段[2].字 == 'from') and (段[4].字 == 'to'):
            出.append(語.行('路', 段[3].字, 段[5].字, int(段[0].值), *_數位(段[:1])))
            i += 6
        else:
            沒用.append(片[i])
            i += 1
    if 出 and any((p.字 not in ('there', 'are', 'is', 'and', ',', 'be') for p in 沒用)):
        raise _不懂('幾條路從哪到哪，有字沒讀懂')
    return 出

def _格(片) -> list:
    表 = 字()
    if (提 := _哪種能重複(片)):
        return 提
    放 = [i for i, p in enumerate(片) if p.原 in 表['能放幾種'] and i and (片[i - 1].種 == '數')]
    if not 放 or (len(放) > 1 and (not any((p.字 in 表['接著'] for p in 片)))) or (not any((p.原 in ('have', 'consist', 'contain', 'use') for p in 片))):
        return []
    頭 = 放[0] - 1
    尾 = [p.字 for p in 片[頭:] if p.種 != '數' and p.原 not in 表['能放幾種'] and (p.字 not in (*表['接著'], 'by', 'and', ','))]
    if 尾 or any((p.種 == '數' or p.字 in (*表['都'], *數詞.第幾, 'last') for p in 片[:頭])) or any((p.字 in 表['否'] or p.字 in 表['沒有'] for p in 片)):
        raise _不懂('一格一格放什麼，有字沒讀懂')
    return [語.行('格', 片[i].原, 表['能放幾種'][片[i].原], int(片[i - 1].值), '', *_數位(片[i - 1:i])) for i in 放]

def _哪種能重複(片) -> list:
    表, 出, 段 = (字(), [], [])
    for p in (*片, None):
        if p is not None and p.字 not in ('but', 'and', ','):
            段.append(p)
            continue
        誰 = [q.原 for q in 段 if q.原 in 表['能放幾種']]
        可 = _能重複(段)
        if 可 and (not 誰) and (not any((q.字 in ('repetition', 'repeats') for q in 段))):
            return []
        出 += [語.行('重複', w, 可) for w in {*誰} or {''}] if 可 else []
        段 = 段 if not 可 else []
    return 出

def _能重複(片) -> str:
    表, 字們 = (字(), [p.字 for p in 片])
    提 = [i for i, w in enumerate(字們) if w in 表['重複']]
    if not 提:
        return '不行' if 'once' in 字們 and any((w in 字們 for w in ('used', 'use', 'using'))) else ''
    return '不行' if any((w in (*表['否'], 'no', 'cannot', "can't") for w in 字們)) else '可以'

def _問(片) -> list:
    表 = 字()
    x = next((i for i, p in enumerate(片) if p.值 == 'x'))
    後 = 片[x + 1:]
    if (出 := (_幾位數(後) or _各挑一個(後))):
        return 出
    k = next((i for i, p in enumerate(後) if p.原 in 表['機率']), None)
    if 片[x].字 == 'what' and k is not None and all((p.字 in ('is', 'be', 'the') for p in 後[:k])):
        問, 餘 = ('機率', 後[k + 1:])
    elif 片[x].字 == 'how many':
        k = next((i for i, p in enumerate(後) if p.原 in 表['結果']), None)
        if k is None:
            k = next((i for i, p in enumerate(後) if p.種 == '詞' and [q.字 for q in 後[i + 1:]] == ['are', 'possible']), None)
            後 = [p for i, p in enumerate(後) if k is None or i >= k or p.種 != '詞']
            k = None if k is None else next((i for i, p in enumerate(後) if p.種 == '詞'))
        if k is None or any((p.字 not in ('many', *表['結果前面的']) for p in 後[:k])):
            return []
        問, 餘 = ('幾種', 後[k + 1:])
        if (特 := (_走法(餘) or _選職位(餘))):
            return [語.行('求每種', 問, '是', 特, '', *_數位(餘))]
    else:
        return []
    成 = ''
    if len(餘) > 2 and [p.字 for p in 餘[-3:]] in (['as', 'a', 'percent'], ['as', 'a', 'percentage'], ['as', 'a', 'fraction']):
        成, 餘 = ('' if 餘[-1].字 == 'fraction' else '%', 餘[:-3])
        餘 = 餘[:-1] if 餘 and 餘[-1].字 in ('expressed', 'written', 'given') else 餘
    if 問 == '幾種' and all((p.字 in 表['全部'] for p in 餘)):
        return [語.行('求每種', 問, '是', '全部', '', *_數位(餘))]
    是, 式 = _式(餘)
    return [語.行('求每種', 問, 是, 式, 成, *_數位(餘))]

def _各挑一個(後) -> list:
    表 = 字()
    字們 = [p.字 for p in 後]
    i = next((i for i in range(len(後) - 2) if 後[i].值 == 1 and 字們[i + 1] in ('of', 'from') and (字們[i + 2] == 'each')), None)
    if i is None or any((p.種 == '數' for k, p in enumerate(後) if k != i)) or (not (字們[-1] == 'possible' or {p.原 for p in 後} & {*表['做成'], *表['抽'], 'order', 'serve'})):
        return []
    if (沒 := [w for w in 字們 if w in 表['否'] or w in 表['沒有'] or w in ('without', 'same', 'but', 'except', 'or')]):
        raise _不懂(f'{沒[0]} 沒讀懂')
    return [語.行('求每種', '幾種', '是', '各挑一個', '', *_數位(後))]

def _幾位數(後) -> list:
    表 = 字()
    後 = [p for p in 後 if p.字 not in ('many', 'different')]
    if len(後) < 6 or 後[0].種 != '數' or 後[1].字 != 'digit' or (後[2].原 != 'number') or (not any((p.原 in 表['做成'] for p in 後[3:7]))):
        return []
    i = next((i for i, p in enumerate(後) if i > 2 and p.原 == 'digit' and (i + 1 < len(後)) and (後[i + 1].種 == '數')), None)
    if i is None:
        return []
    j, 有 = (i + 1, [])
    while j < len(後) and (後[j].種 == '數' or 後[j].字 in (',', 'and')):
        有 += [int(後[j].值)] if 後[j].種 == '數' else []
        j += 1
    if (沒 := [p.字 for p in 後[3:i] if p.原 not in 表['做成'] and p.字 not in ('can', 'be', 'you', 'with', 'using', 'from', 'the', 'of', 'only')]):
        raise _不懂(f'{沒[0]} 沒讀懂')
    if len({*有}) != len(有) or any((not 0 <= v <= 9 for v in 有)):
        raise _不懂('能用哪幾個數字，讀不懂')
    餘 = [p for p in 後[j:]]
    可 = _能重複(餘)
    if (沒 := [p.字 for p in 餘 if p.字 not in (*表['重複'], *表['否'], 'no', 'cannot', 'can', 'be', 'is', 'are', 'if', 'a', 'any', 'the', 'digit', 'digits', 'each', 'used', 'use', 'using', 'only', 'once', 'more', 'than', 'allowed', 'at', 'most', 'and', 'with', 'may', ',')]):
        raise _不懂(f'{沒[0]} 沒讀懂')
    if not 可:
        raise _不懂('題目沒說：同一個數字能不能再用一次')
    return [語.行('格', 'number', ' '.join(map(str, 有)), int(後[0].值), 可, *_數位(後)), 語.行('求每種', '幾種', '是', '全部', '', '', '')]

def _走法(餘) -> str:
    餘 = _去冠(餘)
    字們 = [p.字 for p in 餘]
    if 'from' not in 字們 or 'to' not in 字們[字們.index('from'):]:
        return ''
    i = 字們.index('from')
    if len(字們) < i + 4 or 字們[i + 2] != 'to' or any((p.字 not in ('are', 'there', 'to', 'can', 'you', 'go', 'travel', 'get', 'be', 'one', 'someone', 'he', 'she', 'they') and p.種 != '詞' for p in 餘[:i])):
        return ''
    後 = [w for w in 字們[i + 4:] if w != ',']
    if 後 and (len(後) != 2 or 後[0] not in ('through', 'via', 'by', 'passing')):
        return ''
    return ' '.join(['走', 字們[i + 1], 字們[i + 3], *後[1:]])

def _選職位(餘) -> str:
    表 = 字()
    職 = [p for p in 餘 if p.字 in 表['職位']]
    名們 = ' '.join((p.字 if p in 職 else '|' for p in 餘)).split('|')
    名們 = [x.strip() for x in 名們 if x.strip()]
    if len(名們) < 2 or len({*名們}) != len(名們) or any((p.種 == '數' for p in 餘)):
        return ''
    if any((p not in 職 and p.原 not in 表['抽'] and (p.原 not in ('elect', 'appoint')) and (p.字 not in ('can', 'be', 'a', 'an', 'the', 'and', ',', 'are', 'there', 'to', 'they', 'you', 'club', 'group', 'class', 'team')) for p in 餘)):
        raise _不懂('選誰當什麼，有字沒讀懂')
    return f'職位 {len(名們)}'

def _比(片, i):
    表, 字們 = (字(), [p.字 for p in 片])
    是數 = lambda j: j < len(片) and 片[j].種 == '數'
    if 字們[i] == 'at' and i + 1 < len(片) and (字們[i + 1] in ('least', 'most')) and 是數(i + 2):
        return ('>=' if 字們[i + 1] == 'least' else '<=', int(片[i + 2].值), i + 3)
    if (片[i].字 in 表['大'] or 片[i].字 in 表['小']) and i + 1 < len(片) and (字們[i + 1] == 'than' and 是數(i + 2) or 是數(i + 1)):
        j = i + 2 if 字們[i + 1] == 'than' else i + 1
        if 字們[j + 1:j + 3] == ['or', 'equal']:
            raise _不懂('大於等於，還不會')
        return ('>' if 片[i].字 in 表['大'] else '<', int(片[j].值), j + 1)
    if 片[i].字 in 表['剛好'] and 是數(i + 1):
        return ('=', int(片[i + 1].值), i + 2)
    return None

def _式(片) -> tuple:
    表 = 字()
    否 = [p for p in 片 if p.字 in 表['否']]
    if len(否) > 1:
        raise _不懂('說了兩次不是')
    片, 是 = ([p for p in 片 if p not in 否], '不是' if 否 else '是')
    原 = {p.原 for p in 片} | {p.字 for p in 片}
    if 原 & {*表['和']}:
        return (是, '和 ' + _和(片))
    有第幾 = [p for p in 片 if p.字 in 數詞.第幾]
    一樣 = [p for p in 片 if p.字 in 表['一樣']] or [p for p in 片 if p.字 in 表['不一樣']]
    if 一樣:
        if (沒 := [p.字 for p in 片 if p not in 一樣 and p.值 != 2 and (p.字 not in ('both', 'each', 'other')) and (not _空話(p)) and (p.原 not in 表['東西'])]):
            raise _不懂(f'{沒[0]} 沒讀懂')
        return (是, '一樣' if 一樣[0].字 in 表['一樣'] else '不一樣')
    if 有第幾:
        return (是, _順(片, 有第幾))
    段, 們 = ([], [])
    for p in (*片, None):
        if p is None or p.字 in ('and', ','):
            if 段 and any((not _空話(q) for q in 段)):
                們.append(段)
            段 = []
        else:
            段.append(p)
    讀到 = [_一段(q, len(們) > 1) for q in 們]
    if not 讀到:
        raise _不懂('要的是哪一種，沒讀到')
    if len(讀到) == 1:
        return (是, ' '.join(map(str, 讀到[0])))
    if 是 == '不是' or any((a[0] not in ('剛好', '一個') for a in 讀到)):
        raise _不懂('兩個條件一起說，還不會')
    return (是, '各 ' + ' '.join((f'{a[1]} {a[2]}' for a in 讀到)))

def _空話(p) -> bool:
    return p.種 != '數' and (p.字 in 字()['話'] or p.原 in 字()['話'])

def _和(片) -> str:
    表 = 字()
    片 = [p for p in 片 if p.原 not in (*表['和'], *表['東西']) and p.字 not in ('both', 'two') and (not _空話(p)) or p.字 == 'at' or (p.種 == '數' and p.字 != 'two')]
    出 = []
    i = 0
    while i < len(片):
        if (比 := _比(片, i)):
            出.append(f'{比[0]}{比[1]}')
            i = 比[2]
            continue
        p = 片[i]
        if p.字 in 表['奇偶']:
            出.append(表['奇偶'][p.字])
        elif p.原 in 表['倍數'] and i + 1 < len(片) and (片[i + 1].種 == '數'):
            出.append(f'倍{片[i + 1].值}')
            i += 1
        elif p.種 == '數':
            出.append(f'={p.值}')
        elif p.字 not in 表['或'] or not 出:
            raise _不懂(f'加起來要多少，{p.字} 沒讀懂')
        i += 1
    if len(出) != 1 + sum((p.字 == 'or' for p in 片)):
        raise _不懂('加起來要多少，沒讀到')
    return '/'.join(出)

def _順(片, 有第幾) -> str:
    出, 起 = ([], [片.index(p) for p in 有第幾])
    if [數詞.第幾[p.字] for p in 有第幾] != [*range(1, len(有第幾) + 1)] or any((not _空話(p) for p in 片[:起[0]])):
        raise _不懂('第幾個要是什麼，沒讀到')
    for a, b in zip(起, [*起[1:], len(片)]):
        幾, 多少, 樣 = _一段([p for p in 片[a + 1:b] if p.字 not in ('and', ',')], True)
        if 幾 != '一個':
            raise _不懂('第幾個要是什麼，沒讀到')
        出.append(樣)
    return '順 ' + ' '.join(出)

def _一段(片, 好幾段: bool) -> tuple:
    表 = 字()
    幾, 樣們, 含, 東西們, i = (None, [], False, [], 0)
    還有樣 = lambda j: any((q.種 == '數' or _樣(q) or q.字 in 表['奇偶'] or (q.原 in 表['倍數']) or (not (_空話(q) or q.原 in 表['東西'])) for q in 片[j:]))
    while i < len(片):
        p = 片[i]
        含 |= p.原 in 表['至少一個']
        if p.字 in 表['都'] or p.字 in 表['沒有']:
            if 幾:
                raise _不懂('要幾個，說了兩次')
            幾 = ('都' if p.字 in 表['都'] else '剛好', 0)
            if i + 1 < len(片) and 片[i + 1].種 == '數' and 還有樣(i + 2):
                幾, i = ((幾[0], int(片[i + 1].值) if 幾[0] == '都' else 0), i + 1)
        elif (比 := _比(片, i)):
            if 幾 is None and 還有樣(比[2]):
                幾 = {'>=': ('至少', 比[1]), '<=': ('至多', 比[1]), '>': ('至少', 比[1] + 1), '<': ('至多', 比[1] - 1), '=': ('剛好', 比[1])}[比[0]]
            else:
                樣們.append(f'{比[0]}{比[1]}')
            i = 比[2]
            continue
        elif p.字 in 表['奇偶']:
            樣們.append(表['奇偶'][p.字])
        elif p.原 in 表['倍數']:
            數 = next((q for q in 片[i + 1:] if q.種 == '數'), None)
            if 數 is None:
                raise _不懂('幾的倍數，沒說')
            樣們.append(f'倍{數.值}')
            i = 片.index(數)
        elif (樣 := _樣(p)):
            樣們.append(樣)
        elif p.種 == '數':
            if 幾 is None and (not 樣們) and 還有樣(i + 1):
                幾 = ('剛好', int(p.值))
            else:
                樣們.append(f'={p.值}')
        elif p.原 in 表['東西'] or (p.種 == '詞' and (not _空話(p))):
            東西們.append(p.原)
        elif p.字 in 表['或'] or _空話(p):
            pass
        elif p.種 == '字':
            樣們.append(p.字)
        else:
            raise _不懂(f'{p.字} 沒讀懂')
        i += 1
    if not 樣們 and 東西們:
        樣們, 東西們 = (東西們[-1:], 東西們[:-1])
    if not 樣們 or (len(樣們) > 1 and (not any((p.字 == 'or' for p in 片)))):
        raise _不懂('要的是哪一種，沒讀到')
    東西們 = [w for w in 東西們 if w not in 表['東西']]
    if len({*東西們}) > 1 and any((p.字 == 'or' for p in 片)):
        樣們, 東西們 = ([*東西們[:-1], *樣們], 東西們[-1:])
    if len({*東西們}) > 1:
        raise _不懂('說的是哪一種東西，沒讀到')
    樣 = '/'.join(樣們) + (f'@{東西們[0]}' if 東西們 else '')
    if 幾 is None:
        幾 = ('至少', 1) if 含 and (not 好幾段) else ('一個', 1)
    return (*幾, 樣)

def _樣(p) -> str:
    表 = 字()
    if p.原 in 表['面']:
        return 表['面'][p.原]
    v = 數詞.整數詞().get(p.原) if p.種 != '數' and p.字 != p.原 else None
    return f'={v}' if v is not None else ''

def 自己交代完(行們: list) -> bool:
    return not any((d['線索'] in ('有幾個', '數了哪些東西') for d in 語.取欄(行們, '字條')))

def 補(行們: list, 回條們=()) -> list:
    夾 = 字條.夾(我, 回條們)
    求, 做們, 標 = (語.取欄(行們, '求每種')[0], 語.取欄(行們, '丟抽'), 語.取欄(行們, '標號'))
    try:
        if len(標) > 1:
            raise ValueError('編號說了兩次')
        抽袋 = 求['式'].startswith(('職位', '各挑')) or (bool(做們) and all((d['哪種'] == '抽' for d in 做們)) and (not 標))
        if not 抽袋 and 夾.問('', '還說了幾句別的')[0] != '0':
            raise ValueError('前面還有一句沒讀到')
        格們, 路們, 式 = (語.取欄(行們, '格'), 語.取欄(行們, '路'), 求['式'])
        if sum(map(bool, (格們, 路們, [*做們, *標]))) > 1:
            raise ValueError('說了兩種不一樣的事')
        if 格們 or 路們 or 式.startswith(('職位', '走', '各挑')):
            幾 = _放的(求, 格們, 語.取欄(行們, '重複')) if 格們 else _走的(求, 路們) if 路們 else _各挑的(夾, 做們) if 式 == '各挑一個' else _職位的(求, 夾, 做們)
            return [語.行('補好', '求每種', str(幾), f'{幾} 種', 我)]
        if not 做們 and (not 標):
            raise ValueError('前面沒說做什麼')
        if 抽袋:
            中, 總 = _抽的(求, 做們, 夾)
        else:
            中, 總 = _丟的(求, 做們, 標)
        if 求['是'] == '不是':
            中 = 總 - 中
        值 = F(中) if 求['問'] == '幾種' else F(中, 總) * (100 if 求['成'] else 1)
        return [語.行('補好', '求每種', str(值), f'{中} 種' + ('' if 求['問'] == '幾種' else f'÷{總} 種'), 我)]
    except ValueError as e:
        return [語.行('不懂', 我, str(e), '')]

def _放的(求, 格們, 重) -> int:
    說 = {d['誰']: d['能'] for d in 重}
    if 求['式'] != '全部' or len(說) != len(重) or ('' in 說 and len(說) > 1) or {*說} - {'', *(d['名'] for d in 格們)}:
        raise ValueError('放出來的要怎樣，還不會')
    不行 = 格們[0]['能'] == '不行'
    if 格們[0]['名'] == 'number':
        們, 位 = ([int(v) for v in 格們[0]['能放'].split()], int(格們[0]['幾格']))
        if 位 > 6:
            raise ValueError('位數太多')
        return sum((果[0] != 0 for 果 in (itertools.permutations(們, 位) if 不行 else itertools.product(們, repeat=位))))
    全, 用 = (1, {})
    for d in 格們:
        for _ in range(int(d['幾格'])):
            全 *= int(d['能放']) - (用.get(d['名'], 0) if 說.get(d['名'], 說.get('')) == '不行' else 0)
            用[d['名']] = 用.get(d['名'], 0) + 1
    return max(全, 0)

def _走的(求, 路們) -> int:
    怎, *餘 = 求['式'].split(' ')
    if 怎 != '走':
        raise ValueError('問的不是怎麼走')
    從, 到, 經 = (餘[0], 餘[1], 餘[2:])

    def 走(在, 過):
        if 在 == 到:
            return int(all((x in 過 for x in 經)))
        return sum((int(d['幾條']) * 走(d['到'], (*過, d['到'])) for d in 路們 if d['從'] == 在 and d['到'] not in 過))
    if not (幾 := 走(從, (從,))):
        raise ValueError('題目沒說：從那裡到那裡怎麼走')
    return 幾

def _各挑的(夾, 做們) -> int:
    數的 = dict((x.split('=', 1) for x in (夾.問('各挑一個', '數了哪些東西')[0] or '').split('、') if x))
    if 做們 or 夾.問('', '還說了幾句別的')[0] != '1' or len(數的) < 2 or (not all(數的.values())) or {*數的} & ({'dollar', 'cent'} | 查.用處的字('一段時間')):
        raise ValueError('各從哪幾樣裡面挑，沒讀到')
    幾 = 1
    for 多 in 數的.values():
        if (n := 夾.幾個(f'How many {多} are there?')) is None or n.denominator != 1:
            raise ValueError(f'有幾個 {多}，還數不出來')
        幾 *= int(n)
    return 幾

def _職位的(求, 夾, 做們) -> int:
    怎, *餘 = 求['式'].split(' ')
    if 怎 != '職位' or 做們:
        raise ValueError('前面沒說從哪裡選')
    名, 多 = 算機率._一批(夾.問('', '數了哪些東西')[0] or '', '', '')
    全 = 夾.幾個(f'How many {多} are there?')
    if 全 is None or 全.denominator != 1 or 全 < int(餘[0]):
        raise ValueError(f'有幾個 {多}，還數不出來')
    幾 = 1
    for k in range(int(餘[0])):
        幾 *= int(全) - k
    return 幾

def _合(v, 樣: str) -> bool:
    if '/' in 樣:
        return any((_合(v, x) for x in 樣.split('/')))
    if not isinstance(v, int):
        return v == 樣
    if 樣 in ('偶', '奇'):
        return v % 2 == (樣 == '奇')
    if 樣 == '質':
        return v > 1 and all((v % k for k in range(2, v)))
    if 樣[0] == '倍':
        return v % int(樣[1:]) == 0
    for 比, 做 in (('>=', int.__ge__), ('<=', int.__le__), ('>', int.__gt__), ('<', int.__lt__), ('=', int.__eq__)):
        if 樣.startswith(比):
            return 做(v, int(樣[len(比):]))
    return False

def _合式(果: tuple, 式: str, 各能) -> bool:
    怎, *餘 = 式.split(' ')
    if 怎 == '全部':
        return True
    if 怎 == '和':
        return _合(sum(果), 餘[0])
    if 怎 in ('一樣', '不一樣'):
        return len({*果}) == (1 if 怎 == '一樣' else len(果))
    if 怎 == '順':
        return all((_合(v, 樣) for v, 樣 in zip(果, 餘)))
    if 怎 == '各':
        return all((sum((_合(v, 樣) for v in 果)) == int(n) for n, 樣 in zip(餘[::2], 餘[1::2])))
    n = sum((_合(v, 餘[1]) for v in 果))
    k = int(餘[0])
    return {'至少': n >= k, '至多': n <= k, '剛好': n == k, '都': n == len(果), '一個': n == 1}[怎]

def _說得通(式: str, 每次能: list) -> None:
    怎, *餘 = 式.split(' ')
    次 = len(每次能)
    if 怎 == '全部':
        return
    if 怎 in ('和', '一樣', '不一樣'):
        if 次 < 2 or (怎 == '和' and (not all((isinstance(v, int) for 能 in 每次能 for v in 能)))) or (len({tuple(能) for 能 in 每次能}) > 1 and 怎 != '和'):
            raise ValueError('要加起來、要比一樣的是哪幾個，對不上')
        return
    樣們 = 餘 if 怎 == '順' else 餘[1::2]
    if any(('@' in x for x in 樣們)) and (not all(('@' not in x for x in 樣們))):
        raise ValueError(f"問的是 {樣們[0].partition('@')[2]}，前面沒有")
    for i, x in enumerate(樣們):
        能的 = 每次能[i:i + 1] if 怎 == '順' else 每次能
        if any((not any((_合(v, y) for 能 in 能的 for v in 能)) for y in x.split('/'))):
            raise ValueError(f'沒有 {x} 這一種')
    if 怎 == '順' and len(餘) != 次 or (怎 == '各' and sum(map(int, 餘[::2])) != 次) or (怎 == '一個' and 次 != 1) or (怎 in ('都', '剛好', '至少', '至多') and int(餘[0]) > 次) or (怎 == '都' and 次 < 2) or (怎 == '都' and 餘[0] not in ('0', str(次))):
        raise ValueError('要幾個是那樣，說得不清楚')
    if 怎 == '各' and any((sum((_合(v, x) for x in 樣們)) > 1 for 能 in 每次能 for v in 能)):
        raise ValueError('兩種會重疊，不知道怎麼數')

def _丟的(求, 做們, 標) -> tuple:
    每次能 = []
    for d in 做們 or [{'哪種': '轉', '面': '', '幾次': '1', '放回': ''}]:
        if d['哪種'] == '幣':
            能 = ['正', '反']
        elif d['哪種'] == '骰' and (not 標):
            能 = [*range(1, int(d['面']) + 1)]
        elif 標 and d['哪種'] in ('轉', '抽'):
            能 = [*range(int(標[0]['從']), int(標[0]['到']) + 1)]
        else:
            raise ValueError('有哪幾種結果，沒說')
        每次能 += [能] * int(d['幾次'])
    不放回 = any((d['哪種'] == '抽' for d in 做們)) and len(每次能) > 1
    if 不放回 and any((d['放回'] == '放回' for d in 做們)):
        不放回 = False
    if 不放回 and 求['問'] == '幾種':
        raise ValueError('抽出來的要不要分先後，沒說')
    _說得通(求['式'], 每次能)
    全 = 1
    for 能 in 每次能:
        全 *= len(能)
    if 全 > 300000:
        raise ValueError('種類太多，列不完')
    果們 = [果 for 果 in itertools.product(*每次能) if not 不放回 or len({*果}) == len(果)]
    return (sum((_合式(果, 求['式'], 每次能) for 果 in 果們)), len(果們))

def _抽的(求, 做們, 夾) -> tuple:
    次, 放 = (sum((int(d['幾次']) for d in 做們)), {d['放回'] for d in 做們 if d['放回']})
    名 = next((d['名'] for d in 做們 if d['名']), '')
    if len(放) > 1 or 求['問'] == '幾種' or len({d['名'] for d in 做們 if d['名']}) != 1:
        raise ValueError('怎麼抽的，沒讀到')
    怎, *餘 = 求['式'].split(' ')
    if 怎 not in ('至少', '至多', '剛好', '都', '一個', '各', '順'):
        raise ValueError('抽出來的要怎樣，還不會')
    if 夾.問(名, '有沒有好幾個容器')[0] == '有' or 夾.問('', '有沒有比大小')[0] == '有':
        raise ValueError('不只一個袋子，或大小不一樣')
    if any(('@' in x and x.partition('@')[2] != 名 for x in 餘)):
        raise ValueError('問的跟抽的不是同一種東西')
    名, 多 = 算機率._一批(夾.問(名, '數了哪些東西')[0] or '', 名, '')
    餘 = [x.partition('@')[0] for x in 餘]
    式 = ' '.join([怎, *餘])
    有, 總們 = ({}, set())
    for x in dict.fromkeys((y for z in 餘 if not z.isdigit() for y in z.split('/'))):
        try:
            有[x], 總 = 算機率._數({'樣': x, '名': 名, '是': '是', '成': ''}, 名, 多, 夾)
        except ValueError as e:
            raise ValueError(f'題目沒說：{x} 的有幾個' if '還數不出來' in str(e) else str(e)) from e
        總們.add(總)
    if len(總們) != 1 or sum(map(int, 有.values())) > (總 := int(總們.pop())) or (len(有) > 1 and (not 算機率._不會重疊([*有]))):
        raise ValueError('各有幾個，數得不一樣')
    有 = {**{k: int(v) for k, v in 有.items()}, '': 總 - sum(map(int, 有.values()))}
    if 次 > 總 and '放回' not in 放:
        raise ValueError('抽的比有的還多')
    每次能 = [[*有]] * 次
    _說得通(式, 每次能)
    中 = 全 = 0
    for 果 in itertools.product(*每次能):
        份, 剩 = (1, dict(有))
        for v in 果:
            份 *= max(剩[v], 0)
            if '放回' not in 放:
                剩[v] -= 1
        全 += 份
        中 += 份 * _合式(果, 式, 每次能)
    return (中, 全)
