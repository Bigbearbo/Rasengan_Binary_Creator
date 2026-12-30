# -*- coding: utf-8 -*-
from functools import lru_cache
import 螺旋語 as 語
from 基本 import 查
from 讀者寫行 import 名字, 數字

def 大家的(寫, 算數的, 得, 合計的字, 幾個沒說) -> None:
    料 = 寫.料
    分 = 查.用處的字('大家分')
    if 料.桌.取('每份'):
        return
    for 數 in 料.數:
        if 數['怎麼跟'] != '幾個' or int(數['位']) in 寫.用過 or 數['跟'] not in 料.詞 or (數['值'] in 幾個沒說):
            continue
        for v in [料.動[r['號']] for r in 料.角 if r['誰'] == 數['跟'] and r['角色'] == '受' and (r['號'] in 料.動)]:
            號, 是分 = (v['號'], v['原形'] in 分)
            主 = [k for k in 料.誰(號, '主') if k not in ('空', '沒寫', '')]
            們 = 主 or 料.誰(號, '到') if 是分 else 主
            if len(們) < 2 or v['情形'] not in 算數的 or (not all((k in 料.詞 and 料.會做事(k) for k in 們))) or (not (是分 or (料.誰(號, '共') and 料.類.get(號) in 得))):
                continue
            if 是分:
                寫.用字(('between', 'among', 'by'), '分給誰')
                寫.筆.寫('加總', 寫.數(數), [(寫.人(k), 寫.物(數['跟'])) for k in 們], 角色='持有', 時=寫.時 or '沒說')
            else:
                起, 迄 = (料.起迄(們[0])[0], 料.起迄(們[-1])[1])
                寫.筆.寫('移轉', '外', 寫.筆.空('人', 起, 料.句[起:迄]), 寫.物(數['跟']), 寫.數(數), 角色=v['原形'], 時=寫.時 or '沒說')
            寫.說過的動.add(號)
            for n in 料.數:
                if n['跟'] == 數['跟'] and n['原字'].lower() in 合計的字:
                    寫.用過.add(int(n['位']))
            寫.用字(合計的字, '合起來')

@lru_cache(None)
def _加起來是(原形: str, 片: str='') -> bool:
    from 詞網帳 import wn
    return any((x.name() in ('total.v.01', 'total.v.02', 'aggregate.v.01', 'make.v.33', 'constitute.v.01', 'equal.v.01') for w in ([f'{原形}_{片}'] if 片 else []) + [原形] for x in wn.synsets(w, 'v')))

def 並排的合計(寫, 算數的, 合計的字) -> set:
    料, 出 = (寫.料, set())
    數們 = [n for n in 料.數 if n['怎麼跟'] == '省略' and int(n['位']) not in 寫.用過 and (n['跟'] not in 料.詞)]
    if len(數們) != 1 or len(料.數) != 1 or (not 數們[0]['值'].isdigit()) or (len(料.動) != 1):
        return 出
    數, (動, v) = (數們[0], *料.動.items())
    們 = 料.誰(動, '主')
    並 = [d['號們'].split('、') for d in 語.取欄(料.行, '並列') if d['接什麼'] == '東西']
    if len(們) < 2 or 並 != [們] or v['情形'] not in 算數的 or (not all((k in 料.詞 and _是多個(料.詞[k]) and (料.詞[k]['型別'] not in ('錢', '時間', '度量', '單位')) for k in 們))):
        return 出
    if any((r['號'] == 動 and r['角色'] not in ('主', '受', '到', '樣', '共') or r['號'] in 們 for r in 料.角)) or any((r['號'] == 動 and r['角色'] in ('受', '到', '樣') and (r['誰'] != 數['跟']) for r in 料.角)):
        return 出
    片 = next((m['修'].lower() for m in 料.修 if m['號'] == 動 and int(m['位']) > int(v['位'])), '')
    共 = bool(料.誰(動, '共'))
    if 片 not in ('', 'up') or not (_加起來是(v['原形'], 片) and (共 or v['原形'] not in ('make', 'equal', 'constitute')) or (共 and (v['原形'] == 'be' or 料.類.get(動) == '不明'))):
        return 出
    寫.筆.寫('加總', 寫.數(數), [(寫.人(''), 寫.物(k)) for k in 們], 角色='持有', 時=寫.時 or '沒說')
    寫.用字((v['原字'].lower(), 'up', 'to'), '合起來')
    寫.用字(合計的字, '合起來')
    寫.說過的動.add(動)
    return {動, 數['跟']}

def _是多個(詞: dict) -> bool:
    import 一共讀者
    return 一共讀者.是多個(詞)

def 說是哪幾種(料, 樣: list) -> list:
    from 大類小類 import 是一種
    if len(樣) < 3 or not all((k in 料.詞 and _是多個(料.詞[k]) for k in 樣)):
        return []
    大, *小 = sorted(樣, key=lambda k: int(料.詞[k]['位']))
    return 小 if all((是一種(料.詞[k]['原形'], 料.詞[大]['原形']) for k in 小)) else []

def 整個的合計(寫, 算數的, 合計的字) -> set:
    料, 出 = (寫.料, set())
    並 = [們 for d in 語.取欄(料.行, '並列') if d['接什麼'] == '東西' for 們 in [d['號們'].split('、')]]
    if len(料.動) != 1 or len(並) != 1 or (not all((k in 料.詞 for k in 並[0]))):
        return 出
    們, (動, v) = (並[0], *料.動.items())
    主 = 料.誰(動, '主')
    if len(主) == 1 and 主[0] in 料.詞 and (料.詞[主[0]]['原形'] == 'age') and ({*們} < {*(人們 := sorted((k for k in 料.詞 if 料.會做事(k)), key=lambda k: int(料.詞[k]['位'])))}) and all((料.詞[k]['單複'] == '單' and int(料.詞[k]['位']) < int(v['位']) for k in 人們)):
        們 = 人們
    if 料.詞[們[0]]['原形'] == 'weight' and len((頭一個 := (料.誰(們[0], '內') + 料.誰(們[0], '屬')))) == 1 and (頭一個[0] in 料.詞):
        們, 主 = ([頭一個[0], *們[1:]], [們[0]])
    數們 = [n for n in 料.數 if n['值'].isdigit() and int(n['位']) not in 寫.用過 and (n['跟'] in 料.誰(動, '樣') + 料.誰(動, '受'))]
    if v['情形'] not in 算數的 or len(數們) != 1 or any((r['號'] == 動 and r['角色'] not in ('主', '樣', '受', '共') for r in 料.角)):
        return 出
    數 = 數們[0]
    前的 = {m['修'].lower() for m in 料.修 if m['號'] in 主 and int(m['位']) < int(料.詞[們[0]]['位'])}
    if v['原形'] == 'be' and len(主) == 1 and (主[0] in 料.詞) and (主[0] not in 們) and (料.詞[主[0]]['原形'] == 'age') and 前的 and (前的 <= {'total', 'combined'}) and (數['怎麼跟'] == '省略') and (料.誰(主[0], '屬') == 們[:1]) and all((料.會做事(k) for k in 們)):
        寫.筆.寫('歲數', 寫.筆.空('人', 料.起迄(們[0])[0], 料.句[料.起迄(們[0])[0]:料.起迄(們[-1])[1]]), 寫.數(數), '現在', '無', 角色='歲數·合計', 時=寫.時 or '沒說')
        寫.用字(('total', 'combined', 'age', 'of', 'and'), '合起來')
        寫.說過的動.add(動)
        return {動, 數['跟'], *們, *主}
    個數 = [n for n in 料.數 if n['值'] == 'number' and n['跟'] == 們[0]]
    磅 = 數['跟'] in 料.詞 and 料.詞[數['跟']]['型別'] == '度量'
    if v['原形'] == 'be' and 主 == 們[:1] and (len(個數) == 1) and (數['怎麼跟'] == '省略') and (前的 <= {'total', 'combined'}) and all((_是多個(料.詞[k]) for k in 們)) and (len(料.數) == 2):
        格 = [(寫.人(''), 寫.物(k)) for k in 們]
        寫.用過.add(int(個數[0]['位']))
        字 = ('number',)
    elif 磅 and v['原形'] == 'be' and (len(主) == 1) and (主[0] not in 們) and (料.詞[主[0]]['原形'] == 'weight') and 前的 and (前的 <= {'total', 'combined'}) or (磅 and v['原形'] == 'weigh' and (主 == 們) and 料.誰(動, '共')):
        if len([n for n in 料.數 if n['原字'].lower() not in ('a', 'an')]) != 1 or not all((料.詞[k]['單複'] == '單' for k in 們)):
            return 出
        格 = [(寫.人(k), 寫.物(數['跟'])) for k in 們]
        字 = ('weight', v['原字'].lower())
    else:
        return 出
    寫.筆.寫('加總', 寫.數(數), 格, 角色='持有', 時=寫.時 or '沒說')
    寫.用字((*字, 'total', 'combined', 'of'), '合起來')
    寫.用字(合計的字, '合起來')
    寫.說過的動.add(動)
    return {動, 數['跟'], *們, *主}

def 裡面是哪幾種(寫, 算數的) -> set:
    from 大類小類 import 是一種
    料 = 寫.料
    for n in 料.數:
        物 = n['跟']
        種們 = [r['誰'] for r in 料.角 if r['號'] == 物 and r['角色'] == '處' and (r['依據'] == 'in') and (r['誰'] in 料.詞)]
        動們 = [r['號'] for r in 料.角 if r['誰'] == 物 and r['角色'] == '受' and (r['號'] in 料.動)]
        if n['怎麼跟'] != '幾個' or not n['值'].isdigit() or int(n['位']) in 寫.用過 or (物 not in 料.詞) or (len(種們) < 2) or (len(動們) != 1):
            continue
        動, 主 = (動們[0], 料.誰(動們[0], '主'))
        if 料.類.get(動) not in ('有', '是') or 料.動[動]['情形'] not in 算數的 or len(主) > 1 or any((料.跟的數(k) for k in 種們)) or (not all((_是多個(料.詞[k]) and 是一種(料.詞[k]['原形'], 料.詞[物]['原形']) for k in 種們))):
            continue
        他 = 寫.人(主[0] if 主 else '')
        寫.筆.寫('加總', 寫.數(n), [(他, 寫.物(k)) for k in 種們], 角色='持有', 時=寫.時 or '沒說')
        寫.筆.用到('合起來', *料.起迄(物))
        寫.用字(('in', 'and'), '合起來')
        寫.說過的動.add(動)
        return {動, 物, *種們}
    return set()

def 個數一樣(寫, 算數的) -> set:
    料 = 寫.料
    個數 = {n['跟']: n for n in 料.數 if n['值'] == 'number' and n['跟'] in 料.詞}
    for 動, v in 料.動.items():
        主, 受 = (料.誰(動, '主'), 料.誰(動, '受'))
        if len(料.動) != 1 or len(個數) != 2 or len(料.數) != 2 or (v['情形'] not in 算數的) or (len(主) != 1) or (len(受) != 1) or ({*主, *受} != {*個數}) or (not 一樣多(v['原形'])):
            continue
        寫.筆.寫('比物', 寫.筆.空('人'), 寫.物(主[0]), 寫.物(受[0]), '倍', 數字(int(v['位']), v['原字'], '1'), 角色='持有', 時=寫.時 or '沒說')
        for n in 個數.values():
            寫.用過.add(int(n['位']))
        寫.用字((v['原字'].lower(), 'number', 'of', 'the'), '一樣多')
        寫.說過的動.add(動)
        return {動, *主, *受}
    return set()

def 說各有一樣多(料, 算數的) -> tuple | None:
    動 = next(iter(料.動), '')
    主, 受 = (料.誰(動, '主'), 料.誰(動, '受'))
    if len(料.動) != 1 or len(主) != 1 or len(受) != 1 or (料.動[動]['情形'] not in 算數的) or (料.類.get(動) != '有') or (not {主[0], 受[0]} == {*料.詞}):
        return None
    幾, 樣 = (料.跟的數(主[0]), [m for m in 料.修 if m['號'] == 受[0] and m['位'] and 同樣(m['修'].lower())])
    個 = [n for n in 料.數 if n['值'] == 'number' and n['跟'] == 受[0]]
    if not 幾 or len(個) != 1 or len(樣) != 1 or any((n not in (幾, 個[0]) and (not 查.數是(n, '一個')) for n in 料.數)) or (not (查.數是(幾, '每一個') or (幾['值'].isdigit() and int(幾['值']) > 1))):
        return None
    return (動, 主[0], 受[0], 幾, 樣[0], 個[0])

def 各有一樣多(寫, 算數的) -> set:
    料 = 寫.料
    if not (說 := 說各有一樣多(料, 算數的)) or 說[0] in 寫.說過的動:
        return set()
    動, 主, 受, 幾, 樣, 個 = 說
    if not 查.數是(幾, '每一個'):
        寫.筆.寫('量', 寫.筆.空('人'), 寫.物(主), 寫.數(幾), 角色='持有')
    寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(主), 寫.物(受), 寫.筆.空('數'), 角色='每一個', 性質='一樣多', 依=(名字(int(個['位']), 個['原字']),))
    for n in 料.數:
        寫.用過.add(int(n['位']))
    寫.用字((料.動[動]['原字'].lower(), 幾['原字'].lower(), 樣['修'].lower(), 'number', 'of', 'the', 'an'), '一樣多')
    寫.說過的動.add(動)
    if 查.數是(幾, '每一個'):
        寫.每過 = True
        寫.筆.用到('隨便一個', int(幾['位']), int(幾['位']) + len(幾['原字']))
    return {動, 主, 受}

def 全部都有(寫, 算數的) -> set:
    料 = 寫.料
    if len(料.動) != 1:
        return set()
    動, v = next(iter(料.動.items()))
    主, 受 = (料.誰(動, '主'), 料.誰(動, '受'))
    全 = [d for d in 語.取欄(料.行, '用處') if d['哪種'] == '全部']
    if 動 in 寫.說過的動 or 料.類.get(動) != '有' or v['情形'] not in 算數的 or (len(主) != 1) or (not 受) or (len(全) != 1) or 料.誰(動, '共') or (not {*主, *受} == {*料.詞}):
        return set()
    數們 = [n for n in 料.數 if not 查.數是(n, '全部')]
    幾, 們 = (next((n for n in 數們 if n['跟'] == 主[0]), None), [料.跟的數(x) for x in 受])
    if not 幾 or not 幾['值'].isdigit() or int(幾['值']) < 2 or (not all((n and n['值'].isdigit() for n in 們))) or (len(數們) != 1 + len(們)) or (int(全[0]['位']) > int(幾['位'])):
        return set()
    寫.筆.寫('量', 寫.筆.空('人'), 寫.物(主[0]), 寫.數(幾), 角色='持有')
    for x, n in zip(受, 們):
        寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(主[0]), 寫.物(x), 寫.數(n), 角色='每一個', 依=(名字(int(全[0]['位']), 全[0]['原字']),))
    for n in 料.數:
        寫.用過.add(int(n['位']))
    寫.用字((v['原字'].lower(), 全[0]['原字'].lower(), 'and', 'of', 'the'), '每一個都有')
    寫.說過的動.add(動)
    return {動, *主, *受}

@lru_cache(None)
def 同樣(字: str) -> bool:
    from 詞網帳 import wn
    return any((x.name() in ('same.a.01', 'same.a.02', 'equal.a.01', 'identical.s.02') for x in wn.synsets(字, 'a')))

@lru_cache(None)
def 一樣多(原形: str) -> bool:
    from 詞網帳 import wn
    return any((x.name() in ('equal.v.01', 'equal.v.02', 'match.v.01') for x in wn.synsets(原形, 'v')))
