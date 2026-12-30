# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from fractions import Fraction as F
from functools import lru_cache
from math import ceil, prod
from pathlib import Path
import 螺旋語 as 語
from 事實種類 import 題目沒說
from . import 字條
from .傳行 import 清憑
from .排著 import _單位 as 單位是
from .數之間 import 片們
我 = '按大小算'

@lru_cache(1)
def 字表() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

class _句:

    def __init__(self, 底: list):
        self.片 = 片們(底)
        self.原 = {x for p in self.片 for x in (p.原, p.字)} | {w for d in 語.取欄(底, '角') if d['依據'].isascii() for w in d['依據'].split()}
        self.數 = [k for k, p in enumerate(self.片) if p.種 == '數' and p.值 not in ('x', 0)]

    def 有(self, 類: str) -> set:
        return self.原 & 字表()[類]

    def 是(self, k: int, 類: str) -> bool:
        return 0 <= k < len(self.片) and bool({self.片[k].原, self.片[k].字} & 字表()[類])

    def 往前找(self, k: int, *類們) -> str:
        for j in range(k - 1, -1, -1):
            if j in self.數 and self.片[j].值 != 1:
                return ''
            for 類 in 類們:
                if self.是(j, 類):
                    return self.片[j].原
        return ''

    def 往前找位(self, k: int, *類們) -> int:
        for j in range(k - 1, -1, -1):
            if j in self.數 and self.片[j].值 != 1:
                return -1
            for 類 in 類們:
                if self.是(j, 類):
                    return j
        return -1

    def 飾名(self, j: int) -> str:
        名 = self.片[j].原
        if j > 0 and self.片[j - 1].種 == '字':
            前 = self.片[j - 1]
            if not any((前.原 in v for v in 字表().values())) and (not (j > 1 and self.片[j - 2].種 == '數' and (前.字 in self.片[j - 2].字.split()))):
                return f'{前.原}·{名}'
        return 名

    def 後面單位(self, k: int) -> tuple:
        方 = k < len(self.片) and self.片[k].原 == 'square'
        類, 單 = 單位是(self.片[k + 方].原) if k + 方 < len(self.片) else ('', '')
        return (int(方), 單) if 類 == '長度' else None

def _買(動: str) -> bool:
    import 文法部件
    return 動 == 'order' or 文法部件.動型(動)[0] in ('用錢換進來', '用掉')

def _種(名: str) -> str:
    return '圍' if 名 in 字表()['圍'] else '鋪' if 名 in 字表()['鋪'] | 字表()['鋪動'] else ''

def _讀數(這: _句, k: int):
    片, 表, p = (這.片, 字表(), 這.片[k])
    錢字 = p.字.startswith('$') or (k + 1 < len(片) and 片[k + 1].原 in ('dollar', 'cent'))
    後 = k + 1 + (not p.字.startswith('$'))
    if p.字.endswith('%') or (k + 1 < len(片) and 片[k + 1].原 in ('percent', '%')):
        少, 多 = (這.有('便宜'), 這.有('多'))
        return ('成', '', -p.值 if 少 else p.值, '', '') if bool(少) != bool(多) and 0 < p.值 < 1 else None
    if 錢字:
        值 = p.值 / 100 if k + 1 < len(片) and 片[k + 1].原 == 'cent' else p.值
        if 後 < len(片) and 片[後].原 in ('per', 'a', 'an', 'for', 'each', 'every') and (大 := 這.後面單位(後 + 1 + (片[後].原 == 'for'))):
            位 = 這.往前找位(k, '圍', '鋪', '鋪動')
            名 = 這.片[位].原 if 位 >= 0 else ''
            種 = _種(名)
            if not 種 or (種 == '鋪') != bool(大[0]):
                return None
            return ('價', 種, 值, 這.飾名(位), 大[1])
        if 這.有('便宜'):
            return ('加', '', -值, '', '')
        return ('加', '', 值, 名, '') if (名 := 這.往前找(k, '附加')) and 這.有('價字') else None
    if (大 := 這.後面單位(k + 1)):
        if not 大[0] or not ('cover' in 這.原 or ('each' in 這.原 and 'be' in 這.原)):
            return None
        後們 = [q.原 for q in 片[k + 3:]]
        名 = 後們[1] if len(後們) > 1 and 後們[0] == 'per' else 這.往前找(k, '一個蓋多少')
        return ('蓋', '鋪', p.值, 名, 大[1]) if 名 in 表['一個蓋多少'] else None
    if k + 1 < len(片) and 這.是(k + 1, '一個蓋多少') and ('need' in 這.原) and (p.值 > 1):
        return ('要', '鋪', p.值, 片[k + 1].原, '')
    if k + 1 < len(片) and 這.是(k + 1, '層'):
        return ('倍', '圍' if 這.有('圍') else '鋪', p.值, '', '') if p.值 >= 1 and (片[k + 1].原 != 'time' or ('around' in 這.原 and 這.有('圍'))) else None
    if p.值 == 1 and (這.是(k + 1, '一個蓋多少') or (p.字 == 'one' and 這.是(k + 1, '鋪'))):
        return '旁'
    return None

def 讀(句: str, 底: list) -> list:
    這, 行們, 旁 = (_句(底), [], [])
    if 句.endswith('?'):
        return _讀問(這, 句)
    if 這.有('看不懂') - {'per', 'than', 'no', 'not'}:
        return []
    if 這.有('挖掉的') - {'gate'} and (not 這.有('價字') - {'be'}) or ('gate' in 這.原 and (not 這.有('價字') - {'be'})):
        if 這.數:
            return []
    for k in 這.數:
        得 = _讀數(這, k)
        if 得 is None:
            return [語.行('不懂', 我, f'{這.片[k].字} 說的是什麼，不會', '')] if 這.有('圍') | 這.有('鋪') and (not {'cover', 'side', 'long', 'wide', '/'} & 這.原) and (not 這.有('挖掉的')) and (這.片[k].值.denominator == 1) and (not 這.有('地方') - 這.有('圍')) else []
        if 得 == '旁':
            旁.append(這.片[k])
            continue
        項, 種, 值, 名, 單 = 得
        行們.append(語.行('按大小', 項, 種, 值, 名, 單, 這.片[k].值, 這.片[k].位))
    if not 這.數:
        動 = [p.原 for p in 這.片 if p.種 == '動']
        if 'not' in 這.原:
            return [語.行('按大小', '字', ' '.join(sorted(這.有('鋪動') | 這.有('圍'))), '', '', '', '', '')] if 這.有('挖掉的') and (這.有('鋪動') or 這.有('圍')) else []
        要 = {'want', 'plan', 'decide', 'need', 'will'} & {*這.原}
        做的 = [v for v in 動 if v in 字表()['圍'] | 字表()['鋪動']] if 要 else [p.原 for p in 這.片 if p.種 == '詞' and _種(p.原)] if any((_買(v) for v in 動)) else []
        return [語.行('按大小', '做', 種, '', '', '', '', '') for 種 in dict.fromkeys(('圍' if v in 字表()['圍'] else '鋪' for v in 做的))]
    if any((語.拆(x)[1]['項'] == '蓋' for x in 行們)) and 'whole' in 這.原:
        return []
    if 'round' in 這.原 and 'whole' in 這.原:
        行們.append(語.行('按大小', '進位', '', '', '', '', '', ''))
    讀過 = sorted(這.原 & frozenset().union(*(字表()[x] for x in ('圍', '鋪', '鋪動', '便宜', '多', '附加', '層', '一個蓋多少'))))
    return [*行們, *(x for d in 語.取欄(底, '疑') for x in 清憑(底, d, 我)), 語.行('按大小', '字', ' '.join(讀過), '', '', '', ' '.join((str(p.值) for p in 旁)), ' '.join((str(p.位) for p in 旁)))]

def _讀問(這: _句, 句: str) -> list:
    from . import 取整
    片, 表 = (這.片, 字表())
    from 基本.查 import 用處的字
    if not 片 or 這.有('看不懂') or 這.原 & 用處的字('比多少') or any((這.是(k, '地方') and (片[k].字 != 片[k].原 or (k and 片[k - 1].字 in ('one', 'each', 'every', 'all'))) for k in range(len(片)))):
        return []
    外 = [k for k, p in enumerate(片) if p.種 == '詞' and (not any((p.原 in v for v in 表.values()))) and (p.原 not in ('money', 'total', 'dollar', 'side', 'job', 'work', 'project')) and (not 單位是(p.原)[0])]
    if any((not any((q.種 == '動' and q.原 not in 表['價字'] for q in 片[k + 1:k + 3])) for k in 外)):
        return []
    if 'side' in 這.原 and 'both' not in 句.split():
        return []
    倍, 旁 = (F(1), [])
    for k in 這.數:
        p = 片[k]
        if p.字 == 'twice' or (這.是(k + 1, '層') and p.字 != 'one'):
            倍 *= p.值
        elif p.字 != 'one':
            return []
        旁.append(p)
    if 'both' in 句.split() and 'side' in 這.原:
        倍 *= 2
    首 = 片[0].字
    名 = next((p.原 for p in 片[1:4] if p.種 == '詞' or p.原 in 表['一個蓋多少'] | {'dollar'}), '') if 首 == 'how many' else ''
    種們 = {'圍' for p in 片 if p.原 in 表['圍']} | {'鋪' for p in 片[1 + (名 in 表['鋪']):] if p.原 in 表['鋪動'] | 表['鋪'] and p.原 != 名}
    地 = next((p.原 for p in reversed(片) if p.原 in 表['地方'] and p.原 not in 表['圍'] and (p.種 == '詞')), '')
    if 這.有('問省') and (首 == 'how much' or 名 == 'dollar'):
        何 = '省'
    elif 名 in 表['一個蓋多少'] and (這.有('問要') or any((p.種 == '動' and _買(p.原) for p in 片))):
        何, 種們 = (名, {'鋪'})
    elif 這.有('問錢') and (首 in ('how much', 'what') or 名 == 'dollar'):
        何 = '錢'
    elif 倍 != 1 and 種們 == {'圍'} or (種們 == {'圍'} and ('long' in 這.原 or 單位是(名)[0] == '長度')):
        何 = '長'
    else:
        return []
    if 'room' in 這.原 and 'paint' in 這.原 and (not {'wall', 'ceiling', 'floor'} & 這.原):
        return [語.行('不懂', 我, 題目沒說('漆房間是漆哪幾面，沒說'), '')]
    原 = {'original', 'originally', 'before', 'initial', 'initially'} & 這.原
    全 = '原' if 原 else {'total', 'final', 'altogether', 'pay', 'delivery', 'everything', 'all'} & 這.原
    怎 = 取整.看(句, 是量=何 in 表['量']) if 何 not in ('錢', '省', '長') else ''
    種 = '兩種' if len(種們) == 2 else next(iter(種們), '')
    挑 = [語.行('按大小', '挑', _種(p.原), '', 飾, '', '', '') for j, p in enumerate(片) if p.種 == '詞' and _種(p.原) and ('·' in (飾 := 這.飾名(j)))]
    return [*挑, 語.行('求按大小', 何, 種, 地, 倍, 全 if 全 == '原' else '全' if 全 else '', 怎, ' '.join((str(p.值) for p in 旁)), ' '.join((str(p.位) for p in 旁)))]

def 自己交代完(行們: list) -> bool:
    return any((語.種類(x) == '補好' for x in 行們))

def 補(行們: list, 回條們=()) -> list:
    夾, 求 = (字條.夾(我, 回條們), 語.取欄(行們, '求按大小')[0])
    有 = {}
    for d in 語.取欄(行們, '按大小'):
        有.setdefault(d['項'], []).append(d)
    try:
        值, 怎 = _算(夾, 求, 有)
    except ValueError as e:
        return [語.行('不懂', 我, str(e), '')]
    return [語.行('補好', '求按大小', str(值), 怎, 我)]

def _多大(夾, 種: str, 地: str, 單: str, 料: str='') -> F:
    複 = {'foot': 'feet', 'inch': 'inches'}.get(單, 單 + 's')
    if 夾.問('', '有沒有好幾塊')[0] == '有':
        raise ValueError('不只一塊，問的是一塊還是全部，沒算')
    地 = 地 or 夾.問('', '說的是哪一塊')[0] or ''
    那, 挖 = (f'the {地}' if 地 else 'it', 夾.問('', '有沒有挖掉的')[0].replace('沒有', ''))
    if 挖 == 'side':
        if 種 == '圍':
            raise ValueError('有一邊不用圍，還不會')
        挖 = ''
    if 種 == '鋪' and 挖 in ('door', 'window', 'doorway') and (地 not in ('wall', 'ceiling', '')):
        raise ValueError('門窗要不要扣，說不準')
    if 種 == '圍':
        話們 = [f'How many {複} of fencing are needed?', *([] if 挖 else [f'What is the perimeter of {那} in {複}?' if 地 else f'What is its perimeter in {複}?'])]
    elif 夾.問('', '有沒有只蓋一部分')[0] == '有':
        話們 = [f"How many square {複} {('do' if 料.endswith('s') else 'does')} the {料} cover?", f'How many square {複} are covered with {料}?'] if 料 else []
    elif 挖:
        話們 = [f'How many square {複} of the {地} are left?', f'What is the area of the {地} without the {挖}?'] if 地 else []
    else:
        話們 = [f'What is the area of {那} in square {複}?' if 地 else f'What is its area in square {複}?']
    夾.先問(話們, '有幾個')
    們 = [v for x in 話們 if (v := 夾.幾個(x)) is not None]
    if not 們 or len({*們}) > 1 or 們[0] <= 0:
        raise ValueError(f"{那} {('一圈' if 種 == '圍' else '')}多大，{('兩個問法不一樣' if 們 else '還算不出來')}")
    return 們[0]

def _算(夾, 求: dict, 有: dict) -> tuple:
    價, 蓋, 成, 加, 做 = (有.get(k, []) for k in ('價', '蓋', '成', '加', '做'))
    倍 = F(求['倍']) * prod((F(d['值']) for d in 有.get('倍', [])), start=F(1))
    if F(求['倍']) != 1 and 有.get('倍') or len(有.get('倍', [])) > 1 or len(成) > 1 or (len(加) > 1) or (成 and 加):
        raise ValueError('幾層、幾成說了不只一次，先後不知道')
    率, 何 = (1 + (F(成[0]['值']) if 成 else 0), 求['何'])
    if 何 == '長':
        if 成 or 加 or 倍 == 1:
            raise ValueError('只是問一圈多長，本來就會')
        一圈 = _多大(夾, '圍', 求['地'], next((d['單'] for d in 價), '') or 'meter')
        return (一圈 * 倍, f'一圈 {一圈} × {倍}')
    if 何 not in ('錢', '省'):
        if 加 or 率 < 1:
            raise ValueError('買幾個，不會打折')
        合, 要 = ([d for d in 蓋 if d['名'] == 何], [d for d in 有.get('要', []) if d['名'] == 何])
        if len(合) == 1 and len(蓋) == 1:
            大 = _多大(夾, '鋪', 求['地'], 合[0]['單'])
            幾, 怎 = (大 * 倍 / F(合[0]['值']), f"{大} × {倍} ÷ {合[0]['值']}")
        elif len(要) == 1 and (not 蓋) and 成:
            幾, 怎 = (F(要[0]['值']) * 倍, 要[0]['值'])
        elif not 蓋 and 何 == 'tile' and 求['地'] and (成 or 倍 != 1):
            幾 = 夾.幾個(f"How many tiles are needed to cover the {求['地']}?")
            if 幾 is None:
                raise ValueError('要幾塊，還算不出來')
            幾, 怎 = (幾 * 倍, f'{幾} × {倍}')
        elif not 蓋 and 成 and ((幾 := 夾.幾個(f'How many {何}s are needed?')) is not None):
            怎 = str(幾)
        else:
            raise ValueError(f'一{何}蓋多少，沒說或說了好幾種')
        if 何 not in 字表()['量'] and 幾.denominator != 1:
            幾 = F(ceil(幾))
        幾 *= 率
        if 何 not in 字表()['量'] and 幾.denominator != 1 or 求['取'] == '往上':
            if not (有.get('進位') or 求['取'] == '往上'):
                raise ValueError('多買一成不是整數個，沒說怎麼進位')
            幾 = F(ceil(幾))
        return (幾, 怎 + (f' × {率}' if 率 != 1 else ''))
    種們 = ['圍', '鋪'] if 求['種'] == '兩種' else [求['種']] if 求['種'] else list(dict.fromkeys((d['種'] for d in 做))) or list(dict.fromkeys((d['種'] for d in 價)))
    if not 價 or not 種們 or 蓋 or (len(種們) > 1 and (倍 != 1 or not (求['種'] or 做 or 求['全']))):
        raise ValueError('一公尺多少錢、要做哪一種，沒說清楚')
    總, 怎們 = (F(0), [])
    for 種 in 種們:
        合 = [d for d in 價 if d['種'] == 種]
        挑 = [d['名'] for d in 有.get('挑', []) if d['種'] == 種]
        if len(挑) == 1 and any(('·' in d['名'] for d in 合)):
            飾 = 挑[0].split('·')[0]
            合 = [d for d in 合 if d['名'] == 挑[0] or ('·' in d['名'] and d['名'].split('·')[0] == 飾)]
        if len(合) != 1:
            raise ValueError(f'{種}的價錢沒說，或說了好幾種')
        大 = _多大(夾, 種, 求['地'], 合[0]['單'], 合[0]['名'].split('·')[-1])
        總 += 大 * F(合[0]['值']) * 倍
        怎們.append(f"{大} × {合[0]['值']}" + (f' × {倍}' if 倍 != 1 else ''))
    怎 = ' ＋ '.join(怎們)
    if 求['全'] == '原':
        if not (成 or 加):
            raise ValueError('價錢沒變過，原來的是什麼沒說')
        return (總, 怎)
    if 何 == '省':
        if not (成 and 率 < 1):
            raise ValueError('沒說打折，不知道省多少')
        return (總 * (1 - 率), f'({怎}) × {1 - 率}')
    if 加:
        if F(加[0]['值']) > 0 and (not 求['全']):
            raise ValueError('另外的錢算不算進去，沒說')
        總 += F(加[0]['值'])
    if 總 <= 0:
        raise ValueError('算出來不是正的')
    return (總 * 率, f'({怎})' + (f" ＋ {加[0]['值']}" if 加 else '') + (f' × {率}' if 率 != 1 else ''))
