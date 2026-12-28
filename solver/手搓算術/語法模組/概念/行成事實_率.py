# -*- coding: utf-8 -*-
from 基本.查 import 數是
from 讀者寫行 import 名字
from .每一個裡面 import 是一堆

def 每個什麼(寫, 號, 數) -> bool:
    料 = 寫.料
    那裡有 = [r['號'] for r in 料.角 if r['誰'] == 號 and r['寫的'] == '那裡有']
    每 = [料.字[k] for v in 那裡有 for k in 料.誰(v, '主') if k in 料.字 and 料.字[k]['原字'].lower() == 'each']
    if len(每) != 1 or 號 not in 料.詞:
        return False
    寫.筆.寫('率', 寫.筆.空('數'), 寫.筆.空('東西'), 寫.物(號), 寫.數(數), 角色='每一個', 依=(名字(int(每[0]['位']), 每[0]['原字']),))
    寫.用字(('in', 'on'), '每')
    return True

def 問一份幾個(寫) -> bool:
    料 = 寫.料
    問 = [n for n in 料.數 if n['值'] == 'x']
    if len(問) != 1 or 問[0]['怎麼跟'] != '幾個' or len(料.動) != 1 or (len(料.數) != 2) or (料.詞.get(問[0]['跟'], {}).get('單複') != '多') or (next(iter(料.動.values()))['情形'] != '發生'):
        return False
    物, 動 = (問[0]['跟'], next(iter(料.動)))
    每 = [n for n in 料.數 if 數是(n, '每一個')]
    份 = next((n['跟'] for n in 每 or 料.數 if 每 or n['值'] == '1'), '')
    角 = [r for r in 料.角 if r['號'] == 動]
    if 料.詞.get(份, {}).get('型別') in (None, '時間', '錢', '度量', *(() if 每 else ('地方',))) or 料.詞[物]['型別'] in ('時間', '錢', '度量') or any((料.誰(份, 色) for 色 in ('屬', '內', '帶'))) or (len(角) != 2) or ({r['誰'] for r in 角} != {物, 份}):
        return False
    色 = {r['誰']: r for r in 角}
    裝在 = 色[份]['寫的'] == '那裡有' or (色[物]['角色'] == '主' and (色[份]['角色'] in ('到', '處') and (每 or 色[份]['依據'].lower() in ('in', 'on', 'into', 'onto')) or (色[份]['角色'] == '受' and 料.類.get(動) == '做出' and 是一堆(料.詞[份]['原形']))))
    拿到 = 色[份]['角色'] == '主' and 色[物]['角色'] == '受' and (料.類.get(動) in ('有', '拿到')) and (料.詞[份]['型別'] in ('人', '一群人'))
    if not (裝在 or 拿到):
        return False
    寫.筆.寫('率', 寫.筆.空('數'), 寫.一包(份), 寫.物(物), 寫.數(問[0]), 角色='每一個')
    一 = next((n for n in 料.數 if n is not 問[0]))
    寫.每過 = True
    寫.筆.用到('隨便一個', int(一['位']), int(一['位']) + len(一['原字']))
    v = 料.動[動]
    寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字((色[份]['依據'],) if 裝在 else (), '裡面')
    return True
