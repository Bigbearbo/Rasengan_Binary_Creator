# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from functools import lru_cache
from math import prod
from pathlib import Path
import 螺旋語 as 語
from .傳行 import 清憑
from .排著 import _單位
from .數之間 import 片們
我 = '塗方塊'

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

class _句:

    def __init__(self, 底: list):
        self.片 = 片們(底)
        self.原 = {x for p in self.片 for x in (p.原, p.字)}
        self.全 = [d for d in 語.取欄(底, '數') if d['值'].lower() in 字表()['全部']]
        self.零 = [d for d in 語.取欄(底, '數') if d['值'] in ('0', 'no', 'none')]
        self.數 = [k for k, p in enumerate(self.片) if p.種 == '數' and p.值 != 'x' and (p.值 != 0)]

    def 有(self, 類: str) -> set:
        return self.原 & 字表()[類]

    def 後面(self, k: int, 類: str, 幾: int=4):
        for j in range(k + 1, min(k + 1 + 幾, len(self.片))):
            if self.片[j].原 in 字表()[類]:
                return j
            if self.片[j].種 in ('數', '動'):
                return None
        return None

    def 前面(self, k: int, 類: str):
        return next((j for j in range(k - 1, -1, -1) if self.片[j].原 in 字表()[類]), None)

    def 好幾個(self, j) -> bool:
        return self.片[j].字 != self.片[j].原

def 讀(句: str, 底: list) -> list:
    這, 表 = (_句(底), 字表())
    if 句.endswith('?'):
        return _讀問(這)
    方格 = bool(這.有('平面')) and (not 這.有('正方體'))
    if 這.有('立體') and (怪 := 這.有('看不懂')):
        return [語.行('不懂', 我, f'{怪.pop()} 還不會', '')]
    if not (這.有('立體') or 方格 or (這.有('塗') and 'it' in 這.原) or (這.有('切') and 'it' in 這.原)):
        return []
    if not 方格 and (not 這.有('塗')) and (not 這.有('切')) and (not 這.有('邊長')) and (len(這.數) != 3):
        return []
    行們, 樣 = ([], set())
    for k in 這.數:
        種, 單 = _哪種(這, k, 方格)
        if not 種:
            return []
        if 種 != '旁':
            p = 這.片[k]
            行們.append(語.行('塗塊', 種, p.值, '', 單, p.值, p.位))
    if 'unit' in 這.原 and any((這.片[j].原 == 'unit' and 這.後面(j, '立體', 1) for j in range(len(這.片)))):
        行們.append(語.行('塗塊', '小', '1', '', '', '', ''))
    if 方格:
        樣 |= {'方格'} if 行們 else set()
    elif 這.有('塗'):
        量邊 = any((語.拆(x)[1]['種'] in ('長', '小') for x in 行們)) and 這.有('邊長')
        部分 = bool(這.有('面')) and (not 量邊) and (not 這.有('全部'))
        樣 |= {'說一部分' if 部分 else '塗滿'}
    if not 方格 and 這.有('正方體') and any((p.原 in 表['正方體'] and p.字 == p.原 for p in 這.片)):
        樣.add('正方體')
    if (怪 := (這.有('看不懂') if 行們 or 樣 or 這.有('立體') else set())):
        return [語.行('不懂', 我, f'{怪.pop()} 還不會', '')]
    if not 行們 and (not 樣 - {'正方體'}):
        return []
    讀過 = sorted(這.有('塗') | 這.有('切') | 這.有('全部'))
    清 = [x for d in 語.取欄(底, '疑') for x in 清憑(底, d, 我)] if 行們 else []
    旁 = [(這.片[k].值, 這.片[k].位) for k in 這.數 if _哪種(這, k, 方格)[0] == '旁'] + [(d['值'], d['位']) for d in 這.全]
    return [*行們, *清, 語.行('塗樣', ' '.join([*sorted(樣), *讀過]), ' '.join((str(v) for v, _ in 旁)), ' '.join((str(w) for _, w in 旁)))]

def _哪種(這: _句, k: int, 方格: bool) -> tuple:
    片 = 這.片
    串 = [j for j in 這.數 if all((x in 這.數 for x in range(min(j, k), max(j, k) + 1)))]
    末 = max(串)
    if len(串) in (2, 3):
        單 = _單位(片[末 + 1].原)[1] if 末 + 1 < len(片) else ''
        if len(串) == 2:
            return ('邊', '') if 方格 and 這.後面(末, '平面', 2) and (not 單) else ('', '')
        return ('長' if 單 else '邊', 單) if 這.後面(末, '立體', 3) or 這.前面(k, '立體') is not None else ('', '')
    if len(串) != 1 or k + 1 >= len(片):
        return ('', '')
    類, 單 = _單位(片[k + 1].原)
    if 片[k].值 == 6 and 這.後面(k, '面', 1):
        return ('旁', '')
    if 類 == '長度':
        塊 = 這.後面(k, '立體', 3)
        if 塊 is None and (這.有('邊長') or ((前 := 這.前面(k, '立體')) is not None and k - 前 <= 3)):
            塊 = 這.前面(k, '立體')
            塊 = 塊 if 塊 is not None else 這.後面(k, '立體', 9)
        return ('小' if 這.好幾個(塊) else '長', 單) if 塊 is not None else ('', '')
    if 方格 and (塊 := 這.後面(k, '格子')) is not None and 這.好幾個(塊):
        return ('共', '')
    塊 = 這.後面(k, '立體')
    if 塊 is not None and 這.好幾個(塊) and 這.有('切'):
        return ('共', '')
    return ('', '')

def _讀問(這: _句) -> list:
    片, 表 = (這.片, 字表())
    if not 片 or 片[0].字 != 'how many':
        return []
    名 = next((j for j, p in enumerate(片) if p.種 == '詞' and p.字 != p.原 and (p.原 in 表['立體'] | 表['格子'])), None)
    if 名 is None:
        名 = next((j for j, p in enumerate(片[:4]) if p.字 in ('them', 'these', 'those')), None)
    前 = 片[1:名] if 名 is not None else []
    if 名 is None or any((p.種 in ('詞', '動', '代') and (not _單位(p.原)[0]) for p in 前)):
        return []
    後 = 片[名 + 1:]
    後原 = {x for p in 後 for x in (p.原, p.字)} | {p.字 for p in 前}
    沒 = bool(後原 & 表['沒有']) or bool(這.零)
    if (怪 := (後原 & 表['看不懂'] - {'only'})) and 後原 & (表['塗'] | 表['面']):
        return [語.行('不懂', 我, f'問的 {怪.pop()} 還不會', '')]
    數 = [p for p in 後 if p.種 == '數' and p.值 != 'x' and (p.值 != 0)]
    if not 後原 & (表['塗'] | 表['面']):
        if 數 or not 後原 & (表['外圈'] | 表['裡面']):
            return []
        裡 = bool(後原 & 表['裡面']) or 沒
        return [語.行('求塗塊', '裡面' if 裡 else '外圈', '', '', '', '')]
    if len(數) > 1 or (數 and 沒):
        return []
    if 數:
        多 = '至少' if 'least' in 後原 or {'or', 'more'} <= 後原 else '至多' if 'most' in 後原 or {'or', 'fewer'} <= 後原 else '超過' if {'more', 'than'} <= 後原 else '不到' if {'fewer', 'than'} <= 後原 or {'less', 'than'} <= 後原 else '剛好'
        return [語.行('求塗塊', '面', 多, 數[0].值, 數[0].值, 數[0].位)] if 數[0].值.denominator == 1 else []
    if 後原 & 表['全部'] and (not 沒):
        return []
    return [語.行('求塗塊', '面', '剛好' if 沒 else '至少', 0 if 沒 else 1, '', '')]

def _三邊(行們: list) -> tuple:
    有 = {}
    for d in 語.取欄(行們, '塗塊'):
        有.setdefault(d['種'], []).append((F(d['值']), d['單']))
    樣 = {w for d in 語.取欄(行們, '塗樣') for w in d['樣'].split()}
    維 = 2 if '方格' in 樣 else 3

    def 小的() -> tuple:
        們 = {x for x in 有.get('小', []) if x[1]} or {*有.get('小', [])}
        return 們.pop() if len(們) == 1 else (None, '')
    出 = []
    if '邊' in 有:
        if len(有['邊']) != 維 or ('小' in 有 and 小的()[0] != 1):
            return ([], '一個方向幾塊，說得不夠')
        出.append(([v for v, _ in 有['邊']], '×'.join((str(v) for v, _ in 有['邊']))))
    if '長' in 有:
        import 單位換算
        小, 單 = 小的()
        長 = 有['長'] * 3 if len(有['長']) == 1 and '正方體' in 樣 else 有['長']
        if 小 is not None and len(長) == 維:
            換 = [F(1) if not 單 or u == 單 else 單位換算.倍(u, 單) for _, u in 長]
            if None in 換 or not all(換):
                return ([], '單位換不過來')
            出.append(([v * F(倍) / 小 for (v, _), 倍 in zip(長, 換)], f'{長[0][0]} ÷ {小}'))
        elif '共' not in 有:
            return ([], '小的一邊多長，沒說')
    if '共' in 有:
        共 = {v for v, _ in 有['共']}
        n = next((k for k in range(1, 101) if F(k) ** 3 in 共), None)
        if len(共) != 1 or ('正方體' not in 樣 and (not 出)):
            return ([], '切成幾塊、是不是正方體，沒說清楚')
        if n is None and (not 出):
            return ([], '這麼多塊排不成正方體')
        if not 出:
            出.append(([F(n)] * 3, f'{n}×{n}×{n}'))
        elif prod(出[0][0]) not in 共:
            return ([], '塊數對不起來')
    if not 出 or any((x[0] != 出[0][0] for x in 出)) or any((v.denominator != 1 or v < 2 for v in 出[0][0])):
        return ([], '一個方向幾塊，湊不出來')
    return 出[0]

def 補(行們: list, 回條們=()) -> list:
    不會 = lambda 因: [語.行('不懂', 我, 因, '')]
    求, 樣 = (語.取欄(行們, '求塗塊')[0], {w for d in 語.取欄(行們, '塗樣') for w in d['樣'].split()})
    if '說一部分' in 樣:
        return 不會('只塗了幾面，還不會')
    if 求['問'] == '面' and '塗滿' not in 樣:
        return 不會('沒說外面塗了顏色')
    邊, 怎 = _三邊(行們)
    if not 邊:
        return 不會(怎)
    幾 = [F(1)]
    for d in 邊:
        幾 = [(幾[j] if j < len(幾) else 0) * (d - 2) + (幾[j - 1] * 2 if j else 0) for j in range(len(幾) + 1)]
    if 求['問'] != '面':
        要 = (lambda j: j == 0) if 求['問'] == '裡面' else lambda j: j > 0
    else:
        n = int(求['值'])
        要 = {'剛好': lambda j: j == n, '至少': lambda j: j >= n, '至多': lambda j: j <= n, '超過': lambda j: j > n, '不到': lambda j: j < n}[求['怎樣']]
    值 = sum((x for j, x in enumerate(幾) if 要(j)), F(0))
    return [語.行('補好', '求塗塊', str(值), f"{怎}，露 0、1、2…面的各 {'、'.join(map(str, 幾))} 塊", 我)]
