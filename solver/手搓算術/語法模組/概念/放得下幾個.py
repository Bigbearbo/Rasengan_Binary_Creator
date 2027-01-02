# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from .傳行 import 清憑
from .排著 import _單位 as 單位是
from .數之間 import 片們
我 = '放得下幾個'

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

class _句:

    def __init__(self, 底: list):
        self.片 = 片們(底)
        self.原 = {x for p in self.片 for x in (p.原, p.字)}
        樣 = {d['情形'] for d in 語.取欄(底, '動')}
        界 = {d['哪種'] for d in 語.取欄(底, '用處')}
        self.能, self.必, self.最多, self.最少 = ('能' in 樣, '必須' in 樣, '最多' in 界, '最少' in 界)
        self.角, self.除 = ([d['依據'] for d in 語.取欄(底, '角')], any((d['怎麼跟'] == '除了' for d in 語.取欄(底, '數'))))
        self.占比位 = {int(d['位']) for d in 語.取欄(底, '數') if d['位'] and d.get('乘') == '*'}
        self.數 = [k for k, p in enumerate(self.片) if p.種 == '數' and p.值 != 'x' and (p.值 != 0 or p.位 in self.占比位) and (p.字 not in ('what', 'how many', 'how much'))]

@lru_cache(1)
def 每字() -> frozenset:
    from 基本 import 查
    return 查.用處的字('每一個') - 查.用處的字('一個') - {'per'} | {'apiece'}

@lru_cache(1)
def _錢字() -> frozenset:
    from 基本 import 查
    return 查.用處的字('錢的單位')

def _付出去(動們) -> bool:
    import 文法部件
    return any((文法部件.動型(v)[0] in ('交出去', '用錢換進來', '用錢換出去') for v in 動們 if v not in 字表()['裝得下']))

def _放進去(動們) -> bool:
    import 文法部件
    return any((文法部件.動型(v)[0] == '放' for v in 動們))

def _錢(片, k: int) -> bool:
    return 片[k].字.startswith('$') or (k + 1 < len(片) and 片[k + 1].原 in _錢字())

def _量(片, k: int) -> tuple:
    import 單位換算
    p = 片[k]
    if _錢(片, k):
        分 = k + 1 < len(片) and 片[k + 1].原 == 'cent'
        return (p.值 / 100 if 分 else p.值, '錢', k + 1 + (not p.字.startswith('$')))
    if k + 1 >= len(片) or 片[k + 1].種 in ('數', '動'):
        return (p.值, '', k + 1)
    類, 單 = 單位是(片[k + 1].原)
    if not 類:
        return (p.值, 片[k + 1].原, k + 2)
    準 = {'重量': 'gram', '容量': 'milliliter', '體積': 'milliliter', '時間': 'minute', '長度': 'centimeter'}.get(類)
    倍 = 單位換算.倍(單, 準) if 準 else None
    return (p.值 * F(倍), 準, k + 2) if 倍 else (p.值, 單, k + 2)

def _前面的東西(片, k: int, 數們) -> str:
    for j in range(k - 1, -1, -1):
        if 片[j].種 == '詞' and (not 單位是(片[j].原)[0]) and (片[j].原 not in _錢字()):
            return 片[j].原
        if j in 數們 and 片[j].值 != 1:
            return ''
    return ''

def _一個數(這: _句, k: int):
    片, 表, 原, 數們 = (這.片, 字表(), 這.原, 這.數)
    值, 單, 後 = _量(片, k)
    if not 單 and (not 原 & 表['占著']):
        return None
    序 = 數們.index(k)
    前段, 後段 = (片[數們[序 - 1] + 1 if 序 else 0:k], 片[後:數們[序 + 1] if 序 + 1 < len(數們) else len(片)])
    名, 前, 前動, 後們 = (_前面的東西(片, k, 數們), {q.原 for q in 前段}, [q.原 for q in 前段 if q.種 == '動'], {q.原 for q in 後段})
    if not 名 and k >= 2 and ('hold' in 前) and 單位是(片[k - 2].原)[0]:
        名 = 片[k - 2].原
    if 後段 and 後段[0].原 == 'per':
        return ('個', 值, 單, 後段[1].原, '每') if len(後段) > 1 else None
    if 後段 and 後段[0].原 in 每字() or 前 & 每字():
        幾 = next((片[j].值 for j in 數們[:序] if 片[j + 1].原 == 名), None)
        return ('個', 值, 單, 名, '每' if 幾 is None else str(幾)) if 名 and 前動 else None
    if 單 == '錢' and (前 | 後們) & 表['固定的錢']:
        return ('占', 值, 單, '', '')
    if 這.最少 or 前 & 表['留著']:
        return ('留', 值, 單, '', '')
    if 這.最多 or (前 & 表['上限的名字'] and (前動 or not 序)) or (前 & 表['裝得下'] and 這.能):
        return ('限', 值, 單, 名, '')
    if (原 & 表['占著'] or (單 in 表['位子'] and 片[-1].原 in 表['人'])) and 序 + 1 == len(數們) and (not 前 & {'have', *表['用']}):
        return ('占', 值, 單, '', '')
    if 單 == '錢' and _付出去(前動) or ('spend' in 前動 and 單 == 'minute'):
        主 = next((q for q in 片[:k] if q.種 == '詞'), None) if 片[0].種 != '代' else None
        if 主:
            return ('占', 值, 單, 主.原, '誰花')
        return ('占', 值, 單, 名, '花')
    if 單 and (not 單位是(單)[0]) and (單 != '錢') and _付出去(前動):
        return ('買', 值, '', 單, '')
    if 前動 and 單位是(單)[0] and (_放進去(前動) or (單 == 'minute' and 片[0].種 == '代' and (not 名))):
        return ('占', 值, 單, '', '')
    if 'plus' in 後們 and 單 == '錢' or ('take' in 前動 and 'up' in 前 | {w for d in 這.角 for w in d.split()}) or 前 & 表['裡面有'] or ('weigh' in 前動 and (not 名) and ('already' in 前)):
        return ('占', 值, 單, '', '')
    if 'cost' in 前動 and 前段[-1].種 == '代':
        return ('占', 值, 單, '', '花')
    if 前 & 表['一個多少']:
        return ('個', 值, 單, 名, '用' if 前 & 表['用'] else '一個')
    if not 序 and k == 0 and 單 and ('be' in 後們 and 片[-1].原 in ('it', 'board', 'inside') or 'already' in 後們 or (單 in 表['人'] and 這.必)):
        return ('有', 值, 單, '', '裡面')
    if 前 & {'have', 'be'} | 前 & 表['裝得下']:
        return ('有', 值, 單, 名, '裡面' if 片[-1].原 in ('it', 'in') else '')
    return None

def 讀(句: str, 底: list) -> list:
    這 = _句(底)
    片, 數們 = (這.片, 這.數)
    if not 片:
        return []
    問 = 句.endswith('?')
    不行 = 數們[:1] == [0] and {'not', 'use'} <= 這.原
    if 這.除 or 這.原 & 字表()['看不懂'] - ({'free'} if 'time' in 這.原 else {'not'} if 不行 else set()):
        return [] if 問 or not 數們 else [語.行('放量', '不明', 片[數們[0]].字, '', '', '', '', '')]
    if 問:
        return _讀問(這)
    行們, 旁, 上 = ([], [], None)
    for k in 數們:
        東西 = k + 1 < len(片) and 片[k + 1].種 == '詞' and (not 單位是(片[k + 1].原)[0])
        if 東西 and (k + 2 in 數們 and _錢(片, k + 2) or (數們[-1] != k and 片[-1].原 in 每字())):
            旁.append(片[k])
            continue
        得 = _一個數(這, k)
        if 得 is None and 上 and (上[0] in ('占', '有')) and (not any((p.種 == '動' for p in 片[數們[數們.index(k) - 1]:k]))):
            得 = (上[0], *_量(片, k)[:2], *上[3:])
        if 得 is None:
            return [語.行('放量', '不明', 片[k].字, '', '', '', '', '')]
        if 片[k].位 in 這.占比位:
            if 得[0] != '占' or 得[4]:
                return [語.行('放量', '不明', 片[k].字, '', '', '', '', '')]
            得 = (*得[:4], '占比')
        上 = 得
        行們.append(語.行('放量', *得, 片[k].值, 片[k].位))
    if not 行們 or (旁 and (not any((語.拆(x)[1]['幾'] == '花' or 語.拆(x)[1]['幾'].isdigit() for x in 行們)))):
        return []
    return [*行們, *(x for d in 語.取欄(底, '疑') for x in 清憑(底, d, 我)), *(語.行('放量', '旁', '', '', '', '', p.值, p.位) for p in 旁)]

def _讀問(這: _句) -> list:
    片, 表, 原, 數們, 首 = (這.片, 字表(), 這.原, 這.數, 這.片[0].字)
    if 首 == 'how many':
        名們 = [k for k, p in enumerate(片) if p.種 == '詞']
        if not 名們:
            return []
        k = 名們[0]
        while 單位是(片[k].原)[0] and k - 1 in 數們 and (k + 1 < len(片)) and (片[k + 1].種 == '詞'):
            k += 1
        何, 最 = (片[k].原, 這.最多)
    elif 首 == 'what' and 'number' in 原 and 原 & 表['最大的']:
        k = next((i for i, p in enumerate(片) if p.原 == 'number')) + 2
        if k >= len(片):
            return []
        何, 最 = (片[k].原, True)
    elif 首 == 'what' and 原 & 表['最小的']:
        何, 最 = (片[-2 if 片[-1].種 == '動' else -1].原, False)
    else:
        return []
    if 何 in ('weight', 'money', 'time') or len(數們) > 1:
        return []
    行們 = []
    if 數們:
        if not 這.能:
            return []
        值, 單, _ = _量(片, 數們[0])
        p = 片[數們[0]]
        行們 = [語.行('放量', '限', 值, 單, '', '', p.值, p.位) if 單 == '錢' else 語.行('放量', '個', 值, 單, 何, '每', p.值, p.位)]
    if 'take' in 原 and 'fill' in 原 and (單位是(何)[0] == '時間'):
        何種 = '裝滿'
    elif 原 & {'need', 'require'} and (not 最):
        何種 = '要幾個'
    elif 何 in 表['位子'] and 原 & 表['空的']:
        何種 = '空的'
    elif 這.能 or 最 or 片[-1].原 == 'fit':
        何種 = '還能' if 'more' in 原 and (not 數們) else '幾個'
    else:
        return []
    誰 = ' '.join([*(p.原 for p in 片 if p.種 == '詞' and p.原 != 何), *(['代'] if any((p.種 == '代' and p.原 != 'it' for p in 片)) else [])])
    return [*行們, 語.行('求放量', 何種, 何, 誰, '', '')]

def 整場的錢(題: str) -> str:
    import 題文正規
    句們 = 題文正規.切句(題)
    if len(句們) < 3 or not 句們[-1].endswith('?'):
        return 題
    m = re.fullmatch('(?P<頭>.+? (?:has|have|had) (?:a budget of )?(?P<錢>\\$\\d[\\d,.]*|\\d+ dollars)) (?:to spend )?(?:on|for) (?:a|the|her|his|their|an) (?:[a-z]+ )?[a-z]+\\.', 句們[0])
    if not m or not re.search('\\bto spend\\b|\\bbudget\\b', 句們[0]):
        return 題
    出, 換過 = ([f"{m['頭']}."], False)
    for 句 in 句們[1:-1]:
        價 = re.fullmatch('The (?P<物>(?:[a-z]+ )?[a-z]+) costs? (?P<錢>\\$\\d[\\d,.]*|\\d+ dollars)\\.', 句)
        if 價 and 價['物'].split()[-1] not in 句們[-1]:
            出.append(f"{('They' if 句們[0].split()[1] == 'have' else 'She')} spends {價['錢']} on the {價['物']}.".replace('They spends', 'They spend'))
            換過 = True
        else:
            出.append(句)
    return ' '.join([*出, 句們[-1]]) if 換過 else 題

def 自己交代完(行們: list) -> bool:
    return any((語.種類(x) == '補好' for x in 行們))

def 補(行們: list, 回條們=()) -> list:
    求 = 語.取欄(行們, '求放量')[0]
    try:
        值, 怎 = _算(求, [d for d in 語.取欄(行們, '放量') if d['項'] != '旁'])
    except ValueError as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求放量', str(值), 怎, 我)]

def _是什麼(名: str) -> set:
    import 文法部件
    return {*文法部件.型別(名)} if 名 else set()

def _算(求: dict, 們: list) -> tuple:
    表, 何, 值 = (字表(), 求['名'], lambda d: F(d['值']))
    if (不 := [d['值'] for d in 們 if d['項'] == '不明']):
        raise ValueError(f'{不[0]} 說的是什麼，不知道')
    個 = [d for d in 們 if d['項'] == '個' and d['名'] == 何]
    別 = [d for d in 們 if d['項'] == '個' and d['名'] != 何]
    限, 有, 占, 留 = ([d for d in 們 if d['項'] == x] for x in ('限', '有', '占', '留'))
    if len(個) > 1:
        raise ValueError(f'一個 {何} 多少，沒說或說了好幾次')
    if any((d['項'] == '買' and (d['名'] == 何 or d['名'] not in [x['名'] for x in 別]) for d in 們)) or (求['何'] != '還能' and any((d['幾'] == '花' and d['名'] == 何 for d in 占))):
        raise ValueError('前面已經買過，那幾個怎麼算沒說清楚')
    for d in [d for d in 有 if 求['何'] not in ('要幾個', '裝滿') and d['名'] == 何 and (not 個) and (d['單'] != 何)]:
        個, 有 = ([d], [x for x in 有 if x is not d])
    if 求['何'] != '要幾個' and (not 個) and (not 單位是(何)[0]) and (何 not in 表['人'] | 表['坐位子的']) and (求['何'] == '幾個'):
        raise ValueError(f'一個 {何} 多少，沒說')
    來 = [d for d in 有 if d['單'] in 表['人']] if 求['何'] == '要幾個' else []
    有 = [d for d in 有 if d not in 來]
    for d in 別:
        if d['幾'].isdigit():
            占.append({**d, '值': str(值(d) * int(d['幾']))})
        elif (買 := [x for x in 們 if x['項'] == '買' and x['名'] == d['名']]):
            占.append({**d, '值': str(值(d) * sum(map(值, 買)))})
        elif d['幾'] == '用' or d['名'] in 求['誰'].split() or ('代' in 求['誰'].split() and '人' in _是什麼(d['名'])):
            占.append(d)
        elif d['幾'] != '每':
            raise ValueError(f"{d['名']} 算不算在裡面，沒說")
    有錢的 = {d['名'] for d in [*限, *有]}
    占 = [d for d in 占 if d['幾'] != '誰花' or d['名'] in 有錢的]
    if 限:
        占, 有 = ([*占, *有], [])
    elif 留 and len(占) == 1 and (not 有):
        限, 占 = (占, [])
    elif len(有) == 1 or (len(有) == 2 and 有[1]['幾'] == '裡面'):
        限, 占 = (有[:1], [*占, *有[1:]])
    if len(限) != 1 or len(留) > 1:
        raise ValueError('最多多少，沒說或說了好幾次')
    單, 扣 = (限[0]['單'], [*占, *留])
    if 求['何'] == '空的' and 單 not in 表['位子']:
        raise ValueError('上限不是位子')
    if 個 and 值(個[0]) <= 0:
        raise ValueError('每份要大於零')
    if any((d['幾'] == '占比' for d in 扣)):
        if len(扣) != 1 or 扣[0]['單'] not in ('', 單) or (not 0 <= 值(扣[0]) <= 1):
            raise ValueError('占比超界或有其他扣量，無法確定基數')
        扣 = [{**扣[0], '單': 單, '值': str(值(限[0]) * 值(扣[0]))}]
        if 值(扣[0]).denominator != 1 and (not 單位是(單)[0]):
            raise ValueError('一個一個數的東西，算出來不是整數')
    座 = 單 in 表['位子'] or 單 == 何
    for d in [*扣, *個]:
        if d['單'] != 單 and (not (座 and (d['單'] in 表['位子'] or not d['單'] or (單 in 表['位子'] and d['單'] in 表['人'])))) and (not {單, d['單']} <= 表['人']):
            raise ValueError(f"{d['單']} 和 {單} 不是同一種單位")
    if not 扣:
        raise ValueError('沒有先占掉的，歸 裝滿幾份')
    剩 = 值(限[0]) - sum(map(值, 扣))
    怎 = f'{值(限[0])}' + ''.join((f' － {值(d)}' for d in 扣))
    if 剩 < 0:
        raise ValueError('占掉的比上限還多')
    if 求['何'] == '要幾個':
        if 剩 == 0 or len(來) != 1 or (not 座) or 個 or (何 != 限[0]['名']):
            raise ValueError('要裝多少、一個裝多少，沒說清楚')
        return (-(-值(來[0]) // 剩), f"{來[0]['值']} ÷ ({怎})，往上取")
    if not 個:
        if (類 := 單位是(何))[0] and 何 != 單 and 單位是(單)[0]:
            import 單位換算
            if (倍 := 單位換算.倍(單, 類[1])):
                return (剩 * F(倍), f'({怎})，換成 {類[1]}')
        if not 座 and (not (何 in 表['人'] and 單 in 表['位子'])):
            raise ValueError('問的東西和上限不是同一種')
        return (剩, 怎)
    if 求['何'] == '裝滿':
        return (剩 / 值(個[0]), f'({怎}) ÷ {值(個[0])}')
    return (剩 // 值(個[0]), f'({怎}) ÷ {值(個[0])}，往下取')
