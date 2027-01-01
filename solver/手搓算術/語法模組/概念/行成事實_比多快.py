# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def 像(句: str) -> bool:
    from .比較 import 字表
    字們 = {w.strip('.,').lower() for w in 句.split()}
    return bool(字們 & {*字表()['多'], *字表()['少']}) and bool(字們 & {'per', 'each', 'every', 'a', 'an'})

def _另外的(料, 號) -> list:
    import 數詞
    return [(int(m['位']), m['修']) for m in 料.修 if m['號'] == 號 and m['位'] and ((w := m['修'].lower()) in 數詞.第幾 and w != 'first' or w in 查.用處的字('又一份') or (w.endswith('er') and w[:-1].rstrip('e') and (w not in ('other', 'former'))))]

def 讀(寫, 誰或什麼) -> bool:
    import 單位換算
    from .比較 import 字表
    料, 多少 = (寫.料, {**dict.fromkeys(字表()['多'], ''), **dict.fromkeys(字表()['少'], '-')})
    if len(料.動) != 1:
        return False
    (號, 動), = 料.動.items()
    主, 受, 比, 久 = (料.誰(號, 色) for 色 in ('主', '受', '比', '久'))
    if 動['情形'] not in ('發生', '還沒') or len(主) != 1 or len(受) != 1 or (受[0] not in 料.詞) or (len(比) > 1) or (len(久) > 1) or {r['角色'] for r in 料.角 if r['號'] == 號} - {'主', '受', '每', '比', '久'}:
        return False
    物, 數 = (受[0], 料.跟的數(受[0]))
    字們 = [m for m in 料.修 if m['號'] == 物 and m['位']]
    每 = [*dict.fromkeys((r['誰'] for r in 料.角 if r['號'] in (物, 號) and r['角色'] == '每'))]
    if not 數 or 數['值'] in ('1', 'x') or len(字們) != 1 or (字們[0]['修'].lower() not in 多少) or (len(每) != 1) or (not 單位換算.倍(料.詞.get(每[0], {}).get('原形', ''), 'minute')):
        return False
    久時 = 料.詞[久[0]] if 久 and 久[0] in 料.詞 and 單位換算.倍(料.詞[久[0]].get('原形', ''), 'minute') else None
    久數 = 料.跟的數(久[0]) if 久時 else None
    if 久 and (not 久時 or not 久數 or 久數['值'] == 'x'):
        return False
    底 = 料.跟的數(每[0])
    if 底 and 底['值'] not in ('1', 'each', 'every') or any((h not in {物, 每[0], *主, *比, *久} for h in 料.詞)) or any((n['值'] != '1' and n is not 數 and (n is not 底) and (n is not 久數) for n in 料.數)):
        return False
    另 = _另外的(料, 主[0])
    比大小 = any((字.lower().endswith('er') and 字.lower() != 'another' for _, 字 in 另))
    少 = 多少[字們[0]['修'].lower()] == '-'
    if not 比 and (not 比大小) and (not 少) and (not 另 or 料.類.get(號) not in ('做出', '做', '拿到') or 查.字的用處(動['原形']) & {'又一份的動作', '灌進去'} or (動['原形'] == 'add') or __import__('事實_進出').是容量(料.詞[物]['原形'])):
        return False
    d, 時 = (料.詞[物], 料.詞[每[0]])
    頭, 尾 = (int(d['位']), int(時['位']) + len(時['原字']))
    說法 = 料.句[頭:尾].split()
    if len(說法) != 3 or 說法[1].lower() not in ('per', 'each', 'every', 'a', 'an'):
        return False
    名 = lambda x: 寫.筆.名(int(x['位']), int(x['位']) + len(x['原字']))
    乙 = 誰或什麼(寫, 比[0]) if 比 else 寫.筆.空('人')
    值 = 寫.數(數)
    值 = 值 if not 多少[字們[0]['修'].lower()] else type(值)(值.位, 值.字, f'-{值.值}')
    他 = 誰或什麼(寫, 主[0])
    寫.筆.寫('比做量', 他, 動['原字'], 乙, '·'.join(說法), '差', 值, 角色='比', 依=(名(動), 寫.筆.名(頭, 尾), 寫.筆.名((中 := (頭 + 料.句[頭:尾].index(f' {說法[1]} ') + 1)), 中 + len(說法[1]))))
    if 久時 and 久數:
        寫.筆.寫('做量', 他, 動['原字'], 久時['原字'], 寫.數(久數), 角色='做', 依=(名(動), 名(久時)))
    if 料.類.get(號) in ('做出', '拿到'):
        寫.筆.寫('做流', 他, 動['原字'], 名(d) if d['型別'] == '錢' else 寫.物(物), '外', 他, 角色='流進', 依=(名(動),))
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    for x in 字們:
        寫.筆.用到('比多少', int(x['位']), int(x['位']) + len(x['修']))
    for 位, 字 in [*另, *(_第幾的(料, 比[0]) if 比 else [])]:
        寫.筆.用到('哪一個', 位, 位 + len(字))
    寫.用過 |= {int(n['位']) for n in 料.數 if n['位']}
    寫.每過 = True
    寫.用字(('per', 'each', 'every', 'than', 'a', 'an', 'the', 'for'), '比多快')
    return True

def _第幾的(料, 號) -> list:
    return [(int(m['位']), m['修']) for m in 料.修 if m['號'] == 號 and m['位']]
