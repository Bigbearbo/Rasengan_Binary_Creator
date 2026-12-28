# -*- coding: utf-8 -*-
from 基本 import 查

def _預算(料, x) -> bool:
    卡 = 料.詞.get(x, {})
    return 卡.get('型別') == '錢' and 'fund' in 卡.get('屬於', '').split()

def 界(料, 哪種) -> list:
    from 螺旋語 import 取欄
    return [d for d in 取欄(料.行, '用處') if d['哪種'] == 哪種]

def 上下限(寫) -> bool:
    料 = 寫.料
    if _要過去的(寫):
        return True
    數們 = [n for n in 料.數 if not 查.數是(n, '一個') and n['值']]
    if [n['值'] for n in 數們] == ['x'] and _問還能花(寫, 數們[0]):
        return True
    if len(料.動) != 1 or not 數們 or any((not n['值'].replace('.', '', 1).isdigit() for n in 數們)):
        return False
    (號, 動), = 料.動.items()
    if _一趟幾個(寫, 號, 動, 數們):
        return True
    if any((n['怎麼跟'] != '幾個' for n in 數們)):
        return False
    主, 受 = (料.誰(號, '主'), 料.誰(號, '受'))
    做 = _能花多少(寫, 號, 動, 主, 受, 數們) or _夠做幾個(寫, 號, 主, 受, 數們) or _有空間(寫, 號, 動, 主, 受, 數們) or _留多少(寫, 號, 動, 主, 數們)
    if 做:
        寫.用過.update((int(n['位']) for n in 數們))
        寫.說過的動.add(號)
        for 起, 字 in [(int(動['位']), 動['原字']), *((int(d['位']), d['原字']) for 種 in ('最多', '最少') for d in 界(料, 種)), *((int(m['位']), m['修']) for m in 料.修 if m['號'] in {號, *受} and m['位'])]:
            一個字一個字交(寫, 起, 字)
        for x in {*受, *主, *料.誰(號, '樣'), *料.誰(號, '為')} & {*料.詞}:
            寫.筆.用到('上限下限', int(料.詞[x]['位']), int(料.詞[x]['位']) + len(料.詞[x]['原字']))
        寫.用字(('can', 'must', 'has', 'have', 'to', 'for', 'and'), '上限下限')
    return bool(做)

def _一趟幾個(寫, 號, 動, 數們) -> bool:
    料 = 寫.料
    主, 受, 次 = (料.誰(號, '主'), 料.誰(號, '受'), [x for x in (*料.誰(號, '處'), *料.誰(號, '時')) if x in 料.詞 and '一趟' in 查.字的用處(料.詞[x]['原形'])])
    if len(次) != 1 or not 查.數是(料.跟的數(次[0]) or {'值': '', '原字': ''}, '一個') or len(數們) != 1 or ([數們[0]['跟']] != 受) or (len(主) != 1) or (料.詞.get(主[0], {}).get('型別') not in ('車', '容器', *(('東西',) if 料.類.get(號) == '移動' else ()))) or (動['情形'] not in ('發生', '沒說', '能')) or (料.類.get(號) not in ('拿到', '移動', '有')):
        return False
    寫.筆.寫('率', 寫.物(主[0]), '外', 寫.物(受[0]) if 受[0] in 料.詞 else 寫.筆.空('東西' if 料.詞[主[0]]['型別'] == '容器' else '人'), 寫.數(數們[0]), 角色='裝得下', 性質='上限')
    寫.用過.add(int(數們[0]['位']))
    寫.說過的動.add(號)
    寫.筆.用到('動作', int(動['位']), int(動['位']) + len(動['原字']))
    寫.筆.用到('一趟', int(料.詞[次[0]]['位']), 料.起迄(次[0])[1])
    for d in 界(料, '最多'):
        一個字一個字交(寫, int(d['位']), d['原字'])
    寫.用字(('can', 'at', 'a'), '一趟')
    return True

def _要過去的(寫) -> bool:
    料 = 寫.料
    數們 = [n for n in 料.數 if not 查.數是(n, '一個')]
    走 = [k for k, v in 料.動.items() if v['情形'] in ('必須', '打算') and 料.類.get(k) == '移動']
    if len(數們) != 1 or len(走) != 1 or (not 數們[0]['值'].isdigit()) or (料.詞.get((人 := 數們[0]['跟']), {}).get('型別') not in ('人', '一群人')) or any((料.誰(k, '主') != [人] for k in 料.動)) or any((料.類.get(k) != '做' for k in 料.動 if k not in 走)) or any((料.詞.get(x, {}).get('型別') in ('人', '動物', '度量', '時間') for x in 料.誰(走[0], '受'))):
        return False
    寫.筆.寫('裝載', '外', 寫.物(人), 寫.數(數們[0]), 角色='在等')
    寫.用過.add(int(數們[0]['位']))
    for k, v in 料.動.items():
        寫.說過的動.add(k)
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
        for x in {*料.誰(k, '受'), *料.誰(k, '處'), *料.誰(k, '到')} & {*料.詞}:
            寫.筆.用到('地方', *料.起迄(x))
    寫.用字(('must', 'to', 'have', 'need', 'needs'), '還沒過去')
    return True

def 一個字一個字交(寫, 起: int, 字: str) -> None:
    for w in 字.split():
        寫.筆.用到('上限下限', 起, 起 + len(w))
        起 += len(w) + 1

def _問還能花(寫, x) -> bool:
    料 = 寫.料
    動們 = [k for k, v in 料.動.items() if v['情形'] == '能' and 料.類.get(k) == '交出去' and (料.誰(k, '受') == [x['跟']]) and (len(料.誰(k, '主')) == 1)]
    if len(料.動) != 1 or not 動們 or 料.詞.get(x['跟'], {}).get('型別') != '錢' or any((d['角色'] not in ('主', '受') for d in 料.角 if d['號'] == 動們[0])):
        return False
    動 = 料.動[動們[0]]
    寫.筆.寫('量', 寫.人(料.誰(動們[0], '主')[0]), 寫.物(x['跟']), 寫.數(x), 角色='還能花')
    寫.用過.add(int(x['位']))
    寫.說過的動.add(動們[0])
    for 起, 字 in [(int(動['位']), 動['原字']), *((int(d['位']), d['原字']) for d in 界(料, '最多'))]:
        一個字一個字交(寫, 起, 字)
    寫.用字(('can', 'could', 'more', 'still'), '還能花')
    return True

def _能花多少(寫, 號, 動, 主, 受, 數們) -> bool:
    料 = 寫.料
    if len(數們) != 1 or 料.詞.get((錢 := 數們[0]['跟']), {}).get('型別') != '錢' or 動['情形'] not in ('能', '發生', '沒說'):
        return False
    if 動['情形'] == '能' and 料.類.get(號) in ('交出去', '用錢換進來') and (受 == [錢] or not 受) and (len(主) == 1) and 界(料, '最多'):
        誰 = 寫.人(主[0])
    elif 料.類.get(號) == '有' and len(受) == 1 and _預算(料, 受[0]) and (錢 in 料.誰(受[0], '內')) and (len(主) == 1):
        誰 = 寫.人(主[0]) if 主[0] in 料.代 or 料.會做事(主[0]) else 寫.物(主[0])
    elif 料.類.get(號) == '是' and len(主) == 1 and _預算(料, 主[0]) and (錢 in 料.誰(號, '樣')):
        屬 = 料.誰(主[0], '屬')
        誰 = 寫.人(屬[0]) if 屬 else 寫.筆.空('人')
    else:
        return False
    寫.筆.寫('量', 誰, 寫.物(錢), 寫.數(數們[0]), 角色='最多花')
    return True

def _夠做幾個(寫, 號, 主, 受, 數們) -> bool:
    料 = 寫.料
    為 = [n for n in 數們 if n['跟'] in 料.誰(號, '為')]
    if 料.類.get(號) != '有' or len(主) != 1 or (not 為) or (len(為) != len(數們)) or (len(受) not in (1, len(為))) or (not (夠 := [m for m in 料.修 if m['號'] in 受 and m['位'] and 查.字的用處(m['修']) & {'夠'}])) or (len({料.詞[n['跟']]['原形'] for n in 為}) != 1):
        return False
    少 = min(為, key=lambda n: float(n['值']))
    別 = (*(寫.數(n) for n in 為 if n is not 少), *(寫.筆.名(int(m['位']), int(m['位']) + len(m['修'])) for m in 夠))
    寫.筆.寫('目標', 寫.人(主[0]) if 主[0] in 料.代 or 料.會做事(主[0]) else 寫.物(主[0]), 寫.物(少['跟']), 寫.數(少), '有', 角色='要·夠做', 依=別)
    return True

def _有空間(寫, 號, 動, 主, 受, 數們) -> bool:
    料 = 寫.料
    if len(受) != 1 or len(數們) != 1 or 料.類.get(號) not in ('是', '有') or ('有空間' not in 查.字的用處(料.詞.get(受[0], {}).get('原字', ''))) or (料.跟的數(受[0]) is not None) or any((m['號'] == 受[0] for m in 料.修)):
        return False
    物 = 數們[0]['跟']
    處 = [x for x in 主 if x in 料.詞] or [x for x in 料.詞 if x not in (受[0], 物) and int(料.詞[x]['位']) > 料.起迄(物)[1]]
    if 物 not in 料.詞 or 物 == 受[0] or len(處) > 1:
        return False
    寫.筆.寫('率', 寫.物(處[0]) if 處 else 寫.筆.空('東西'), '外', 寫.物(物), 寫.數(數們[0]), 角色='裝得下', 性質='上限')
    return True

def _留多少(寫, 號, 動, 主, 數們) -> bool:
    料 = 寫.料
    物 = 數們[0]['跟']
    if len(數們) != 1 or 動['情形'] not in ('必須', '發生', '沒說') or (not 界(料, '最少')) or (not {'留著', '還留在那裡'} & {*查.字的用處(動['原形'])}) or (len(主) != 1) or (物 not in 料.詞):
        return False
    寫.筆.寫('目標', 寫.人(主[0]) if 主[0] in 料.代 or 料.會做事(主[0]) else 寫.物(主[0]), 寫.物(物), 寫.數(數們[0]), '有', 角色='要·留著')
    return True
