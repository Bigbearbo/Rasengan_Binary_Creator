# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def _有(字: str, *用處們: str) -> bool:
    return bool({*用處們} & {*查.字的用處(字.lower())})

def _問在哪碰面(寫, 誰或什麼) -> bool:
    from .相隔 import 字
    料 = 寫.料
    (號, 動), = 料.動.items()
    主, 從, 受 = (料.誰(號, 色) for 色 in ('主', '從', '受'))
    幾 = [n for n in 料.數 if n['值'] == 'x']
    if 動['原形'] not in 字('碰面') or not len(主) == len(從) == len(受) == len(幾) == 1 or 主[0] not in 料.代 or (料.代[主[0]]['原字'].lower() != 'they') or (幾[0]['跟'] != 受[0]):
        return False
    修 = {m['修'].lower() for m in 料.修 if m['號'] == 從[0]}
    if 料.詞.get(從[0], {}).get('原形') not in ('start', 'beginning') and (not 修 & {'starting', 'same'}) or len(料.詞) > 2:
        return False
    單 = 料.詞.get(受[0])
    if 單 and 單['型別'] != '度量':
        return False
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    寫.筆.寫('相隔', 誰或什麼(寫, 主[0]), '互相', 動['原字'], '碰面', 單['原字'] if 單 else '無', 寫.數(幾[0]), 角色='相隔', 依=(名(動), *([名(單)] if 單 else [])))
    for d in (*料.詞.values(), *料.字.values()):
        寫.筆.用到('在哪碰面', int(d['位']), int(d['位']) + len(d['原字']))
    寫.用字(('from', 'the'), '在哪碰面')
    return True

def 讀(寫, 誰或什麼) -> bool:
    import 單位換算
    import 文法部件
    from .相隔 import 字
    料 = 寫.料
    if len(料.動) != 1:
        return False
    if any((n['值'] == 'x' for n in 料.數)):
        return _問在哪碰面(寫, 誰或什麼)
    (號, 動), = 料.動.items()
    格 = lambda 色: [r for r in 料.角 if r['號'] == 號 and r['角色'] == 色]
    原 = lambda x: {'原形': '', '原字': '', **(料.詞.get(x) or 料.字.get(x) or 料.代.get(x) or {})}
    是時 = lambda x: 料.詞.get(x, {}).get('型別') == '時間'
    晚 = [r for r in 格('量') if 是時(r['誰']) and 原(r['依據'])['原字'].lower() in ('later', 'afterward', 'afterwards')] or [r for r in 格('時') if 是時(r['誰']) and r['依據'].lower() == 'after']
    是長 = lambda x: any((單位換算.倍(料.詞.get(x, {}).get('原形', ''), u) for u in ('meter', 'inch')))
    快 = [{'誰': x} for x in 料.詞 if 是長(x)]
    每, 主 = ([r for r in 料.角 if r['角色'] == '每' and 是長(r['號'])], 格('主'))
    if len(晚) != 1 or len(快) != 1 or len(每) != 1 or (len(主) != 1) or (動['情形'] not in ('發生', '還沒')) or (not (文法部件.走動(動['原形']) or 動['原形'] in (*字('出發'), *字('追'), *字('也是走'), *字('騎車'), 'leave', 'go'))):
        return False
    久, 遠 = (料.跟的數(晚[0]['誰']), 料.跟的數(快[0]['誰']))
    if not 久 or not 遠 or (not 單位換算.倍(料.詞.get(每[0]['誰'], {}).get('原形', ''), 'minute')):
        return False
    同 = lambda x: any((m['號'] == x and m['修'].lower() == 'same' for m in 料.修))
    往, 說過, 地們 = (格('往'), {晚[0]['誰'], 快[0]['誰'], 每[0]['誰'], 主[0]['誰']}, [r for 色 in ('受', '從', '處', '到') for r in 格(色)])
    朝 = {r['誰']: '同向' if 同(r['誰']) else '離開' for r in 地們 if 原(r['誰'])['原形'] in ('direction', 'way') and (同(r['誰']) or any((m['號'] == r['誰'] and m['修'].lower() == 'opposite' for m in 料.修)))}
    if 動['原形'] in 字('追'):
        朝 = {**朝, **{r['誰']: '同向' for r in 格('受')}}
    哪裡 = []
    for r in 地們:
        x = r['誰']
        if x in 朝 or (x in 料.詞 and _有(原(x)['原形'], '一條路', '走的路')):
            continue
        if x not in 料.詞 or r['角色'] not in ('受', '從') or any((m['號'] == x and m['修'].lower() in ('another', 'different', 'other') for m in 料.修)):
            return False
        哪裡.append(x)
    if len(往) > 1 or len(朝) > 1 or len(哪裡) > 1 or any((h not in 說過 | {r['誰'] for r in (*地們, *往)} for h in 料.詞)):
        return False
    if not 朝 and any((r['角色'] == '處' and 同(r['誰']) and _有(原(r['誰'])['原形'], '一條路', '走的路') for r in 地們)):
        朝 = {'路': '同向'}
    幾個 = {int(n['位']) for n in 料.數 if n['跟'] not in (晚[0]['誰'], 快[0]['誰']) and n['怎麼跟'] != '編號' and (n['值'] != '1')}
    if 幾個:
        return False
    名 = lambda d: 寫.筆.名(int(d['位']), int(d['位']) + len(d['原字']))
    人 = 主[0]['誰']
    誰 = 名(料.字[人]) if 人 in 料.字 else 誰或什麼(寫, 人)
    單, 時, 等 = (料.詞[快[0]['誰']], 料.詞[每[0]['誰']], 料.詞[晚[0]['誰']])
    寫.筆.寫('做率', 誰, 動['原字'], 單['原字'], 時['原形'], 寫.數(遠), 角色='走', 依=(名(動), 名(單), 名(時)))
    寫.筆.寫('相隔', 誰, '無', 動['原字'], '落後', 等['原字'], 寫.數(久), 角色='晚出發', 依=(名(動), 名(等)))
    if 哪裡:
        寫.筆.寫('相隔', 誰, 寫.物(哪裡[0]), 動['原字'], '從', '無', '同處' if 同(哪裡[0]) else '無', 角色='相隔', 依=(名(動),))
    if 往:
        地 = 往[0]['誰']
        寫.筆.寫('相隔', 誰, 寫.物(地) if 地 in 料.詞 else '另一個', 動['原字'], '走向', '無', '無', 角色='相隔', 依=(名(動),))
    elif 朝:
        寫.筆.寫('相隔', 誰, '另一個', 動['原字'], next(iter(朝.values())), '無', '無', 角色='相隔', 依=(名(動),))
    for d in (*料.詞.values(), *料.字.values(), *(料.代[r['誰']] for r in 料.角 if r['角色'] in ('屬', '受') and r['誰'] in 料.代), 動):
        寫.筆.用到('晚出發', int(d['位']), int(d['位']) + len(d['原字']))
    for m in 料.修:
        寫.筆.用到('晚出發', int(m['位']), int(m['位']) + len(m['修']))
    寫.用過 |= {int(n['位']) for n in 料.數 if n['位']}
    寫.用字(('the', 'a', 'an', 'at', 'from', 'in', 'along', 'on', 'per', 'toward', 'towards'), '晚出發')
    return True
