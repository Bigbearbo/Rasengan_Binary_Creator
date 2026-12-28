# -*- coding: utf-8 -*-
from 占位讀者 import 佔空的字, 是位子的字

def 佔了幾個(寫) -> bool:
    料 = 寫.料
    們 = [n for n in 料.數 if 料.詞.get(n['跟'], {}).get('原形') in 是位子的字() and n['怎麼跟'] == '幾個']
    省 = not 們 and len(料.數) == 1 and (料.數[0]['怎麼跟'] == '省略') and 料.數[0]['值'].isdigit()
    們 = 們 or 料.數 if 省 else 們
    if len(料.動) != 1 or len(們) != 1:
        return False
    數, (號, 動) = (們[0], next(iter(料.動.items())))
    鐘 = [x for x in 料.誰(號, '時') if x in 料.詞 and 料.詞[x]['型別'] == '時間']
    if any((n is not 數 and n['值'] != '1' and (n['跟'] not in 鐘) for n in 料.數)):
        return False
    角 = [r for r in 料.角 if r['號'] == 號]
    if 動['情形'] != '發生' or 料.誰(號, '主') not in (['空'], [數['跟']], 鐘) or 數['跟'] not in (*料.誰(號, '主'), *料.誰(號, '受')) or any((r['角色'] not in ('主', '受', '樣', '為', '久', '時', '共') and (not (r['角色'] == '到' and r['依據'] == 'for')) for r in 角)):
        return False
    字 = next((w for w in (動['原字'], *({**料.詞, **料.字}.get(x, {}).get('原字', '') for x in 料.誰(號, '樣'))) if w.lower() in {*佔空的字('佔了'), *佔空的字('訂了又退')}), '')
    修 = {m['修'].lower() for m in 料.修 if m['號'] == 數['跟']}
    退 = 字.lower() in 佔空的字('訂了又退')
    if not 字 or 修 - {'more', 'another', 'other'} or (省 and (not 退) and (not 修)) or (退 and 修):
        return False
    給 = [*dict.fromkeys((x for 色 in ('為', '久', '時', '到') for x in 料.誰(號, 色) if x in 料.詞))]
    給 += [x for x, d in 料.詞.items() if d['型別'] == '時間' and x not in 給 and (not any((r['誰'] == x for r in 料.角))) and (not any((n['跟'] == x for n in 料.數)))]
    寫.筆.寫('裝載', '外', 寫.筆.空('東西') if 省 else 寫.一包(數['跟']), 寫.數(數), 角色='佔了' + ('·多' if 修 else '·退' if 退 else '') + f'·{字.lower()}', 依=tuple((寫.筆.名(min([料.起迄(y)[0] for y in (x, *料.誰(x, '屬')) if y in 料.詞] + [int(n['位']) for n in 料.數 if n['跟'] == x]), 料.起迄(x)[1]) for x in 給)))
    for m in 料.修:
        if m['號'] == 數['跟'] and m['位']:
            寫.筆.用到('又', int(m['位']), int(m['位']) + len(m['修']))
    寫.用過.update((int(n['位']) for n in 料.數 if n['跟'] in 鐘))
    寫.筆.用到('什麼情形', 0, len(料.句))
    return True

def 帶著位子(寫) -> None:
    料 = 寫.料
    for r in 料.角:
        車, 位 = (r['號'], r['誰'])
        if r['角色'] != '帶' or r['依據'] != 'with' or 料.詞.get(位, {}).get('原形') not in 是位子的字() or (料.詞.get(車, {}).get('單複') != '單') or (料.詞[車]['型別'] in ('人', '一群人')) or 料.誰(位, '每') or (not any((車 in 料.誰(v, '主') for v in 料.動))):
            continue
        數 = 料.跟的數(位)
        if 數 is not None and 數['值'].isdigit() and (數['怎麼跟'] == '幾個'):
            寫.筆.寫('量', 寫.物(車), 寫.物(位), 寫.數(數), 角色='持有')
            寫.用過.add(int(數['位']))
            寫.用字(('with',), '帶著')
