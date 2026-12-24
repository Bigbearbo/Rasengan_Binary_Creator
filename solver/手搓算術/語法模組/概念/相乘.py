# -*- coding: utf-8 -*-
from __future__ import annotations
from collections import namedtuple
from fractions import Fraction as F
from functools import lru_cache
import 螺旋語 as 語
量 = namedtuple('量', '物 值 樣 情 從 深 趟 段 群 位', defaults=(None, 0, '', ()))
率 = namedtuple('率', '底 物 每幾 值 樣 情 從 深 趟 段 久 群 位 限 明', defaults=(None, 0, None, '', (), False, False))
_錢, _無 = ('錢', frozenset())
_有的 = {'': '', '有': '', '發生': ''}
_是個數 = ('有', '要', '打算', '能', '必須', '還沒', '沒說')

@lru_cache(None)
def _單位(名: str):
    import 單位換算
    return 單位換算.單位(名) if 名 else None

def _是時間(名: str) -> bool:
    import 文法部件
    return '時間' in 文法部件.型別(名)

def _換(值: F, 從: str, 到: str):
    if 從 == 到:
        return 值
    甲, 乙 = (_單位(從), _單位(到))
    return 值 * F(甲.factor) / F(乙.factor) if 甲 and 乙 and (甲.dim == 乙.dim) else None

def _數(字):
    try:
        return F(字)
    except (ValueError, ZeroDivisionError, TypeError):
        return None

def _情(字: str) -> frozenset:
    字 = _有的.get(字, 字)
    return frozenset({字}) if 字 else _無

def _在(d) -> tuple:
    return (d['數位'],) if d.get('數位') else ()

def _每份(d, 號, k):
    if d['怎麼'] == '沒說':
        return None
    if d['怎麼'] != '裝' or _數(d['值']) is None:
        return {'最多': '說的是最多裝幾個，不是真的有', '均分': '一個底多少還不知道，要用一共去除'}.get(d['怎麼'], '一個底多少不是一個數')
    久 = d['每多久'].split(' ', 1) if d.get('每多久') else None
    if d['底'] == d['物'] and _數(d.get('底幾個') or 1) == 1:
        return '一個底配的是同一種東西'
    if 久 and (len(久) != 2 or not _數(久[0])):
        return '每多久看不懂'
    return 率(d['底'], d['物'], _數(d.get('底幾個') or 1), _數(d['值']), frozenset(d.get('底樣', '').split()), _無, (號,), 0, 久=(_數(久[0]), 久[1]) if 久 else None, 群=d.get('底號', ''), 明='底樣' in d)

def _價(d, 號, k):
    if not d['東西']:
        return '哪樣東西的價沒寫'
    if d['時候'] not in ('', '成交'):
        return '價錢變過，用哪一個由指揮選'
    if _數(d['元']) is None or not _數(d.get('每幾') or 1):
        return '這是合起來的價，一個多少不知道'
    樣 = frozenset(d.get('樣', '').split())
    if d.get('每') and d['每'] != d['東西']:
        return 率(d['每'], _錢, _數(d.get('每幾') or 1), _數(d['元']), 樣 | {d['東西']}, _無, (號,), 0, 位=_在(d))
    return 率(d['東西'], _錢, _數(d.get('每幾') or 1), _數(d['元']), 樣, _無, (號,), 0, 位=_在(d))

def _趟(d, 號, k):
    誰, 情 = ((k, d['誰'], d['動']), _情(d.get('情形', '')))
    if _數(d['值']) is None:
        return '多少不是一個數'
    if d['哪種'] == '快':
        return 率(d['每'], d['單位'], _數(d['每幾'] or 1), _數(d['值']), _無, 情, (號,), 0, 誰)
    return 量(d['單位'], _數(d['值']), _無, 情, (號,), 0, 誰)

def _有(d, 號, k):
    if d['情形'] == '每':
        return None
    if _數(d['值']) is None or d['情形'] not in _是個數:
        return f"這筆是「{d['情形']}」，不是有幾個"
    樣 = frozenset(d['樣'].split())
    if d.get('單位'):
        return 量(d['單位'], _數(d['值']), 樣 | {d['名']}, _情(d['情形']), (號,), 0, 位=_在(d))
    return 量(d['名'], _數(d['值']), 樣, _情(d['情形']), (號,), 0, 群=d.get('號', ''), 位=_在(d))

def _大小(d, 號, k):
    if d['哪種'] not in ('重', '多久', '長', '沒說') or d['冪'] != '1' or (not d['名']) or (_數(d['值']) is None):
        return None
    return 率(d['名'], d['單位'], F(1), _數(d['值']), _無, _無, (號,), 0, 群=f"{d['誰']}@{k + 1}", 限=True)

def _帶(d, 號, k):
    if _數(d['值']) is None:
        return '一個帶幾個不是一個數'
    return 率(d['誰'], d['部'], F(1), _數(d['值']), _無, _無, (號,), 0)
_翻 = {'每份': _每份, '價': _價, '趟': _趟, '有': _有, '帶': _帶, '大小': _大小}

def _收(句們: list) -> tuple:
    率們, 量們, 沒 = ([], [], [])
    for k, 行們 in enumerate(句們):
        for i, 行 in enumerate(行們):
            if 語.種類(行) not in _翻:
                continue
            x = _翻[語.種類(行)](語.取欄([行], 語.種類(行))[0], f'{k}.{i}', k)
            if isinstance(x, str):
                沒.append(語.行('沒乘', x, f'{k}.{i}'))
            elif x:
                (率們 if isinstance(x, 率) else 量們).append(x)
    裝 = {}
    for d in 語.取欄([行 for 行們 in 句們 for 行 in 行們], '每份'):
        if d['怎麼'] == '沒說':
            裝.setdefault(d['底號'], set()).add(d['物'])
    量們 = [x._replace(樣=x.樣 | 裝[x.群]) if x.群 in 裝 else x for x in 量們]
    都裝 = {物 for 們 in 裝.values() for 物 in 們}
    率們 = [r._replace(樣=r.樣 | {r.物}) if r.物 in 都裝 and any((d == r.底 for d in {x.物 for x in 量們 if x.群 in 裝})) else r for r in 率們]
    同 = {}
    for r in sorted(率們, key=lambda r: r.限):
        同.setdefault(r._replace(從=r.從[0].split('.')[0], 群='', 位=(), 限=False, 明=False), r)
    return (*_分段(list(同.values()), 量們), 沒)

def _分段(率們: list, 量們: list) -> tuple:
    for 趟 in dict.fromkeys((r.趟 for r in 率們 if r.趟)):
        快 = [x for x in 率們 if x.趟 == 趟]
        久 = [x for x in 量們 if x.趟 == 趟 and any((_換(x.值, x.物, r.底) is not None for r in 快))]
        if min(len(快), len(久)) > 1:
            段 = {id(x): i if len(快) == len(久) else -i for 們 in (快, 久) for i, x in enumerate(們, 1)}
            率們 = [x._replace(段=段.get(id(x), 0)) for x in 率們]
            量們 = [x._replace(段=段.get(id(x), 0)) for x in 量們]
    return (率們, 量們)

def _同一批(r, 甲, 率們, 量們) -> bool:
    if set(r.從) & set(甲.從) or set(r.位) & set(甲.位):
        return False
    幾段 = sum((x.趟 is not None for x in 量們))
    if r.趟 is None and 甲.趟:
        return bool(r.從[1:]) and 幾段 == 1
    if r.趟 and 甲.趟 is None:
        return False
    if r.趟:
        有伴 = lambda 趟, 們: any((x.趟 == 趟 for x in 們))
        if r.趟 == 甲.趟:
            return r.段 == 甲.段 >= 0
        return not 有伴(r.趟, 量們) and (not 有伴(甲.趟, 率們)) and (r.趟[1] == 甲.趟[1]) and (sum((x.趟 is not None for x in 率們)) == 1)
    if not r.群 or not 甲.群:
        return True
    同字 = [x for x in 量們 if x.群 and x.物 == 甲.物]
    if r.限 or r.群 == 甲.群:
        return r.群 == 甲.群
    幾群 = lambda 群: len({x.群 for x in 同字 if x.群.split('@')[-1] == 群.split('@')[-1]})
    return (r.明 or max(幾群(甲.群), 幾群(r.群)) < 2) and all((甲.值 <= x.值 for x in 同字 if x.群 == r.群))

def _幾個底(甲, r):
    if not r.樣 <= 甲.樣 or (甲.物 != r.底 and _是時間(r.底) and _是時間(r.物)):
        return None
    return _換(甲.值, 甲.物, r.底)

def 乘(句們: list) -> list:
    率們, 量們, 出 = _收(句們)
    說 = {}
    for r in 率們:
        if r.趟 is None:
            說.setdefault((r.底, r.物, r.樣), set()).add((r.值 / r.每幾, r.久))
    重 = {k for k, v in 說.items() if len(v) > 1}
    出 += [語.行('沒乘', f'每個 {r.底} 有幾個 {r.物} 說了不只一種', r.從[0]) for r in 率們 if r.趟 is None and (r.底, r.物, r.樣) in 重]
    率們 = [r for r in 率們 if r.趟 is not None or (r.底, r.物, r.樣) not in 重]
    量全, 率全, 做過 = (list(量們), list(率們), set())
    while (新 := [(甲, r) for 甲 in 量全 for r in 率全 if (甲, r) not in 做過]):
        for 甲, r in 新:
            做過.add((甲, r))
            從, 位 = ((*甲.從, *r.從), (*甲.位, *r.位))
            if not _同一批(r, 甲, 率們, 量們) or (幾 := _幾個底(甲, r)) is None:
                continue
            值, 深, 情, 源 = (幾 * r.值 / r.每幾, max(甲.深, r.深) + 1, 甲.情 | r.情, ' '.join(sorted(從)))
            if r.久:
                率全.append(率(r.久[1], r.物, r.久[0], 值, _無, 情, 從, 深, 位=位))
                出.append(語.行('乘', r.物, 值 / r.久[0], r.久[1], '、'.join(sorted(情)), 源, 深))
            else:
                量全.append(量(r.物, 值, _無, 情, 從, 深, 位=位))
                出.append(語.行('乘', r.物, 值, '', '、'.join(sorted(情)), 源, 深))
    return 出

def 除(句們: list, 底: str, 物共: list) -> list:
    出 = []
    for 物, 值, 號 in 物共:
        for r in _收(句們)[0]:
            if r.底 == 底 and r.值 and (not r.久) and ((幾 := _換(F(值), 物, r.物)) is not None):
                出.append(語.行('除', 底, 幾 / r.值 * r.每幾, ' '.join(sorted((號, *r.從))), 1))
    return 出
