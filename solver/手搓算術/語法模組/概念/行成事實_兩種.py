# -*- coding: utf-8 -*-
from __future__ import annotations
import 螺旋語 as 語
from 基本 import 查
from 常識.集合 import 說樣子
from .行成事實_共用 import 不懂

def _數們(料) -> list:
    return [n for n in 料.數 if not 查.數是(n, '一個')]

def _有幾個(料, 號):
    們 = [n for n in _數們(料) if n['跟'] == 號 and n['怎麼跟'] == '幾個']
    return 們[0] if len(們) == 1 else None

def 只列種類(行們) -> bool:
    取 = lambda 欄: 語.取欄(list(行們), 欄)
    動, 詞 = (取('動'), {d['號']: d for d in 取('詞')})
    樣 = [r['誰'] for r in 取('角') if r['角色'] == '樣']
    return len(動) == 1 and 動[0]['原形'] == 'be' and (not 取('數')) and bool(取('代')) and (len(樣) > 1) and all((h in 詞 and 詞[h]['單複'] == '多' for h in 樣))

def _數後面的(料, h: str, n) -> tuple:
    return next(((int(m['位']), int(m['位']) + len(m['修'])) for m in 料.修 if m['號'] == h and m['位'] and (int(m['位']) == int(n['位']) + len(n['原字']) + 1)), ())

def _寫面額(寫, 號們) -> bool:
    料 = 寫.料
    for h in 號們:
        們 = [n for n in 料.數 if n['跟'] == h and n['怎麼跟'] == '修']
        元 = next((d for d in 料.字.values() if 們 and int(們[0]['位']) <= int(d['位']) < 料.起迄(h)[1] and (d['原字'] == '$')), None)
        單 = 元 and (int(元['位']), int(元['位']) + 1) or (len(們) == 1 and _數後面的(料, h, 們[0]))
        if len(們) != 1 or not 單:
            return False
        起 = int(料.詞[h]['位'])
        寫.筆.寫('率', 寫.筆.空('數'), 寫.物(h) if 元 else 寫.筆.名(起, 起 + len(料.詞[h]['原字'])), 寫.筆.名(*單), 寫.數(們[0]), 角色='每一個·裝')
        寫.用過.add(int(們[0]['位']))
    return True

def _有哪幾種(寫) -> bool:
    料 = 寫.料
    (動, v), = 料.動.items()
    主, 樣 = (料.誰(動, '主'), 料.誰(動, '樣'))
    if v['原形'] != 'be' or len(主) != 1 or 主[0] not in 料.代 or (len(樣) < 2) or (not all((h in 料.詞 and 料.詞[h]['單複'] == '多' for h in 樣))) or any((n['怎麼跟'] != '修' or n['跟'] not in 樣 for n in _數們(料))):
        return False
    if _數們(料) and (not _寫面額(寫, 樣)):
        return False
    寫.筆.用到('有哪幾種', 0, len(料.句))
    return True

def _有多少錢幾種(寫) -> bool:
    料 = 寫.料
    (動, v), = 料.動.items()
    錢 = [h for h in 料.誰(動, '受') if h in 料.詞 and 料.詞[h]['型別'] == '錢' and _有幾個(料, h)]
    種 = [h for h in [*料.誰(動, '受'), *料.誰(動, '處')] if h in 料.詞 and h not in 錢]
    主 = 料.誰(動, '主')
    if 料.類.get(動) != '有' or len(主) != 1 or len(錢) != 1 or (len(種) < 2) or (len(_數們(料)) != len(種) + 1):
        return False
    寫.筆.寫('量', 寫.人(主[0]), 寫.物(錢[0]), 寫.數(_有幾個(料, 錢[0])), 角色='持有')
    if not _寫面額(寫, 種):
        return False
    寫.筆.用到('有哪幾種', 0, len(料.句))
    return True

def _一共值多少(寫) -> bool:
    料 = 寫.料
    (動, v), = 料.動.items()
    主, 樣 = (料.誰(動, '主'), 料.誰(動, '樣'))
    全 = [m for m in 料.修 if 主 and m['號'] == 主[0] and (m['修'].lower() in 查.用處的字('全部'))]
    if v['原形'] != 'be' or len(主) != 1 or (not 全) or (主[0] not in 料.詞) or (料.詞[主[0]]['原形'].lower() not in {'value', 'worth', 'amount'} | 查.用處的字('量和價錢的名字', '長度的名字')) or (len(樣) != 1) or (樣[0] not in 料.詞) or (料.詞[樣[0]]['型別'] not in ('錢', '度量') and 料.詞[主[0]]['原形'].lower() != 'value') or (not (n := _有幾個(料, 樣[0]))) or (n['值'] == 'x') or (len(_數們(料)) != 1):
        return False
    寫.筆.寫('量', 寫.筆.空('人'), 寫.物(樣[0]), 寫.數(n), 角色='持有')
    寫.筆.用到('一共多少', 0, len(料.句))
    return True

def _整份值多少(寫) -> bool:
    料 = 寫.料
    (動, v), = 料.動.items()
    主, 量 = (料.誰(動, '主'), 料.誰(動, '量'))
    if v['原形'] != 'be' or len(主) != 1 or len(量) != 1 or (主[0] not in 料.詞) or (料.詞[主[0]]['單複'] != '單') or (量[0] not in 料.詞) or (not any((d['原形'] == 'worth' for d in 料.字.values()))) or (not (n := _有幾個(料, 量[0]))) or (n['值'] == 'x') or (len(_數們(料)) != 1):
        return False
    寫.筆.寫('率', 寫.筆.空('數'), 寫.物(主[0]), 寫.物(量[0]), 寫.數(n), 角色='每一個')
    寫.筆.用到('一共多少', 0, len(料.句))
    return True

def _一個多重(寫) -> bool:
    料, 出 = (寫.料, [])
    for 動, v in 料.動.items():
        值 = v['原形'] == 'be' and any((料.字[h]['原形'] in 查.用處的字('值多少') for h in 料.誰(動, '樣') if h in 料.字))
        主, 受 = (料.誰(動, '主'), 料.誰(動, '量' if 值 else '受'))
        if not 值 and v['原形'] != 'weigh' or len(主) != 1 or len(受) != 1 or (主[0] not in 料.詞) or (料.詞[主[0]]['單複'] != '多') or (受[0] not in 料.詞) or (not 值 and 料.詞[受[0]]['型別'] != '度量') or (not (n := _有幾個(料, 受[0]))) or any((m['跟'] == 主[0] for m in 料.數)):
            return False
        出.append((主[0], 受[0], n))
    if len(出) < 2 or len(出) != len(_數們(料)):
        return False
    for 主, 受, n in 出:
        寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(主), 寫.物(受), 寫.數(n), 角色='每一個')
    寫.筆.用到('一個多重', 0, len(料.句))
    return True

def _主受(料, 動) -> tuple:
    主, 受 = (料.誰(動, '主'), 料.誰(動, '受') or 料.誰(動, '樣'))
    if len(主) != 1 or len(受) != 1 or 主[0] not in 料.詞 or (受[0] not in 料.詞) or (not (n := _有幾個(料, 受[0]))):
        return ()
    return (主[0], 受[0], n)

def 有的有的(寫) -> bool:
    料 = 寫.料
    們 = [_主受(料, 動) for 動 in sorted(料.動, key=lambda v: int(料.動[v]['位']))]
    if len(們) != 2 or not all(們) or 料.詞[們[0][1]]['原形'] != 料.詞[們[1][1]]['原形'] or any((n['值'] == 'x' for *_, n in 們)) or (len({料.動[v]['原形'] for v in 料.動}) != 1):
        return False
    (甲, 單甲, 數甲), (乙, 單乙, 數乙) = 們
    別的 = [n for n in _數們(料) if n not in (數甲, 數乙)]
    其餘 = {int(d['位']) for d in 語.取欄(料.行, '用處') if d['哪種'] == '其餘'}
    if len(別的) == 1 and 別的[0]['跟'] == 甲 and (別的[0]['值'] == 'some') and (int(料.詞[乙]['位']) in 其餘):
        名們 = (寫.物(甲), 寫.物(甲))
    elif len(別的) == 2 and all((查.數是(n, '每一個') for n in 別的)) and ([n['跟'] for n in 別的] == [甲, 乙]) and (len({m['修'] for h in (甲, 乙) for m in 料.修 if m['號'] == h}) == 2):
        名們 = (寫.一包(甲), 寫.一包(乙))
    else:
        return False
    for 名, 單, n in zip(名們, (單甲, 單乙), (數甲, 數乙)):
        寫.筆.寫('率', 寫.筆.空('數'), 名, 寫.物(單), 寫.數(n), 角色='每一個')
    for d in 語.取欄(料.行, '用處') if 名們[0] is 名們[1] or 名們[0] == 名們[1] else ():
        if d['哪種'] == '其餘':
            寫.筆.用到('哪一個', int(d['位']), int(d['位']) + len(d['原字']))
    for n in 別的:
        寫.筆.用到('隨便一個', int(n['位']), int(n['位']) + len(n['原字']))
    寫.筆.用到('有的、別的', 0, len(料.句))
    return True

def _真的動(料) -> list:
    樣 = {h for v in 料.動 for h in 料.誰(v, '樣')}
    return [v for v in 料.動 if v not in 樣]

def _問哪種價的(寫) -> bool:
    料, 數們 = (寫.料, _數們(寫.料))
    x = [n for n in 數們 if n['值'] == 'x']
    動們 = _真的動(料)
    if len(x) != 1 or len(數們) != 2 or x[0]['跟'] not in 料.詞 or (len(動們) != 1):
        return False
    h, 價 = (x[0]['跟'], next((n for n in 數們 if n is not x[0])))
    動, = 動們
    if 價['跟'] == h and 價['怎麼跟'] == '修':
        單 = next(((int(d['位']), int(d['位']) + len(d['原字'])) for d in 料.字.values() if int(價['位']) <= int(d['位']) < 料.起迄(h)[1] and d['原字'] == '$'), None) or _數後面的(料, h, 價) or None
    elif (主受 := _主受(料, 動)) and 主受[0] == h and (主受[2] is 價):
        單 = 料.起迄(主受[1])
    else:
        return False
    if 單 is None:
        return False
    d = 料.詞[h]
    名 = 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.寫('量', 寫.筆.空('人'), 名, 寫.數(x[0]), 角色='持有')
    寫.筆.寫('率', 寫.筆.空('數'), 名, 寫.筆.名(*單), 寫.數(價), 角色='每一個')
    寫.筆.用到('哪一種價錢、大小', 0, len(料.句))
    for v in 料.誰(動, '樣'):
        if v in 料.動:
            寫.筆.用到('做好的那些', int(料.動[v]['位']), int(料.動[v]['位']) + len(料.動[v]['原字']))
    return True

def 問哪一種大小(寫, 行們: list) -> bool:
    修 = [n for n in _數們(寫.料) if n['怎麼跟'] == '修']
    if len(_真的動(寫.料)) != 1 or len(修) != 1 or (len(寫.料.動) == 1 and any((f"@{修[0]['位']} " in x or f"{修[0]['原字']}-" in x for x in 行們 if x.startswith('(')))) or (not _問哪種價的(寫)):
        return False
    寫.用過.update((int(n['位']) for n in 寫.料.數))
    return True

def _裝在幾個裡(寫) -> bool:
    料 = 寫.料
    (動, v), = 料.動.items()
    受 = [h for h in 料.誰(動, '受') if h in 料.詞 and 料.詞[h]['型別'] != '容器']
    箱們 = sorted((h for h, d in 料.詞.items() if d['型別'] == '容器' and d['單複'] == '多' and (int(d['位']) > int(v['位']))), key=lambda h: int(料.詞[h]['位']))
    if 料.類.get(動) != '放' and v['原形'] not in ('pack', 'ship', 'store') or len(受) != 1 or (not 箱們) or (not 料.誰(動, '處') + 料.誰(動, '到')):
        return False
    物, 數們 = (受[0], _數們(料))
    if len(箱們) == 1 and (總 := _有幾個(料, 物)) and (幾 := _有幾個(料, 箱們[0])) and (len(數們) == 2) and (not {'x', 'all'} & {總['值'], 幾['值']}):
        寫.筆.寫('量', 寫.筆.空('人'), 寫.物(箱們[0]), 寫.數(幾), 角色='持有')
        寫.筆.寫('率', 寫.數(總), 寫.一包(箱們[0]), 寫.物(物), 寫.筆.空('數'), 角色='每一個')
    elif len(箱們) >= 2 and len(數們) == len(箱們) and (not any((n['跟'] == 物 for n in 數們))):
        位 = [int(料.詞[h]['位']) for h in 箱們] + [len(料.句)]
        for h, 起, 迄, n in zip(箱們, 位, 位[1:], sorted(數們, key=lambda n: int(n['位']))):
            if not 起 < int(n['位']) < 迄 or 料.句[起 + len(料.詞[h]['原字']):int(n['位'])].split() != ['of']:
                return False
        for h, 起, n in zip(箱們, 位, sorted(數們, key=lambda n: int(n['位']))):
            修 = [int(m['位']) for m in 料.修 if m['號'] == h and m['位'] and (int(m['位']) < 起)]
            前 = 料.句.rfind(' ', 0, 起 - 1) + 1
            頭 = min([起, *修]) if 修 else 前 if 說樣子(料.句[前:起 - 1]) else 起
            寫.筆.寫('率', 寫.筆.空('數'), 寫.筆.名(頭, 起 + len(料.詞[h]['原字'])), 寫.物(物), 寫.數(n), 角色='每一個')
    else:
        return False
    寫.筆.用到('裝在幾個裡', 0, len(料.句))
    return True

def 一起說(句: str) -> bool:
    from . import 行成事實
    if ' and ' not in 句 and ' while ' not in 句 and (', ' not in 句) or 句.endswith('?'):
        return False
    try:
        return 有的有的(行成事實._寫(行成事實._料(句)))
    except Exception:
        return False

def 記(開) -> object:
    for 支 in (_有哪幾種, _有多少錢幾種, _一共值多少, _整份值多少, _一個多重, _裝在幾個裡, _問哪種價的):
        寫 = 開()
        if not 寫.料.動 or (支 is not _一個多重 and len(寫.料.動) != 1):
            continue
        try:
            是 = 支(寫)
        except 不懂:
            continue
        if 是:
            寫.用過.update((int(n['位']) for n in 寫.料.數))
            return 寫
    return None
