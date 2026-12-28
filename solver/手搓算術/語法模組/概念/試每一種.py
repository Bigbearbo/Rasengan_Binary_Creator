# -*- coding: utf-8 -*-
from __future__ import annotations
import json
import re
from fractions import Fraction as F
from functools import lru_cache
from itertools import count
from pathlib import Path
_走最多 = 100000

@lru_cache(1)
def 字() -> dict:
    return json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8'))

def _有(項: str, 文: str):
    return re.search(f'(?i){字()[項]}', 文)

def _問什麼(問句: str) -> str:
    m = re.search('(?i)\\b(?:(?:at most,? )?how (?:many|long|much|wide|far|soon)|what|find|when|after)\\b.*', 問句)
    段 = m[0] if m else 問句
    切 = re.split(f"(?i){字()['段落']}", 段)
    return 切[0]

def _限(前: str, 後: str, 值: F, 器: set) -> tuple | None:
    比 = next((f for 項, f in (('至少', lambda x: x >= 值), ('至多', lambda x: x <= 值), ('多於', lambda x: x > 值), ('少於', lambda x: x < 值)) if _有(項, 前)), None)
    if not 比:
        return None
    名 = re.match(' (?:[a-z-]+ ){0,1}?([a-z]+)', 後)
    是組 = bool(名) and 名[1] in 器 and (not re.match(' [a-z]+ (?:in|per|on|to) (?:each|every|a)\\b', 後))
    return ('組' if 是組 else '份', 比)

def _讀(題: str) -> dict | None:
    from .認角色 import 讀數
    import 換成問的單位
    句們, 們, 問 = 讀數(題.replace('—', ', '))
    if not 句們 or not 們:
        return None
    們 = [x for x in 們 if x.值 != 0 and x.名.lower() not in ('am', 'pm')]
    出 = {'句們': 句們, '輪': [], '堆': [], '包': [], '限': [], '幾堆': [], '器': set()}
    器 = {w.lower() for m in re.finditer(f"(?i){字()['一樣的']}|\\b(?:into|in|on) (?:[a-z-]+ ){{0,2}}?(?P<器>[a-z]+s)\\b", ' '.join(句們)) for w in (m['組'], m['器']) if w}
    前一個 = None
    for x in 們:
        句 = 句們[x.句]
        前, 後 = (句[:x.起], 句[x.迄:])
        單 = 換成問的單位._單位(x.名) if x.名 else None
        if x.型 == '錢' or (單 and '貨幣' in 單.dim):
            return None
        if (限 := _限(前, 後, x.值, 器)):
            出['限'].append(限)
        elif (裝 := (re.search(f"(?i){字()['一包']}{字()['一包前']}", 前) or re.search(f"(?i){字()['一包後']}{字()['一包']}\\b", 後) or _有('每包前', 前))):
            出['包'].append((x, 句))
            出['器'] |= set(re.findall('[a-z]+', 裝[0].lower()))
        elif _有('一輪前', 前) and (單 and 單.dim == '時間' or re.search('(?i)\\bevery $', 前)) or (前一個 and 前一個.句 == x.句 and _有('一輪接著', 句[前一個.迄:x.起])):
            出['包'].append((x, 句))
            出['輪'].append(x)
            前一個 = x
        elif 單 and 單.dim == '時間':
            return None
        elif 2 <= x.值 <= 5 and x.值.denominator == 1 and (not 單) and (not re.search('(?i)\\b(?:has|have|had|with) $', 前)):
            出['幾堆'].append(x)
        else:
            出['堆'].append(x)
    首 = 出['堆'][0] if len(出['堆']) > 2 else None
    if 首 and 首.值 == len(出['堆']) - 1 and (首.型 != '度量') and all((x.型 == '度量' for x in 出['堆'][1:])):
        出['幾堆'].append(出['堆'].pop(0))
    return 出

def _換同單位(們: list, 問的: str) -> list | None:
    import 換成問的單位
    單們 = [換成問的單位._單位(x.名) if x.名 else None for x in 們]
    有的 = [u for u in 單們 if u]
    if not 有的:
        return [x.值 for x in 們]
    m = re.search('(?i)\\b(?:how many|number of|in) ([a-z]+)', 問的)
    問單 = 換成問的單位._單位(m[1]) if m else None
    到 = m[1] if 問單 and 問單.dim == 有的[0].dim else next((x.名 for x, u in zip(們, 單們) if u))
    倍們 = [換成問的單位.倍(x.名, 到) if u else F(1) for x, u in zip(們, 單們)]
    return None if None in 倍們 else [x.值 * 倍 for x, 倍 in zip(們, 倍們)]

def _問的東西(問的: str) -> str:
    m = _有('問的東西', 問的)
    return m['物'] if m else ''

def _對到(問的: str, x, 句: str) -> bool:
    import 詞形
    詞 = lambda s: {詞形.幹(w) or w for w in re.findall('[a-z]+', s.lower())}
    段 = re.split('(?i),| and | but | while |;', 句[:x.起])[-1] + 句[x.起:x.迄] + re.split('(?i),| and | but | while |;|\\.', 句[x.迄:])[0]
    物 = 詞(_問的東西(問的)) - {'of'}
    裝 = {w for w in 物 if re.fullmatch(f"(?i){字()['一包']}", w)}
    return bool(詞(段) & (物 - 裝 or 物))

def _挑一個(問的: str, 們: list, 值們: list):
    中 = [v for (x, 句), v in zip(們, 值們) if _對到(問的, x, 句)]
    return 中[0] if len(中) == 1 else None

def _整包(讀: dict, 全: str, 問句: str) -> tuple:
    包 = 讀['包']
    if not 包 and _有('最小', 全) and all((x.型 == '度量' for x in 讀['堆'])):
        讀, 包 = ({**讀, '堆': []}, [(x, 讀['句們'][x.句]) for x in 讀['堆']])
    if len(包) < 2 or 讀['堆'] or 讀['限'] or any((x.值 != len(包) for x in 讀['幾堆'])):
        return (None, '')
    是時間 = len(讀['輪']) == len(包) or all((x.型 == '時間' for x, _ in 包))
    if not (_有('又一起的時候', 問句) and _有('又一起', 問句) if 是時間 and (not _有('最小', 全)) else _有('一樣', 全) and _有('最小', 全)):
        return (None, '')
    問的 = _問什麼(問句)
    if 是時間 and (not _有('最小', 全)) and (not _有('起點', 全[:len(全) - len(問的)])):
        return (None, '現在是不是一起，沒說')
    if (值們 := _換同單位([x for x, _ in 包], 問的)) is None or min(值們) <= 0:
        return (None, '')
    步 = max(值們)
    得 = next((k * 步 for k in count(1) if k > _走最多 or all(((k * 步 / v).denominator == 1 for v in 值們))), None)
    if 得 / 步 > _走最多:
        return (None, '')
    怎麼 = f"從 {步} 往上試，{'、'.join(map(str, 值們))} 都剛好 → {得}"
    問器 = re.search(f"(?i)\\b(?:how many|number of|fewest|least) (?:[a-z]+ ){{0,3}}?(?P<器>{字()['一包']})\\b", 問的)
    包數 = not 是時間 and 問器 and (問器['器'].lower().rstrip('s') in {w.rstrip('s') for w in 讀['器']})
    if not 包數:
        return (None, '') if _有('加起來', 問的) and (not _有('各要', 問句)) else (str(得), 怎麼)
    if (v := _挑一個(問的, 包, 值們)) is not None:
        return (str(得 / v), f'{怎麼}，一包 {v}')
    return (str(sum((得 / v for v in 值們))), 怎麼) if _有('加起來', 問的) else (None, '')

def _分組(讀: dict, 全: str, 問句: str, 題: str) -> tuple:
    堆 = 讀['堆']
    if 讀['包'] or (any((x.值 != max(len(堆), 2) for x in 讀['幾堆'])) and 堆):
        return (None, '')
    if not 堆 or not _有('一樣', 全):
        return (None, '')
    問的 = _問什麼(問句)
    if (值們 := _換同單位(堆, 問的)) is None or min(值們) <= 0:
        return (None, '')
    from math import lcm
    底 = lcm(*(v.denominator for v in 值們))
    數們 = [int(v * 底) for v in 值們]
    if min(數們) > _走最多:
        return (None, '')
    import 換成問的單位
    行 = [F(k, 底) for k in range(1, min(數們) + 1) if all((n % k == 0 for n in 數們))]
    if 讀['限']:
        if len(堆) != 1:
            return (None, '')
        行 = [k for k in 行 if all((比(k if 種 == '組' else 值們[0] / k) for 種, 比 in 讀['限']))]
        if not 行:
            return (None, '')
    if _有('幾種分法', 問句):
        return (str(len(行)), f"{'、'.join(map(str, 行))} 都可以") if len(堆) == 1 and 底 == 1 else (None, '')
    大 = _有('最大', 全)
    if not 大 or _有('最小', 全) or (len(堆) == 1 and (not (讀['限'] and _有('最大', 問的)))):
        return (None, '')
    放一種 = bool(_有('只放一種', 全)) or bool(換成問的單位._單位(堆[0].名))
    怎麼 = f"{'、'.join(map(str, 行))} 都分得完，最大 {行[-1]}"
    if len(堆) == 1:
        組 = 行[-1]
        一組 = 值們[0] / 行[0]
        return (str(一組) if _有('一組裡', 問的) or _有('多長', 問的) else str(組), 怎麼)
    最大 = 行[-1]
    if 最大 * 底 == 1:
        return (None, '')
    if _有('最大', 問的) or (_有('多長', 問的) and 放一種):
        return (str(最大), 怎麼)
    if not 放一種 and _有('一組裡', 問的):
        return (str(v / 最大), f'{怎麼}，{v} ÷ {最大}') if (v := _挑一個(問的, [(x, 讀['句們'][x.句]) for x in 堆], 值們)) is not None else (None, '')
    if not 放一種:
        return (str(最大), 怎麼) if re.search('(?i)\\bhow many\\b', 問的) and (not any((_對到(問的, x, 讀['句們'][x.句]) for x in 堆))) else (None, '')
    if re.search('(?i)\\bhow many\\b', 問的) and (not _有('一組裡', 問的)):
        v = _挑一個(問的, [(x, 讀['句們'][x.句]) for x in 堆], 值們) if not _有('加起來', 問的) else None
        return (str((v or sum(值們)) / 最大), f'{怎麼}，一共幾份')
    return (None, '')

def _認(題: str):
    if not 題.replace('—', ', ').isascii() or not re.search('[?.]\\s*$', 題) or (not (_有('最大', 題) or _有('最小', 題) or _有('又一起', 題) or _有('幾種分法', 題))) or _有('不碰', 題):
        return None
    if not (讀 := _讀(題)):
        return None
    return (讀, ' '.join(讀['句們']), 讀['句們'][-1])

def 答(題: str) -> tuple:
    if not (認 := _認(題)):
        return (None, '')
    讀, 全, 問句 = 認
    if (得 := _整包(讀, 全, 問句))[0] is not None:
        return 得
    return _分組(讀, 全, 問句, 題) if _有('分完', 全) or _有('幾種分法', 問句) else (None, '')

def 少了什麼(題: str) -> str:
    if not (認 := _認(題)):
        return ''
    讀, 全, 問句 = 認
    if (因 := (_整包(讀, 全, 問句)[1] if _整包(讀, 全, 問句)[0] is None else '')):
        return 因
    if len(讀['堆']) == 1 and (not 讀['限']) and (not 讀['包']) and _有('最大', _問什麼(問句)) and _有('一樣', 全) and _有('分完', 全) and (m := _有('沒說幾個', ' '.join(讀['句們'][:-1]))):
        return f'{m[0]} 有幾個，沒說'
    return '要不要剛好分完，沒說' if not _有('分完', 全) and len(讀['堆']) > 1 and _有('最大', _問什麼(問句)) and (_分組(讀, 全, 問句, 題)[0] is not None) else ''
