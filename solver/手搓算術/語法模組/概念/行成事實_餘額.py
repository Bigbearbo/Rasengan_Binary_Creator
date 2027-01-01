# -*- coding: utf-8 -*-
from __future__ import annotations

def _表() -> dict:
    import 載入
    return 載入.表('概念/行成事實_餘額.json')

def _戶頭(料, 號: str, 錢: str) -> bool:
    from .行成事實_放著 import 服務
    return 號 in 料.詞 and bool((服務(料, 號, 錢) or {}).get('可以負'))

def _在零下(料, 動: str, 表: dict) -> list | None:
    出 = []
    for r in 料.角:
        if r['號'] == 動 and r['角色'] == '處':
            字 = (料.詞.get(r['誰']) or 料.字.get(r['誰']) or {}).get('原字', '').lower()
            if 字 not in 表['零下'].get(r['依據'].lower(), ()):
                return None
            出 += [r['依據'], 字]
    return 出

def 讀(寫) -> bool:
    料, 表 = (寫.料, _表())
    if len(料.動) != 1:
        return False
    動, v = next(iter(料.動.items()))
    錢們 = [k for k, d in 料.詞.items() if d['型別'] == '錢']
    原 = v['原形'].lower()
    if len(錢們) != 1 or v['情形'] != '發生' or v['時態'] == '以後':
        return False
    錢, 主 = (錢們[0], 料.誰(動, '主'))
    數們 = [n for n in 料.數 if n['跟'] == 錢 and n['怎麼跟'] == '幾個']
    if len(數們) != 1 or any((n['跟'] in 料.詞 and (not __import__('基本.查', fromlist=['數是']).數是(n, '一個')) and (n['原字'].lower() != 'the') for n in 料.數 if n is not 數們[0] and n['跟'] != 錢)):
        return False
    用, 額 = ([v['原字']], '')
    if 原 in 表['透支']:
        誰, 對 = (料.誰(動, '受'), 錢 in 料.誰(動, '量'))
        負 = True
    elif 原 in 表['一開始']:
        誰, 對, 負 = (主, 料.誰(動, '價') == [錢], False)
    elif 料.類.get(動) == '有':
        誰, 額們 = (主, 料.誰(動, '受'))
        額 = 額們[0] if len(額們) == 1 and 料.詞.get(額們[0], {}).get('原形') in 表['餘額'] else ''
        對 = bool(額) and 料.誰(額, '內') == [錢]
        負們 = [m['修'] for m in 料.修 if m['號'] == 額 and m['修'].lower() in 表['負的']]
        負, 用 = (bool(負們), [*用, *負們])
    elif 料.類.get(動) == '是':
        誰, 對, 零下 = (主, [x for x in 料.誰(動, '樣') if x in 料.詞] == [錢], _在零下(料, 動, 表))
        if 零下 is None:
            return False
        對 = 對 or (bool(零下) and 錢 in 料.誰(動, '量'))
        負, 用 = (bool(零下), [*用, *零下])
        額 = 主[0] if len(主) == 1 and 料.詞.get(主[0], {}).get('原形') in 表['餘額'] else ''
        if 額:
            誰 = [x for 色 in ('處', '內', '屬') for x in 料.誰(額, 色) if _戶頭(料, x, 錢)] or 主
        elif not 負:
            return False
    else:
        return False
    if not 對 or len(誰) != 1 or (not _戶頭(料, 誰[0], 錢)) or (負 and (not 數們[0]['值'][:1].isdigit())):
        return False
    幾 = 寫.數(數們[0])
    if 負:
        幾 = 幾._replace(值='-' + str(幾.值))
    零 = tuple((寫.數(n) for n in 料.數 if n['原字'].lower() in map(str.lower, 用)))
    寫.筆.寫('量', 寫.人(誰[0]), 寫.物(錢), 幾, 角色='持有', 依=零)
    寫.用字(tuple((x.lower() for x in 用)), '餘額')
    for x in {y for 號 in {誰[0], 額} - {''} for y in 料.誰(號, '屬')}:
        if (d := (料.詞.get(x) or 料.代.get(x))) and x != 誰[0]:
            起, 迄 = (int(d['位']), int(d['位']) + len(d['原字']))
            寫.筆.用到('主語', 起, 迄 + 2 * 料.句[迄:].startswith("'s"))
    if 額 and 額 != 誰[0]:
        寫.用字((料.詞[額]['原字'].lower(),), '餘額')
    return True
