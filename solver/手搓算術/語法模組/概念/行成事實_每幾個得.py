# -*- coding: utf-8 -*-
from __future__ import annotations
from 基本 import 查

def _得到的人(料, 號, 動) -> str:
    主 = [r['誰'] for r in 料.角 if r['號'] == 號 and r['角色'] == '主' and (r['寫的'] == '主動') and 查.動作是(動['原形'], '收錢')]
    被 = [r['誰'] for r in 料.角 if r['號'] == 號 and r['依據'] == '被動的主詞' and 查.動作是(動['原形'], '付錢')]
    們 = [x for x in 主 or 被 if x in {**料.詞, **料.代}]
    return 們[0] if len(們) == 1 and (們[0] in 料.代 or 料.詞[們[0]]['型別'] in ('人', '不明')) else ''

def 讀(寫) -> bool:
    from 讀者寫行 import 名字
    料 = 寫.料
    名 = lambda d: 名字(int(d['位']), d['原字'])
    動們 = [(k, v) for k, v in 料.動.items() if v['情形'] == '發生' and _得到的人(料, k, v)]
    if len(動們) != 1:
        return False
    (號, 動), = 動們
    誰 = _得到的人(料, 號, 動)
    每 = [n for n in 料.數 if 查.數是(n, '每一個')]
    數們 = [n for n in 料.數 if n not in 每 and n['跟'] != 誰]
    得 = [n for n in 數們 if n['跟'] in 料.誰(號, '受') and n['跟'] in 料.詞]
    底 = [n for n in 數們 if n not in 得 and n['跟'] in 料.詞 and any((r['號'] == 號 and r['誰'] == n['跟'] and (r['依據'] in ('for', 'every', 'per', 'each')) for r in 料.角))]
    if len(得) != 1 or len(底) != 1 or len(數們) != 2 or (len(每) > 1) or (每 and 每[0]['跟'] != 底[0]['跟']) or ((有每 := (bool(每) or any((r['角色'] == '每' and r['號'] == 號 and (r['誰'] == 底[0]['跟']) for r in 料.角)))) == (得[0]['值'] == 'x')) or (not str(底[0]['值']).isdigit()):
        return False
    錢, 趟 = (料.詞[得[0]['跟']], 料.詞[底[0]['跟']])
    if '一段時間' in 查.字的用處(趟['原形']) or 錢['型別'] == '時間':
        return False
    尾 = [v for k, v in 料.動.items() if k != 號]
    if len(尾) > 1 or any((r['誰'] != 趟['號'] and r['誰'] != '空' for k in 料.動 if k != 號 for r in 料.角 if r['號'] == k)):
        return False
    if any((d is not 錢 and d is not 趟 and (d['號'] != 誰) for d in 料.詞.values())):
        return False
    人, 做 = (寫.人(誰), 名(動))
    if 有每:
        寫.筆.寫('做率', 人, 動['原字'], 錢['原字'], 趟['原字'], 寫.數(得[0]), 角色='做', 性質={'每幾': 名(底[0])}, 依=(做, 名(錢), 名(趟), *map(名, 每)))
        寫.筆.寫('做流', 人, 動['原字'], 名(錢), '外', 人, 角色='流進', 依=(做,))
    else:
        寫.筆.寫('做量', 人, 動['原字'], 趟['原字'], 寫.數(底[0]), 角色='做', 依=(做, 名(趟)))
        寫.筆.寫('做量', 人, 動['原字'], 錢['原字'], 寫.數(得[0]), 角色='做', 依=(做, 名(錢), 名(趟)))
    for v in (動, *尾):
        寫.筆.用到('動作', int(v['位']), int(v['位']) + len(v['原字']))
    寫.用字(('is', 'are', 'was', 'were', 'for', 'per'), '動作')
    return True

def 算好(事們: list, 要, 看, 每幾, 是哪種單位) -> list:
    from fractions import Fraction as F
    from 事實種類 import 分不清
    import 事實_做量
    說的 = [f for f in 看.同問 if f[0] == '做量' and f[3] == 要[3] and (f[4] == 要[4]) and (是哪種單位(f[5]) not in ('時', '長')) and str(f[6]).isdigit()]
    率 = [f for f in 事們 if f[0] == '做率' and f[3] == 要[3] and 說的 and (是哪種單位(f[6]) == 是哪種單位(說的[0][5]))]
    if 要[0] != '做量' or str(要[6]) != 'x' or len(說的) != 1 or (len(看.同問) != 1) or (len(率) != 1) or (是哪種單位(率[0][5]) != 是哪種單位(要[5])):
        return 事們
    快 = 率[0]
    進 = any((f[0] in ('做流', '移轉') and '外' in f[3:-1] and (f[1].split('.')[0] == 快[1].split('.')[0]) for f in 事們))
    if not (事實_做量.同動作({快[4].lower()}, {要[4].lower()}) or (進 and 查.動作是(看.原形(str(要[4])), '收錢'))):
        return 事們
    份 = F(說的[0][6]) / 每幾(快)
    if 份.denominator != 1:
        raise 分不清('不滿一份的怎麼算，沒說')
    好 = ['做量', 快[1], 快[2], 要[3], 要[4], 要[5], str(份 * F(快[7]))]
    看.抄來源(快, 好, '做')
    看.同問 = []
    return [好 if f is 快 else f for f in 事們 if f is 快 or f[0] not in ('做流', '移轉') or f[1].split('.')[0] != 快[1].split('.')[0]]
