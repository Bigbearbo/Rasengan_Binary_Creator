# -*- coding: utf-8 -*-
from __future__ import annotations
import json
from functools import lru_cache
from pathlib import Path
import 螺旋語 as 語
from 基本 import 查
from . import 場合動詞

@lru_cache(1)
def 字() -> dict:
    return {k: frozenset(v) for k, v in json.loads(Path(__file__).with_suffix('.json').read_text(encoding='utf-8')).items() if isinstance(v, list)}

def _字們(句: str, 要的) -> list:
    from .行成事實 import _字們 as 找
    return 找(句, 要的)

def _交代(寫, 說: str, *數們) -> bool:
    寫.用過.update((int(n['位']) for n in 寫.料.數))
    寫.筆.用到(說, 0, len(寫.料.句))
    for w in _字們(寫.料.句, 查.用處的字('每一個') | {'one', 'once'}):
        寫.筆.用到('隨便一個', w.位, w.位 + len(w.字))
    寫.用字(('can', 'could', 'must', 'cannot', 'not', 'each', 'together'), 說)
    return True

def _樣們(料, 號) -> set:
    return {m['修'].lower() for m in 料.修 if m['號'] == 號} | {料.字[x]['原形'].lower() for v in 料.動 for x in 料.誰(v, '樣') if 號 in 料.誰(v, '主') and x in 料.字}

def _做的(料) -> list:
    return [d['原形'].lower() for d in 料.動.values() if d['原形'].lower() != 'be']

def _幾個什麼(料, 除=()) -> list:
    return [(n, n['跟']) for n in 料.數 if n not in 除 and (n['原字'].lower() == 'one' or not 查.數是(n, '一個')) and n['值'].isdigit()]

def 記(寫) -> bool:
    料 = 寫.料
    問 = [n for n in 料.數 if n['值'] == 'x']
    if len(問) > 1 or not all((n['值'].isdigit() or n in 問 or n['值'] in ('every', 'any', 'no') for n in 料.數)):
        return False
    全 = {d['原形'].lower() for 表 in (料.詞, 料.字) for d in 表.values()} | {m['修'].lower() for m in 料.修}
    if 全 & (字()['繞一圈'] | 字()['分不出']):
        return False
    return _問(寫, 問[0]) if 問 else _說挑(寫) or _說限制(寫) or _提供(寫) or _各挑一個(寫) or _組成(寫) or _不限(寫)

def _問(寫, x) -> bool:
    料, 號 = (寫.料, x['跟'])
    if 號 not in 料.詞:
        return False
    名, 做, 樣 = (料.詞[號]['原形'].lower(), _做的(料), _樣們(料, 號))
    另 = _幾個什麼(料, (x,))
    挑, 排 = ({*做} & 字()['挑'], {*做} & 字()['排'] or 名 in 字()['排法'])
    from .兩兩一次 import 字 as 次的字
    單個 = any(((料.代[h] if h in 料.代 else 料.詞.get(h, {})).get('線索' if h in 料.代 else '單複', '').find('單') >= 0 for v in 料.動 for h in 料.誰(v, '主') if h != '空'))
    if 名 in 次的字() and (not 另) and 做 and (not 單個) and ({*做} <= 字()['發生']) and (not any((料.詞.get(h, {}).get('型別') == '時間' for v in 料.動 for h in (*料.誰(v, '久'), *料.誰(v, '時'))))):
        寫.筆.寫('量', 寫.筆.空('人'), 寫.筆.名(*料.起迄(號)), 寫.數(x), 角色='持有', 依=tuple((寫.筆.名(int(v['位']), int(v['位']) + len(v['原字'])) for v in 料.動.values() if v['原形'].lower() in 做)))
        return _交代(寫, '有幾次')
    修樣 = {m['修'].lower() for m in 料.修 if m['號'] == 號}
    說可能 = any((號 in 料.誰(v, '主') and any((x in 料.字 and (料.字[x]['原形'].lower() == 'possible' or (料.字[x]['原形'].lower() in 字()['不一樣'] and bool(修樣 & 字()['不一樣']))) for x in 料.誰(v, '樣'))) for v in 料.動))
    能做 = any((d['情形'] == '能' and (料.類.get(v) == '做出' or d['原形'].lower() in 字()['搭起來']) for v, d in 料.動.items()))
    if 名 not in 字()['法'] | 字()['搭成的'] and (not (樣 & 字()['不一樣'] and (說可能 or 能做 or 挑))):
        return False
    if 名 in 字()['搭成的'] - 字()['法'] and 做 and (not {*做} & (字()['挑'] | 字()['搭起來'] | 字()['發生'] | 字()['組成'] | {'create'})) and (not 能做) and (not 說可能) and (not 樣 & 字()['不一樣']) and (not 另):
        return False
    名格 = lambda h: 寫.筆.名(*料.起迄(h))
    做過的 = [d for v, d in 料.動.items() if 號 in 料.誰(v, '受') and d['情形'] == '發生' and (d['原形'].lower() not in 字()['挑'] | 字()['搭起來']) and (料.類.get(v) != '做出')]
    if 做過的 and (not (樣 | 修樣) & 字()['不一樣']) and (not 另) and (名 not in 字()['法']):
        return False
    if len((字頭 := [m for m in 料.修 if m['號'] == 號 and any((n['跟'] == 號 and n['值'] == '1' and (int(n['位']) + len(n['原字']) + 1 == int(m['位'])) for n in 料.數))])) >= 2 and len(字頭) == len(另):
        寫.筆.寫('幾種', '搭', 寫.筆.名(min((int(m['位']) for m in 料.修 if m['號'] == 號)), int(料.詞[號]['位']) + len(料.詞[號]['原字'])), '無', '無', 寫.數(x), 角色='幾種搭法', 依=tuple((寫.筆.名(int(m['位']), int(m['位']) + len(m['修'])) for m in 字頭)))
        return _交代(寫, '幾種搭法')
    各一 = [(n, h) for n, h in 另 if n['值'] == '1' and h in 料.詞]
    if len(各一) >= 2 and len(各一) == len(另):
        寫.筆.寫('幾種', '搭', 名格(號), '無', '無', 寫.數(x), 角色='幾種搭法', 依=tuple((y for n, h in 各一 for y in (寫.數(n), 名格(h)))))
        return _交代(寫, '幾種搭法')
    每 = {d['號'] for d in 語.取欄(料.行, '用處') if d['哪種'] == '每一個'}
    if len(另) == 1 and 另[0][0]['值'] == '1' and (另[0][1] in 每 or 料.詞.get(另[0][1], {}).get('原字', '').lower() in 查.用處的字('每一個')):
        寫.筆.寫('幾種', '搭', 名格(號), '無', '無', 寫.數(x), 角色='幾種搭法', 依=(寫.數(另[0][0]),))
        return _交代(寫, '幾種搭法')
    從 = [(n, h) for n, h in 另 if any((h in 料.誰(v, '從') for v in 料.動))]
    群 = [(n, h) for n, h in 另 if (n, h) not in 從]
    if 挑 and len(群) == 1 and (len(從) <= 1) and (群[0][1] in 料.詞):
        寫.筆.寫('幾種', '挑', 名格(群[0][1]), 寫.數(群[0][0]), 寫.數(從[0][0]) if 從 else '無', 寫.數(x), 角色='幾種挑法')
        return _交代(寫, '幾種挑法')
    if 名 == 'pair' and (not 群) and (len(從) == 1):
        寫.筆.寫('幾種', '挑', 寫.筆.名(*料.起迄(從[0][1])), 寫.筆.空('數', int(料.詞[號]['位']), 料.詞[號]['原字']), 寫.數(從[0][0]), 寫.數(x), 角色='幾種挑法')
        return _交代(寫, '幾種挑法')
    if 排 and (not 從) and (len(群) <= 1):
        寫.筆.寫('幾種', '排', 名格(群[0][1]) if 群 else 名格(號), 寫.數(群[0][0]) if 群 else '無', '無', 寫.數(x), 角色='幾種排法')
        return _交代(寫, '幾種排法')
    if 另 or (挑 and 名 in 字()['法']):
        return False
    寫.筆.寫('幾種', '搭', 名格(號), '無', '無', 寫.數(x), 角色='幾種搭法')
    return _交代(寫, '幾種搭法')

def _說挑(寫) -> bool:
    料 = 寫.料
    for v, d in 料.動.items():
        受, 從 = (料.誰(v, '受'), 料.誰(v, '從'))
        if d['原形'].lower() not in 字()['挑'] or len(受) != 1 or len(從) != 1 or (受[0] not in 料.詞) or (料.詞[受[0]]['原形'].lower() not in 字()['一群']):
            continue
        另 = _幾個什麼(料)
        幾 = [n for n, h in 另 if h in 料.誰(受[0], '內')]
        共 = [n for n, h in 另 if h == 從[0]]
        if len(幾) == len(共) == 1 and len(另) == 2:
            寫.筆.寫('幾種', '挑', 寫.筆.名(*料.起迄(從[0])), 寫.數(幾[0]), 寫.數(共[0]), '無', 角色='挑一群')
            return _交代(寫, '挑一群')
    for h, d in 料.詞.items():
        另 = [(n, x) for n, x in _幾個什麼(料) if x != h and n['怎麼跟'] != '次數']
        人 = 料.誰(h, '內')
        次 = [n for n in 料.數 if n['怎麼跟'] == '次數']
        if d['原形'].lower() == 'pair' and any((n['跟'] == h and n['值'] == 'every' for n in 料.數)) and (len(另) <= 1 == len(人)) and (人[0] in 料.詞) and (len(料.動) == 1) and all((n['值'] == '1' for n in 次)) and any((h in 料.誰(v, '主') for v in 料.動)) and (not 另 or 另[0][1] in 人 or any((另[0][1] in (g, *料.誰(g, '內')) for g in (*料.誰(h, '處'), *料.誰(人[0], '處'), *料.誰(人[0], '內'), *料.誰(h, '從'))))):
            二 = next((n for n in 料.數 if n['跟'] == h and n['值'] == '2'))
            寫.筆.寫('幾種', '挑', 寫.筆.名(*料.起迄(人[0])), 寫.筆.空('數', int(二['位']), 二['原字']), 寫.數(另[0][0]) if 另 else '無', '無', 角色='每兩個一次')
            return _交代(寫, '每兩個一次')
    return False

def _說限制(寫) -> bool:
    料, 另 = (寫.料, _幾個什麼(寫.料))
    if not 另 or len(料.動) > 2 or 另[0][1] not in 料.詞:
        return False
    (n, h), 情形 = (另[0], {d['情形'] for d in 料.動.values()})
    字們 = {d['原形'].lower() for 表 in (料.詞, 料.字) for d in 表.values()}
    名 = lambda: 寫.筆.名(*料.起迄(h))
    if len(另) == 1 and ('必須' in 情形 or _樣們(料, h) & 字()['指定']) and 字們 & (字()['黏'] | 字()['兩端']):
        怎 = '兩端' if 字們 & 字()['兩端'] else '黏'
        寫.筆.寫('幾種', 怎, 名(), 寫.數(n), '無', '無', 角色='限制')
        return _交代(寫, '限制')
    if len(另) == 2 and '不能' in 情形 and (另[1][1] in 料.詞) and any((另[1][1] in 料.誰(v, '帶') for v in 料.動)):
        寫.筆.寫('幾種', '不配', 名(), 寫.數(n), 寫.數(另[1][0]), '無', 角色='限制', 依=(寫.筆.名(*料.起迄(另[1][1])),))
        return _交代(寫, '限制')
    最 = [d for d in 料.字.values() if '最' in d.values()]
    if len(另) == 1 and 字們 & 字()['沒有'] and (len(最) == 1):
        寫.筆.寫('幾種', '不配', 名(), 寫.數(n), 寫.筆.空('數', int(最[0]['位']), 最[0]['原字']), '無', 角色='限制', 依=tuple((寫.筆.名(*料.起迄(m['號'])) for m in 料.修 if m['位'] == 最[0]['位'] and m['號'] in 料.詞)))
        return _交代(寫, '限制')
    return False

def _提供(寫) -> bool:
    料, 另 = (寫.料, _幾個什麼(寫.料))
    if len(料.動) != 1 or not 另:
        return False
    (v, d), = 料.動.items()
    主 = 料.誰(v, '主')
    if d['原形'].lower() not in 字()['提供'] or d['情形'] != '發生' or len(主) != 1 or (主[0] not in 料.詞) or any((r['號'] == v and r['角色'] not in ('主', '受') for r in 料.角)):
        return False
    if any((h not in 料.誰(v, '受') or h not in 料.詞 or 料.詞[h]['型別'] in ('錢', '時間', '人') for _, h in 另)) or len(另) != len(料.誰(v, '受')):
        return False
    if d['時態'] == '過去' and any((場合動詞.照字(d['原形'], 料.詞[h]['原形']) == '失' for _, h in 另)):
        return False
    if 料.句[max((料.起迄(h)[1] for _, h in 另)):].strip(' .') and (not any((料.誰(h, '內') for _, h in 另))):
        return False
    主格 = 寫.人(主[0])
    for n, h in 另:
        寫.筆.寫('量', 主格, 寫.一包(h), 寫.數(n), 角色='有')
    return _交代(寫, '那裡有')

def _各挑一個(寫) -> bool:
    料 = 寫.料
    if not any((d['原形'].lower() in 字()['挑'] | 字()['搭起來'] and d['情形'] == '發生' for d in 料.動.values())):
        return False
    數們 = [n for n in 料.數 if n['值'].isdigit() and (n['原字'].lower() == 'one' or not 查.數是(n, '一個'))]
    依詞 = {}
    for n in 數們:
        依詞.setdefault(n['跟'], []).append(n)
    對們 = []
    for h, ns in 依詞.items():
        if h not in 料.詞 or 料.詞[h]['型別'] in ('錢', '時間') or len(ns) != 2:
            return False
        其中 = [n for n in ns if n['怎麼跟'] == '其中' and n['值'] == '1']
        總 = [n for n in ns if n['怎麼跟'] == '幾個']
        if len(其中) != 1 or len(總) != 1:
            return False
        對們.append((其中[0], 總[0], h))
    if len(對們) < 2:
        return False
    主 = next((h for v in 料.動 for h in 料.誰(v, '主') if h in 料.詞), None)
    名 = next((h for v, d in 料.動.items() for h in 料.誰(v, '受') if h in 料.詞 and h not in 依詞), None)
    主格 = 寫.人(主 or 名) if 主 or 名 else 寫.筆.空('人')
    for _, 總, h in 對們:
        寫.筆.寫('量', 主格, 寫.一包(h), 寫.數(總), 角色='有')
    寫.筆.寫('幾種', '各一', 寫.筆.名(*料.起迄(名)) if 名 else '無', '無', '無', '無', 角色='各挑一個', 依=tuple((y for 一, _, h in 對們 for y in (寫.筆.名(int(一['位']), int(一['位']) + len(一['原字'])), 寫.筆.名(*料.起迄(h))))))
    return _交代(寫, '各挑一個')

def _組成(寫) -> bool:
    料, 另 = (寫.料, _幾個什麼(寫.料))
    if len(料.動) != 1 or len(另) < 2:
        return False
    (v, d), = 料.動.items()
    主 = 料.誰(v, '主')
    if d['原形'].lower() not in 字()['組成'] or d['情形'] != '發生' or len(主) != 1 or (主[0] not in 料.詞):
        return False
    if 料.詞[主[0]]['型別'] in ('人', '動物'):
        return False
    if any((n['值'] != '1' or h not in 料.詞 or h == 主[0] for n, h in 另)):
        return False
    寫.筆.寫('幾種', '各一', 寫.筆.名(*料.起迄(主[0])), '無', '無', '無', 角色='各挑一個', 依=tuple((y for n, h in 另 for y in (寫.數(n), 寫.筆.名(*料.起迄(h))))))
    return _交代(寫, '各挑一個')

def _不限(寫) -> bool:
    料 = 寫.料
    if len(料.動) != 1:
        return False
    (v, d), = 料.動.items()
    法詞 = next((h for h, c in 料.詞.items() if c['原形'].lower() in 字()['法'] | 字()['搭成的']), None)
    if not 法詞:
        return False
    字集 = {x['原形'].lower() for x in 料.字.values()}
    動合 = d['原形'].lower() in 字()['不限'] or (d['原形'].lower() == 'be' and bool(字集 & (字()['不一樣'] | {'allowed', 'permitted'})))
    if not 動合:
        return False
    否定 = d['情形'] != '發生' or bool(字集 & {'not', 'no', 'never', 'without', 'except', 'only'}) or any((n['原字'].lower() == 'no' for n in 料.數))
    if 否定:
        寫.筆.寫('幾種', '不配', 寫.筆.名(*料.起迄(法詞)), '無', '無', '無', 角色='限制', 依=tuple((寫.筆.名(int(n['位']), int(n['位']) + len(n['原字'])) for n in 料.數 if n['值'] == 'no')))
        return _交代(寫, '限制')
    if _幾個什麼(料):
        return False
    有任 = any((n['值'] in ('any', 'every') for n in 料.數)) or bool(字集 & {'any', 'all', 'every'})
    if not 有任:
        return False
    寫.筆.寫('幾種', '不限', 寫.筆.名(*料.起迄(法詞)), '無', '無', '無', 角色='不限')
    return _交代(寫, '不限')
