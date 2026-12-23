# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction
from pathlib import Path
_表 = json.loads((Path(__file__).resolve().parent / '觸發.json').read_text(encoding='utf-8'))
_名 = '比例子群句'

def _幹們(片: str) -> tuple:
    import 每句出事實 as M
    return tuple((M._幹(w) for w in 片.lower().split()))

def _比(句: str):
    s = 句.strip()
    if (後 := re.match(_表['句型']['比在後'], s)):
        們 = re.split(',? and |, ', 後['們'])
        尾 = 們[-1].split()
        if len(尾) == 2 and all((' ' not in x and (not x.endswith('s')) for x in 們[:-1])):
            們 = [f'{x} {尾[1]}' for x in 們[:-1]] + [們[-1]]
        s = f"The ratio of {' to '.join(們)} in the {後['處']} is {後['r']}."
    m = re.match(_表['句型']['比'], s)
    if not m:
        return None
    們 = [re.sub('^the ', '', x) for x in re.split(' to ', m['們'].lower())]
    份 = [int(x) for x in re.findall('\\d+', m['r'])]
    if len(們) != len(份) or 0 in 份 or len({_幹們(x) for x in 們}) != len(們):
        return None
    if 後:
        import 大類小類
        尾們 = [x.split()[-1] for x in 們]
        if any((大類小類._是一種(甲, 乙) for 甲 in 尾們 for 乙 in 尾們 if 甲 != 乙)):
            return None
    return ([(x, _幹們(x)) for x in 們], 份, (m['處'] or '').lower())

class _群:

    def __init__(self, 組們, 份們, 處, 句號):
        self.組們, self.份們, self.處 = (組們, 份們, 處)
        self.鍵們 = [k for _, k in 組們]
        self.比句 = 句號
        self.起, self.現 = ({}, {})
        self.總 = None
        self.總字 = None
        self.事 = []
        self.讀過 = set()
        self.變過 = False

def _取群(讀者):
    群 = getattr(讀者, '比例子群', None)
    if 群 is not None:
        return 群
    句們 = getattr(讀者, '句們', None) or []
    比們 = [(i, r) for i, s in enumerate(句們) if (r := _比(s))]
    if 比們 and re.match(_表['句型']['比在後'], 句們[比們[0][0]].strip()):
        鍵 = {k[-1] for k in (_幹們(x) for x, _ in 比們[0][1][0])}
        import 每句出事實 as M
        for i, s in enumerate(句們[:-1]):
            if i != 比們[0][0] and any((M._幹(w) not in 鍵 for w in re.findall('(?<![\\w.])\\d+ ([a-z]+)', s) if w not in ('of', 'more', 'red'))) and (not re.search(f"\\b(?:{'|'.join(map(re.escape, 鍵))})", s)):
                return None
    if len(比們) != 1:
        return None
    i, (組們, 份們, 處) = 比們[0]
    群 = 讀者.比例子群 = _群(組們, 份們, 處, i)
    簿 = 讀者.簿
    群.物 = 簿.物號(組們[0][1][-1] if len({k[-1] for k in 群.鍵們}) == 1 else 'member')
    for k in 群.鍵們:
        名 = 簿.新量名('組')
        簿.量名[名] = None
        群.起[k] = 群.現[k] = 名
    群.總 = 簿.新量名('總')
    簿.量名[群.總] = None
    讀者.教材問標 = list(getattr(讀者, '教材問標', None) or []) + [{'_比例鍵': _名, '優先': True, '選': lambda q, _讀者=讀者: _問(_讀者, q)}]
    return 群

def _寫(讀者, 句號, *行):
    import 教材
    簿 = 讀者.簿
    ID = f'RG{句號}.{len(簿.事實)}'
    簿.事實.append((行[0], ID, getattr(讀者, 't', 0)) + tuple(行[1:]))
    簿.行角色[ID] = f'角色=比例子群 句{句號}'
    教材.註(簿, ID, _名)

def _新(簿, 前):
    名 = 簿.新量名(前)
    簿.量名[名] = None
    return 名

def _登(讀者, 句號, x, 量, 物):
    讀者.簿.數格[句號, x[0]] = {'格': 量, '值': x[2], '文': x[3], '主': '*', '物': 物, '角色': '比例數'}

def _實詞(片: str) -> frozenset:
    import 共用前處理
    虛 = set(_表['問虛詞'])
    return frozenset((共用前處理.原形(w) for w in re.findall('[a-z]+', 片.lower()) if w not in 虛))

def _組式(群) -> str:
    們 = set()
    for 原, k in 群.組們:
        們 |= {原, ' '.join(原.split()[:-1] + [k[-1]])}
    return '(?:' + '|'.join(sorted(map(re.escape, 們), key=len, reverse=True)) + ')'

def _合稱(群, 字: str, 處: str):
    from 常識 import 集合
    a = [' '.join(原.split()[:-1] + [k[-1]]) for 原, k in 群.組們]
    return all((集合.合稱(a[i], a[i + 1], 字, 處 or None)['值'] == 1 for i in range(len(a) - 1)))

def _謂種(群, 謂: str):
    處 = '|'.join(map(re.escape, set(_表['場所詞']) | ({群.處} if 群.處 else set())))
    for 種 in ('移出', '移入'):
        if re.fullmatch(f"(?:{_表[種 + '謂語']})(?: (?:(?:from|to|in|into|out of) )?the (?:{處}))?", 謂.lower().strip()):
            return 種
    return None

def 讀(讀者, 句號: int, 句: str):
    import 每句出事實 as M
    群 = _取群(讀者)
    if 群 is None:
        return '不歸'
    s = 句.strip()
    簿 = 讀者.簿
    if 句號 in 群.讀過:
        return '不歸'
    數 = M._數們(句)
    if 句號 == 群.比句:
        if len(數) != len(群.份們):
            return '不歸'
        u = _新(簿, '每份')
        for x, k, p in zip(數, 群.鍵們, 群.份們):
            _寫(讀者, 句號, '比較', 群.起[k], u, 群.物, '倍', Fraction(p))
            _登(讀者, 句號, x, 群.起[k], 群.物)
        _寫(讀者, 句號, '加總', 群.總, [群.起[k] for k in 群.鍵們])
        群.讀過.add(句號)
        return None
    全 = '(?:the )?' + '(?:,? and |, )'.join((re.escape(' '.join(x.split())) for x, _ in 群.組們))
    s = re.sub(f'(?i)(?<=\\d ){全}(?= (?:altogether|in total|in all)\\b)', 'items', s)
    m = re.match(_表['句型']['數量'], s)
    if m and len(數) == 1:
        k = _幹們(m['o'])
        處 = 群.處 or (m['處'] or m['主'] or '').lower()
        if k in 群.鍵們:
            格 = 群.起[k]
        elif k == _幹們('items') and s != 句.strip():
            格, 群.總字 = (群.總, k[0])
        elif len(k) == 1 and _合稱(群, m['o'].lower(), 處 or 'class'):
            格, 群.總字, 群.處 = (群.總, k[0], 處)
        else:
            return f"【不支援】比例子群：「{m['o']}」不是其中一組，也查不到是各組的合稱"
        if 群.變過 or 簿.量名[格] is not None:
            return '【不支援】比例子群：同一份量給了兩次，或變動後才給量'
        簿.量名[格] = 數[0][2]
        _登(讀者, 句號, 數[0], 格, 群.物)
        群.讀過.add(句號)
        return None
    事 = _事件(群, s, 數)
    if not 事:
        return '不歸'
    if isinstance(事, str):
        return 事
    種, 片們, 謂 = 事
    帳, 實 = ({}, _實詞(謂))
    if not 實 or any((x[0] == 實 and x[1].keys() & {p[0] for p in 片們} for x in 群.事)):
        return '【不支援】比例子群：同一組同一個謂語說了兩次'
    for k, 分, 件, x in 片們:
        前 = 群.現[k]
        部 = _新(簿, '部分')
        if 分 is not None:
            if not 0 <= 分 <= 1:
                return f'【規則守門】「{謂}」的那一份占 {分}，超過全部（不猜）'
            _寫(讀者, 句號, '比較', 部, 前, 群.物, '倍', 分)
        else:
            簿.量名[部] = Fraction(件)
        if x:
            _登(讀者, 句號, x, 部, 群.物)
        if 種 == '移入':
            後 = _新(簿, '後')
            _寫(讀者, 句號, '加總', 後, [前, 部])
            帳[k] = (部, None)
        else:
            後 = _新(簿, '其餘')
            _寫(讀者, 句號, '加總', 前, [部, 後])
            帳[k] = (部, 後)
        if 種:
            群.現[k] = 後
            群.變過 = True
    舊 = next((x for x in 群.事 if x[0] == 實 and x[2] == 種), None)
    if 舊:
        舊[1].update(帳)
    else:
        群.事.append((實, 帳, 種))
    群.讀過.add(句號)
    return None

def _事件(群, s: str, 數):
    import 每句出事實 as M
    組 = _組式(群)
    分 = M._分片.replace('(?P<f>', '(?:')

    def 量(字):
        return (None, int(字)) if 字.isdigit() else (M._分值(字.lower()), None)
    片 = _表['句型']['片'].replace('{分}', 分).replace('{組}', 組)
    m = re.match(_表['句型']['分片謂'].replace('{片}', 片), s)
    if m:
        片們 = []
        for p in re.finditer(f'(?i)(?P<q>{分}|\\d+) of the (?P<g>{組})', m['片']):
            頭 = m.start('片') + p.start()
            x = [y for y in 數 if 頭 <= y[0] < m.start('片') + p.end()]
            if len(x) > 1 or (not x and p['q'].lower() != 'half'):
                return None
            片們.append((_幹們(p['g']), *量(p['q']), x[0] if x else None))
        if len({p[0] for p in 片們}) != len(片們) or sum((p[3] is not None for p in 片們)) != len(數):
            return None
        種 = _謂種(群, m['謂'])
        return (None if 種 == '移入' else 種, 片們, m['謂'])
    m = re.match(_表['句型']['進出'].replace('{組}', 組), s)
    if m and len(數) == 1:
        種 = _謂種(群, m['謂'])
        if 種 is None or (種 == '移出' and m['更']) or (種 == '移入' and (not m['更'])):
            return '【不支援】比例子群：這幾個是原來的還是新來的，句子沒說清楚'
        return (種, [(_幹們(m['組']), None, int(m['n']), 數[0])], m['謂'])
    for 種 in ('移出', '移入'):
        動 = '|'.join(map(re.escape, sorted(_表['主動' + 種], key=len, reverse=True)))
        m = re.match(_表['句型']['主動'].replace('{動}', 動).replace('{組}', 組).replace('{分}', 分), s)
        if m and len(數) == (0 if m['量'].lower() == 'half' else 1):
            f, n = 量(m['量'])
            if f is not None and (not m['of']) or (種 == '移入' and m['of']) or (種 == '移出' and m['更']):
                return None
            return (種, [(_幹們(m['組']), f, n, 數[0] if 數 else None)], m['動'])
    return None

def _問(讀者, q: str):
    import 共用前處理
    import 每句出事實 as M
    群 = getattr(讀者, '比例子群', None)
    if 群 is None:
        return None
    句們 = getattr(讀者, '句們', None) or []
    if len(群.讀過) != len(句們) - 1:
        return '【不支援】比例子群：有句子不是這裡讀的，現量可能漏變動'
    m = re.match(_表['問頭'], q.strip())
    if not m:
        return '【不支援】比例子群：問句沒認得'
    身 = re.sub("(?i)n't\\b", ' not', q.strip()[m.end():])
    詞 = re.findall('[a-z]+', 身.lower())
    幹 = [M._幹(w) for w in 詞]
    用, 位 = (set(), [])
    for k in sorted(群.鍵們, key=len, reverse=True):
        for i in range(len(幹) - len(k) + 1):
            if tuple(幹[i:i + len(k)]) == k and (not 用 & set(range(i, i + len(k)))):
                位.append((i, k))
                用 |= set(range(i, i + len(k)))
                break
    位.sort()
    if not 位:
        同 = 群.鍵們[0][-1] if len({k[-1] for k in 群.鍵們}) == 1 else None
        合 = [i for i, w in enumerate(幹) if w in (群.總字, 同) or _合稱詞(群, 詞[i])]
        if not 合:
            return '【不支援】比例子群：問句說的不是這幾組'
        用.add(合[0])
        求 = list(群.鍵們)
    else:
        求 = [k for _, k in 位]
    餘 = [w for i, w in enumerate(詞) if i not in 用 and w not in _表['問虛詞'] and (w != 群.處)]
    否 = 'not' in 餘
    餘 = [w for w in 餘 if w != 'not']
    簿 = 讀者.簿
    if len(位) == 2 and sorted(餘) in (['more', 'than'], ['fewer', 'than']) and (not 否):
        甲, 乙 = (群.現[求[0]], 群.現[求[1]])
        if 'fewer' in 餘:
            甲, 乙 = (乙, 甲)
        差 = _新(簿, '差')
        _寫(讀者, '問', '加總', 甲, [乙, 差])
        return ('量', 差)
    if len(位) >= 2:
        return '【不支援】比例子群：問句說到兩組，不是問相差'
    if not 餘 or set(餘) <= set(_表['狀態詞']):
        if 否 or (餘 and (not 群.變過)):
            return '【規則守門】問剩下，但題目沒說哪一組少掉（不猜）'
        return _合(讀者, [群.現[k] for k in 求])
    if set(餘) & set(_表['起始詞']):
        return '【不支援】比例子群：問起始' if 否 or len(餘) > 1 else _合(讀者, [群.起[k] for k in 求])
    實 = {共用前處理.原形(w) for w in 餘}
    中 = [x for x in 群.事 if 實 <= x[0]]
    if len(中) != 1:
        return '【不支援】比例子群：問句說的事對不上哪一句'
    帳 = 中[0][1]
    缺 = [k for k in 求 if k not in 帳 or (否 and 帳[k][1] is None)]
    if 缺:
        return f"【規則守門】題目沒說 {'、'.join((' '.join(k) for k in 缺))} 有多少「{' '.join(餘)}」（不猜）"
    return _合(讀者, [帳[k][1 if 否 else 0] for k in 求])

def _合稱詞(群, 字: str) -> bool:
    return len(字) > 3 and 字 not in _表['問虛詞'] and bool(_合稱(群, 字, 群.處 or 'class'))

def _合(讀者, 量們):
    if len(量們) == 1:
        return ('量', 量們[0])
    和 = _新(讀者.簿, '問和')
    _寫(讀者, '問', '加總', 和, 量們)
    return ('量', 和)
